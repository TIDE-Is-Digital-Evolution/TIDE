"""Run the lineage-shuffle control (protocol-shuffle.md) in resumable batches and archive each batch in git.

  python3 shuffle.py validate   # fixtures, study tables against the committed validation worlds, -O0 reverse, analysis test
  python3 shuffle.py freeze     # write revision-shuffle.sha256 after validation passed
  python3 shuffle.py primary    # the 128 primary worlds, 16 batches of 8

Each world reruns the frozen study (study.cpp, included unchanged) and then the null. The study's own
tables must equal the committed ones for that world (timing columns excluded); they are then deleted and
only the null tables are kept, gzip-compressed, with log.txt. A world is complete when
results/shuffle/<set>/L<size>-<seed>/ exists. --deadline SECONDS as in run.py.
"""
import argparse
import hashlib
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from run import BRANCH, PRIMARY_GRID, RESULTS, ROOT, SEEDS, SIZES, TABLES, TEST_GRID, TRAILER, VALIDATION_SEEDS, \
    gz_text, log, read_digests, write_digests, git, push, table

HERE = Path(__file__).resolve().parent
BUILD = ROOT / "kernel/build/fetch-renewal-shuffle"
BINARY = BUILD / "shuffle"
BINARY_O0 = BUILD / "shuffle-O0"
OUT = RESULTS / "shuffle"
REPS = 100
JOBS = 4
FROZEN = ("kernel/runs/fetch-renewal-01/shuffle.cpp", "kernel/runs/fetch-renewal-01/shuffle.py",
          "kernel/runs/fetch-renewal-01/analyze_shuffle.py", "kernel/runs/fetch-renewal-01/protocol-shuffle.md",
          "kernel/runs/fetch-renewal-01/study.cpp", "kernel/runs/fetch-renewal-01/run.py",
          "kernel/runs/fetch-renewal-01/analyze.py", "kernel/src/vm.cpp", "kernel/src/vm.hpp")
NULL_TABLES = ("null_world", "null_starts", "null_reps")
FLAGS = "-Wall -Wextra -Wpedantic -Werror -Wno-return-type -std=c++20"  # the renamed frozen main has no return


def digests():
    return {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in FROZEN}


def build():
    BUILD.mkdir(parents=True, exist_ok=True)
    src = ROOT / "kernel/src"
    for binary, opt in ((BINARY, "-O2"), (BINARY_O0, "-O0")):
        subprocess.run(f"c++ {opt} {FLAGS} -I{src} {src}/vm.cpp {HERE}/shuffle.cpp -o {binary}", shell=True, check=True)


def strip_columns(text, n):
    return "\n".join("\t".join(line.split("\t")[:-n]) for line in text.splitlines())


def same_study_tables(tmp, committed):
    """The rerun study's tables equal the committed world's, excluding the two timing columns of world.tsv."""
    for t in TABLES:
        a, b = (tmp / f"{t}.tsv").read_text(), gz_text(committed / f"{t}.tsv.gz")
        if (strip_columns(a, 2) != strip_columns(b, 2)) if t == "world" else (a != b):
            return False, t
    return True, ""


def run_one(binary, args, final, committed):
    final.parent.mkdir(parents=True, exist_ok=True)
    tmp = final.parent / f".tmp-{final.name}"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir()
    cmd = [str(binary)] + args + ["--reps", str(REPS), "--out", str(tmp)]
    t0 = time.time()
    proc = subprocess.run(cmd, capture_output=True, text=True)
    seconds = time.time() - t0
    revision = git("rev-parse", "HEAD").stdout.strip()
    same, which = same_study_tables(tmp, committed) if proc.returncode == 0 else (False, "exit")
    (tmp / "log.txt").write_text(
        f"command\t{' '.join(['shuffle'] + args + ['--reps', str(REPS)])}\nrevision\t{revision}\nexit\t{proc.returncode}\n"
        f"hash_stop\t{proc.stdout.strip()}\nseconds\t{seconds:.1f}\nstudy_tables_match_committed\t{int(same)}\n"
        f"stderr\t{proc.stderr.strip()}\n")
    if not same:
        (final.parent / f"{final.name}.failed.txt").write_text((tmp / "log.txt").read_text() + f"differs\t{which}\n")
        raise RuntimeError(f"{final.name} failed: {proc.stderr.strip() or which}")
    for t in TABLES:
        (tmp / f"{t}.tsv").unlink()
    for t in NULL_TABLES:
        p = tmp / f"{t}.tsv"
        subprocess.run(["gzip", "-n", str(p)], check=True)
    tmp.rename(final)
    return final


def validate(args):
    out = OUT / "validation"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    progress = out / "progress.log"
    build()
    checks = []
    fx = subprocess.run([str(BINARY), "--fixtures"], capture_output=True, text=True)
    (out / "fixtures.tsv").write_text(fx.stdout)
    checks.append(("fixtures", "-", int(fx.returncode == 0), fx.stderr.strip() or "ok"))
    log(progress, f"fixtures exit {fx.returncode}")
    committed = RESULTS / "validation"
    jobs = [(size, seed) for seed in VALIDATION_SEEDS for size in sorted(SIZES, reverse=True)]

    def one(job):
        size, seed = job
        name = f"L{size}-{seed}"
        try:
            run_one(BINARY, ["--size", str(size), str(size)] + TEST_GRID + ["--seed", str(seed)], out / name, committed / name)
            ok, detail = 1, "study tables equal committed; identity replicate equals study depths"
        except RuntimeError as e:
            ok, detail = 0, str(e)[-200:]
        log(progress, f"{name} {ok}")
        return name, ok, detail

    def reverse(size):
        name = f"L{size}-29941"
        try:
            run_one(BINARY_O0, ["--size", str(size), str(size)] + TEST_GRID + ["--seed", "29941", "--reverse"],
                    out / f"{name}-reverse", committed / name)
        except RuntimeError as e:
            return f"{name}-reverse", 0, str(e)[-200:]
        same = all((strip_columns(gz_text(out / name / f"{t}.tsv.gz"), 1) == strip_columns(gz_text(out / f"{name}-reverse" / f"{t}.tsv.gz"), 1))
                   if t == "null_world" else gz_text(out / name / f"{t}.tsv.gz") == gz_text(out / f"{name}-reverse" / f"{t}.tsv.gz")
                   for t in NULL_TABLES)
        log(progress, f"{name}-reverse same={same}")
        return f"{name}-reverse", int(same), "null tables equal the -O2 forward run, timing column excluded"

    with ThreadPoolExecutor(JOBS) as pool:
        for name, ok, detail in pool.map(one, jobs):
            checks.append(("world", name, ok, detail))
        for name, ok, detail in pool.map(reverse, (32, 24)):
            checks.append(("reverse_O0", name, ok, detail))
    an = subprocess.run([sys.executable, str(HERE / "analyze_shuffle.py"), "test"], capture_output=True, text=True)
    checks.append(("analysis_test", "-", int(an.returncode == 0), an.stderr.strip()[-200:] or "ok"))
    with (out / "checks.tsv").open("w") as f:
        f.write("check\tworld\tpassed\tdetail\n")
        for c in checks:
            f.write("\t".join(map(str, c)) + "\n")
    ok = all(c[2] for c in checks)
    if ok:
        write_digests(out / "digests.sha256", digests())
    log(progress, f"validation {'passed' if ok else 'FAILED'}")
    return 0 if ok else 1


def freeze(args):
    v = OUT / "validation/digests.sha256"
    if not v.exists():
        sys.exit("validation has not passed")
    if read_digests(v) != digests():
        sys.exit("files changed since validation; rerun validate")
    write_digests(HERE / "revision-shuffle.sha256", digests())
    print("frozen")
    return 0


def primary(args):
    manifest = HERE / "revision-shuffle.sha256"
    if not manifest.exists():
        sys.exit("not frozen")
    if read_digests(manifest) != digests() or read_digests(OUT / "validation/digests.sha256") != digests():
        sys.exit("frozen files differ from revision-shuffle.sha256 or from the validated digests")
    out = OUT / "primary"
    out.mkdir(parents=True, exist_ok=True)
    progress = out / "progress.log"
    build()
    seeds = list(SEEDS)
    batches = [[(size, seed) for size in sorted(SIZES, reverse=True) for seed in seeds[i:i + 2]]
               for i in range(0, len(seeds), 2)]
    t_start, longest = time.time(), 0.0
    for k, batch in enumerate(batches, 1):
        todo = [(s, d) for s, d in batch if not (out / f"L{s}-{d}").exists()]
        if todo:
            budget = longest * 1.25 if longest else args.first_batch
            if args.deadline and time.time() - t_start + budget > args.deadline:
                log(progress, f"deadline: stopping before batch {k}")
                break
            t0 = time.time()

            def one(job):
                size, seed = job
                name = f"L{size}-{seed}"
                run_one(BINARY, ["--size", str(size), str(size)] + PRIMARY_GRID + ["--seed", str(seed)], out / name,
                        RESULTS / "primary" / name)
                w = table(out / name / "null_world.tsv.gz")[0]
                log(progress, f"{name} done {float(w['null_seconds']):.0f}s null starts {w['starts']}")
                return name

            with ThreadPoolExecutor(JOBS) as pool:
                list(pool.map(one, todo))
            longest = max(longest, time.time() - t0)
        # Commit only world directories of this batch; the progress log rides along with the next one.
        paths = [str(out / f"L{s}-{d}") for s, d in batch if (out / f"L{s}-{d}").exists()]
        git("add", *paths, str(progress))
        if git("diff", "--cached", "--quiet", "--", *paths, check=False).returncode != 0:
            git("commit", "-m", f"chore(runs): record lineage-shuffle batch {k}/{len(batches)}\n\n{TRAILER}")
            log(progress, f"batch {k} committed; push {'ok' if push() else 'FAILED'}")
        else:
            git("reset", "-q")
    done = sum((out / f"L{s}-{d}").exists() for s in SIZES for d in seeds)
    log(progress, f"{done}/{len(SIZES) * len(seeds)} worlds complete")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("validate", "freeze", "primary"))
    parser.add_argument("--deadline", type=float, default=0)
    parser.add_argument("--first-batch", type=float, default=3600)
    a = parser.parse_args()
    sys.exit({"validate": validate, "freeze": freeze, "primary": primary}[a.command](a))


if __name__ == "__main__":
    main()
