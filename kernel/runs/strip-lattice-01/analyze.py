"""Classification, verdicts and descriptive tables of strip-lattice-01 (protocol.md).

  python3 analyze.py primary   # results/primary -> results/analysis
  python3 analyze.py test      # results/validation worlds -> results/validation/test-analysis (code test only)

Per-world endpoints come from the frozen analysis code of the two source studies. E1-E3 and the
population descriptives use lattice-size-01's World and world_endpoints, imported unchanged; only its
filter lookup is given the world's N, because that lookup keys t = N by side length. F1, F5 and the
renewal descriptives use fetch-renewal-01's per-world definitions, copied from its load(). The
references are the committed per-world tables of both studies, unchanged. Only the Python standard
library is used.
"""
import argparse
import csv
import gzip
import importlib.util
import math
import random
import re
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESULTS = HERE / "results"
LATTICE = ROOT / "kernel/runs/lattice-size-01"
RENEWAL = ROOT / "kernel/runs/fetch-renewal-01"
NAN = float("nan")
SEED = 20261201
UNREACHED_LIMIT = 0.10
SQUARE_N = (576, 1024, 2304, 4096)
SHAPES = ("48x12", "96x24", "128x32")
ORIENTATION = "24x96"
# Strip -> (M, R): the square with the same N and the rival square.
REFERENCES = {"48x12": (24, 48), "96x24": (48, 24), "128x32": (64, 32)}
GENOTYPE = ("E1", "E2", "E3")
RELATIONSHIP = ("F5", "F1")
ENDPOINTS = GENOTYPE + RELATIONSHIP
BEYOND = ("Beyond M", "Beyond R")
SETTINGS = {
    "primary": dict(source=RESULTS / "primary", out=RESULTS / "analysis", lattice="primary", t=1024, t_long=4096,
                    references_e=LATTICE / "results/analysis/worlds.tsv",
                    references_f=RENEWAL / "results/analysis/worlds.tsv",
                    generations=12288 - 4096, block_a=range(32001, 32017), bootstrap=10_000),
    "test": dict(source=RESULTS / "validation", out=RESULTS / "validation/test-analysis", lattice="test", t=64, t_long=256,
                 references_e=LATTICE / "results/validation/test-analysis/worlds.tsv",
                 references_f=RENEWAL / "results/validation/test-analysis/worlds.tsv",
                 generations=768 - 256, block_a=range(29941, 29943), bootstrap=500),
}


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ls = load_module("lattice_size_analyze", LATTICE / "analyze.py")
mean, median, percentile = ls.mean, ls.median, ls.percentile


# ---------------------------------------------------------------- loading

def table(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return NAN


def population(directory, lcfg):
    """lattice-size-01's per-world endpoints; t = N is looked up from N instead of the side length."""
    info = table(directory / "world.tsv.gz")[0]
    n = int(info["width"]) * int(info["height"])
    frozen = ls.t_n
    ls.t_n = lambda cfg, size: cfg["filters"][SQUARE_N.index(n)]
    try:
        return ls.world_endpoints(ls.World(directory, lcfg), lcfg)
    finally:
        ls.t_n = frozen


def renewal(directory, cfg):
    """fetch-renewal-01's per-world definitions (copied from its load()); undefined if not run."""
    keys = ("sampled", "confirmed", "window_records", "F1", "F2", "F3", "F3_starts", "F4", "F5", "max_depth",
            "depth_capped", "truncated", "handoff_share", "depth1", "depth2", "losses", "renewal_seconds")
    if not (directory / "world.tsv.gz").exists():
        return dict({k: NAN for k in keys}, renewal_status="skipped"), []
    w = table(directory / "world.tsv.gz")[0]
    n = int(w["confirmed_starts"])

    def f(x):
        v = float(x)
        return NAN if v in (-1.0, -9.0) else v

    row = dict(renewal_status=w["status"], sampled=int(w["sampled"]), confirmed=n, window_records=int(w["window_records"]),
               F1=f(w["F1"]) if n else NAN, F2=f(w["F2"]) if n else NAN,
               F3=float(w["F3"]) if int(w["F3_starts"]) else NAN, F3_starts=int(w["F3_starts"]),
               F4=f(w["kin_share"]) if int(w["window_records"]) else NAN,
               F5=int(w["window_records"]) / cfg["generations"], max_depth=int(w["max_depth"]),
               depth_capped=int(w["depth_capped"]), truncated=int(w["truncated"]),
               handoff_share=int(w["handoff_starts"]) / n if n else NAN, depth1=int(w["depth1"]),
               depth2=int(w["depth2"]), losses=int(w["losses"]),
               renewal_seconds=float(w["pass1_seconds"]) + float(w["pass2_seconds"]))
    return row, table(directory / "starts.tsv.gz")


def load(cfg):
    lcfg = ls.SETTINGS[cfg["lattice"]]
    rows, starts = [], []
    for d in sorted(cfg["source"].iterdir()):
        m = re.fullmatch(r"S(\d+)x(\d+)-(\d+)", d.name)
        if not m or not d.is_dir():
            continue
        width, height, seed = map(int, m.groups())
        shape = f"{width}x{height}"
        row = population(d / "population", lcfg)
        row.pop("size")
        r, st = renewal(d / "renewal", cfg)
        own = dict(world=d.name, shape=shape, width=width, height=height, seed=seed,
                   block="A" if seed in cfg["block_a"] else "B")
        row = dict(own, **{k: v for k, v in row.items() if k not in own}, **r)
        row.update(E1=row[f"E1_t{cfg['t']}"], E2=row[f"E2_t{cfg['t']}"])
        rows.append(row)
        starts += [dict(shape=shape, seed=seed, **s) for s in st]
    return rows, starts


def references(cfg):
    """Reference rows keyed by side length, recomputed from the committed worlds of both source studies
    through this file's loading path. The committed per-world tables are rounded for printing, so each
    recomputed primary endpoint is checked against them at their own precision (lattice-size-01 six
    significant digits, fetch-renewal-01 four). Returns the rows, the check rows and the number of
    differences."""
    lcfg = ls.SETTINGS[cfg["lattice"]]
    f_rows = {(r["size"], r["seed"]): r for r in table(cfg["references_f"])}
    renewal_set = "primary" if cfg["lattice"] == "primary" else "validation"
    out, check, bad = {}, [], 0
    for ref in table(cfg["references_e"]):
        w, size, seed = ref["world"], int(ref["size"]), int(ref["seed"])
        row = population(LATTICE / "results" / lcfg["source"] / w, lcfg)
        row.pop("size")
        r, _ = renewal(RENEWAL / "results" / renewal_set / w, cfg)
        row = dict(row, **r)
        row.update(world=w, size=size, seed=seed, block="A" if seed in cfg["block_a"] else "B",
                   E1=row[f"E1_t{cfg['t']}"], E2=row[f"E2_t{cfg['t']}"])
        fr = f_rows.get((ref["size"], ref["seed"]), {})
        for k in ENDPOINTS:
            committed = ref[f"{k}_t{cfg['t']}"] if k in ("E1", "E2") else ref[k] if k == "E3" else fr.get(k, "missing")
            shown = (ls.fmt if k in GENOTYPE else fmt4)(row[k])
            bad += shown != committed
            check.append(dict(world=w, endpoint=k, recomputed=row[k], shown=shown, committed=committed,
                              same=int(shown == committed)))
        out.setdefault(size, []).append(row)
    return out, check, bad


def fmt4(v):
    """fetch-renewal-01's print format."""
    if isinstance(v, float):
        return "nan" if math.isnan(v) else f"{v:.4g}"
    return str(v)


# ---------------------------------------------------------------- classification

def values(rows, key):
    return [r[key] for r in rows if not math.isnan(r[key])]


def classify(x, m, r, delta, s, bootstrap, seed):
    """The comparative rule: a = (X - M)s, b = (X - R)s, c = (X - (M + R)/2)s with 95% percentile
    bootstrap intervals over worlds, each set resampled independently."""
    out = dict(n_X=len(x), n_M=len(m), n_R=len(r), mean_X=mean(x), mean_M=mean(m), mean_R=mean(r), delta=delta, s=s)
    if not x or not m or not r or s == 0:
        return dict(out, a=NAN, a_lo=NAN, a_hi=NAN, b=NAN, b_lo=NAN, b_hi=NAN, c=NAN, c_lo=NAN, c_hi=NAN,
                    cls="Inconclusive")
    rng = random.Random(seed)
    A, B, C = [], [], []
    for _ in range(bootstrap):
        mx = statistics.fmean(rng.choices(x, k=len(x)))
        mm = statistics.fmean(rng.choices(m, k=len(m)))
        mr = statistics.fmean(rng.choices(r, k=len(r)))
        A.append((mx - mm) * s)
        B.append((mx - mr) * s)
        C.append((mx - (mm + mr) / 2) * s)
    (a_lo, a_hi), (b_lo, b_hi), (c_lo, c_hi) = (percentile(v, 0.025, 0.975) for v in (A, B, C))
    X, M, R = mean(x), mean(m), mean(r)
    if a_lo > delta:
        cls = "Beyond M"
    elif b_hi < -delta:
        cls = "Beyond R"
    elif c_lo > 0:
        cls = "Nearer M"
    elif c_hi < 0:
        cls = "Nearer R"
    else:
        cls = "Inconclusive"
    return dict(out, a=(X - M) * s, a_lo=a_lo, a_hi=a_hi, b=(X - R) * s, b_lo=b_lo, b_hi=b_hi,
                c=(X - (M + R) / 2) * s, c_lo=c_lo, c_hi=c_hi, cls=cls)


def margins(refs):
    out = {}
    for shape, (M, R) in REFERENCES.items():
        for k in ENDPOINTS:
            m, r = mean(values(refs.get(M, []), k)), mean(values(refs.get(R, []), k))
            g = abs(m - r)
            out[(shape, k)] = (g / 4 if not math.isnan(g) else NAN, ls.sign(m - r))
    return out


def reach(rows):
    out = []
    for shape in SHAPES + (ORIENTATION,):
        sub = [r for r in rows if r["shape"] == shape]
        living = [r for r in sub if not r["extinct"]]
        unreached = sum(r["unreached"] for r in living)
        out.append(dict(shape=shape, worlds=len(sub), living=len(living), extinct=sum(r["extinct"] for r in sub),
                        stagnant=sum(r["status"] == "stagnant" for r in sub), unreached=unreached,
                        ext_unreached=sum(r["ext_unreached"] for r in living),
                        renewal_skipped=sum(r["renewal_status"] == "skipped" for r in sub),
                        too_many_unreached=int(bool(living) and unreached / len(living) > UNREACHED_LIMIT)))
    return out


def classes(rows, refs, delta, too_many, cfg, block=None):
    out = []
    for i, shape in enumerate(SHAPES):
        M, R = REFERENCES[shape]
        sub = [r for r in rows if r["shape"] == shape and (block is None or r["block"] == block)]
        for j, k in enumerate(ENDPOINTS):
            d, s = delta[(shape, k)]
            m = [r for r in refs.get(M, []) if block is None or r["block"] == block]
            rr = [r for r in refs.get(R, []) if block is None or r["block"] == block]
            c = classify(values(sub, k), values(m, k), values(rr, k), d, s, cfg["bootstrap"],
                         SEED + 100 * i + j + (0 if block is None else 1000 * (1 + "AB".index(block))))
            if too_many[shape]:
                c["cls"] = "Inconclusive"
            out.append(dict(shape=shape, endpoint=k, M=f"{M}x{M}", R=f"{R}x{R}", block=block or "all",
                            unreached_rule=int(too_many[shape]), **c))
    return out


def loss_check(starts, shapes):
    out = []
    for shape in shapes:
        sub = [x for x in starts if x["shape"] == shape and x["kind"] == "loss"]
        conf = [x for x in sub if x["confirmed"] == "1"]
        out.append(dict(shape=shape, loss_starts=len(sub), confirmed=len(conf),
                        renewed=sum(int(x["depth"]) >= 1 for x in conf),
                        not_renewed=sum(int(x["depth"]) == 0 for x in conf),
                        executor_outlived_provider=sum(x["executor_outlived"] == "1" for x in sub),
                        provider_outlived_or_tied=sum(x["executor_outlived"] == "0" for x in sub)))
    return out


def verdicts(cls_rows, losses):
    get = {(c["shape"], c["endpoint"]): c["cls"] for c in cls_rows}
    bad = ("Nearer R",) + BEYOND
    persistence = [get[(s, k)] for s in SHAPES for k in GENOTYPE]
    if all(c == "Nearer M" for c in persistence):
        p = "Supported"
    elif any(c in bad for c in persistence):
        p = "Not supported"
    else:
        p = "Inconclusive"
    f5 = [get[(s, "F5")] for s in SHAPES]
    f1 = [get[(s, "F1")] for s in SHAPES]
    renewed = sum(x["renewed"] for x in losses if x["shape"] in SHAPES)
    if any(c in bad for c in f5 + f1) or renewed > 0:
        r = "Not supported"
    elif all(c == "Nearer M" for c in f5):
        r = "Supported"
    else:
        r = "Inconclusive"

    def both(shape, want):
        return all(get[(shape, k)] in want for k in ("E2", "E3"))

    short = both("96x24", ("Nearer R", "Beyond R")) and both("128x32", ("Nearer R", "Beyond R"))
    long_ = both("48x12", ("Nearer R",)) and both("96x24", ("Beyond M",))
    other = "Not supported" in (p, r) and not short and not long_
    return [
        dict(verdict="persistence", result=p, detail="; ".join(f"{s} {k}: {get[(s, k)]}" for s in SHAPES for k in GENOTYPE)),
        dict(verdict="relationship", result=r,
             detail="; ".join(f"{s} {k}: {get[(s, k)]}" for s in SHAPES for k in RELATIONSHIP) + f"; renewed loss starts {renewed}"),
        dict(verdict="short_side_like", result=int(short), detail="96x24 and 128x32 Nearer R or Beyond R on E2 and E3"),
        dict(verdict="long_side_like", result=int(long_), detail="48x12 Nearer R and 96x24 Beyond M on E2 and E3"),
        dict(verdict="other_shape_effect", result=int(other), detail="a verdict Not supported and neither label"),
    ]


def orientation(rows, delta, cfg):
    """24 x 96 against 96 x 24 on block A seeds, independent resamples; flagged when the difference
    exceeds 96 x 24's margin and its 95% interval lies beyond it."""
    out = []
    for j, k in enumerate(ENDPOINTS):
        wide = values([r for r in rows if r["shape"] == "96x24" and r["block"] == "A"], k)
        tall = values([r for r in rows if r["shape"] == ORIENTATION and r["block"] == "A"], k)
        d = delta[("96x24", k)][0]
        lo = hi = diff = NAN
        if wide and tall:
            rng = random.Random(SEED + 500 + j)
            diffs = [statistics.fmean(rng.choices(tall, k=len(tall))) - statistics.fmean(rng.choices(wide, k=len(wide)))
                     for _ in range(cfg["bootstrap"])]
            lo, hi = percentile(diffs, 0.025, 0.975)
            diff = mean(tall) - mean(wide)
        beyond = (not math.isnan(diff)) and abs(diff) > d and (lo > d or hi < -d)
        out.append(dict(endpoint=k, kind="genotype" if k in GENOTYPE else "relationship (descriptive)",
                        n_wide=len(wide), n_tall=len(tall), mean_96x24=mean(wide), mean_24x96=mean(tall),
                        diff=diff, lo95=lo, hi95=hi, delta=d, beyond_margin=int(beyond),
                        flagged=int(beyond and k in GENOTYPE)))
    return out


SECONDARY = ("E1", "E2", "E3", "F5", "F1", "E1_t4096", "E2_t4096", "mean_carriers", "mean_share",
             "median_clusters", "median_largest_share", "mean_join_ratio", "median_xi", "xi_censored_fraction",
             "origins_per_generation", "global_losses", "share_fetch_living", "share_fetch_own_reservation_written",
             "E1_ext", "E2_ext", "E3_ext", "P1", "P2", "P3", "P4", "P4_shadow", "F2", "F3", "F4", "handoff_share",
             "max_depth")


def secondary(rows, refs, cfg):
    keys = [k if k != "E1_t4096" else f"E1_t{cfg['t_long']}" for k in SECONDARY]
    keys = [k if k != "E2_t4096" else f"E2_t{cfg['t_long']}" for k in keys]
    groups = [(f"{s}x{s}", refs.get(s, [])) for s in (24, 32, 48, 64)]
    groups += [(shape, [r for r in rows if r["shape"] == shape]) for shape in SHAPES + (ORIENTATION,)]
    out = []
    for i, (label, sub) in enumerate(groups):
        for j, k in enumerate(keys):
            xs = [num(r.get(k)) for r in sub]
            xs = [x for x in xs if not math.isnan(x)]
            lo = hi = NAN
            if xs:
                rng = random.Random(SEED + 2000 + 100 * i + j)
                lo, hi = percentile([statistics.fmean(rng.choices(xs, k=len(xs))) for _ in range(cfg["bootstrap"] // 10)],
                                    0.025, 0.975)
            out.append(dict(set=label, measure=k, n=len(xs), mean=mean(xs), lo95=lo, hi95=hi, median=median(xs)))
    return out


def providers(starts):
    counts = {}
    for x in starts:
        if x["kind"] != "sample" or x["confirmed"] != "1":
            continue
        g = bytes.fromhex(x["provider_genotype"]).decode("latin-1").replace("\0", "0")
        counts.setdefault(g, {s: 0 for s in SHAPES + (ORIENTATION,)})[x["shape"]] += 1
    rows = [dict(provider=g, **v, total=sum(v.values())) for g, v in counts.items()]
    return sorted(rows, key=lambda r: -r["total"])


# ---------------------------------------------------------------- output

def fmt(v):
    if isinstance(v, float):
        return "nan" if math.isnan(v) else f"{v + 0.0:.4g}"
    return str(v)


def write(path, rows, columns=None):
    if not rows:
        path.write_text("")
        return
    columns = columns or list(rows[0])
    with open(path, "w") as f:
        f.write("\t".join(columns) + "\n")
        for r in rows:
            f.write("\t".join(fmt(r.get(c, "")) for c in columns) + "\n")


def md_table(rows, columns):
    lines = ["| " + " | ".join(columns) + " |", "| " + " | ".join("---" for _ in columns) + " |"]
    lines += ["| " + " | ".join(fmt(r.get(c, "")) for c in columns) + " |" for r in rows]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("set", choices=tuple(SETTINGS))
    cfg = SETTINGS[parser.parse_args().set]
    cfg["out"].mkdir(parents=True, exist_ok=True)
    refs, rep, bad = references(cfg)
    write(cfg["out"] / "reproduce.tsv", rep)
    if bad:
        raise SystemExit(f"{bad} reference endpoint values differ from the committed tables")
    rows, starts = load(cfg)
    write(cfg["out"] / "worlds.tsv", rows)
    rch = reach(rows)
    write(cfg["out"] / "reach.tsv", rch)
    too_many = {r["shape"]: r["too_many_unreached"] for r in rch}
    delta = margins(refs)
    write(cfg["out"] / "margins.tsv",
          [dict(shape=s, endpoint=k, M=f"{REFERENCES[s][0]}x{REFERENCES[s][0]}", R=f"{REFERENCES[s][1]}x{REFERENCES[s][1]}",
                delta=delta[(s, k)][0], s=delta[(s, k)][1]) for s in SHAPES for k in ENDPOINTS])
    cls = classes(rows, refs, delta, too_many, cfg)
    write(cfg["out"] / "classes.tsv", cls)
    blocks = classes(rows, refs, delta, too_many, cfg, "A") + classes(rows, refs, delta, too_many, cfg, "B")
    write(cfg["out"] / "classes-blocks.tsv", blocks)
    losses = loss_check(starts, SHAPES + (ORIENTATION,))
    write(cfg["out"] / "losses.tsv", losses)
    ver = verdicts(cls, losses)
    write(cfg["out"] / "verdicts.tsv", ver)
    ori = orientation(rows, delta, cfg)
    write(cfg["out"] / "orientation.tsv", ori)
    sec = secondary(rows, refs, cfg)
    write(cfg["out"] / "secondary.tsv", sec)
    write(cfg["out"] / "providers.tsv", providers(starts))
    summary = ["# strip-lattice-01 analysis", "", "Generated by analyze.py; see protocol.md for the rules.", "",
               "## Verdicts", "", md_table(ver, ["verdict", "result", "detail"]), "",
               "## Classes", "",
               md_table(cls, ["shape", "endpoint", "M", "R", "n_X", "mean_X", "mean_M", "mean_R", "delta",
                              "c_lo", "c_hi", "a_lo", "b_hi", "cls"]), "",
               "## Reach", "", md_table(rch, list(rch[0])), "",
               "## Loss starts", "", md_table(losses, list(losses[0])), "",
               "## Orientation (descriptive)", "", md_table(ori, list(ori[0])), ""]
    (cfg["out"] / "summary.md").write_text("\n".join(summary))
    print("\n".join(summary))


if __name__ == "__main__":
    main()
