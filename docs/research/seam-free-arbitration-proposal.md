# Seam-free arbitration as a contract setting

**Proposed 2026-12-08; not agreed.** Every option, rule and recommendation below is a proposal awaiting the user's agreement. Nothing here changes the kernel, the contract or any committed study. Claims are marked *executed run*, *code inspection*, *derived* or *assessment*.

## Why

- **v1 arbitration has a seam** (*code inspection*). The [contract](../r0-kernel-contract.md#world-and-time) awards a contested site to "the smallest origin coordinate (x, then y)". `World::step` in `kernel/src/vm.cpp` compares `x·H + y` of the claimants' sites. In the interior this orders claims by placement direction, E, N, S, W. On a torus, the claims that wrap across x = 0 or y = 0 compare in reverse, so the order changes on the two edge columns and rows ([table](arbitration-seam-rq.md#the-v1-key-at-the-seam)).
- **The seam carried the stage 3 lattice results** (*executed run*). In [arbitration-seam-01](../../kernel/runs/arbitration-seam-01/README.md), the rank form, which keeps the interior order and removes the seam, removed the orientation effect at 96 × 24 on every primary endpoint. It raised `RCCCJD` at 24 × 24 from near absence to the 96 × 24 level per site.
- **Every v1 study ran under it** (*code inspection* of the run records). Access-dynamics-01, dead-code-01, lattice-size-01, fetch-renewal-01 and strip-lattice-01 all ran on tori under the coordinate key. Their results stand as v1 results, but whether they depend on the seam is open, except where arbitration-seam-01 tested it.
- **The risk was noted before v1** (*source*: the project's own [update-semantics note](spatial-update-semantics.md), 2026-11-15). Its acceptance table says "A fixed site priority is reproducible but may introduce spatial bias" and asks for "symmetric contenders under reflections/rotations". v1's key is not symmetric under translation on a torus.
- **It is a property of the baseline, not an ecological variable** (*assessment*). The seam is a fixed line of sites where competition for space follows different rules. A one-mechanism comparison under v1 varies that mechanism in a world with this inhomogeneity built in. AGENTS.md already treats scheduling and placement as named experimental variables. Arbitration should be one too, with more than one supported setting.

Today the contract says "Arbitration and scheduling have one supported setting each in v1" and "no … alternate arbitration is implemented in v1". The code already names the setting (`Arbitration::coordinate_priority` in `vm.hpp`) and writes it into the state hash (`vm.cpp`, line 255) (*code inspection*). Adding a value is therefore a contract change of a named variable, not a change of the reference.

## Candidate settings

### A. `direction_rank` (the rank form)

**Transition.** A contested site goes to the claim whose direction, from claimant to site, comes first in the order E, N, S, W. Losers wait for the next tick. Uncontested claims are unaffected. A toroidal world narrower than 3 sites in either direction is refused when the world is built.

- **No ties** (*derived*). With W and H at least 3, the claims on one site come from different neighbors of it, so the order is total.
- **Equals v1 wherever v1 has no wrap** (*derived*). On a bounded lattice no claim wraps, so the coordinate key orders every contest E, N, S, W, as the rank form does. Under bounded boundaries the two settings give the same world, bit for bit. On a torus they differ only on the seam sites. This should be checked by a validation run before adoption.
- **Already implemented and validated in a fork** (*executed run*). arbitration-seam-01's `vm.cpp.patch` implements it. Its validation reproduced directional-rules-01 under the coordinate form byte for byte and checked the translation identity under the rank form.
- **Keeps a preferred direction.** Every contest still favors the east-placing claim. arbitration-seam-01 did not test whether `RCCCJD`, which fetches east, needs that order.

### B. `keyed_random` (an isotropic rule)

**Transition.** For each contested site, one keyed draw orders the competing claims. The key is seed, resolving tick and target site, with a domain tag distinct from the substitution draws. The first claim in that order wins. Losers wait for the next tick.

- **No preferred direction or position** (*derived*). Every direction is equally likely to win, at every site, in expectation.
- **Deterministic replay.** The draw is keyed like the substitution draws, so the same seed and configuration reproduce the world bit for bit.
- **Locality.** The winner is chosen among the site's neighbors. The target site enters only the draw key, as CPU sites already do for substitution.
- **Not yet implemented.** It needs a domain-separated draw and a test that each direction wins about a quarter of two-way contests in a fixed-program assay.
- **It changes draws, not just order.** Comparing B with A changes two things at once, the direction preference and determinism of tie-breaks. A comparison of A and B answers "does `RCCCJD` need a preferred direction?", which is arbitration-seam-01's fourth possible next step.

### Not proposed

- **A seam that moves each tick.** It keeps the seam's share but spreads its position. It answers "position against share", a diagnostic question better done with a study-local fork.
- **Bounded worlds as the fix.** They remove the wrap but add edges where sites have fewer neighbors. Boundary is already its own named variable.

## Acceptance criteria (AGENTS.md)

| Criterion | A. `direction_rank` | B. `keyed_random` |
| --- | --- | --- |
| Instruction semantics | Unchanged; only which claim wins changes | Unchanged; only which claim wins changes |
| Resource accounting | Unchanged; a won claim moves one site from free to reserved | Same |
| Locality | Winner chosen by the side each claimant sits on; no global coordinate | Winner chosen among neighbors; site enters only the draw key |
| Deterministic replay | Draws nothing; setting enters the hash | Keyed draw; setting enters the hash |

## Re-checking v1 results

The aim is to learn which headline v1 results depend on the seam, not to rerun every study. Each re-check would get its own short brief with endpoints and rules copied from the original, and run under the adopted setting with the original's seeds so the key cell is the committed v1 data.

| Priority | v1 result | Why it might depend on the seam | Re-check | Rough cost |
| --- | --- | --- | --- | --- |
| 1 | Lattice size and strip shape (lattice-size-01, strip-lattice-01) | The seam's share falls with size (*derived*) and carried the 96 × 24 orientation effect (*executed run*) | Covered by the agreed [seam-free-lattice-01](seam-free-lattice-rq.md) | 60–73 CPU-hours (in that brief) |
| 2 | Access C3: reads plus fetch raised Bedau's mean new activity at 32 × 32 (access-dynamics-01, replicated in dead-code-01) | The only supported population-level claim of v1. arbitration-seam-01 found the activity statistics moved with the seam, in different directions at different sizes | self and read_fetch at 32 × 32, retain, 32 seeds each | About 8–10 CPU-hours (*derived* from seam-free-lattice-01's estimate of 4–5 CPU-hours per 32 rank worlds at 32 × 32) |
| 3 | Fetch renewal fractions and the lineage-shuffle excess (fetch-renewal-01) | Computed on lattice-size-01 worlds, whose `RCCCJD` levels the seam held down | Reuse the seam-free-lattice-01 worlds; no new world runs | Analysis only |
| 4 | Dead code: no primary endpoint differed (dead-code-01) | Mostly null; a null under the seam says little about a null without it | Defer unless 2 changes | — |

Stage 1 (neighbor-dependence fields of 16 × 4 and fixed-program assays) is not listed. Its claims are existence results from assays and short fields, and its fields were not reported to depend on arbitration (*assessment*; not checked here).

## Decisions

All are recommendations awaiting agreement.

| # | Decision | Recommended | Alternatives |
| --- | --- | --- | --- |
| 1 | Add arbitration settings to the contract | Add A (`direction_rank`) now, as a second supported value; implement it in `kernel/src/vm.cpp` from arbitration-seam-01's patch, with tests for the bounded-world identity, the translation identity on a torus and the narrow-torus refusal | Also add B now; or keep arbitration study-local |
| 2 | Default for new studies | Keep `coordinate_priority` as the v1 default for replay. Decide the default for later studies after seam-free-lattice-01 reports | Make `direction_rank` the default now (a v1.1 contract) |
| 3 | Isotropic setting | Write B as a rule and agree it before implementing, as the instrument for "does `RCCCJD` need a preferred direction?" | Drop it |
| 4 | Re-checks | Run re-check 2 (access C3) under A after seam-free-lattice-01; do re-check 3 as analysis of its worlds | Run re-check 2 now; or none |
| 5 | Contract version | Call the contract with two arbitration values v1.1; v1 hashes and every committed result stay valid because the coordinate setting is unchanged | Wait for a v2 with other changes |
