"""Post hoc, descriptive supplement to the strip-lattice-01 analysis.

Written after the frozen analysis had run and its verdicts had been read. It decides nothing. It
reads committed world tables and analysis outputs only and runs no simulation. It writes
results/supplement/ and strip-lattice-overview.png next to this script.

- dominant.tsv: for every strip and reference square, the genotypes most often in F(A) at t = 1,024
  over the 49 window timepoints, as a mean share over worlds, with each genotype's most common assay
  class.
- orientation-classes.tsv: the frozen comparative rule applied to the 24 x 96 check, which the
  protocol only compares with 96 x 24. M is 48 x 48 (same N) and R is 24 x 24 (same short side), with
  96 x 24's margins and sign and block A worlds of all three sets. Generator seeds 20261201 + 5000 + j.
- extent.tsv: per-set means of the primary endpoints with N and the two side lengths, so that they
  can be read against the east-west extent W as well as N.
"""
import csv
import gzip
import importlib.util
import math
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "results" / "supplement"
LATTICE = ROOT / "kernel/runs/lattice-size-01/results/primary"
STRIPS = HERE / "results/primary"
WINDOW = set(range(4096, 16385, 256))
SETS = ("24x24", "32x32", "48x48", "64x64", "48x12", "96x24", "128x32", "24x96")
INK, MUTED, RULE = "#191919", "#666666", "#e3e3e3"
KIND = {"square": ("#257de0", "o"), "wide strip": ("#f47230", "s"), "tall strip": ("#00b894", "^")}


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


an = load_module("strip_analyze", HERE / "analyze.py")


def gz(path):
    with gzip.open(path, "rt") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def tsv(path):
    with open(path) as f:
        return list(csv.DictReader(f, delimiter="\t"))


def write(path, rows):
    with open(path, "w") as f:
        f.write("\t".join(rows[0]) + "\n")
        for r in rows:
            f.write("\t".join(an.fmt(v) for v in r.values()) + "\n")


def kind(s):
    w, h = map(int, s.split("x"))
    return "square" if w == h else "wide strip" if w > h else "tall strip"


def population_dirs(s):
    w, h = map(int, s.split("x"))
    if w == h:
        return sorted(LATTICE.glob(f"L{w}-*"))
    return sorted(p / "population" for p in STRIPS.glob(f"S{s}-*"))


def dominant():
    out = []
    for s in SETS:
        dirs = population_dirs(s)
        share, classes = Counter(), {}
        for d in dirs:
            rows = [r for r in gz(d / "filtered.tsv.gz")
                    if r["series"] == "material" and r["t"] == "1024" and int(r["level"]) in WINDOW]
            for g, n in Counter(r["component"] for r in rows).items():
                share[g] += n / len(WINDOW) / len(dirs)
            for r in gz(d / "assays.tsv.gz"):
                if r["series"] == "material":
                    classes.setdefault(r["genotype"], Counter())[r["class"]] += 1
        for rank, (g, v) in enumerate(share.most_common(6), 1):
            c = classes.get(g)
            out.append(dict(set=s, rank=rank, genotype=bytes.fromhex(g).decode(), mean_share=v,
                            assay_class=c.most_common(1)[0][0] if c else "not assayed"))
    return out


def orientation_classes():
    cfg = an.SETTINGS["primary"]
    refs, _, bad = an.references(cfg)
    if bad:
        raise SystemExit("reference values differ from the committed tables")
    rows, _ = an.load(cfg)
    delta = an.margins(refs)
    tall = [r for r in rows if r["shape"] == "24x96"]
    m = [r for r in refs[48] if r["block"] == "A"]
    rr = [r for r in refs[24] if r["block"] == "A"]
    out = []
    for j, k in enumerate(an.ENDPOINTS):
        d, s = delta[("96x24", k)]
        c = an.classify(an.values(tall, k), an.values(m, k), an.values(rr, k), d, s, cfg["bootstrap"],
                        an.SEED + 5000 + j)
        out.append(dict(shape="24x96", endpoint=k, M="48x48", R="24x24", block="A", **c))
    return out


def extent():
    sec = {(r["set"], r["measure"]): r for r in tsv(HERE / "results/analysis/secondary.tsv")}
    out = []
    for s in SETS:
        w, h = map(int, s.split("x"))
        row = dict(set=s, kind=kind(s), W=w, H=h, N=w * h)
        for k in ("E1", "E2", "E3", "F5"):
            r = sec[(s, k)]
            row.update({k: float(r["mean"]), f"{k}_lo95": float(r["lo95"]), f"{k}_hi95": float(r["hi95"])})
        out.append(row)
    return out


def style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=8.5)
    ax.yaxis.grid(True, color=RULE, lw=0.8)
    ax.set_axisbelow(True)


LABEL_OFFSET = {"24x24": (6, -3), "32x32": (6, -3), "48x48": (6, -3), "64x64": (-6, 6), "48x12": (6, -3),
                "96x24": (6, -10), "128x32": (-6, 6), "24x96": (6, 2), ("64x64", "E3", "N"): (-8, -12)}


def panel(ax, rows, x, key, title, ticks):
    for r in rows:
        color, marker = KIND[r["kind"]]
        lo, hi = r[f"{key}_lo95"], r[f"{key}_hi95"]
        ax.plot([r[x], r[x]], [lo, hi], color=color, lw=2, solid_capstyle="round", zorder=2)
        ax.scatter([r[x]], [r[key]], s=48, marker=marker, color=color, edgecolor="white", linewidth=1.5, zorder=3)
        dx, dy = LABEL_OFFSET.get((r["set"], key, x), LABEL_OFFSET[r["set"]])
        ax.annotate(r["set"].replace("x", " × "), (r[x], r[key]), xytext=(dx, dy), textcoords="offset points",
                    ha="left" if dx > 0 else "right", fontsize=7.5, color=INK)
    squares = sorted((r for r in rows if r["kind"] == "square"), key=lambda r: r[x])
    ax.plot([r[x] for r in squares], [r[key] for r in squares], color=KIND["square"][0], lw=1, alpha=0.5, zorder=1)
    ax.set_xscale("log", base=2)
    ax.set_xticks(ticks, [f"{t:,}" for t in ticks])
    ax.minorticks_off()
    ax.set_ylim(-0.03, 1.05)
    ax.set_title(title, fontsize=9.5, color=INK, loc="left")
    style(ax)


def figure(rows):
    fig, axes = plt.subplots(2, 2, figsize=(9, 6.6), sharey="row")
    for i, (key, name) in enumerate((("E2", "E2, share of window timepoints in F(A), t = 1,024"),
                                     ("E3", "E3, share of window levels with a living carrier"))):
        panel(axes[i][0], rows, "N", key, f"{name}\nagainst N", (576, 1024, 2304, 4096))
        panel(axes[i][1], rows, "W", key, "against the east–west side W", (24, 32, 48, 64, 96, 128))
    axes[1][0].set_xlabel("Sites N", fontsize=9, color=INK)
    axes[1][1].set_xlabel("East–west side W (sites)", fontsize=9, color=INK)
    for k, (color, marker) in KIND.items():
        axes[0][0].scatter([], [], s=40, marker=marker, color=color, label=k)
    axes[0][0].legend(loc="upper left", fontsize=8, frameon=False)
    fig.suptitle("RCCCJD persistence by lattice shape: means over worlds with 95% bootstrap intervals",
                 fontsize=10.5, color=INK, x=0.01, ha="left")
    fig.text(0.01, 0.005, "Squares: 32 worlds each (lattice-size-01). Wide strips: 32 each. 24 × 96: 16, block A. "
             "Post hoc view; the preregistered rule compares each strip with two squares only.",
             fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.02, 1, 0.97))
    fig.savefig(HERE / "strip-lattice-overview.png", dpi=150, facecolor="white")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    write(OUT / "dominant.tsv", dominant())
    write(OUT / "orientation-classes.tsv", orientation_classes())
    rows = extent()
    write(OUT / "extent.tsv", rows)
    figure(rows)
    for name in ("orientation-classes.tsv", "extent.tsv"):
        print((OUT / name).read_text())


if __name__ == "__main__":
    main()
