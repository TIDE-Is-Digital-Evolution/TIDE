# What reference VM v1 showed: neighbor dependence, renewal and lattice effects

**Draft, 2026-12-08, at commit `e48fced3`.** The write-up target (repository report, preprint or venue) is not chosen. No experiment or simulation was run for this draft. Each number restates a committed record linked beside it. *Derived* marks arithmetic done here on recorded numbers, and *assessment* marks a judgment made here. Sections marked **To do** need work before the draft is complete.

## Summary

TIDE's reference VM v1 is a synchronous lattice of individual CPUs. Each can read and fetch instructions from its four neighbors, writes only to its own reservation, and competes for space before division. Starting from one supplied six-byte ancestor, v1 was used to ask whether ecological dependence on neighbors evolves, whether such relationships persist across turnover, and whether neighbor access changes long-term dynamics.

1. **Dependence evolves, but its carriers are short-lived.** Descendants evolved heritable dependence on neighbor instruction fetch and, separately, on neighbor data reads. In untreated fields, no changed program was kept past its first carrier's death.
2. **Access had one population-level effect.** Reads plus fetch raised Bedau's mean new activity over self-only access, replicated on new seeds. No MODES endpoint differed. Retaining dead code changed no primary endpoint.
3. **A fetch relationship was renewed, mostly among kin.** Where the fetch-requiring genotype `RCCCJD` was common, 13.8% of executor–provider starts were renewed at least once across turnover of both roles. A lineage-shuffle null reproduced about 83% of that. A copying relationship was never renewed without a supplied partner.
4. **Lattice size and shape effects were largely an arbitration artifact.** `RCCCJD` persisted far more on large squares and on wide strips. A sequence of diagnostics traced the orientation effect at 96 × 24 to the seam that v1's coordinate tie-break leaves on a torus. Without the seam, `RCCCJD` persisted in both orientations and at 24 × 24. Whether the size effect remains without the seam is being tested.

The fourth result is also a methods result: a deterministic tie-break that is reproducible and local can still make a torus inhomogeneous, and that inhomogeneity can dominate a spatial comparison.

## 1. The system

*Code inspection* and the [contract](../r0-kernel-contract.md); worked example in [r0-worked-birth](../r0-worked-birth.md).

- **Space.** A W × H torus (bounded optional), one bank of up to 32 bytes per site. Space is the only conserved quantity: free + reserved + occupied equals the area.
- **Individuals.** Each occupied bank has its own CPU. The instruction set is 12 one-byte instructions (`R.JTSH+>CLDP`): reserve, no-op, jump abroad, return, select a neighbor or own read bank, advance the read pointer, turn, copy, loop, divide and pause.
- **Access.** A CPU always reads and fetches its own body. Two flags allow reading and fetching from all four neighbors. Writes go only to the CPU's own reservation.
- **Update.** Synchronous two-phase: every CPU attempts one instruction against the opening world, then conflicts are resolved. Newborns start next tick.
- **Arbitration.** A contested site goes to the claim from the smallest origin coordinate (x, then y). See [section 5](#5-the-arbitration-seam).
- **Death and residue.** Age limit 80 ticks. The dead's bytes stay as unowned, readable, fetchable memory (`retain`), or are cleared (`empty`).
- **Mutation.** One per-copy substitution at 20,000 ppm, drawn from keyed draws. Genome length is fixed.
- **Replay.** Seed and configuration reproduce the world bit for bit; a canonical state hash is recorded for every world.
- **Ancestor.** `R..CLD`, which copies itself without neighbors.

**Consequence of fixed length** (*derived* in the [strategic review](strategic-review.md#2-what-the-v1-rules-can-and-cannot-show)). A six-byte founder has only six-byte descendants, and there are at most 13⁶ = 4,826,809 genotypes. v1 compares dynamics; it cannot show growth of complexity.

## 2. Does neighbor dependence evolve? (stage 1)

[Stage report](neighbor-dependence-results.md) · [First-stage summary](first-stage-summary.md) · [RQ brief](neighbor-dependence-rq.md)

Dependence is scored per individual by permission forks: the focal's own read or fetch access is denied and its reproduction compared, in its own birth environment.

- **Fetch.** In 7 of 32 prospective seeds, a field mother and her daughter each needed neighbor fetch in a serial three-generation assay ([horizon-01](../../kernel/runs/horizon-01/README.md)).
- **Read.** Two independent five-byte worlds among 16,384 each produced six consecutive read-dependent individuals ([placement-01](../../kernel/runs/placement-01/README.md), [inheritance-01](../../kernel/runs/inheritance-01/README.md)). In six-byte fields, changed read-dependent mother–daughter pairs arose in 22 and 8 of 1,024 worlds ([six-origin-01](../../kernel/runs/six-origin-01/README.md)).
- **Continuity depends on how it is traced.** Permission forks, uninterrupted identical genomes and per-byte donor identity gave different answers. Identical bytes reappeared after tracked fetch families died ([persistence-01](../../kernel/runs/persistence-01/README.md)). In 845 of 3,161 intact living-template births, the template came from an individual with no offspring of its own ([sequence-stock-01](../../kernel/runs/sequence-stock-01/README.md)).
- **Short-lived.** All eight prospective fetch families had ended by tick 713. In 4 of 1,024 long-run worlds a read-dependent pedigree crossed a program change, but every later birth carried the original program again ([trait-lineage-01](../../kernel/runs/trait-lineage-01/README.md)).

**Conditions.** 64-site tori (8 × 8 or 16 × 4), horizons of 512–8,192 ticks.

## 3. Does neighbor access change long-term dynamics?

Three preregistered population studies at 32 × 32 over 2²² ticks, measured with Bedau's activity statistics against a neutral shadow and MODES metrics after a persistence filter.

| Study | Comparison | Result | Record |
| --- | --- | --- | --- |
| Access | self vs read vs read_fetch | read_fetch raised mean new activity (P4) over self (C3 supported). No MODES endpoint differed. Read-only and fetch-added comparisons inconclusive. | [access-dynamics-01](../../kernel/runs/access-dynamics-01/README.md) |
| Dead code | retain vs empty, in read and read_fetch | No primary endpoint differed; both claims inconclusive. One mechanism endpoint (M2) differed, traced post hoc to all-zero offspring copied from cleared reservations. C3 replicated on new seeds. | [dead-code-01](../../kernel/runs/dead-code-01/README.md) |
| Lattice size | 24, 32, 48, 64 squares, read_fetch-retain | Size changed every primary endpoint (Spearman ρ 0.69–0.85), attributed to size rather than filter length. `RCCCJD` passed the t = 1,024 filter in 4 of 32 worlds at 24 × 24 and 31 of 32 at 64 × 64. | [lattice-size-01](../../kernel/runs/lattice-size-01/README.md) |

- **What P4 measures** (*from the record*). A higher P4 means more accumulated presence among non-dominant genotypes. It follows from the definitions; no mechanism was identified.
- **The fetch-requiring genotype.** Across these studies the only dependent genotype in the filtered sets was `RCCCJD`, which reproduces only with neighbor fetch. Its persistence rose with lattice size and was higher with retained dead code. No genotype required residue directly.

## 4. Do relationships persist across turnover? (stage 2)

[Decision report](relationship-renewal-decision.md) · [Evidence summary](relationship-renewal-evidence.md)

| Relationship | Verdict | Basis |
| --- | --- | --- |
| Copying, untreated | Not observed | 0 of 1,024 worlds ([natural-renewal-01](../../kernel/runs/natural-renewal-01/README.md)); 0 renewals in 29 of 5,300 further worlds with a start ([natural-renewal-02](../../kernel/runs/natural-renewal-02/findings.md)) |
| Copying, supplied partner | Observed once, not sustained | One renewal at depth one; the pedigree then ended ([partner-placement-01](../../kernel/runs/partner-placement-01/README.md)) |
| `RCCCJD` fetch, established populations | Observed, sometimes repeated, mostly kin | 13.8% of 6,981 starts renewed at least once, 3.8% at least twice; a lineage-shuffle null reproduced about 83% and 66% ([fetch-renewal-01](../../kernel/runs/fetch-renewal-01/README.md)) |
| Population effect of renewal | Inconclusive: not tested | No design could vary renewal at fixed access under v1 |

In fetch-renewal-01, 70–83% of providers were `RCCCJD` themselves, so both roles were mostly one genotype ([strategic review](strategic-review.md)).

## 5. Lattice shape and the arbitration seam (stage 3)

**The prediction test.** The *composition account* holds that `RCCCJD` persistence follows the number of sites N. [strip-lattice-01](../../kernel/runs/strip-lattice-01/README.md) compared wide strips with squares of the same N. Both verdicts were **Not supported**: at 96 × 24, `RCCCJD` was in the filtered set at 76% of window timepoints, against 23% at 48 × 48 (same N). The transposed 24 × 96 strip kept it at 3%.

**Locating the orientation effect.** Two diagnostics with study-local forks followed:

- [directional-rules-01](../../kernel/runs/directional-rules-01/README.md) mirrored the bearing, placement and arbitration rules one at a time across the diagonal at 96 × 24. Mirroring arbitration alone removed `RCCCJD` as the transpose did; placement made no detectable difference.
- [arbitration-seam-01](../../kernel/runs/arbitration-seam-01/README.md) replaced the coordinate key with a rank form that keeps its interior order (E, N, S, W) and removes its seam. The orientation difference vanished on every primary endpoint, and both attributions were *Carried by the seam*.

**What the seam is** (*code inspection* and *derived*; [table](arbitration-seam-rq.md#the-v1-key-at-the-seam)). In the interior, the key orders contests by placement direction. On a torus, claims that wrap across x = 0 or y = 0 compare in reverse. On the edge columns the interior's top claim loses (the major seam, a share 2/W of the lattice); on the edge rows the middle of the order swaps (the minor seam, about 2/H).

**What it implies** (*assessment*):
- The seam held `RCCCJD` down even on the wide strip (E2 0.76 under the key against 1 without it). The orientation effect was the difference between two seam penalties.
- Without the seam, 24 × 24 reached the 96 × 24 per-site level, above 64 × 64 under the key. The lattice-size effect of section 3 may be largely the seam's share falling with size. The agreed [seam-free-lattice-01](seam-free-lattice-rq.md) tests this.
- The risk was named before v1. The project's [update-semantics note](spatial-update-semantics.md) recorded that "a fixed site priority is reproducible but may introduce spatial bias".

**Methods lesson** (*assessment*). Deterministic replay favors a fixed tie-break. On a periodic lattice any order derived from coordinates has a discontinuity somewhere. Translation identity (a cyclically shifted world stays the shifted world) is a cheap test for it: under the key it failed within 32–145 ticks in all 48 validation runs; under the rank form it held for 4,096 ticks.

## 6. Which results might depend on the seam

| Result | Status |
| --- | --- |
| Stage 1 dependence results | Existence results on 64-site tori; not re-checked (*assessment*: unlikely to depend on it, since they are scored by per-individual forks) |
| Access C3 (P4) | Not re-checked. arbitration-seam-01 found activity statistics moved with the seam. Proposed re-check in [seam-free-arbitration-proposal](seam-free-arbitration-proposal.md) |
| Dead code nulls | Not re-checked |
| Lattice-size effect | Being tested by seam-free-lattice-01 |
| Strip shape effects | Orientation at 96 × 24 carried by the seam; other strips being tested by seam-free-lattice-01 |
| Fetch renewal fractions | Not re-checked. arbitration-seam-01 found renewal per start did not move with the seam |

## 7. Limits

- **Fixed genome length.** No growth of complexity is possible in v1.
- **One conserved resource.** Space only; no energy, upkeep or length cost.
- **One ancestor and one mutation operator.**
- **Tori under one arbitration rule**, whose seam is now known to matter.
- **Dependence is individual and environment-specific.** It is scored by forks of the focal's own access.
- **Execution versus bytes.** Whether dependence is on a provider's bytes or on its ongoing execution was not tested.

## 8. Relation to prior work

**To do.** Compare each result with the closest prior results in the [frontier note](frontier.md), [stagnation note](stagnation-and-measurement.md), [kernel notes](../tierra-stringmol-kernel-notes.md) and [habitat-shape search](habitat-shape-prior-work.md), one by one: Tierra parasites and hyper-parasites, Avida spatial structure, Stringmol, and the Bedau and MODES measurement literature. The first literature round chose the question; it did not compare results.

## 9. Replay package

Tiers and times from the [strategic review](strategic-review.md#w-write-up-of-the-direction-r6):
1. **Fixtures and assays:** `make -C kernel all test`, about 6 s on four cores.
2. **One world per study**, checked against its recorded end hash: about an hour on one worker.
3. **Full replay** of the population studies and fetch-renewal-01 with its shuffle: roughly 100 CPU-hours.

**To do.** List the world chosen for tier 2 from each study, with seed, command, revision and expected hash, and a script that checks them.

## 10. Open questions

- Does any size or shape effect remain without the seam? (seam-free-lattice-01)
- Does access C3 hold without the seam?
- Does `RCCCJD` need a preferred arbitration direction? (an isotropic rule against the rank form)
- Is dependence on a provider's bytes or its execution?
- Can a stable relationship between two distinct genotypes exist in six bytes?
- What would a kernel with variable genome length show? (deferred to a v2 question)

## Decisions for the user

1. **Target.** Repository report (recommended until seam-free-lattice-01 reports), preprint, or a venue.
2. **Timing.** Finish after seam-free-lattice-01, so sections 3, 5 and 6 can state the seam-free size result (recommended); or finish now with it marked pending.
3. **Scope of the methods result.** Keep it inside this report (recommended), or write it up separately as a short note on tie-break seams in synchronous lattices.
