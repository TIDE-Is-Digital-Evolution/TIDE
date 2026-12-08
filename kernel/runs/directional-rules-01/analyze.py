"""Factorial effects, classes and attribution of directional-rules-01 (protocol.md).

  python3 analyze.py primary   # results/primary and the committed RRR worlds -> results/analysis
  python3 analyze.py test      # results/validation worlds -> results/validation/test-analysis (code test only)

Per-world endpoints come from strip-lattice-01's frozen analysis, imported unchanged: its population()
(lattice-size-01's world_endpoints with t = N looked up from N) and its renewal() (fetch-renewal-01's
per-world definitions). Cell RRR is strip-lattice-01's committed 96 x 24 set in the primary analysis and
the validation's own RRR worlds in the test. The reference scale is recomputed from strip-lattice-01's
committed 96 x 24 and 24 x 96 worlds on block A and checked against its orientation table. Only the Python
standard library is used.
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
STRIP = ROOT / "kernel/runs/strip-lattice-01"
NAN = float("nan")
SEED = 20261203
UNREACHED_LIMIT = 0.10
CELLS = ("RRR", "RRM", "RMR", "RMM", "MRR", "MRM", "MMR", "MMM")   # bearing, placement, arbitration
RULES = ("bearing", "placement", "arbitration")
TERMS = {"M_B": (0,), "M_P": (1,), "M_A": (2,), "I_BP": (0, 1), "I_BA": (0, 2), "I_PA": (1, 2), "I_BPA": (0, 1, 2)}
MAIN = {"M_B": "bearing", "M_P": "placement", "M_A": "arbitration"}
DECOMPOSITION = ("M_B", "M_P", "M_A", "I_BPA")   # sum to Delta = Y(RRR) - Y(MMM)
PRIMARY = ("E2", "E3", "F5")
GROUPS = {"genotype": ("E2", "E3"), "relationship": ("F5",)}
SETTINGS = {
    "primary": dict(source=RESULTS / "primary", rrr=STRIP / "results/primary", rrr_name="S96x24-{}",
                    strip=STRIP / "results/primary", strip_tables=STRIP / "results/analysis",
                    out=RESULTS / "analysis", lattice="primary", t=1024, t_long=4096, generations=12288 - 4096,
                    seeds=range(32001, 32033), block_a=range(32001, 32017), bootstrap=10_000),
    "test": dict(source=RESULTS / "validation", rrr=RESULTS / "validation", rrr_name="RRR-{}",
                 strip=STRIP / "results/validation", strip_tables=STRIP / "results/validation/test-analysis",
                 out=RESULTS / "validation/test-analysis", lattice="test", t=64, t_long=256, generations=768 - 256,
                 seeds=range(29941, 29945), block_a=range(29941, 29943), bootstrap=500),
}


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sl = load_module("strip_lattice_analyze", STRIP / "analyze.py")
ls = sl.ls
mean, median, percentile, num, table = ls.mean, ls.median, ls.percentile, sl.num, sl.table


# ---------------------------------------------------------------- loading

def load_world(directory, label, cfg):
    """One world through strip-lattice-01's loading path; returns its row and renewal starts."""
    row = sl.population(directory / "population", ls.SETTINGS[cfg["lattice"]])
    row.pop("size")
    r, starts = sl.renewal(directory / "renewal", cfg)
    row = dict(row, **r)
    row.update(world=label, E1=row[f"E1_t{cfg['t']}"], E2=row[f"E2_t{cfg['t']}"])
    return row, starts


def load(cfg):
    rows, starts = [], []
    for cell in CELLS:
        for seed in cfg["seeds"]:
            if cell == "RRR":
                d = cfg["rrr"] / cfg["rrr_name"].format(seed)
            else:
                d = cfg["source"] / f"{cell}-{seed}"
            if not d.is_dir():
                continue
            row, st = load_world(d, d.name, cfg)
            row.update(cell=cell, seed=seed, block="A" if seed in cfg["block_a"] else "B")
            rows.append(row)
            starts += [dict(cell=cell, seed=seed, **s) for s in st]
    return rows, starts


def reference(cfg):
    """Delta_ref per endpoint: the 96 x 24 mean minus the 24 x 96 mean on block A of strip-lattice-01's
    committed worlds, recomputed through the same loading path and checked against its orientation table
    at that table's print precision. Also returns the 24 x 96 rows of block A, and the 96 x 24 rows for
    the RRR reproduction check."""
    rows = {"96x24": [], "24x96": []}
    for shape in rows:
        for seed in cfg["block_a"]:
            d = cfg["strip"] / f"S{shape}-{seed}"
            if d.is_dir():
                rows[shape].append(load_world(d, d.name, cfg)[0])
    committed = {r["endpoint"]: r for r in table(cfg["strip_tables"] / "orientation.tsv")}
    out, bad = [], 0
    for k in PRIMARY + ("E1", "F1"):
        wide, tall = mean([r[k] for r in rows["96x24"]]), mean([r[k] for r in rows["24x96"]])
        diff = wide - tall
        shown = sl.fmt(-diff)   # the committed table gives 24 x 96 minus 96 x 24
        same = shown == committed[k]["diff"]
        bad += k in PRIMARY and not same
        out.append(dict(endpoint=k, n_96x24=len(rows["96x24"]), n_24x96=len(rows["24x96"]), mean_96x24=wide,
                        mean_24x96=tall, delta_ref=diff, delta=abs(diff) / 4, half=abs(diff) / 2,
                        committed_diff=committed[k]["diff"], recomputed_diff_shown=shown, same=int(same),
                        primary=int(k in PRIMARY)))
    return out, bad, rows["24x96"]


def reproduce_rrr(rows, cfg):
    """RRR endpoints recomputed here against strip-lattice-01's committed per-world table."""
    committed = {r["world"]: r for r in table(cfg["strip_tables"] / "worlds.tsv")}
    out, bad = [], 0
    for r in rows:
        if r["cell"] != "RRR":
            continue
        ref = committed.get(f"S96x24-{r['seed']}", {})
        for k in PRIMARY + ("E1", "F1"):
            shown = sl.fmt(r[k])
            same = shown == ref.get(k, "missing")
            bad += not same
            out.append(dict(world=r["world"], endpoint=k, recomputed=r[k], shown=shown,
                            committed=ref.get(k, "missing"), same=int(same)))
    return out, bad


# ---------------------------------------------------------------- effects

def code(cell, term):
    s = 1
    for k in term:
        s *= 1 if cell[k] == "R" else -1
    return s


def contrasts(y):
    """Every factorial term and Delta from cell means y[cell]."""
    out = {}
    for name, term in TERMS.items():
        plus = [y[c] for c in CELLS if code(c, term) > 0]
        minus = [y[c] for c in CELLS if code(c, term) < 0]
        out[name] = statistics.fmean(plus) - statistics.fmean(minus)
    out["Delta"] = y["RRR"] - y["MMM"]
    return out


def matrix(rows, key, seeds):
    """values[cell][i] for seed i (NaN when absent or undefined)."""
    at = {(r["cell"], r["seed"]): r[key] for r in rows}
    return {c: [num(at.get((c, s), NAN)) for s in seeds] for c in CELLS}


def cell_means(values, idx):
    y = {}
    for c in CELLS:
        xs = [values[c][i] for i in idx if not math.isnan(values[c][i])]
        y[c] = statistics.fmean(xs) if xs else NAN
    return y


def effects(rows, key, seeds, bootstrap, seed):
    """Point estimates and 95% percentile intervals from resampling seeds, each with its eight cells."""
    seeds = [s for s in seeds if any(r["seed"] == s for r in rows)]
    values = matrix(rows, key, seeds)
    point = contrasts(cell_means(values, range(len(seeds))))
    rng = random.Random(seed)
    draws = {k: [] for k in point}
    undefined = 0
    for _ in range(bootstrap):
        idx = rng.choices(range(len(seeds)), k=len(seeds))
        y = cell_means(values, idx)
        if any(math.isnan(v) for v in y.values()):
            undefined += 1
            continue
        for k, v in contrasts(y).items():
            draws[k].append(v)
    out = {}
    for k, v in point.items():
        lo, hi = percentile(draws[k], 0.025, 0.975)
        out[k] = dict(estimate=v, lo95=lo, hi95=hi)
    return out, len(seeds), undefined


def main_class(lo, hi, delta, half):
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


def interaction_class(lo, hi, delta):
    if math.isnan(lo) or math.isnan(hi):
        return "Inconclusive"
    if lo > delta:
        return "Present (+)"
    if hi < -delta:
        return "Present (-)"
    if -delta < lo and hi < delta:
        return "Absent"
    return "Inconclusive"


def classify(rows, ref, inconclusive, cfg, block=None):
    seeds = [s for s in cfg["seeds"] if block is None or (("A" if s in cfg["block_a"] else "B") == block)]
    out = []
    for j, k in enumerate(PRIMARY):
        delta, half, dref = ref[k]["delta"], ref[k]["half"], ref[k]["delta_ref"]
        offset = 0 if block is None else 1000 * (1 + "AB".index(block))
        est, n, undefined = effects(rows, k, seeds, cfg["bootstrap"], SEED + offset + j)
        for term, e in est.items():
            if term == "Delta":
                cls = "-"
            elif term in MAIN:
                cls = main_class(e["lo95"], e["hi95"], delta, half)
            else:
                cls = interaction_class(e["lo95"], e["hi95"], delta)
            if inconclusive and term != "Delta":
                cls = "Inconclusive"
            share = e["estimate"] / est["Delta"]["estimate"] if term in DECOMPOSITION and est["Delta"]["estimate"] else NAN
            out.append(dict(block=block or "all", endpoint=k, term=term, rule=MAIN.get(term, ""), seeds=n,
                            undefined_resamples=undefined, estimate=e["estimate"], lo95=e["lo95"], hi95=e["hi95"],
                            share_of_delta=share, delta_ref=dref, delta=delta, half=half,
                            unreached_rule=int(inconclusive), cls=cls))
    return out


def attribution(cls_rows):
    """Per group and block: the first label that applies (protocol.md, Attribution), with the guard."""
    out = []
    for block in sorted({r["block"] for r in cls_rows}):
        get = {(r["term"], r["endpoint"]): r for r in cls_rows if r["block"] == block}
        guard = [k for k in ("E2", "E3") if get[("Delta", k)]["hi95"] < get[("Delta", k)]["half"]]
        for group, keys in GROUPS.items():
            c = {(MAIN[t], k): get[(t, k)]["cls"] for t in MAIN for k in keys}
            principal = [r for r in RULES if all(c[(r, k)] == "Principal" for k in keys)]
            strong = [r for r in RULES if all(c[(r, k)] in ("Principal", "Contributing") for k in keys)]
            negligible = [r for r in RULES if all(c[(r, k)] == "Negligible" for k in keys)]
            if len(principal) == 1 and all(r in negligible for r in RULES if r != principal[0]):
                label = f"Carried by {principal[0]}"
            elif len(principal) == 1:
                label = f"Mainly {principal[0]}"
            elif len(strong) >= 2:
                label = "Shared (" + ", ".join(strong) + ")"
            elif len(strong) == 1:
                label = f"Partly {strong[0]}"
            else:
                label = "Unattributed"
            out.append(dict(block=block, group=group, endpoints=" ".join(keys), attribution=label,
                            reliable=int(not guard), guard=" ".join(guard) or "-",
                            classes="; ".join(f"{r} {k}: {c[(r, k)]}" for r in RULES for k in keys),
                            relative_orientation="; ".join(f"I_BP {k}: {get[('I_BP', k)]['cls']}" for k in keys)))
    return out


# ---------------------------------------------------------------- descriptive

def reach(rows):
    out = []
    for cell in CELLS:
        sub = [r for r in rows if r["cell"] == cell]
        living = [r for r in sub if not r["extinct"]]
        unreached = sum(r["unreached"] for r in living)
        out.append(dict(cell=cell, worlds=len(sub), living=len(living), extinct=sum(r["extinct"] for r in sub),
                        stagnant=sum(r["status"] == "stagnant" for r in sub), unreached=unreached,
                        ext_unreached=sum(r["ext_unreached"] for r in living),
                        renewal_skipped=sum(r["renewal_status"] == "skipped" for r in sub),
                        too_many_unreached=int(bool(living) and unreached / len(living) > UNREACHED_LIMIT)))
    return out


SECONDARY = ("E1", "E2", "E3", "F5", "F1", "E1_tL", "E2_tL", "mean_carriers", "mean_share", "median_clusters",
             "median_largest_share", "mean_join_ratio", "median_xi", "xi_censored_fraction", "origins_per_generation",
             "global_losses", "share_fetch_living", "share_fetch_own_reservation_written",
             "share_fetch_own_reservation_unwritten", "share_fetch_other_reservation_written",
             "share_fetch_other_reservation_unwritten", "share_fetch_free", "E1_ext", "E2_ext", "E3_ext",
             "P1", "P2", "P3", "P4", "P4_shadow", "F2", "F3", "F4", "handoff_share", "max_depth")


def secondary_keys(cfg):
    return [k.replace("_tL", f"_t{cfg['t_long']}") for k in SECONDARY]


def cells(rows, cfg):
    """Per-cell means with 95% intervals from resampling worlds within the cell."""
    out = []
    for i, cell in enumerate(CELLS):
        sub = [r for r in rows if r["cell"] == cell]
        for j, k in enumerate(secondary_keys(cfg)):
            xs = [x for x in (num(r.get(k)) for r in sub) if not math.isnan(x)]
            lo = hi = NAN
            if xs:
                rng = random.Random(SEED + 2000 + 100 * i + j)
                n = cfg["bootstrap"] if k in PRIMARY else cfg["bootstrap"] // 10
                lo, hi = percentile([statistics.fmean(rng.choices(xs, k=len(xs))) for _ in range(n)], 0.025, 0.975)
            out.append(dict(cell=cell, measure=k, n=len(xs), mean=mean(xs), lo95=lo, hi95=hi, median=median(xs)))
    return out


def secondary_effects(rows, cfg):
    out = []
    for j, k in enumerate(secondary_keys(cfg)):
        if k in PRIMARY:
            continue
        est, n, undefined = effects(rows, k, cfg["seeds"], cfg["bootstrap"] // 10, SEED + 3000 + j)
        for term, e in est.items():
            out.append(dict(measure=k, term=term, seeds=n, undefined_resamples=undefined, **e))
    return out


def mirror_tall(rows, tall, cfg):
    """MMM against the committed 24 x 96 worlds on block A (descriptive; founder position and draw keys differ)."""
    out = []
    for j, k in enumerate(("E1",) + PRIMARY + ("F1", "share_fetch_own_reservation_written", "mean_carriers")):
        mmm = [x for x in (num(r.get(k)) for r in rows if r["cell"] == "MMM" and r["block"] == "A") if not math.isnan(x)]
        tl = [x for x in (num(r.get(k)) for r in tall) if not math.isnan(x)]
        lo = hi = NAN
        if mmm and tl:
            rng = random.Random(SEED + 4000 + j)
            diffs = [statistics.fmean(rng.choices(mmm, k=len(mmm))) - statistics.fmean(rng.choices(tl, k=len(tl)))
                     for _ in range(cfg["bootstrap"])]
            lo, hi = percentile(diffs, 0.025, 0.975)
        out.append(dict(measure=k, n_MMM=len(mmm), n_24x96=len(tl), mean_MMM=mean(mmm), mean_24x96=mean(tl),
                        diff=mean(mmm) - mean(tl), lo95=lo, hi95=hi))
    return out


def loss_check(starts):
    out = []
    for cell in CELLS:
        sub = [x for x in starts if x["cell"] == cell and x["kind"] == "loss"]
        conf = [x for x in sub if x["confirmed"] == "1"]
        out.append(dict(cell=cell, loss_starts=len(sub), confirmed=len(conf),
                        renewed=sum(int(x["depth"]) >= 1 for x in conf),
                        not_renewed=sum(int(x["depth"]) == 0 for x in conf)))
    return out


def providers(starts):
    counts = {}
    for x in starts:
        if x["kind"] != "sample" or x["confirmed"] != "1":
            continue
        g = bytes.fromhex(x["provider_genotype"]).decode("latin-1").replace("\0", "0")
        counts.setdefault(g, {c: 0 for c in CELLS})[x["cell"]] += 1
    rows = [dict(provider=g, **v, total=sum(v.values())) for g, v in counts.items()]
    return sorted(rows, key=lambda r: -r["total"])


# ---------------------------------------------------------------- output

write, md_table, fmt = sl.write, sl.md_table, sl.fmt


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("set", choices=tuple(SETTINGS))
    cfg = SETTINGS[parser.parse_args().set]
    cfg["out"].mkdir(parents=True, exist_ok=True)
    ref_rows, bad, tall = reference(cfg)
    write(cfg["out"] / "reference.tsv", ref_rows)
    if bad:
        raise SystemExit(f"{bad} reference differences do not match strip-lattice-01's orientation table")
    ref = {r["endpoint"]: r for r in ref_rows}
    rows, starts = load(cfg)
    write(cfg["out"] / "worlds.tsv", rows)
    rep, bad = reproduce_rrr(rows, cfg)
    write(cfg["out"] / "reproduce-rrr.tsv", rep)
    if bad and cfg["lattice"] == "primary":
        raise SystemExit(f"{bad} RRR endpoint values differ from strip-lattice-01's committed table")
    rch = reach(rows)
    write(cfg["out"] / "reach.tsv", rch)
    inconclusive = any(r["too_many_unreached"] for r in rch)
    cls = classify(rows, ref, inconclusive, cfg)
    write(cfg["out"] / "effects.tsv", cls)
    blocks = classify(rows, ref, inconclusive, cfg, "A") + classify(rows, ref, inconclusive, cfg, "B")
    write(cfg["out"] / "effects-blocks.tsv", blocks)
    att = attribution(cls)
    write(cfg["out"] / "attribution.tsv", att)
    att_blocks = attribution(blocks)
    write(cfg["out"] / "attribution-blocks.tsv", att_blocks)
    write(cfg["out"] / "cells.tsv", cells(rows, cfg))
    write(cfg["out"] / "secondary-effects.tsv", secondary_effects(rows, cfg))
    mt = mirror_tall(rows, tall, cfg)
    write(cfg["out"] / "mirror-tall.tsv", mt)
    losses = loss_check(starts)
    write(cfg["out"] / "losses.tsv", losses)
    write(cfg["out"] / "providers.tsv", providers(starts))
    means = [dict(cell=c, **{k: mean([r[k] for r in rows if r["cell"] == c]) for k in ("E1",) + PRIMARY + ("F1",)})
             for c in CELLS]
    summary = ["# directional-rules-01 analysis", "", "Generated by analyze.py; see protocol.md for the rules.", "",
               "## Attribution", "", md_table(att, ["group", "attribution", "reliable", "guard", "classes",
                                                    "relative_orientation"]), "",
               "## Effects", "", md_table(cls, ["endpoint", "term", "estimate", "lo95", "hi95", "share_of_delta",
                                                "delta", "half", "cls"]), "",
               "## Cell means", "", md_table(means, ["cell", "E1"] + list(PRIMARY) + ["F1"]), "",
               "## Reference scale", "", md_table(ref_rows, ["endpoint", "mean_96x24", "mean_24x96", "delta_ref",
                                                             "delta", "half", "committed_diff", "same"]), "",
               "## Reach", "", md_table(rch, list(rch[0])), "",
               "## Within blocks", "", md_table(att_blocks, ["block", "group", "attribution", "reliable", "classes"]), "",
               "## MMM against the committed 24 x 96 worlds, block A (descriptive)", "", md_table(mt, list(mt[0])), "",
               "## Loss starts", "", md_table(losses, list(losses[0])), ""]
    (cfg["out"] / "summary.md").write_text("\n".join(summary))
    print("\n".join(summary))


if __name__ == "__main__":
    main()
