# Which directional rule makes strip orientation matter?

Mainly the arbitration rule, with the bearing as a partner. The placement order made no difference. Under the preregistered rules, the genotype attribution (E2 and E3) is **Partly arbitration**, and the relationship attribution (F5) is **Mainly arbitration**. The reproduction guard held: RRR − MMM recovered the committed orientation difference on every primary endpoint.

- **Arbitration.** It was Principal on E3 and F5 and Contributing on E2. With v1's key, a living `RCCCJD` carrier was present at 92–98% of window levels, whichever way it fetched. With the mirrored key it was present at 7–18%.
- **Bearing.** It was Contributing on E2 and F5 and Negligible on E3. Fetching north instead of east left `RCCCJD` present but rarely in the filtered set.
- **Bearing × arbitration.** The interaction was Present (+) on E2 and F5. `RCCCJD` was in the filtered set at 76–81% of timepoints only when both rules were v1's (RRR and RMR). In the six other cells it was there at most 3.1% of the time.
- **Placement.** It was Negligible on every primary endpoint. The bearing–placement interaction was Absent on every one, so whether fetch and first placement were perpendicular or parallel made no detectable difference.
- **Blocks.** Blocks A and B gave the same class for every term and the same attributions.

All 224 new worlds were alive at the 4,194,304-tick horizon and reached every window level. None of the 236 loss starts in the new cells was renewed.

The brief's planning assessment for this outcome: the orientation effect comes largely from v1's tie-breaking order, and the user would decide whether to compare an isotropic arbitration as a kernel variable before any revision of the account (*assessment*, not a decision).

[Frozen protocol](protocol.md) · [Research brief](../../../docs/research/directional-rules-rq.md) · [Generated analysis summary](results/analysis/summary.md)

![RCCCJD persistence (E2), presence (E3) and fetch-dependent births (F5) in the eight frame cells, grouped by bearing and arbitration, with placement as the marker](directional-rules-overview.png)

## Material

- **Cells.** A 2 × 2 × 2 factorial at 96 × 24. Each directional rule has a reference frame R (v1) or a frame M mirrored across the diagonal (north ↔ east, south ↔ west). Cell names give the frames in the order bearing, placement, arbitration.
  - **Bearing.** The direction `J` and `S` use. Under R a newborn faces east; under M, north. `RCCCJD` has no turn instruction, so it fetches east under R and north under M (*code inspection*).
  - **Placement.** The order `R` tries. Under R an east-facing CPU tries north first, then east; under M, east first, then north.
  - **Arbitration.** The key for contested claims. Under R the smallest (x, y) wins, so in the interior a claim placing east beats one placing north, then south, then west. Under M the smallest (y, x) wins, so a claim placing north beats one placing east, then west, then south (*code inspection* of `kernel/src/vm.cpp`; north is +y).
- **Worlds.** The seven new cells ran on seeds 32001–32032, 224 worlds. Cell RRR is strip-lattice-01's 32 committed 96 × 24 worlds. MMM is v1's 24 × 96 strip seen in a mirror, apart from the founder's position and the random draws.
- **Fixed rules.** read_fetch access, retain reclamation, 20,000 ppm copy substitution, age limit 80, first-free placement, founder `R..CLD` at (24, 12), as in strip-lattice-01.
- **References.** The analysis recomputed the 160 endpoint values of the RRR worlds from their raw tables. All matched strip-lattice-01's committed table at its print precision. Δ_ref, the 96 × 24 minus 24 × 96 difference on block A, was recomputed the same way and matched the committed orientation table. [RRR reproduction](results/analysis/reproduce-rrr.tsv) · [Reference scale](results/analysis/reference.tsv)
- **Reach.** No world went extinct, stagnated or was unreached, and every renewal run completed. [Reach](results/analysis/reach.tsv)

## Primary endpoints under the preregistered rules

The window is Ḡ 4,096–16,384.
- **E2.** The share of the 49 window timepoints at which `RCCCJD` is in F(A) at t = 1,024.
- **E3.** The share of window levels with a living `RCCCJD` carrier, with no filter.
- **F5.** Fetch-dependent birth records by `RCCCJD` executors in the start window, per generation.

Cell means over 32 worlds, with E1 (in the filtered set at least once) and F1 (renewal per start) as secondary endpoints. [Per-cell values with intervals](results/analysis/cells.tsv) · [Per-world values](results/analysis/worlds.tsv)

| Cell | Fetches | Interior contests won by | E1 | E2 | E3 | F5 | F1 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| RRR | east | east-placing | 1 | 0.764 | 0.963 | 204 | 0.124 |
| RMR | east | east-placing | 1 | 0.811 | 0.962 | 238 | 0.137 |
| MRR | north | east-placing | 0.781 | 0.031 | 0.924 | 25.3 | 0.186 |
| MMR | north | east-placing | 0.594 | 0.017 | 0.980 | 27.0 | 0.181 |
| RRM | east | north-placing | 0.063 | 0.001 | 0.097 | 1.83 | 0.159 |
| RMM | east | north-placing | 0.063 | 0.002 | 0.070 | 1.35 | 0.162 |
| MRM | north | north-placing | 0.344 | 0.027 | 0.184 | 7.00 | 0.115 |
| MMM | north | north-placing | 0.281 | 0.027 | 0.185 | 8.72 | 0.128 |

Each rule's frame is coded +1 for R and −1 for M. An effect is the mean of the four cells where its code product is +1 minus the mean of the other four. Δ = Y(RRR) − Y(MMM) = M_B + M_P + M_A + I_BPA. Intervals are 95% bootstrap intervals from 10,000 seed resamples, each seed bringing its eight worlds. Main effects are Principal if the lower bound exceeds Δ_ref/2, Contributing if it exceeds δ = Δ_ref/4, Negligible if the interval lies within ±δ. Interactions are Present beyond ±δ and Absent within it. [Effects](results/analysis/effects.tsv)

| Term | E2 | E3 | F5 |
| --- | --- | --- | --- |
| Δ (RRR − MMM) | 0.737 (0.690 to 0.780) | 0.778 (0.689 to 0.862) | 195 (178 to 211) |
| Δ_ref (committed) | 0.760 | 0.795 | 195 |
| M_B, bearing | 0.369 (0.348 to 0.388) **Contributing** | −0.045 (−0.086 to −0.007) Negligible | 94.2 (88.1 to 100.0) **Contributing** |
| M_P, placement | −0.008 (−0.026 to 0.011) Negligible | −0.007 (−0.052 to 0.037) Negligible | −9.3 (−16.2 to −2.3) Negligible |
| M_A, arbitration | 0.391 (0.371 to 0.409) **Contributing** | 0.824 (0.785 to 0.859) **Principal** | 119 (113 to 124) **Principal** |
| I_BP | −0.015 Absent | 0.022 Absent | −7.6 Absent |
| I_BA | 0.395 (0.374 to 0.412) **Present (+)** | 0.056 Absent | 101 (94 to 107) **Present (+)** |
| I_PA | −0.008 Absent | −0.021 Absent | −8.7 Absent |
| I_BPA | −0.015 Absent | 0.007 Absent | −8.7 Absent |

**Reproduction guard.** The upper bound of Δ was above Δ_ref/2 on E2 and E3, and every interval of Δ contains Δ_ref. The factorial reproduced the orientation effect, so the attributions are reliable by the protocol.

## Attribution

| Group | Classes | Attribution | Block A | Block B |
| --- | --- | --- | --- | --- |
| Genotype (E2, E3) | bearing Contributing, Negligible; placement Negligible, Negligible; arbitration Contributing, Principal | **Partly arbitration** | Partly arbitration | Partly arbitration |
| Relationship (F5) | bearing Contributing; placement Negligible; arbitration Principal | **Mainly arbitration** | Mainly arbitration | Mainly arbitration |

[Attribution](results/analysis/attribution.tsv) · [Within blocks](results/analysis/attribution-blocks.tsv)

**Why the genotype label is "Partly".** Arbitration is the only rule that is Principal or Contributing on both E2 and E3. It is not Principal on E2 because E2 follows an AND pattern: it is high only where bearing and arbitration are both R. If a measure takes a value h in those two cells and ℓ in the other six, then M_B = M_A = I_BA = (h − ℓ)/2 and Δ = h − ℓ (*derived*). Each main effect is then half of Δ, at the Principal threshold of Δ_ref/2. Here M_A on E2 was 0.391 with a lower bound of 0.371, just under 0.380. The label reflects the interaction, not a weak arbitration effect.

**Relative orientation.** I_BP was Absent on E2, E3 and F5. The brief's separate question, whether perpendicular fetch and first placement as in v1 matter, has a negative answer at this resolution.

## Mirror of the tall strip (descriptive)

MMM on block A against strip-lattice-01's committed 24 × 96 worlds. The two differ in founder position and draw keys. Every interval of the difference includes 0. MMM was slightly lower on every measure. [Mirror table](results/analysis/mirror-tall.tsv)

| Measure | MMM | 24 × 96 | Difference (95% interval) |
| --- | ---: | ---: | --- |
| E1 | 0.188 | 0.375 | −0.19 (−0.50 to 0.13) |
| E2 | 0.014 | 0.028 | −0.014 (−0.041 to 0.011) |
| E3 | 0.115 | 0.174 | −0.059 (−0.203 to 0.079) |
| F5 | 3.99 | 8.40 | −4.4 (−12.6 to 3.0) |
| F1 | 0.123 | 0.148 | −0.025 (−0.099 to 0.033) |

## Secondary endpoints (descriptive)

Per-cell means from the frozen analysis; *executed run*. [Cells](results/analysis/cells.tsv) · [Secondary effects](results/analysis/secondary-effects.tsv)

- **Three regimes.** The cells fall into three groups by bearing and arbitration. Placement changed none of these measures by much.
  - **R·R** (fetch east, east-placing claims win). `RCCCJD` was abundant: 790–885 carriers on average, 41–46% of the living, in 23–24 clusters with a largest-cluster share of 0.71–0.78.
  - **M·R** (fetch north, east-placing claims win). It was present at almost every level but scarce and scattered: 65–69 carriers (3.4–3.6%), 12.5–13.1 clusters, largest-cluster share 0.32–0.34. It arose anew 0.76–0.83 times per generation, against 0.37–0.39 in R·R, and seldom passed the t = 1,024 persistence filter.
  - **··M** (north-placing claims win). It was rare: 2.8–24 carriers, 3.4–6.8 clusters, 0.02–0.06 origins per generation, and 1.4–1.8 global losses per world against 0.19–0.63 under arbitration R.
- **Fetch sources.** In R·R and M·M, where the winning placement direction is the fetch direction, 49–51% of `RCCCJD` births fetched from the carrier's own written reservation, and 45–47% from living neighbors. In R·M and M·R these shares were 26–27% and 63–64%. This is a bearing × arbitration interaction (I_BA 0.237); placement changed the share by less than 0.001. RRR and MMM did not differ (0.508 against 0.492), so self-execution does not track the orientation effect. The brief had assessed that placement decides where `RCCCJD` fetches from; at this density it did not.
- **Persistence at t = 4,096.** E2 at the longer filter followed the same pattern: 0.61–0.67 in R·R and at most 0.014 elsewhere.
- **Providers.** `RCCCJD` was the most common provider genotype of sampled starts in every cell, and `RCCCLD` the second. [Providers](results/analysis/providers.tsv)
- **Renewal.** F1 was 0.11–0.19 in every cell. None of the 246 loss starts, 236 in new cells and 10 in RRR, was renewed. [Loss starts](results/analysis/losses.tsv)

## Interpretation and limits

These are *assessments* unless marked.

- **The orientation effect is mostly v1's arbitration key.** Mirroring the key alone, with fetch still east along the long side, removed `RCCCJD` from 96 × 24 as thoroughly as transposing the lattice did. Mirroring only the bearing kept it present at almost every level, but scarce and short-lived. Mirroring placement did nothing detectable.
- **The bearing is a partner.** Persistence through the filter (E2) and the high birth rate (F5) needed fetch along the long side as well. Presence (E3) did not.
- **Two features of the key are confounded.** In the interior, v1's key is a fixed priority among placement directions. On the torus it also has a seam, where the claimant wrapping from x = W − 1 loses every contest at x = 0 (*code inspection*). Under R on 96 × 24, both the priority axis and the seam-crossing axis run along the 96-site side; under M, along the 24-site side. This study cannot tell which feature matters.
- **Relation to strip-lattice-01.** Its post hoc finding was that the east–west side mattered more than the north–south side. This study points to the arbitration key, together with the fetch direction, as the reason. Its classification of the composition account stands: the account must be revised or narrowed before any further stage 3 run, and this result bears on how.
- **Relation to lattice-size-01.** On a square, mirroring cannot change any main effect, by the mirror identity (*derived*). So this design cannot say whether the key also contributes to the size effect on squares. A comparison with an arbitration rule that has no preferred axis and no seam could.
- **Possible next steps** (none agreed):
  1. An isotropic arbitration as a kernel comparison variable, for example a seeded random priority per contest. It would need a rule settled in discussion first. It would test whether the orientation effect, and any part of the size effect, survives without v1's key.
  2. Separate the key's directional priority from its seam with study-local forks, before or instead of a kernel variable.
  3. Revise or narrow the composition account with arbitration and fetch direction in view, and state a new stage 3 prediction.

  On 2026-12-07 the user chose step 2. Its [brief](../../../docs/research/arbitration-seam-rq.md) was agreed on 2026-12-07, and its runs are recorded in [arbitration-seam-01](../arbitration-seam-01/README.md). It attributed the orientation effect to the key's seam: without the seam, `RCCCJD` persisted in both orientations.

## Validation

All 734 checks passed at revision `88ae5c3`, 67 of them recording information only, before any study seed ran in a new cell (*executed run*; [checks](results/validation/checks.tsv)).
- **Rule controls.** Fixed programs on 7 × 5 tori, in all eight cells, matched tables written from the brief. They covered the bearing at birth, after turns and after a restart; the jump direction; the placement order for every bearing and every set of blocked neighbors; and the arbitration winner in the interior, on both seams and in the corner.
- **Mirror identity.** Each cell on 96 × 24 equalled its complementary cell on 24 × 96, reflected, at every one of 4,096 ticks. All eight cells exercised births, jumps, neighbor reads, turns and contested claims.
- **v1 reproduction.** With every frame R, the fork reproduced six committed worlds byte for byte, in their tables, archives and hashes. These were lattice-size-01's and fetch-renewal-01's L24-29941, strip-lattice-01's primary S96x24-32001 at the full horizon, and its four 96 × 24 validation worlds.
- **Every cell.** At seeds 29941–29944, the bare and observed replays ended with the same hash. The census identities held, and the renewal observer agreed with the population observer. The eight cells ended with eight distinct hashes. A reverse-traversal run at -O0 gave the same tables.
- **Source files.** Every file frozen by the three source studies matched its digest, with one documented exception. strip-lattice-01's brief gained a sentence linking its results after that study ran. Its frozen version was verified from history, and the later change is confined to its header line ([protocol](protocol.md#clarifications-of-the-brief)).
- **Analysis.** `analyze.py test` ran end to end on the validation worlds as a code test.

## Run record

- **Code and protocol.**
  - Implemented in `cdb4516`. Two validation fixes came in `88ae5c3`: reading a committed hash from its log file, and allowing a source brief's header line to change. Validated at `88ae5c3` and frozen in `7e7206d`, before any study seed ran in a new cell.
  - An earlier validation attempt stopped on the two faults fixed in `88ae5c3`. A rerun started before that commit was stopped a minute in and restarted, so that the checks record `88ae5c3`. The protocol discloses a development run of the 32 validation-length worlds, used to debug the analysis.
  - `run.py` checked the 30 frozen digests in [revision.sha256](revision.sha256) at the start of every primary call. They still match.
  - Each world's `log.txt` records the command, the repository revision when the driver call started, the end hash, wall time and peak memory. The revisions differ only in committed results.
  - The reference kernel and every earlier study are unchanged.
- **Calls.**
  - The driver ran in 11 calls with `--deadline 6900`, four worlds at a time. The third call was started as a detached process by mistake. It ran and committed normally, and a separate wait tracked its exit.
  - No world failed. [Progress log](results/primary/progress.log)
- **Cost.**
  - Worlds took 903–1,352 s, population and renewal together, and peak memory was at most 1.1 GB.
  - The 224 worlds used 67.3 CPU-hours, against the revised estimate of 87–100. Wall time was about 17 hours.
- **Post hoc material.** [figure.py](figure.py) was written after the analysis had been read. It reads `results/analysis/cells.tsv` only and draws the figure.

```sh
make -C kernel/runs/directional-rules-01
python3 kernel/runs/directional-rules-01/run.py validate
python3 kernel/runs/directional-rules-01/run.py freeze
python3 kernel/runs/directional-rules-01/run.py primary --deadline 6900   # repeat until progress.log says "primary complete"
python3 kernel/runs/directional-rules-01/analyze.py primary
python3 kernel/runs/directional-rules-01/figure.py
```

## Files

| File | Contents |
| --- | --- |
| `vm.hpp.patch`, `vm.cpp.patch` | The three frames in the VM |
| `population.cpp.patch`, `renewal.cpp.patch` | The `--frames` option for the two observers |
| `controls.cpp` | Rule controls written from the brief's tables, and the mirror-identity harness |
| `Makefile` | Builds the fork, the observers and the controls into `kernel/build/directional-rules/` |
| `run.py` | Validation, freezing and the primary run |
| `analyze.py` | Effects, classes, attribution and descriptive tables |
| `figure.py` | The overview figure (post hoc) |
| `revision.sha256` | Digests of the frozen files, including the source studies' frozen files |
| `results/validation/` | Validation worlds, controls and checks |
| `results/primary/` | The 224 primary worlds and the progress log |
| `results/analysis/` | Analysis tables and the generated summary |

## What this does not show

- **A mechanism.** The design separates rules, not mechanisms. Why the key matters, through its directional priority, its seam or something else, is untested.
- **An isotropic kernel.** Mirroring moves an axis. It does not test a rule without a preferred axis.
- **Fetch and read separately.** The bearing frame moves `J` and `S` together, and `RCCCJD` uses only `J`.
- **Other shapes.** Only 96 × 24 was run. Whether the attribution holds at 48 × 12, at 128 × 32 or on squares is untested; on squares only interactions can act.
- **A stage 3 prediction.** The study tests no prediction of the composition account.
- **Population effects of renewal and open-endedness.** None were tested, and the six-byte genome caps complexity.
- **Wider scope.** Only one cell, one founder and one substitution rate were run.
