"""Run the fetch-renewal study in resumable batches and archive every batch in git.

  python3 run.py validate   # fixtures, identity against lattice-size-01, reverse traversal at -O0, analysis code test
  python3 run.py freeze     # write revision.sha256 after validation passed
  python3 run.py primary    # sizes 24, 32, 48, 64 x seeds 32001-32032, 16 batches of 8 worlds

A world is complete when results/<set>/L<size>-<seed>/ exists; it is written to a temporary directory
and renamed. A rerun skips complete worlds and commits any batch left uncommitted. --deadline SECONDS
starts no new batch unless the elapsed time plus 1.25 times the longest batch so far (or --first-batch
before any batch has run) stays within it.

Validation records the digests of the files it tested in results/validation/digests.sha256. The
primary set refuses to run unless revision.sha256 exists, matches the files, and equals those digests.
"""
import argparse
import csv
import gzip
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BUILD = ROOT / "kernel/build/fetch-renewal"
BINARY = BUILD / "study"
BINARY_O0 = ROOT / "kernel/build/fetch-renewal-O0/study"
RESULTS = HERE / "results"
SOURCE = ROOT / "kernel/runs/lattice-size-01/results"
FROZEN = ("kernel/runs/fetch-renewal-01/Makefile", "kernel/runs/fetch-renewal-01/analyze.py",
          "kernel/runs/fetch-renewal-01/protocol.md", "kernel/runs/fetch-renewal-01/run.py",
          "kernel/runs/fetch-renewal-01/study.cpp", "kernel/src/vm.cpp", "kernel/src/vm.hpp",
          "docs/research/fetch-renewal-rq.md")
TABLES = ("world", "census", "starts", "renewals", "providers")
SIZES = (24, 32, 48, 64)
BATCH, JOBS = 8, 4
SEEDS = range(32001, 32033)
VALIDATION_SEEDS = range(29941, 29945)
PRIMARY_GRID = ["--grid", "256", "4096", "12288", "16384"]
TEST_GRID = ["--grid", "16", "256", "768", "1024", "--min-ticks", "65536"]
BRANCH = "claude/modest-heisenberg-yxcapn"
TRAILER = ("Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n"
           "Claude-Session: https://claude.ai/code/session_01DBZ8oYtJbiWRCbMfECjjmp")


def log(path, line):
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(path, "a") as f:
        f.write(f"{stamp}\t{line}\n")
    print(f"{stamp} {line}", flush=True)


def digests():
    return {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in FROZEN}


def write_digests(path, d):
    path.write_text("".join(f"{v}  {k}\n" for k, v in d.items()))


def read_digests(path):
    out = {}
    for line in path.read_text().splitlines():
        v, k = line.split("  ", 1)
        out[k] = v
    return out


def build():
    subprocess.run(["make", "-C", str(HERE)], check=True)
    subprocess.run(["make", "-C", str(HERE), "BUILD=" + str(BINARY_O0.parent), "CXXFLAGS=-O0 -Wall -Wextra -Wpedantic -Werror"],
                   check=True)


def run_world(binary, args, final, extra_log=""):
    """Run one world into a temporary directory next to final, then rename it."""
    final.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f".tmp-{final.name}-", dir=final.parent))
    cmd = [str(binary)] + args + ["--out", str(tmp)]
    t0 = time.time()
    proc = subprocess.run(cmd, capture_output=True, text=True)
    seconds = time.time() - t0
    revision = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    (tmp / "log.txt").write_text(
        f"command\t{' '.join(['study'] + args)}\nrevision\t{revision}\nexit\t{proc.returncode}\n"
        f"hash_stop\t{proc.stdout.strip()}\nseconds\t{seconds:.1f}\n{extra_log}stderr\t{proc.stderr.strip()}\n")
    if proc.returncode != 0:
        failed = final.parent / f"{final.name}.failed.txt"
        failed.write_text((tmp / "log.txt").read_text())
        shutil.rmtree(tmp)
        raise RuntimeError(f"{final.name} failed: {proc.stderr.strip()}")
    return tmp


def table(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def gz_text(path):
    with gzip.open(path, "rt") as f:
        return f.read()


def compress(directory):
    for name in TABLES:
        p = directory / f"{name}.tsv"
        with p.open("rb") as src, gzip.GzipFile(directory / f"{name}.tsv.gz", "wb", mtime=0) as dst:
            shutil.copyfileobj(src, dst)
        p.unlink()


def identity(out, source):
    """Checks of a validation world against lattice-size-01's committed validation world."""
    w = table(out / "world.tsv")[0]
    ref = table(source / "world.tsv.gz")[0]
    ledger = sum(int(r["fetch_living"]) for r in table(source / "ledger.tsv.gz")
                 if r["focus"] == "1" and r["outcome"] == "birth")
    return dict(census=int((out / "census.tsv").read_text() == gz_text(source / "census.tsv.gz")),
                hash_end=int(w["hash_end"] == ref["hash_end"]), event_digest=int(w["event_digest"] == ref["event_digest"]),
                ledger=int(int(w["ledger_fetch_living"]) == ledger), replay=int(w["hash_replay"] == w["hash_stop"]))


def strip_timing(text):
    lines = text.splitlines()
    return "\n".join("\t".join(line.split("\t")[:-2]) for line in lines)


def validate(args):
    out = RESULTS / "validation"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    progress = out / "progress.log"
    build()
    checks = []
    fx = subprocess.run([str(BINARY), "--fixtures"], capture_output=True, text=True)
    (out / "fixtures.tsv").write_text(fx.stdout)
    checks.append(dict(check="fixtures", world="-", passed=int(fx.returncode == 0), detail=fx.stderr.strip() or "ok"))
    log(progress, f"fixtures exit {fx.returncode}")

    jobs = [(size, seed) for seed in VALIDATION_SEEDS for size in sorted(SIZES, reverse=True)]

    def one(job):
        size, seed = job
        name = f"L{size}-{seed}"
        tmp = run_world(BINARY, ["--size", str(size), str(size)] + TEST_GRID + ["--seed", str(seed)], out / name)
        c = identity(tmp, SOURCE / "validation" / name)
        compress(tmp)
        tmp.rename(out / name)
        log(progress, f"{name} {c}")
        return name, c

    def reverse(size):
        name = f"L{size}-29941-reverse"
        tmp = run_world(BINARY_O0, ["--size", str(size), str(size)] + TEST_GRID + ["--seed", "29941", "--reverse"], out / name)
        compress(tmp)
        tmp.rename(out / name)
        return size, name

    with ThreadPoolExecutor(JOBS) as pool:
        for name, c in pool.map(one, jobs):
            for k, v in c.items():
                checks.append(dict(check=f"identity_{k}", world=name, passed=v, detail=""))
        for size, name in pool.map(reverse, sorted(SIZES, reverse=True)):
            same = True
            for t in TABLES:
                a, b = gz_text(out / f"L{size}-29941" / f"{t}.tsv.gz"), gz_text(out / name / f"{t}.tsv.gz")
                same &= (strip_timing(a) == strip_timing(b)) if t == "world" else (a == b)
            checks.append(dict(check="reverse_O0", world=name, passed=int(same), detail="all tables, timing columns excluded"))
            log(progress, f"{name} same={same}")
    an = subprocess.run([sys.executable, str(HERE / "analyze.py"), "test"], capture_output=True, text=True)
    checks.append(dict(check="analysis_test", world="-", passed=int(an.returncode == 0), detail=an.stderr.strip()[-200:] or "ok"))
    with (out / "checks.tsv").open("w") as f:
        f.write("check\tworld\tpassed\tdetail\n")
        for c in checks:
            f.write(f"{c['check']}\t{c['world']}\t{c['passed']}\t{c['detail']}\n")
    ok = all(c["passed"] for c in checks)
    if ok:
        write_digests(out / "digests.sha256", digests())
    log(progress, f"validation {'passed' if ok else 'FAILED'}")
    return 0 if ok else 1


def freeze(args):
    v = RESULTS / "validation/digests.sha256"
    if not v.exists():
        sys.exit("validation has not passed")
    if read_digests(v) != digests():
        sys.exit("files changed since validation; rerun validate")
    write_digests(HERE / "revision.sha256", digests())
    print("frozen")
    return 0


def git(*a, check=True):
    return subprocess.run(["git", "-C", str(ROOT)] + list(a), capture_output=True, text=True, check=check)


def push():
    for i in range(4):
        if git("push", "-u", "origin", BRANCH, check=False).returncode == 0:
            return True
        time.sleep(2 ** (i + 1))
    return False


def primary(args):
    manifest = HERE / "revision.sha256"
    if not manifest.exists():
        sys.exit("not frozen")
    if read_digests(manifest) != digests() or read_digests(RESULTS / "validation/digests.sha256") != digests():
        sys.exit("frozen files differ from revision.sha256 or from the validated digests")
    out = RESULTS / "primary"
    out.mkdir(parents=True, exist_ok=True)
    progress = out / "progress.log"
    subprocess.run(["make", "-C", str(HERE)], check=True)
    seeds = list(SEEDS)
    batches = [[(size, seed) for size in sorted(SIZES, reverse=True) for seed in seeds[i:i + 2]]
               for i in range(0, len(seeds), 2)]
    t_start, longest = time.time(), 0.0
    for k, batch in enumerate(batches, 1):
        todo = [(s, d) for s, d in batch if not (out / f"L{s}-{d}").exists()]
        tracked = git("status", "--porcelain", str(out)).stdout.strip()
        if not todo and not tracked:
            continue
        if todo:
            budget = longest * 1.25 if longest else args.first_batch
            if args.deadline and time.time() - t_start + budget > args.deadline:
                log(progress, f"deadline: stopping before batch {k}")
                break
            t0 = time.time()

            def one(job):
                size, seed = job
                name = f"L{size}-{seed}"
                tmp = run_world(BINARY, ["--size", str(size), str(size)] + PRIMARY_GRID + ["--seed", str(seed)], out / name)
                same = (tmp / "census.tsv").read_text() == gz_text(SOURCE / "primary" / name / "census.tsv.gz")
                if not same:
                    (out / f"{name}.failed.txt").write_text("census differs from lattice-size-01\n")
                    raise RuntimeError(f"{name}: census differs from lattice-size-01")
                with (tmp / "log.txt").open("a") as f:
                    f.write("census_matches_lattice_size\t1\n")
                compress(tmp)
                tmp.rename(out / name)
                w = table(out / name / "world.tsv.gz")[0]
                log(progress, f"{name} done {float(w['pass1_seconds']) + float(w['pass2_seconds']):.0f}s "
                              f"starts {w['confirmed_starts']}/{w['sampled']}")
                return name

            with ThreadPoolExecutor(JOBS) as pool:
                list(pool.map(one, todo))
            longest = max(longest, time.time() - t0)
        git("add", str(out))
        if git("diff", "--cached", "--quiet", check=False).returncode != 0:
            git("commit", "-m", f"chore(runs): record fetch-renewal primary batch {k}/{len(batches)}\n\n{TRAILER}")
            log(progress, f"batch {k} committed; push {'ok' if push() else 'FAILED'}")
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
