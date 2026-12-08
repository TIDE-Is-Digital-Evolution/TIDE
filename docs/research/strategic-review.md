# Strategic review after stage 2

Written 2026-12-01 at commit `65c8421`, after stage 2 was closed. No experiment or simulation was run for this review.

How to read it:
- Each number restates a committed record linked beside it.
- Numbers marked *derived* are arithmetic done here on recorded counts or times.
- Statements marked *assessment* are judgments made here, not results.
- Statements marked *code inspection* come from reading the kernel or a study driver.
- **Every option, prediction and recommendation below is a proposal. None is agreed.**

## Why a review now

The [stage 2 decision report](relationship-renewal-decision.md) closed stage 2 of the [agreed direction](../roadmap.md#current-focus-in-the-reference-vm). Fetch renewal was observed and sometimes repeated, but is mostly kin composition. Copying renewal was not observed without a supplied partner. No population effect of renewal was tested.

The agreed direction says to "test predictions of persistence and failure before considering kernel expansion". Stage 3 is the place for that. Before any stage 3 compute, this review asks three questions:
1. What has the reference VM established, and what has it not?
2. What can the v1 rules still show, and what can they not show by construction?
3. Where should the next block of work go?

## 1. Where the programme stands

| Status | Result | Record |
| --- | --- | --- |
| **Established** | Descendants evolved heritable dependence on neighbor instruction fetch and, separately, on neighbor data reads. The dependent families were short-lived. | [Stage report](neighbor-dependence-results.md) |
| **Established** | Reads plus fetch raised Bedau's mean new activity over self-only access, and the result replicated on new seeds. | [Access-dynamics-01](../../kernel/runs/access-dynamics-01/README.md), [dead-code-01](../../kernel/runs/dead-code-01/README.md) |
| **Established** | Lattice size alone changed whether the fetch-requiring genotype `RCCCJD` was established: it passed the t = 1,024 filter in 4 of 32 worlds at 24 × 24 and 31 of 32 at 64 × 64. | [Lattice-size-01](../../kernel/runs/lattice-size-01/README.md) |
| **Established** | The fetch relationship of `RCCCJD` was renewed in 11–15% of starts. A lineage-shuffle null reproduced about 83% of that. | [Fetch-renewal-01](../../kernel/runs/fetch-renewal-01/README.md) |
| **Not observed** | Renewal of a copying relationship without a supplied partner (0 of 1,024 worlds; 0 of 29 worlds with a start). | [Natural-renewal-01](../../kernel/runs/natural-renewal-01/README.md), [natural-renewal-02](../../kernel/runs/natural-renewal-02/findings.md) |
| **Not observed** | A changed program that persists beyond its first carrier. In 4 of 1,024 worlds a changed path outlived its first carrier, and every later birth carried the original sequence again. | [Trait-lineage-01](../../kernel/runs/trait-lineage-01/README.md) |
| **Inconclusive** | Reads alone versus self-only; fetch added to reads; retained versus cleared dead code in either access arm. No MODES endpoint differed in any comparison. | [Access-dynamics-01](../../kernel/runs/access-dynamics-01/README.md), [dead-code-01](../../kernel/runs/dead-code-01/README.md) |
| **Not tested** | A population effect of renewal. No design held access fixed without letting labels act on physics. | [Decision report, section 3](relationship-renewal-decision.md#3-can-a-population-effect-be-attributed-to-renewal) |

Open questions recorded in [AGENTS.md](../../AGENTS.md#current-stage) that the records can still answer:
- Does lattice size act on `RCCCJD` through the number of sites or through the side length?
- Does an executor depend on its provider's bytes or on the provider's ongoing execution?
- Why did `RCCCJD` fare better when dead code was retained?

## 2. What the v1 rules can and cannot show

**Fixed genome length.**
- Substitution is the only mutation, and it replaces one byte with another. So every descendant of a six-byte founder has six bytes ([contract](../r0-kernel-contract.md), *code inspection*).
- Each byte is one of 12 instructions or the zero of a new reservation. At most 13⁶ = 4,826,809 genotypes exist ([access brief](access-dynamics-rq.md)).
- Lattice-size-01 seed 32001 alone had 54,970,677 `RCCCJD` births ([fetch-renewal brief](fetch-renewal-rq.md)). That is about 11 times the size of the whole genotype space (*derived*).
- The access brief already states the consequence: "The six-byte genome caps complexity, so the question compares dynamics and does not test open-ended growth."

**One conserved resource.** Space is the only conserved quantity, and CPU time slices are the only cost. Per-byte upkeep and length-based division costs are deferred. With every genome at six bytes, a length-based cost would have nothing to act on (*assessment*).

**What v1 can still show** (*assessment*):
- Comparisons of evolutionary dynamics between one-variable rule changes, as in the three population studies.
- Where an existing relationship persists and where it fails, under new spatial or demographic conditions. That is stage 3.
- Whether dependence is on bytes or on execution, given an agreed analysis-only override.

**What v1 cannot show** (*assessment*):
- Growth in genome length or in the number of informative sites. Open-ended growth of complexity is outside the v1 rules by construction.
- Population effects of renewal at fixed access, for the reasons in the decision report.

**Two-type relationships.** In fetch-renewal-01, 70–83% of providers were `RCCCJD` themselves, so both roles were mostly filled by one genotype. Whether six bytes leave room for a stable relationship between two distinct genotypes was not tested (*assessment*).

## 3. Options

### S3. Stage 3 strip-lattice prediction test

**What it answers.** Does `RCCCJD` establishment, and renewal of its fetch relationship, depend on the number of sites or on the side length? Lattice-size-01 changed both together; its README names a strip with the same number of sites as the way to separate them.

**What it needs** (*code inspection*):
- No kernel change. The lattice-size-01 driver takes `--size W H`, places the founder at (W/4, H/2), and measures correlation length up to min(W, H)/2.
- The fetch-renewal-01 observer replays a recorded world. Strip worlds would need it rerun.

**Candidate shapes.** 128 × 32 and 256 × 16, both with 4,096 sites like 64 × 64.
- Median correlation length ξ at 64 × 64 was 3 ([lattice-size-01](../../kernel/runs/lattice-size-01/README.md)). A short side of 16 is still more than five correlation lengths, so local neighborhoods should not be truncated (*assessment*).
- A strip also lengthens the torus. The largest shortest-path distance is 64 steps at 64 × 64, 80 at 128 × 32 and 136 at 256 × 16 (*derived*, 4-neighbor moves). A strip therefore changes the short side and the diameter together.

**Predictions to write down before the run** (*assessment*, candidates only):

| Account | `RCCCJD` establishment at t = 1,024 | Renewal at depth ≥ 1 |
| --- | --- | --- |
| Composition: enough carriers keep kin neighborhoods dense | Like 64 × 64 (31 of 32) in both strips | Like 64 × 64 (14.1% of starts, *derived* from 289 of 2,048) |
| Side length | 128 × 32 like 32 × 32 (12 of 32); 256 × 16 at or below 24 × 24 (4 of 32) | Lower in proportion |
| Diameter or mixing time | Lower than 64 × 64, lowest at 256 × 16 | Lower in proportion |

- The composition account is the one stage 2 left standing. A strip result like 64 × 64 would support it in a new condition; a result like the short side would count against it.
- Side length and diameter predict the same order, so a strip result below 64 × 64 would not separate them. A mixing manipulation would be needed next (*assessment*).
- Stage 3 asks about relationships, not genotype presence. The test should therefore include the renewal endpoints and the loss check, not only establishment.

**Cost** (*derived*, four workers, assuming a strip world costs the same as a 64 × 64 world):
- Population runs: 2,126–2,471 s per 64 × 64 world, so 32 worlds take about 5 hours per shape.
- Renewal replay: a 64 × 64 world took about 9 minutes in fetch-renewal-01, so about 1.2 hours per shape.
- Two shapes: about 13 hours. A lineage-shuffle replay would add about 3.5 hours if repeated.

**Risk** (*assessment*): low. Each account predicts a different count, and an intermediate result would be reported as inconclusive under rules written beforehand.

**Agreed brief.** The [strip-lattice brief](strip-lattice-rq.md), agreed on 2026-12-01, uses 48 × 12, 96 × 24 and 128 × 32 instead. Each of those strips has two measured reference squares, and 48 × 12 adds a condition where the account predicts failure.

### F. Frozen-provider fork

**What it answers.** Does an `RCCCJD` executor depend on its provider's bytes or on the provider's ongoing execution? If only bytes matter, the relationship reduces to relatives supplying material.

**What it needs.**
- A new analysis-only override in `World`, alongside the existing ones that replace bytes, clear residue, set access and set reclamation (*code inspection* of [`vm.hpp`](../../kernel/src/vm.hpp)).
- A rule agreed before implementation. It must say what a frozen provider does with its pending reservation, whether it still ages and dies, and whether its bytes stay readable and fetchable.

**Cost** (*assessment*): small compute, because it forks existing worlds at recorded starts. The work is in the rule, its tests and the fixtures.

**Risk** (*assessment*): the definition of "frozen" may change more than execution, for example by holding space a living provider would release.

### W. Write-up of the direction (R6)

**What it answers.** The [main line](../roadmap.md#main-line) R6 exit condition: "A third party can reproduce the reported results." A first-stage report exists. The three population studies, fetch-renewal-01 and the stage 2 verdicts have run records and an [evidence summary](relationship-renewal-evidence.md), but no R6 report.

**What it needs.**
- A tiered replay package (*assessment* of the tiers; times *derived* from the run records):
  - fixtures and assays, with `make -C kernel all test`: a clean build and all reference checks took 6 s on four cores for this review (*executed run*);
  - one world per study, checked against its recorded end hash: about an hour on one worker, mostly one 64 × 64 lattice-size world (2,126–2,471 s) and its renewal replay;
  - full replay of the population studies and fetch-renewal-01 with its shuffle: roughly 100 CPU-hours, or about a day with four workers.
- A comparison of results with the closest prior work in the [frontier note](frontier.md), [stagnation note](stagnation-and-measurement.md) and [kernel notes](../tierra-stringmol-kernel-notes.md). The first literature round chose the research question. It did not compare these results with prior results one by one (*assessment*).
- A limits section that states the six-byte cap.

**Cost** (*assessment*): mostly writing and checking. The full replay is the only large compute item.

**Risk** (*assessment*): low. Its value depends on the target, which the user has not chosen.

### K. Kernel expansion (v2)

**What it answers.** Questions about growth that v1 cannot address by construction.

**What it needs.**
- A length-changing rule. The [design options](../r0-design-options.md) list insertion and deletion during copy, and note that "with allocation before division, insertion overflows or deletion underfills the block, which needs rules". A program-set reservation length is the other candidate.
- A new contract, verification line and baseline runs. The v1 results would not carry over automatically.
- A research question of its own, decided before the kernel.

**Evidence to weigh** (source findings):
- [Standish 2003](stagnation-and-measurement.md#s1-size-growth-can-occur-without-measured-complexification): in one Tierra run, genome length rose from 80 to 526 with no increase in the reported complexity measures.
- [Standish 2004](stagnation-and-measurement.md#s2-parsimony-changes-outcomes-relaxing-it-is-not-a-demonstrated-cure): parsimony changes outcomes, and relaxing it is not a demonstrated cure.
- So allowing length to change is not by itself expected to produce growth in complexity (*assessment*).

**Cost** (*assessment*): the largest of the options. It also changes the agreed order, which places kernel expansion after stage 3.

**Risk** (*assessment*): high. A longer genome may grow without new function, as in S1.

### C. More v1 one-variable comparisons (R5)

Scheduling, placement and boundary have not been varied in the long-run population studies. In access-dynamics-01 and dead-code-01, no MODES endpoint differed, and lattice-size-01's clear differences concerned one genotype. Without a prediction to test, further variants are likely to add inconclusive comparisons (*assessment*).

### Not recommended now

- **A population-effect test that compares worlds of one size by renewal rate.** See the [decision report](relationship-renewal-decision.md#3-can-a-population-effect-be-attributed-to-renewal).
- **GPU backend (P2).** The roadmap places it after R5 or when runs are too slow. Lattice-size-01 took 35.5 CPU-hours in total ([cost](../../kernel/runs/lattice-size-01/README.md)), and every option above fits in about a day of four-worker compute, so compute is not the bottleneck (*assessment*).
- **Random-origin replicators and upper layers.** Both stay deferred under the agreed direction.

## 4. Recommendation

*Assessment, a proposal:*

1. **S3 first.** It is the next stage of the agreed direction, needs no kernel change, costs about 13 hours of four-worker compute, and can fail. It also answers the open question of sites versus side length.
   - Write a brief with the predictions above, the interpretation rules and the shapes, and agree it before any run.
   - Add F only if its rule is agreed. It answers a different open question and can run in the same stage.
2. **Then W.** Consolidate stages 1–3 and the population studies into one R6 report with the replay package. This records what v1 shows before any kernel change.
3. **Then decide K** with its own research question, informed by the write-up's limits section and by S1 and S2.

**Alternative.** If growth of complexity matters more than closing the current direction, go to W and then K, and skip S3. This leaves stage 3 untested and needs the agreed order changed.

## Decisions needed

**Status, 2026-12-01.** The user agreed to the [strip-lattice brief](strip-lattice-rq.md) as recommended, which settles decision 1 for its first step (S3 first) and decision 5. Decisions 2–4 remain open; the brief leaves the frozen-provider fork out of scope.

1. **Path.** S3, then W, then a decision on K (recommended), or another order.
2. **Agreed order.** Keep "test predictions before kernel expansion", or revise it.
3. **Write-up target.** A report in the repository, a preprint, or a venue with a deadline.
4. **Frozen-provider fork.** Include it in stage 3? If yes, its rule needs agreement before implementation.
5. **If S3:**
   - Shapes: 128 × 32 and 256 × 16, or others.
   - Seeds: the 32 lattice-size-01 seeds for a matched comparison with 64 × 64, or new seeds.
   - Whether to repeat the lineage-shuffle null on the strips.
