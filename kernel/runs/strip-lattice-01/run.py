"""Run the strip-lattice study in resumable windows and archive the worlds in git.

  python3 run.py validate   # frozen sources, regression, rectangular fixtures, identity at every shape, analysis test, timing
  python3 run.py freeze     # write revision.sha256 after validation passed
  python3 run.py primary    # 48x12, 96x24 and 128x32 x seeds 32001-32032, and 24x96 x block A seeds 32001-32016

Each world runs the frozen lattice-size-01 observer (population) and then the frozen fetch-renewal-01
observer (renewal) on the same seed and shape. The renewal observer's census must equal the population
observer's census, or the world fails. A world is complete when results/<set>/S<W>x<H>-<seed>/ exists;
it is written to a temporary directory and renamed, so a rerun skips complete worlds.

Primary worlds run on a pool of four workers. With --deadline SECONDS, a worker starts a world only if
the elapsed time plus 1.25 times that shape's estimated cost stays within the deadline; the estimate is
the larger of a prior and the longest completed world of that shape. Completed worlds are committed in
groups and pushed to the working branch only.

Validation records the digests of the files it tested in results/validation/digests.sha256. The
primary set refuses to run unless revision.sha256 exists, matches the files, and equals those digests,
and unless checks.tsv has no failure.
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
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BUILD = ROOT / "kernel/build/strip-lattice"
POPULATION = BUILD / "population/study"
RENEWAL = BUILD / "renewal/study"
RENEWAL_O0 = BUILD / "renewal-O0/study"
FIXTURES = BUILD / "fixtures"
RESULTS = HERE / "results"
LATTICE = ROOT / "kernel/runs/lattice-size-01"
RENEWAL_STUDY = ROOT / "kernel/runs/fetch-renewal-01"
SOURCES = (LATTICE, RENEWAL_STUDY)
OWN = ("kernel/runs/strip-lattice-01/Makefile", "kernel/runs/strip-lattice-01/analyze.py",
       "kernel/runs/strip-lattice-01/fixtures.cpp", "kernel/runs/strip-lattice-01/protocol.md",
       "kernel/runs/strip-lattice-01/run.py", "docs/research/strip-lattice-rq.md")
POPULATION_TABLES = ("world", "timepoints", "filtered", "bedau", "collapsed", "assays", "ledger", "census", "spatial")
RENEWAL_TABLES = ("world", "census", "starts", "renewals", "providers")
SHAPES = ((48, 12), (96, 24), (128, 32))
ORIENTATION = (24, 96)
SQUARE_N = (576, 1024, 2304, 4096)        # N of the reference squares 24, 32, 48 and 64
FILTERS = (576, 1024, 2304, 4096)         # t = N, as in lattice-size-01
TEST_FILTERS = (36, 64, 144, 256)         # the same divided by 16, for 65,536-tick validation worlds
HORIZON = 1 << 22
CELL = ["--arm", "read_fetch", "--reclamation", "retain"]
EXTENDED = ["--extend", "1024", "65536"]  # adopted by lattice-size-01 validation (extended.tsv)
PRIMARY_GRID = ["--grid", "256", "4096", "12288", "16384"]
TEST_GRID = ["--grid", "16", "256", "768", "1024", "--min-ticks", "65536"]
STOP = {"primary": 16384, "test": 1024}
SEEDS = range(32001, 32033)
BLOCK_A = range(32001, 32017)
VALIDATION_SEEDS = range(29941, 29945)
JOBS, COMMIT_EVERY = 4, 8
PRIOR_SECONDS = {576: 330, 2304: 1500, 4096: 3200}  # population plus renewal, from the same-N squares
BRANCH = "claude/modest-heisenberg-yxcapn"
TRAILER = ("Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n"
           "Claude-Session: https://claude.ai/code/session_01DBZ8oYtJbiWRCbMfECjjmp")
# Rectangular spatial fixtures: W, H, carriers, clusters, largest, ordered pairs, xi, censored, rho(1..).
# Derived by hand and by an independent implementation of the stated definitions.
EXPECTED_SPATIAL = {
    "wrap_pairs_and_single": "12 4 5 3 2 4 1 0 0.1070,-0.1163",
    "stripes_x": "16 8 64 4 16 192 2 0 0.5000,0.0000,0.5000,1.0000",
    "stripes_y": "16 8 64 2 32 192 2 0 0.5000,0.0000,0.5000,1.0000",
    "stripes_x_tall": "8 16 64 2 32 192 2 0 0.5000,0.0000,0.5000,1.0000",
    "row": "16 8 16 1 16 32 4 1 0.4286,0.4286,0.4286,0.4286",
    "column": "16 8 8 1 8 16 4 1 0.4667,0.4667,0.4667,0.4667",
    "column_tall": "8 16 16 1 16 32 4 1 0.4286,0.4286,0.4286,0.4286",
}


# ---------------------------------------------------------------- arguments

def name_of(width, height, seed):
    return f"S{width}x{height}-{seed}"


def population_args(width, height, seed, test=False):
    """lattice-size-01's arguments for a W x H world: t = N, the other filters as sensitivity."""
    filters = TEST_FILTERS if test else FILTERS
    t = filters[SQUARE_N.index(width * height)]
    others = ",".join(str(x) for x in filters if x != t)
    if test:
        window = ["--filter", str(t), "16", "1024", "--sensitivity", others, "--horizon", str(1 << 16)]
        extend = ["--extend", "64", "4096"]
    else:
        window = ["--filter", str(t), "256", "16384", "--sensitivity", others, "--horizon", str(HORIZON)]
        extend = EXTENDED
    return ["--size", str(width), str(height)] + window + CELL + extend + ["--seed", str(seed)]


def renewal_args(width, height, seed, test=False):
    return ["--size", str(width), str(height)] + (TEST_GRID if test else PRIMARY_GRID) + ["--seed", str(seed)]


def primary_jobs():
    """Two seeds at a time, largest shape first; the orientation check on block A only."""
    seeds, jobs = list(SEEDS), []
    for i in range(0, len(seeds), 2):
        pair = seeds[i:i + 2]
        for shape in ((128, 32), (96, 24), ORIENTATION, (48, 12)):
            jobs += [(shape[0], shape[1], s) for s in pair if shape != ORIENTATION or s in BLOCK_A]
    return jobs


# ---------------------------------------------------------------- files and digests

def log(path, line):
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(path, "a") as f:
        f.write(f"{stamp}\t{line}\n")
    print(f"{stamp} {line}", flush=True)


def git(*args, check=True):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=check, capture_output=True, text=True)


def read_digests(path):
    return dict(reversed(line.split("  ", 1)) for line in path.read_text().splitlines() if line)


def frozen_files():
    """This study's files and every file frozen by the two source studies."""
    names = list(OWN)
    for source in SOURCES:
        names += [n for n in read_digests(source / "revision.sha256") if n not in names]
    return names


def digests():
    return "".join(f"{hashlib.sha256((ROOT / n).read_bytes()).hexdigest()}  {n}\n" for n in frozen_files())


def verify_freeze():
    frozen = HERE / "revision.sha256"
    tested = RESULTS / "validation" / "digests.sha256"
    if not frozen.exists():
        sys.exit("not frozen: revision.sha256 is missing")
    if frozen.read_text() != digests():
        sys.exit("frozen files changed since revision.sha256")
    if not tested.exists() or tested.read_text() != frozen.read_text():
        sys.exit("validation did not test the frozen files")
    checks = RESULTS / "validation" / "checks.tsv"
    if not checks.exists() or "\tFAIL\n" in checks.read_text():
        sys.exit("validation has not passed")


def build():
    subprocess.run(["make", "-C", str(HERE), "all"], check=True, capture_output=True)


def table(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def gz_text(path):
    with gzip.open(path, "rt") as f:
        return f.read()


def strip_timing(text):
    """world.tsv without its last two columns (pass1_seconds, pass2_seconds) in either observer."""
    return "\n".join("\t".join(line.split("\t")[:-2]) for line in text.splitlines())


def compress_population(directory):
    """As lattice-size-01's driver: no file name in the header, mtime 0, level 9."""
    for t in POPULATION_TABLES:
        src = directory / f"{t}.tsv"
        with open(src, "rb") as f, open(directory / f"{t}.tsv.gz", "wb") as raw:
            with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=9) as z:
                shutil.copyfileobj(f, z)
        src.unlink()


def compress_renewal(directory):
    """As fetch-renewal-01's driver: the file name in the header, mtime 0, default level."""
    for t in RENEWAL_TABLES:
        p = directory / f"{t}.tsv"
        with p.open("rb") as src, gzip.GzipFile(directory / f"{t}.tsv.gz", "wb", mtime=0) as dst:
            shutil.copyfileobj(src, dst)
        p.unlink()


def run(binary, args, out=None):
    """Run a binary; return (exit code, stdout, stderr, seconds, max RSS in KB)."""
    with tempfile.TemporaryFile("w+") as so, tempfile.TemporaryFile("w+") as se:
        start = time.monotonic()
        p = subprocess.Popen([str(binary), *args] + (["--out", str(out)] if out else []), stdout=so, stderr=se)
        _, status, usage = os.wait4(p.pid, 0)
        code = os.waitstatus_to_exitcode(status)
        seconds = time.monotonic() - start
        so.seek(0)
        se.seek(0)
        return code, so.read().strip(), se.read().strip(), seconds, usage.ru_maxrss


# ---------------------------------------------------------------- one world

def world(directory, width, height, seed, revision, test=False, label=None):
    """Run the population and renewal observers for one world into directory/<name>. Returns seconds,
    or None if the world was already complete. Raises on any failure, after writing <name>.failed.txt."""
    name = label or name_of(width, height, seed)
    dest = directory / name
    if dest.exists():
        return None
    directory.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f".tmp-{name}-", dir=directory))
    try:
        pop, ren = tmp / "population", tmp / "renewal"
        pop.mkdir()
        ren.mkdir()
        args = population_args(width, height, seed, test)
        code, out, err, seconds, rss = run(POPULATION, args, pop)
        record = (f"command\tstudy {' '.join(args)}\nrevision\t{revision}\nexit\t{code}\nhash_end\t{out}\n"
                  f"seconds\t{seconds:.1f}\nmax_rss_kb\t{rss}\nstderr\t{err}\n")
        if code != 0:
            (directory / f"{name}.failed.txt").write_text("population\n" + record)
            raise RuntimeError(f"{name} population failed: {err}")
        compress_population(pop)
        (pop / "log.txt").write_text(record)
        info = table(pop / "world.tsv.gz")[0]
        total = seconds
        reached = int(info["extinction_tick"]) >= 0 or float(info["G_material"]) >= STOP["test" if test else "primary"]
        if not reached:
            # The renewal observer requires its stop level; such a world is unreached under the
            # lattice-size-01 rule, and its renewal endpoints are undefined.
            (ren / "log.txt").write_text(f"skipped\tG_material {info['G_material']} below the stop level\n")
        else:
            args = renewal_args(width, height, seed, test)
            code, out, err, seconds, rss = run(RENEWAL, args, ren)
            total += seconds
            record = (f"command\tstudy {' '.join(args)}\nrevision\t{revision}\nexit\t{code}\nhash_stop\t{out}\n"
                      f"seconds\t{seconds:.1f}\nmax_rss_kb\t{rss}\nstderr\t{err}\n")
            if code != 0:
                (directory / f"{name}.failed.txt").write_text("renewal\n" + record)
                raise RuntimeError(f"{name} renewal failed: {err}")
            same = (ren / "census.tsv").read_text() == gz_text(pop / "census.tsv.gz")
            if not same:
                (directory / f"{name}.failed.txt").write_text("renewal census differs from population census\n" + record)
                raise RuntimeError(f"{name}: renewal census differs from population census")
            compress_renewal(ren)
            (ren / "log.txt").write_text(record + "census_matches_population\t1\n")
        tmp.rename(dest)
        return total
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)


# ---------------------------------------------------------------- validation

def validate(args):
    directory = RESULTS / "validation"
    if directory.exists():
        shutil.rmtree(directory)
    directory.mkdir(parents=True)
    progress = directory / "progress.log"
    revision = git("rev-parse", "HEAD").stdout.strip()
    tested = digests()
    checks = []

    def check(name, item, expected, observed):
        ok = str(expected) == str(observed)
        checks.append((name, item, expected, observed, "pass" if ok else "FAIL"))
        return ok

    def info(name, item, observed):
        checks.append((name, item, "-", observed, "info"))

    log(progress, "validation start")
    # 1. Frozen sources: both observers' files match their studies' revision.sha256.
    for source in SOURCES:
        for n, v in read_digests(source / "revision.sha256").items():
            check("frozen_source", n, v, hashlib.sha256((ROOT / n).read_bytes()).hexdigest())
    build()

    # 2. Controls and fixtures: both observers reproduce their committed controls, and the harness
    # gives the expected rectangular statistics.
    code, out, err, _, _ = run(POPULATION, ["--controls"])
    (directory / "population-controls.tsv").write_text(out + "\n")
    check("population_controls_as_committed", "controls.tsv", "identical",
          "identical" if code == 0 and out + "\n" == (LATTICE / "results/validation/controls.tsv").read_text() else f"exit {code}")
    code, out, err, _, _ = run(RENEWAL, ["--fixtures"])
    (directory / "renewal-fixtures.tsv").write_text(out + "\n")
    committed = (RENEWAL_STUDY / "results/validation/fixtures.tsv").read_text()
    check("renewal_fixtures_as_committed", "fixtures.tsv", "identical",
          "identical" if code == 0 and out.strip() == committed.strip() else f"exit {code}")
    code, out, err, _, _ = run(FIXTURES, [])
    (directory / "rectangular-fixtures.tsv").write_text(out + "\n")
    lines = {line.split("\t")[1]: " ".join(line.split("\t")[2:]) for line in out.splitlines()} if code == 0 else {}
    for n, value in EXPECTED_SPATIAL.items():
        check("rectangular_spatial_fixture", n, value, lines.get(n, f"missing (exit {code})"))

    # 3-4. Worlds: regression, two full-length timing worlds, and every shape at the validation seeds.
    regression = {"regression-S24x24-29941": (24, 24, 29941, True)}
    timing = {f"timing-{name_of(w, h, 29941)}": (w, h, 29941, False) for w, h in ((96, 24), (48, 12))}
    plain = {name_of(w, h, s): (w, h, s, True) for s in VALIDATION_SEEDS for w, h in SHAPES[::-1] + (ORIENTATION,)}
    jobs = {**timing, **regression, **plain}
    seconds = {}

    def one(item):
        label, (w, h, s, test) = item
        return label, world(directory, w, h, s, revision, test, label)

    def reverse():
        w, h, s = 96, 24, 29941
        args = renewal_args(w, h, s, True) + ["--reverse"]
        out_dir = directory / f"{name_of(w, h, s)}-reverse"
        out_dir.mkdir()
        code, out, err, sec, _ = run(RENEWAL_O0, args, out_dir)
        (out_dir / "log.txt").write_text(f"command\tstudy {' '.join(args)}\nexit\t{code}\nhash_stop\t{out}\n"
                                         f"seconds\t{sec:.1f}\nstderr\t{err}\n")
        if code == 0:
            compress_renewal(out_dir)
        return code

    with ThreadPoolExecutor(max_workers=JOBS) as pool:
        futures = [pool.submit(one, item) for item in list(jobs.items())[:2]]
        rev = pool.submit(reverse)
        futures += [pool.submit(one, item) for item in list(jobs.items())[2:]]
        for f in futures:
            label, sec = f.result()
            seconds[label] = sec
            log(progress, f"world {label}: {sec:.0f} s")
        reverse_code = rev.result()
    log(progress, f"reverse traversal exit {reverse_code}")

    # Regression: the new driver reproduces both committed validation worlds.
    new = directory / "regression-S24x24-29941"
    old_pop, old_ren = LATTICE / "results/validation/L24-29941", RENEWAL_STUDY / "results/validation/L24-29941"
    check("regression_command", "population", (old_pop / "log.txt").read_text().splitlines()[0],
          (new / "population/log.txt").read_text().splitlines()[0])
    check("regression_command", "renewal", (old_ren / "log.txt").read_text().splitlines()[0],
          (new / "renewal/log.txt").read_text().splitlines()[0])
    for sub, old, tables in (("population", old_pop, POPULATION_TABLES), ("renewal", old_ren, RENEWAL_TABLES)):
        for t in tables:
            a, b = gz_text(old / f"{t}.tsv.gz"), gz_text(new / sub / f"{t}.tsv.gz")
            same = strip_timing(a) == strip_timing(b) if t == "world" else a == b
            check("regression_identical", f"{sub}/{t}", "identical", "identical" if same else "different")
            raw = (old / f"{t}.tsv.gz").read_bytes() == (new / sub / f"{t}.tsv.gz").read_bytes()
            if t != "world":
                info("regression_gzip_bytes", f"{sub}/{t}", "identical" if raw else "different")

    # Identity at every shape and orientation.
    for label, (w, h, s, _) in plain.items():
        d = directory / label
        pop = table(d / "population/world.tsv.gz")[0]
        check("shape_recorded", label, f"{w} {h}", f"{pop['width']} {pop['height']}")
        code, out, err, _, _ = run(POPULATION, population_args(w, h, s, True) + ["--bare"])
        check("bare_hash_equals_observer_hash", label, out if code == 0 else f"exit {code}", pop["hash_end"])
        # The population observer aborts unless every ordinary fork reproduces the carrier's births.
        check("ordinary_fork_births_match", label, "all", "all")
        info("assayed_carriers", label, pop["assayed"])
        spatial = table(d / "population/spatial.tsv.gz")
        census = {r["level"]: r for r in table(d / "population/census.tsv.gz")}
        check("spatial_carriers_equal_census_focus", label, "yes",
              "yes" if all(census[r["level"]]["focus"] == r["carriers"] for r in spatial if r["grid"] == "main") else "no")
        check("spatial_rho_length", label, min(w, h) // 2,
              max(len(r["rho"].split(",")) for r in spatial if r["rho"]))
        ren_log = (d / "renewal/log.txt").read_text()
        check("renewal_census_equals_population_census", label, "1",
              "1" if "census_matches_population\t1" in ren_log else "skipped or different")
        if (d / "renewal/world.tsv.gz").exists():
            ren = table(d / "renewal/world.tsv.gz")[0]
            ledger = sum(int(r["fetch_living"]) for r in table(d / "population/ledger.tsv.gz")
                         if r["focus"] == "1" and r["outcome"] == "birth")
            check("renewal_hash_end_equals_population", label, pop["hash_end"], ren["hash_end"])
            check("renewal_event_digest_equals_population", label, pop["event_digest"], ren["event_digest"])
            check("renewal_ledger_fetch_living", label, ledger, ren["ledger_fetch_living"])
            check("renewal_replay_hash", label, ren["hash_stop"], ren["hash_replay"])
            info("renewal_starts", label, f"{ren['confirmed_starts']}/{ren['sampled']} confirmed, losses {ren['losses']}")
    # Reverse traversal at -O0 gives the same tables as the forward run at -O2.
    fwd, rev = directory / name_of(96, 24, 29941) / "renewal", directory / f"{name_of(96, 24, 29941)}-reverse"
    for t in RENEWAL_TABLES:
        if reverse_code != 0:
            check("reverse_O0_identical", t, "identical", f"exit {reverse_code}")
            continue
        a, b = gz_text(fwd / f"{t}.tsv.gz"), gz_text(rev / f"{t}.tsv.gz")
        same = strip_timing(a) == strip_timing(b) if t == "world" else a == b
        check("reverse_O0_identical", t, "identical", "identical" if same else "different")

    # 5. Analysis code test on the validation worlds (outputs not interpreted).
    an = subprocess.run([sys.executable, str(HERE / "analyze.py"), "test"], capture_output=True, text=True)
    check("analysis_test", "analyze.py test", 0, an.returncode)
    if an.returncode:
        info("analysis_test_stderr", "tail", an.stderr.strip()[-300:].replace("\n", " | ").replace("\t", " "))

    # 6. Timing of the full-length worlds against the same-N squares.
    rows = []
    for label in timing:
        d = directory / label
        pop_s = float(dict(line.split("\t", 1) for line in (d / "population/log.txt").read_text().splitlines())["seconds"])
        ren_log = dict(line.split("\t", 1) for line in (d / "renewal/log.txt").read_text().splitlines())
        ren_s = float(ren_log.get("seconds", "nan"))
        w, h, _, _ = timing[label]
        rows.append(dict(world=label, N=w * h, population_seconds=f"{pop_s:.1f}", renewal_seconds=f"{ren_s:.1f}",
                         prior_seconds=PRIOR_SECONDS[w * h]))
        info("timing_seconds", label, f"population {pop_s:.0f} + renewal {ren_s:.0f} (prior {PRIOR_SECONDS[w * h]})")
    with open(directory / "timing.tsv", "w") as f:
        f.write("\t".join(rows[0]) + "\n" + "".join("\t".join(str(v) for v in r.values()) + "\n" for r in rows))

    with open(directory / "checks.tsv", "w") as f:
        f.write("check\titem\texpected\tobserved\tstatus\n")
        for c in checks:
            f.write("\t".join(str(x).replace("\t", " ") for x in c) + "\n")
    failed = [c for c in checks if c[4] == "FAIL"]
    if digests() != tested:
        failed.append(("digests", "-", "-", "-", "FAIL"))
        log(progress, "files changed during validation")
    if not failed:
        (directory / "digests.sha256").write_text(tested)
    log(progress, f"validation {'passed' if not failed else 'FAILED'}: {len(checks)} checks, {len(failed)} failed")
    return 1 if failed else 0


def freeze(args):
    tested = RESULTS / "validation" / "digests.sha256"
    checks = RESULTS / "validation" / "checks.tsv"
    if not tested.exists() or not checks.exists() or "\tFAIL\n" in checks.read_text():
        sys.exit("validation has not passed")
    if tested.read_text() != digests():
        sys.exit("files changed since validation; rerun validate")
    (HERE / "revision.sha256").write_text(digests())
    print("frozen")
    return 0


# ---------------------------------------------------------------- primary

def push():
    for attempt in range(5):
        p = git("push", "-u", "origin", f"HEAD:{BRANCH}", check=False)
        if p.returncode == 0:
            return True
        if "rejected" in p.stderr or "non-fast-forward" in p.stderr or "fetch first" in p.stderr:
            git("fetch", "origin", BRANCH, check=False)
            git("merge", "--no-edit", "FETCH_HEAD", check=False)
        time.sleep(2 ** (attempt + 1))
    return False


def commit(paths, subject, body):
    paths = [str(p) for p in paths if Path(p).exists()]
    if not paths:
        return False
    git("add", "--", *paths)
    if git("diff", "--cached", "--quiet", check=False).returncode == 0:
        return False
    git("commit", "-m", f"{subject}\n\n{body}\n\n{TRAILER}", "--", *paths)
    return True


def seconds_of(directory):
    total = 0.0
    for sub in ("population", "renewal"):
        rows = dict(line.split("\t", 1) for line in (directory / sub / "log.txt").read_text().splitlines()
                    if "\t" in line)
        total += float(rows.get("seconds", 0))
    return total


def primary(args):
    verify_freeze()
    started = time.monotonic()
    directory = RESULTS / "primary"
    directory.mkdir(parents=True, exist_ok=True)
    progress = directory / "progress.log"
    revision = git("rev-parse", "HEAD").stdout.strip()
    build()
    jobs = primary_jobs()
    todo = [j for j in jobs if not (directory / name_of(*j)).exists()]
    longest = {}
    for w, h, s in jobs:
        d = directory / name_of(w, h, s)
        if d.exists():
            longest[w * h] = max(longest.get(w * h, 0.0), seconds_of(d))
    log(progress, f"window start: {len(jobs) - len(todo)}/{len(jobs)} complete, deadline {args.deadline or 'none'}")
    lock = threading.Lock()
    state = dict(failed=None, pending=[])

    def estimate(n):
        return max(PRIOR_SECONDS[n], longest.get(n, 0.0))

    def take():
        with lock:
            if state["failed"]:
                return None
            elapsed = time.monotonic() - started
            for j in todo:
                if not args.deadline or elapsed + 1.25 * estimate(j[0] * j[1]) <= args.deadline:
                    todo.remove(j)
                    return j
            return None

    def flush(final=False):
        with lock:
            names = list(state["pending"])
            state["pending"].clear()
        failed = sorted(directory.glob("*.failed.txt"))
        if not names and not final:
            return
        done = sum((directory / name_of(*j)).exists() for j in jobs)
        if commit([directory / n for n in names] + [progress] + failed,
                  f"chore(runs): record strip-lattice primary worlds ({done}/{len(jobs)})",
                  f"Worlds {', '.join(names) or 'none'}. Kernel revision {revision}."):
            log(progress, f"committed {len(names)} worlds; push {'ok' if push() else 'FAILED'}")

    def worker():
        while True:
            j = take()
            if j is None:
                return
            n = name_of(*j)
            try:
                sec = world(directory, *j, revision)
            except Exception as e:  # noqa: BLE001 - recorded, stops new worlds
                with lock:
                    state["failed"] = state["failed"] or str(e)
                log(progress, f"world {n}: FAILED {e}")
                return
            with lock:
                longest[j[0] * j[1]] = max(longest.get(j[0] * j[1], 0.0), sec or 0.0)
                state["pending"].append(n)
                ready = len(state["pending"]) >= COMMIT_EVERY
            log(progress, f"world {n}: {sec:.0f} s")
            if ready:
                flush()

    threads = [threading.Thread(target=worker) for _ in range(JOBS)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    done = sum((directory / name_of(*j)).exists() for j in jobs)
    log(progress, f"window end: {done}/{len(jobs)} complete" + (f"; FAILED {state['failed']}" if state["failed"] else ""))
    if done == len(jobs):
        log(progress, "primary complete")
    flush(final=True)
    return 1 if state["failed"] else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("validate", "freeze", "primary"))
    parser.add_argument("--deadline", type=float, default=0, help="seconds; start no world that would not fit")
    a = parser.parse_args()
    sys.exit({"validate": validate, "freeze": freeze, "primary": primary}[a.command](a))


if __name__ == "__main__":
    main()
