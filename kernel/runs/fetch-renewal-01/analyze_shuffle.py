"""Endpoints and tests of the lineage-shuffle control (protocol-shuffle.md).

  python3 analyze_shuffle.py primary   # results/shuffle/primary -> results/shuffle/analysis
  python3 analyze_shuffle.py test      # results/shuffle/validation -> results/shuffle/validation/test-analysis (code test only)

N1 and N2 are, per world, the observed F1 and F2 minus their means over the shuffled replicates.
Statistical helpers come from analyze.py.
"""
import argparse
import math
import random
import statistics

from analyze import NAN, RESULTS, SIZES, boot_mean, fmt, holm, md_table, mean, percentile, permutation_test, sign, \
    spearman, table, write

ALPHA = 0.05
SEED = 20261130
MARGIN = {"N1": 0.02, "N2": 0.01}
CONFIG = {
    "primary": dict(source=RESULTS / "shuffle/primary", out=RESULTS / "shuffle/analysis", flips=100_000,
                    bootstrap=10_000, permutations=100_000, block_split=32016),
    "test": dict(source=RESULTS / "shuffle/validation", out=RESULTS / "shuffle/validation/test-analysis", flips=999,
                 bootstrap=200, permutations=999, block_split=29942),
}
ENDPOINTS = ("N1", "N2")


def load(cfg):
    worlds, starts = [], []
    for d in sorted(p for p in cfg["source"].glob("L*-*") if p.is_dir()):
        name = d.name.split("-")
        if len(name) != 2:
            continue
        size, seed = int(name[0][1:]), int(name[1])
        w = table(d / "null_world.tsv.gz")[0]
        n = int(w["starts"])
        row = dict(size=size, seed=seed, block="A" if seed <= cfg["block_split"] else "B", starts=n,
                   F1=float(w["F1"]) if n else NAN, F2=float(w["F2"]) if n else NAN,
                   F1_null=float(w["F1_null"]) if n else NAN, F2_null=float(w["F2_null"]) if n else NAN,
                   N1=float(w["N1"]) if n else NAN, N2=float(w["N2"]) if n else NAN,
                   single_choice=float(w["single_choice"]), mean_choices=float(w["mean_choices"]),
                   window_records=int(w["window_records"]), executors=int(w["executors"]))
        worlds.append(row)
        for s in table(d / "null_starts.tsv.gz"):
            starts.append(dict(size=size, seed=seed, depth=int(s["depth"]), reps=int(s["reps"]),
                               p1=int(s["reps_depth1"]) / int(s["reps"]), p2=int(s["reps_depth2"]) / int(s["reps"])))
    return worlds, starts


def sign_flip(xs, n, seed):
    """Two-sided sign-flip permutation p for mean(xs) = 0; p = (count + 1) / (n + 1)."""
    m0 = abs(sum(xs))
    rng = random.Random(seed)
    count = 0
    for _ in range(n):
        if abs(sum(x if rng.random() < 0.5 else -x for x in xs)) >= m0 - 1e-12:
            count += 1
    return (count + 1) / (n + 1)


def stratified_mean_interval(rows, key, n, seed):
    """90% percentile bootstrap of the pooled mean, resampling worlds within size."""
    groups = {s: [r[key] for r in rows if r["size"] == s and not math.isnan(r[key])] for s in SIZES}
    groups = {s: v for s, v in groups.items() if v}
    rng = random.Random(seed)
    means = []
    for _ in range(n):
        sample = [x for v in groups.values() for x in (rng.choice(v) for _ in v)]
        means.append(statistics.fmean(sample))
    return percentile(means, 0.05, 0.95)


def tests(rows, cfg):
    out = []
    for i, key in enumerate(ENDPOINTS):
        xs = [r[key] for r in rows if not math.isnan(r[key])]
        blocks = {b: mean([r[key] for r in rows if r["block"] == b]) for b in ("A", "B")}
        lo, hi = stratified_mean_interval(rows, key, cfg["bootstrap"], SEED + 100 + i)
        sizes_x = [r["size"] for r in rows if not math.isnan(r[key])]
        rho, p_rho = permutation_test(sizes_x, xs, cfg["permutations"], SEED + 200 + i)
        out.append(dict(endpoint=key, worlds=len(xs), mean=mean(xs), observed=mean([r["F" + key[1:]] for r in rows]),
                        null=mean([r[f"F{key[1:]}_null"] for r in rows]), p=sign_flip(xs, cfg["flips"], SEED + i),
                        mean_A=blocks["A"], mean_B=blocks["B"], lo90=lo, hi90=hi, margin=MARGIN[key],
                        equivalent=int(-MARGIN[key] <= lo and hi <= MARGIN[key]), rho_size=rho, p_rho_size=p_rho))
    for row, adj in zip(out, holm([r["p"] for r in out])):
        row["p_holm"] = adj
        same = sign(row["mean_A"]) == sign(row["mean_B"]) == sign(row["mean"]) != 0
        if row["equivalent"]:
            row["outcome"] = "within margin"
        elif adj < ALPHA and same:
            row["outcome"] = "exceeds null" if row["mean"] > 0 else "below null"
        else:
            row["outcome"] = "inconclusive"
    return out


def size_summary(rows, starts, cfg):
    out = []
    for s in SIZES:
        sub = [r for r in rows if r["size"] == s and r["starts"] > 0]
        row = dict(size=s, worlds=len(sub), starts=sum(r["starts"] for r in sub))
        for i, key in enumerate(("F1", "F1_null", "N1", "F2", "F2_null", "N2", "single_choice", "mean_choices")):
            xs = [r[key] for r in sub]
            row[key] = mean(xs)
            if key in ("N1", "N2"):
                row[f"{key}_lo95"], row[f"{key}_hi95"] = boot_mean(xs, cfg["bootstrap"], SEED + 300 + 10 * s + i)
        st = [x for x in starts if x["size"] == s]
        renewed = [x for x in st if x["depth"] >= 1]
        row["renewed_starts"] = len(renewed)
        row["renewed_null_p1"] = mean([x["p1"] for x in renewed])
        row["unrenewed_null_p1"] = mean([x["p1"] for x in st if x["depth"] == 0])
        row["renewed_null_zero"] = sum(x["p1"] == 0 for x in renewed)
        out.append(row)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("set", choices=sorted(CONFIG))
    which = parser.parse_args().set
    cfg = CONFIG[which]
    worlds, starts = load(cfg)
    assert worlds, "no worlds"
    cfg["out"].mkdir(parents=True, exist_ok=True)
    t = tests(worlds, cfg)
    sz = size_summary(worlds, starts, cfg)
    write(cfg["out"] / "worlds.tsv", worlds)
    write(cfg["out"] / "tests.tsv", t)
    write(cfg["out"] / "sizes.tsv", sz)
    md = ["# Lineage-shuffle analysis", "", f"Worlds: {len(worlds)}. Generated by `analyze_shuffle.py {which}`.", "",
          "## Tests (N1, N2)", "",
          md_table(t, ["endpoint", "worlds", "observed", "null", "mean", "p", "p_holm", "mean_A", "mean_B", "lo90", "hi90",
                       "margin", "outcome", "rho_size", "p_rho_size"]), "",
          "## By size", "",
          md_table(sz, ["size", "worlds", "starts", "F1", "F1_null", "N1", "N1_lo95", "N1_hi95", "F2", "F2_null", "N2",
                        "single_choice", "mean_choices", "renewed_starts", "renewed_null_p1", "unrenewed_null_p1",
                        "renewed_null_zero"]), ""]
    (cfg["out"] / "summary.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
