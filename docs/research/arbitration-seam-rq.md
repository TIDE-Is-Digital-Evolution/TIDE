# Does the arbitration key act through its order or its seam?

**Agreed 2026-12-07.** Its runs are recorded in [arbitration-seam-01](../../kernel/runs/arbitration-seam-01/README.md). The [directional-rules-01 report](../../kernel/runs/directional-rules-01/README.md#interpretation-and-limits) listed three possible next steps. The user chose the second: separate the arbitration key's directional order from its seam with study-local forks, before any kernel variable. This brief sets out how. Every choice under [decisions](#decisions) was agreed as recommended. Reference values are *derived* from the committed tables of lattice-size-01, strip-lattice-01 and directional-rules-01 unless marked otherwise.

**Question.** In directional-rules-01, mirroring v1's arbitration key removed `RCCCJD` from the 96 × 24 strip. On a torus the key does two things:
- **Order.** Away from the wrap, it ranks contested claims by the direction they place in.
- **Seam.** On the first and last columns and rows, wrapping reverses some of those comparisons.

Replace the key with a rule that ranks claims by direction everywhere, keeping the order and removing the seam. Does the orientation effect survive?

## Why this study

- **Arbitration carried most of the orientation effect** (*executed run*). Under directional-rules-01's preregistered rules, the genotype endpoints were attributed Partly to arbitration and fetch-dependent births Mainly to arbitration. Placement was Negligible. With v1's key, a living `RCCCJD` carrier was present at 92–98% of window levels whichever way it fetched. With the mirrored key it was present at 7–18% ([results](../../kernel/runs/directional-rules-01/README.md)).
- **That study could not separate the key's two features.** Mirroring the key turns its order and its seam together.
- **The committed shapes cannot separate them either** (*derived*). Under v1, the seam lines where the top-ranked claim loses are the first and last columns: 2H sites, a share 2/W of the lattice ([below](#the-v1-key-at-the-seam)). That share orders the shapes exactly as the width W does. W is also the extent along the axis of the key's order and, for `RCCCJD`, of its fetch.

| Set | Major-seam share under v1 (2/W) | E2 | E3 |
| --- | ---: | ---: | ---: |
| 24 × 24 | 8.3% | 0.005 | 0.070 |
| 24 × 96 | 8.3% | 0.028 | 0.174 |
| 32 × 32 | 6.3% | 0.023 | 0.170 |
| 48 × 12 | 4.2% | 0.059 | 0.175 |
| 48 × 48 | 4.2% | 0.233 | 0.657 |
| 64 × 64 | 3.1% | 0.771 | 0.975 |
| 96 × 24 | 2.1% | 0.764 | 0.963 |
| 128 × 32 | 1.6% | 0.959 | 1 |

Values from strip-lattice-01's [per-set means](../../kernel/runs/strip-lattice-01/results/supplement/extent.tsv). Neither the share nor W orders every set. 48 × 12 and 48 × 48 have the same of both, but their E2 differs fourfold.

- **The answer decides what kind of effect this is** (*assessment*).
  - **If the seam carries it,** the orientation effect comes from v1's tie-break on a torus, not from lattice shape. The size effect on squares could share the cause, because the seam share there is 2/L.
  - **If the order carries it,** together with the lattice's extent along its axis, the effect needs no seam. A revised account could use that extent.
- **Cost.** Two new cells at 96 × 24 and one small square. The cells with the seam are already committed.

## The v1 key at the seam

*Code inspection* of `kernel/src/vm.cpp` and the [contract](../r0-kernel-contract.md). The contract states: "A contested claim goes to the smallest origin coordinate (x, then y)". The code compares x·H + y of the claimants' sites. The claims on one site come from its four neighbors. Name each claim by the direction it places in.

The table enumerates the winning order at every target site of the 96 × 24 torus (*derived*):

| Target sites | Sites | Order, winner first | Change from the interior |
| --- | ---: | --- | --- |
| Interior | 2,068 | E, N, S, W | — |
| Column x = 0, other rows | 22 | N, S, W, E | The east-placing claim, wrapping from x = 95, loses to all |
| Column x = 95, other rows | 22 | W, E, N, S | The west-placing claim, wrapping from x = 0, beats all |
| Rows y = 0 and y = 23, other columns | 188 | E, S, N, W | The north- and south-placing claims swap |
| Corners at x = 0 | 2 | S, N, W, E | Both |
| Corners at x = 95 | 2 | W, E, S, N | Both |

- **Major seam.** The 48 sites where the interior's top claim is not first: columns x = 0 and x = 95 with their corners, 2.1% of the lattice.
- **Minor seam.** The 188 sites where only the middle of the order changes, 8.2%.
- **Mirrored key.** The key (y, x) is the reflection of the key (x, y).
  - Interior order N, E, W, S.
  - Major seam: rows y = 0 and y = 23, 192 sites (8.3%).
  - Minor seam: the columns, 44 sites (1.9%).
- **Squares.** Under v1 on an L × L torus, the major seam has 2L sites: 8.3% at 24 × 24 and 3.1% at 64 × 64.

On 96 × 24, the wide orientation (RRR) therefore has a short major seam and the mirrored tall orientation (MMM) a long one.

The other kernel rules act the same at every site of a torus. Under an arbitration rule without a seam, every site would be equivalent, apart from the keys of the substitution draws (*derived*).

## Fork rule

**Rank form** (agreed transition). A contested site goes to the claim whose direction, from claimant to site, comes first in the order φ_A(E), φ_A(N), φ_A(S), φ_A(W). That is E, N, S, W under the reference arbitration frame and N, E, W, S under the mirrored one. Losers wait for the next tick, as in v1. Uncontested claims are unaffected.

- **No ties.** When W and H are at least 3, the claims on one site come from different sides of it, so the order never ties (*derived*). Under the rank form, a torus with W or H below 3 is refused when the world is built.
- **Equal to v1 in the interior.** There the rank form awards every contest as the v1 key does. On 96 × 24 the two can differ only at the 236 seam sites, and only when a site's claims include a pair whose order the seam reverses (*derived*).
- **With the frames.** The rank form is added to directional-rules-01's fork. The bearing and placement frames are unchanged, and the arbitration frame now selects the order. Under the coordinate form, the fork is directional-rules-01's, byte for byte.
- **Configuration and hash.** v1 already names its arbitration setting, `coordinate_priority`, and writes it into the state hash (*code inspection* of `vm.hpp` and `vm.cpp`). The rank form is a second value of that setting. The hash then changes under the rank form, and v1 and directional-rules-01 hashes are unchanged.

**Acceptance criteria** (AGENTS.md):
- **Instruction semantics.** Unchanged. Only which claim wins a contested site changes.
- **Resource accounting.** Unchanged. A won claim moves one site from free to reserved, as in v1.
- **Locality.** The winner is chosen among the site's four neighbors by the side each sits on. No global coordinate enters.
- **Deterministic replay.** The rule draws nothing, and its setting enters the hash.

**Identities** (*derived*):
- **Mirror identity.** As under the key, a world under frames c on W × H, reflected across x = y, is the world under the complementary frames c̄ on H × W. MMM-rank on 96 × 24 is therefore the 24 × 96 strip under RRR-rank, reflected, apart from the draw keys.
- **Translation identity.** Under the rank form with substitution off, a world shifted cyclically by any (dx, dy) stays the shifted world at every tick. Under the key it does not, because the seam stays in place.

**Why a rank form** (*assessment*):
- **It keeps the order everywhere.** It changes v1 only on the 236 seam sites, 10.2% of the 96 × 24 lattice.
- **An isotropic rule would remove the order as well.** It could not tell the two features apart. It remains the first option of the directional-rules-01 report.
- **A bounded lattice would remove the wrap** but add edges where sites have fewer neighbors, and change what an extent means.
- **A seam that moves each tick** would keep the seam's share of contests but spread it over the lattice. It would test the seam's position against its share, which is a later question.

## Design

**Fixed rules.** As in directional-rules-01:
- read_fetch access with retain reclamation;
- horizon 2²² ticks;
- 20,000 ppm copy substitution;
- age limit 80;
- first-free placement, torus and next-tick newborns;
- founder `R..CLD` at (24, 12) with newborn registers, facing φ_B(east);
- material-parent genealogy.

**Cells at 96 × 24.**

| Cell | Frames (bearing, placement, arbitration) | Arbitration form | Major seam | Orientation | Worlds |
| --- | --- | --- | --- | --- | --- |
| RRR-key | R R R | v1 key | columns, 48 sites | wide | committed, strip-lattice-01 |
| MMM-key | M M M | mirrored key | rows, 192 sites | tall, in mirror | committed, directional-rules-01 |
| RRR-rank | R R R | rank: E, N, S, W | none | wide | new |
| MMM-rank | M M M | rank: N, E, W, S | none | tall, in mirror | new |

RRR-rank and MMM-rank differ only in which side of the lattice the rules' axes run along, and in the draw keys (*derived*).

**Square check** (secondary). Cell L24-rank is 24 × 24 with all frames R and the rank form. Its founder `R..CLD` is at (6, 12), as in lattice-size-01. It is compared with the committed 24 × 24 and 64 × 64 worlds: lattice-size-01's for E2 and E3, and fetch-renewal-01's for F5.

**Seeds.**
- **Primary.** 32001–32032 in every new cell, as in the committed cells. Block A is 32001–32016 and block B is 32017–32032.
- **Independence.** Worlds of different cells are treated as independent.
- **Validation.** 29941–29944.

**Measurement.** As in directional-rules-01. The frozen observers of lattice-size-01 and fetch-renewal-01 are compiled against the fork, with only an arbitration-form option added to their parsing. Windows, filters, grid, census, ledger, sampling and renewal scoring are unchanged.

**Code.** The directory `kernel/runs/arbitration-seam-01` holds:
- a patch applied after directional-rules-01's frozen VM patches, to build-directory copies of `vm.hpp` and `vm.cpp`;
- observer patches limited to the new option;
- a driver, the analysis, rule controls and the identity harnesses.

The reference kernel, the contract and every earlier study stay unchanged.

## Accounts and predictions

Δ_key is the orientation effect with the seam, Δ_rank the effect without it, and S = Δ_key − Δ_rank the seam's share ([definitions](#quantities)).

| Account | Statement | Δ_rank | S |
| --- | --- | --- | --- |
| **Seam** | The orientation effect comes from the key's seam | ≈ 0 | ≈ Δ_key |
| **Order and extent** | It comes from the key's order with the bearing, and from the lattice's extent along their axis. The seam is incidental. | ≈ Δ_key | ≈ 0 |
| **Both** | Each carries part | between | between |

- **Levels.** Under the seam account, the long major seam of MMM-key would be what suppresses `RCCCJD`, so MMM-rank would rise toward RRR-rank (*assessment*). The opposite direction is possible. S_W and S_T report the change on each orientation.
- **No account is favored** (*assessment*). The committed E3 values of all eight directional-rules-01 cells follow the major-seam share: 92–98% with the v1 key's 48 seam sites and 7–18% with the mirrored key's 192. They follow the axis of the key's order just as well.

## Endpoints

**Primary, per world**, as in directional-rules-01:

| Endpoint | Definition |
| --- | --- |
| E2 | Share of window timepoints with `RCCCJD` in F(A) at t = 1,024 |
| E3 | Share of window levels with a living `RCCCJD` carrier, no filter |
| F5 | Fetch-dependent birth records by `RCCCJD` executors per generation in the start window |

**Secondary** (descriptive):
- directional-rules-01's secondary set: E1, E2 at t = 4,096, carriers, clusters, join ratio, ξ, fetch sources, origins, global losses, F1–F4, providers and loss starts;
- S_W and S_T, the change from removing the seam on each orientation;
- the square check;
- every primary class within each seed block.

## Analysis rules

These rules are fixed before any new world runs.

### Quantities

Let Y(c) be the mean of an endpoint over the 32 worlds of cell c.
- **Δ_key = Y(RRR-key) − Y(MMM-key).** The orientation effect with the seam. It is directional-rules-01's Δ, recomputed from the raw tables, and must equal its committed value.
- **Δ_rank = Y(RRR-rank) − Y(MMM-rank).** The orientation effect without the seam.
- **S = Δ_key − Δ_rank.** The seam's share.
- **S_W = Y(RRR-rank) − Y(RRR-key) and S_T = Y(MMM-rank) − Y(MMM-key).** The change from removing the seam on the wide and the tall orientation. S = S_T − S_W (*derived*).

Each quantity gets a 95% percentile bootstrap interval from 10,000 resamples of seeds, each seed carrying its four worlds, with a fixed generator seed.

### Reference scale

As in directional-rules-01. Δ_ref is the committed orientation difference on block A, the 96 × 24 mean minus the 24 × 96 mean, and δ = Δ_ref/4.

| Endpoint | Δ_ref | δ | Δ_ref/2 |
| --- | ---: | ---: | ---: |
| E2 | 0.760 | 0.190 | 0.380 |
| E3 | 0.795 | 0.199 | 0.397 |
| F5 | 195.4 | 48.9 | 97.7 |

### Classes

**For Δ_rank and S** (the first that applies):
1. **Principal:** the lower bound is above Δ_ref/2.
2. **Contributing:** the lower bound is above δ.
3. **Opposing:** the upper bound is below −δ.
4. **Negligible:** the interval lies within (−δ, δ).
5. **Inconclusive.**

**For S_W and S_T:** Rise (lower bound above δ), Fall (upper bound below −δ), Negligible (within (−δ, δ)) or Inconclusive.

### Attribution

Attribution is made separately for the genotype (E2 and E3 together) and the relationship (F5). The first label that applies:
1. **Carried by the seam:** S is Principal and Δ_rank is Negligible on every endpoint of the group.
2. **Mainly the seam:** S is Principal on every endpoint of the group.
3. **Carried by order and extent:** Δ_rank is Principal and S is Negligible on every endpoint of the group.
4. **Mainly order and extent:** Δ_rank is Principal on every endpoint of the group.
5. **Shared:** Δ_rank and S are both Principal or Contributing on every endpoint of the group.
6. **Partly the seam,** or **Partly order and extent:** one of them alone is Principal or Contributing on every endpoint of the group.
7. **Unattributed:** otherwise. The four cell means are then the main result.

Δ_rank + S = Δ_key, and Δ_key is close to Δ_ref, so in expectation at most one of them is Principal (*derived*).

### Square check

Q = Y(L24-rank) − Y(L24-key) is compared with the committed gap G = Y(L64) − Y(L24-key): 0.766 on E2, 0.906 on E3 and 272.1 on F5. Its interval resamples seeds, each carrying its L24-key, L24-rank and L64 worlds. The classes, first that applies:
1. **Large rise:** the lower bound is above G/2.
2. **Rise:** the lower bound is above G/4.
3. **Fall:** the upper bound is below −G/4.
4. **Negligible:** the interval lies within (−G/4, G/4).
5. **Inconclusive.**

Q is secondary and does not enter the attribution.

### Other rules

- **Unreached and extinct worlds** follow directional-rules-01's rules at 96 × 24. If more than 10% of the living worlds in any 96 × 24 cell have Ḡ < 20,480 at the horizon, every class is Inconclusive. L24-rank follows lattice-size-01's rules.
- **Δ_key check.** If the recomputed Δ_key differs from directional-rules-01's committed value, the analysis stops, because that is a code fault.

## Expected resolution

*Derived*, assuming independent worlds and, for every cell, the largest per-world SD of any directional-rules-01 cell. A quantity built from k cell means of n worlds each has a 95% half-width of 1.96 σ √(k/n).

| Endpoint | σ | Δ_rank, 32 seeds | S, 32 seeds | S, 16 seeds | δ |
| --- | ---: | ---: | ---: | ---: | ---: |
| E2 | 0.168 | 0.082 | 0.116 | 0.165 | 0.190 |
| E3 | 0.237 | 0.116 | 0.164 | 0.232 | 0.199 |
| F5 | 54.6 | 26.8 | 37.8 | 53.5 | 48.9 |

With 32 seeds every half-width is below δ. With block A alone, S's half-width exceeds δ on E3 and F5, so S could stay Inconclusive.

## Validation (before any study seed)

1. **Frozen sources.** The observers, the reference VM sources and directional-rules-01's patches match the digests recorded by lattice-size-01, fetch-renewal-01, strip-lattice-01 and directional-rules-01.
2. **Reproduction under the coordinate form.** The fork reproduces the following byte for byte:
   - directional-rules-01's validation worlds in all eight cells;
   - its primary world MMM-32001 at the full horizon, with every table and archive, so that the committed MMM cell can serve as MMM-key;
   - lattice-size-01's and fetch-renewal-01's validation world L24-29941, so that the committed 24 × 24 worlds can serve as L24-key.
3. **Rule controls.** Fixed programs on 7 × 5 tori with substitution off, under both arbitration frames, check:
   - the winner for every set of contesting claims at every class of site: interior, each seam column, each seam row and each corner;
   - agreement with the key at interior sites, and the tabled differences at seam sites;
   - refusal of tori narrower than 3 under the rank form;
   - the hash, unchanged under the coordinate form and distinct under the rank form.
4. **Mirror identity.** Under the rank form, each frame set on 96 × 24 is checked against its complement on 24 × 96, with a hand-built world, for 2¹² ticks, as in directional-rules-01.
5. **Translation identity.** Under the rank form, a hand-built world with contested claims, shifted by several (dx, dy), equals the shifted original at every tick for 2¹² ticks. The shifts include ones that move claims across both seams. The same test under the v1 key must fail, which shows that it detects the seam.
6. **Identity in every new cell.** Seeds 29941–29944, 2¹⁶ ticks:
   - the observed and bare end hashes are equal;
   - the census identities hold;
   - the renewal census equals the population census.
7. **Reverse traversal.** One rank cell, built at -O0, gives the same tables.
8. **Analysis.** The analysis runs end to end on the validation worlds. Its outputs are not interpreted.
9. **Timing.** Validation timings revise the compute estimate before the primary run.

## Compute estimate

*Derived* from committed world times, population and renewal together, with four workers:
- 903–1,352 s per world at 96 × 24 in directional-rules-01;
- about 270–300 s per world at 24 × 24: 194–225 s in lattice-size-01 and a mean of 74 s in fetch-renewal-01.

| Set | Worlds | Wall time | CPU-hours |
| --- | ---: | ---: | ---: |
| RRR-rank and MMM-rank, 32 seeds | 64 | ≈ 4–6 h | ≈ 16–24 |
| L24-rank, 32 seeds | 32 | ≈ 0.6–0.7 h | ≈ 2.4–2.7 |
| Validation, including one full-horizon world | — | ≈ 1–1.5 h | — |

Worlds run in committed batches, as before.

## What the result would mean

These are *assessments* for planning. None is a decision.
- **The seam carries the effect.**
  - The orientation effect would come from v1's coordinate tie-break on a torus, not from lattice shape. So would strip-lattice-01's finding that wide strips beat the same-N square.
  - v1 results stand as v1 results, but every shape comparison under v1 includes the seam.
  - The square check would say whether the 24 × 24 level shares the cause.
  - The user would then decide two things: whether to compare a seam-free arbitration (this rank form or an isotropic one) as a kernel variable, and whether to repeat any stage 2 or 3 comparison under it.
- **Order and extent carry it.** The effect would need no seam. A revised account could use the extent along the axis of the key's order and the fetch direction. An isotropic arbitration would test whether any directional order is needed.
- **Shared or unattributed.** A revision would have to account for both features.

## What this cannot show

- **Which seam line.** The rank form removes the major and minor seams together. Which line matters is untested, and so is whether a seam acts through its position or its share of sites.
- **An isotropic kernel.** The rank form keeps a directional order. Whether `RCCCJD` needs any preferred direction is a separate question.
- **The order apart from the bearing.** Both rank cells fetch along the order's top direction. Whether the order alone matters at a fixed bearing without the seam is untested. The alternative under decision 3 would test it.
- **Mechanism.** The frozen observers do not record where `RCCCJD` lives relative to the seam. The study shows whether the seam matters, not how.
- **Other shapes.** Only 96 × 24 and the 24 × 24 check run.
- **A stage 3 prediction.** The study tests no prediction of the composition account (decision 1).
- **Wider scope, population effects of renewal and open-endedness.** Only one cell, one founder and one substitution rate run. No population effect of renewal is tested. The six-byte genome caps complexity, so nothing here bears on open-ended growth.

## Decisions

All ten were agreed as recommended on 2026-12-07.

| # | Decision | Agreed |
| --- | --- | --- |
| 1 | Gate status | A diagnostic under the stage 3 gate, like directional-rules-01. It tests no prediction of the composition account. No stage 3 prediction test runs until a revision is agreed. |
| 2 | Manipulation | Replace the v1 key with the rank form, which keeps the order and removes the seam. Alternatives: an isotropic arbitration, a bounded lattice or a seam that moves each tick. |
| 3 | Cells | RRR-rank and MMM-rank at 96 × 24, with the committed RRR and MMM worlds as the key cells. Alternative: also run RRM-rank and MRR-rank, 64 more worlds, to read the order's effect at a fixed bearing without the seam. |
| 4 | Fork rule | The rank-form transition above, with its refusal of narrow tori and its hash rule |
| 5 | Square check | L24-rank on 32 seeds, as a secondary comparison. Alternatives: omit it, or add 64 × 64 under the rank form (about 26–29 more CPU-hours). |
| 6 | Seeds | 32001–32032 in each new cell; validation 29941–29944. Alternative: block A only, at half the compute, which could leave S Inconclusive on E3 and F5. |
| 7 | Primary endpoints | E2 at t = 1,024, E3 and F5, as in directional-rules-01 |
| 8 | Quantities, classes and attribution | Δ_rank and S with seed-resampled 95% bootstrap intervals, δ = Δ_ref/4 and Δ_ref/2 from the committed orientation differences, and the attribution above |
| 9 | Code | A study-local patch applied after directional-rules-01's frozen patches, and observer patches limited to one option. The reference kernel, the contract and earlier studies stay unchanged. Under the coordinate form, the fork must reproduce directional-rules-01 byte for byte. |
| 10 | Study name | `arbitration-seam-01` |
