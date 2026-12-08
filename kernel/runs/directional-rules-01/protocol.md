# directional-rules-01 protocol

This protocol runs the agreed [directional-rules brief](../../../docs/research/directional-rules-rq.md), a diagnostic under the stage 3 gate. On the 96 × 24 torus of strip-lattice-01, it mirrors the bearing, placement and arbitration rules one at a time across the diagonal, in a 2 × 2 × 2 factorial. It asks which mirrored rule removes the persistence that the fetch-requiring genotype `RCCCJD` had on the wide strip and lacked on the tall one. The brief fixes the fork rules, cells, endpoints, rules and seeds. This file records how the code implements them and the details the brief left to implementation.

The code was tested on validation seeds and then frozen before any study seed ran in a new cell. The frozen files are listed in [revision.sha256](revision.sha256). They are this study's files and every file frozen by the three source studies: lattice-size-01, fetch-renewal-01 and strip-lattice-01. `run.py` refuses to run the primary set unless those files match their recorded digests and validation passed on exactly those digests.

## Configuration

| Item | Primary | Validation |
| --- | --- | --- |
| Cell | read_fetch access, retain reclamation | as primary |
| Lattice | 96 × 24 torus (W × H, W along east) | 96 × 24; 24 × 24 for one v1 reproduction world |
| Frames | the seven new cells RRM, RMR, RMM, MRR, MRM, MMR, MMM; cell RRR is strip-lattice-01's committed 96 × 24 set | all eight cells |
| Founder | `R..CLD` at (24, 12), PC 0, v1 bearing east; it fetches and reads east under bearing frame R and north under M | as primary |
| Seeds | 32001–32032 in every new cell; block A 32001–32016, block B 32017–32032 | 29941–29944 in every cell; 32001 in RRR |
| Horizon H | 2²² ticks | 2¹⁶ ticks, except three full-horizon worlds: RRR at 32001, MMM and RMR at 29941 |
| Filters | t ∈ {576, 1,024, 2,304, 4,096}; the series filter is t = N = 2,304 | the same divided by 16 |
| Grid | every 256 generations from 0 to 16,384; window 4,096–16,384 | every 16 generations to 1,024; window 256–1,024 |
| Extended grid | t = N, every 1,024 generations, window 17,408–65,536 | t = N, every 64 generations to 4,096 |
| Renewal grid | Ḡ step 256; starts from 4,096–12,288; stop at 16,384 | step 16; starts from 256–768; stop at 1,024; at least 65,536 ticks |
| Renewal sampling | up to 64 starts per world, follow horizon 1,296 ticks, depth cap 4 | as primary |

Every world uses synchronous next-tick update, first-free placement, age limit 80 and 20,000 ppm copy substitution, as in strip-lattice-01. Only the three frames differ between cells.

```sh
make -C kernel/runs/directional-rules-01      # patched VM and observers, -O0 renewal observer, controls
python3 kernel/runs/directional-rules-01/run.py validate
python3 kernel/runs/directional-rules-01/run.py freeze
python3 kernel/runs/directional-rules-01/run.py primary --deadline 6900
python3 kernel/runs/directional-rules-01/analyze.py primary
```

## Fork implementation

The reference kernel `kernel/src` is unchanged. `make` applies `vm.hpp.patch` and `vm.cpp.patch` to copies of `kernel/src/vm.hpp` and `vm.cpp` in `kernel/build/directional-rules/vm/`.

Directions are numbered N = 0, E = 1, S = 2, W = 3. The mirror is μ(d) = d XOR 1, which exchanges N with E and S with W. A frame φ is the identity under R and μ under M. `Config` gets three fields, `bearing_frame`, `placement_frame` and `arbitration_frame`, each `reference` by default.

**Bearing (transition 1).**
- A CPU stores s = φ_B(b), the direction `J` and `S` use, where b is its v1 bearing. `J` and `S` read s unchanged, so their code and every failure effect stay as in v1.
- `>` sets s to φ_B((φ_B(s) + 1) mod 4). This is b turned clockwise and stored through φ_B; φ_B is its own inverse.
- A newborn CPU and a CPU restarted by `D` get s = φ_B(E).
- `seed_site`'s bearing argument is the v1 bearing b; the CPU stores φ_B(b).

**Placement (transition 2).** `R` computes b = φ_B(s) and tries φ_P((b + 3 + i) mod 4) for i = 0, 1, 2, 3 under first-free placement, or i = 0 only under directed placement. It reserves the first free site. With no free site, it leaves PC and registers in place, as in v1.

**Arbitration (transition 3).** A contested free site goes to the claimant with the smallest key. Under R the key is x·H + y, v1's smallest (x, y). Under M it is the site index y·W + x, the smallest (y, x). Losers keep their PC on `R` and claim again next tick, as in v1.

**Hash.** When any frame is M, serialization appends the bytes `TIDE-frames` and three 8-byte words (0 for R, 1 for M) after the configuration words. With all frames R, the serialization, and so every state hash, is v1's.

**Other banks.** Free and reserved banks keep the default registers, with bearing E, as in v1. They are never executed and are the same in every cell.

**Acceptance criteria** (AGENTS.md):
- **Instruction semantics.** Every instruction keeps its v1 effect, including on failure. Only the direction `J` and `S` use, the order `R` tries and the key of contested claims change. The rule controls test each against tables written from the brief.
- **Resource accounting.** Unchanged. No transition creates or removes a bank, a byte or a CPU slice.
- **Locality.** Every rule still names one of the four neighbors.
- **Deterministic replay.** The frames are configuration and enter the hash. The bare and observed replays of every validation world in every cell end with the same hash.

## Observers

Both observers of strip-lattice-01 measure every cell. `make` applies a patch to a build-directory copy of each and compiles it against the patched VM:
- **Population.** lattice-size-01's `study.cpp` with `population.cpp.patch`.
- **Renewal.** fetch-renewal-01's `study.cpp` with `renewal.cpp.patch`.

Each patch adds `--frames XYZ`, three letters R or M for the bearing, placement and arbitration frames, default `RRR`. It applies them in `initial()` and changes nothing else. No table gains a column, so all-R tables can be compared with v1's byte for byte. The frames are recorded in each world's command line and name.

Under these patches the observers need no other change (*code inspection*):
- **Bearing columns.** The census looks up the bearing neighbor as `neighbor(i, cpu.bearing)`. Since the CPU stores the direction it uses, this is the neighbor `J` and `S` use in every cell.
- **Forks.** The in-situ assays and the renewal confirmation forks copy the world, so they run under its frames.
- **Neighbor null.** The renewal observer's neighbor null uses all four neighbors, so it does not depend on a frame.

**Arguments.** The population arguments are strip-lattice-01's at 96 × 24, followed by the frames:

```
--size 96 24 --filter 2304 256 16384 --sensitivity 576,1024,4096 --horizon 4194304
--arm read_fetch --reclamation retain --extend 1024 65536 --seed S --frames C
```

The renewal arguments are `--size 96 24 --grid 256 4096 12288 16384 --seed S --frames C`.

**One world.** Each world runs the population observer and then the renewal observer, with the same cell and seed, as in strip-lattice-01.
- The renewal observer's census at every level must equal the population observer's census, byte for byte, or the world fails.
- If the population world is alive at H with Ḡ below 16,384, the renewal observer is not run, and the world's renewal endpoints are undefined. Such a world is unreached under the rule below.

Both observers' tables are gzip-compressed as in their own studies and kept under `results/<set>/<cell>-<seed>/population/` and `.../renewal/`.

**Cell RRR.** In the primary analysis, cell RRR is strip-lattice-01's committed `results/primary/S96x24-<seed>` worlds, run by the unpatched observers. Validation step 4 shows that the all-R build reproduces them.

**Controls.** `controls.cpp` holds the rule controls and the mirror-identity harness, built against the patched VM. Built against the reference VM with `-DTIDE_V1`, it prints only the hash lines of the all-R world.

## Endpoints

Each world is one unit. Per-world values come from strip-lattice-01's frozen `analyze.py`, imported unchanged: its `population()`, which calls lattice-size-01's `world_endpoints`, and its `renewal()`, which holds fetch-renewal-01's per-world definitions.

| Endpoint | Role | Definition |
| --- | --- | --- |
| E2 | primary | Share of window timepoints with `RCCCJD` in F(A) at t = 1,024 |
| E3 | primary | Share of window levels with a living `RCCCJD` carrier, no filter |
| F5 | primary | Fetch-dependent birth records by `RCCCJD` executors in the start window ÷ 8,192 generations |
| E1 | secondary | `RCCCJD` in F(A) at t = 1,024 at one or more window timepoints |
| F1 | secondary | Share of confirmed sampled starts renewed at depth ≥ 1 |

Levels after an extinction count as absent, as in lattice-size-01.

## Rules

**Effects.** Y(c) is the mean of an endpoint over the worlds of cell c where it is defined. Each rule's frame is coded +1 for R and −1 for M. A term's effect is the mean of Y over the four cells where the product of its codes is +1, minus the mean over the four cells where it is −1. The terms are:
- the main effects M_B, M_P and M_A;
- the two-way interactions I_BP, I_BA and I_PA;
- the three-way interaction I_BPA.

The in-study orientation contrast is Δ = Y(RRR) − Y(MMM) = M_B + M_P + M_A + I_BPA. Each of these four terms is reported with its share of Δ.

**Intervals.** Each effect and Δ gets a 95% percentile bootstrap interval:
- **Resampling.** 10,000 resamples. Each draws the seeds with replacement, and each drawn seed brings its eight worlds. Cell means are taken over the drawn seeds where the endpoint is defined. A resample where some cell has no defined value is dropped and counted.
- **Generator.** Python's `random.Random(20261203 + j)`, where j indexes E2, E3 and F5.
- **Bounds.** Over the n sorted resample values v, the interval is v[⌊0.025 n⌋] to v[⌈0.975 n⌉ − 1], as in lattice-size-01.

**Reference scale.** Δ_ref is the mean of strip-lattice-01's committed 96 × 24 worlds minus the mean of its committed 24 × 96 worlds, on block A. Both are recomputed from the committed raw tables by the same code path as the cells. Each recomputed difference must equal strip-lattice-01's `orientation.tsv` at that table's print precision (four significant digits, sign reversed), or the analysis stops. The margin is δ = |Δ_ref|/4. The values, rounded for display:

| Endpoint | Δ_ref | δ | Δ_ref/2 |
| --- | ---: | ---: | ---: |
| E2 | 0.7602 | 0.1901 | 0.3801 |
| E3 | 0.7946 | 0.1987 | 0.3973 |
| F5 | 195.4 | 48.85 | 97.70 |

**RRR reproduction.** The recomputed E1, E2, E3, F5 and F1 of each committed RRR world must equal strip-lattice-01's committed per-world table at its print precision. All 160 must match, or the analysis stops.

**Classes for a main effect** (the first that applies):
1. **Principal:** the lower bound is above Δ_ref/2.
2. **Contributing:** the lower bound is above δ.
3. **Opposing:** the upper bound is below −δ.
4. **Negligible:** the interval lies within (−δ, δ).
5. **Inconclusive.**

**Classes for an interaction:**
- **Present (+) or Present (−):** the interval lies entirely above δ, or entirely below −δ.
- **Absent:** the interval lies within (−δ, δ).
- **Inconclusive:** otherwise.

**Attribution.** It is made separately for the genotype (E2 and E3 together) and the relationship (F5). Rule X is one of bearing, placement and arbitration. The label is the first that applies:
1. **Carried by X:** X alone is Principal on every endpoint of the group, and each other rule is Negligible on every endpoint of the group.
2. **Mainly X:** X alone is Principal on every endpoint of the group.
3. **Shared:** two or more rules are Principal or Contributing on every endpoint of the group. The rules are named.
4. **Partly X:** X alone is Principal or Contributing on every endpoint of the group.
5. **Unattributed:** otherwise. The interactions are then reported as the main result.

**Relative orientation.** I_BP's class answers the separate question. Present (+) means that perpendicular fetch and first placement, as in v1, give the higher value.

**Reproduction guard.** If the upper bound of Δ is below Δ_ref/2 on E2 or on E3, the factorial did not reproduce the orientation effect. Attributions are then reported as unreliable, and the founder position and draw keys are examined descriptively.

**Unreached rule.** A world is unreached if it is alive at H with Ḡ < 20,480, as in lattice-size-01. If more than 10% of the living worlds in any cell are unreached, every effect is Inconclusive, because every effect uses every cell. Extinct worlds stay in their cells.

**Secondary (descriptive).**
- **Within-block classes.** The effects, classes and attribution are repeated within each seed block, with the full Δ_ref and δ. The generator seeds add 1,000 for block A and 2,000 for block B.
- **Per-cell means.** Means with 95% intervals over the worlds of each cell, resampled within the cell, for:
  - E1–E3, F5 and F1, and E1 and E2 at t = 4,096;
  - carriers and their share of the living;
  - clusters, largest-cluster share, join ratio and ξ;
  - origins per generation and global losses;
  - `RCCCJD` fetch-source shares from the ledger: living neighbors, own reservation (written and unwritten), other reservations (written and unwritten) and free banks;
  - the extended window and P1–P4;
  - F2, F3, F4, handoff share and maximum depth.

  The primary endpoints use 10,000 resamples and the others 1,000, with generator seeds 20263203 + 100·cell + measure.
- **Secondary effects.** The factorial effects of the same measures, with 1,000 seed resamples and generator seeds 20264203 + measure, without classes.
- **Mirror of the tall strip.** MMM on block A against strip-lattice-01's committed 24 × 96 worlds, the difference of means with 10,000 independent resamples of each set (generator seeds 20265203 + measure). The two differ in founder position and draw keys.
- **Other tables.** Loss starts per cell, with how many were confirmed and renewed, and the provider genotypes of sampled starts.

## Validation checks

Validation runs before any study seed in a new cell and records `results/validation/checks.tsv`.

1. **Frozen sources.** Every file in the `revision.sha256` of lattice-size-01, fetch-renewal-01 and strip-lattice-01 has its recorded digest. These include `kernel/src/vm.cpp` and `vm.hpp`. One exception is allowed: a source study's brief may later have gained a header sentence recording its results. Such a brief must have the recorded digest at the commit that froze its study, and its only change since must be in its "**Agreed" line.
2. **Rule controls.** Fixed programs, substitution off, on 7 × 5 tori (W ≠ H), in all eight cells. Expected values are written from the brief's tables, not computed by the rule under test.
   - **Bearing.** `S>S>S>S>SDS` selects at birth, after one to four turns and after a restart by `D`: E, S, W, N, E, E under R and N, W, S, E, N, N under M. `J` and `>J` jump east and south under R, north and west under M. A parent that turned once (`>RCLD`) places its child east under placement R and north under M; afterwards parent and child face φ_B(E).
   - **Placement.** For each v1 bearing, each placement rule and each of the 16 sets of blocked neighbors, `R` reserves the first free site of the order (N, E, S, W for an east-facing CPU under R; E, N, W, S under M), or nothing.
   - **Arbitration.** Free sites in the interior, on the x = 0 seam, on the y = 0 seam and in the corner. Every pair of neighbor claimants and all four aim directed placement at the site. The winner has the smallest (x, y) under R and the smallest (y, x) under M. The losers have no target and keep PC 0.
   - **Hash.** A fixed world with substitution, age limit and three programs has the same hash at ticks 0 and 512 under the patched all-R build and the reference VM. The eight cells give eight distinct hashes at both ticks.
   - **Observer controls.** Both patched observers reproduce the `--controls` and `--fixtures` output committed by their studies.
3. **Mirror identity.** A hand-built world on 96 × 24 under each cell, and the reflected world on 24 × 96 under the complementary cell. Founders: independent replicators (`R..CLD`, two of them adjacent so that they contest from tick 1); turning replicators (`>R.CLD`, `>>R.CLD`); a reader (`RSCLD`) with donors east and north; a fetcher (`RJD`) with providers east and north; and `RCCCJD` with neighbors east and north. Substitution is off, the age limit is 80, reclamation is retain, placement is first-free. For 4,096 ticks, after every tick, each site must match its reflection: kind, bytes, owner, birth tick, and for a living CPU its bank, source and target reflected, its bearing d as d XOR 1, and its other registers equal. Each cell must record births, jumps, neighbor reads, turns and contested claims.
4. **v1 reproduction.** The all-R build, with `--frames RRR` appended to the command, reproduces committed worlds:
   - lattice-size-01 and fetch-renewal-01 `L24-29941` (24 × 24, validation arguments);
   - strip-lattice-01 `S96x24-32001` (primary, full horizon);
   - strip-lattice-01 validation worlds `S96x24-29941` to `S96x24-29944`.

   For each: the command lines are the committed ones followed by ` --frames RRR`; every decompressed table is identical, with world tables compared without their two timing columns; every other table's gzip bytes are identical; the end and stop hashes are identical.
5. **Identity in every cell.** At seeds 29941–29944, in all eight cells, to tick 65,536:
   - **Population run.** The recorded size is 96 × 24. The bare replay's end hash equals the observed run's. Spatial carriers equal the census count at every main-grid level. Every ordinary fork reproduces its carrier's births; the observer aborts otherwise.
   - **Renewal run.** Its census equals the population census. Its end hash and event digest equal the population run's. Its fetches from living neighbors in `RCCCJD` attempts ending in birth equal the population ledger's. Its replay hash equals its stop hash.
   - **Cells differ.** At each seed the eight end hashes are distinct.
6. **Reverse traversal.** MMM at seed 29941 runs the renewal observer at `-O0` with reverse site traversal. Every table must equal the forward `-O2` run's, excluding the two timing columns.
7. **Analysis.** `analyze.py test` runs end to end on the validation worlds. Its RRR is the validation's own, and its reference scale comes from strip-lattice-01's validation worlds. It is a code test, and its outputs are not interpreted.
8. **Timing.** The full-horizon worlds RRR-32001, MMM-29941 and RMR-29941 record their population and renewal seconds against the committed RRR-32001 world. The report revises the compute estimate from them before the primary run.

## Running order and archiving

- **Workers.** Four workers take worlds from one ordered list: block A, then block B. Within a block, for each pair of consecutive seeds, both seeds in the order RRM, RMR, RMM, MRR, MRM, MMR, MMM. There are 224 worlds. If compute stops early, block A is complete in every cell first.
- **Time limit.** A worker starts a world only if the elapsed time plus 1.25 times the estimate stays within `--deadline`. The estimate is the larger of 1,200 s and the longest completed world. A later call resumes; complete worlds are skipped.
- **Archiving.** Completed worlds are committed in groups of eight and at the end of each call. They are pushed to the working branch only.
- **Failures.** A failed world stops new worlds. Its record is kept as `<world>.failed.txt`.

## Clarifications of the brief

These were settled in implementation, before freezing:

- **Stored bearing.** The brief left to the protocol whether a CPU stores b or φ_B(b). It stores φ_B(b), the direction it uses. `J`, `S` and the observers' bearing columns then need no change, and the census reports the neighbor actually fetched from.
- **Turning under the mirror.** Under bearing frame M, `>` turns b clockwise, so the direction used turns counterclockwise. A reflection reverses handedness; this is what the mirror identity requires.
- **Bearing and placement.** Placement starts from the v1 bearing b, so the bearing frame alone does not change the placement order (transition 2). In MRR, for example, the CPU fetches north and tries north first.
- **No frame column.** The observers' tables gain no frame column, so that all-R tables can match v1's byte for byte. The frame is in each world's command line and name.
- **Byte for byte.** Decompressed tables are identical, with the two timing columns of each world table excluded. The gzip bytes of every other table must also be identical; strip-lattice-01 recorded this only as information.
- **RRR worlds.** The primary analysis uses the committed strip-lattice-01 96 × 24 worlds. Their recomputed endpoints are checked against its committed table.
- **Reference scale.** Δ_ref is recomputed at full precision from the committed worlds and checked against the orientation table. The margins use |Δ_ref|; Δ_ref is positive on every primary endpoint in the committed table.
- **Attribution ties.** "Mainly X" and "Carried by X" need a single rule that is Principal on every endpoint of the group. If two or more rules are, the label is Shared.
- **Bootstrap with undefined values.** "Each seed carrying its eight cells" is implemented by drawing seed indices. A cell mean uses only the drawn seeds where the endpoint is defined.
- **Within-block classes.** They use the full Δ_ref and δ, as strip-lattice-01's block classes used the full margins.
- **Source briefs.** After strip-lattice-01 ran, commit df6cd0b added a sentence linking its results to the header of `docs/research/strip-lattice-rq.md`, a file that study froze. No code or rule changed. Check 1 therefore verifies the frozen brief from history and confines the later change to the header line.
- **Validation additions.**
  - **Observer controls.** The patched observers reproduce the source studies' committed controls and fixtures.
  - **Validation-length RRR.** The four RRR validation worlds are checked against strip-lattice-01's committed 96 × 24 validation worlds.
  - **Distinct cells.** The eight cells' end hashes differ at each validation seed.
  - **Timing.** Two full-horizon worlds in mirrored cells.

## Disclosures before freezing

- **Development checks.** The rule controls and the mirror harness were run during development, and all checks passed. To test their power, three deliberate faults were each compiled into a scratch copy of the patched VM:
  - exchanging the reference and mirrored arbitration keys: 32 rule controls failed, and the mirror identity held, since the fault is itself symmetric;
  - turning the stored bearing directly, without the frame: 12 rule controls failed, and the mirror identity failed in all 8 cells;
  - starting placement from the stored bearing instead of b: 52 rule controls failed, and the mirror identity failed in all 8 cells.

  None of these faults is in the frozen files.
- **Development worlds.** To debug the analysis, the 32 validation-length worlds (seeds 29941–29944, all eight cells, 2¹⁶ ticks) were run once before validation, and `analyze.py test` was run on them. These worlds end near Ḡ 1,500, against 16,384 in the primary window, so their values do not estimate the primary endpoints. The analysis ran without error and was not changed afterwards. Its printed effects, classes and attributions were seen; no rule was set or changed after they were seen. Validation deletes and reruns these worlds.
- **Full-horizon validation worlds.** MMM-29941 and RMR-29941 run to the full horizon at a validation seed, for timing. Their values are visible in the validation record. The rules were agreed in the brief before any world ran.
- **RRR-32001.** The v1 reproduction reruns a committed study world whose values strip-lattice-01 already reported.
- **Reference values.** Δ_ref and the margins were derived from the committed tables when the brief was written.
- **No new study world.** No study seed (32001–32032) was run in any new cell before freezing.
