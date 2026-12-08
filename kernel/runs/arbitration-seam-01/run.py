"""Run the arbitration-seam study in resumable windows and archive the worlds in git.

  python3 run.py validate   # frozen sources, rule controls, mirror and translation identity, reproduction under
                            # the coordinate form, identity in every new cell, reverse traversal, analysis test,
                            # timing
  python3 run.py freeze     # write revision.sha256 after validation passed
  python3 run.py primary    # RRR-rank and MMM-rank at 96 x 24 and L24-rank at 24 x 24, seeds 32001-32032,
                            # block A first

Each world runs the patched lattice-size-01 observer (population) and then the patched fetch-renewal-01
observer (renewal) on the same frames, arbitration form, seed and shape. Both take --frames <cell> as in
directional-rules-01 and, for the rank form only, --arbitration rank; under the coordinate key no new argument
is passed, so the commands equal directional-rules-01's. The renewal observer's census must equal the
population observer's census, or the world fails. A world is complete when results/<set>/<name>/ exists; it
is written to a temporary directory and renamed, so a rerun skips complete worlds. The key cells are not run
in the primary set: the committed strip-lattice-01 96 x 24 worlds serve as RRR-key, directional-rules-01's MMM
worlds as MMM-key and the committed 24 x 24 worlds as L24-key, once validation shows that the coordinate form
reproduces them byte for byte.

Primary worlds run on a pool of four workers. With --deadline SECONDS, a worker starts a world only if the
elapsed time plus 1.25 times the estimated cost stays within the deadline; the estimate is the larger of a
prior and the longest completed world of the same shape. Completed worlds are committed in groups and pushed
to the working branch only.

Validation records the digests of the files it tested in results/validation/digests.sha256. The primary
set refuses to run unless revision.sha256 exists, matches the files, and equals those digests, and unless
checks.tsv has no failure.
"""
import argparse
import csv
import difflib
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
BUILD = ROOT / "kernel/build/arbitration-seam"
POPULATION = BUILD / "population/study"
RENEWAL = BUILD / "renewal/study"
RENEWAL_O0 = BUILD / "renewal-O0/study"
CONTROLS = BUILD / "controls"
CONTROLS_V1 = BUILD / "controls-v1"
RESULTS = HERE / "results"
LATTICE = ROOT / "kernel/runs/lattice-size-01"
RENEWAL_STUDY = ROOT / "kernel/runs/fetch-renewal-01"
STRIP = ROOT / "kernel/runs/strip-lattice-01"
DIRECTIONAL = ROOT / "kernel/runs/directional-rules-01"
SOURCES = (LATTICE, RENEWAL_STUDY, STRIP, DIRECTIONAL)
OWN = tuple(f"kernel/runs/arbitration-seam-01/{n}" for n in (
    "Makefile", "analyze.py", "controls.cpp", "population.cpp.patch", "protocol.md", "renewal.cpp.patch", "run.py",
    "vm.cpp.patch", "vm.hpp.patch")) + ("docs/research/arbitration-seam-rq.md",)
POPULATION_TABLES = ("world", "timepoints", "filtered", "bedau", "collapsed", "assays", "ledger", "census", "spatial")
RENEWAL_TABLES = ("world", "census", "starts", "renewals", "providers")
FRAME_CELLS = ("RRR", "RRM", "RMR", "RMM", "MRR", "MRM", "MMR", "MMM")   # bearing, placement, arbitration
# New cells: frames, arbitration form, width, height.
NEW = {"RRR-rank": ("RRR", "rank", 96, 24), "MMM-rank": ("MMM", "rank", 96, 24), "L24-rank": ("RRR", "rank", 24, 24)}
SQUARE_N = (576, 1024, 2304, 4096)        # as strip-lattice-01: t = N, the other filters as sensitivity
FILTERS = (576, 1024, 2304, 4096)
TEST_FILTERS = (36, 64, 144, 256)         # the same divided by 16, for 65,536-tick validation worlds
HORIZON = 1 << 22
ARM = ["--arm", "read_fetch", "--reclamation", "retain"]
EXTENDED = ["--extend", "1024", "65536"]
PRIMARY_GRID = ["--grid", "256", "4096", "12288", "16384"]
TEST_GRID = ["--grid", "16", "256", "768", "1024", "--min-ticks", "65536"]
STOP = {"primary": 16384, "test": 1024}
SEEDS = range(32001, 32033)
BLOCK_A = range(32001, 32017)
VALIDATION_SEEDS = range(29941, 29945)
JOBS, COMMIT_EVERY = 4, 6
PRIOR_SECONDS = {(96, 24): 1400, (24, 24): 300}   # directional-rules-01: 903-1,352 s; 24 x 24 about 270-300 s
BRANCH = "claude/modest-heisenberg-yxcapn"
TRAILER = ("Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n"
           "Claude-Session: https://claude.ai/code/session_01DBZ8oYtJbiWRCbMfECjjmp")
MIRROR_COUNTS = ("births", "jumps", "reads", "turns", "contests", "seam_contests")


# ---------------------------------------------------------------- arguments

def population_args(frames, form, seed, test=False, width=96, height=24):
    """strip-lattice-01's population arguments for a W x H world, then --frames, then the rank form."""
    filters = TEST_FILTERS if test else FILTERS
    t = filters[SQUARE_N.index(width * height)]
    others = ",".join(str(x) for x in filters if x != t)
    if test:
        window = ["--filter", str(t), "16", "1024", "--sensitivity", others, "--horizon", str(1 << 16)]
        extend = ["--extend", "64", "4096"]
    else:
        window = ["--filter", str(t), "256", "16384", "--sensitivity", others, "--horizon", str(HORIZON)]
        extend = EXTENDED
    return (["--size", str(width), str(height)] + window + ARM + extend + ["--seed", str(seed)] +
            ["--frames", frames] + (["--arbitration", "rank"] if form == "rank" else []))


def renewal_args(frames, form, seed, test=False, width=96, height=24):
    return (["--size", str(width), str(height)] + (TEST_GRID if test else PRIMARY_GRID) + ["--seed", str(seed)] +
            ["--frames", frames] + (["--arbitration", "rank"] if form == "rank" else []))


def primary_jobs():
    """Block A before block B; within a block two seeds at a time, every new cell for each."""
    jobs = []
    for block in (BLOCK_A, [s for s in SEEDS if s not in BLOCK_A]):
        seeds = list(block)
        for i in range(0, len(seeds), 2):
            jobs += [(cell, s) for s in seeds[i:i + 2] for cell in NEW]
    return jobs


def name_of(cell, seed):
    return f"{cell}-{seed}"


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
    """This study's files and every file frozen by the four source studies."""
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


def log_fields(path):
    return dict(line.split("\t", 1) for line in path.read_text().splitlines() if "\t" in line)


# ---------------------------------------------------------------- one world

def world(directory, name, frames, form, seed, revision, test=False, width=96, height=24):
    """Run the population and renewal observers for one world into directory/<name>. Returns seconds, or
    None if the world was already complete. Raises on any failure, after writing <name>.failed.txt."""
    dest = directory / name
    if dest.exists():
        return None
    directory.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f".tmp-{name}-", dir=directory))
    try:
        pop, ren = tmp / "population", tmp / "renewal"
        pop.mkdir()
        ren.mkdir()
        args = population_args(frames, form, seed, test, width, height)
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
            args = renewal_args(frames, form, seed, test, width, height)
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
    # 1. Frozen sources: the reference VM, both observers and directional-rules-01's patches match the four
    # source studies' digests. A source study's brief may later gain a header sentence recording its
    # results: such a brief must have the frozen digest at its study's freeze commit and differ since only
    # in the "**Agreed" line.
    for source in SOURCES:
        frozen_at = git("log", "-1", "--format=%H", "--", str((source / "revision.sha256").relative_to(ROOT))).stdout.strip()
        for n, v in read_digests(source / "revision.sha256").items():
            current = hashlib.sha256((ROOT / n).read_bytes()).hexdigest()
            if current == v or not n.startswith("docs/research/"):
                check("frozen_source", f"{source.name}: {n}", v, current)
                continue
            old = git("show", f"{frozen_at}:{n}").stdout
            check("frozen_source_brief_at_freeze", f"{n} at {frozen_at[:7]}", v, hashlib.sha256(old.encode()).hexdigest())
            changed = [line for line in difflib.unified_diff(old.splitlines(), (ROOT / n).read_text().splitlines(),
                                                              lineterm="", n=0)
                       if line[:1] in "+-" and not line.startswith(("+++", "---"))]
            check("frozen_source_brief_header_only", n, "yes",
                  "yes" if changed and all(line[1:].startswith("**Agreed") for line in changed) else "no")
    build()

    # 3. Rule controls on the patched VM; key-form hashes equal directional-rules-01's, the all-reference
    # key hash equals the reference VM's, and all sixteen hashes are distinct.
    code, out, err, _, _ = run(CONTROLS, [])
    (directory / "controls.tsv").write_text(out + "\n")
    check("controls_exit", "controls", 0, code)
    for line in out.splitlines():
        f = line.split("\t")
        if f[0] == "control":
            check(f"rule_{f[1]}", f[2], f[3], f[4])
    patched = {(f[1], f[2]): f[3:] for f in (line.split("\t") for line in out.splitlines()) if f[0] == "hash"}
    committed = {f[1]: f[2:] for f in (line.split("\t") for line in
                                       (DIRECTIONAL / "results/validation/controls.tsv").read_text().splitlines())
                 if f[0] == "hash"}
    for cell in FRAME_CELLS:
        check("hash_key_equals_directional_rules", cell, " ".join(committed.get(cell, ["missing"])),
              " ".join(patched.get((cell, "key"), ["missing"])))
    code, out, err, _, _ = run(CONTROLS_V1, [])
    (directory / "controls-v1.tsv").write_text(out + "\n")
    v1 = {(f[1], f[2]): f[3:] for f in (line.split("\t") for line in out.splitlines()) if f[0] == "hash"}
    check("hash_all_reference_key_equals_v1", "tick 0 and 512", " ".join(v1.get(("RRR", "key"), ["missing"])),
          " ".join(patched.get(("RRR", "key"), ["missing"])))
    # Both observers, built on the patched VM, reproduce their committed controls and fixtures.
    code, out, err, _, _ = run(POPULATION, ["--controls"])
    (directory / "population-controls.tsv").write_text(out + "\n")
    check("population_controls_as_committed", "controls.tsv", "identical",
          "identical" if code == 0 and out + "\n" == (LATTICE / "results/validation/controls.tsv").read_text() else f"exit {code}")
    code, out, err, _, _ = run(RENEWAL, ["--fixtures"])
    (directory / "renewal-fixtures.tsv").write_text(out + "\n")
    committed_fixtures = (RENEWAL_STUDY / "results/validation/fixtures.tsv").read_text()
    check("renewal_fixtures_as_committed", "fixtures.tsv", "identical",
          "identical" if code == 0 and out.strip() == committed_fixtures.strip() else f"exit {code}")

    # 4. Mirror identity under the rank form: every frame set on 96 x 24 against its complement on 24 x 96.
    code, out, err, _, _ = run(CONTROLS, ["mirror"])
    (directory / "mirror.tsv").write_text(out + "\n")
    check("mirror_exit", "controls mirror", 0, code)
    rows = list(csv.DictReader(out.splitlines(), delimiter="\t")) if code == 0 else []
    check("mirror_cells", "count", len(FRAME_CELLS), len(rows))
    for r in rows:
        check("mirror_identity_ticks", f"{r['cell']} vs {r['complement']}", r["ticks"], r["ticks_equal"])
        check("mirror_mechanisms_exercised", r["cell"], "all > 0",
              "all > 0" if all(int(r[k]) > 0 for k in MIRROR_COUNTS) else " ".join(f"{k}={r[k]}" for k in MIRROR_COUNTS))

    # 5. Translation identity: holds at every tick under the rank form and fails under the key.
    code, out, err, _, _ = run(CONTROLS, ["translate"])
    (directory / "translate.tsv").write_text(out + "\n")
    check("translate_exit", "controls translate", 0, code)
    rows = list(csv.DictReader(out.splitlines(), delimiter="\t")) if code == 0 else []
    check("translate_rows", "count", 2 * len(FRAME_CELLS) * 6, len(rows))
    for r in rows:
        item = f"{r['form']} {r['cell']} shift ({r['dx']}, {r['dy']})"
        if r["form"] == "rank":
            check("translate_identity_rank", item, r["ticks"], r["ticks_equal"])
            check("translate_seam_contests_rank", item, "> 0", "> 0" if int(r["seam_contests"]) > 0 else r["seam_contests"])
        else:
            check("translate_detects_key_seam", item, "fails", "fails" if int(r["ticks_equal"]) < int(r["ticks"]) else "holds")
            info("translate_key_ticks_equal", item, r["ticks_equal"])

    # 2, 6-9. Worlds: reproduction under the coordinate form (directional-rules-01's validation worlds in every
    # frame cell, its primary world MMM-32001 at the full horizon, and L24-29941), full-horizon timing worlds
    # in the new cells, and every new cell at the validation seeds.
    full = {"regression-MMM-32001": ("MMM", "key", 32001, False, 96, 24),
            "timing-RRR-rank-29941": ("RRR", "rank", 29941, False, 96, 24),
            "timing-MMM-rank-29941": ("MMM", "rank", 29941, False, 96, 24),
            "timing-L24-rank-29941": ("RRR", "rank", 29941, False, 24, 24)}
    regression = {"regression-L24-29941": ("RRR", "key", 29941, True, 24, 24)}
    keyed = {f"key-{c}-{s}": (c, "key", s, True, 96, 24) for s in VALIDATION_SEEDS for c in FRAME_CELLS}
    plain = {name_of(cell, s): (f, form, s, True, w, h) for s in VALIDATION_SEEDS for cell, (f, form, w, h) in NEW.items()}
    jobs = {**full, **regression, **plain, **keyed}
    seconds = {}
    reverse_name = name_of("MMM-rank", 29941)

    def one(item):
        label, (frames, form, s, test, w, h) = item
        return label, world(directory, label, frames, form, s, revision, test, w, h)

    def reverse():
        a = renewal_args("MMM", "rank", 29941, True) + ["--reverse"]
        out_dir = directory / f"{reverse_name}-reverse"
        out_dir.mkdir()
        code, out, err, sec, _ = run(RENEWAL_O0, a, out_dir)
        (out_dir / "log.txt").write_text(f"command\tstudy {' '.join(a)}\nexit\t{code}\nhash_stop\t{out}\n"
                                         f"seconds\t{sec:.1f}\nstderr\t{err}\n")
        if code == 0:
            compress_renewal(out_dir)
        return code

    with ThreadPoolExecutor(max_workers=JOBS) as pool:
        items = list(jobs.items())
        futures = [pool.submit(one, item) for item in items[:len(full)]]
        rev = pool.submit(reverse)
        futures += [pool.submit(one, item) for item in items[len(full):]]
        for f in futures:
            label, sec = f.result()
            seconds[label] = sec
            log(progress, f"world {label}: {sec:.0f} s")
        reverse_code = rev.result()
    log(progress, f"reverse traversal exit {reverse_code}")

    # 2. Reproduction: the coordinate form reproduces committed worlds byte for byte.
    def reproduce(label, new, old_pop, old_ren, suffix=""):
        for sub, old in (("population", old_pop), ("renewal", old_ren)):
            committed_command = (old / "log.txt").read_text().splitlines()[0]
            check("key_command", f"{label} {sub}", committed_command + suffix,
                  (new / sub / "log.txt").read_text().splitlines()[0])
        for sub, old, tables in (("population", old_pop, POPULATION_TABLES), ("renewal", old_ren, RENEWAL_TABLES)):
            for t in tables:
                a, b = gz_text(old / f"{t}.tsv.gz"), gz_text(new / sub / f"{t}.tsv.gz")
                same = strip_timing(a) == strip_timing(b) if t == "world" else a == b
                check("key_tables_identical", f"{label} {sub}/{t}", "identical", "identical" if same else "different")
                if t != "world":
                    raw = (old / f"{t}.tsv.gz").read_bytes() == (new / sub / f"{t}.tsv.gz").read_bytes()
                    check("key_archive_bytes_identical", f"{label} {sub}/{t}", "identical", "identical" if raw else "different")
        for sub, key in (("population", "hash_end"), ("renewal", "hash_stop")):
            check("key_hash", f"{label} {sub}", log_fields((old_pop if sub == "population" else old_ren) / "log.txt")[key],
                  log_fields(new / sub / "log.txt")[key])

    reproduce("L24-29941", directory / "regression-L24-29941", LATTICE / "results/validation/L24-29941",
              RENEWAL_STUDY / "results/validation/L24-29941", " --frames RRR")
    old = DIRECTIONAL / "results/primary/MMM-32001"
    reproduce("MMM-32001", directory / "regression-MMM-32001", old / "population", old / "renewal")
    for s in VALIDATION_SEEDS:
        for c in FRAME_CELLS:
            old = DIRECTIONAL / f"results/validation/{name_of(c, s)}"
            reproduce(name_of(c, s), directory / f"key-{c}-{s}", old / "population", old / "renewal")

    # 6. Identity in every new cell.
    for label, (frames, form, s, _, w, h) in plain.items():
        d = directory / label
        pop = table(d / "population/world.tsv.gz")[0]
        check("shape_recorded", label, f"{w} {h}", f"{pop['width']} {pop['height']}")
        code, out, err, _, _ = run(POPULATION, population_args(frames, form, s, True, w, h) + ["--bare"])
        check("bare_hash_equals_observer_hash", label, out if code == 0 else f"exit {code}", pop["hash_end"])
        # The population observer aborts unless every ordinary fork reproduces the carrier's births.
        check("ordinary_fork_births_match", label, "all", "all")
        info("assayed_carriers", label, pop["assayed"])
        spatial = table(d / "population/spatial.tsv.gz")
        census = {r["level"]: r for r in table(d / "population/census.tsv.gz")}
        check("spatial_carriers_equal_census_focus", label, "yes",
              "yes" if all(census[r["level"]]["focus"] == r["carriers"] for r in spatial if r["grid"] == "main") else "no")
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
        # The rank form changes the dynamics, not only the configuration word of the hash: the census
        # differs from the same seed under the key (information only).
        key_dir = (directory / f"key-{frames}-{s}" if (w, h) == (96, 24) else
                   directory / "regression-L24-29941" if s == 29941 else LATTICE / f"results/validation/L24-{s}")
        key_census = gz_text((key_dir / "population" if (key_dir / "population").is_dir() else key_dir) / "census.tsv.gz")
        info("census_differs_from_key", label,
             "differs" if key_census != gz_text(d / "population/census.tsv.gz") else "identical")

    # 7. Reverse traversal at -O0 gives the same tables as the forward run at -O2.
    fwd, rev = directory / reverse_name / "renewal", directory / f"{reverse_name}-reverse"
    for t in RENEWAL_TABLES:
        if reverse_code != 0:
            check("reverse_O0_identical", t, "identical", f"exit {reverse_code}")
            continue
        a, b = gz_text(fwd / f"{t}.tsv.gz"), gz_text(rev / f"{t}.tsv.gz")
        same = strip_timing(a) == strip_timing(b) if t == "world" else a == b
        check("reverse_O0_identical", t, "identical", "identical" if same else "different")

    # 8. Analysis code test on the validation worlds (outputs not interpreted).
    an = subprocess.run([sys.executable, str(HERE / "analyze.py"), "test"], capture_output=True, text=True)
    check("analysis_test", "analyze.py test", 0, an.returncode)
    if an.returncode:
        info("analysis_test_stderr", "tail", an.stderr.strip()[-300:].replace("\n", " | ").replace("\t", " "))

    # 9. Timing of the full-horizon worlds against the committed key worlds.
    rows = []
    committed_96 = sum(float(log_fields(DIRECTIONAL / f"results/primary/MMM-32001/{sub}/log.txt")["seconds"])
                       for sub in ("population", "renewal"))
    committed_24 = (float(log_fields(LATTICE / "results/primary/L24-32001/log.txt")["seconds"]) +
                    float(log_fields(RENEWAL_STUDY / "results/primary/L24-32001/log.txt")["seconds"]))
    for label, (_, _, _, _, w, h) in full.items():
        d = directory / label
        pop_s = float(log_fields(d / "population/log.txt")["seconds"])
        ren_s = float(log_fields(d / "renewal/log.txt").get("seconds", "nan"))
        ref_name, ref_s = ("MMM-32001", committed_96) if (w, h) == (96, 24) else ("L24-32001", committed_24)
        rows.append(dict(world=label, population_seconds=f"{pop_s:.1f}", renewal_seconds=f"{ren_s:.1f}",
                         total_seconds=f"{pop_s + ren_s:.1f}", committed_world=ref_name, committed_seconds=f"{ref_s:.1f}"))
        info("timing_seconds", label, f"population {pop_s:.0f} + renewal {ren_s:.0f} (committed {ref_name} {ref_s:.0f})")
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
    return sum(float(log_fields(directory / sub / "log.txt").get("seconds", 0)) for sub in ("population", "renewal"))


def shape_of(cell):
    return NEW[cell][2], NEW[cell][3]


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
    for j in jobs:
        if (directory / name_of(*j)).exists():
            shape = shape_of(j[0])
            longest[shape] = max(longest.get(shape, 0.0), seconds_of(directory / name_of(*j)))
    log(progress, f"window start: {len(jobs) - len(todo)}/{len(jobs)} complete, deadline {args.deadline or 'none'}")
    lock = threading.Lock()
    state = dict(failed=None, pending=[], longest=longest)

    def take():
        with lock:
            if state["failed"]:
                return None
            elapsed = time.monotonic() - started
            for i, j in enumerate(todo):
                shape = shape_of(j[0])
                cost = 1.25 * max(PRIOR_SECONDS[shape], state["longest"].get(shape, 0.0))
                if not args.deadline or elapsed + cost <= args.deadline:
                    return todo.pop(i)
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
                  f"chore(runs): record arbitration-seam primary worlds ({done}/{len(jobs)})",
                  f"Worlds {', '.join(names) or 'none'}. Kernel revision {revision}."):
            log(progress, f"committed {len(names)} worlds; push {'ok' if push() else 'FAILED'}")

    def worker():
        while True:
            j = take()
            if j is None:
                return
            n = name_of(*j)
            frames, form, w, h = NEW[j[0]]
            try:
                sec = world(directory, n, frames, form, j[1], revision, False, w, h)
            except Exception as e:  # noqa: BLE001 - recorded, stops new worlds
                with lock:
                    state["failed"] = state["failed"] or str(e)
                log(progress, f"world {n}: FAILED {e}")
                return
            with lock:
                shape = (w, h)
                state["longest"][shape] = max(state["longest"].get(shape, 0.0), sec or 0.0)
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
