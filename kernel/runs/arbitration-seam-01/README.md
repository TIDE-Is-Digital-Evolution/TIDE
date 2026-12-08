# Is it the arbitration key's order or its seam?

The seam. Under the preregistered rules, the genotype attribution (E2 and E3) and the relationship attribution (F5) are both **Carried by the seam**. With the key's interior order kept at every site and its seam removed, strip orientation made no detectable difference at 96 × 24.

- **No orientation effect without the seam.**
  - In all 64 rank-form worlds at 96 × 24, `RCCCJD` was in the filtered set at every window timepoint (E2 = 1). It had a living carrier at every window level (E3 = 1), whichever way the frames pointed.
  - Fetch-dependent births per generation (F5) were 382.9 on the wide orientation and 381.4 on the tall one. Δ_rank was 1.5 (−1.3 to 4.4), against a margin δ of 48.9.
  - Δ_rank was Negligible on all three endpoints.
- **The seam's share.** S was Principal on all three endpoints, at 99–100% of the orientation difference with the key. On E2 it was 0.737 (0.691 to 0.780), on E3 0.778 (0.690 to 0.862) and on F5 194 (176 to 210).
- **The seam held `RCCCJD` down in both orientations.**
  - Removing it from the tall orientation raised every endpoint (S_T: Rise).
  - Removing it from the wide orientation raised E2 by 0.24 and F5 by 179 (S_W: Rise). E3 changed little (Negligible), because the key cell was already at 0.96.
- **Square check (secondary).** At 24 × 24, removing the seam raised E2 from 0.005 to 0.987 and E3 from 0.070 to 0.999. Both rises were classed Large and exceeded the committed gap between 24 × 24 and 64 × 64 under the key. F5 rose by 94 (Rise).
- **Blocks.** Blocks A and B gave the same attributions and the same square-check classes. They differed in one class: S_W on E2 was Inconclusive in block A and Rise in block B.

All 96 new worlds were alive at the 4,194,304-tick horizon and reached every window level, and every renewal run completed. The analysis reproduced all 640 committed endpoint values of the key cells, the reference scale Δ_ref and directional-rules-01's Δ_key. None of the 104 loss starts in the seven cells was renewed. One of them was in a rank cell.

The brief's planning assessment for this outcome: the orientation effect would come from v1's coordinate tie-break on a torus, not from lattice shape. The user would then decide whether to compare a seam-free arbitration as a kernel variable, and whether to repeat any stage 2 or 3 comparison under it (*assessment*, not a decision).

[Frozen protocol](protocol.md) · [Research brief](../../../docs/research/arbitration-seam-rq.md) · [Generated analysis summary](results/analysis/summary.md)

![RCCCJD persistence (E2), presence (E3) and fetch-dependent births (F5) at 96 × 24 under the key and the rank form in both orientations, and on the squares](arbitration-seam-overview.png)

## Material

- **Rank form.** A contested site goes to the claim whose direction, from claimant to site, comes first in E, N, S, W. Under the mirrored arbitration frame the order is N, E, W, S. In the interior this awards every contest as v1's key does. On the torus seam it differs, because the key compares coordinates and cannot wrap (*code inspection* and validation controls). A torus narrower than 3 in either direction is refused.
- **Cells at 96 × 24.** Cell names give the bearing, placement and arbitration frames, as in directional-rules-01.
  - **RRR-key** is strip-lattice-01's 32 committed 96 × 24 worlds.
  - **MMM-key** is directional-rules-01's 32 committed MMM worlds, which mirror all three directional rules.
  - **RRR-rank** and **MMM-rank** are new, on seeds 32001–32032.
  - Under the frames R, `RCCCJD` fetches east and east-placing claims win interior contests. Under M it fetches north, and north-placing claims win.
- **Square cells.**
  - **L24-rank** is new: 24 × 24 under the rank form with v1 frames, on the same seeds.
  - **L24-key** and **L64** are the committed 24 × 24 and 64 × 64 worlds of lattice-size-01, with their fetch-renewal-01 renewal runs.
- **Fixed rules.** read_fetch access, retain reclamation, 20,000 ppm copy substitution, age limit 80, first-free placement, horizon 2²² ticks, founder `R..CLD` at (W/4, H/2).
- **Seam sites under the key** (*derived* in the [brief](../../../docs/research/arbitration-seam-rq.md#the-v1-key-at-the-seam)). Both 96 × 24 orientations have 236 seam sites. They differ in which line is the major seam, where the interior's top claim loses:
  - wide orientation (RRR): 48 major-seam sites and 188 minor-seam sites;
  - tall orientation (MMM): 192 major-seam sites and 44 minor-seam sites.
- **References.**
  - The analysis recomputed E1, E2, E3, F5 and F1 for every world of the four key cells from their raw tables, and all 640 values matched the committed tables ([reproduction](results/analysis/reproduce.tsv)).
  - Δ_ref and Δ_key matched their committed values ([reference](results/analysis/reference.tsv) · [Δ_key check](results/analysis/delta-key-check.tsv)).
- **Reach.** No world in any of the seven cells went extinct, stagnated or was unreached ([reach](results/analysis/reach.tsv)).

## Primary endpoints under the preregistered rules

The window is Ḡ 4,096–16,384.
- **E2.** The share of the 49 window timepoints at which `RCCCJD` is in F(A) at t = 1,024.
- **E3.** The share of window levels with a living `RCCCJD` carrier, with no filter.
- **F5.** Fetch-dependent birth records by `RCCCJD` executors in the start window, per generation.

The table gives cell means over 32 worlds each. E1 (in the filtered set at least once) and F1 (renewal per start) are secondary endpoints. [Per-cell values with intervals](results/analysis/cells.tsv) · [Per-world values](results/analysis/worlds.tsv)

| Cell | Shape | Arbitration | Fetches | E1 | E2 | E3 | F5 | F1 |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| RRR-key | 96 × 24 | key | east | 1 | 0.764 | 0.963 | 204 | 0.124 |
| MMM-key | 96 × 24 | key, mirrored | north | 0.281 | 0.027 | 0.185 | 8.72 | 0.128 |
| RRR-rank | 96 × 24 | rank | east | 1 | 1 | 1 | 383 | 0.138 |
| MMM-rank | 96 × 24 | rank, mirrored | north | 1 | 1 | 1 | 381 | 0.139 |
| L24-key | 24 × 24 | key | east | 0.125 | 0.005 | 0.070 | 1.07 | 0.108 |
| L24-rank | 24 × 24 | rank | east | 1 | 0.987 | 0.999 | 95.2 | 0.140 |
| L64 | 64 × 64 | key | east | 0.969 | 0.771 | 0.975 | 273 | 0.141 |

F1 is defined only in worlds with sampled starts: 25 of the 32 L24-key worlds and every world of the other cells.

**Quantities.**
- Δ_key = RRR-key − MMM-key is the orientation effect with the seam.
- Δ_rank = RRR-rank − MMM-rank is the effect without it.
- S = Δ_key − Δ_rank is the seam's share.
- S_W = RRR-rank − RRR-key and S_T = MMM-rank − MMM-key are the changes from removing the seam on the wide and the tall orientation.

**Intervals and classes.**
- Intervals are 95% bootstrap intervals from 10,000 seed resamples, each seed bringing its four 96 × 24 worlds.
- Δ_rank and S are Principal if the lower bound exceeds Δ_ref/2, Contributing if it exceeds δ = Δ_ref/4, Opposing if the upper bound is below −δ, and Negligible if the interval lies within ±δ.
- S_W and S_T are Rise, Fall or Negligible against δ.
- Δ_ref is the committed 96 × 24 minus 24 × 96 difference on block A: 0.760 on E2, 0.795 on E3 and 195.4 on F5.

[Quantities](results/analysis/quantities.tsv)

| Quantity | E2 | E3 | F5 |
| --- | --- | --- | --- |
| Δ_key (RRR-key − MMM-key) | 0.737 (0.691 to 0.780) | 0.778 (0.690 to 0.862) | 195 (178 to 211) |
| Δ_rank (RRR-rank − MMM-rank) | 0 (0 to 0) Negligible | 0 (0 to 0) Negligible | 1.5 (−1.3 to 4.4) Negligible |
| S (seam's share) | 0.737 (0.691 to 0.780) **Principal** | 0.778 (0.690 to 0.862) **Principal** | 194 (176 to 210) **Principal** |
| S_W (wide: rank − key) | 0.236 (0.200 to 0.277) **Rise** | 0.037 (0.004 to 0.078) Negligible | 179 (163 to 196) **Rise** |
| S_T (tall: rank − key) | 0.973 (0.954 to 0.989) **Rise** | 0.815 (0.732 to 0.892) **Rise** | 373 (367 to 378) **Rise** |
| δ / Δ_ref/2 | 0.190 / 0.380 | 0.199 / 0.397 | 48.9 / 97.7 |

**Ceiling.**
- E2 and E3 were 1 in every rank-form world at 96 × 24, so their Δ_rank and its interval are exactly 0.
- These two endpoints cannot show an orientation difference while `RCCCJD` is always present and persistent. F5 has no such ceiling, and its Δ_rank was under 1% of the cell level.

## Attribution

| Group | Classes | Attribution | Block A | Block B |
| --- | --- | --- | --- | --- |
| Genotype (E2, E3) | Δ_rank Negligible, Negligible; S Principal, Principal | **Carried by the seam** | Carried by the seam | Carried by the seam |
| Relationship (F5) | Δ_rank Negligible; S Principal | **Carried by the seam** | Carried by the seam | Carried by the seam |

The attribution is the first label that applies. "Carried by the seam" requires S to be Principal and Δ_rank Negligible on every endpoint of the group. [Attribution](results/analysis/attribution.tsv) · [Within blocks](results/analysis/attribution-blocks.tsv) · [Block quantities](results/analysis/quantities-blocks.tsv)

## Square check (secondary)

Q = L24-rank − L24-key is compared with the committed gap G = L64 − L24-key. Intervals come from 10,000 seed resamples, each seed bringing its three square worlds. A Large rise has Q's lower bound above G/2, and a Rise has it above G/4. Q does not enter the attribution. [Square check](results/analysis/square.tsv) · [Within blocks](results/analysis/square-blocks.tsv)

| Endpoint | Q (95% interval) | G (95% interval) | Q / G | Class | Block A | Block B |
| --- | --- | --- | ---: | --- | --- | --- |
| E2 | 0.982 (0.973 to 0.990) | 0.766 (0.702 to 0.813) | 1.28 | **Large rise** | Large rise | Large rise |
| E3 | 0.930 (0.890 to 0.962) | 0.906 (0.837 to 0.956) | 1.03 | **Large rise** | Large rise | Large rise |
| F5 | 94.1 (93.1 to 95.1) | 272 (249 to 291) | 0.35 | **Rise** | Rise | Rise |

F5 counts births on the whole lattice. A 24 × 24 cell has 576 sites, against 4,096 at 64 × 64. Q on F5 could reach G only if births per site at 24 × 24 were about seven times those at 64 × 64 under the key (*derived*).

## Secondary measures (descriptive)

These are per-cell means from the frozen analysis (*executed run*). The per-site figures are *derived* from those means after the analysis had been read. [Cells](results/analysis/cells.tsv) · [Secondary quantities](results/analysis/secondary-quantities.tsv)

- **Without the seam, `RCCCJD` dominated.**
  - In both 96 × 24 rank cells it averaged 1,490–1,498 carriers, 78% of the living, in about 15 clusters with a largest-cluster share of 0.98. No rank world at 96 × 24 had a global loss.
  - Under the key, RRR-key averaged 790 carriers (41%) in 24 clusters, with a largest-cluster share of 0.71 and 0.31 global losses per world. MMM-key averaged 24 carriers (1.3%), with 1.6 global losses per world.
- **Orientation without the seam.** Carriers, their share of the living, clusters and the largest-cluster share differed by at most 3% between RRR-rank and MMM-rank. For example, Δ_rank on carriers was 7.8 of about 1,500 (−0.6 to 16.4), and on E2 at t = 4,096 it was 0.001.
- **Same level per site at 24 × 24.** L24-rank matched the 96 × 24 rank cells per site:
  - 0.645 carriers and 0.165 fetch-dependent births per site per generation, against 0.647–0.650 and 0.166;
  - a 77% share of the living, against 78%.

  Under the key, these were 0.34 and 0.089 per site in RRR-key, 0.26 and 0.067 at 64 × 64, and 0.007 and 0.002 at 24 × 24.
- **Persistence at t = 4,096.** E2 at the longer filter was 0.98–1 in the three rank cells, against 0.61 in RRR-key, 0.48 at 64 × 64 and at most 0.014 in MMM-key and L24-key.
- **New origins.** `RCCCJD` arose anew 0.19 times per generation in the 96 × 24 rank cells, about half the 0.39 in RRR-key.
- **Activity statistics.**
  - The MODES measures of the persistence-filtered set nearly vanished under the rank form at 96 × 24. Total novelty (P1) was 0.16–0.38, against 3.9 in RRR-key and 44 in MMM-key. Change (P2) and ecology (P3) fell the same way.
  - Bedau's mean new activity (P4) fell at 96 × 24, from 25,300 (RRR-key) and 20,300 (MMM-key) to 14,500 in both rank cells. It rose at 24 × 24, from 7,100 to 18,600.
  - These statistics are the endpoints of access-dynamics-01 and dead-code-01, which ran under the key at 32 × 32.
- **Fetch sources.** In every cell, 45–46% of `RCCCJD` births fetched from living neighbors and 49–51% from the carrier's own written reservation. Removing the seam changed these shares by at most 0.02.
- **Renewal.**
  - F1 (renewal per start) was 0.12–0.14 in every 96 × 24 cell. The intervals of S, S_W and S_T on F1 all included 0 and lay within ±0.04.
  - On squares it was 0.108 in L24-key, 0.140 in L24-rank and 0.141 at 64 × 64.
  - None of the 104 loss starts was renewed: 10 in RRR-key, 49 in MMM-key, 41 in L24-key, 3 at 64 × 64 and 1 in L24-rank. [Loss starts](results/analysis/losses.tsv)
- **Providers.** `RCCCJD` was the most common provider genotype of sampled starts in every cell, and `RCCCLD` the second. [Providers](results/analysis/providers.tsv)

## Interpretation and limits

These are *assessments* unless marked otherwise.

- **The orientation effect at 96 × 24 is the key's seam.** With the key's interior order kept at every site and the seam removed, the two orientations gave the same result on every primary endpoint. The extent along the axis of the order and the fetch, 96 sites against 24, made no detectable difference without the seam. The order-and-extent account is not supported at this shape.
- **The seam holds `RCCCJD` down even in the wide orientation.** The v1 level at 96 × 24 (E2 0.76) is itself well below the seam-free level (E2 1). The orientation effect under the key is therefore the difference between two seam penalties, small on the wide strip and large on the tall one.
  - Both orientations have the same number of seam sites, 236 (*derived*). They differ in where the interior's top claim loses: 48 sites on the wide orientation, 192 on the tall one.
  - The larger penalty on the tall orientation fits that major-seam line. The rank form removes both lines at once, so the study cannot say which line matters, or whether position or share does.
- **The small-square deficit looks like the seam too.**
  - Without the seam, 24 × 24 reached the same per-site level as 96 × 24. It exceeded 64 × 64 under the key on E2.
  - Under the key, the major seam has 2L sites on an L × L square, a share of 2/L. lattice-size-01's size effect, attributed there to size rather than filter length, may come largely from that share.
  - This study did not run 64 × 64 or any other square size under the rank form. Whether any size effect remains without the seam is untested.
- **Relation to strip-lattice-01 and directional-rules-01.**
  - strip-lattice-01's orientation flag and directional-rules-01's arbitration attribution trace to the key's seam at 96 × 24.
  - The bearing's partner role in directional-rules-01 was not tested without the seam: the cells RRM-rank and MRR-rank were not run.
  - The other strip shapes were not run under the rank form. The brief notes that the major-seam share alone does not order every committed set. 48 × 12 and 48 × 48 have the same share, yet their E2 differs fourfold. So the seam may not account for every shape result.
- **Earlier studies.**
  - Every earlier kernel study ran under v1's key on a torus, and v1 results stand as v1 results.
  - Here, renewal per start did not move with the seam. The activity statistics did, in different directions at different sizes.
  - Whether access-dynamics-01's and dead-code-01's comparisons, measured on those statistics at 32 × 32, hold without the seam is untested.
- **The composition account.** The stage 3 gate stands: the account must be revised or narrowed before any further stage 3 run. In these runs, whether `RCCCJD` persisted depended more on the key's seam than on the lattice's shape. No revision is agreed.
- **Possible next steps** (none agreed):
  1. **Seam-free arbitration as a kernel comparison variable.** This could be the rank form, or an isotropic rule such as a seeded random priority per contest. The rule would be settled in discussion first and stated as a transition in the contract.
  2. **Repeat the size and shape comparisons under a seam-free arbitration.** Rerun lattice-size-01's squares (24–64) and strip-lattice-01's strips, to measure what remains of the size and shape effects.
  3. **Locate the seam's effect.** Separate the major and minor seam lines, or a seam's position from its share, with study-local forks.
  4. **Test the need for a preferred direction.** Compare the rank form with an isotropic arbitration, and run the rank cells with the order turned at a fixed bearing (RRM-rank, MRR-rank).

  On 2026-12-08 the user chose step 2. Its [brief](../../../docs/research/seam-free-lattice-rq.md) is proposed and not yet agreed.

## Validation

All 1,875 checks passed at revision 133e467 before any study seed ran in a new cell (*executed run*; [checks](results/validation/checks.tsv)). In brief:
- **Rule controls.** Fixed programs on 7 × 5 tori, in all eight frame cells and under both forms, matched tables written from the brief: 410 controls.
  - Every pair, triple and quadruple of claims on a free site was tested in the interior, on both seam columns, on both seam rows and at all four corners.
  - The rank form awarded interior contests as the key did, and differed from it at every seam site.
  - Tori narrower than 3 were refused under the rank form only.
- **Hashes.** Under the key, the fork's hashes of a fixed test world equalled directional-rules-01's in all eight frame cells, and the reference VM's with every frame R. The sixteen cell-and-form hashes were distinct.
- **Mirror identity.** Under the rank form, each frame cell on 96 × 24 equalled its complementary cell on 24 × 96, reflected, at every one of 4,096 ticks. Every cell exercised births, jumps, neighbor reads, turns and contested claims, with 9,212–9,640 contests at seam sites.
- **Translation identity.**
  - Under the rank form, a world with founders next to both seams equalled its cyclic shift at every one of 4,096 ticks. This held for all six shifts in all eight frame cells, with contests at seam sites in every run.
  - Under the key, the identity failed in all 48 runs, at ticks 32–145.
- **Reproduction under the key.** The fork reproduced 34 committed worlds byte for byte, in their commands, tables, archives and hashes:
  - directional-rules-01's 32 validation worlds;
  - its primary MMM-32001 at the full horizon;
  - lattice-size-01's and fetch-renewal-01's L24-29941.
- **Every new cell.** At seeds 29941–29944 in RRR-rank, MMM-rank and L24-rank:
  - the bare and observed replays ended with the same hash;
  - the spatial carriers equalled the census;
  - the renewal observer agreed with the population observer.

  Every census differed from the same seed under the key, recorded as information. A reverse-traversal run at -O0 gave the same tables.
- **Source files.** Every file frozen by the four source studies matched its digest, with one documented exception. strip-lattice-01's brief changed after freezing; its frozen version is verified from history, and the later change is confined to its header line.
- **Analysis.** `analyze.py test` ran end to end on the validation worlds as a code test, and its Δ_key check matched directional-rules-01's test analysis.

## Run record

- **Code and protocol.**
  - Implemented, validated and frozen in `133e467`. The validation record and `revision.sha256` were committed in `b3449d6`, before any study seed ran in a new cell.
  - `run.py` checked the 40 frozen digests in [revision.sha256](revision.sha256) at the start of every primary call. They still match.
  - Each world's `log.txt` records the command, the repository revision when the driver call started, the end hash, wall time and peak memory. The revisions differ only in committed results.
  - The reference kernel, the contract and every earlier study are unchanged.
- **Calls.**
  - The driver ran in four calls with `--deadline 6900`, four worlds at a time, from 08:56 to 15:02 UTC on 2026-12-07. It completed 40, 29, 20 and 7 worlds.
  - No world failed. [Progress log](results/primary/progress.log)
- **Cost.**
  - Worlds took 1,008–1,380 s at 96 × 24 and 205–268 s at 24 × 24, population and renewal together. Peak memory was at most 1.3 GB.
  - The 96 worlds used 23.8 CPU-hours in about 6.1 hours of wall time. The frozen estimate was 22–28 CPU-hours and 5.5–6.9 hours.
- **Post hoc material.**
  - [figure.py](figure.py) was written after the analysis had been read. It reads `results/analysis/cells.tsv` only and draws the figure.
  - The per-site comparisons and the seam-site count above are *derived* after reading, from the cell means and the brief's table.

```sh
make -C kernel/runs/arbitration-seam-01
python3 kernel/runs/arbitration-seam-01/run.py validate
python3 kernel/runs/arbitration-seam-01/run.py freeze
python3 kernel/runs/arbitration-seam-01/run.py primary --deadline 6900   # repeat until progress.log says "primary complete"
python3 kernel/runs/arbitration-seam-01/analyze.py primary
python3 kernel/runs/arbitration-seam-01/figure.py
```

## Files

| File | Contents |
| --- | --- |
| `vm.hpp.patch`, `vm.cpp.patch` | The rank form in the VM |
| `population.cpp.patch`, `renewal.cpp.patch` | The `--arbitration` option for the two observers |
| `controls.cpp` | Rule controls written from the brief's tables, and the mirror and translation harnesses |
| `Makefile` | Builds the fork, the observers and the controls into `kernel/build/arbitration-seam/` |
| `run.py` | Validation, freezing and the primary run |
| `analyze.py` | Quantities, classes, attribution, square check and descriptive tables |
| `figure.py` | The overview figure (post hoc) |
| `revision.sha256` | Digests of the frozen files, including the source studies' frozen files |
| `results/validation/` | Validation worlds, controls and checks |
| `results/primary/` | The 96 primary worlds and the progress log |
| `results/analysis/` | Analysis tables and the generated summary |

## What this does not show

- **Which seam line, or how.** The rank form removes the major and minor seams together. Which line matters, and whether a seam acts through its position or its share of sites, is untested. The observers do not record where `RCCCJD` lives relative to the seam, so the mechanism is untested too.
- **An isotropic kernel.** The rank form keeps a directional order. Whether `RCCCJD` needs any preferred direction is a separate question.
- **The order apart from the bearing.** Both rank cells fetch along the order's top direction. Whether the order alone matters at a fixed bearing without the seam is untested.
- **Other shapes and sizes.** Only 96 × 24 and 24 × 24 ran under the rank form. Whether the size effect on squares, or the strip results at other shapes, remain without the seam is untested.
- **Differences hidden by the ceiling.** E2 and E3 were at their maximum in every rank world at 96 × 24.
- **A stage 3 prediction.** The study tests no prediction of the composition account.
- **Population effects of renewal and open-endedness.** None were tested, and the six-byte genome caps complexity.
- **Wider scope.** Only one cell, one founder and one substitution rate were run.
