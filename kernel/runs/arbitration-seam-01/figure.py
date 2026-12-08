#!/usr/bin/env python3
"""Overview figure for arbitration-seam-01 (descriptive, written after the analysis was read).

Reads only results/analysis/cells.tsv, written by the frozen analyze.py, and writes
arbitration-seam-overview.png: the per-cell means of E2, E3 and F5 with their 95% intervals,
for the four 96 x 24 cells (key and rank form, wide and tall frame) and the three square cells.

  python3 kernel/runs/arbitration-seam-01/figure.py [cells.tsv] [out.png]
"""
import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
INK, MUTED, RULE = "#191919", "#666666", "#e3e3e3"
FRAME = {"RRR": ("#257de0", "o", "96 × 24, v1 frames (fetch east)"),
         "MMM": ("#f47230", "s", "96 × 24, all frames mirrored (fetch north)")}
SQUARE = ("#666666", "D", "square, v1 frames")
STRIP_GROUPS = [("key", 0.0, "key\n(with seam)"), ("rank", 1.0, "rank form\n(no seam)")]
SQUARES = [("L24-key", 2.35, "24 × 24\nkey"), ("L24-rank", 3.05, "24 × 24\nrank form"), ("L64", 3.75, "64 × 64\nkey")]
PANELS = [("E2", "E2: share of window timepoints with RCCCJD\nin the filtered set (t = 1,024)", (0, 1.05)),
          ("E3", "E3: share of window levels with a living\nRCCCJD carrier (no filter)", (0, 1.05)),
          ("F5", "F5: fetch-dependent RCCCJD births\nper generation", None)]
TITLE = ("Without the seam, RCCCJD persisted in both orientations of 96 × 24 and on 24 × 24")


def point(ax, rows, cell, key, x, color, marker):
    r = rows[(cell, key)]
    y, lo, hi = float(r["mean"]), float(r["lo95"]), float(r["hi95"])
    ax.plot([x, x], [lo, hi], color=color, lw=2, solid_capstyle="round", zorder=2)
    ax.scatter([x], [y], s=52, marker=marker, color=color, edgecolor="white", linewidth=1.5, zorder=3)


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "results/analysis/cells.tsv"
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "arbitration-seam-overview.png"
    with open(src, newline="") as f:
        rows = {(r["cell"], r["measure"]): r for r in csv.DictReader(f, delimiter="\t")}
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 5.0))
    for ax, (key, title, ylim) in zip(axes, PANELS):
        for form, x0, _ in STRIP_GROUPS:
            for i, frame in enumerate(("RRR", "MMM")):
                color, marker, _ = FRAME[frame]
                point(ax, rows, f"{frame}-{form}", key, x0 + (i - 0.5) * 0.3, color, marker)
        for cell, x, _ in SQUARES:
            point(ax, rows, cell, key, x, SQUARE[0], SQUARE[1])
        ax.axvline(1.7, color=RULE, lw=1.0, zorder=1)
        ticks = [x for _, x, _ in STRIP_GROUPS] + [x for _, x, _ in SQUARES]
        labels = [s for _, _, s in STRIP_GROUPS] + [s for _, _, s in SQUARES]
        ax.set_xticks(ticks, labels, fontsize=7.5, color=INK)
        ax.set_xlim(-0.55, 4.2)
        if ylim:
            ax.set_ylim(*ylim)
        else:
            ax.set_ylim(bottom=0)
        ax.set_title(title, fontsize=9, color=INK, loc="left")
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.spines[["left", "bottom"]].set_color(MUTED)
        ax.tick_params(axis="y", colors=MUTED, labelsize=8.5)
        ax.tick_params(axis="x", length=0)
        ax.yaxis.grid(True, color=RULE, lw=0.8)
        ax.set_axisbelow(True)
    handles = [axes[0].scatter([], [], s=44, marker=m, color=c, label=lab)
               for c, m, lab in (FRAME["RRR"], FRAME["MMM"], SQUARE)]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.005, 0.95), ncol=3, fontsize=8,
               frameon=False, labelcolor=INK)
    fig.suptitle(TITLE, fontsize=10.5, color=INK, x=0.01, ha="left")
    fig.text(0.01, 0.01, "Means over 32 worlds per cell with 95% bootstrap intervals (resampled within cell). "
             "The key cells are the committed worlds of strip-lattice-01, directional-rules-01,\n"
             "lattice-size-01 and fetch-renewal-01. The rank form keeps the key's interior order "
             "(east-placing claims win under v1 frames, north-placing when mirrored) and has no seam.\n"
             "F5 counts births on the whole lattice, so it grows with the number of sites: "
             "576 at 24 × 24, 2,304 at 96 × 24 and 4,096 at 64 × 64.",
             fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.09, 1, 0.91))
    fig.savefig(out, dpi=150, facecolor="white")


if __name__ == "__main__":
    main()
