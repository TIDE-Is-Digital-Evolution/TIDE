# Do lattice size and shape still matter without the seam?

**Proposed 2026-12-08; not agreed.** The [arbitration-seam-01 report](../../kernel/runs/arbitration-seam-01/README.md#interpretation-and-limits) listed four possible next steps. The user chose the second: repeat the size and shape comparisons under a seam-free arbitration. This brief sets out how. Every choice under [decisions](#decisions) is a recommendation awaiting agreement. Reference values are *derived* from the committed tables of lattice-size-01, fetch-renewal-01, strip-lattice-01 and arbitration-seam-01 unless marked otherwise.

**Question.** Under v1's arbitration key, lattice size and strip shape changed whether `RCCCJD` persisted. arbitration-seam-01 replaced the key with a rank form that keeps its interior order and removes its seam on the torus. Without the seam, the orientation effect at 96 × 24 vanished, and 24 × 24 rose to the 96 × 24 level per site. Under the rank form, do lattice size (squares 24–64) and strip shape (three wide strips against their same-N squares) still change how much `RCCCJD` persists and how much fetch-dependent reproduction there is?

## Why this study

- **The size effect under the key** (*executed run*). In lattice-size-01, `RCCCJD` was in the filtered set at 0.5% of window timepoints at 24 × 24 and at 77% at 64 × 64 (E2). The attribution rule assigned the difference to size, not filter length. fetch-renewal-01's renewal results come from the same worlds ([runs](../../kernel/runs/lattice-size-01/README.md)).
- **The shape effects under the key** (*executed run*). In strip-lattice-01, every wide strip kept `RCCCJD` at or above its same-N square, and beyond it at 96 × 24 on E2, E3 and F5. The tall 24 × 96 strip stayed near the 24 × 24 level. Both verdicts on the composition account were Not supported, and the stage 3 gate requires a revision before any further stage 3 run ([runs](../../kernel/runs/strip-lattice-01/README.md)).
- **The seam carried the orientation effect** (*executed run*). In arbitration-seam-01, both attributions were Carried by the seam. Without the seam, 24 × 24 matched the 96 × 24 rank cells per site: 0.645 living `RCCCJD` carriers per site against 0.647–0.650, and 0.165 fetch-dependent births per site per generation against 0.166 ([runs](../../kernel/runs/arbitration-seam-01/README.md)). No other square or strip ran under the rank form.
- **The seam's share differs between the committed lattices** (*derived*; see [below](#seam-sites-by-lattice)). Under the key with all frames R, the major seam (where the interior's top claim loses) takes a share 2/W of the lattice. The minor seam (where only the middle of the order changes) takes about 2/H. The arbitration-seam brief noted that the major-seam share does not order every set: 48 × 12 and 48 × 48 have the same share, yet their E2 differs fourfold. Their minor-seam shares differ fourfold too, 16% against 4%. So the seam as a whole could account for that pair, although the major-seam share cannot.
- **The answer decides what the stage 2 and 3 lattice results are about** (*assessment*).
  - **If no size or shape effect remains,** lattice-size-01's size effect and strip-lattice-01's shape effects are effects of v1's tie-break on a torus. The composition account was tested against an effect of the seam, and any revision would start from the seam-free levels.
  - **If a size effect remains and strips follow their same-N squares,** persistence would follow N without the seam, as the composition account predicted. That would describe the account's prediction under a seam-free arbitration, but not test it (decision 1).
  - **If a shape effect remains,** the lattice's shape acts on `RCCCJD` by some route other than the seam.
- **The ceiling.** Under the rank form, E2 and E3 were 1 in every world at 96 × 24 and 0.987 and 0.999 at 24 × 24. These endpoints may not separate any rank cells. The study therefore adds two uncapped per-site endpoints, and a descriptive extension below 24 × 24 where persistence might fall.
- **Cost.** Five new primary cells and two small descriptive squares. The key cells and two rank cells are already committed.

## Seam sites by lattice

*Derived* from the arbitration-seam brief's [table of the key at the seam](arbitration-seam-rq.md#the-v1-key-at-the-seam), for all frames R on a W × H torus. The major seam is the columns x = 0 and x = W − 1, 2H sites. The minor seam is the rows y = 0 and y = H − 1 without the corners, 2W − 4 sites. E2 is the committed mean under the key.

| Lattice | N | Major seam | Minor seam | Whole seam | E2 under the key |
| --- | ---: | ---: | ---: | ---: | ---: |
| 12 × 12 | 144 | 16.7% | 13.9% | 30.6% | not run |
| 16 × 16 | 256 | 12.5% | 10.9% | 23.4% | not run |
| 24 × 24 | 576 | 8.3% | 7.6% | 16.0% | 0.005 |
| 32 × 32 | 1,024 | 6.3% | 5.9% | 12.1% | 0.023 |
| 48 × 48 | 2,304 | 4.2% | 4.0% | 8.2% | 0.233 |
| 64 × 64 | 4,096 | 3.1% | 3.0% | 6.2% | 0.771 |
| 48 × 12 | 576 | 4.2% | 16.0% | 20.1% | 0.059 |
| 96 × 24 | 2,304 | 2.1% | 8.2% | 10.2% | 0.764 |
| 128 × 32 | 4,096 | 1.6% | 6.2% | 7.7% | 0.959 |
| 24 × 96 | 2,304 | 8.3% | 1.9% | 10.2% | 0.028 |

These shares are post hoc. They were read after the arbitration-seam-01 results, and this study does not test them. Which seam line acts is arbitration-seam-01's third possible next step.

## Rule

**No new rule.** The study uses arbitration-seam-01's agreed rank form, as frozen there, with every frame R. A contested site goes to the claim whose direction, from claimant to site, comes first in E, N, S, W. Losers wait for the next tick. A torus narrower than 3 in either direction is refused. See the [arbitration-seam brief](arbitration-seam-rq.md#fork-rule).

- **No seam at any shape** (*derived* from the rule). Under the rank form, every site of a torus is equivalent, apart from the keys of the substitution draws. The translation identity therefore holds at every shape and size, and is checked at each new one ([validation](#validation-before-any-study-seed)).
- **The key cells.** Under the coordinate form with every frame R, arbitration-seam-01's fork reproduces v1 byte for byte (*executed run*, in its validation). The committed v1 worlds therefore serve as the key cells.

## Design

**Fixed rules.** As in arbitration-seam-01's RRR cells:
- read_fetch access with retain reclamation;
- horizon 2²² ticks;
- 20,000 ppm copy substitution;
- age limit 80;
- first-free placement, torus and next-tick newborns;
- every frame R;
- founder `R..CLD` at (⌊W/4⌋, ⌊H/2⌋), PC 0, newborn registers, bearing east;
- material-parent genealogy.

**Cells.** Primary cells, 32 worlds each:

| Cell | Lattice | N | Arbitration | Role | Worlds |
| --- | --- | ---: | --- | --- | --- |
| S24-key | 24 × 24 | 576 | key | size; same-N square of 48 × 12 | committed: lattice-size-01, with fetch-renewal-01's renewal runs |
| S32-key | 32 × 32 | 1,024 | key | size profile | committed, as above |
| S48-key | 48 × 48 | 2,304 | key | size profile; same-N square of 96 × 24 | committed, as above |
| S64-key | 64 × 64 | 4,096 | key | size; same-N square of 128 × 32 | committed, as above |
| 48 × 12-key | 48 × 12 | 576 | key | shape | committed: strip-lattice-01 |
| 96 × 24-key | 96 × 24 | 2,304 | key | shape | committed: strip-lattice-01 |
| 128 × 32-key | 128 × 32 | 4,096 | key | shape | committed: strip-lattice-01 |
| S24-rank | 24 × 24 | 576 | rank | size; same-N square of 48 × 12 | committed: arbitration-seam-01's L24-rank |
| S32-rank | 32 × 32 | 1,024 | rank | size profile | **new** |
| S48-rank | 48 × 48 | 2,304 | rank | size profile; same-N square of 96 × 24 | **new** |
| S64-rank | 64 × 64 | 4,096 | rank | size; same-N square of 128 × 32 | **new** |
| 48 × 12-rank | 48 × 12 | 576 | rank | shape | **new** |
| 96 × 24-rank | 96 × 24 | 2,304 | rank | shape | committed: arbitration-seam-01's RRR-rank |
| 128 × 32-rank | 128 × 32 | 4,096 | rank | shape | **new** |

**Floor extension** (descriptive). S16-rank (16 × 16) and S12-rank (12 × 12), 32 worlds each, under the rank form. They show whether persistence without the seam falls anywhere below 24 × 24. No key cell runs at these sizes. Under the key the major seam there would take 12.5% and 16.7% of the lattice, and 24 × 24 under the key already had `RCCCJD` at 0.5% of timepoints.

**Orientation.** No 24 × 96 rank cell runs. By the mirror identity, arbitration-seam-01's MMM-rank on 96 × 24 is the 24 × 96 strip under RRR-rank, reflected, apart from the draw keys. Its Δ_rank was Negligible on every primary endpoint.

**Seeds.**
- **Primary.** 32001–32032 in every new cell, as in every committed cell. Block A is 32001–32016 and block B is 32017–32032.
- **Independence.** A site index names a different place in each lattice, so worlds of different cells share no trajectory. They are treated as independent. Seeds pair worlds only for resampling.
- **Validation.** 29941–29944.

**Measurement.** As in arbitration-seam-01. Its frozen observers run with `--frames RRR --arbitration rank`. Windows, filters, grid, census, spatial statistics, ledger, extended window, sampling and renewal scoring are unchanged:
- Ḡ 4,096–16,384, step 256;
- t = N as the main filter, with the others of {576, 1,024, 2,304, 4,096} as sensitivity filters, as in lattice-size-01 and strip-lattice-01. The floor cells use t = 144 and t = 256 as their main filter;
- starts from Ḡ 4,096–12,288, up to 64 per world;
- follow horizon 1,296 ticks;
- depth cap 4.

**Code.** No kernel change, and no change to any earlier study. A new directory `kernel/runs/seam-free-lattice-01` would hold:
- a driver that checks arbitration-seam-01's frozen digests, builds its fork and observers with its Makefile into a separate build directory, and runs the cells;
- a translation harness for the new shapes, compiled against the frozen fork. arbitration-seam-01's harness is fixed at 96 × 24 (*code inspection* of `controls.cpp`);
- the analysis.

## Accounts and patterns

G_rank is the size effect without the seam and W_rank(s) the shape effect at strip s without the seam ([definitions](#quantities)).

| Account | Statement | G_rank | W_rank |
| --- | --- | --- | --- |
| **Seam** | Under v1, size and shape act through the key's seam. Without it, neither matters in this range. | ≈ 0 | ≈ 0 at every strip |
| **Size** | Without the seam, persistence still rises with N, and strips follow their same-N squares | > 0 | ≈ 0 at every strip |
| **Shape** | Without the seam, shape changes persistence at a fixed N | any | ≠ 0 at some strip |

- **The size account resembles the composition account's prediction** that endpoints follow N. This study tests no prediction of that account (decision 1).
- **The accounts are not equally favored** (*assessment*). arbitration-seam-01 found the same per-site level at 576 and 2,304 sites under the rank form, as the seam account expects. The new cells extend that comparison to 1,024 and 4,096 sites, and to the 48 × 12 and 128 × 32 strips. The seam account is therefore the expected outcome, and the study mainly tests whether it holds across the committed range.

## Endpoints

**Primary, per world.**

| Endpoint | Definition | Source |
| --- | --- | --- |
| E2 | Share of window timepoints with `RCCCJD` in F(A) at t = 1,024 | lattice-size-01 |
| E3 | Share of window levels with a living `RCCCJD` carrier, no filter | lattice-size-01 |
| D | Mean number of living `RCCCJD` carriers over the window levels, divided by N | lattice-size-01's carriers per level, a secondary measure there |
| F5n | 1,000 × F5 / N. F5 is the number of fetch-dependent birth records by `RCCCJD` executors per generation in the start window. | fetch-renewal-01's F5 |

- **Groups.** The genotype group is E2, E3 and D. The relationship group is F5n.
- **Why per site.** F5 counts births on the whole lattice, so it grows with N at a fixed per-site level. A size comparison needs a per-site value. At a fixed N, F5n and F5 differ by a constant factor.
- **Why D.** E2 and E3 are capped at 1, and they were at or near the cap in every rank cell so far. D has no cap below 1, and it measured 0.65 in those cells.

**Secondary** (descriptive):
- E1; E2 at t = 4,096 and at t = N; carriers' share of the living; clusters, largest-cluster share, join ratio and ξ, with ξ censored at min(W, H)/2;
- origins per generation, fetch sources, global losses, F1–F4, providers and loss starts;
- P1–P4;
- lattice-size-01's preregistered Spearman permutation tests with Holm correction, applied unchanged to the four rank squares;
- the floor extension's size profile;
- every primary class within each seed block.

## Analysis rules

These rules are fixed before any new world runs.

### Quantities

Let Y(c) be the mean of an endpoint over the 32 worlds of cell c.

- **Size.**
  - **G_key = Y(S64-key) − Y(S24-key).** The size effect with the seam, recomputed from the committed raw tables.
  - **G_rank = Y(S64-rank) − Y(S24-rank).** The size effect without the seam.
  - **S_G = G_key − G_rank.** The seam's share of the size effect.
- **Shape.** For each strip s with its same-N square m(s): 48 × 12 with S24, 96 × 24 with S48, 128 × 32 with S64.
  - **W_key(s) = Y(s-key) − Y(m(s)-key).** The shape effect with the seam, recomputed from the committed raw tables.
  - **W_rank(s) = Y(s-rank) − Y(m(s)-rank).** The shape effect without the seam.
  - **S_W(s) = W_key(s) − W_rank(s).** The seam's share of the shape effect.

Each quantity gets a 95% percentile bootstrap interval from 10,000 resamples of seeds, with a fixed generator seed. Each resampled seed carries its worlds in every cell the quantity uses.

### Reference scale

One scale serves every quantity: the committed size effect G_key, with δ = G_key/4.

| Endpoint | G_key | δ | G_key/2 |
| --- | ---: | ---: | ---: |
| E2 | 0.766 | 0.191 | 0.383 |
| E3 | 0.906 | 0.226 | 0.453 |
| D | 0.249 | 0.062 | 0.125 |
| F5n | 64.9 | 16.2 | 32.4 |

On this scale, the committed shape effects are as follows:

| W_key(s) | E2 | E3 | D | F5n |
| --- | ---: | ---: | ---: | ---: |
| 48 × 12 | 0.054 | 0.106 | 0.034 | 12.5 |
| 96 × 24 | 0.531 | 0.306 | 0.240 | 60.1 |
| 128 × 32 | 0.188 | 0.025 | 0.166 | 46.5 |

At 48 × 12, the committed shape effect lies below δ on every endpoint. There the study can show a shape effect appearing without the seam, but not one vanishing.

### Classes

**For G_rank, S_G, W_rank(s) and S_W(s)** (the first that applies):
1. **Principal:** the lower bound is above G_key/2.
2. **Contributing:** the lower bound is above δ.
3. **Opposing:** the upper bound is below −δ.
4. **Negligible:** the interval lies within (−δ, δ).
5. **Inconclusive.**

**Ceiling.** If an endpoint is 1 in every world of both rank cells of a quantity, its rank difference and interval are exactly 0, and it is classed Negligible, as in arbitration-seam-01. The report then states that the class reflects the ceiling. D and F5n carry the uncapped comparison.

### Size attribution

Made separately for the genotype group and the relationship group. The first label that applies:
1. **Carried by the seam:** S_G is Principal and G_rank is Negligible on every endpoint of the group.
2. **Mainly the seam:** S_G is Principal on every endpoint of the group.
3. **Carried by size:** G_rank is Principal and S_G is Negligible on every endpoint of the group.
4. **Mainly size:** G_rank is Principal on every endpoint of the group.
5. **Shared:** G_rank and S_G are both Principal or Contributing on every endpoint of the group.
6. **Partly the seam,** or **Partly size:** one of them alone is Principal or Contributing on every endpoint of the group.
7. **Unattributed:** otherwise. The rank and key square means are then the main result.

An Opposing G_rank, a size effect reversed without the seam, is named in the report whatever the label.

### Shape labels

For each strip and group, the first that applies:
1. **No shape effect remains:** W_rank(s) is Negligible on every endpoint of the group.
2. **A shape effect remains:** W_rank(s) is Principal, Contributing or Opposing on one or more endpoints of the group. The report names each.
3. **Inconclusive.**

S_W(s) is classed and reported with each label but enters none.

### Patterns (descriptive)

Over the primary endpoints of both groups, the first that applies:
- **No lattice effect:** G_rank and every W_rank(s) are Negligible on every primary endpoint.
- **Size-like:** G_rank is Principal or Contributing on every endpoint of at least one group, and every W_rank(s) is Negligible.
- **Shape effect:** some W_rank(s) is Principal, Contributing or Opposing.
- **Other.**

### Floor extension

S12-rank and S16-rank are reported with the four rank squares as a size profile. Each cell mean, and each difference from S24-rank, gets a seed-resampled 95% interval. The differences are classed against δ as above, for description only. They enter no label or pattern.

### Other rules

- **Unreached and extinct worlds** follow lattice-size-01's rules in every cell. If more than 10% of the living worlds in any primary rank cell have Ḡ < 20,480 at the horizon, every class that uses that cell is Inconclusive.
- **Reproduction check.** The analysis recomputes every primary endpoint of every committed cell from the raw tables:
  - E2 and E3 must match the committed tables at their print precision;
  - the components of D and F5n (mean carriers, F5 and N) must match theirs;
  - the means of S24-rank and 96 × 24-rank must match arbitration-seam-01's committed cell means.

  If any differs, the analysis stops, because that is a code fault.

## Expected resolution

*Derived*, assuming independent worlds. A quantity built from k cell means of n worlds each has a 95% half-width of 1.96 σ √(k/n). For a conservative σ, the table takes the largest per-world SD of any committed cell, key or rank, in the study: E2 at 64 × 64, E3 at 48 × 48, D at 48 × 48 and F5n at 48 × 12.

| Endpoint | σ | G_rank, W_rank, 32 seeds | S_G, S_W, 32 seeds | G_rank, W_rank, 16 seeds | δ |
| --- | ---: | ---: | ---: | ---: | ---: |
| E2 | 0.168 | 0.082 | 0.116 | 0.116 | 0.191 |
| E3 | 0.342 | 0.168 | 0.237 | 0.237 | 0.226 |
| D | 0.064 | 0.032 | 0.045 | 0.045 | 0.062 |
| F5n | 22.3 | 10.9 | 15.5 | 15.5 | 16.2 |

- With 32 seeds, every half-width of G_rank and W_rank lies below δ, even at this σ.
- The committed rank cells varied far less. Their largest SDs were 0.019 on E2, 0.004 on E3, 0.019 on D and 4.8 on F5n. At those values every half-width of G_rank and W_rank lies below a sixth of δ.
- S_G and S_W include key cells. On E3 their half-width can exceed δ. S_W at 96 × 24 on E3, where W_key is 0.306, could then be Inconclusive. S_G on E3 should still resolve, because G_key is 0.906.

## Validation (before any study seed)

1. **Frozen sources.** arbitration-seam-01's 40 recorded digests match, and with them the source studies' frozen files.
2. **Reproduction.** The new driver's build of the fork reproduces the following byte for byte, in commands, tables, archives and hashes:
   - under the rank form, arbitration-seam-01's validation worlds RRR-rank-29941 and L24-rank-29941, and its primary world L24-rank-32001 at the full horizon, so that its committed rank cells can be reused;
   - under the key, the validation worlds at seed 29941 of lattice-size-01 and fetch-renewal-01 at 32, 48 and 64, and of strip-lattice-01 at 48 × 12 and 128 × 32, so that the committed key cells compare with the fork at every shape.
3. **Rule controls.** arbitration-seam-01's rule controls and hash lines run unchanged and pass.
4. **Translation identity at every new shape.** At 12 × 12, 16 × 16, 32 × 32, 48 × 48, 64 × 64, 48 × 12 and 128 × 32, a hand-built world with founders next to both seams and substitution off is checked for 2¹² ticks:
   - under the rank form, it equals its cyclic shift at every tick, for several shifts that move claims across both seams;
   - under the key, the same test must fail, which shows that it detects the seam.
5. **Identity in every new cell.** Seeds 29941–29944, 2¹⁶ ticks:
   - the observed and bare end hashes are equal;
   - the census identities hold;
   - the renewal census equals the population census.
6. **Reverse traversal.** One new cell, built at -O0, gives the same tables.
7. **Analysis.** The analysis runs end to end on the validation worlds. Its outputs are not interpreted.
8. **Timing and memory.** Validation timings revise the compute estimate. The peak memory of four concurrent renewal runs at 4,096 sites is checked before the primary run.

## Compute estimate

*Derived* from committed world times, population and renewal together, with four workers:
- under the key, strip-lattice-01 took 191–208 s at 576 sites, 935–1,187 s at 2,304 and 2,100–2,426 s at 4,096;
- under the rank form, arbitration-seam-01 took 205–268 s at 576 sites and 1,008–1,380 s at 2,304, about 1.2 times the key at the same N;
- lattice-size-01 and fetch-renewal-01 together took 453–517 s at 1,024 sites. At 2,304 sites they took about 1.3 times as long as strip-lattice-01;
- the estimate assumes the rank-to-key ratio holds at 1,024 and 4,096 sites, and a per-site cost near the 576-site value for the floor cells.

| Set | Worlds | Seconds per world | CPU-hours |
| --- | ---: | --- | ---: |
| S32-rank | 32 | ≈ 400–550 | ≈ 4–5 |
| S48-rank | 32 | ≈ 1,000–1,400 | ≈ 9–12 |
| S64-rank | 32 | ≈ 2,500–2,900 | ≈ 22–26 |
| 48 × 12-rank | 32 | ≈ 200–270 | ≈ 2 |
| 128 × 32-rank | 32 | ≈ 2,500–2,900 | ≈ 22–26 |
| S16-rank and S12-rank | 64 | ≈ 50–120 | ≈ 1–2 |
| Validation, with one full-horizon world | — | — | ≈ 2 h of wall time |

The primary run is about 60–73 CPU-hours, or about 15–19 hours of wall time with four workers. Worlds run in committed batches, as before.

**Memory.** arbitration-seam-01's rank renewal runs peaked at 1.3 GB at 2,304 sites, about 1.2 times strip-lattice-01's 1.1 GB under the key. strip-lattice-01's renewal runs peaked at 1.9 GB at 4,096 sites. At the same ratio, four concurrent rank runs at 4,096 sites would need about 9 GB (*derived*).

## What the result would mean

These are *assessments* for planning. None is a decision.

- **No lattice effect.**
  - lattice-size-01's size effect and strip-lattice-01's shape effects would be effects of v1's seam on a torus, at least between 576 and 4,096 sites.
  - The composition account was tested against an effect of the seam. A revision would start from the seam-free levels, where `RCCCJD` persists at every tested size and shape.
  - The floor extension would say whether any size effect appears below 576 sites.
  - The user would then decide whether to compare a seam-free arbitration as a kernel variable (arbitration-seam-01's first possible next step).
- **Size-like.** Persistence would still follow N without the seam, as the composition account predicted. A revised account could be stated for a seam-free arbitration and tested in new conditions as stage 3.
- **A shape effect remains.** Shape would act on `RCCCJD` by a route other than the seam. Locating it would need its own question, such as the bearing or an isotropic arbitration.
- **Earlier results.** Every earlier kernel study ran under v1's key, and v1 results stand as v1 results. Renewal per start barely moved with the seam in arbitration-seam-01 (0.12–0.14 in every 96 × 24 cell). Whether fetch-renewal-01's renewal-by-size trend remains without the seam would be a secondary reading here, not a primary test.

## What this cannot show

- **Which seam line, or how.** The rank form removes both lines at every shape. This is arbitration-seam-01's third possible next step.
- **An isotropic kernel.** The rank form keeps a directional order. Whether `RCCCJD` needs any preferred direction is arbitration-seam-01's fourth possible next step.
- **Orientation beyond 96 × 24.** The 24 × 96 strip is covered only by arbitration-seam-01's mirrored cell. No other tall strip runs.
- **Differences above the ceiling.** E2 and E3 cannot separate cells that both reach 1. D and F5n can, within what they measure.
- **Earlier activity-statistics comparisons.** access-dynamics-01 and dead-code-01 compared access permissions and reclamation at 32 × 32 under the key. Their comparisons are not repeated. S32-rank gives P1–P4 for one of their cells without the seam, as a description.
- **Population effects of renewal and open-endedness.** None is tested, and the six-byte genome caps complexity.
- **A stage 3 prediction.** The study tests no prediction of the composition account (decision 1).
- **Wider scope.** One cell, one founder and one substitution rate run, with N from 144 to 4,096.

## Decisions

All are recommendations awaiting agreement.

| # | Decision | Recommended |
| --- | --- | --- |
| 1 | Gate status | A diagnostic under the stage 3 gate, like directional-rules-01 and arbitration-seam-01. It tests no prediction of the composition account, and no stage 3 prediction test runs until a revision is agreed. Alternative: first agree a revised account for a seam-free arbitration, then run this design as its stage 3 test. |
| 2 | Arbitration | arbitration-seam-01's frozen rank form with every frame R. Alternative: an isotropic arbitration, which would need its own agreed rule. |
| 3 | Cells | New rank cells S32, S48, S64, 48 × 12 and 128 × 32, with arbitration-seam-01's committed 24 × 24 and 96 × 24 rank cells and the committed key cells. Alternatives: omit S32 and S48, the profile (13–17 fewer CPU-hours); or omit 128 × 32 (22–26 fewer). |
| 4 | Orientation | No 24 × 96 rank cell. arbitration-seam-01's MMM-rank stands for it through the mirror identity. Alternative: run 24 × 96 under the rank form on block A (16 worlds, about 5–6 CPU-hours). |
| 5 | Floor extension | S16-rank and S12-rank on 32 seeds, descriptive (about 1–2 CPU-hours). Alternatives: omit it, or classify its differences in the attribution. |
| 6 | Seeds | 32001–32032 in each new cell; validation 29941–29944. Alternative: block A only, at half the compute. G_rank and W_rank would keep half-widths below δ except E3 under the conservative σ, and S_W at 96 × 24 would more likely be Inconclusive. |
| 7 | Primary endpoints | E2 at t = 1,024, E3, D and F5n, in a genotype group (E2, E3, D) and a relationship group (F5n). Alternative: arbitration-seam-01's three, with F5 per site and D secondary. |
| 8 | Quantities, scale, classes and labels | G_rank, S_G, W_rank(s) and S_W(s) with seed-resampled 95% intervals; the common scale δ = G_key/4 and G_key/2; the size attribution, shape labels and descriptive patterns above. Alternative for the shape quantities: strip-lattice-01's per-strip margins g/4. |
| 9 | Code | No kernel change and no edit to earlier studies. Reuse arbitration-seam-01's frozen fork, observers and Makefile, with a new driver, translation harness and analysis. |
| 10 | Study name | `seam-free-lattice-01` |
