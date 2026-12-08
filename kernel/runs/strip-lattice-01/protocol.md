# strip-lattice-01 protocol

This protocol runs the agreed [strip-lattice brief](../../../docs/research/strip-lattice-rq.md), the stage 3 test of the current direction. At a fixed number of sites N, it asks whether the fetch-requiring genotype `RCCCJD` and its fetch relationship persist on wide strips as in the square with the same N, as the composition account predicts, or follow the strip's short or long side. The brief fixes the shapes, references, endpoints, rules and seeds. This file records how the code implements them and the details the brief left to implementation.

The code was tested on validation seeds and then frozen before any study seed ran. The frozen files are listed in [revision.sha256](revision.sha256). They are this study's files and every file frozen by the two source studies. `run.py` refuses to run the primary set unless those files match their recorded digests and validation passed on exactly those digests.

## Configuration

| Item | Primary | Validation |
| --- | --- | --- |
| Cell | read_fetch access, retain reclamation | as primary |
| Strips | 48 × 12, 96 × 24 and 128 × 32 tori (W × H, W along east) | the same, plus 24 × 96 |
| Orientation check | 24 × 96 on block A seeds | — |
| Founder | `R..CLD` at (⌊W/4⌋, ⌊H/2⌋), PC 0, bearing E: (12, 6), (24, 12), (32, 16) and (6, 48) | as primary |
| Seeds | 32001–32032 at every strip; block A 32001–32016, block B 32017–32032 | 29941–29944 at every shape |
| Horizon H | 2²² ticks | 2¹⁶ ticks, except two full-length timing worlds |
| Filters | t ∈ {576, 1,024, 2,304, 4,096}; the series filter is t = N: 576, 2,304, 4,096 and 2,304 | the same divided by 16 |
| Grid | every 256 generations from 0 to 16,384; window 4,096–16,384 | every 16 generations to 1,024; window 256–1,024 |
| Extended grid | t = N, every 1,024 generations, window 17,408–65,536, as adopted by lattice-size-01 | t = N, every 64 generations to 4,096 |
| Renewal grid | Ḡ step 256; starts from 4,096–12,288; stop at 16,384 | step 16; starts from 256–768; stop at 1,024; at least 65,536 ticks |
| Renewal sampling | up to 64 starts per world, follow horizon 1,296 ticks, depth cap 4 | as primary |

Every world uses synchronous next-tick update, coordinate arbitration, first-free placement, age limit 80 and 20,000 ppm copy substitution, as in lattice-size-01. The kernel is `kernel/src`, unchanged.

```sh
make -C kernel/runs/strip-lattice-01          # both frozen observers, the -O0 renewal observer, the fixture harness
python3 kernel/runs/strip-lattice-01/run.py validate
python3 kernel/runs/strip-lattice-01/run.py freeze
python3 kernel/runs/strip-lattice-01/run.py primary --deadline 6900
python3 kernel/runs/strip-lattice-01/analyze.py primary
```

## Observers

The study runs two frozen observers, unchanged:

- **Population.** The [lattice-size-01](../lattice-size-01/protocol.md) observer, `study.cpp`, writes the timepoints, filtered sets, census, spatial statistics, ledger, assays and Bedau samples.
- **Renewal.** The [fetch-renewal-01](../fetch-renewal-01/protocol.md) observer, `study.cpp`, writes the fetch-dependent birth records, sampled and loss starts, renewals and providers.

`make` builds each with its own Makefile into `kernel/build/strip-lattice/`. Both take `--size W H`, place the founder at (⌊W/4⌋, ⌊H/2⌋), and index site x + W·y (*code inspection*). The population observer measures correlation up to ⌊min(W, H)/2⌋.

**Arguments.** For a W × H world, the population arguments are lattice-size-01's for the square with the same N. Only `--size` changes:

```
--size W H --filter N 256 16384 --sensitivity <other three> --horizon 4194304
--arm read_fetch --reclamation retain --extend 1024 65536 --seed S
```

The renewal arguments are fetch-renewal-01's: `--size W H --grid 256 4096 12288 16384 --seed S`.

**One world.** Each world runs the population observer and then the renewal observer, with the same shape and seed.
- The renewal observer's census at every level from 0 to 16,384 must equal the population observer's census, byte for byte, or the world fails.
- If the population world is alive at H with Ḡ below 16,384, the renewal observer cannot reach its stop level. It is then not run, and the world's renewal endpoints are undefined. Such a world is unreached under the rule below.

Both observers' tables are gzip-compressed as in their own studies and kept under `results/<set>/S<W>x<H>-<seed>/population/` and `.../renewal/`.

**Fixture harness.** `fixtures.cpp` includes the frozen lattice-size-01 `study.cpp` unedited and renames its `main`, so it can call the same `spatial` function on hand-built W × H tori. The renamed function loses the implicit return of `main`, so the harness alone is compiled with `-Wno-return-type`.

## Endpoints

Each world is one unit. The per-world values come from the source studies' frozen analysis code.

| Endpoint | Definition | Code |
| --- | --- | --- |
| E1 | `RCCCJD` in F(A) at t = 1,024 at one or more window timepoints | lattice-size-01 `world_endpoints`, imported |
| E2 | Share of window timepoints with `RCCCJD` in F(A) at t = 1,024 | as E1 |
| E3 | Share of window levels with a living `RCCCJD` carrier, no filter | as E1 |
| F5 | Fetch-dependent birth records in the start window ÷ 8,192 generations | fetch-renewal-01 `load`, copied |
| F1 | Share of confirmed sampled starts renewed at depth ≥ 1; undefined without a confirmed start | as F5 |

Levels after an extinction count as absent, as in lattice-size-01.

**References.** M and R are the committed worlds of lattice-size-01 and fetch-renewal-01 at the matching sizes, 32 per size. Their values are recomputed from the committed raw world tables by the same code path as the strips. Each recomputed E1–E3 and F1, F5 value must equal the committed per-world table at that table's print precision (6 significant digits for lattice-size-01, 4 for fetch-renewal-01). All 640 must match, or the analysis stops.

| Strip | M | R | δ E1 | δ E2 | δ E3 | δ F5 | δ F1 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 48 × 12 | 24 × 24 | 48 × 48 | 0.1875 | 0.05692 | 0.14684 | 16.041 | 0.0095131 |
| 96 × 24 | 48 × 48 | 24 × 24 | 0.1875 | 0.05692 | 0.14684 | 16.041 | 0.0095131 |
| 128 × 32 | 64 × 64 | 32 × 32 | 0.14844 | 0.18702 | 0.20121 | 66.995 | 0.0055906 |

δ = |mean M − mean R| / 4. The analysis computes it from the recomputed references; the values above are those, rounded for display.

## Rules

**Classification.** For each strip and endpoint, let s be the sign of mean M − mean R. Three differences are computed:
- a = (X − M)·s;
- b = (X − R)·s;
- c = (X − (M + R)/2)·s.

Here X, M and R are means over the worlds where the endpoint is defined. Each difference gets a 95% percentile bootstrap interval.
- **Resampling.** 10,000 resamples, each drawing the strip, M and R worlds independently with replacement.
- **Generator.** Python's `random.Random(20261201 + 100·i + j)`, where i is the strip index (48 × 12, 96 × 24, 128 × 32) and j the endpoint index (E1, E2, E3, F5, F1).
- **Bounds.** Over the n sorted resample values v, the interval is v[⌊0.025 n⌋] to v[⌈0.975 n⌉ − 1], as in lattice-size-01.

The class is the first that applies:
1. **Beyond M:** the lower bound of a > δ.
2. **Beyond R:** the upper bound of b < −δ.
3. **Nearer M:** the lower bound of c > 0.
4. **Nearer R:** the upper bound of c < 0.
5. **Inconclusive.**

**Unreached rule.** A world is unreached if it is alive at H with Ḡ < 20,480, which is the window end plus the longest filter, as in lattice-size-01. If more than 10% of a strip's living worlds are unreached, every endpoint of that strip is Inconclusive.

**Loss check.** A loss start is fetch-renewal-01's: for each filter-free global loss of `RCCCJD` between consecutive window levels, the last fetch-dependent birth record at or before the death of the last carrier. It is counted as renewed when it is confirmed and reaches depth ≥ 1. The verdict counts loss starts in the three primary strips; the orientation strip's are reported separately.

**Verdicts.**
- **Persistence (E1, E2, E3; nine strip–endpoint pairs).**
  - Supported if all nine are Nearer M.
  - Not supported if any is Nearer R, Beyond M or Beyond R.
  - Inconclusive otherwise.
- **Relationship (F5, F1 and the loss check).**
  - Not supported if any F5 or F1 is Nearer R, Beyond M or Beyond R, or if any loss start is renewed.
  - Otherwise Supported if every F5 is Nearer M.
  - Otherwise Inconclusive.
  - An Inconclusive F1 is allowed under Supported.

**Rival labels (descriptive).**
- **Short-side-like:** E2 and E3 are each Nearer R or Beyond R, at both 96 × 24 and 128 × 32.
- **Long-side-like:** E2 and E3 are both Nearer R at 48 × 12 and both Beyond M at 96 × 24.
- **Other shape effect:** a verdict is Not supported and neither label holds.

**Orientation check (descriptive).** On block A seeds, compute the mean of 24 × 96 minus the mean of 96 × 24. Its 95% interval uses 10,000 resamples, each drawing both sets independently (generator seed 20261701 + j). A genotype endpoint is flagged when:
- the difference exceeds 96 × 24's δ in absolute value; and
- the interval lies entirely above δ or entirely below −δ.

If any genotype endpoint is flagged, the report states that orientation interacts with shape, and the primary classification holds for wide strips only. F5 and F1 are reported with the same test but are not flagged.

**Secondary (descriptive).**
- **Within-block classes.** The classification is repeated within each seed block, against the same block's reference worlds, with the full-reference δ and s. The generator seeds add 1,000 for block A and 2,000 for block B.
- **Per-set means.** Means with 95% intervals are reported for every strip and reference. They use 1,000 resamples and generator seeds 20263201 + 100·set + measure. The measures are:
  - E1 and E2 at t = 4,096;
  - carriers and their share of the living;
  - clusters, largest-cluster share, join ratio and ξ, with ξ censored at ⌊min(W, H)/2⌋;
  - origins per generation;
  - fetch-source shares and global losses;
  - the extended window and P1–P4;
  - F2, F3, F4, handoff share and maximum depth.
- **Other tables.** Loss starts, with which lineage outlived the other, and the provider genotypes of sampled starts.

## Validation checks

Validation runs before any study seed and records `results/validation/checks.tsv`.

1. **Frozen sources.** Every file in lattice-size-01's and fetch-renewal-01's `revision.sha256` has its recorded digest.
2. **Controls and fixtures.**
   - The population observer's `--controls` output and the renewal observer's `--fixtures` output equal those committed in the two studies' validation records.
   - The harness gives the expected values on seven hand-built tori. The values were derived by hand and by an independent implementation of the stated definitions:
     - **A wide 12 × 4 torus.** One pair is joined across the short wrap, one pair across the long wrap, and one carrier is alone. They make three clusters.
     - **Period-4 stripes.** Stripes along x and along y on 16 × 8, and along x on 8 × 16, give ρ = 0.5, 0, 0.5, 1 and ξ = 2.
     - **Lines on 16 × 8 and 8 × 16.** Their ρ stays above 1/e, so ξ is censored at 4 = ⌊min(W, H)/2⌋, not at half the long side.
3. **Regression.** The new driver reruns 24 × 24 at seed 29941 with each study's validation arguments. It must reproduce the committed validation worlds lattice-size-01 `L24-29941` (all nine tables) and fetch-renewal-01 `L24-29941` (all five tables):
   - **Commands.** The command lines are identical.
   - **Tables.** The decompressed tables are identical. World tables are compared without their two timing columns.
   - **Archives.** Whether the gzip bytes are also identical is recorded as information.
4. **Identity at every shape and orientation.** At seeds 29941–29944, for 48 × 12, 96 × 24, 128 × 32 and 24 × 96, to tick 65,536:
   - **Population run.**
     - The recorded width and height are W and H.
     - The bare replay's end hash equals the observed run's.
     - Spatial carriers equal the census count at every main-grid level.
     - ρ has ⌊min(W, H)/2⌋ entries.
     - Every ordinary fork reproduces its carrier's births. The observer aborts otherwise, so a completed run passes.
   - **Renewal run.**
     - Its census equals the population census.
     - Its end hash and event digest equal the population run's.
     - Its fetches from living neighbors in `RCCCJD` attempts ending in birth equal the population ledger's.
     - Its replay hash equals its stop hash.
5. **Reverse traversal.** 96 × 24 at seed 29941 runs the renewal observer at `-O0` with reverse site traversal. Every table must equal the forward `-O2` run's, excluding the two timing columns.
6. **Analysis.** `analyze.py test` runs end to end on the validation worlds, with the lattice-size-01 and fetch-renewal-01 validation worlds as references. This includes the reference recomputation check. It is a code test, and its outputs are not interpreted.
7. **Timing.** Full-length worlds 96 × 24 and 48 × 12 at seed 29941 record their population and renewal seconds against the priors used by the deadline rule.

## Running order and archiving

- **Workers.** Four workers take worlds from one ordered list: for each pair of consecutive seeds, 128 × 32, then 96 × 24, then 24 × 96 (block A only), then 48 × 12. There are 112 worlds.
- **Time limit.** A worker starts a world only if the elapsed time plus 1.25 times that shape's estimate stays within `--deadline`. The estimate is the larger of a prior (330 s at N = 576, 1,500 s at 2,304 and 3,200 s at 4,096) and the longest completed world of that N. If the next world does not fit, the worker takes the first later world that does, or stops. A later call resumes; complete worlds are skipped.
- **Archiving.** Completed worlds are committed in groups of eight and at the end of each call. They are pushed to the working branch only.
- **Failures.** A failed world stops new worlds. Its record is kept as `<world>.failed.txt`.

## Clarifications of the brief

These were settled in implementation, before freezing:

- **Filter lookup.** lattice-size-01's analysis looks up t = N from the side length, which a strip does not have in that table. The imported code is given the world's N for that lookup only; nothing else in it changes.
- **Reference values.** The committed per-world tables are rounded for printing (fetch-renewal-01 to four significant digits). The references are recomputed from the committed raw worlds and checked against those tables at their precision. They are the same worlds and code, without rounding.
- **Byte for byte.** For the regression, "byte for byte" means identical decompressed tables. Each world table has two timing columns, which are excluded.
- **Unreached renewal.** A world alive at H below Ḡ 16,384 skips the renewal observer, as described above. It is unreached under the 20,480 rule in any case.
- **Loss-check scope.** The verdict uses the three primary strips. The orientation strip is descriptive.
- **Orientation endpoints.** The brief's flag concerns genotype endpoints. F5 and F1 are compared but not flagged.
- **Rival labels.** "On E2 and E3" means both endpoints, at each strip named.
- **Block classes.** They use the same block's reference worlds and the full-reference δ and s.
- **Validation additions.**
  - **Controls.** The source studies' committed controls and fixtures are reproduced.
  - **Timing.** Two full-length timing worlds are run.
  - **ρ length.** The number of ρ entries is checked at each shape.
  - **Reference recomputation.** The reference values are recomputed and checked.

## Disclosures before freezing

- **Development worlds.** During development, four test-length worlds (2¹⁶ ticks, filters ÷ 16) were run as code checks at validation seed 29941, one at each shape. Their population and renewal runs completed with matching censuses. The analysis was run on them, and its printed values were seen:

  | Shape | E1 at t = 64 | E2 | E3 | F5 | F1 | Loss starts |
  | --- | ---: | ---: | ---: | ---: | ---: | --- |
  | 48 × 12 | 1 | 0.41 | 0.96 | 12.1 | 0.094 | 2, none renewed |
  | 96 × 24 | 1 | 1.00 | 1.00 | 88.8 | 0.141 | 0 |
  | 128 × 32 | 1 | 1.00 | 1.00 | 176 | 0.063 | 0 |
  | 24 × 96 | 1 | 0.73 | 1.00 | 28.1 | 0.094 | 0 |

  These worlds end near Ḡ 1,500, against 16,384 in the primary window, so their values do not estimate the primary endpoints. Their run times were of the same order as those of the same-N squares' committed validation worlds:
  - population: 5, 20, 40 and 24 s, against 5, 21, 40 and 21 s;
  - renewal: 9, 41, 107 and 29 s, against 7, 57, 109 and 57 s.

  The rules were agreed in the brief before these runs. The implementation details above concern code paths and were written without reference to these values. The orientation flag's restriction to genotype endpoints and the `-0` print fix were made after the printout.
- **First validation run.** A first validation run passed all 253 checks. In two rows of its `checks.tsv`, the compared command lines contained a tab, which split those rows into extra columns. The writer now replaces tabs in values with spaces, and validation was repeated on the changed files.
- **Analysis test output.** Validation's analysis test printed its summary, which was seen. It uses the 2¹⁶-tick validation worlds and four reference worlds per size, so it is a code test and is not interpreted.
- **Reference values.** The reference means and margins were derived from the committed tables when the brief was written.
- **No study seed.** No study seed (32001–32032) was run at any strip shape before freezing.
