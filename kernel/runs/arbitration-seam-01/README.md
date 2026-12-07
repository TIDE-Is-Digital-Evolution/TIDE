# Is it the arbitration key's order or its seam?

**Status: validation in progress; primary run not started.** No study seed (32001–32032) has run in any new cell. This record will report the results when the primary run is complete.

[Research brief](../../../docs/research/arbitration-seam-rq.md) · [Frozen protocol](protocol.md) · [Validation checks](results/validation/checks.tsv)

## Question

In directional-rules-01, mirroring v1's arbitration key alone removed the fetch-requiring genotype `RCCCJD` from the 96 × 24 strip, as transposing the strip had done ([results](../directional-rules-01/README.md)). The key does two things:
- In the interior it orders contested claims by placement direction: east first, then north, south, west.
- On the torus seam it reverses some of those comparisons, because a coordinate key cannot wrap.

That study does not separate the two. This study replaces the key with a **rank form** that keeps the interior order at every site and has no seam. It asks how much of the orientation effect remains without the seam. It is a diagnostic under the stage 3 gate and tests no prediction of the composition account.

## Design

- **Rank form.** A contested site goes to the claim whose direction, from claimant to site, comes first in E, N, S, W. Under the mirrored arbitration frame the order is N, E, W, S. A torus narrower than 3 in either direction is refused.
- **Cells at 96 × 24.**
  - RRR-key and MMM-key are the committed worlds of strip-lattice-01 and directional-rules-01.
  - RRR-rank and MMM-rank are new, on seeds 32001–32032.
- **Square check.** A 24 × 24 rank cell, L24-rank, on the same seeds, compared with the committed 24 × 24 and 64 × 64 worlds of lattice-size-01 and fetch-renewal-01.
- **Worlds.** 96 new worlds, block A (32001–32016) first.
- **Fixed rules.** As in directional-rules-01: read_fetch access, retain reclamation, 20,000 ppm copy substitution, age limit 80, first-free placement, horizon 2²² ticks, founder `R..CLD` at (W/4, H/2).
- **Fork.** `vm.hpp.patch` and `vm.cpp.patch` apply after directional-rules-01's patches to build-directory copies of the reference VM. Under the coordinate form, the fork reproduces directional-rules-01 byte for byte. The reference kernel and the earlier studies are unchanged.
- **Observers.** The frozen observers of lattice-size-01 and fetch-renewal-01 with directional-rules-01's `--frames` option, compiled against the fork. Their only further change is an `--arbitration key|rank` option.
- **Primary endpoints.** E2 at t = 1,024, E3 and fetch-dependent births per generation (F5).
- **Analysis.**
  - Δ_rank is the orientation effect without the seam, RRR-rank − MMM-rank.
  - S, the seam's share, is Δ_key − Δ_rank.
  - Each gets a seed-resampled bootstrap interval and a class judged against a quarter and a half of the committed orientation difference Δ_ref.
  - An attribution rule names the seam, the order and extent, both or neither.

| Endpoint | Δ_ref (96 × 24 − 24 × 96, block A) | δ = Δ_ref / 4 | Δ_key (RRR − MMM, key) |
| --- | ---: | ---: | ---: |
| E2 | 0.7602 | 0.1901 | 0.7372 |
| E3 | 0.7946 | 0.1987 | 0.7781 |
| F5 | 195.4 | 48.85 | 195.1 |

## Files

| File | Contents |
| --- | --- |
| `vm.hpp.patch`, `vm.cpp.patch` | The rank form in the VM |
| `population.cpp.patch`, `renewal.cpp.patch` | The `--arbitration` option for the two observers |
| `controls.cpp` | Rule controls written from the brief's tables, and the mirror and translation harnesses |
| `Makefile` | Builds the fork, the observers and the controls into `kernel/build/arbitration-seam/` |
| `run.py` | Validation, freezing and the primary run |
| `analyze.py` | Quantities, classes, attribution, square check and descriptive tables |
| `revision.sha256` | Digests of the frozen files, including the source studies' frozen files |
| `results/validation/` | Validation worlds, controls and checks |
