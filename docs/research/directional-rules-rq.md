# Which directional rule makes strip orientation matter?

**Agreed 2026-12-03.** The [strip-lattice-01 report](../../kernel/runs/strip-lattice-01/README.md#interpretation-and-limits) listed three responses to its verdicts. The user chose the third: separate the kernel's directional rules with study-local forks. This brief sets out how. Every choice under [decisions](#decisions), including the fork rules, was agreed as recommended on 2026-12-03. The runs, protocol and validation are in [directional-rules-01](../../kernel/runs/directional-rules-01/README.md). Reference values are *derived* from the committed tables of strip-lattice-01 unless marked otherwise.

**Question.** Start from the strip-lattice-01 cell on the 96 × 24 torus. Mirror one directional kernel rule at a time across the diagonal, so that its axis turns by 90°. The rules are:
- the bearing that fetch and read use;
- the order in which offspring sites are tried;
- the order in which contested claims are awarded.

Which mirrored rule removes the persistence that `RCCCJD` had on the wide strip and lacked on the tall one?

## Why this study

- **The orientation effect.** 96 × 24 and 24 × 96 have the same number of sites and the same side lengths. On block A seeds, `RCCCJD` was in the filtered set at 79% of window timepoints on the wide strip and at 3% on the tall one ([orientation check](../../kernel/runs/strip-lattice-01/README.md#orientation-check-descriptive)).
- **A directional rule must carry it** (*derived*). If every rule were unchanged by swapping the axes, a W × H torus and its H × W transpose would be the same system. So at least one rule that tells east–west from north–south carries the difference. v1 has three ([below](#the-three-directional-rules-in-v1)).
- **The post hoc comparison cannot say which.** Lengthening the east–west side raised persistence more than lengthening the north–south side ([which side mattered](../../kernel/runs/strip-lattice-01/README.md#which-side-mattered-post-hoc-descriptive)). But on a wide strip, all three rules line up with W:
  - fetch runs along the long side;
  - the first placement try runs along the short side;
  - arbitration keys first on the long-side coordinate.
- **A revision depends on the answer** (*assessment*).
  - If the fetch rule carries the effect, a revised account would use extent along the fetch axis.
  - If the placement rule carries it, the revision would use extent along the placement axis.
  - If arbitration carries it, the effect comes from v1's tie-breaking order, and revising the account of persistence would be the wrong response.
- **Literature.** The [habitat-shape search](habitat-shape-prior-work.md) found no study of aspect ratio at a fixed number of sites.
  - **Closest analogue.** Lieberman, Hauert and Nowak 2005: on a directed cycle, the orientation of interaction relative to offspring placement alone changes which strategy is favored.
  - **Method precedent.** [Bearing-handoff-01](../../kernel/runs/bearing-handoff-01/README.md), in this repository, ran a 2 × 2 factorial over read direction and placement direction using study-local patches. There, the read-direction rule carried the effect and the placement rule did not.

## The three directional rules in v1

*Code inspection* of the [contract](../r0-kernel-contract.md) and `kernel/src/vm.cpp`.

| Rule | v1 transition | Effect on `RCCCJD` |
| --- | --- | --- |
| Bearing | A newborn or restarted CPU faces east. `J` jumps to, and `S` selects, the neighbor in the bearing direction. `>` turns the bearing clockwise. | It has no `>`, so it always fetches from its east neighbor. |
| Placement | `R` tries the direction left of the bearing first, then the others clockwise: N, E, S, W for an east-facing CPU. | Its offspring go north if that site is free, otherwise east, then south, then west. |
| Arbitration | A contested free site goes to the claimant with the smallest (x, y). | Away from the wrap seams, a claim placing east beats one placing north, then south, then west. On the column x = 0, the claimant wrapping from x = W − 1 loses to every other. |

**Placement decides where `RCCCJD` fetches from in about half of its births.**
- In dead-code-01's ledger, 51% of `RCCCJD` births in read_fetch-retain fetched from the carrier's own reservation ([dependent strategies](../../kernel/runs/dead-code-01/README.md#dependent-strategies-and-rcccjd); *executed run*). After `RCC`, its `J` jumped into its own reservation and ran the bytes it had just written there.
- This is possible only when the reservation lies in the bearing direction. Under v1, that happens when the north site is taken and the east site is free (*code inspection*).
- So fetch and placement interact through this self-execution. Their relative orientation is a candidate cause as well as each axis alone (*assessment*).

**The other rules do not depend on the axes:**
- **Schedule.** Updates are synchronous. Strip-lattice-01's reverse-traversal check gave identical tables (*executed run*).
- **Substitution draws.** Each draw is keyed by seed, tick, site index and destination offset. Changing which site has which index relabels independent draws (*assessment*).
- **Founder position.** Without the arbitration seam, every site of a torus would be equivalent. The founder's position therefore matters only through the seam and the draw keys (*derived*).

## Fork rules

**Mirror.** μ exchanges north with east and south with west; it is the reflection across the diagonal x = y. Each directional rule gets a frame: reference (R) or mirrored (M).

**Transitions** (agreed). Every CPU keeps its v1 bearing b: east at birth and restart, turned clockwise by `>`.
1. **Bearing frame φ_B.** `J` and `S` use direction φ_B(b) instead of b. A missing neighbor, a denied permission and every failure effect stay as in v1.
2. **Placement frame φ_P.** First-free placement tries φ_P applied to v1's sequence: first φ_P(left of b), then φ_P of each next direction clockwise. Directed placement tries only φ_P(left of b). With no free site, `R` leaves PC and registers in place, as in v1.
3. **Arbitration frame φ_A.** A contested site goes to the claimant with the smallest key: (x, y) under R, (y, x) under M. Losers wait for the next tick, as in v1.

With all three frames R, this is v1 exactly.

**State, hash and observers.**
- The frames are part of the run configuration.
- The state hash adds them only when one is M, so v1 hashes are unchanged.
- A CPU stores φ_B(b), the direction it actually uses, so `J`, `S` and observer lookups read it unchanged; `>` and placement map it back through φ_B, which is its own inverse ([protocol](../../kernel/runs/directional-rules-01/protocol.md#fork-implementation)).
- Observer columns that look up the bearing neighbor must use φ_B(b).

**Directions for an east-born CPU that never turns:**

| Frame | R | M |
| --- | --- | --- |
| Bearing: fetch and read | east | north |
| Placement: tries in order | N, E, S, W | E, N, W, S |
| Arbitration: key | (x, y) | (y, x) |

**Acceptance criteria** (AGENTS.md):
- **Instruction semantics.** Each instruction keeps its v1 effect, including on failure. Only the direction it uses, or the order of tries or claims, changes.
- **Resource accounting.** Unchanged. Space moves between the same states as in v1; only which neighbor receives it changes.
- **Locality.** Every rule still acts on the four neighbors only.
- **Deterministic replay.** The frames are configuration and enter the hash.

**Mirror identity** (*derived*). Reflect a world under frames c on W × H across x = y. The result is a world under the complementary frames c̄, with each R and M swapped, on H × W. This has two consequences:
- **The factorial on one lattice contains both orientations of strip-lattice-01.**
  - RRR on 96 × 24 is the committed wide strip.
  - The fully mirrored cell MMM on 96 × 24 is the tall strip 24 × 96 under v1, reflected. It differs only in founder position and the keying of substitution draws.
- **Main effects are specific to strips.**
  - On a square, c and c̄ are reflections of each other. Every main effect and the three-way interaction defined [below](#analysis-rules) are then zero in expectation; only the two-way interactions can differ from zero.
  - On a strip, the main effects measure the share of the orientation effect that each rule carries.

**Why mirror rather than randomize** (*assessment*):
- **Mirroring changes only the axis.** It keeps each rule's form and adds no random draws.
- **Randomizing removes the axis.** The alternatives would be a random newborn bearing, as in spatial-transport-01 and bearing-handoff-01, or arbitration by a keyed hash, as the [substrate model](../physical-substrate-model.md) requires. Under a random bearing, `RCCCJD` would fetch from a different neighbor at each birth. That is a different ecology, and its result could not be read as part of the observed orientation effect.
- **Only mirroring gives an exact identity check.** It is the mirror identity above.

## Design

**Cell and fixed rules.** Everything is as in strip-lattice-01 at 96 × 24:
- read_fetch access with retain reclamation;
- horizon 2²² ticks;
- 20,000 ppm copy substitution;
- age limit 80;
- first-free placement, torus and next-tick newborns;
- founder `R..CLD` at (24, 12) with newborn registers, so it faces φ_B(east);
- material-parent genealogy.

**Cells.** A 2 × 2 × 2 factorial over the frames. Cell names give the frames in the order bearing, placement, arbitration.

| Cell | Fetch and read | First two placement tries | Fetch vs first try | Arbitration key | Worlds |
| --- | --- | --- | --- | --- | --- |
| RRR | east | N, E | perpendicular | (x, y) | committed, strip-lattice-01 |
| RRM | east | N, E | perpendicular | (y, x) | new |
| MMR | north | E, N | perpendicular | (x, y) | new |
| MMM | north | E, N | perpendicular | (y, x) | new; the tall strip in mirror |
| RMR | east | E, N | parallel | (x, y) | new |
| RMM | east | E, N | parallel | (y, x) | new |
| MRR | north | N, E | parallel | (x, y) | new |
| MRM | north | N, E | parallel | (y, x) | new |

In the four parallel cells, the first placement try is the site the carrier fetches from. A carrier therefore self-executes whenever that site is free. Under v1, it self-executes only when that site is free and the north site is also taken (*derived*).

**Lattice.** 96 × 24 only. It has the only measured orientation effect, and its RRR cell is already committed.

**Seeds.**
- **Primary.** 32001–32032 in every new cell. Block A is 32001–32016 and block B is 32017–32032.
- **Matching.** Every seed has all eight cells. Cells share draw keys, but their trajectories diverge, so worlds of different cells are treated as independent.
- **Validation.** 29941–29944.

**Measurement.** The two frozen observers of strip-lattice-01 measure every cell: lattice-size-01's and fetch-renewal-01's. They are compiled against the patched VM, with only the changes the frames need. Windows, filters, grid, census, ledger, sampling and renewal scoring are unchanged.

**Code.** The directory `kernel/runs/directional-rules-01` holds:
- patches applied to build-directory copies of `kernel/src/vm.cpp` and `vm.hpp`, as in bearing-handoff-01;
- observer patches, limited to option parsing and the bearing-neighbor columns;
- a driver, the analysis, rule controls and a mirror-identity harness.

The reference kernel, the contract and every earlier study stay unchanged.

## Accounts and predictions

Each account names one rule whose axis carries the effect. "High" means near RRR; "low" means near MMM.

| Account | Statement | High cells | Low cells |
| --- | --- | --- | --- |
| **Fetch axis** | Persistence follows extent along the fetch direction | R·· | M·· |
| **Placement axis** | Persistence follows the axis of the placement order | ·R· | ·M· |
| **Arbitration order** | Persistence follows the coordinate order of contested claims | ··R | ··M |
| **Shared** | Two or three rules each carry part | intermediate | intermediate |

No account is favored by the evidence so far (*assessment*). On a wide strip, all three rules line up with W in the same way, so the post hoc W comparison fits each.

**Relative orientation** is a separate question.
- **The contrast.** Fetch and first placement are perpendicular in RR· and MM·, as in v1, and parallel in RM· and MR·. The bearing–placement interaction I_BP [below](#analysis-rules) contrasts the two.
- **Analogue and mechanism.** This is the closest analogue to Lieberman, Hauert and Nowak's orientation result. Self-execution gives it a mechanism to act through (*assessment*).
- **What it cannot explain.** It does not enter Y(RRR) − Y(MMM), so it cannot by itself explain the orientation effect (*derived*).

## Endpoints

### Primary, per world

As in strip-lattice-01:

| Endpoint | Definition |
| --- | --- |
| E2 | Share of window timepoints with `RCCCJD` in F(A) at t = 1,024 |
| E3 | Share of window levels with a living `RCCCJD` carrier, no filter |
| F5 | Fetch-dependent birth records by `RCCCJD` executors per generation in the start window |

E2 and E3 measure the genotype. F5 measures how much of the fetch relationship there is. Two strip-lattice-01 primaries move to the secondary set:
- **E1.** It was 1 in all 32 worlds at 96 × 24 and adds little to E2.
- **F1.** It could not place any strip between its references.

### Secondary (descriptive)

- E1 at t = 1,024; E1 and E2 at t = 4,096; the extended window.
- Carriers per level and their share of the living.
- Clusters, largest-cluster share, join ratio and ξ.
- `RCCCJD` fetch sources from the ledger: living neighbors, its own reservation, other reservations and free banks. The own-reservation share is expected to rise in the parallel cells (*derived*).
- Origins per generation, dominant genotypes, strategy classes and P1–P4.
- F1–F4, handoff share, maximum depth, providers and loss starts.
- MMM against the committed 24 × 96 worlds on block A.
- Every primary classification within each seed block.

## Analysis rules

These rules are fixed before any new world runs.

### Effects

Let Y(c) be the mean of an endpoint over the 32 worlds of cell c. Code each rule's frame as +1 for R and −1 for M. A term's effect is the mean of Y over the four cells where the product of its codes is +1, minus the mean over the four cells where it is −1.
- **Main effects M_B, M_P, M_A.** A positive value means the rule's reference axis gives the higher value.
- **Two-way interactions I_BP, I_BA, I_PA.** I_BP is the mean of the perpendicular cells minus the mean of the parallel cells.
- **Three-way interaction I_BPA.**
- **Decomposition.** The in-study orientation contrast Δ = Y(RRR) − Y(MMM) equals M_B + M_P + M_A + I_BPA exactly (*derived*). The report gives each term's share of Δ.

Each effect gets a 95% percentile bootstrap interval from 10,000 resamples of seeds, each seed carrying its eight cells, with a fixed generator seed.

### Reference scale

Δ_ref is the committed orientation difference on block A, the 96 × 24 mean minus the 24 × 96 mean ([orientation table](../../kernel/runs/strip-lattice-01/results/analysis/orientation.tsv)). The margin is δ = Δ_ref/4.

| Endpoint | Δ_ref | δ = Δ_ref/4 | Δ_ref/2 |
| --- | ---: | ---: | ---: |
| E2 | 0.760 | 0.190 | 0.380 |
| E3 | 0.795 | 0.199 | 0.397 |
| F5 | 195.4 | 48.9 | 97.7 |

### Classes

**Classes for a rule's main effect** (the first that applies):
1. **Principal:** the lower bound is above Δ_ref/2.
2. **Contributing:** the lower bound is above δ.
3. **Opposing:** the upper bound is below −δ.
4. **Negligible:** the interval lies within (−δ, δ).
5. **Inconclusive.**

**Classes for an interaction:**
- **Present:** the interval lies entirely above δ or entirely below −δ. The sign is reported.
- **Absent:** the interval lies within (−δ, δ).
- **Inconclusive:** otherwise.

### Attribution

Attribution is made separately for the genotype (E2 and E3 together) and for the relationship (F5). The first label that applies:
1. **Carried by X:** X is Principal on every endpoint of the group, and every other rule is Negligible.
2. **Mainly X:** X is Principal on every endpoint of the group.
3. **Shared:** two or more rules are Principal or Contributing on every endpoint of the group.
4. **Partly X:** X alone is Principal or Contributing on every endpoint of the group.
5. **Unattributed:** otherwise. The interactions are then reported as the main result.

### Other rules

- **Relative orientation.** I_BP's class answers the separate question. Present with a positive sign means perpendicular fetch and placement, as in v1, favor the endpoint.
- **Reproduction guard.** If the interval of Δ lies entirely below Δ_ref/2 on E2 or E3, the factorial did not reproduce the orientation effect. Attributions are then reported as unreliable, and the founder position and draw keys are examined descriptively.
- **Unreached and extinct worlds.** These follow strip-lattice-01's rules. If more than 10% of the living worlds in any cell have Ḡ < 20,480 at the horizon, every effect is inconclusive, because every effect uses every cell.

## Expected resolution

*Derived*, assuming independent worlds and, for every cell, the larger of the per-world SDs measured on 96 × 24 and 24 × 96 in strip-lattice-01. With n seeds per cell, every effect has standard error σ/√(2n).

| Endpoint | σ | 95% half-width, 32 seeds | 95% half-width, 16 seeds | δ |
| --- | ---: | ---: | ---: | ---: |
| E2 | 0.114 | 0.028 | 0.040 | 0.190 |
| E3 | 0.246 | 0.060 | 0.085 | 0.199 |
| F5 | 46.7 | 11.4 | 16.2 | 48.9 |

Cells between the two levels may spread more. E2 and E3 are shares, so their SD is at most 0.5. Even then, the half-width is 0.12 with 32 seeds, below δ. With 16 seeds it is 0.17, close to δ.

## Validation (before any study seed)

1. **Frozen sources.** The observers and the reference VM sources match the digests recorded by lattice-size-01, fetch-renewal-01 and strip-lattice-01.
2. **v1 reproduction.** With all frames R, the patched build reproduces the following byte for byte:
   - both source studies' validation worlds, as in strip-lattice-01's regression check;
   - one committed 96 × 24 primary world, seed 32001, at the full horizon, with every table and archive.

   This check is what allows the committed worlds to serve as cell RRR.
3. **Rule controls.** Fixed programs with substitution off, under each frame:
   - the fetch and read direction at birth, after restart and after each turn;
   - the placement order under first-free and directed placement, with blocked sites;
   - the arbitration winner for every pair of claimants, in the interior and on both seams;
   - the hash: unchanged with all frames R, and distinct under each M.
4. **Mirror identity.** Use a hand-built world with independent, fetch-requiring, reading and turning programs and contested claims. Substitution is off, the age limit is 80 and reclamation is retain. For each of the eight cells on 96 × 24, and its complement on 24 × 96, the reflected states are equal at every tick for 2¹² ticks.
5. **Identity in every cell.** Seeds 29941–29944, 2¹⁶ ticks, all eight cells:
   - the observed and bare end hashes are equal;
   - the census identities hold;
   - the renewal census equals the population census;
   - every ordinary fork reproduces its births.
6. **Reverse traversal.** One mirrored cell, built at a second optimization level, gives the same tables.
7. **Analysis.** The analysis runs end to end on the validation worlds. Its outputs are not interpreted.
8. **Timing.** Validation timings revise the compute estimate before the primary run.

## Compute estimate

*Derived* from strip-lattice-01's world times, population and renewal together, with four workers:
- 935–1,187 s per world at 96 × 24;
- 863–1,063 s per world at 24 × 96.

| Set | Worlds | Wall time | CPU-hours |
| --- | ---: | ---: | ---: |
| Seven new cells, 32 seeds | 224 | ≈ 13–19 h | ≈ 54–74 |
| Seven new cells, block A only | 112 | ≈ 7–9 h | ≈ 27–37 |
| Validation, including one full-horizon world | — | ≈ 1 h | — |

Worlds run in committed batches, as before.

## What the result would mean

These are *assessments* for planning. None is a decision.
- **Bearing carries the effect, wholly or mainly.** A revised account would use extent along the fetch axis. The next stage 3 test would vary that extent at a fixed number of sites (option 2 of the strip-lattice report), with predictions stated before any run.
- **Placement carries it.** The same, with the placement axis.
- **Arbitration carries it.** The orientation effect would come from v1's tie-breaking order. Before any revision, the user would decide whether to compare an isotropic arbitration as a kernel variable.
- **Shared or unattributed.** A revised account would need more than one length, as the anisotropic-scaling analogy in the habitat-shape search suggests.

## What this cannot show

- **Why the rule matters.** The design separates rules, not mechanisms. The secondary endpoints describe carriers, clusters and fetch sources only.
- **Fetch and read separately.** The bearing frame moves `J` and `S` together. `RCCCJD` uses only `J`, and no read-requiring genotype was established in this cell in strip-lattice-01.
- **An isotropic kernel.** Mirroring moves an axis. It does not test rules without a preferred axis.
- **Other shapes.** Only 96 × 24 is run. Whether the attribution holds at 48 × 12, at 128 × 32 or on squares is untested. On squares only the interactions can act, by the mirror identity.
- **A stage 3 prediction.** The study tests no prediction of the composition account (decision 1).
- **Wider scope.** Only one cell, one founder and one substitution rate are run.
- **Population effects of renewal and open-endedness.** As in the earlier briefs, no population effect of renewal is tested. The six-byte genome caps complexity, so nothing here bears on open-ended growth.

## Decisions

All were agreed as recommended on 2026-12-03. Where a row names an alternative, the recommendation was taken.

| # | Decision | Agreed |
| --- | --- | --- |
| 1 | Gate status | A diagnostic under the stage 3 gate. It tests no prediction of the composition account, which stays as strip-lattice-01 left it. No stage 3 prediction test runs until a revision is agreed. Alternative: narrow the account to squares under v1 now. |
| 2 | Manipulation | Mirror one rule's axis at a time; not randomization or hashed arbitration |
| 3 | Fork rules | The three transitions above, with their failure effects and hash rule |
| 4 | Rules varied | All three, in a 2 × 2 × 2 factorial; not bearing and placement alone |
| 5 | Lattice | 96 × 24 only |
| 6 | Seeds | 32001–32032 in each new cell, blocks A and B, with the committed 96 × 24 worlds as RRR; validation 29941–29944. Alternative: block A only, at half the compute. |
| 7 | Primary endpoints | E2 at t = 1,024, E3 and F5; E1 and F1 move to the secondary set |
| 8 | Effects and classes | Factorial effects with seed-resampled 95% bootstrap intervals, δ = Δ_ref/4 and Δ_ref/2 from the committed orientation differences, and the classes, attribution and guard above |
| 9 | Relative orientation | Report I_BP's class as a preregistered secondary answer |
| 10 | Code | Study-local patches to build-directory copies of the VM, and observer patches limited to options and bearing columns. The reference kernel, the contract and earlier studies stay unchanged. The all-R build must reproduce v1 byte for byte. |
| 11 | Supplied-program assays | Omit for now. Once a rule is attributed, a fixed-program assay could show how it acts. |
| 12 | Lineage-shuffle null and frozen-provider fork | Out of scope |
