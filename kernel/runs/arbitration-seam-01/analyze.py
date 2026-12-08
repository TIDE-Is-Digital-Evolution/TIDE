"""Quantities, classes and attribution of arbitration-seam-01 (protocol.md).

  python3 analyze.py primary   # results/primary and the committed key cells -> results/analysis
  python3 analyze.py test      # results/validation worlds -> results/validation/test-analysis (code test only)

Per-world endpoints come from directional-rules-01's frozen analysis, imported unchanged: its load_world()
(strip-lattice-01's population() and renewal()), its reference scale and its secondary measures. The square
worlds, whose population and renewal tables lie in two studies, are loaded by the same two functions. In the
primary analysis RRR-key is strip-lattice-01's committed 96 x 24 set, MMM-key directional-rules-01's MMM set,
and L24-key and L64 the committed worlds of lattice-size-01 (population) and fetch-renewal-01 (renewal). In the
test, the key cells are the validation's own coordinate-form worlds and the squares are the two studies'
validation worlds. Only the Python standard library is used.
"""
import argparse
import importlib.util
import math
import random
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESULTS = HERE / "results"
DIRECTIONAL = ROOT / "kernel/runs/directional-rules-01"
STRIP = ROOT / "kernel/runs/strip-lattice-01"
LATTICE = ROOT / "kernel/runs/lattice-size-01"
RENEWAL = ROOT / "kernel/runs/fetch-renewal-01"
NAN = float("nan")
SEED = 20261207
UNREACHED_LIMIT = 0.10
STRIP_CELLS = ("RRR-key", "MMM-key", "RRR-rank", "MMM-rank")
SQUARE_CELLS = ("L24-key", "L24-rank", "L64")
PRIMARY = ("E2", "E3", "F5")
GROUPS = {"genotype": ("E2", "E3"), "relationship": ("F5",)}
QUANTITIES = ("Delta_key", "Delta_rank", "S", "S_W", "S_T")


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


dr = load_module("directional_rules_analyze", DIRECTIONAL / "analyze.py")
sl, ls = dr.sl, dr.ls
mean, median, percentile, num, table, write, md_table, fmt = (ls.mean, ls.median, ls.percentile, sl.num, sl.table,
                                                               sl.write, sl.md_table, sl.fmt)

SETTINGS = {
    "primary": dict(dr.SETTINGS["primary"], source=RESULTS / "primary", out=RESULTS / "analysis",
                    rrr_key=STRIP / "results/primary/S96x24-{}", mmm_key=DIRECTIONAL / "results/primary/MMM-{}",
                    dr_tables=DIRECTIONAL / "results/analysis", square_pop=LATTICE / "results/primary",
                    square_ren=RENEWAL / "results/primary", square_e=LATTICE / "results/analysis/worlds.tsv",
                    square_f=RENEWAL / "results/analysis/worlds.tsv"),
    "test": dict(dr.SETTINGS["test"], source=RESULTS / "validation", out=RESULTS / "validation/test-analysis",
                 rrr_key=RESULTS / "validation/key-RRR-{}", mmm_key=RESULTS / "validation/key-MMM-{}",
                 dr_tables=DIRECTIONAL / "results/validation/test-analysis", square_pop=LATTICE / "results/validation",
                 square_ren=RENEWAL / "results/validation",
                 square_e=LATTICE / "results/validation/test-analysis/worlds.tsv",
                 square_f=RENEWAL / "results/validation/test-analysis/worlds.tsv"),
}


# ---------------------------------------------------------------- loading

def load_square(pop_dir, ren_dir, label, cfg):
    """directional-rules-01's load_world() for a square whose two observers' tables lie in two studies."""
    row = sl.population(pop_dir, ls.SETTINGS[cfg["lattice"]])
    row.pop("size")
    r, starts = sl.renewal(ren_dir, cfg)
    row = dict(row, **r)
    row.update(world=label, E1=row[f"E1_t{cfg['t']}"], E2=row[f"E2_t{cfg['t']}"])
    return row, starts


def load(cfg):
    rows, starts = [], []
    for seed in cfg["seeds"]:
        block = "A" if seed in cfg["block_a"] else "B"
        places = {"RRR-key": Path(str(cfg["rrr_key"]).format(seed)),
                  "MMM-key": Path(str(cfg["mmm_key"]).format(seed)),
                  "RRR-rank": cfg["source"] / f"RRR-rank-{seed}",
                  "MMM-rank": cfg["source"] / f"MMM-rank-{seed}",
                  "L24-rank": cfg["source"] / f"L24-rank-{seed}"}
        for cell, d in places.items():
            if not d.is_dir():
                continue
            row, st = dr.load_world(d, d.name, cfg)
            row.update(cell=cell, seed=seed, block=block)
            rows.append(row)
            starts += [dict(cell=cell, seed=seed, **s) for s in st]
        for cell, size in (("L24-key", 24), ("L64", 64)):
            name = f"L{size}-{seed}"
            if not (cfg["square_pop"] / name).is_dir():
                continue
            row, st = load_square(cfg["square_pop"] / name, cfg["square_ren"] / name, name, cfg)
            row.update(cell=cell, seed=seed, block=block)
            rows.append(row)
            starts += [dict(cell=cell, seed=seed, **s) for s in st]
    return rows, starts


def reproduce(rows, cfg):
    """Recomputed endpoints of the committed cells against their committed per-world tables, at those tables'
    print precision: directional-rules-01's for RRR-key and MMM-key, lattice-size-01's (6 significant digits)
    and fetch-renewal-01's (4) for L24-key and L64."""
    drw = {(r["cell"], r["seed"]): r for r in table(cfg["dr_tables"] / "worlds.tsv")}
    e = {(r["size"], r["seed"]): r for r in table(cfg["square_e"])}
    f = {(r["size"], r["seed"]): r for r in table(cfg["square_f"])}
    out, bad = [], 0
    for r in rows:
        keys = PRIMARY + ("E1", "F1")
        for k in keys:
            if r["cell"] in ("RRR-key", "MMM-key"):
                ref = drw.get((r["cell"][:3], str(r["seed"])), {})
                committed, shown = ref.get(k, "missing"), fmt(r[k])
            elif r["cell"] in ("L24-key", "L64"):
                size = r["cell"][1:3]
                ref_e, ref_f = e.get((size, str(r["seed"])), {}), f.get((size, str(r["seed"])), {})
                if k in ("E1", "E2"):
                    committed, shown = ref_e.get(f"{k}_t{cfg['t']}", "missing"), ls.fmt(r[k])
                elif k == "E3":
                    committed, shown = ref_e.get(k, "missing"), ls.fmt(r[k])
                else:
                    committed, shown = ref_f.get(k, "missing"), sl.fmt4(r[k])
            else:
                continue
            same = shown == committed
            bad += not same
            out.append(dict(cell=r["cell"], world=r["world"], endpoint=k, recomputed=r[k], shown=shown,
                            committed=committed, same=int(same)))
    return out, bad


# ---------------------------------------------------------------- quantities

def matrix(rows, key, seeds, cells):
    at = {(r["cell"], r["seed"]): r[key] for r in rows}
    return {c: [num(at.get((c, s), NAN)) for s in seeds] for c in cells}


def cell_means(values, idx):
    y = {}
    for c, v in values.items():
        xs = [v[i] for i in idx if not math.isnan(v[i])]
        y[c] = statistics.fmean(xs) if xs else NAN
    return y


def quantities(y):
    dk = y["RRR-key"] - y["MMM-key"]
    drank = y["RRR-rank"] - y["MMM-rank"]
    return dict(Delta_key=dk, Delta_rank=drank, S=dk - drank, S_W=y["RRR-rank"] - y["RRR-key"],
                S_T=y["MMM-rank"] - y["MMM-key"])


def square(y):
    return dict(Q=y["L24-rank"] - y["L24-key"], G=y["L64"] - y["L24-key"])


def bootstrap(rows, key, seeds, cells, fn, n, seed):
    """Point estimates and 95% percentile intervals from resampling seeds, each carrying its worlds in
    every listed cell. A resample with an undefined cell mean is skipped and counted."""
    seeds = [s for s in seeds if any(r["seed"] == s and r["cell"] in cells for r in rows)]
    values = matrix(rows, key, seeds, cells)
    point = fn(cell_means(values, range(len(seeds))))
    rng = random.Random(seed)
    draws = {k: [] for k in point}
    undefined = 0
    for _ in range(n):
        y = cell_means(values, rng.choices(range(len(seeds)), k=len(seeds)))
        if any(math.isnan(v) for v in y.values()):
            undefined += 1
            continue
        for k, v in fn(y).items():
            draws[k].append(v)
    return {k: dict(estimate=v, lo95=percentile(draws[k], 0.025, 0.975)[0],
                    hi95=percentile(draws[k], 0.025, 0.975)[1]) for k, v in point.items()}, len(seeds), undefined


def main_class(lo, hi, delta, half):
    """Delta_rank and S."""
    if math.isnan(lo) or math.isnan(hi):
        return "Inconclusive"
    if lo > half:
        return "Principal"
    if lo > delta:
        return "Contributing"
    if hi < -delta:
        return "Opposing"
    if -delta < lo and hi < delta:
        return "Negligible"
    return "Inconclusive"


def change_class(lo, hi, delta):
    """S_W and S_T."""
    if math.isnan(lo) or math.isnan(hi):
        return "Inconclusive"
    if lo > delta:
        return "Rise"
    if hi < -delta:
        return "Fall"
    if -delta < lo and hi < delta:
        return "Negligible"
    return "Inconclusive"


def square_class(lo, hi, g):
    if math.isnan(lo) or math.isnan(hi) or math.isnan(g):
        return "Inconclusive"
    if lo > g / 2:
        return "Large rise"
    if lo > g / 4:
        return "Rise"
    if hi < -g / 4:
        return "Fall"
    if -g / 4 < lo and hi < g / 4:
        return "Negligible"
    return "Inconclusive"


def classify(rows, ref, inconclusive, cfg, block=None):
    seeds = [s for s in cfg["seeds"] if block is None or (("A" if s in cfg["block_a"] else "B") == block)]
    offset = 0 if block is None else 1000 * (1 + "AB".index(block))
    out = []
    for j, k in enumerate(PRIMARY):
        delta, half, dref = ref[k]["delta"], ref[k]["half"], ref[k]["delta_ref"]
        est, n, undefined = bootstrap(rows, k, seeds, STRIP_CELLS, quantities, cfg["bootstrap"], SEED + offset + j)
        for q in QUANTITIES:
            e = est[q]
            if q == "Delta_key":
                cls = "-"
            elif q in ("Delta_rank", "S"):
                cls = main_class(e["lo95"], e["hi95"], delta, half)
            else:
                cls = change_class(e["lo95"], e["hi95"], delta)
            if inconclusive and q != "Delta_key":
                cls = "Inconclusive"
            share = e["estimate"] / est["Delta_key"]["estimate"] if est["Delta_key"]["estimate"] else NAN
            out.append(dict(block=block or "all", endpoint=k, quantity=q, seeds=n, undefined_resamples=undefined,
                            estimate=e["estimate"], lo95=e["lo95"], hi95=e["hi95"], share_of_delta_key=share,
                            delta_ref=dref, delta=delta, half=half, unreached_rule=int(inconclusive), cls=cls))
    return out


def attribution(cls_rows):
    """Per group and block: the first label that applies (protocol.md, Attribution)."""
    out = []
    for block in sorted({r["block"] for r in cls_rows}):
        get = {(r["quantity"], r["endpoint"]): r["cls"] for r in cls_rows if r["block"] == block}
        for group, keys in GROUPS.items():
            def every(q, classes):
                return all(get[(q, k)] in classes for k in keys)
            strong = ("Principal", "Contributing")
            if every("S", ("Principal",)) and every("Delta_rank", ("Negligible",)):
                label = "Carried by the seam"
            elif every("S", ("Principal",)):
                label = "Mainly the seam"
            elif every("Delta_rank", ("Principal",)) and every("S", ("Negligible",)):
                label = "Carried by order and extent"
            elif every("Delta_rank", ("Principal",)):
                label = "Mainly order and extent"
            elif every("Delta_rank", strong) and every("S", strong):
                label = "Shared"
            elif every("S", strong):
                label = "Partly the seam"
            elif every("Delta_rank", strong):
                label = "Partly order and extent"
            else:
                label = "Unattributed"
            out.append(dict(block=block, group=group, endpoints=" ".join(keys), attribution=label,
                            classes="; ".join(f"{q} {k}: {get[(q, k)]}" for q in ("Delta_rank", "S", "S_W", "S_T")
                                              for k in keys)))
    return out


def delta_key_check(cls_rows, cfg):
    """Delta_key must equal directional-rules-01's committed Delta at its print precision."""
    committed = {r["endpoint"]: r["estimate"] for r in table(cfg["dr_tables"] / "effects.tsv")
                 if r["block"] == "all" and r["term"] == "Delta"}
    out, bad = [], 0
    for r in cls_rows:
        if r["block"] == "all" and r["quantity"] == "Delta_key":
            shown = fmt(r["estimate"])
            same = shown == committed.get(r["endpoint"], "missing")
            bad += not same
            out.append(dict(endpoint=r["endpoint"], recomputed=r["estimate"], shown=shown,
                            committed=committed.get(r["endpoint"], "missing"), same=int(same)))
    return out, bad


def square_check(rows, inconclusive, cfg, block=None):
    seeds = [s for s in cfg["seeds"] if block is None or (("A" if s in cfg["block_a"] else "B") == block)]
    offset = 500 if block is None else 1500 + 1000 * "AB".index(block)
    out = []
    for j, k in enumerate(PRIMARY):
        est, n, undefined = bootstrap(rows, k, seeds, SQUARE_CELLS, square, cfg["bootstrap"], SEED + offset + j)
        q, g = est["Q"], est["G"]
        cls = "Inconclusive" if inconclusive else square_class(q["lo95"], q["hi95"], g["estimate"])
        out.append(dict(block=block or "all", endpoint=k, seeds=n, undefined_resamples=undefined, Q=q["estimate"],
                        Q_lo95=q["lo95"], Q_hi95=q["hi95"], G=g["estimate"], G_lo95=g["lo95"], G_hi95=g["hi95"],
                        quarter_G=g["estimate"] / 4, half_G=g["estimate"] / 2, Q_over_G=q["estimate"] / g["estimate"]
                        if g["estimate"] else NAN, unreached_rule=int(inconclusive), cls=cls))
    return out


# ---------------------------------------------------------------- descriptive

def reach(rows, cell_names):
    out = []
    for cell in cell_names:
        sub = [r for r in rows if r["cell"] == cell]
        living = [r for r in sub if not r["extinct"]]
        unreached = sum(r["unreached"] for r in living)
        out.append(dict(cell=cell, worlds=len(sub), living=len(living), extinct=sum(r["extinct"] for r in sub),
                        stagnant=sum(r["status"] == "stagnant" for r in sub), unreached=unreached,
                        ext_unreached=sum(r["ext_unreached"] for r in living),
                        renewal_skipped=sum(r["renewal_status"] == "skipped" for r in sub),
                        too_many_unreached=int(bool(living) and unreached / len(living) > UNREACHED_LIMIT)))
    return out


def cells(rows, cfg):
    """Per-cell means with 95% intervals from resampling worlds within the cell."""
    out = []
    for i, cell in enumerate(STRIP_CELLS + SQUARE_CELLS):
        sub = [r for r in rows if r["cell"] == cell]
        for j, k in enumerate(dr.secondary_keys(cfg)):
            xs = [x for x in (num(r.get(k)) for r in sub) if not math.isnan(x)]
            lo = hi = NAN
            if xs:
                rng = random.Random(SEED + 2000 + 100 * i + j)
                n = cfg["bootstrap"] if k in PRIMARY else cfg["bootstrap"] // 10
                lo, hi = percentile([statistics.fmean(rng.choices(xs, k=len(xs))) for _ in range(n)], 0.025, 0.975)
            out.append(dict(cell=cell, measure=k, n=len(xs), mean=mean(xs), lo95=lo, hi95=hi, median=median(xs)))
    return out


def secondary_quantities(rows, cfg):
    out = []
    for j, k in enumerate(dr.secondary_keys(cfg)):
        if k in PRIMARY:
            continue
        est, n, undefined = bootstrap(rows, k, cfg["seeds"], STRIP_CELLS, quantities, cfg["bootstrap"] // 10,
                                      SEED + 3000 + j)
        for q, e in est.items():
            out.append(dict(measure=k, quantity=q, seeds=n, undefined_resamples=undefined, **e))
    return out


def loss_check(starts):
    out = []
    for cell in STRIP_CELLS + SQUARE_CELLS:
        sub = [x for x in starts if x["cell"] == cell and x["kind"] == "loss"]
        conf = [x for x in sub if x["confirmed"] == "1"]
        out.append(dict(cell=cell, loss_starts=len(sub), confirmed=len(conf),
                        renewed=sum(int(x["depth"]) >= 1 for x in conf),
                        not_renewed=sum(int(x["depth"]) == 0 for x in conf)))
    return out


def providers(starts):
    names = STRIP_CELLS + SQUARE_CELLS
    counts = {}
    for x in starts:
        if x["kind"] != "sample" or x["confirmed"] != "1":
            continue
        g = bytes.fromhex(x["provider_genotype"]).decode("latin-1").replace("\0", "0")
        counts.setdefault(g, {c: 0 for c in names})[x["cell"]] += 1
    rows = [dict(provider=g, **v, total=sum(v.values())) for g, v in counts.items()]
    return sorted(rows, key=lambda r: -r["total"])


# ---------------------------------------------------------------- output

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("set", choices=tuple(SETTINGS))
    cfg = SETTINGS[parser.parse_args().set]
    cfg["out"].mkdir(parents=True, exist_ok=True)
    ref_rows, bad, _ = dr.reference(cfg)
    write(cfg["out"] / "reference.tsv", ref_rows)
    if bad:
        raise SystemExit(f"{bad} reference differences do not match strip-lattice-01's orientation table")
    ref = {r["endpoint"]: r for r in ref_rows}
    rows, starts = load(cfg)
    write(cfg["out"] / "worlds.tsv", rows)
    rep, bad = reproduce(rows, cfg)
    write(cfg["out"] / "reproduce.tsv", rep)
    if bad:
        raise SystemExit(f"{bad} recomputed endpoint values of the committed cells differ from their tables")
    rch = reach(rows, STRIP_CELLS + SQUARE_CELLS)
    write(cfg["out"] / "reach.tsv", rch)
    too_many = {r["cell"]: r["too_many_unreached"] for r in rch}
    inconclusive = any(too_many[c] for c in STRIP_CELLS)
    square_inconclusive = any(too_many[c] for c in SQUARE_CELLS)
    cls = classify(rows, ref, inconclusive, cfg)
    write(cfg["out"] / "quantities.tsv", cls)
    check, bad = delta_key_check(cls, cfg)
    write(cfg["out"] / "delta-key-check.tsv", check)
    if bad:
        raise SystemExit(f"{bad} recomputed Delta_key values differ from directional-rules-01's committed Delta")
    blocks = classify(rows, ref, inconclusive, cfg, "A") + classify(rows, ref, inconclusive, cfg, "B")
    write(cfg["out"] / "quantities-blocks.tsv", blocks)
    att = attribution(cls)
    write(cfg["out"] / "attribution.tsv", att)
    att_blocks = attribution(blocks)
    write(cfg["out"] / "attribution-blocks.tsv", att_blocks)
    sq = square_check(rows, square_inconclusive, cfg)
    write(cfg["out"] / "square.tsv", sq)
    sq_blocks = square_check(rows, square_inconclusive, cfg, "A") + square_check(rows, square_inconclusive, cfg, "B")
    write(cfg["out"] / "square-blocks.tsv", sq_blocks)
    write(cfg["out"] / "cells.tsv", cells(rows, cfg))
    write(cfg["out"] / "secondary-quantities.tsv", secondary_quantities(rows, cfg))
    losses = loss_check(starts)
    write(cfg["out"] / "losses.tsv", losses)
    write(cfg["out"] / "providers.tsv", providers(starts))
    means = [dict(cell=c, **{k: mean([r[k] for r in rows if r["cell"] == c]) for k in ("E1",) + PRIMARY + ("F1",)})
             for c in STRIP_CELLS + SQUARE_CELLS]
    summary = ["# arbitration-seam-01 analysis", "", "Generated by analyze.py; see protocol.md for the rules.", "",
               "## Attribution", "", md_table(att, ["group", "attribution", "classes"]), "",
               "## Quantities", "", md_table(cls, ["endpoint", "quantity", "estimate", "lo95", "hi95",
                                                   "share_of_delta_key", "delta", "half", "cls"]), "",
               "## Square check", "", md_table(sq, ["endpoint", "Q", "Q_lo95", "Q_hi95", "G", "quarter_G", "half_G",
                                                   "cls"]), "",
               "## Cell means", "", md_table(means, ["cell", "E1"] + list(PRIMARY) + ["F1"]), "",
               "## Delta_key check", "", md_table(check, list(check[0])), "",
               "## Reference scale", "", md_table(ref_rows, ["endpoint", "mean_96x24", "mean_24x96", "delta_ref",
                                                             "delta", "half", "committed_diff", "same"]), "",
               "## Reach", "", md_table(rch, list(rch[0])), "",
               "## Within blocks", "", md_table(att_blocks, ["block", "group", "attribution", "classes"]), "",
               md_table(sq_blocks, ["block", "endpoint", "Q", "Q_lo95", "Q_hi95", "G", "cls"]), "",
               "## Loss starts", "", md_table(losses, list(losses[0])), ""]
    (cfg["out"] / "summary.md").write_text("\n".join(summary))
    print("\n".join(summary))


if __name__ == "__main__":
    main()
