# Does RCCCJD persist on strips as in the square with the same number of sites?

No. Under the preregistered rules, both verdicts on the composition account are **Not supported**. At a fixed number of sites N, lattice shape changed whether the fetch-requiring genotype `RCCCJD` persisted, and the direction depended on the strip's orientation.

- **Wide strips (W > H).** Every wide strip kept `RCCCJD` at or above the level of the square with the same N. At 96 × 24, `RCCCJD` was in the filtered set at 76% of window timepoints, against 23% at 48 × 48 (same N) and 77% at 64 × 64. E2 and E3 were Beyond M there, and fetch-dependent births per generation (F5) were Beyond M at 96 × 24 and 128 × 32.
- **The tall strip.** The transposed check 24 × 96 has the same N as 96 × 24. It kept `RCCCJD` at 3% of timepoints. Orientation was flagged on all three genotype endpoints, so by the protocol the primary classification holds for wide strips only.
- **Rival accounts.** Neither the short-side nor the long-side label held. The result is labelled *other shape effect*.
- **Renewal.** Renewal per start (F1) was Inconclusive at every strip, as the brief expected. None of the 60 loss starts in the primary strips was renewed.

Post hoc, lengthening the east–west side W raised persistence much more than lengthening the north–south side H by the same factor. `RCCCJD` always fetches from its east neighbor (*code inspection*). Whether that axis is the cause was not tested.

All 112 worlds were alive at the 4,194,304-tick horizon and reached every window level. By the brief, the composition account must be revised or narrowed before any further stage 3 run.

[Frozen protocol](protocol.md) · [Research brief](../../../docs/research/strip-lattice-rq.md) · [Generated analysis summary](results/analysis/summary.md)

![RCCCJD persistence (E2 and E3) for the four reference squares, three wide strips and the tall strip, plotted against N and against the east–west side W](strip-lattice-overview.png)

## Material

- **Strips.** 48 × 12, 96 × 24 and 128 × 32 tori, 32 worlds each, seeds 32001–32032. The orientation check 24 × 96 ran on block A seeds 32001–32016.
- **Cell.** read_fetch access, retain reclamation, age limit 80, 20,000 ppm substitution, first-free placement, founder `R..CLD` at (⌊W/4⌋, ⌊H/2⌋). These are lattice-size-01's settings, with only `--size` changed.
- **References.** The 128 committed worlds of lattice-size-01 and fetch-renewal-01, 32 per square size. The analysis recomputed their 640 endpoint values from the committed raw tables. All 640 matched the committed tables at those tables' print precision. [Reproduction](results/analysis/reproduce.tsv)
- **Reach.** No world went extinct, stagnated or was unreached. The lowest Ḡ at the horizon was 92,960, against 20,480 needed. Every renewal run completed, and its census equalled the population census at every level. [Reach](results/analysis/reach.tsv)

## Primary endpoints under the preregistered rules

The window is Ḡ 4,096–16,384.
- **E1.** `RCCCJD` is in F(A) at t = 1,024 at one or more of the 49 window timepoints.
- **E2.** The share of those timepoints at which it is in F(A).
- **E3.** The share of window levels with a living carrier, with no filter.
- **F5.** Fetch-dependent birth records in the start window per generation.
- **F1.** The share of confirmed sampled starts renewed at depth ≥ 1.

Each strip is compared with M, the square with the same N, and R, the rival square. The margin δ is a quarter of the gap between M and R. The class comes from 95% bootstrap intervals of the differences a = (X − M)·s, b = (X − R)·s and c = (X − midpoint)·s. The first rule that applies sets the class:
1. Beyond M: the lower bound of a > δ.
2. Beyond R: the upper bound of b < −δ.
3. Nearer M: the lower bound of c > 0.
4. Nearer R: the upper bound of c < 0.
5. Otherwise Inconclusive.

[Classes](results/analysis/classes.tsv) · [Margins](results/analysis/margins.tsv) · [Per-world values](results/analysis/worlds.tsv)

| Strip | Endpoint | Strip | M | R | δ | 95% interval of c | Lower bound of a | Class | Stage 3 |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | --- | --- |
| 48 × 12 | E1 | 0.438 (14/32) | 0.125 | 0.875 | 0.188 | −0.125 to 0.250 | −0.500 | Inconclusive | inconclusive |
| | E2 | 0.059 | 0.005 | 0.233 | 0.057 | 0.016 to 0.099 | −0.091 | Nearer M | success |
| | E3 | 0.175 | 0.070 | 0.657 | 0.147 | 0.093 to 0.280 | −0.188 | Nearer M | success |
| | F5 | 8.24 | 1.07 | 65.2 | 16.0 | 16.2 to 33.4 | −11.9 | Nearer M | success |
| | F1 | 0.122 (27 worlds) | 0.108 | 0.146 | 0.0095 | −0.035 to 0.040 | −0.061 | Inconclusive | inconclusive |
| 96 × 24 | E1 | 1 (32/32) | 0.875 | 0.125 | 0.188 | 0.422 to 0.578 | 0.031 | Nearer M | success |
| | E2 | 0.764 | 0.233 | 0.005 | 0.057 | 0.598 to 0.690 | **0.469** | **Beyond M** | failure |
| | E3 | 0.963 | 0.657 | 0.070 | 0.147 | 0.528 to 0.668 | **0.186** | **Beyond M** | failure |
| | F5 | 204 | 65.2 | 1.07 | 16.0 | 153 to 188 | **117** | **Beyond M** | failure |
| | F1 | 0.124 | 0.146 | 0.108 | 0.0095 | −0.025 to 0.017 | −0.041 | Inconclusive | inconclusive |
| 128 × 32 | E1 | 1 (32/32) | 0.969 | 0.375 | 0.148 | 0.234 to 0.422 | 0 | Nearer M | success |
| | E2 | 0.959 | 0.771 | 0.023 | 0.187 | 0.533 to 0.597 | 0.138 | Nearer M | success |
| | E3 | 1 | 0.975 | 0.170 | 0.201 | 0.379 to 0.475 | 0 | Nearer M | success |
| | F5 | 464 | 273 | 5.26 | 67.0 | 305 to 345 | **164** | **Beyond M** | failure |
| | F1 | 0.144 | 0.141 | 0.119 | 0.0056 | −0.004 to 0.032 | −0.016 | Inconclusive | inconclusive |

How to read the table:
- Strip, M and R are means over worlds. M and R are 24 × 24 and 48 × 48 for 48 × 12, 48 × 48 and 24 × 24 for 96 × 24, and 64 × 64 and 32 × 32 for 128 × 32.
- A positive a means the strip lies beyond M, on the side away from R.
- The brief counts Nearer M as a success, Nearer R or Beyond either reference as a failure, and Inconclusive as inconclusive.

**Stage 3 record.** Of the 15 strip–endpoint classes:
- 7 are successes;
- 4 are failures, all Beyond M;
- 4 are inconclusive (48 × 12 E1 and every F1).

The loss check is a success.

**Direction.** Every wide strip's mean of E1–E3 and F5 lay above its M. Two of the "Nearer M" successes are close to failing:
- At 128 × 32, E2's point estimate of a was 0.188, against δ = 0.187. Its lower bound, 0.138, kept it inside.
- At 48 × 12, the strip moved from M toward R, the long-side direction, but stayed nearer M.

**Within blocks.** Each seed block was classified against its own reference worlds. [Block classes](results/analysis/classes-blocks.tsv)
- 96 × 24 E2 and both F5 failures were Beyond M in both blocks.
- 96 × 24 E3 was Beyond M in block B and Nearer M in block A, where the lower bound of a was 0.110 against δ = 0.147.
- 48 × 12 E2 was Inconclusive in each block, though Nearer M over all 32 worlds.
- Every other class matched the full-set class in both blocks.

## Verdicts

[Verdicts](results/analysis/verdicts.tsv)

| Verdict | Rule | Result |
| --- | --- | --- |
| Persistence (E1–E3) | Supported if all nine pairs are Nearer M; Not supported if any is Nearer R or Beyond either reference | **Not supported**: 96 × 24 E2 and E3 Beyond M |
| Relationship (F5, F1, loss check) | Not supported if any F5 or F1 is Nearer R or Beyond, or any loss start is renewed | **Not supported**: F5 Beyond M at 96 × 24 and 128 × 32 |
| Short-side-like | E2 and E3 Nearer R or Beyond R at both 96 × 24 and 128 × 32 | no: both strips lay above M |
| Long-side-like | E2 and E3 Nearer R at 48 × 12 and Beyond M at 96 × 24 | no: 96 × 24 held, 48 × 12 was Nearer M |
| Other shape effect | A verdict is Not supported and neither label holds | **yes** |

The persistence failure is not a strip at a floor or ceiling being pushed past a reference. At 96 × 24 the lower bound of a was 0.47 on E2, eight times δ. The strip's mean, 0.764, is close to the 64 × 64 square's 0.771, though 64 × 64 has 1.8 times as many sites.

**Loss check.** Every loss start was confirmed and none was renewed. [Loss starts](results/analysis/losses.tsv)

| Strip | Loss starts | Renewed | Executor outlived provider | Provider outlived or tied |
| --- | ---: | ---: | ---: | ---: |
| 48 × 12 | 50 | 0 | 22 | 28 |
| 96 × 24 | 10 | 0 | 5 | 5 |
| 128 × 32 | 0 | — | — | — |
| 24 × 96 (descriptive) | 29 | 0 | 17 | 12 |

This repeats fetch-renewal-01, where no start next to a global loss was renewed.

## Orientation check (descriptive)

The 24 × 96 strip is 96 × 24 turned by 90°. Both have N = 2,304 and the same side lengths. On block A seeds, the difference is the 24 × 96 mean minus the 96 × 24 mean. A genotype endpoint is flagged when the difference and its whole 95% interval lie beyond 96 × 24's δ. [Orientation](results/analysis/orientation.tsv)

| Endpoint | 96 × 24 | 24 × 96 | Difference | 95% interval | δ | Flagged |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| E1 | 1 (16/16) | 0.375 (6/16) | −0.625 | −0.875 to −0.375 | 0.188 | **yes** |
| E2 | 0.788 | 0.028 | −0.760 | −0.813 to −0.699 | 0.057 | **yes** |
| E3 | 0.968 | 0.174 | −0.795 | −0.912 to −0.657 | 0.147 | **yes** |
| F5 | 204 | 8.40 | −195 | −215 to −171 | 16.0 | not flagged by rule |
| F1 | 0.121 | 0.148 | +0.027 | −0.025 to 0.098 | 0.0095 | not flagged by rule |

All three genotype endpoints are flagged. By the protocol, **orientation interacts with shape, and the primary classification holds for wide strips only.** The difference is not small: turning the strip moved E2 from about the 64 × 64 level to about the 32 × 32 level.

**Tall strip against the squares (post hoc).** The frozen rule was applied to 24 × 96 after the verdicts had been read. It used M = 48 × 48 (same N), R = 24 × 24 (same short side), 96 × 24's margins and block A worlds. It gave:
- E1 Inconclusive;
- E2, E3 and F5 Nearer R;
- F1 Inconclusive.

So the tall strip behaved like the square with its short side, the pattern the short-side account predicted for wide strips. [Supplement](results/supplement/orientation-classes.tsv)

## Which side mattered (post hoc, descriptive)

Read against N alone, the shapes do not line up: at N = 2,304, E2 was 0.028 on the tall strip, 0.233 on the square and 0.764 on the wide strip. Comparing shapes that share one side:

| Change | From | To | E2 | E3 |
| --- | --- | --- | --- | --- |
| W × 4 at H = 24 | 24 × 24 | 96 × 24 | 0.005 → 0.764 | 0.070 → 0.963 |
| W × 4 at H = 32 | 32 × 32 | 128 × 32 | 0.023 → 0.959 | 0.170 → 1 |
| H × 4 at W = 24 | 24 × 24 | 24 × 96 | 0.005 → 0.028 | 0.070 → 0.174 |
| H × 4 at W = 48 | 48 × 12 | 48 × 48 | 0.059 → 0.233 | 0.175 → 0.657 |

Lengthening the east–west side raised persistence far more than lengthening the north–south side by the same factor. W alone does not order the sets either: 48 × 12 lies well below 48 × 48. The figure above shows both views. [Per-set means](results/supplement/extent.tsv)

The kernel's rules make the two axes differ (*code inspection* of the [contract](../../../docs/r0-kernel-contract.md)):
- **Fetch axis.** A newborn faces east, and `RCCCJD` has no turn instruction, so every `RCCCJD` carrier jumps into, and fetches from, its east neighbor.
- **Placement order.** Its offspring are placed north first, then east, south and west.
- **Arbitration.** A contested claim goes to the smallest x, then y.

Which of these, if any, produces the effect was not tested.

**Which genotypes persisted.** At t = 1,024, the genotypes in F(A) most often are shown below (mean share of window timepoints). The assay class of every genotype listed is independent, except `RCCCJD`, which is fetch-requiring. [Dominant genotypes](results/supplement/dominant.tsv)

| Set | First | Second | Third |
| --- | --- | --- | --- |
| 24 × 24 | `RCCCLD` 0.07 | `RCCLDH` 0.02 | `RCCLDP` 0.02 |
| 48 × 12 | `RCCCLD` 0.10 | `RCCCJD` 0.06 | `RCCLDL` 0.03 |
| 48 × 48 | `RCCCLD` 0.48 | `RCCCJD` 0.23 | `RCCLDC` 0.07 |
| 96 × 24 | `RCCCJD` 0.76 | `RCCCLD` 0.51 | `RRCCLD` 0.02 |
| 24 × 96 | `RCCCLD` 0.12 | `RCCLDP` 0.09 | `RCCLDL` 0.07 |
| 64 × 64 | `RCCCLD` 0.81 | `RCCCJD` 0.77 | `RHCCLD` 0.03 |
| 128 × 32 | `RCCCJD` 0.96 | `RCCCLD` 0.56 | `RHCCLD` 0.02 |

- **Wide strips.** Only on wide strips did `RCCCJD` lead its independent relative `RCCCLD`.
- **Tall strip.** It looked like the small squares. `RCCCLD` led, and many one-byte variants of `RCCLD` followed, each at 6–9% of timepoints.

## Secondary endpoints (descriptive)

Means over worlds unless marked as medians. Columns are grouped by N. Squares are from lattice-size-01 and fetch-renewal-01. [Secondary endpoints](results/analysis/secondary.tsv)

| Endpoint | 24 × 24 | 48 × 12 | 48 × 48 | 96 × 24 | 24 × 96 | 64 × 64 | 128 × 32 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| N | 576 | 576 | 2,304 | 2,304 | 2,304 | 4,096 | 4,096 |
| E1 at t = 4,096 | 0.125 | 0.438 | 0.875 | 1 | 0.313 | 0.969 | 1 |
| E2 at t = 4,096 | 0.005 | 0.059 | 0.149 | 0.606 | 0.013 | 0.477 | 0.779 |
| Living carriers per level | 3.9 | 23.2 | 237 | 790 | 22.9 | 1,049 | 1,730 |
| Share of the living | 0.008 | 0.049 | 0.125 | 0.413 | 0.012 | 0.309 | 0.508 |
| Clusters when present (median) | 3 | 4.3 | 22 | 24 | 8.3 | 47 | 43 |
| Largest cluster's share (median) | 0.73 | 0.79 | 0.48 | 0.72 | 0.59 | 0.52 | 0.75 |
| Correlation length ξ (median) | 1 | 2 | 2 | 2 | 2.3 | 3 | 2 |
| Join ratio | 36.5 | 13.3 | 30.4 | 4.4 | 51.6 | 5.9 | 2.0 |
| Origins per generation | 0.014 | 0.024 | 0.324 | 0.386 | 0.052 | 0.837 | 0.642 |
| Filter-free global losses per world | 1.34 | 1.66 | 1.59 | 0.31 | 1.88 | 0.09 | 0 |
| `RCCCJD` births fetching from a living neighbor | 0.462 | 0.454 | 0.453 | 0.452 | 0.464 | 0.452 | 0.451 |
| Extended window: worlds with `RCCCJD` in F(A) | 0 | 0.469 | 0.938 | 1 | 0 | 1 | 1 |
| Extended window: share of levels with a carrier | 0.015 | 0.066 | 0.588 | 0.952 | 0.043 | 0.995 | 1 |
| P1 total novelty | 42.9 | 36.2 | 13.4 | 3.9 | 52.0 | 3.7 | 2.4 |
| P2 mean change | 1.17 | 1.08 | 0.76 | 0.39 | 1.66 | 0.38 | 0.28 |
| P3 mean ecology | 0.236 | 0.212 | 0.176 | 0.139 | 0.703 | 0.119 | 0.111 |
| P4 mean new activity | 7,135 | 8,745 | 26,695 | 25,270 | 20,670 | 27,393 | 25,420 |
| P4, neutral shadow | 417 | 418 | 423 | 449 | 414 | 439 | 461 |
| F2, depth ≥ 2 | 0.029 | 0.028 | 0.040 | 0.036 | 0.049 | 0.042 | 0.039 |
| F3, provider continuity | 0.042 | 0.063 | 0.050 | 0.043 | 0.049 | 0.046 | 0.042 |
| F4, kin share of records | 0.55 | 0.60 | 0.69 | 0.69 | 0.60 | 0.69 | 0.68 |
| Handoff share | 0.59 | 0.61 | 0.68 | 0.67 | 0.66 | 0.67 | 0.67 |
| Maximum depth | 1.4 | 2.1 | 2.7 | 2.8 | 2.5 | 3.1 | 3.0 |

Notes on the table:
- **Carriers.** The higher persistence of wide strips came with more carriers. At 96 × 24, 41% of the living were `RCCCJD` carriers, against 12% at 48 × 48. The tall strip had about as many carriers as 48 × 12, which has a quarter of its sites.
- **Pattern scale.** The median ξ was 1–3 on every shape and was censored at ⌊min(W, H)/2⌋ in under 1% of levels. Carrier patterns were short-range everywhere, as the brief assumed. Wide strips held more of their carriers in the largest cluster than squares of the same N.
- **Fetch sources.** The share of `RCCCJD` births fetching from a living neighbor stayed near 0.45 on every shape, so carriers fetched in the same way. The shapes differed in how many carriers there were.
- **Continuity endpoints.** P1–P3 use t = N, the same filter as the same-N square. The tall strip's persistent set was the most diverse and changed most (P3 0.70, P2 1.66). This matches its many co-persisting `RCCLD` variants.
- **Strategy classes.** At t = N, the fetch-requiring class was established in 14, 32, 32 and 5 worlds at 48 × 12, 96 × 24, 128 × 32 and 24 × 96. No read-requiring, both-requiring or either-sufficient genotype was established on any strip.
- **Renewal endpoints.** F1 was 0.12–0.15 on every shape, so renewal per start did not follow persistence. On 96 × 24 and 128 × 32, F2–F4, the handoff share and the maximum depth were close to the same-N square's values. At 48 × 12, F3, F4 and the maximum depth were higher than at 24 × 24, which had few starts. On 24 × 96, F4 was 0.60, against 0.69 at 48 × 48.
- **Providers.** `RCCCJD` itself was the provider in 77%, 86% and 87% of confirmed sampled starts at 48 × 12, 96 × 24 and 128 × 32, and in 72% at 24 × 96. [Providers](results/analysis/providers.tsv)

## Relation to the earlier studies

- **Lattice-size-01.** Its README left open whether size acted through the number of sites or the side length. Here, the number of sites alone did not predict persistence. Shape at a fixed N moved it in both directions.
- **Fetch-renewal-01.** F1 stayed at 0.12–0.15, within the range of the squares. The loss check again found no renewal.
- **Geometry-01** ([README](../geometry-01/README.md); its own executed runs). An earlier study in this repository changed the shape of a 64-site torus for a reader genotype that reads its east neighbor. Only the wide 16 × 4 fields produced encounters with a compatible living eastern reader: three in 256 seeds, against none in 8 × 8 and 4 × 16. Its report judged them too scarce for inference. That study used a different genotype, channel and endpoint, but the same kernel asymmetry. The strip brief did not cite it.
- **Spatial-transport-01 and bearing-handoff-01.** These studies randomized newborn or read bearing through study-local forks of the kernel, which left the reference kernel unchanged. They are precedents for separating the directional rules, not results about `RCCCJD`.

## Interpretation and limits

- **The account as stated fails.** Composition by N did not predict persistence on strips. At a fixed N, shape moved E2 from 0.03 to 0.76. Carrier number still went with persistence: shapes with more carriers kept `RCCCJD` longer. But shape changed how many carriers a given N supported.
- **What lattice-size-01 left open.** That study's size effect cannot be attributed to N alone. The relevant spatial length appears to be the east–west side, but that comes from a post hoc comparison of eight sets, not a test.
- **Renewal.** F1 had too little resolution to place any strip between references, as the brief expected. The loss check again found no renewal after a global loss.
- **Orientation.** Only one transposed shape was run, on half the seeds. The two other wide strips have no tall counterpart. Which kernel asymmetry matters is untested.
- **Scope.** One cell, one founder, one substitution rate and N up to 4,096. The six-byte genome caps complexity, so nothing here bears on open-ended growth.
- **Literature.** As agreed (brief decision 10), no search on habitat shape at a fixed area was made before freezing. That gap matters more now that shape had an effect. Geometry-01, above, is the only shape comparison found in this repository. A [search made after this report](../../../docs/research/habitat-shape-prior-work.md) found no study that varies lattice aspect ratio at a fixed number of sites. The ecological shape effects it found act through edges or a downstream end, which a torus lacks. The closest analogues are anisotropic finite-size scaling and orientation effects on directed graphs.

**What this means for stage 3.** The brief requires the account to be revised or narrowed before any further stage 3 run. Options for discussion (none agreed):
1. **Narrow it.** N predicts persistence among squares only.
2. **Revise it.** Persistence depends on extent along the kernel's fetch or placement axis, in addition to N. Test the revision with shapes that change W at a fixed H, and H at a fixed W, including transposes of every strip.
3. **Separate the asymmetries.** Use supplied-program assays or a study-local fork that changes one directional rule, such as newborn bearing or placement order, as spatial-transport-01 and bearing-handoff-01 did for readers. This needs its own agreed rule.

On 2026-12-03 the user chose option 3. Its [brief](../../../docs/research/directional-rules-rq.md) was agreed the same day; the runs are recorded in [directional-rules-01](../directional-rules-01/README.md). It traced the orientation effect mainly to the arbitration key, with the fetch direction as a partner; placement made no detectable difference.

## Validation

Validation ran on seeds 29941–29944 before any study seed. All 253 checks passed; 46 of them record information only. [Checks](results/validation/checks.tsv)

- **Frozen sources.** Every file frozen by lattice-size-01 and fetch-renewal-01 had its recorded digest.
- **Controls and fixtures.** Both observers' controls and fixtures equalled their committed validation records. The rectangular harness gave the expected values on seven hand-built tori.
- **Regression.** Rerunning 24 × 24 at seed 29941 through the new driver reproduced both source studies' validation worlds. The tables were identical, and so were all twelve gzip archives.
- **Identity.** In 16 short worlds at all four shapes, every listed identity held: shape, bare hash, census, ρ length, fork births, renewal census, hashes, digest, ledger and replay.
- **Reverse traversal.** 96 × 24 at `-O0` with reverse site traversal gave identical tables.
- **Analysis test and timing.** Both ran. Their outputs were not interpreted.

## Run record

- **Code and protocol.**
  - Implemented in `513432e`. A tab fix to the validation writer came in `952b429`. Validated in `2acf359` and frozen in `6ac354f`, before any study seed ran.
  - `run.py` checked the 20 frozen digests in [revision.sha256](revision.sha256) at the start of every primary call. They still match.
  - Each world's `log.txt` records the command, the repository revision when the driver call started, the end hash, wall time and peak memory. The revisions are `6ac354f`, `f33be53`, `012c4ec`, `a0f8a8f`, `fc4b4ef`, `86e777c` and `9638a9c`. They differ only in committed results.
  - The kernel and both earlier studies are unchanged.
- **Calls.**
  - The driver ran in seven calls with `--deadline 6900`, four worlds at a time.
  - A container restart ended the first call 35 minutes in. Two finished 96 × 24 worlds were kept and committed by hand. Four unfinished worlds were discarded and later rerun from the start; the progress log records them.
  - Some progress-log lines and four finished worlds were also committed by hand between the driver's own commits. This changed no world.
  - No world failed. [Progress log](results/primary/progress.log)
- **Cost.**
  - Worlds took 191–208 s at 48 × 12, 935–1,187 s at 96 × 24, 2,100–2,426 s at 128 × 32 and 863–1,063 s at 24 × 96, population and renewal together.
  - Peak memory was at most 1.9 GB.
  - The kept worlds used 35.3 CPU-hours, against an estimate of about 44. Wall time was about 9.5 hours.
- **Post hoc material.** [supplement.py](supplement.py) was written after the verdicts had been read. It reads committed tables only. It writes [results/supplement/](results/supplement/) and the figure.

```sh
make -C kernel/runs/strip-lattice-01
python3 kernel/runs/strip-lattice-01/run.py validate
python3 kernel/runs/strip-lattice-01/run.py primary --deadline 6900   # repeat until progress.log says "primary complete"
python3 kernel/runs/strip-lattice-01/analyze.py primary
python3 kernel/runs/strip-lattice-01/supplement.py
```

## What this does not show

- **A mechanism.** Shape and orientation mattered. Which directional rule is responsible, and whether through carrier number, kin arrangement or wrap distance, is untested.
- **A replacement account.** The W and H comparison is post hoc. It suggests a revision but does not test one.
- **Population effects of renewal.** None were tested, for the reasons in the [decision report](../../../docs/research/relationship-renewal-decision.md#3-can-a-population-effect-be-attributed-to-renewal).
- **Other cells and settings.** Only the read_fetch-retain cell was run, with one founder and one substitution rate.
