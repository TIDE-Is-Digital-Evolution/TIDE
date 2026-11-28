"""Endpoints, tests and descriptive patterns of the fetch-renewal study (protocol.md).

  python3 analyze.py primary   # results/primary -> results/analysis
  python3 analyze.py test      # results/validation worlds -> results/validation/test-analysis (code test only)

Statistical helpers are copied from kernel/runs/lattice-size-01/analyze.py.
"""
import argparse
import csv
import gzip
import math
import random
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
SIZES = (24, 32, 48, 64)
NAN = float("nan")
ALPHA = 0.05
SEED = 20261128
EQUIVALENCE_SD = 0.5
MIN_DEFINED = 4          # worlds with a defined endpoint needed at 24 and at 64 for equivalence
UNREACHED_LIMIT = 0.10
CONFIG = {
    "primary": dict(source=RESULTS / "primary", out=RESULTS / "analysis", permutations=100_000, bootstrap=10_000,
                    generations=12288 - 4096, block_split=32016),
    "test": dict(source=RESULTS / "validation", out=RESULTS / "validation/test-analysis", permutations=999,
                 bootstrap=200, generations=768 - 256, block_split=29942),
}
PRIMARY = ("F1", "F2", "F3")


def table(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def find(directory, name):
    for p in (directory / f"{name}.tsv.gz", directory / f"{name}.tsv"):
        if p.exists():
            return p
    raise FileNotFoundError(directory / name)


def num(x):
    v = float(x)
    return NAN if v in (-1.0, -9.0) else v


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adjusted, running = [NAN] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adjusted[i] = running
    return adjusted


def sign(x):
    return 0 if (x == 0 or math.isnan(x)) else (1 if x > 0 else -1)


def mean(xs):
    xs = [x for x in xs if not math.isnan(x)]
    return statistics.fmean(xs) if xs else NAN


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r, i = [0.0] * len(xs), 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    """Spearman's rho with average ranks for ties; NaN if either variable is constant."""
    if len(x) < 2:
        return NAN
    rx, ry = ranks(x), ranks(y)
    mx, my = statistics.fmean(rx), statistics.fmean(ry)
    sx = sum((a - mx) ** 2 for a in rx)
    sy = sum((b - my) ** 2 for b in ry)
    if sx == 0 or sy == 0:
        return NAN
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / math.sqrt(sx * sy)


def permutation_test(x, y, n, seed):
    """Two-sided permutation p for Spearman's rho, permuting the x labels; p = (count + 1) / (n + 1)."""
    r0 = spearman(x, y)
    if math.isnan(r0):
        return r0, 1.0
    rx, ry = ranks(x), ranks(y)
    mx, my = statistics.fmean(rx), statistics.fmean(ry)
    cx, cy = [a - mx for a in rx], [b - my for b in ry]
    den = math.sqrt(sum(a * a for a in cx) * sum(b * b for b in cy))
    rng = random.Random(seed)
    target, count = abs(r0) * den - 1e-9, 0
    perm = list(cx)
    for _ in range(n):
        rng.shuffle(perm)
        if abs(sum(a * b for a, b in zip(perm, cy))) >= target:
            count += 1
    return r0, (count + 1) / (n + 1)


def stratified(rng, groups):
    return {k: [v[rng.randrange(len(v))] for _ in v] for k, v in groups.items()}


def percentile(values, lo, hi):
    v = sorted(x for x in values if not math.isnan(x))
    if not v:
        return NAN, NAN
    return v[int(lo * len(v))], v[min(len(v) - 1, math.ceil(hi * len(v)) - 1)]


def pooled_sd(groups):
    num_, den = 0.0, 0
    for xs in groups.values():
        xs = [x for x in xs if not math.isnan(x)]
        if len(xs) > 1:
            num_ += (len(xs) - 1) * statistics.variance(xs)
            den += len(xs) - 1
    return math.sqrt(num_ / den) if den else NAN


def by_size(rows, key):
    return {s: [r[key] for r in rows if r["size"] == s and not math.isnan(r[key])] for s in SIZES}


def defined(rows, key):
    sub = [r for r in rows if not math.isnan(r[key])]
    return [r["size"] for r in sub], [r[key] for r in sub]


def boot_mean(xs, n, seed, lo=0.025, hi=0.975):
    xs = [x for x in xs if not math.isnan(x)]
    if not xs:
        return NAN, NAN
    rng = random.Random(seed)
    return percentile([statistics.fmean(rng.choice(xs) for _ in xs) for _ in range(n)], lo, hi)


def equivalence(rows, key, cfg, seed):
    groups = by_size(rows, key)
    a, b = groups[24], groups[64]
    margin = EQUIVALENCE_SD * pooled_sd({s: v for s, v in groups.items() if v})
    if len(a) < MIN_DEFINED or len(b) < MIN_DEFINED:
        return mean(b) - mean(a), NAN, NAN, margin, False
    rng = random.Random(seed)
    diffs = []
    for _ in range(cfg["bootstrap"]):
        s = stratified(rng, {24: a, 64: b})
        diffs.append(mean(s[64]) - mean(s[24]))
    lo, hi = percentile(diffs, 0.05, 0.95)
    eq = not math.isnan(margin) and -margin <= lo and hi <= margin
    return mean(b) - mean(a), lo, hi, margin, eq


# ---------------------------------------------------------------- worlds

def load(cfg):
    worlds, starts = [], []
    for d in sorted(p for p in cfg["source"].glob("L*-*") if p.is_dir()):
        try:
            name = d.name.split("-")
            size, seed = int(name[0][1:]), int(name[1])
        except (ValueError, IndexError):
            continue
        if len(name) != 2:
            continue
        w = table(find(d, "world"))[0]
        st = table(find(d, "starts"))
        n = int(w["confirmed_starts"])
        row = dict(size=size, seed=seed, block="A" if seed <= cfg["block_split"] else "B", status=w["status"],
                   sampled=int(w["sampled"]), confirmed=n, window_records=int(w["window_records"]),
                   F1=num(w["F1"]) if n else NAN, F2=num(w["F2"]) if n else NAN,
                   F3=float(w["F3"]) if int(w["F3_starts"]) else NAN, F3_starts=int(w["F3_starts"]),
                   F4=num(w["kin_share"]) if int(w["window_records"]) else NAN,
                   F5=int(w["window_records"]) / cfg["generations"], max_depth=int(w["max_depth"]),
                   depth_capped=int(w["depth_capped"]), truncated=int(w["truncated"]),
                   handoff_share=int(w["handoff_starts"]) / n if n else NAN, depth1=int(w["depth1"]),
                   depth2=int(w["depth2"]), losses=int(w["losses"]), candidates=int(w["candidates"]),
                   seconds=float(w["pass1_seconds"]) + float(w["pass2_seconds"]))
        worlds.append(row)
        for s in st:
            starts.append(dict(size=size, seed=seed, **s))
    return worlds, starts


def primary_tests(rows, cfg):
    unreached = any(sum(r["status"] != "reached" for r in rows if r["size"] == s) >
                    UNREACHED_LIMIT * max(1, sum(r["size"] == s for r in rows)) for s in SIZES)
    out = []
    for i, key in enumerate(PRIMARY):
        xs, ys = defined(rows, key)
        rho, p = permutation_test(xs, ys, cfg["permutations"], SEED + i)
        blocks = {b: spearman(*defined([r for r in rows if r["block"] == b], key)) for b in ("A", "B")}
        diff, lo, hi, margin, eq = equivalence(rows, key, cfg, SEED + 100 + i)
        groups = by_size(rows, key)
        row = dict(endpoint=key, worlds=len(xs), rho=rho, p=p, rho_A=blocks["A"], rho_B=blocks["B"],
                   L64_minus_L24=diff, eq_lo90=lo, eq_hi90=hi, eq_margin=margin, equivalent=int(eq))
        for s in SIZES:
            row[f"n_L{s}"] = len(groups[s])
            row[f"mean_L{s}"] = mean(groups[s])
        out.append(row)
    for row, adj in zip(out, holm([r["p"] for r in out])):
        row["p_holm"] = adj
        same = sign(row["rho_A"]) == sign(row["rho_B"]) == sign(row["rho"]) != 0
        if unreached:
            row["outcome"] = "inconclusive"
        elif adj < ALPHA and same:
            row["outcome"] = "differs"
        elif row["equivalent"]:
            row["outcome"] = "equivalent"
        else:
            row["outcome"] = "inconclusive"
        row["unreached_rule"] = int(unreached)
    return out


def size_summary(rows, cfg):
    out = []
    for s in SIZES:
        sub = [r for r in rows if r["size"] == s]
        row = dict(size=s, worlds=len(sub), reached=sum(r["status"] == "reached" for r in sub),
                   worlds_with_starts=sum(r["confirmed"] > 0 for r in sub),
                   sampled=sum(r["sampled"] for r in sub), confirmed=sum(r["confirmed"] for r in sub),
                   depth1=sum(r["depth1"] for r in sub), depth2=sum(r["depth2"] for r in sub),
                   worlds_depth1=sum(r["depth1"] > 0 for r in sub), max_depth=max([r["max_depth"] for r in sub], default=0),
                   capped=sum(r["depth_capped"] for r in sub), truncated=sum(r["truncated"] for r in sub),
                   losses=sum(r["losses"] for r in sub))
        for i, key in enumerate(("F1", "F2", "F3", "F4", "F5", "handoff_share")):
            xs = [r[key] for r in sub]
            lo, hi = boot_mean(xs, cfg["bootstrap"], SEED + 200 + 10 * s + i)
            row[f"{key}_n"] = sum(not math.isnan(x) for x in xs)
            row[f"{key}_mean"], row[f"{key}_lo95"], row[f"{key}_hi95"] = mean(xs), lo, hi
        out.append(row)
    return out


def patterns(rows, tests, sizes):
    big = next(r for r in sizes if r["size"] == 64)
    f1 = next(t for t in tests if t["endpoint"] == "F1")
    renewal = (big["F1_mean"] > 0 and big["F3_lo95"] > 0 and f1["outcome"] == "differs" and f1["rho"] > 0)
    generic = big["handoff_share_mean"] > 0.5 and big["F3_lo95"] <= 0 <= big["F3_hi95"]
    kin = big["F4_mean"] > 0.5
    return [
        dict(pattern="renewal", met=int(renewal),
             detail=f"mean F1 at 64 = {fmt(big['F1_mean'])}; F3 at 64 95% [{fmt(big['F3_lo95'])}, {fmt(big['F3_hi95'])}]; "
                    f"F1 outcome {f1['outcome']}, rho {fmt(f1['rho'])}"),
        dict(pattern="generic_provision", met=int(generic),
             detail=f"mean handoff share at 64 = {fmt(big['handoff_share_mean'])}; "
                    f"F3 at 64 95% [{fmt(big['F3_lo95'])}, {fmt(big['F3_hi95'])}]"),
        dict(pattern="kin_provision", met=int(kin), detail=f"mean F4 at 64 = {fmt(big['F4_mean'])}"),
    ]


def loss_check(starts):
    out = []
    for s in SIZES:
        sub = [x for x in starts if x["size"] == s and x["kind"] == "loss"]
        conf = [x for x in sub if x["confirmed"] == "1"]
        out.append(dict(size=s, loss_starts=len(sub), confirmed=len(conf),
                        renewed=sum(int(x["depth"]) >= 1 for x in conf),
                        not_renewed=sum(int(x["depth"]) == 0 for x in conf),
                        executor_outlived_provider=sum(x["executor_outlived"] == "1" for x in sub),
                        provider_outlived_or_tied=sum(x["executor_outlived"] == "0" for x in sub)))
    return out


def providers(starts):
    counts = {}
    for x in starts:
        if x["kind"] != "sample" or x["confirmed"] != "1":
            continue
        g = bytes.fromhex(x["provider_genotype"]).decode("latin-1").replace("\0", "0")
        counts.setdefault(g, {s: 0 for s in SIZES})[x["size"]] += 1
    rows = [dict(provider=g, **{f"L{s}": v[s] for s in SIZES}, total=sum(v.values())) for g, v in counts.items()]
    return sorted(rows, key=lambda r: -r["total"])


def fmt(v):
    if isinstance(v, float):
        return "nan" if math.isnan(v) else f"{v:.4g}"
    return str(v)


def write(path, rows, columns=None):
    if not rows:
        path.write_text("")
        return
    columns = columns or list(rows[0])
    with path.open("w", newline="") as f:
        f.write("\t".join(columns) + "\n")
        for r in rows:
            f.write("\t".join(fmt(r.get(c, "")) for c in columns) + "\n")


def md_table(rows, columns):
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    lines += ["| " + " | ".join(fmt(r[c]) for c in columns) + " |" for r in rows]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("set", choices=sorted(CONFIG))
    cfg = CONFIG[parser.parse_args().set]
    worlds, starts = load(cfg)
    assert worlds, "no worlds"
    cfg["out"].mkdir(parents=True, exist_ok=True)
    tests = primary_tests(worlds, cfg)
    sizes = size_summary(worlds, cfg)
    pats = patterns(worlds, tests, sizes)
    losses = loss_check(starts)
    prov = providers(starts)
    write(cfg["out"] / "worlds.tsv", worlds)
    write(cfg["out"] / "tests.tsv", tests)
    write(cfg["out"] / "sizes.tsv", sizes)
    write(cfg["out"] / "patterns.tsv", pats)
    write(cfg["out"] / "losses.tsv", losses)
    write(cfg["out"] / "providers.tsv", prov)
    md = ["# fetch-renewal-01 analysis", "",
          f"Worlds: {len(worlds)}. Generated by `analyze.py {parser.parse_args().set}`.", "",
          "## Primary tests (F1–F3)", "",
          md_table(tests, ["endpoint", "worlds", "rho", "p", "p_holm", "rho_A", "rho_B", "L64_minus_L24", "eq_lo90",
                           "eq_hi90", "eq_margin", "outcome"]), "",
          "## By size", "",
          md_table(sizes, ["size", "worlds", "worlds_with_starts", "confirmed", "depth1", "depth2", "worlds_depth1",
                           "max_depth", "F1_mean", "F1_lo95", "F1_hi95", "F3_mean", "F3_lo95", "F3_hi95", "F4_mean",
                           "F5_mean", "handoff_share_mean"]), "",
          "## Outcome patterns (descriptive)", "", md_table(pats, ["pattern", "met", "detail"]), "",
          "## Stage 3 loss check (descriptive)", "",
          md_table(losses, ["size", "loss_starts", "confirmed", "renewed", "not_renewed", "executor_outlived_provider",
                            "provider_outlived_or_tied"]), "",
          "## Provider genotypes of confirmed sampled starts (top 10)", "",
          md_table(prov[:10], ["provider"] + [f"L{s}" for s in SIZES] + ["total"]) if prov else "none", ""]
    (cfg["out"] / "summary.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
