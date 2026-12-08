# Does the composition account predict persistence on strip lattices?

**Agreed 2026-12-01.** This brief sets out the stage 3 test named in the [strategic review](strategic-review.md#s3-stage-3-strip-lattice-prediction-test). The user agreed to the recommended answer for each item under [decisions](#decisions). The [protocol](../../kernel/runs/strip-lattice-01/protocol.md) fixes the implementation; where the two differ, the protocol governs. The runs are recorded in [strip-lattice-01](../../kernel/runs/strip-lattice-01/README.md); both verdicts were Not supported. Reference values below are *derived* from the committed per-world tables of [lattice-size-01](../../kernel/runs/lattice-size-01/README.md) and [fetch-renewal-01](../../kernel/runs/fetch-renewal-01/README.md).

**Question.** Start from the lattice-size-01 cell: `R..CLD` founder, neighbor reads plus instruction fetch, retained dead code. Hold the number of sites N fixed and change only the torus shape, from a square to a strip. Do the fetch-requiring genotype `RCCCJD` and its fetch relationship persist as in the square with the same N, as the composition account predicts? Or do they follow the strip's short side or long side?

## Why this test

- **Stage 3.** The [roadmap](../roadmap.md#current-focus-in-the-reference-vm) asks whether an explanation predicts both where relationships persist and where they fail, in new conditions. Its gate records successes, failures and inconclusive cases, and revises the explanation if it does not predict both.
- **The account to test.** Stage 2 left one account standing ([decision report](relationship-renewal-decision.md#4-what-this-leaves-for-stage-3)): `RCCCJD` persists where there are enough carriers to keep kin neighborhoods dense, and renewal follows from those neighborhoods, with a small lineage-specific excess. The account has not been tested in a condition it was not built from.
- **The open question it settles.** Lattice-size-01 changed N and the side length together. Its README names "a strip with the same N but a shorter side" as the way to separate them.
- **A clean contrast.** At a fixed N, the filter length t = N and the filter's neutral scaling are the same in a strip and its matched square. Lattice-size-01 needed an attribution rule for that confound; this design removes it.

## Accounts and their predictions

Every strip has two existing reference squares:
- **M**, the square with the same N;
- **R**, the rival square with the same short side or the same long side.

| Account | Statement | Prediction for each strip |
| --- | --- | --- |
| **Composition** (tested) | Endpoints follow N through carrier number and kin density, whatever the shape | Nearer M than R, and beyond neither |
| **Short side** (rival) | Endpoints follow the shortest side, as if structures need room in every direction | Like the square with the same short side, or below it |
| **Long side** (rival) | Endpoints follow the longest extent, as if distant parts of a strip act as separate refuges | Like the square with the same long side, or above it |

**Strips and references.** The torus diameter is the largest shortest-path distance, W/2 + H/2 with 4-neighbor steps (*derived*).

| Strip W × H | N | Short / long side | Diameter | M | R | Composition | Short side | Long side |
| --- | ---: | --- | ---: | --- | --- | --- | --- | --- |
| 48 × 12 | 576 | 12 / 48 | 30 | 24 × 24 | 48 × 48 (same long side) | fails, like 24 × 24 | at or below 24 × 24 | persists, like 48 × 48 |
| 96 × 24 | 2,304 | 24 / 96 | 60 | 48 × 48 | 24 × 24 (same short side) | persists, like 48 × 48 | fails, like 24 × 24 | at or above 64 × 64 |
| 128 × 32 | 4,096 | 32 / 128 | 80 | 64 × 64 | 32 × 32 (same short side) | persists, like 64 × 64 | mostly fails, like 32 × 32 | at or above 64 × 64 |

- 96 × 24 separates all three accounts.
- 128 × 32 separates composition from short side at the largest N. There, composition and long side agree.
- 48 × 12 is the condition where composition predicts failure. It separates composition from long side. Composition and short side agree there.

**Reference values.** Means over the 32 committed worlds per size, seeds 32001–32032. F1 is over worlds with a confirmed start.

| Endpoint | 24 × 24 | 32 × 32 | 48 × 48 | 64 × 64 |
| --- | ---: | ---: | ---: | ---: |
| E1, established at t = 1,024 | 0.125 (4/32) | 0.375 (12/32) | 0.875 (28/32) | 0.969 (31/32) |
| E2, share of window timepoints in F(A) at t = 1,024 | 0.005 | 0.023 | 0.233 | 0.771 |
| E3, share of window levels with a living carrier | 0.070 | 0.170 | 0.657 | 0.975 |
| F5, fetch-dependent birth records per generation | 1.07 | 5.26 | 65.2 | 273 |
| F1, sampled starts renewed at depth ≥ 1 | 0.108 (25 worlds) | 0.119 (29) | 0.146 (32) | 0.141 (32) |

**Why spatial pattern alone predicts no shape effect here.** In lattice-size-01, the median correlation length ξ was 1–3 and was never censored. Every proposed strip's short side is at least 12. A pattern of that scale fits in a strip as often as in the square of equal area. So the spatial-pattern outcome A2 of the [lattice-size brief](lattice-size-rq.md#hypotheses-stated-as-outcome-patterns) predicts the same as composition here (*assessment*). A short-side effect would need a structure on the scale of the side length, such as the largest cluster, which held about half of all carriers at 48 × 48 and 64 × 64.

**Kernel anisotropy** (*code inspection* of the [contract](../r0-kernel-contract.md)). A newborn faces east. First-free placement scans north, east, south and west, starting left of the bearing. A contested claim goes to the smallest x, then y. A wide strip and a tall strip are therefore not mirror images under the rules. The primary strips are wide (W > H). A transposed check is proposed under [design](#design).

## Precedents

No new source was read for this brief. The [lattice-size brief](lattice-size-rq.md#closest-precedents) summarizes the closest cached sources:
- Ovaskainen and Meerson 2010 (preprint of a review): mean time to extinction grows with population size. This is the population-number side of the composition account.
- Takeuchi and Hogeweg 2009 (published article): a traveling wave's lifetime is limited mainly by collisions with other waves or boundaries. On a strip torus, structures would meet themselves across the short side sooner (*assessment*). This is a reason for the short-side account.
- Colizzi and Hogeweg 2016 (published article): mixing leads to global extinction of parasites. A long strip would mix more slowly along its length (*assessment*). This is a reason for the long-side account.

The effect of habitat shape at a fixed area was not searched. Whether to search before freezing is decision 10.

## Design

### Cell and fixed rules

Everything is as in lattice-size-01:
- read_fetch access with retain reclamation;
- horizon 2²² ticks;
- 20,000 ppm copy substitution;
- age limit 80;
- first-free placement, torus, next-tick newborns and coordinate arbitration;
- founder `R..CLD` at (⌊W/4⌋, ⌊H/2⌋), PC 0, bearing east;
- material-parent genealogy.

**No kernel change, and no change to any earlier study.** Both observers already take `--size W H` (*code inspection*):
- The lattice-size-01 study measures correlation length up to min(W, H)/2.
- The fetch-renewal-01 observer places the founder the same way.

A new directory `kernel/runs/strip-lattice-01` would hold:
- a driver that builds both frozen observers from sources matching their recorded digests;
- the analysis;
- a fixture harness.

### Shapes

| Option | Strips | Four-worker wall time (*derived*) |
| --- | --- | ---: |
| **A, recommended** | 48 × 12, 96 × 24, 128 × 32 | ≈ 9.6 h |
| B | 48 × 12, 96 × 24 | ≈ 3.4 h |
| C, as in the review | 128 × 32, 256 × 16 | ≈ 12.4 h |

**Reasons for A:**
- Each strip has two measured references.
- It includes a predicted failure (48 × 12) and predicted persistence at two values of N.
- Option C has no square with a 16 side, so the short-side prediction for 256 × 16 would be extrapolated. It also has no predicted failure.

Every side is even, as in lattice-size-01, as a precaution against period-2 patterns.

### Orientation check (descriptive)

Run the transposed strip 24 × 96 on block A seeds (16 worlds), and compare it with 96 × 24 on the same seeds. If a genotype endpoint differs by more than its margin δ, with the 95% interval beyond δ, the report states that orientation interacts with shape. The primary classification then holds for wide strips only.

### Seeds

- **Primary.** 32001–32032 at every strip. Block A is 32001–32016 and block B is 32017–32032.
- **Validation.** 29941–29944.

These are the reference worlds' seeds. As in the lattice-size brief, the only random draw is keyed by seed, tick, site index and offset. A site index names a different place in each shape, so worlds share no trajectory, and strips and references are independent samples.

### Measurement

Windows, filters, grid, census, spatial statistics, ledger, extended window, sampling and renewal scoring are exactly those of the two frozen observers:
- Ḡ 4,096–16,384, step 256;
- t ∈ {576, 1,024, 2,304, 4,096};
- starts from Ḡ 4,096–12,288, up to 64 per world;
- follow horizon 1,296 ticks;
- depth cap 4.

## Endpoints

### Primary, per world

| Endpoint | Definition | Source |
| --- | --- | --- |
| E1 | `RCCCJD` in F(A) at t = 1,024 at one or more window timepoints | lattice-size-01 |
| E2 | Share of window timepoints with `RCCCJD` in F(A) at t = 1,024 | lattice-size-01 |
| E3 | Share of window levels with a living `RCCCJD` carrier, no filter | lattice-size-01 |
| F5 | Fetch-dependent birth records by `RCCCJD` executors per generation in the start window | fetch-renewal-01 |
| F1 | Share of confirmed sampled starts renewed at depth ≥ 1. Undefined without a start. | fetch-renewal-01 |

E1–E3 measure the genotype. F5 measures how much of the fetch relationship there is, and F1 how often it is renewed.

### Secondary (descriptive)

- E1 and E2 at t = 4,096.
- Carriers per level and their share of the living.
- Clusters, largest-cluster share, join ratio and ξ, with ξ censored at min(W, H)/2.
- Origins per generation.
- Fetch-source shares, episodes and losses, the extended window, and P1–P4.
- F2, F3, F4, handoff share and maximum depth.
- Loss starts: whether each renewed, and which lineage outlived the other.
- Every primary classification within each seed block.

## Prediction rules

These rules are fixed before any strip world runs.

**Margins.** For each strip and endpoint, the gap g is the difference between the committed means of M and R, and the margin is δ = g/4.

| Endpoint | δ for 48 × 12 and 96 × 24 | δ for 128 × 32 |
| --- | ---: | ---: |
| E1 | 0.1875 | 0.148 |
| E2 | 0.057 | 0.187 |
| E3 | 0.147 | 0.201 |
| F5 | 16.0 | 67.0 |
| F1 | 0.0095 | 0.0056 |

**Statistics.** Let X be a strip's mean and s the sign of M − R. Three differences are computed:
- a = (X − M)·s;
- b = (X − R)·s;
- c = (X − (M + R)/2)·s.

Each gets a 95% percentile bootstrap interval. The bootstrap uses 10,000 resamples of worlds within the strip, M and R sets independently, with a fixed generator seed. The references are the committed worlds, unchanged.

**Classes.** The first that applies:
1. **Beyond M:** the interval of a lies entirely above δ.
2. **Beyond R:** the interval of b lies entirely below −δ.
3. **Nearer M:** the interval of c lies entirely above 0.
4. **Nearer R:** the interval of c lies entirely below 0.
5. **Inconclusive.**

The margin keeps a strip at a floor or ceiling from counting as beyond a reference that is itself near the floor or ceiling. The rule is comparative, not an equivalence test. The reason is under [expected resolution](#expected-resolution).

**Verdict on the composition account.**
- **Persistence (E1, E2, E3).**
  - Supported if all nine strip–endpoint pairs are Nearer M.
  - Not supported if any is Nearer R, Beyond M or Beyond R.
  - Inconclusive otherwise.
- **Relationship (F5, F1 and the loss check).**
  - Supported if every F5 is Nearer M, no F1 is Nearer R or beyond either reference, and no loss start is renewed.
  - Not supported if any F5 or F1 is Nearer R or beyond either reference, or any loss start is renewed.
  - Inconclusive otherwise.
  - An inconclusive F1 is allowed under Supported, because F1 is expected to be inconclusive (below).
- **Stage 3 record.** The report lists every strip–endpoint class as a success, failure or inconclusive case. If either verdict is Not supported, the account is revised or narrowed before any further stage 3 run.

**Rival patterns (descriptive labels).**
- *Short-side-like:* 96 × 24 and 128 × 32 are Nearer R or Beyond R on E2 and E3.
- *Long-side-like:* 48 × 12 is Nearer R, and 96 × 24 is Beyond M, on E2 and E3.
- *Other shape effect:* the account is not supported and neither label holds.

**Unreached and extinct worlds.** These follow lattice-size-01's rules. If more than 10% of living worlds in any strip have Ḡ < 20,480 at H, every endpoint of that strip is inconclusive.

## Expected resolution

This estimate (*derived*) assumes each strip's world-to-world SD equals that of its M square. It compares the half-gap g/2, which is the distance from the midpoint to either prediction, with the expected 95% half-width of c.

| Endpoint | 48 × 12 | 96 × 24 | 128 × 32 |
| --- | ---: | ---: | ---: |
| E1 | 2.6 | 2.6 | 2.7 |
| E2 | 4.4 | 2.0 | 5.7 |
| E3 | 4.1 | 2.2 | 5.8 |
| F5 | 4.2 | 1.9 | 5.6 |
| F1 | 0.5 | 0.9 | 0.7 |

- Above 1, a strip that matches either prediction should be classified.
- F1 is below 1 everywhere. The references differ too little in renewal for 32 worlds to place a strip between them. F1 can therefore refute the account only through a clear departure from both references.
- Under these assumptions, an equivalence test at ±δ would often fail for E2 and E3 at 96 × 24, even if the account held exactly. That is why the rule is comparative.

## Validation (before any strip seed)

1. **Frozen sources.** Both observers build from files whose digests match lattice-size-01's and fetch-renewal-01's `revision.sha256`.
2. **Regression.** Validation worlds rerun through the new driver must reproduce their committed outputs byte for byte:
   - lattice-size-01's `L24-29941`;
   - fetch-renewal-01's `L24-29941`.
3. **Rectangular fixtures.** A harness compiles the frozen spatial code without editing it, and checks hand-built W × H lattices:
   - a cluster joined across the short wrap, which counts once;
   - stripes along each axis with known ρ(r);
   - ξ censored at min(W, H)/2.
4. **Identity at every shape and orientation.** Seeds 29941–29944 run for 2¹⁶ ticks. In each world:
   - the observed and bare end hashes are equal;
   - spatial carriers equal the census count;
   - the renewal observer's census equals the population world's census;
   - every ordinary fork reproduces its births.

   For one strip world, reverse traversal at a second optimization level gives the same tables.
5. **Analysis.** The analysis runs end to end on the validation worlds. Its outputs are not interpreted.
6. **Timing.** Validation timings revise the compute estimate before the primary run.

## Compute estimate

This estimate is *derived* from lattice-size-01's population times and fetch-renewal-01's replay times at the same N, with four workers, assuming a strip costs the same as a square of equal N.

| Set | Worlds | Seconds per world (population + renewal) | Wall time |
| --- | ---: | --- | ---: |
| 48 × 12 | 32 | 194–225 + about 54 | ≈ 0.6 h |
| 96 × 24 | 32 | 937–1,117 + about 243 | ≈ 2.8 h |
| 128 × 32 | 32 | 2,126–2,471 + about 501 | ≈ 6.2 h |
| 24 × 96, block A | 16 | as 96 × 24 | ≈ 1.4 h |
| Validation | 4 seeds per shape, short | — | < 1 h |

Option A with the orientation check is about 11–12 hours, or about 44 CPU-hours. Worlds run in committed batches, as before.

## What this cannot show

- **Mechanism.** If the account holds, endpoints follow N across these shapes. Carrier number and kin density both follow N here, so the test does not separate them.
- **Shape is several changes at once.** A strip changes the short side, the long side and the diameter together. The two rival accounts are named directions, not an exhaustive list. A mixing manipulation would need a new kernel rule.
- **Orientation.** The kernel rules are anisotropic. Only one transposed shape is checked, on half the seeds.
- **Renewal resolution.** F1 cannot place a strip between references.
- **Scope.** One cell, one founder, one substitution rate and N up to 4,096.
- **No population effect of renewal** is tested, for the reasons in the [decision report](relationship-renewal-decision.md#3-can-a-population-effect-be-attributed-to-renewal).
- **No open-endedness claim.** The six-byte genome caps complexity.

## Decisions

All were agreed as recommended on 2026-12-01.

| # | Decision | Agreed |
| --- | --- | --- |
| 1 | Adopt this as the stage 3 test, with composition as the tested account and the short-side and long-side accounts as rivals | Adopt |
| 2 | Shapes | Option A: 48 × 12, 96 × 24, 128 × 32 |
| 3 | Orientation | Wide primary strips, plus a descriptive 24 × 96 check on block A |
| 4 | Seeds | 32001–32032, blocks A and B; validation 29941–29944 |
| 5 | Primary endpoints | E1 and E2 at t = 1,024, E3, F5, F1 |
| 6 | Classification | Comparative rule with δ = g/4 and 95% bootstrap intervals |
| 7 | Verdict | Separate persistence and relationship verdicts, as above. An inconclusive F1 is allowed. |
| 8 | Lineage-shuffle null on strips | Omit. It tests lineage-following beyond composition, which shape does not target. Its excess was small at every size. |
| 9 | Code | No kernel change and no edit to earlier studies; new driver, analysis and fixture harness |
| 10 | Literature on habitat shape at fixed area | No search before freezing; note the gap in the report |
| 11 | Frozen-provider fork | Out of scope; it needs its own agreed rule |
