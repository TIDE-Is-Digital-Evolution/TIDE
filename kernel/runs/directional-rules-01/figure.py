#!/usr/bin/env python3
"""Overview figure for directional-rules-01 (descriptive, written after the analysis was read).

Reads only results/analysis/cells.tsv, written by the frozen analyze.py, and writes
directional-rules-overview.png: the per-cell means of E2, E3 and F5 with their 95% intervals,
grouped by the bearing and arbitration frames, with the placement frame as the marker.

  python3 kernel/runs/directional-rules-01/figure.py
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
INK, MUTED, RULE = "#191919", "#666666", "#e3e3e3"
PLACEMENT = {"R": ("#257de0", "o", "placement R (v1)"), "M": ("#f47230", "s", "placement M (mirrored)")}
GROUPS = [("R", "R"), ("R", "M"), ("M", "R"), ("M", "M")]   # bearing, arbitration
LABELS = {("R", "R"): "fetch east\neast-placing\nclaims win", ("R", "M"): "fetch east\nnorth-placing\nclaims win",
          ("M", "R"): "fetch north\neast-placing\nclaims win", ("M", "M"): "fetch north\nnorth-placing\nclaims win"}
PANELS = [("E2", "E2: share of window timepoints with RCCCJD\nin the filtered set (t = 1,024)", (0, 1.05)),
          ("E3", "E3: share of window levels with a living\nRCCCJD carrier (no filter)", (0, 1.05)),
          ("F5", "F5: fetch-dependent RCCCJD births\nper generation", None)]


def main():
    with open(HERE / "results/analysis/cells.tsv", newline="") as f:
        rows = {(r["cell"], r["measure"]): r for r in csv.DictReader(f, delimiter="\t")}
    fig, axes = plt.subplots(1, 3, figsize=(12, 5.0))
    for ax, (key, title, ylim) in zip(axes, PANELS):
        for gi, (b, a) in enumerate(GROUPS):
            for pi, p in enumerate("RM"):
                r = rows[(b + p + a, key)]
                x = gi + (pi - 0.5) * 0.28
                y, lo, hi = float(r["mean"]), float(r["lo95"]), float(r["hi95"])
                color, marker, _ = PLACEMENT[p]
                ax.plot([x, x], [lo, hi], color=color, lw=2, solid_capstyle="round", zorder=2)
                ax.scatter([x], [y], s=52, marker=marker, color=color, edgecolor="white", linewidth=1.5, zorder=3)
        ax.set_xticks(range(len(GROUPS)), [LABELS[g] for g in GROUPS], fontsize=7.5, color=INK)
        ax.set_xlim(-0.6, len(GROUPS) - 0.4)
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
    for p in "RM":
        color, marker, label = PLACEMENT[p]
        axes[0].scatter([], [], s=44, marker=marker, color=color, label=label)
    axes[0].legend(loc="upper right", fontsize=7.5, frameon=False)
    fig.suptitle("RCCCJD at 96 × 24 in the eight frame cells: bearing and arbitration matter, placement does not",
                 fontsize=10.5, color=INK, x=0.01, ha="left")
    fig.text(0.01, 0.01, "Means over 32 worlds per cell with 95% bootstrap intervals (resampled within cell). "
             "RRR is strip-lattice-01's committed 96 × 24 set.\nBearing R (v1) fetches east and M north. "
             "Arbitration R (v1) lets east-placing claims win interior contests, and M north-placing claims.",
             fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.07, 1, 0.94))
    fig.savefig(HERE / "directional-rules-overview.png", dpi=150, facecolor="white")


if __name__ == "__main__":
    main()
