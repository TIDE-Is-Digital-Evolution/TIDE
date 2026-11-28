# Is the fetch relationship of RCCCJD renewed across turnover?

Yes, in a minority of starts. The relationship between a confirmed `RCCCJD` executor and the living neighbor it fetches from was renewed at least once within 1,296 ticks in 11–15% of sampled starts, by same-genotype material descendants of both partners, after both had died. Renewal at depth ≥ 1 (F1) and at depth ≥ 2 (F2) both **differed with lattice size** under the preregistered rules, with ρ = 0.25 and 0.27, positive in both seed blocks. The provider-continuity excess over a neighbor null (F3) was small and positive at every size, and its size trend was **inconclusive**.

The descriptive *renewal* and *kin provision* patterns met their criteria, and *generic provision* did not. Most providers were themselves `RCCCJD` (70% of confirmed sampled starts at 24 × 24, 83% at 64 × 64). A replacement provider descended from the original one in about 15% of eligible records, against about 11% expected from the executor's living neighbors. So the relationship persisted mostly as `RCCCJD` relatives fetching from one another. A specific provider lineage was followed only slightly more often than its local share would predict.

No loss start renewed. In the 148 starts nearest a global loss of `RCCCJD`, none was followed by a renewal.

All 128 worlds reached the stop level. Every world's census matched lattice-size-01's committed census, and every sampled start was confirmed by its fetch-denial fork.

[Frozen protocol](protocol.md) · [Research brief](../../../docs/research/fetch-renewal-rq.md) · [Generated analysis summary](results/analysis/summary.md)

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

## Interpretation and limits

- **Source of each claim.** The endpoints, outcomes and patterns come from executed runs under the frozen protocol. The provider-continuity breakdown is a post hoc description of the same output.
- **What renewal means here.** A renewal is defined by material descent and by instruction fetch from a living neighbor. Whether the executor depends on the provider's bytes or on its ongoing execution is out of scope by agreement.
- **Comparison with earlier zeros.** [Natural-renewal-01](../natural-renewal-01/README.md) and [natural-renewal-02](../natural-renewal-02/findings.md) found no renewal of a copying relationship in fresh 16 × 4 worlds. This study uses a different relationship (fetch, not copying), a different definition, and established populations of an evolved genotype. The difference in result does not isolate any one of these.
- **Kin structure.** Because most providers were `RCCCJD` relatives, renewal here largely reflects a same-genotype neighborhood fetching from itself. The neighbor null corrects only for local lineage share, not for clustering at larger scales.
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

## Run record

- **Validation**, 2026-11-28, 11:49–12:04 UTC: 86 of 86 checks passed. [Checks](results/validation/checks.tsv)
- **Primary**, 2026-11-28, 12:04–14:22 UTC, four workers. The first call stopped at its deadline after batch 13 (104 worlds); a second call ran batches 14–16. Every batch was committed and pushed as it finished. A 64 × 64 world took about 9 minutes and a 24 × 24 world about 1.
- **Restart.** On resuming, the driver re-committed batches 1–13 because its uncommitted check saw the edited progress log. Those 13 commits change only `progress.log`; no world output was rerun or rewritten.
- **Analysis**, 2026-11-28: `analyze.py primary`, 100,000 permutations and 10,000 bootstrap resamples, 10 s.
