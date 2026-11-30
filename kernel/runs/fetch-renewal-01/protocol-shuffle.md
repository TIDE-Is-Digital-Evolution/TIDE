# fetch-renewal-01 addendum: lineage-shuffle control

This addendum asks whether the renewal counted in [fetch-renewal-01](README.md) exceeds what the local lineage composition around each executor would produce by itself. Most providers were `RCCCJD` relatives, so a neighborhood of relatives fetching from one another could meet the renewal definition without any provider lineage being followed.

The user asked on 2026-11-30 for this control to run before the stage 2 decision report. The details below were settled in implementation and frozen in [revision-shuffle.sha256](revision-shuffle.sha256) before any primary world ran under it. The main protocol, its endpoints and its outcomes are unchanged. This control adds endpoints; it does not revise F1–F3.

## Question

For a confirmed sampled start, is the observed renewal more frequent than it would be if, at every later fetch-dependent birth, the provider had been any same-genotype living neighbor of the executor, chosen without regard to lineage?

## Null model

- **Records redrawn.** Every FDB record keeps its executor, child, tick and first-fetch tick. Its provider is redrawn uniformly from its **choice set**: the executor's living neighbors at that first fetch whose genotype equals the observed provider's. The observed provider is always in the set, and the program checks this.
- **Records kept.** Start records keep their observed providers, so every replicate scores the same starts. A record with a single choice keeps its provider.
- **Replicates.** 100 shuffled replicates per world. Draws are independent across records and replicates. They are seeded from `mix(mix(seed) ^ 0x4c494e5348554646)` and the replicate and record indices.
- **Scoring.** Each replicate scores depth exactly as the study does, with conditions 1–5, the 1,296-tick horizon, the depth cap of 4, and confirmed executors only. Executors reached in any replicate are confirmed by the study's fork rule in one further bare replay, whose stop-tick hash must equal the study's.
- **Identity.** Replicate 0 draws the observed providers and must reproduce the study's depth for every start, or the world fails.

What the null preserves:
- the timing and spatial layout of every fetch;
- the executor lineages;
- the genotype of each provider;
- the number of same-genotype candidates next to each executor.

What it breaks: only *which lineage* the provider belongs to.

What it cannot do: change a record with one choice. The share of such records is reported as `single_choice`. A high share limits how far the null can depart from the observation.

## Endpoints

Each world with a confirmed sampled start is one unit.

| Endpoint | Per world |
| --- | --- |
| **N1** | F1 minus the mean F1 over the 100 shuffled replicates |
| **N2** | F2 minus the mean F2 over the replicates |
| Descriptive | Null F1 and F2; the per-start fraction of replicates renewed, for renewed and unrenewed starts; the single-choice share and mean choice-set size over window records; Spearman ρ of N1 and N2 with L |

## Tests

1. **Excess.** For N1 and N2, a two-sided sign-flip permutation test of the mean over all worlds, pooled across sizes.
   - 100,000 flips; p = (count + 1)/(100,000 + 1).
   - The generator seed is 20261130 plus the endpoint index.
   - Holm correction over the two tests.
2. **Within margin.** The 90% percentile bootstrap interval of the pooled mean lies within ±0.02 for N1 and ±0.01 for N2.
   - The bootstrap resamples worlds within size, 10,000 times.
   - The margins are about one seventh and one quarter of the study's observed mean F1 and F2.
3. **Outcome.**
   - **Within margin** if test 2 holds. The excess over local composition, if any, is smaller than the margin.
   - Otherwise **exceeds null** if the Holm p is below 0.05 and the mean has the same positive sign in block A, block B and overall.
   - **Below null** in the same case with a negative sign.
   - Otherwise **inconclusive**.
4. **Size.** Spearman ρ of N1 and N2 with L is descriptive and carries no claim.

## Reading for the stage 2 report

- **N1 exceeds null.** Renewal at depth 1 exceeds what local same-genotype lineage composition predicts: provider lineages are followed.
- **N1 within margin.** Renewal at depth 1 is accounted for by local lineage composition within the margin. The study's renewals are then better described as relatives fetching from relatives than as a provider lineage being followed.
- **N1 inconclusive.** Neither reading is supported.

## Validation

`shuffle.py validate` records `results/shuffle/validation/checks.tsv`.

1. **Fixtures** (`shuffle --fixtures`). These run the study's fixtures and three null fixtures:
   - With two same-genotype choices, a replicate renews exactly when it draws the original provider's child, and both draws occur.
   - A different-genotype neighbor is never drawn.
   - An observed unrelated provider can be redrawn to the original provider's child, so the null can exceed the observation.
2. **World checks.** For each of the 16 validation worlds, every study table equals the committed validation table, excluding the two timing columns of `world.tsv`, and the identity replicate holds.
3. **Reverse traversal at -O0.** At 24 × 24 and 32 × 32, seed 29941, the null tables equal the -O2 forward run, excluding the timing column.
4. **Analysis.** `analyze_shuffle.py test` runs end to end. This is a code test, and its outputs are not interpreted.

During the primary set, every rerun study table must equal the committed primary table of that world, excluding the timing columns. After that check, only the null tables and `log.txt` are kept.

## Implementation

- **The study is not edited.** `shuffle.cpp` includes the frozen `study.cpp` with its `main` renamed, and is compiled with `-Wno-return-type` because the renamed function has no final return.
- **Running.** The primary set runs in the study's 16 batches of 8, four at a time. Each batch is committed and pushed as it finishes.

```sh
python3 kernel/runs/fetch-renewal-01/shuffle.py validate
python3 kernel/runs/fetch-renewal-01/shuffle.py freeze
python3 kernel/runs/fetch-renewal-01/shuffle.py primary --deadline 6900
python3 kernel/runs/fetch-renewal-01/analyze_shuffle.py primary
```

## Disclosures before freezing

The control was designed after the study's results were known:
- F1–F3;
- the post hoc provider-continuity breakdown, an observed share of about 0.15 against a neighbor null of about 0.11;
- the provider genotype shares.

During development, the null ran on two validation worlds, at 24 × 24 and 64 × 64, seed 29941, and the results were seen:

| World | Observed F1 | Null F1 | Observed F2 | Null F2 | Single-choice share |
| --- | ---: | ---: | ---: | ---: | ---: |
| 24 × 24, seed 29941 | 0.078 | 0.070 | 0.016 | 0.015 | 0.46 |
| 64 × 64, seed 29941 | 0.125 | 0.108 | 0.031 | 0.032 | 0.26 |

The margins and outcome rules were written after those runs. No primary world had run under the null before freezing.
