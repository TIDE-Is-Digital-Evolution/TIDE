# Project instructions

## Purpose

TIDE (TIDE Is Digital Evolution) is a digital-life kernel driven by basic rules. Execution, replication, spatial interaction, and resource constraints are the subject of study. The kernel is written in C++.

Research comes first: the project aims to contribute to the study of open-ended evolution, with results others can replay. See the [roadmap](docs/roadmap.md) for stages, the performance line, and the literature search plan.

Upper layers (phenotype naming, cards, controller seats, narrative, web UI) are out of scope until the kernel is established. Do not add them, and do not let their vocabulary shape kernel rules.

## Current stage

The [current research direction](docs/roadmap.md#current-focus-in-the-reference-vm) is agreed: can an ecological relationship persist across turnover of its original participants, and does the relationship itself change population-level evolutionary dynamics, beyond the effects of access permissions? Start in the reference VM and test predictions of persistence and failure before considering kernel expansion. The [untreated renewal follow-up](kernel/runs/natural-renewal-02/findings.md) found 31 starts in 29 of 5,300 new worlds and no renewals. No population-effect intervention is agreed.

Literature reading is complete for the first round. The first research question is selected, and its first stage has a [stage report](docs/research/neighbor-dependence-results.md) and a [summary of results, open lines and compute](docs/research/first-stage-summary.md). The [v1 contract](docs/r0-kernel-contract.md), single-threaded C++ reference and fixed-program assays are in place under `kernel/`. In the tested fields, descendants evolved heritable dependence on neighbor instruction fetch and, separately, on neighbor data reads. The dependent families were short-lived. In untreated long runs no confirmed descendant born after its first carrier's death kept a changed program. A [renewal study](kernel/runs/natural-renewal-01/README.md) found no spontaneous renewal of a copying relationship in 1,024 untreated worlds and traced where its seven starting families stopped. The second-stage research question is agreed: does neighbor access change long-term evolutionary dynamics ([brief](docs/research/access-dynamics-rq.md))? Its runs are recorded in [access-dynamics-01](kernel/runs/access-dynamics-01/README.md). Under the preregistered rules, reads plus fetch raised Bedau's mean new activity over self-only access. No MODES endpoint differed in any comparison, and the read-only and fetch-added comparisons were inconclusive. A fetch-requiring genotype appeared in the persistence-filtered sets only transiently at 32 × 32. In a descriptive 64 × 64 check with a longer filter, it was established in all eight full-access worlds. The third research question is agreed: does retaining dead code, rather than clearing it, change long-term evolutionary dynamics under neighbor access ([brief](docs/research/dead-code-rq.md))? Its runs are recorded in [dead-code-01](kernel/runs/dead-code-01/README.md). Under the preregistered rules, retaining dead code changed no primary endpoint, and both claims were inconclusive. Of the mechanism endpoints, only M2 differed: retain had fewer substitution-free births with a new genotype in both arms. By the rule this counts against raw material, so the pattern was neither. A post hoc replay traced most of the empty excess to offspring made entirely of zero bytes, copied from cleared reservations. The access study's P4 result replicated on new seeds. Descriptively, the fetch-requiring genotype was established in more retain than empty worlds, at 32 × 32 and in a 64 × 64 check. No genotype required residue directly. The fetch-requiring genotype was transient at 32 × 32 and established at 64 × 64. An agreed scale control changes only the lattice size, to test whether this comes from size or from the filter length changed with it ([brief](docs/research/lattice-size-rq.md)). Its runs are recorded in [lattice-size-01](kernel/runs/lattice-size-01/README.md). Under the preregistered rules, size alone changed every primary endpoint, and the attribution rule assigned the difference to size, not filter length. `RCCCJD` passed the t = 1,024 filter in 4 of 32 worlds at 24 × 24 and 31 of 32 at 64 × 64, with most of the rise between 48 and 64. None of the descriptive patterns (supply-like, smooth, pattern-like) met its criterion. The agreed fetch-renewal question asked whether the relationship between a confirmed `RCCCJD` executor and its living fetch provider is renewed across turnover of both, in the lattice-size-01 worlds ([brief](docs/research/fetch-renewal-rq.md)). Its runs are recorded in [fetch-renewal-01](kernel/runs/fetch-renewal-01/README.md). Under the preregistered rules, 11–15% of confirmed starts were renewed at least once within 1,296 ticks, and renewal at depth ≥ 1 and ≥ 2 rose with size. The provider-continuity excess over a neighbor null was small and positive, and its size trend was inconclusive. Most providers were `RCCCJD` relatives, and no start next to a global loss was renewed. A lineage-shuffle control, added afterwards, redrew each later provider among the executor's living same-genotype neighbors. Under its preregistered rules, renewal at depth ≥ 1 and ≥ 2 exceeded that null, by 0.022 and 0.012. The null alone reproduced about 83% and 66% of the observed fractions. Stage 2 is closed with the verdicts of its [decision report](docs/research/relationship-renewal-decision.md). After a [strategic review](docs/research/strategic-review.md), the agreed stage 3 test asked whether the composition account predicts where `RCCCJD` and its fetch relationship persist on strip lattices with the same number of sites as tested squares ([brief](docs/research/strip-lattice-rq.md)). Its runs are recorded in [strip-lattice-01](kernel/runs/strip-lattice-01/README.md). Under the preregistered rules, both verdicts were Not supported. Every wide strip kept `RCCCJD` above its same-N square, beyond it at 96 × 24 on E2, E3 and fetch-dependent births per generation, and beyond it at 128 × 32 on that birth rate. The transposed 24 × 96 check kept it near the small-square level, so orientation was flagged and the classification holds for wide strips only. Neither rival label held, renewal per start was inconclusive, and no loss start was renewed. Post hoc, the east–west side, along which `RCCCJD` fetches, mattered more than the north–south side. By the stage 3 gate the account must be revised or narrowed before any further stage 3 run; no revision is agreed. A [literature search on habitat shape](docs/research/habitat-shape-prior-work.md) found no study that varies aspect ratio at a fixed number of sites. The user then chose to separate the kernel's directional rules with study-local forks first. The agreed [directional-rules brief](docs/research/directional-rules-rq.md) mirrors the bearing, placement and arbitration rules one at a time across the diagonal, in a 2 × 2 × 2 factorial at 96 × 24, to find which rule carries the orientation effect. Its runs are recorded in [directional-rules-01](kernel/runs/directional-rules-01/README.md). Under the preregistered rules, the genotype endpoints were attributed Partly to arbitration and fetch-dependent births Mainly to arbitration, and the reproduction guard held. Mirroring the arbitration key alone removed `RCCCJD` as the transpose did. Mirroring the bearing kept it present but rarely persistent, and placement made no detectable difference. The key orders interior contests by placement direction and has a seam on the torus; the study does not separate the two. No revision of the account is agreed. The user then chose to separate the key's directional order from its seam with study-local forks. The agreed [arbitration-seam brief](docs/research/arbitration-seam-rq.md) replaces the key with a rank form that keeps its interior order and removes its seam, at 96 × 24 in both orientations, with a 24 × 24 check. Its runs are recorded in [arbitration-seam-01](kernel/runs/arbitration-seam-01/README.md). The exploratory substrate under `experiments/physub/` is paused at v31. The pool and chain experiments `experiments/template-pool-01`, `template-persistence-01`, `chain-structure-01` and `chain-residence-01` use separate models and are not linked to the first question.

Decided:

- Research is the first priority. Build the C++ kernel first; consider upper layers afterwards.
- Start the kernel fresh under an agreed contract rather than evolving the earlier prototype.
- Study evolution after a supplied ancestor first. Emergence of replicators from random programs is a separate, later experiment with its own acceptance criteria.
- The first research question is whether descendants of an independently reproducing ancestor can evolve a heritable dependence on reading a neighbor's data or fetching its instructions. Evaluate the two channels separately. See the [RQ brief](docs/research/neighbor-dependence-rq.md).
- The second research question is whether the neighbor access permission (own body only, neighbor data reads, or neighbor reads plus instruction fetch) changes a population's long-term evolutionary dynamics from the same ancestor, with every other rule fixed. It is measured with Bedau's activity statistics and a neutral shadow, and with the MODES metrics after a persistence filter, under the preregistered windows, endpoints and interpretation rules of the [brief](docs/research/access-dynamics-rq.md). The six-byte genome caps complexity, so the question compares dynamics and does not test open-ended growth.
- The third research question is whether retaining the bytes of the dead (`retain`) rather than clearing them (`empty`) changes long-term evolutionary dynamics from the same ancestor, with every other rule fixed. It runs in the read and read_fetch arms with a self-retain reference, uses the access question's endpoints and rules for claims D1 (read) and D2 (read_fetch), and tests two outcome patterns, mutation buffering and raw material, on preregistered mechanism endpoints M1–M5. A residue-cleared fork, using analysis-only kernel hooks, classifies residue-requiring genotypes. See the [brief](docs/research/dead-code-rq.md).
- The scale control asks whether the lattice side length alone, at 24, 32, 48 and 64 with every other rule, the seed list, the timepoints, the filter lengths and the loss rule fixed, changes whether the fetch-requiring genotype `RCCCJD` is established and persists in the read_fetch-retain cell. Its primary endpoints are establishment and persistence at fixed filters t = 1,024 and t = 4,096 and filter-free presence, tested by Spearman permutation tests with Holm correction, with an attribution rule that separates size from filter length. Finite-population and spatial-pattern explanations are descriptive outcome patterns. See the [brief](docs/research/lattice-size-rq.md).
- The fetch-renewal question asks whether, in the lattice-size-01 read_fetch-retain worlds, the relationship between a confirmed `RCCCJD` executor and the living neighbor it fetches from is renewed across turnover of both roles by same-genotype material descendants of both, and whether renewal changes with lattice size. Its primary endpoints are the fractions of sampled starts renewed at depth ≥ 1 and ≥ 2 within a 1,296-tick follow horizon and a provider-continuity excess over a neighbor null, tested by Spearman permutation tests with Holm correction at all four sizes. Generic and kin provision are descriptive outcome patterns, and whether dependence is on the provider's bytes or its execution is out of scope. See the [brief](docs/research/fetch-renewal-rq.md) and [protocol](kernel/runs/fetch-renewal-01/protocol.md).
- Stage 2 of the current direction is closed (2026-12-01) with the verdicts of the [decision report](docs/research/relationship-renewal-decision.md). Renewal of the fetch relationship was observed and sometimes repeated, but is mostly kin composition. Renewal of a copying relationship was not observed without a supplied partner. No population effect can be attributed to renewal, because none was tested; this is inconclusive, not evidence of no effect. A strategic review comes before any stage 3 compute.
- The stage 3 test (agreed 2026-12-01) asks whether, at a fixed number of sites, `RCCCJD` and its fetch relationship persist on wide strips (48 × 12, 96 × 24, 128 × 32) as in the square with the same N, as the composition account predicts, rather than following the strip's short or long side. In the read_fetch-retain cell with the lattice-size-01 seeds, each strip is classified against its same-N square and a rival square by a comparative bootstrap rule with a margin of a quarter of their gap. The primary endpoints are E1 and E2 at t = 1,024, E3, fetch-dependent birth records per generation and renewal at depth ≥ 1, with a loss check. A transposed 24 × 96 check on half the seeds is descriptive. The kernel and earlier studies are unchanged. See the [brief](docs/research/strip-lattice-rq.md).
- The directional-rules study (agreed 2026-12-03) is a diagnostic under the stage 3 gate and tests no prediction of the composition account. In the read_fetch-retain cell at 96 × 24, with study-local forks of the VM, it gives each directional rule a reference or mirrored frame (north ↔ east, south ↔ west): the bearing used by `J` and `S`, the placement order and the arbitration key. The seven new cells run on seeds 32001–32032, the committed strip-lattice-01 96 × 24 worlds form the all-reference cell, and the all-reference fork must reproduce v1 byte for byte. Its primary endpoints are E2 at t = 1,024, E3 and fetch-dependent births per generation. Main effects and interactions get seed-resampled bootstrap intervals, classes against a quarter and a half of the committed orientation difference, an attribution rule and a reproduction guard. See the [brief](docs/research/directional-rules-rq.md).
- The arbitration-seam study (agreed 2026-12-07) is a diagnostic under the stage 3 gate and tests no prediction of the composition account. With a study-local fork applied after directional-rules-01's, it replaces v1's arbitration key by a rank form: a contested site goes to the claim whose direction, from claimant to site, comes first in the order E, N, S, W (N, E, W, S under the mirrored frame), which keeps the key's interior order and removes its seam on the torus. Cells RRR-rank and MMM-rank run at 96 × 24 on seeds 32001–32032, with the committed strip-lattice-01 and directional-rules-01 worlds as the key cells, and a secondary 24 × 24 rank cell is compared with the committed 24 × 24 and 64 × 64 worlds. Under the coordinate form the fork must reproduce directional-rules-01 byte for byte. Its primary endpoints are E2 at t = 1,024, E3 and fetch-dependent births per generation. The orientation effect without the seam (Δ_rank) and the seam's share (S) get seed-resampled bootstrap intervals, classes against a quarter and a half of the committed orientation difference, and an attribution rule. See the [brief](docs/research/arbitration-seam-rq.md).
- Ecological labels and classifications must not influence physical behavior. Kernel state carries no role, shield, or host fields; relationships such as parasitism are diagnosed in analysis only.
- The first kernel is a local address-based VM: each individual owns its CPU, and readable regions, writable allocations, and instruction-fetch permissions are explicit. A bound-reaction model is a possible later kernel or comparison, not the first one. See [kernel notes](docs/tierra-stringmol-kernel-notes.md).
- If instruction-fetch permission denies a cross-site jump, the caller spends one instruction attempt and continues at its next local instruction. See the [worked jump](docs/r0-worked-birth.md#denied-cross-site-jump).
- Copying moves a byte from a read pointer to a write pointer. A program can direct the read pointer at any region its permissions allow, including a neighbor's.
- Allocation occupies public lattice space before division, so competition for space happens during replication.
- The default update is two-phase and synchronous: execute, then resolve conflicts by a deterministic rule. Sequential random-order update is a planned CPU-only comparison mode.
- GPU acceleration comes after the rules stabilize and must be cross-platform. The single-threaded CPU implementation is the reference that other backends must match by state hash.

Reference settings for the first pilot are versioned in the contract. Future experiments can vary one mechanism at a time.

- One program per site; addresses are a neighbor direction plus an offset.
- A program writes only to its own allocation; reading and instruction fetch may reach neighbors.
- Death leaves the code bytes in place as unowned memory that others can read and fetch but that no longer executes itself.
- CPU time slices are the only cost. Per-byte upkeep and length-based division costs are deferred comparison variables.

The v1 baseline uses next-tick newborns, coordinate arbitration and complete write coverage at division. Failed copies advance only the PC. Supported variations include boundary, placement, reclamation, age limit, access and copy-substitution rate. See the [contract](docs/r0-kernel-contract.md) for every transition and the [pilot protocol](kernel/runs/pilot-01/protocol.md) for its generation threshold, horizon and seed budget.

Open questions include how often fetch dependence survives genomic change in independently sampled field pedigrees, whether a changed program can persist beyond its first carrier without a supplied partner, whether untreated families can renew a copying relationship, whether dependence is on a provider's bytes or on its ongoing execution, why the fetch-requiring genotype fared better when dead code was retained, and why, at a fixed number of sites, it persists more on wide strips and less on a tall one. That orientation effect was traced mainly to the arbitration key, with the fetch direction as a partner; whether the key acts through its directional priority or its seam, and whether an isotropic key would also change the size effect on squares, are open.

Do not present an open item or a candidate design as an agreed requirement. Move an item to "Decided" only after the user agrees to it.

## Repository layout

| Path | Contents |
| --- | --- |
| `docs/` | Roadmap, literature review, mechanism notes, and design discussion |
| `docs/references/` | Reference index and cache manifest; PDF files are local only |
| `kernel/` | C++ reference VM, fixed-program assays, pilot runner and replay records |
| `experiments/physub/` | Exploratory physics-like substrate in C++ (not the kernel); provisional rules, tests, probes, replay viewer, run job lists |
| `prototype/` | Earlier exploratory prototype; local only, not tracked |

`prototype/` is a behavioral reference, not a starting point. Its instruction set, role labels, and upper layers carry no authority over the new kernel. Links from `docs/` into `prototype/` resolve only in a working copy that has it.

`experiments/` code is tracked for reproducibility and remote development. Its rules are provisional experiment configuration and carry no authority over the kernel contract. Build and test `experiments/physub/` with CMake (3.20+, C++20):

```sh
cmake -S experiments/physub -B experiments/physub/build
cmake --build experiments/physub/build -j
ctest --test-dir experiments/physub/build --output-on-failure
```

See `experiments/physub/README.md` for running experiments and replaying results.

Build and test the reference kernel with a C++20 compiler and Make from the repository root.

```sh
make -C kernel all test
```

See the [pilot record](kernel/runs/pilot-01/README.md) for commands to replay a field run, audit its ancestry and fork the focal permission.

## Language

Use English for project documentation, code comments, identifiers, commit messages, and other repository artifacts. Conversation replies may follow the user's language preference.

## Research sources

Cache openly accessible research PDFs in `docs/references/pdf/` and read the local copy before downloading again. Keep original PDF bytes, and record the source URL, version, retrieval date, page count, and SHA-256 in `docs/references/manifest.json`.

The repository is public. PDF files are ignored by git and must not be committed; the manifest and reference index are the tracked record. To restore a missing PDF, download it from the manifest's source URL and verify its SHA-256.

Link research notes to cached PDFs and retain their original online sources in the reference index. Distinguish published articles, preprints, and technical specifications. Separate source findings, code observations, and proposed experiments; do not present a candidate design as an agreed requirement.

## Kernel changes

Settle a rule in discussion before implementing it. State each rule as an explicit transition with defined effects on failure.

Hard acceptance criteria for kernel changes:

- Instruction semantics: every instruction has a specified effect, including on invalid operands and failed operations.
- Resource accounting: every unit of each conserved quantity is traceable to a source and a sink.
- Locality: an individual's effects stay within its defined neighborhood and permissions.
- Deterministic replay: the same seed and configuration reproduce the same state, bit for bit.

Treat scheduling, boundaries, placement, reclamation, and mutation as experimental variables with named configuration, not as fixed implementation details.

## Experiments

Disable mutation and use small fixed programs when checking what the instruction set can express. Change one mechanism per experiment.

Report every run, including stagnation and extinction, alongside survivors. Record the seed, configuration, and kernel revision needed to replay a result. State whether a claim comes from a source, from code inspection, or from an executed run.

## Commits

Format: `<type>(scope): <summary>`, with `scope` optional. Write the summary in English, imperative mood, without a trailing period. Common types: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`.
