# Is the fetch relationship of RCCCJD renewed across turnover?

Yes, in a minority of starts. The relationship between a confirmed `RCCCJD` executor and the living neighbor it fetches from was renewed at least once within 1,296 ticks in 11–15% of sampled starts, by same-genotype material descendants of both partners, after both had died. Renewal at depth ≥ 1 (F1) and at depth ≥ 2 (F2) both **differed with lattice size** under the preregistered rules, with ρ = 0.25 and 0.27, positive in both seed blocks. The provider-continuity excess over a neighbor null (F3) was small and positive at every size, and its size trend was **inconclusive**.

The descriptive *renewal* and *kin provision* patterns met their criteria, and *generic provision* did not. Most providers were themselves `RCCCJD` (70% of confirmed sampled starts at 24 × 24, 83% at 64 × 64). A replacement provider descended from the original one in about 15% of eligible records, against about 11% expected from the executor's living neighbors. So the relationship persisted mostly as `RCCCJD` relatives fetching from one another. A specific provider lineage was followed only slightly more often than its local share would predict.

A [lineage-shuffle control](#lineage-shuffle-control-addendum) was added afterwards. It redrew each later provider among the executor's living same-genotype neighbors. Under its preregistered rules, renewal at depth ≥ 1 and at depth ≥ 2 both **exceeded this null**, by 0.022 and 0.012. The excess is small: the null alone reproduced about 83% of the observed F1 and 66% of F2.

No loss start renewed. In the 148 starts nearest a global loss of `RCCCJD`, none was followed by a renewal.

All 128 worlds reached the stop level. Every world's census matched lattice-size-01's committed census, and every sampled start was confirmed by its fetch-denial fork.

[Frozen protocol](protocol.md) · [Research brief](../../../docs/research/fetch-renewal-rq.md) · [Generated analysis summary](results/analysis/summary.md) · [Lineage-shuffle protocol](protocol-shuffle.md)

## Material

The worlds are lattice-size-01's read_fetch-retain cell at 24, 32, 48 and 64, seeds 32001–32032, replayed to one tail past Ḡ = 16,384 with the kernel unchanged. Starts are fetch-dependent births (FDBs): births by an `RCCCJD` executor whose gestation fetched instructions from a living neighbor, the provider. Each world samples up to 64 starts from the window Ḡ ∈ [4,096, 12,288). A start counts only if its executor is confirmed: it reproduces in an ordinary fork and not in a fork with fetch denied at its site.

A start is **renewed** when a later FDB, within 1,296 ticks, has a new executor descending from the original executor and a new provider descending from the original provider, all along same-genotype material links. The new fetch must come after both originals died, and one of the new pair must be the original child or its descendant. **Depth** counts successive renewals through confirmed executors, capped at 4. The protocol gives the full definitions.

## Primary endpoints under the preregistered rules

[Tests](results/analysis/tests.tsv) · [Per size](results/analysis/sizes.tsv) · [Per world](results/analysis/worlds.tsv)

| Endpoint | 24 × 24 | 32 × 32 | 48 × 48 | 64 × 64 | ρ (A / B) | Holm p | Outcome |
| --- | --- | --- | --- | --- | --- | ---: | --- |
| F1, renewed at depth ≥ 1 | 0.108 (0.078–0.141) | 0.119 (0.100–0.136) | 0.146 (0.133–0.160) | 0.141 (0.129–0.154) | 0.25 (0.24 / 0.25) | 0.012 | **differs** |
| F2, renewed at depth ≥ 2 | 0.029 | 0.030 | 0.040 | 0.042 | 0.27 (0.30 / 0.25) | 0.0086 | **differs** |
| F3, provider-continuity excess | 0.042 (0.032–0.053) | 0.041 (0.031–0.051) | 0.050 (0.043–0.057) | 0.046 (0.038–0.055) | 0.07 (0.01 / 0.13) | 0.47 | inconclusive |

How to read the table:

- Cells are means over worlds where the endpoint is defined. F1 and F3 have 95% bootstrap intervals over worlds.
- F1 and F2 are defined in 25, 29, 32 and 32 worlds; F3 in 23, 28, 32 and 32. The 7 worlds at 24 × 24 and 3 at 32 × 32 without a start had no FDB in the window. The size trend is therefore conditional on `RCCCJD` being present.
- An endpoint differs when its Holm p is below 0.05 and ρ has the same nonzero sign in seed blocks A (32001–32016), B (32017–32032) and overall.
- Equivalence of 64 × 64 and 24 × 24 needed the 90% bootstrap interval of the difference within ±0.5 pooled SD. For F3 the interval was −0.007 to +0.016 against a margin of ±0.012, so it was not equivalent either.
- No world went extinct before the stop level, so the 10% extinction rule did not apply.

Most of F1's rise came between 24 × 24 and 48 × 48. The 48 × 48 and 64 × 64 means are close.

## Counts

| | 24 × 24 | 32 × 32 | 48 × 48 | 64 × 64 |
| --- | ---: | ---: | ---: | ---: |
| Worlds with a start | 25 | 29 | 32 | 32 |
| Confirmed sampled starts | 1,222 | 1,663 | 2,048 | 2,048 |
| Renewed at depth ≥ 1 | 158 | 214 | 299 | 289 |
| Renewed at depth ≥ 2 | 41 | 55 | 82 | 85 |
| Reached the depth cap of 4 | 3 | 4 | 8 | 14 |
| Window FDB records | 279,843 | 1,378,296 | 17,100,174 | 71,628,150 |

No sampled start was unconfirmed and none was truncated by the end of pass 1.

## Outcome patterns (descriptive)

Each label is used only if its preregistered criterion holds. No claim is attached to a label. [Patterns](results/analysis/patterns.tsv)

| Pattern | Criterion | Observed | Holds |
| --- | --- | --- | --- |
| Renewal | Mean F1 at 64 > 0, F3 interval at 64 above 0, and F1 differs with ρ > 0 | F1 0.141; F3 0.038–0.055; F1 differs, ρ 0.25 | yes |
| Generic provision | Mean handoff share at 64 > 0.5 and F3 interval at 64 containing 0 | Handoff share 0.67; F3 interval above 0 | no |
| Kin provision | Mean F4 at 64 > 0.5 | 0.69 | yes |

A handoff is an executor-only continuation: a descendant of the original executor fetching, after both deaths, from a provider that does not descend from the original one. Handoffs were common, in 59–68% of starts at each size, and more common than renewal. Generic provision fails only because the provider-continuity excess was above zero.

F4 is the share of window FDB records in which executor and provider are `RCCCJD` relatives with a recent shared ancestor. It was 0.55, 0.66, 0.69 and 0.69 from 24 × 24 to 64 × 64.

## Provider continuity in more detail (post hoc, descriptive)

This breakdown was computed after the analysis and was not preregistered. Each confirmed start with F3 records contributes its mean observed term (the provider descends from the original provider) and mean null term (the share of the executor's living neighbors that do).

| | 24 × 24 | 32 × 32 | 48 × 48 | 64 × 64 |
| --- | ---: | ---: | ---: | ---: |
| Observed share | 0.149 | 0.143 | 0.163 | 0.154 |
| Neighbor null | 0.100 | 0.101 | 0.113 | 0.108 |
| Median F3 records per start | 8 | 8 | 9 | 10 |
| Providers that were `RCCCJD` | 70% | 72% | 80% | 83% |

Replacement providers came from the original provider's lineage about 1.4 times as often as from the neighborhood at large. Most replacement providers still came from other lineages.

## Stage 3 loss check (descriptive)

For each filter-free global loss of `RCCCJD`, the loss start is the last FDB before the last carrier died. [Losses](results/analysis/losses.tsv)

| | 24 × 24 | 32 × 32 | 48 × 48 | 64 × 64 |
| --- | ---: | ---: | ---: | ---: |
| Loss starts | 41 | 55 | 49 | 3 |
| Renewed | 0 | 0 | 0 | 0 |
| Executor lineage outlived provider lineage | 17 | 24 | 28 | 1 |

At every size the relationship nearest a loss ended without renewal. Neither lineage consistently outlived the other.

## Lineage-shuffle control (addendum)

The [addendum protocol](protocol-shuffle.md) was designed after the results above were known, and frozen before any primary world ran under it.

How the null works:

- For every later FDB record, the provider is redrawn uniformly among the executor's living neighbors at the first fetch that share the observed provider's genotype.
- This is done 100 times per world.
- The starts, executors, timing, layout and number of candidates are kept.
- N1 and N2 are the observed F1 and F2 minus their means over the shuffled replicates.

[Summary](results/shuffle/analysis/summary.md) · [Tests](results/shuffle/analysis/tests.tsv) · [Per size](results/shuffle/analysis/sizes.tsv) · [Per world](results/shuffle/analysis/worlds.tsv)

| Endpoint | Observed | Null | Excess (90% interval) | Margin | Holm p | Block A / B | Outcome |
| --- | ---: | ---: | --- | ---: | ---: | --- | --- |
| N1, renewed at depth ≥ 1 | 0.130 | 0.108 | 0.022 (0.020–0.025) | ±0.02 | 2 × 10⁻⁵ | 0.022 / 0.022 | **exceeds null** |
| N2, renewed at depth ≥ 2 | 0.036 | 0.024 | 0.012 (0.010–0.014) | ±0.01 | 2 × 10⁻⁵ | 0.012 / 0.013 | **exceeds null** |

How to read the table:

- Values are means over the 118 worlds with a confirmed sampled start.
- No sign flip reached the observed mean in either test. The raw p of 1 × 10⁻⁵ is the smallest that 100,000 flips can give.
- Within margin required the whole 90% interval inside the margin. Both intervals reached above it, so the outcome was decided by the excess rule.

**Preregistered reading.** Renewal at depth 1 exceeds what local same-genotype lineage composition predicts: provider lineages are followed.

**Size of the effect.** The excess is small. N1's mean, 0.022, is about the size of the margin that was set in advance as a negligible excess. Most renewal is what a neighborhood of `RCCCJD` relatives fetching from one another produces without regard to lineage.

| | 24 × 24 | 32 × 32 | 48 × 48 | 64 × 64 |
| --- | ---: | ---: | ---: | ---: |
| Worlds with a start | 25 | 29 | 32 | 32 |
| F1 observed / null | 0.108 / 0.091 | 0.119 / 0.101 | 0.146 / 0.123 | 0.141 / 0.112 |
| N1 (95% interval) | 0.017 (0.011–0.024) | 0.017 (0.012–0.023) | 0.023 (0.017–0.030) | 0.029 (0.024–0.034) |
| F2 observed / null | 0.029 / 0.019 | 0.030 / 0.022 | 0.040 / 0.024 | 0.042 / 0.028 |
| N2 | 0.010 | 0.008 | 0.016 | 0.014 |
| Single-choice share of window records | 0.46 | 0.45 | 0.30 | 0.25 |
| Mean choice-set size | 1.75 | 1.78 | 2.05 | 2.14 |
| Renewed starts: share of replicates renewing them | 0.80 | 0.80 | 0.78 | 0.74 |
| Unrenewed starts: share of replicates renewing them | 0.005 | 0.008 | 0.011 | 0.009 |

Descriptive results:

- **Size.** Spearman ρ with L was 0.29 for N1 (permutation p 0.0015) and 0.18 for N2 (p 0.057). These carry no claim.
  - The single-choice share fell from 0.46 to 0.25 as size rose, so the null had more room to depart from the observation in larger worlds.
  - The rise of N1 with size cannot be separated from that.
- **What decided renewal.** Every renewed start was also renewed in at least one shuffled replicate, and on average in three quarters or more of them. Unrenewed starts were renewed in about 1% of replicates.
  - Whether a start renewed therefore depended mostly on what the null keeps: the executor lineage, the timing and layout of fetches, and the number of same-genotype candidates.

Post hoc, descriptive. These were computed after the analysis and were not preregistered.

- **Per-world sign.** N1 was positive in 99 of 118 worlds, zero in 13 (all at 24 × 24 and 32 × 32) and negative in 6.
- **Per-world departure.** Within a single world, the excess usually lay inside the null's spread.
  - The median number of the 100 replicates with F1 at or above the observed value was 27, 25, 20 and 14.5, from 24 × 24 to 64 × 64.
  - In 24 of 118 worlds, five or fewer replicates reached it.
  - The pooled test therefore detects a small shift that is consistent across worlds, not large departures in a few.

Limits of the control:

- **Composition is held fixed.** The null conditions on the local same-genotype composition. That composition is itself partly produced by lineages persisting near one another. Whatever lineage persistence does by shaping the neighborhood is therefore credited to composition, and N1 measures only which candidate was chosen as provider.
- **Single choices.** A record with one same-genotype candidate cannot be redrawn. The control tests lineage choice only where a choice existed.
- **Out of scope.** Like the study, the control does not address whether dependence is on the provider's bytes or on its execution. It tests no population-level effect.

## Interpretation and limits

- **Source of each claim.** These come from executed runs under the frozen protocols:
  - the endpoints, outcomes and patterns;
  - the lineage-shuffle outcomes.

  The provider-continuity breakdown and the lines marked post hoc in the addendum are post hoc descriptions of the same output.
- **What renewal means here.** A renewal is defined by material descent and by instruction fetch from a living neighbor. Whether the executor depends on the provider's bytes or on its ongoing execution is out of scope by agreement.
- **Comparison with earlier zeros.** [Natural-renewal-01](../natural-renewal-01/README.md) and [natural-renewal-02](../natural-renewal-02/findings.md) found no renewal of a copying relationship in fresh 16 × 4 worlds. This study uses a different relationship (fetch, not copying), a different definition, and established populations of an evolved genotype. The difference in result does not isolate any one of these.
- **Kin structure.** Because most providers were `RCCCJD` relatives, renewal here largely reflects a same-genotype neighborhood fetching from itself. The neighbor null corrects only for local lineage share, not for clustering at larger scales. The lineage-shuffle control keeps local same-genotype composition fixed. Against it, renewal was above the null, but by a small margin.
- **Size.** F1 and F2 rose with size among worlds where `RCCCJD` was present in the window. The study does not separate the number of sites from the side length.
- **Disclosures.** As recorded in the protocol, two validation worlds were scored during development, and the pattern thresholds were written after seeing them. No study seed ran before the code was frozen.

## Replay

```sh
make -C kernel/runs/fetch-renewal-01
kernel/build/fetch-renewal/study --fixtures
python3 kernel/runs/fetch-renewal-01/run.py validate
python3 kernel/runs/fetch-renewal-01/run.py primary --deadline 6900
python3 kernel/runs/fetch-renewal-01/analyze.py primary
```

The frozen files and their digests are in [revision.sha256](revision.sha256); the kernel sources `vm.cpp` and `vm.hpp` are unchanged from lattice-size-01. Each world's `log.txt` records its command, the git revision it ran at, its stop-tick hash and its census check. One world is `study --size L L --grid 256 4096 12288 16384 --seed S --out DIR`.

The lineage-shuffle control replays with:

```sh
python3 kernel/runs/fetch-renewal-01/shuffle.py validate
python3 kernel/runs/fetch-renewal-01/shuffle.py primary --deadline 6900
python3 kernel/runs/fetch-renewal-01/analyze_shuffle.py primary
```

Its frozen files are in [revision-shuffle.sha256](revision-shuffle.sha256). One world is `shuffle --size L L --grid 256 4096 12288 16384 --seed S --reps 100 --out DIR`. The program reruns the study, checks its tables against the committed ones and then runs the null.

## Run record

- **Validation**, 2026-11-28, 11:49–12:04 UTC: 86 of 86 checks passed. [Checks](results/validation/checks.tsv)
- **Primary**, 2026-11-28, 12:04–14:22 UTC, four workers. The first call stopped at its deadline after batch 13 (104 worlds); a second call ran batches 14–16. Every batch was committed and pushed as it finished. A 64 × 64 world took about 9 minutes and a 24 × 24 world about 1.
- **Restart.** On resuming, the driver re-committed batches 1–13 because its uncommitted check saw the edited progress log. Those 13 commits change only `progress.log`; no world output was rerun or rewritten.
- **Analysis**, 2026-11-28: `analyze.py primary`, 100,000 permutations and 10,000 bootstrap resamples, 10 s.
- **Lineage-shuffle validation**, 2026-11-30, 10:31–10:38 UTC: 20 of 20 checks passed. [Checks](results/shuffle/validation/checks.tsv)
- **Lineage-shuffle primary**, 2026-11-30, 10:38–14:07 UTC, four workers.
  - The first call stopped at its deadline after batch 8 (64 worlds), and a second call ran batches 9–16.
  - The runner committed and pushed each batch as it finished. The progress log was also committed by hand between batches.
  - In every world, the rerun study tables equaled the committed ones and the identity replicate reproduced the study's depths.
  - Mean time per world was 74, 135, 351 and 757 s from 24 × 24 to 64 × 64. Of that, the null alone took 16, 32, 98 and 237 s.
- **Lineage-shuffle analysis**, 2026-11-30: `analyze_shuffle.py primary`, 100,000 sign flips and 10,000 bootstrap resamples, 8 s.
