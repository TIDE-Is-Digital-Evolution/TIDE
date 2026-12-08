# Stage 2 decision: is renewal sustained, and does it change population dynamics?

Written 2026-12-01 at commit `453145c`. No experiment or simulation was run for this report.

How to read it:
- Each number restates a committed record linked beside it.
- Numbers marked *derived* are arithmetic done here on recorded counts.
- Statements marked *assessment* are judgments made here, not results.
- **Agreed 2026-12-01.** The user agreed to close stage 2 with these verdicts and to hold the [strategic review](strategic-review.md) next. The other options under [decision needed](#decision-needed) remain proposals.

## The gate

Stage 2 of the [roadmap](../roadmap.md#current-focus-in-the-reference-vm) is to trace renewal and then test its population consequences. It separates three kinds of continuity: type recurrence, lineage continuity and relationship renewal.

Its decision gate asks for a report on two points:
1. Is renewal sustained?
2. Can any population effect be attributed to it?

For each point, the report must say whether nothing was observed or the evidence is inconclusive.

## Verdicts

| Point | Verdict | Basis |
| --- | --- | --- |
| 1. Copying relationship, untreated | **Not observed** | 0 of 1,024 worlds. In a fixed follow-up, 0 of 29 worlds with a start (one-sided 95% upper bound 9.8%). |
| 1. Copying relationship, with a supplied partner | **Observed once, not sustained** | One renewal at depth one in seed 20349. The pedigree then ended. |
| 1. Fetch relationship of `RCCCJD` in established populations | **Observed, sometimes repeated, mostly explained by kin composition** | 13.8% of 6,981 starts renewed at least once and 3.8% at least twice (*derived*). A lineage-shuffle null reproduced about 83% and 66% of those fractions. |
| 2. Population effect attributable to renewal | **Inconclusive: not tested** | No design considered here can test it under the current rules ([section 3](#3-can-a-population-effect-be-attributed-to-renewal)). |

In summary: in this VM, a relationship was renewed across turnover only where a fetch-requiring genotype was common. Most of that renewal is relatives fetching from relatives. Nothing yet links it to population-level dynamics.

## 1. Three kinds of continuity

| Kind | What the records show |
| --- | --- |
| **Type recurrence** | Identical genomes reappeared after the tracked families had died out ([persistence-01](../../kernel/runs/persistence-01/README.md)). `RCCCJD` arose repeatedly: from 0.014 origins per generation at 24 × 24 to 0.837 at 64 × 64 ([lattice-size-01](../../kernel/runs/lattice-size-01/README.md)). |
| **Lineage continuity** | Lattice-size-01 seed 32001 had 54,970,677 `RCCCJD` births and 84,600 origins, so descent carries most of its presence, not repeated origin ([fetch-renewal brief](fetch-renewal-rq.md)). Changed read-dependent behavior outlived its first carrier in 4 of 1,024 worlds, and every later birth carried the original sequence again ([trait-lineage-01](../../kernel/runs/trait-lineage-01/README.md)). |
| **Relationship renewal** | Copying: none untreated, one with a supplied partner. Fetch: 11–15% of starts at each size. Details below. |

## 2. Is renewal sustained?

### Copying relationships

- **[Natural-renewal-01](../../kernel/runs/natural-renewal-01/README.md).** 0 of 1,024 untreated worlds had a renewal. Seven worlds had a confirmed starting copy.
- **[Natural-renewal-02](../../kernel/runs/natural-renewal-02/findings.md).** There were 31 starts in 29 of 5,300 new worlds, and none of the 29 worlds had a renewal. The one-sided exact 95% upper bound is 9.81% per world with a start.
  - A post hoc [eligibility audit](../../kernel/runs/natural-renewal-02/eligibility-audit/README.md) found that starter lineages mostly ended by copying another program without error.
- **[Partner-placement-01](../../kernel/runs/partner-placement-01/README.md).** In seed 20349, with a supplied partner, descendants filled both roles after both originals died. That is depth one. The pedigree then ended.

**Reading:** renewal of a copying relationship was not observed without a supplied partner. The zero is backed by an upper bound on incidence. With so few starts, though, it says little about how often a start would renew.

### Fetch relationships of `RCCCJD`

From [fetch-renewal-01](../../kernel/runs/fetch-renewal-01/README.md):

| | 24 × 24 | 32 × 32 | 48 × 48 | 64 × 64 | All (*derived*) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Confirmed sampled starts | 1,222 | 1,663 | 2,048 | 2,048 | 6,981 |
| Renewed at depth ≥ 1 | 158 | 214 | 299 | 289 | 960 (13.8%) |
| Renewed at depth ≥ 2 | 41 | 55 | 82 | 85 | 263 (3.8%) |
| Reached the depth cap of 4 | 3 | 4 | 8 | 14 | 29 (0.4%) |
| Providers that were `RCCCJD` | 70% | 72% | 80% | 83% | |
| Null F1 / observed F1 (*derived*) | 0.84 | 0.85 | 0.84 | 0.79 | 0.83 |

- **Repeated, within a horizon.**
  - Two successive renewals within 1,296 ticks (16 lifetimes) occurred in 3.8% of starts, and four in 0.4%.
  - The depth cap and the horizon cut chains short, so these say how far chains reached, not how long they typically last.
- **Mostly kin composition.**
  - In the study:
    - Most providers were `RCCCJD`. The kin-provision share F4 was 0.55–0.69.
    - Executor-only handoffs to unrelated providers occurred in 59–68% of starts, more often than renewal.
  - In the [lineage-shuffle control](../../kernel/runs/fetch-renewal-01/README.md#lineage-shuffle-control-addendum):
    - Each later provider was redrawn among the executor's living same-genotype neighbors.
    - This null reproduced about 83% of the depth ≥ 1 fraction and 66% of the depth ≥ 2 fraction.
    - Every renewed start was also renewed in at least one shuffled replicate, and on average in about three quarters of them.
- **A small lineage-specific part.**
  - Under the control's preregistered rules, renewal exceeded the null by 0.022 at depth ≥ 1 (90% interval 0.020–0.025) and by 0.012 at depth ≥ 2. Both were consistent across seed blocks.
  - That excess is about 17% of the depth ≥ 1 fraction and 34% of the depth ≥ 2 fraction (*derived*). Repeated renewal is therefore relatively more lineage-specific than single renewal.
- **Size.**
  - Renewal at both depths rose with lattice size (Holm p 0.012 and 0.0086).
  - The lineage-specific excess also rose with size (ρ = 0.29, descriptive). Over the same range, the share of records with a single same-genotype candidate fell from 0.46 to 0.25, so the null had more room to depart from the observation in larger worlds.
- **Losses.** None of the 148 starts nearest a global loss of `RCCCJD` was renewed. The executor's lineage outlived the provider's in 70 of them (*derived*), so neither role consistently failed first.
- **One genotype in both roles.** Most providers were `RCCCJD` relatives, so both roles were mostly filled from one family. The [brief](fetch-renewal-rq.md) calls this kin provision, "not a two-type relationship".
- **Not tested: bytes or execution.** A provider is living by definition. Whether the executor depends on the provider's ongoing execution or only on its bytes was out of scope. If only the bytes matter, the relationship reduces to relatives supplying material.

**Reading:** renewal of the fetch relationship was observed and was sometimes repeated, in a small minority of starts. Most of it is a product of kin composition, with a small lineage-specific excess. Both roles were mostly filled by one genotype.

## 3. Can a population effect be attributed to renewal?

The roadmap asks for a comparison of evolutionary dynamics in which renewal differs and access permissions are held fixed.

No existing comparison does this:
- **[Access-dynamics-01](../../kernel/runs/access-dynamics-01/README.md) and [dead-code-01](../../kernel/runs/dead-code-01/README.md)** changed access or reclamation. Any difference in renewal is confounded with that change.
- **[Lattice-size-01](../../kernel/runs/lattice-size-01/README.md)** changed the lattice size. `RCCCJD`'s share of the living rose from 0.008 to 0.309 from 24 × 24 to 64 × 64, and renewal rose with it. Size changes density, population size and every population endpoint at once.

Candidate designs (*assessment*):

| Design | What it would change | Problem |
| --- | --- | --- |
| Deny fetch between descendants of an original pair | Renewal only | Lineage labels would act on physics, which the decided rule forbids |
| Deny fetch by provider genotype, for example `RCCCJD` from `RCCCJD` | Kin provision | A classification would act on physics. It also changes access for that genotype, so access is no longer held fixed |
| Change spatial mixing or geometry | Kin clustering, and through it renewal | It also changes density, encounters and everything spatial, so an effect cannot be attributed to renewal |
| Compare worlds of one size by their renewal rate | Nothing (observational) | Confounded with `RCCCJD` density, with only 32 worlds per size |

Expected size (*assessment*): the lineage-specific part of renewal is about 2 percentage points of starts. Even a clean manipulation of it should have small population consequences next to the kin composition that produces the rest.

**Reading:** no population effect can be attributed to renewal, because none was tested. This is inconclusive, not evidence of no effect. No design considered here varies renewal at fixed access without either letting labels act on physics or changing more than one mechanism.

## 4. What this leaves for stage 3

Stage 3 asks whether an explanation predicts both where relationships persist and where they fail, under new conditions.

- **Consistent, but not a test.** The descriptive loss check in fetch-renewal-01 fits a composition account:
  - where `RCCCJD` was rare, the relationship nearest each loss ended without renewal;
  - where it was common, renewal recurred.

  That check used existing worlds, not new conditions.
- **The account as it stands** (*assessment*): `RCCCJD` persists where there are enough carriers to keep kin neighborhoods dense. Renewal follows from those neighborhoods, with a small lineage-specific excess.
- **What the account does not yet predict** (*assessment*): whether a strip lattice with the same number of sites as 64 × 64 but a shorter side behaves like 64 × 64 or like its short side. A stage 3 test needs that prediction written down before the run.
- **What a frozen-provider fork needs.** It would need a new analysis-only override in `World`, and so a rule agreed before implementation. The existing overrides replace bytes, clear residue and set access (code inspection of [`vm.hpp`](../../kernel/src/vm.hpp)).

## Decision needed

Options 1 and 2 were agreed on 2026-12-01. The choices inside the review remain proposals.

1. **Close stage 2 with the verdicts above** (recommended).
   - Point 1: renewal observed for the fetch relationship, sometimes repeated, mostly kin composition; not observed for copying without a supplied partner.
   - Point 2: inconclusive, not tested, for the reasons in section 3.
2. **Then hold the strategic review** before committing compute to stage 3. The options are:
   - **Write-up (R6).** Consolidate stages 1 and 2 into a replay package and report. The six-byte genome limits the series to dynamics, not open-ended growth, and a write-up would say so.
   - **Stage 3 strip lattice.**
     - Use the same number of sites as 48 × 48 or 64 × 64, with a shorter side, and leave the kernel unchanged.
     - It needs predictions written first.
     - Estimate: about five hours with four workers per strip shape, scaled from lattice-size-01's 2,126 s per 64 × 64 world.
   - **Frozen-provider fork.** It answers the open question of bytes versus execution. It needs an agreed analysis-only override.
   - **Kernel expansion.** Longer genomes or a richer instruction set. The roadmap defers this.
3. **Not recommended:** a population-effect test that compares worlds of one size by their renewal rate, for the reasons in section 3.

The strip lattice and the frozen-provider fork are each worth running only if the review picks a direction they serve.
