# Which directional rule makes strip orientation matter?

**Status: protocol frozen, validation passed (2026-12-03), primary run not started.** No study seed (32001–32032) has run in any new cell. This record will report the results when the primary run is complete.

[Research brief](../../../docs/research/directional-rules-rq.md) · [Frozen protocol](protocol.md) · [Validation checks](results/validation/checks.tsv)

## Question

In strip-lattice-01, the fetch-requiring genotype `RCCCJD` persisted on the 96 × 24 strip and not on its 24 × 96 transpose, which has the same number of sites ([orientation check](../strip-lattice-01/README.md#orientation-check-descriptive)). A transposed torus differs only through the kernel rules that tell east–west from north–south. v1 has three:
- the **bearing** that `J` and `S` use;
- the **placement** order that `R` tries;
- the **arbitration** key for contested claims.

This study mirrors each rule across the diagonal (north ↔ east, south ↔ west), alone and in combination, at 96 × 24. It asks which mirrored rule removes the persistence. It is a diagnostic under the stage 3 gate and tests no prediction of the composition account.

## Design

- **Cells.** A 2 × 2 × 2 factorial. Each rule has a reference frame R (v1) or a mirrored frame M. Cell names give the frames in the order bearing, placement, arbitration. RRR is v1. MMM is v1's 24 × 96 strip seen in a mirror, apart from the founder's position and the random draws.
- **Worlds.** RRR uses strip-lattice-01's 32 committed 96 × 24 worlds. The seven new cells run on seeds 32001–32032, 224 worlds in all, block A (32001–32016) first.
- **Fixed rules.** As in strip-lattice-01: read_fetch access, retain reclamation, 20,000 ppm copy substitution, age limit 80, first-free placement, horizon 2²² ticks, founder `R..CLD` at (24, 12).
- **Fork.** `vm.hpp.patch` and `vm.cpp.patch` add the three frames to build-directory copies of the reference VM. With every frame R, the fork reproduces v1 byte for byte. The reference kernel and the earlier studies are unchanged.
- **Observers.** The frozen observers of lattice-size-01 and fetch-renewal-01, compiled against the fork. Their only change is a `--frames` option.
- **Primary endpoints.** E2 at t = 1,024, E3 and fetch-dependent births per generation (F5).
- **Analysis.** Main effects and interactions with seed-resampled bootstrap intervals. Classes are judged against a quarter and a half of the committed orientation difference Δ_ref. An attribution rule names the rule or rules that carry the effect, and a reproduction guard checks that RRR − MMM recovers it.

| Endpoint | Δ_ref (96 × 24 − 24 × 96, block A) | δ = Δ_ref / 4 |
| --- | ---: | ---: |
| E2 | 0.7602 | 0.1901 |
| E3 | 0.7946 | 0.1987 |
| F5 | 195.4 | 48.85 |

## Validation

All 734 checks passed at revision 88ae5c3 (*executed run*; [checks](results/validation/checks.tsv)). The checks, in brief:
- **Rule controls.** Fixed programs on 7 × 5 tori, in all eight cells, matched tables written from the brief. They tested the bearing at birth, after turns and after a restart, the jump direction, the placement order for every bearing and every set of blocked neighbors, and the arbitration winner in the interior, on both seams and in the corner.
- **Mirror identity.** Each cell on 96 × 24 equalled its complementary cell on 24 × 96, reflected, at every one of 4,096 ticks. All eight cells exercised births, jumps, neighbor reads, turns and contested claims.
- **v1 reproduction.** With every frame R, the fork reproduced six committed worlds byte for byte: their tables, archives and hashes. These were lattice-size-01's and fetch-renewal-01's L24-29941, strip-lattice-01's primary S96x24-32001 at the full horizon, and its four 96 × 24 validation worlds. The fork's hash of a fixed test world equalled the reference VM's.
- **Every cell.** At seeds 29941–29944, the bare and observed replays ended with the same hash. The spatial carriers equalled the census, and the renewal observer agreed with the population observer. The eight cells ended with eight distinct hashes. A reverse-traversal run at -O0 gave the same tables.
- **Source files.** Every file frozen by the three source studies matched its digest, with one documented exception: strip-lattice-01's brief gained a sentence linking its results after that study ran. Its frozen version is verified from history, and the later change is confined to its header line ([protocol](protocol.md#clarifications-of-the-brief)).
- **Analysis.** `analyze.py test` ran end to end on the validation worlds. Its outputs are a code test and are not interpreted.

## Compute

The full-horizon validation worlds took 1,393–1,456 s each with four workers running, against 1,180 s for the committed RRR-32001 world. Allowing 1,400–1,600 s per world, since cells may differ in speed, four workers need:

| Set | Worlds | Wall time | CPU-hours |
| --- | ---: | ---: | ---: |
| Seven new cells, 32 seeds | 224 | ≈ 22–25 h | ≈ 87–100 |
| Block A only | 112 | ≈ 11–13 h | ≈ 44–50 |

This is above the brief's estimate of 13–19 h, which assumed strip-lattice-01's world times.

## Files

| File | Contents |
| --- | --- |
| `vm.hpp.patch`, `vm.cpp.patch` | The three frames in the VM |
| `population.cpp.patch`, `renewal.cpp.patch` | The `--frames` option for the two observers |
| `controls.cpp` | Rule controls written from the brief's tables, and the mirror-identity harness |
| `Makefile` | Builds the fork, the observers and the controls into `kernel/build/directional-rules/` |
| `run.py` | Validation, freezing and the primary run |
| `analyze.py` | Effects, classes, attribution and descriptive tables |
| `revision.sha256` | Digests of the frozen files, including the source studies' frozen files |
| `results/validation/` | Validation worlds, controls and checks |
