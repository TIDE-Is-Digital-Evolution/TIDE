# arbitration-seam-01 protocol

This protocol runs the agreed [arbitration-seam brief](../../../docs/research/arbitration-seam-rq.md), a diagnostic under the stage 3 gate. In directional-rules-01, mirroring v1's arbitration key removed the fetch-requiring genotype `RCCCJD` from the 96 × 24 strip. The key orders contested claims by placement direction away from the wrap and reverses some of those comparisons on the torus seam. This study replaces the key with a rank form that keeps the interior order everywhere and has no seam, in both orientations of the 96 × 24 strip and on a 24 × 24 square. The brief fixes the fork rule, cells, endpoints, rules and seeds. This file records how the code implements them and the details the brief left to implementation.

The code was tested on validation seeds and then frozen before any study seed ran in a new cell. The frozen files are listed in [revision.sha256](revision.sha256). They are this study's files and every file frozen by the four source studies: lattice-size-01, fetch-renewal-01, strip-lattice-01 and directional-rules-01. `run.py` refuses to run the primary set unless those files match their recorded digests and validation passed on exactly those digests.

## Configuration

| Item | Primary | Validation |
| --- | --- | --- |
| Cell | read_fetch access, retain reclamation | as primary |
| Lattices | 96 × 24 torus (W × H, W along east); 24 × 24 torus for the square check | as primary |
| New cells | RRR-rank and MMM-rank at 96 × 24, L24-rank at 24 × 24 | the same, and the coordinate key in all eight frame cells at 96 × 24 and in RRR at 24 × 24 |
| Key cells | RRR-key: strip-lattice-01's committed 96 × 24 worlds. MMM-key: directional-rules-01's committed MMM worlds. L24-key and L64: the committed 24 × 24 and 64 × 64 worlds of lattice-size-01 and fetch-renewal-01 | the validation's own coordinate-form worlds; the source studies' validation squares |
| Founder | `R..CLD` at (W/4, H/2), PC 0, v1 bearing east: (24, 12) on 96 × 24 and (6, 12) on 24 × 24 | as primary |
| Seeds | 32001–32032 in every new cell; block A 32001–32016, block B 32017–32032 | 29941–29944; 32001 for one reproduction world |
| Horizon H | 2²² ticks | 2¹⁶ ticks, except four full-horizon worlds: the coordinate-form MMM at 32001, and RRR-rank, MMM-rank and L24-rank at 29941 |
| Filters | t ∈ {576, 1,024, 2,304, 4,096}; the series filter is t = N | the same divided by 16 |
| Grid | every 256 generations from 0 to 16,384; window 4,096–16,384 | every 16 generations to 1,024; window 256–1,024 |
| Extended grid | t = N, every 1,024 generations, window 17,408–65,536 | t = N, every 64 generations to 4,096 |
| Renewal grid | Ḡ step 256; starts from 4,096–12,288; stop at 16,384 | step 16; starts from 256–768; stop at 1,024; at least 65,536 ticks |
| Renewal sampling | up to 64 starts per world, follow horizon 1,296 ticks, depth cap 4 | as primary |

Every world uses synchronous next-tick update, first-free placement, age limit 80 and 20,000 ppm copy substitution, as in directional-rules-01. Within a lattice, only the frames and the arbitration form differ between cells.

```sh
make -C kernel/runs/arbitration-seam-01      # patched VM and observers, -O0 renewal observer, controls
python3 kernel/runs/arbitration-seam-01/run.py validate
python3 kernel/runs/arbitration-seam-01/run.py freeze
python3 kernel/runs/arbitration-seam-01/run.py primary --deadline 6900
python3 kernel/runs/arbitration-seam-01/analyze.py primary
```

## Fork implementation

The reference kernel `kernel/src` and every earlier study are unchanged. `make` first applies directional-rules-01's frozen `vm.hpp.patch` and `vm.cpp.patch` to copies of `kernel/src/vm.hpp` and `vm.cpp` in `kernel/build/arbitration-seam/dr/`. It then applies this study's `vm.hpp.patch` and `vm.cpp.patch` to those copies, in `kernel/build/arbitration-seam/vm/`.

Directions are numbered N = 0, E = 1, S = 2, W = 3. The frames are directional-rules-01's: φ is the identity under R and d ↦ d XOR 1 under M.

**Rank form (the agreed transition).** `Arbitration`, v1's named arbitration setting, gains a second value, `direction_rank`, next to `coordinate_priority`.
- A claim is made by `R` at a free neighbor site, as in v1. Its direction is the d with neighbor(claimant, d) = site.
- Under the rank form, its priority is the position of φ_A(d) in the order E, N, S, W. Under arbitration frame R the order is therefore E, N, S, W, and under M it is N, E, W, S.
- A contested site goes to the claim with the smallest priority. Losers keep their PC on `R` and claim again next tick, as in v1. Uncontested claims are unaffected.
- Under the coordinate form, the priority is directional-rules-01's key, unchanged.

**No ties.** On a torus of at least 3 × 3, and on any bounded lattice, a site's four neighbors are distinct, so its claims have distinct directions (*derived*). Under the rank form, `World`'s constructor throws `invalid_argument` for a torus with W or H below 3. Bounded lattices and the coordinate form are unaffected.

**Hash.** v1 writes `cfg.arbitration` into every serialization as an 8-byte word (*code inspection*). That word is 1 under the rank form. Under the coordinate form it is 0, so serializations and hashes are directional-rules-01's, and with all frames R they are v1's.

**Acceptance criteria** (AGENTS.md):
- **Instruction semantics.** Every instruction keeps its v1 effect, including on failure. Only which claim wins a contested site changes. The rule controls test the winner against tables written from the brief.
- **Resource accounting.** Unchanged. A won claim moves one site from free to reserved, as in v1.
- **Locality.** The winner is chosen among the site's four neighbors by the side each sits on. No global coordinate enters the rank form.
- **Deterministic replay.** The rule draws nothing, and the form enters the hash. The bare and observed replays of every validation world end with the same hash.

## Observers

Both observers of directional-rules-01 measure every cell. `make` applies directional-rules-01's frozen observer patch and then this study's to a build-directory copy of each, and compiles it against the patched VM:
- **Population.** lattice-size-01's `study.cpp` with `population.cpp.patch`.
- **Renewal.** fetch-renewal-01's `study.cpp` with `renewal.cpp.patch`.

Each patch of this study adds `--arbitration key|rank`, default `key`, applied in `initial()` after the frames. It changes nothing else, and no table gains a column (*code inspection*). The in-situ assays and the renewal confirmation forks copy the world, so they run under its form.

**Arguments.** The driver passes `--arbitration rank` in the rank cells only. Under the key it passes no new argument, so every coordinate-form command is directional-rules-01's. The population arguments of a rank world at 96 × 24 are:

```
--size 96 24 --filter 2304 256 16384 --sensitivity 576,1024,4096 --horizon 4194304
--arm read_fetch --reclamation retain --extend 1024 65536 --seed S --frames C --arbitration rank
```

At 24 × 24 they begin `--size 24 24 --filter 576 256 16384 --sensitivity 1024,2304,4096`, as in lattice-size-01, and end `--frames RRR --arbitration rank`. The renewal arguments are `--size W H --grid 256 4096 12288 16384 --seed S --frames C --arbitration rank`.

**One world.** Each world runs the population observer and then the renewal observer, with the same frames, form, shape and seed.
- The renewal observer's census at every level must equal the population observer's census, byte for byte, or the world fails.
- If the population world is alive at H with Ḡ below 16,384, the renewal observer is not run, and the world's renewal endpoints are undefined. Such a world is unreached under the rule below.

Both observers' tables are gzip-compressed as in their own studies and kept under `results/<set>/<cell>-<seed>/population/` and `.../renewal/`.

**Controls.** `controls.cpp` holds the rule controls, the hash lines and the mirror and translation harnesses, built against the patched VM. Built against the reference VM with `-DTIDE_V1`, it prints only the hash line of the all-R world under the key.

## Endpoints

Each world is one unit. Per-world values come from directional-rules-01's frozen `analyze.py`, imported unchanged: its `load_world()`, which calls strip-lattice-01's `population()` (lattice-size-01's `world_endpoints`) and `renewal()` (fetch-renewal-01's per-world definitions). The committed squares, whose two tables lie in two studies, are loaded by the same two functions.

| Endpoint | Role | Definition |
| --- | --- | --- |
| E2 | primary | Share of window timepoints with `RCCCJD` in F(A) at t = 1,024 |
| E3 | primary | Share of window levels with a living `RCCCJD` carrier, no filter |
| F5 | primary | Fetch-dependent birth records by `RCCCJD` executors in the start window ÷ 8,192 generations |
| E1 | secondary | `RCCCJD` in F(A) at t = 1,024 at one or more window timepoints |
| F1 | secondary | Share of confirmed sampled starts renewed at depth ≥ 1 |

Levels after an extinction count as absent, as in lattice-size-01.

## Rules

**Quantities.** Y(c) is the mean of an endpoint over the worlds of cell c where it is defined.
- Δ_key = Y(RRR-key) − Y(MMM-key), the orientation effect with the seam.
- Δ_rank = Y(RRR-rank) − Y(MMM-rank), the orientation effect without it.
- S = Δ_key − Δ_rank, the seam's share.
- S_W = Y(RRR-rank) − Y(RRR-key) and S_T = Y(MMM-rank) − Y(MMM-key), the change from removing the seam on the wide and the tall orientation. S = S_T − S_W.

Each is reported with its share of Δ_key.

**Intervals.** Each quantity gets a 95% percentile bootstrap interval:
- **Resampling.** 10,000 resamples. Each draws the seeds with replacement, and each drawn seed brings its four 96 × 24 worlds. Cell means are taken over the drawn seeds where the endpoint is defined. A resample where some cell has no defined value is dropped and counted.
- **Generator.** Python's `random.Random(20261207 + j)`, where j indexes E2, E3 and F5. All five quantities of an endpoint come from the same resamples.
- **Bounds.** Over the n sorted resample values v, the interval is v[⌊0.025 n⌋] to v[⌈0.975 n⌉ − 1], as in lattice-size-01.

**Reference scale.** Δ_ref and its margins are directional-rules-01's, computed by its frozen `reference()`: the mean of strip-lattice-01's committed 96 × 24 worlds minus the mean of its committed 24 × 96 worlds, on block A. Each recomputed difference must equal strip-lattice-01's `orientation.tsv` at that table's print precision, or the analysis stops. δ = |Δ_ref|/4. The values, rounded for display:

| Endpoint | Δ_ref | δ | Δ_ref/2 |
| --- | ---: | ---: | ---: |
| E2 | 0.7602 | 0.1901 | 0.3801 |
| E3 | 0.7946 | 0.1987 | 0.3973 |
| F5 | 195.4 | 48.85 | 97.70 |

**Reproduction of the committed cells.** The recomputed E1, E2, E3, F5 and F1 of each committed world must equal its committed per-world table at that table's print precision:
- RRR-key and MMM-key: directional-rules-01's `worlds.tsv`, four significant digits;
- L24-key and L64: lattice-size-01's `worlds.tsv` for E1–E3, six significant digits, and fetch-renewal-01's for F5 and F1, four.

All 640 must match, or the analysis stops.

**Δ_key check.** The recomputed Δ_key must equal directional-rules-01's committed Δ at its print precision (E2 0.7372, E3 0.7781, F5 195.1), or the analysis stops, because that is a code fault.

**Classes for Δ_rank and S** (the first that applies):
1. **Principal:** the lower bound is above Δ_ref/2.
2. **Contributing:** the lower bound is above δ.
3. **Opposing:** the upper bound is below −δ.
4. **Negligible:** the interval lies within (−δ, δ).
5. **Inconclusive.**

**Classes for S_W and S_T:** Rise (the lower bound is above δ), Fall (the upper bound is below −δ), Negligible (the interval lies within (−δ, δ)) or Inconclusive, the first that applies.

**Attribution.** It is made separately for the genotype (E2 and E3 together) and the relationship (F5). The label is the first that applies:
1. **Carried by the seam:** S is Principal and Δ_rank is Negligible on every endpoint of the group.
2. **Mainly the seam:** S is Principal on every endpoint of the group.
3. **Carried by order and extent:** Δ_rank is Principal and S is Negligible on every endpoint of the group.
4. **Mainly order and extent:** Δ_rank is Principal on every endpoint of the group.
5. **Shared:** Δ_rank and S are both Principal or Contributing on every endpoint of the group.
6. **Partly the seam,** or **Partly order and extent:** S alone, or Δ_rank alone, is Principal or Contributing on every endpoint of the group.
7. **Unattributed:** otherwise. The four cell means are then the main result.

**Square check (secondary).** Q = Y(L24-rank) − Y(L24-key) and G = Y(L64) − Y(L24-key), from 10,000 resamples of seeds, each carrying its L24-key, L24-rank and L64 worlds, with generator `random.Random(20261707 + j)`. The classes use the point value of G; G's interval is reported for information. The first that applies:
1. **Large rise:** Q's lower bound is above G/2.
2. **Rise:** Q's lower bound is above G/4.
3. **Fall:** Q's upper bound is below −G/4.
4. **Negligible:** Q's interval lies within (−G/4, G/4).
5. **Inconclusive.**

G, recomputed from the committed worlds, is 0.7659 on E2, 0.9056 on E3 and 272.2 on F5. Q does not enter the attribution.

**Unreached rule.** A world is unreached if it is alive at H with Ḡ < 20,480, as in lattice-size-01. If more than 10% of the living worlds in any 96 × 24 cell are unreached, every class of every quantity is Inconclusive, because every quantity uses every 96 × 24 cell. If more than 10% of the living worlds in L24-key, L24-rank or L64 are unreached, the square-check classes are Inconclusive. Extinct worlds stay in their cells.

**Secondary (descriptive).**
- **Within-block classes.** The quantities, classes, attribution and square check are repeated within each seed block, with the full Δ_ref, δ and G. The generator seeds add 1,000 for block A and 2,000 for block B; the square check's are 20262707 and 20263707 + j.
- **Per-cell means.** directional-rules-01's secondary measures, in each of the seven cells, with 95% intervals over the worlds of the cell, resampled within the cell:
  - E1–E3, F5 and F1, and E1 and E2 at t = 4,096;
  - carriers and their share of the living;
  - clusters, largest-cluster share, join ratio and ξ;
  - origins per generation and global losses;
  - `RCCCJD` fetch-source shares from the ledger;
  - the extended window and P1–P4;
  - F2, F3, F4, handoff share and maximum depth.

  The primary endpoints use 10,000 resamples and the others 1,000, with generator seeds 20263207 + 100·cell + measure.
- **Secondary quantities.** Δ_key, Δ_rank, S, S_W and S_T of the same measures, with 1,000 seed resamples and generator seeds 20264207 + measure, without classes.
- **Other tables.** Loss starts per cell, with how many were confirmed and renewed, and the provider genotypes of sampled starts.

## Validation checks

Validation runs before any study seed in a new cell and records `results/validation/checks.tsv`.

1. **Frozen sources.** Every file in the `revision.sha256` of lattice-size-01, fetch-renewal-01, strip-lattice-01 and directional-rules-01 has its recorded digest. These include `kernel/src/vm.cpp` and `vm.hpp`, both observers and directional-rules-01's patches. One exception is allowed, as in directional-rules-01: a source study's brief may later have gained a header sentence recording its results. Such a brief must have the recorded digest at the commit that froze its study, and its only change since must be in its "**Agreed" line.
2. **Rule controls.** Fixed programs, substitution off, on 7 × 5 tori, in all eight frame cells and under both forms. Expected values are written from the brief's tables, not computed by the rule under test.
   - **Winners.** Free target sites at every class of site: the interior (3, 2), the seam columns (0, 2) and (6, 2), the seam rows (3, 0) and (3, 4), and the four corners. Claimants at every pair, every triple and all four of the target's neighbors aim directed placement at it. The winner must be the claim that comes first in the tabled order, and the losers have no target and keep PC 0. The tabled orders, winner first, by placing direction:

     | Target | Key, frame R | Key, frame M | Rank, frame R | Rank, frame M |
     | --- | --- | --- | --- | --- |
     | Interior | E N S W | N E W S | E N S W | N E W S |
     | Column x = 0, other rows | N S W E | N W E S | E N S W | N E W S |
     | Column x = W − 1, other rows | W E N S | N W E S | E N S W | N E W S |
     | Row y = 0, other columns | E S N W | E W S N | E N S W | N E W S |
     | Row y = H − 1, other columns | E S N W | S N E W | E N S W | N E W S |
     | Corners at x = 0 under R, at y = 0 under M | S N W E | W E S N | E N S W | N E W S |
     | Corners at x = W − 1 under R, at y = H − 1 under M | W E S N | S N W E | E N S W | N E W S |

     The key's frame-R rows are the brief's table; its frame-M rows are their reflection. The order built from the outcomes (the winner of all four, then of the other three, then of the last two) must equal the tabled order.
   - **Rank against key.** At the interior site the two forms must award every contest alike, and at every seam site they must differ in at least one.
   - **Refusal.** In RRR and MMM, under the rank form, tori of 1 × 5, 2 × 5, 5 × 1, 5 × 2 and 2 × 2 are refused, and tori of 3 × 3, 3 × 5, 5 × 3 and 7 × 5 and bounded lattices of 1 × 1, 2 × 2 and 2 × 5 are built. Under the key all are built.
   - **Hash.** A fixed world with substitution, age limit and three programs, hashed at ticks 0 and 512 under both forms in all eight frame cells. Under the key, each cell's hashes equal directional-rules-01's committed control hashes, and the all-R hashes equal the reference VM's. The sixteen hashes are distinct at both ticks.
   - **Observer controls.** Both patched observers reproduce the `--controls` and `--fixtures` output committed by their studies.
3. **Mirror identity.** Under the rank form, directional-rules-01's hand-built world (substitution off) on 96 × 24 under each of the eight frame cells, and the reflected world on 24 × 96 under the complementary cell, for 4,096 ticks. After every tick each site must match its reflection, with the criteria of directional-rules-01. Each cell must record births, jumps, neighbor reads, turns, contested claims and contested claims at seam sites.
4. **Translation identity.** The same world, with three founders added next to the seams (`R..CLD` at (95, 12) and (50, 0), `>R.CLD` at (0, 23)), substitution off, against the same world shifted cyclically by (1, 0), (0, 1), (1, 1), (37, 5), (48, 12) and (95, 23). After every tick each site must match its shifted site: kind, bytes, owner shifted, birth tick, and for a living CPU its bank, source and target shifted and its other registers equal.
   - Under the rank form, in all eight frame cells, the identity must hold for 4,096 ticks for every shift, and each run must record contested claims at seam sites.
   - Under the key, in all eight frame cells, it must fail for every shift.
5. **Reproduction under the coordinate form.** The fork with the key reproduces committed worlds:
   - directional-rules-01's 32 validation worlds, seeds 29941–29944 in all eight frame cells;
   - directional-rules-01's primary world MMM-32001, at the full horizon;
   - lattice-size-01's and fetch-renewal-01's validation world L24-29941.

   For each: the command lines are the committed ones, followed by ` --frames RRR` for L24-29941; every decompressed table is identical, with world tables compared without their two timing columns; every other table's gzip bytes are identical; the end and stop hashes are identical.
6. **Identity in every new cell.** RRR-rank, MMM-rank and L24-rank at seeds 29941–29944, to tick 65,536:
   - **Population run.** The recorded size is the cell's. The bare replay's end hash equals the observed run's. Spatial carriers equal the census count at every main-grid level. Every ordinary fork reproduces its carrier's births; the observer aborts otherwise.
   - **Renewal run.** Its census equals the population census. Its end hash and event digest equal the population run's. Its fetches from living neighbors in `RCCCJD` attempts ending in birth equal the population ledger's. Its replay hash equals its stop hash.
   - **Dynamics.** Whether each world's census differs from the same seed under the key is recorded as information.
7. **Reverse traversal.** MMM-rank at seed 29941 runs the renewal observer at `-O0` with reverse site traversal. Every table must equal the forward `-O2` run's, excluding the two timing columns.
8. **Analysis.** `analyze.py test` runs end to end on the validation worlds. Its key cells are the validation's own coordinate-form RRR and MMM worlds, its squares are the source studies' validation squares, and its reference scale and Δ_key check come from directional-rules-01's test analysis. It is a code test, and its outputs are not interpreted.
9. **Timing.** The full-horizon worlds RRR-rank-29941, MMM-rank-29941 and L24-rank-29941, and the reproduced MMM-32001, record their population and renewal seconds against the committed MMM-32001 and L24-32001 worlds. The report revises the compute estimate from them before the primary run.

## Running order and archiving

- **Workers.** Four workers take worlds from one ordered list: block A, then block B. Within a block, for each pair of consecutive seeds, both seeds in the order RRR-rank, MMM-rank, L24-rank. There are 96 worlds. If compute stops early, block A is complete in every cell first.
- **Time limit.** A worker starts the first world in the list whose estimate fits: the elapsed time plus 1.25 times the estimate must stay within `--deadline`. The estimate is the larger of a prior (1,400 s at 96 × 24, 300 s at 24 × 24) and the longest completed world of the same shape. A later call resumes; complete worlds are skipped.
- **Archiving.** Completed worlds are committed in groups of six and at the end of each call. They are pushed to the working branch only.
- **Failures.** A failed world stops new worlds. Its record is kept as `<world>.failed.txt`.

## Clarifications of the brief

These were settled in implementation, before freezing:

- **Priority of a claim.** The brief names a claim by the direction it places in. The fork finds it as the d with neighbor(claimant, d) = site and ranks φ_A(d) in E, N, S, W. This equals the order φ_A(E), φ_A(N), φ_A(S), φ_A(W), because φ_A is its own inverse.
- **Bounded lattices.** The brief refuses narrow tori only. On a bounded lattice the neighbors of a site are always distinct, so the rank form is built there, though no study world uses it.
- **Argument.** The form is chosen by `--arbitration rank`; `key` is the default and is never passed, so coordinate-form commands equal directional-rules-01's.
- **Controls in every frame cell.** The brief asks for both arbitration frames. The rule controls, the mirror identity and the translation identity run in all eight frame cells, which costs little and covers the bearing and placement frames with the rank form.
- **Translation shifts.** The brief asks for shifts that move claims across both seams. At tick 0, (1, 0) moves the founder at (95, 12) across the seam between columns 95 and 0, (0, 1) moves the founder at (0, 23) across the seam between rows 23 and 0, and the other four shifts move founders across both (*derived*). The key must fail for every shift.
- **Reproduction.** The brief lists directional-rules-01's validation worlds in all eight cells, its MMM-32001 and L24-29941. The coordinate-form validation worlds also serve as the key cells of the analysis test.
- **G.** The brief's 272.1 on F5 truncates 272.17; the analysis uses the recomputed G (272.2, 0.7659 and 0.9056).
- **Square-check interval.** "Its interval resamples seeds, each carrying its L24-key, L24-rank and L64 worlds" is implemented with Q and G from the same resamples. Classes use the point G, as the brief's thresholds are stated on the committed gap.
- **Square-check unreached rule.** "L24-rank follows lattice-size-01's rules" is implemented as that study's 10% rule over L24-key, L24-rank and L64, applied to the square check only.
- **Attribution ties.** Rule 6 applies when exactly one of S and Δ_rank is Principal or Contributing on every endpoint of the group; when both are, rule 5 has already applied.
- **Bootstrap with undefined values.** As in directional-rules-01, a cell mean uses only the drawn seeds where the endpoint is defined.
- **Within-block classes.** They use the full Δ_ref, δ and G, as directional-rules-01's did.
- **Validation additions.**
  - **Observer controls.** The patched observers reproduce the source studies' committed controls and fixtures.
  - **Key hashes.** The coordinate form's control hashes equal directional-rules-01's in all eight frame cells.
  - **Census against the key.** Recorded as information, because the hash alone always differs between forms.
  - **Timing.** A full-horizon world in each new cell.

## Disclosures before freezing

- **Development checks.** The rule controls, the mirror harness and the translation harness were run during development, and all checks passed. To test their power, three deliberate faults were each compiled into a scratch copy of the patched VM:
  - ranking N, E, S, W instead of E, N, S, W: 152 rule controls failed; the mirror and translation identities held, since the fault is itself symmetric and seam-free;
  - ranking d without the arbitration frame: 76 rule controls failed, and the mirror identity failed in all 8 frame cells;
  - leaving the key in place of the rank form: 192 rule controls failed, and the rank translation identity failed for all 48 shifts.

  None of these faults is in the frozen files.
- **Development worlds.** To debug the analysis, 20 validation-length worlds (seeds 29941–29944; the coordinate form in RRR and MMM, and RRR-rank, MMM-rank and L24-rank; 2¹⁶ ticks) were run once before validation, and `analyze.py test` was run on them. These worlds end near Ḡ 1,500, against 16,384 in the primary window, so their values do not estimate the primary endpoints. Their printed quantities, classes and attributions were seen; no rule was set or changed after they were seen. Validation deletes and reruns these worlds.
- **Committed-cell check.** During development, `analyze.py`'s loading path was run on the committed key cells and squares alone, writing to a scratch directory. All 640 committed values and the three Δ_key values reproduced, and G was recomputed. No rank world was involved.
- **Full-horizon validation worlds.** RRR-rank, MMM-rank and L24-rank run to the full horizon at validation seed 29941, for timing. Their values are visible in the validation record. The rules were agreed in the brief before any world ran.
- **MMM-32001.** The reproduction reruns a committed study world whose values directional-rules-01 already reported.
- **Reference values.** Δ_ref, the margins, Δ_key and G were derived from the committed tables when the brief was written.
- **No new study world.** No study seed (32001–32032) was run in any new cell before freezing.
