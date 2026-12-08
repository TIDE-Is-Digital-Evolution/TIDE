# fetch-renewal-01 protocol

This protocol runs the [fetch-renewal brief](../../../docs/research/fetch-renewal-rq.md), agreed on 2026-11-28 with the recommended answer to each of its seven decisions. It asks whether the relationship between an `RCCCJD` executor and the living neighbor it fetches from is renewed by descendants of both, and whether renewal changes with lattice size. This file records how the code implements the brief and the details the brief left to implementation.

The code was tested on validation seeds and then frozen before any study seed ran. The frozen files are listed in [revision.sha256](revision.sha256). `run.py` refuses to run the primary set unless those files match their recorded digests and validation passed on exactly those digests.

## Material

| Item | Primary | Validation |
| --- | --- | --- |
| Worlds | lattice-size-01's read_fetch-retain cell: `R..CLD` founder at (⌊L/4⌋, ⌊L/2⌋), first-free placement, torus, age limit 80, 20,000 ppm substitution | as primary |
| Sizes and seeds | 24, 32, 48, 64; seeds 32001–32032; block A 32001–32016, block B 32017–32032 | the same sizes; seeds 29941–29944 |
| Grid of mean material generation Ḡ | levels every 256; window [4,096, 12,288); stop at 16,384 | levels every 16; window [256, 768); stop at 1,024; run to at least tick 65,536 |
| Follow horizon | 1,296 ticks | 1,296 ticks |
| Sample | up to 64 starts per world | as primary |
| Depth budget | 4 | 4 |

The kernel is `kernel/src` as frozen for lattice-size-01, unchanged ([vm.cpp, vm.hpp digests](../lattice-size-01/revision.sha256)). The study does not call the analysis hooks.

```sh
make -C kernel/runs/fetch-renewal-01               # builds kernel/build/fetch-renewal/study
kernel/build/fetch-renewal/study --fixtures         # scorer and kernel fixtures
python3 kernel/runs/fetch-renewal-01/run.py validate
python3 kernel/runs/fetch-renewal-01/run.py freeze
python3 kernel/runs/fetch-renewal-01/run.py primary --deadline 6900 --first-batch 3600
python3 kernel/runs/fetch-renewal-01/analyze.py primary
```

A primary world is `study --size L L --grid 256 4096 12288 16384 --seed S --out DIR`.

## Observer (pass 1)

Pass 1 replays the world with an observer that only reads events.

- **Lifetimes.** Every birth gets an id in birth order, with its birth and death ticks, site, genotype and material parent. The material parent is chosen by lattice-size-01's vote over byte suppliers, ties going to the executor. Its depth is the parent's plus one, and Ḡ is the mean depth over living individuals, as in lattice-size-01.
- **Census.** At every grid level the observer writes lattice-size-01's census row.
- **Gestation.** A gestation runs from an executor's birth or its previous D instruction, successful or failed, to its next D. A failed division resets the CPU, so fetches before it did not contribute to a later birth.
- **Provider.** A provider is the individual occupying a neighboring site at the opening snapshot, when the executor fetched an instruction from that site while it was occupied. The observer checks the provider's birth tick against the fetch contact. Fetches from reservations, free banks or the executor's own body do not make a provider.
- **FDB.** An FDB is a birth by an `RCCCJD` executor whose gestation had at least one provider. It gets one record per provider, holding:
  - the birth tick, executor, child and provider;
  - the first tick of the gestation at which the provider was fetched from, and the number of instructions fetched from it;
  - the ids of the executor's four living neighbors at that first fetch.
- **Stopping.** The run stops one tail after the tick at which Ḡ reaches the stop level. The tail is 4 × 1,296 + 162 ticks, so every candidate within the depth budget's horizons is recorded and has died. Validation worlds run to at least tick 65,536.
- **Losses.** The observer records every tick at which the last living `RCCCJD` carrier died.

## Scoring (pass 2)

**Definitions.** Descent is strict and follows material-parent links. Every link stays within the genotype of the ancestor. Death ticks are committed death events. An individual still alive at the end of pass 1 never counts as dead.

**Starts.**
- The window list is every FDB record with a tick in [tick at Ḡ = 4,096, tick at Ḡ = 12,288).
- Up to 64 records are drawn uniformly without replacement, by a partial Fisher–Yates shuffle. The generator is seeded from `mix(mix(seed) ^ 0x4645544348524e57)`.
- A sampled start counts only if its executor is confirmed. Unconfirmed starts are reported and are not replaced.

**Confirmation.** Each executor is forked at its birth tick in the bare replay, and runs two lifetimes:
1. ordinary;
2. with fetch denied at its site, reads still allowed.

It is confirmed if the ordinary lifetime has births, the fetch-denied lifetime has none, and the fetch-denied lifetime blocked at least one fetch, meaning it had at least one denied jump. The ordinary fork must reproduce the executor's recorded births, or the world fails.

**Renewal.** A record b₁ renews b₀ when all of the following hold:
1. b₁'s first fetch from its provider is later than both deaths of E₀ and P₀.
2. E₁, P₁, E₀ and P₀ are four different individuals, and E₁ and P₁ were both born after the later of E₀'s and P₀'s births.
3. E₁ descends from E₀, and P₁ descends from P₀.
4. E₁ or P₁ is c₀ or descends from c₀.
5. t₀ < t₁ ≤ t₀ + 1,296.

A start's **depth** is the length of the longest chain of renewals that uses confirmed executors only, capped at 4. A chain's later links are measured from the previous link. The candidate executors of every chain are confirmed in one replay.

**Handoff.** A handoff is a record that meets conditions 1, 2 and 5, has an executor descending from E₀, and has a provider that does not descend from P₀. A start *has a handoff* if at least one handoff has a confirmed executor.

**F3 terms.**
- The records used are every record within the start's horizon that meets conditions 1 and 2 and whose executor descends from E₀. Their executors need not be confirmed.
- The observed term is 1 if the provider descends from P₀.
- The null term is the fraction of the executor's living neighbors at the first fetch that descend from P₀.
- A start's excess is the mean over these records of observed minus null.

**Kin provision.** An FDB record has kin provision if:
- both executor and provider are `RCCCJD`;
- one of them is the other's same-genotype material ancestor, or they share one;
- that shared individual was born at or after t − 1,296.

**Loss starts.**
- A filter-free global loss is a pair of consecutive window levels from 4,096 to 16,384 where the first counts carriers and the second counts none, as in lattice-size-01.
- For each loss, the loss start is the last FDB record at or before the tick at which the last carrier died. It is scored like a sample start but enters no endpoint.
- Its executor-lineage end is the last death among E₀ and its same-genotype descendants born by the loss.
- Its provider-lineage end is the last death among P₀ and its descendants born by the executor-lineage end plus 80 ticks.

**Identity.** The bare replay's state hash at the stop tick must equal pass 1's.

## Endpoints

Each world is one unit.

| Endpoint | Per world |
| --- | --- |
| **F1** | Fraction of confirmed sampled starts with depth ≥ 1. Undefined without a confirmed start. |
| **F2** | Fraction with depth ≥ 2. |
| **F3** | Mean start excess over confirmed sampled starts with at least one F3 record. Undefined without such a start. |
| F4 (descriptive) | Share of window records with kin provision; provider genotypes of confirmed sampled starts |
| F5 (descriptive) | Window records per generation (÷ 8,192); maximum depth |
| Handoff share (descriptive) | Fraction of confirmed sampled starts with a handoff |

## Tests

1. **Primary family.** F1, F2 and F3.
   - For each, a two-sided permutation test of Spearman's ρ between L and the endpoint, over the worlds where it is defined. Ties take average ranks.
   - 100,000 permutations; p = (count + 1)/(100,000 + 1). The generator seed is 20261128 plus the endpoint's index.
   - Holm correction over the three tests.
2. **Differs.** Holm p < 0.05, and ρ has the same nonzero sign in block A, in block B and overall.
3. **Equivalent.**
   - The 90% percentile bootstrap interval of mean(64) − mean(24) must lie within ±0.5 pooled within-size SDs.
   - The bootstrap uses 10,000 resamples of worlds within size.
   - It needs at least 4 worlds with the endpoint defined at 24 and at 64.
4. **Inconclusive.** Otherwise. Every endpoint is inconclusive if more than 10% of worlds at any size went extinct before the stop level.
5. **Outcome patterns (descriptive labels, no claims attached).** Each pattern is reported with its numbers. Intervals are 95% percentile bootstraps of the 64 × 64 mean, over worlds.
   - *Renewal.* All three hold:
     - mean F1 at 64 > 0;
     - the F3 interval at 64 lies above 0;
     - F1 differs with ρ > 0.
   - *Generic provision.* Both hold:
     - the mean handoff share at 64 exceeds 0.5;
     - the F3 interval at 64 contains 0.
   - *Kin provision.* Mean F4 at 64 exceeds 0.5.
6. **Stage 3 check (descriptive).** For loss starts at every size, with 24 × 24 reported first, the analysis counts:
   - loss starts that renewed and that did not;
   - loss starts whose executor lineage outlived their provider lineage.

## Validation checks

Validation runs before any study seed and records `results/validation/checks.tsv`.

1. **Fixtures** (`--fixtures`).
   - **Hand-built pedigrees.** Expected depths:
     - a pair alone gives 0;
     - a two-generation family with both roles replaced after both deaths gives 1;
     - a three-generation family gives 2;
     - an early fetch gives 0;
     - an unrelated provider gives 0;
     - a non-descendant executor gives 0;
     - a renewal outside the horizon gives 0.
   - **Handoff and continuity.** A handoff with a null share of 1/2 gives the expected F3 terms.
   - **Kin.** A sibling provider counts as kin.
   - **Kernel pair.** On a 2 × 2 bounded lattice without substitution, `RCCCJD` facing `R..CLD`:
     - its first birth has exactly one provider, the `R..CLD` founder;
     - that provider is first fetched one tick after the jump;
     - the fork confirms the executor.
2. **Identity.** Each of the 16 validation worlds runs to tick 65,536 and must reproduce lattice-size-01's committed validation world:
   - the census at every level 0–1,024, byte for byte;
   - the end hash and event digest;
   - the ledger's fetches from living neighbors in `RCCCJD` attempts ending in birth, which must equal the sum of the observer's per-provider fetch counts.

   The bare replay must also equal the observed run at the stop tick.
3. **Reverse traversal at a second optimization level.** Seed 29941 at every size runs with `-O0` and reverse site traversal. Every output table must equal the `-O2` forward run's, excluding the two timing columns.
4. **Analysis.** `analyze.py test` runs end to end on the 16 validation worlds. This is a code test, and its outputs are not interpreted.

During the primary set, each world's census for levels 0–16,384 must equal lattice-size-01's committed census byte for byte, or the world fails.

## Running order and archiving

- **Batches.** Worlds run in 16 batches of 8, four at a time. Each batch holds two consecutive seeds at all four sizes, with the 64 × 64 worlds first.
- **Archiving.** After each batch the outputs are gzip-compressed, committed and pushed to the working branch.
- **Time limit.** The driver starts a batch only if the elapsed time plus 1.25 times the longest batch so far stays within `--deadline`. A later call resumes.
- **Failures.** A failed world stops the set. Its record is kept as `<world>.failed.txt`.

## Clarifications of the brief

These were settled in implementation, before freezing:

- **Gestation.** It resets at any D, successful or failed. The draft said "previous successful D". A failed division resets the CPU, so the new rule matches the mechanism and lattice-size-01's ledger attempt.
- **Replay check.** The brief asked every world to reproduce lattice-size-01's end hash and event digest. Those cover the full 2²² ticks, while this study stops near Ḡ = 16,384, about a sixth of that. Primary worlds therefore check:
  - the committed census at all 65 levels to 16,384;
  - the bare replay's hash at the stop tick.

  The full end hash, event digest and ledger are checked on the 16 validation worlds, whose committed runs are 65,536 ticks long.
- **Ledger fixture.** The brief's ledger check uses the validation worlds, for the same reason.
- **Unconfirmed sampled starts** are excluded, not replaced.
- **Depth cap.** Depth is capped at 4, and the analysis reports how many starts reached the cap.
- **F3 aggregation.** F3 is the mean per-start excess. It uses records whose executors are not confirmed, since confirming every record would multiply the forks.
- **Pattern thresholds.** "Executor-only continuation common" means a mean handoff share above 0.5 at 64. "F1 rising with L" means F1 differs with ρ > 0.
- **Equivalence** compares 64 with 24, and needs at least four defined worlds at each.
- **Loss starts** use the last FDB before the last carrier's death, not only sampled starts.

## Disclosures before freezing

- **Validation worlds seen during development.** During development, validation worlds L24-29941 and L64-29941 were run as code checks. Their identity checks passed. Their scored counts were printed to the console and seen:
  - L24 had 5 depth-1 starts, 1 depth-2 start and 42 starts with a handoff, all out of 64, and a kin share of 0.62.
  - L64 had 8 depth-1 and 2 depth-2 starts out of 64.

  The renewal definitions were written before those runs. The pattern thresholds, including the handoff share of 0.5 that the draft did not state, were written after them. The kin threshold of one half is the draft's.
- **No study seed.** No study seed was run before freezing.
