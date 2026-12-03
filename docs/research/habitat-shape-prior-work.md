# Habitat shape at a fixed area: prior work

Updated: 2026-12-03.

**Status.** This is a bounded literature search, made after [strip-lattice-01](../../kernel/runs/strip-lattice-01/README.md) was reported. It fills the gap the [strip-lattice brief](strip-lattice-rq.md) left open under decision 10. No experiment was run, and nothing here is agreed.

How to read it:
- *Source*: stated in a cited work. Page numbers are one-based PDF pages of the cached copy.
- *Derived*: an argument made here from definitions, not from a source or a run.
- *Code inspection*: read from the [kernel contract](../r0-kernel-contract.md).
- *Assessment*: a judgment made here.

## Summary

- **No direct precedent was found.** No source read or found here varies the aspect ratio of a periodic lattice at a fixed number of sites in a digital-evolution or spatial-replicator model. The 1994 Avida paper defined an N × M torus but reported only square ones. This is "not found" within a bounded search, not "does not exist".
- **In ecology, the shape effect at a fixed area is an edge effect.** Elongated habitat loses more individuals to hostile surroundings, so compact shapes persist better (Bevers and Flather 1999; Roques and Hamel 2007). A homogeneous torus has no edge, so this mechanism cannot explain the strip results (*derived*).
- **Directional dispersal also acts through a boundary.** In streams, flow in one direction raises the critical domain length. Above a critical speed, no finite domain can support a population (Lutscher, Pachepsky and Lewis 2005). The losses occur at the downstream end, which a torus does not have.
- **A transposed torus differs only under anisotropic rules** (*derived*). If every rule is unchanged when the two axes are swapped, a W × H torus and its H × W transpose are the same system. The difference between 96 × 24 and 24 × 96 therefore needs a rule that distinguishes east–west from north–south. The kernel has three (*code inspection*).
- **Anisotropic lattice systems need two lengths, not one.** In the driven lattice gas, finite-size scaling holds only at a fixed *anisotropic* aspect ratio, in which the length along the drive grows faster than the length across it (Caracciolo et al. 2001). This is a physics analogy, not an evolutionary result. It suggests that comparing worlds by N alone should not be expected to work under anisotropic rules.
- **Orientation of interaction relative to placement can change selection.** On a directed cycle, the condition for a game strategy to invade depends on whether an individual interacts with the neighbor it places offspring into or with the other one (Lieberman, Hauert and Nowak 2005). For constant fitness, by contrast, every circulation, including a regular lattice of any shape, has the well-mixed fixation probability.

## Search

Run on 2026-12-03 by one searcher, with a general web search and direct reads of downloaded PDFs. No bibliographic database was queried. Fifteen topic queries, one in extended mode, plus three citation checks:

1. Habitat shape at a fixed area, elongated versus compact patches.
2. Stepping-stone coalescence on rectangular tori; crossover between one and two dimensions.
3. Avida world geometry and grid shape.
4. Contact process on strips of finite width.
5. Directional dispersal, advection and the drift paradox, on periodic domains.
6. Spatial evolutionary games on rectangular or quasi-one-dimensional lattices.
7. Microcosm experiments comparing habitat shapes of equal area.
8. Anisotropic finite-size scaling and aspect ratio in driven lattice gases.
9. Holyoak 2000, patch arrangement in protist microcosms.
10. Voter-model consensus time on rectangular tori.
11. Replicator–parasite spiral waves in narrow strips.
12. Bevers and Flather 1999.
13. Evoloops and space size.
14. Lieberman, Hauert and Nowak 2005, the isothermal theorem and directed graphs.
15. Extended: lattice aspect ratio at a fixed number of sites and species persistence.
16. Anisotropic dispersal, habitat orientation and coexistence.

Queries 2, 3, 6, 7, 10, 11 and 15 returned no study that varies aspect ratio at a fixed number of sites.

## Sources read

Seven PDFs were cached locally and recorded in the [manifest](../references/manifest.json). They are not committed.

| ID | Source | Version | Read |
| --- | --- | --- | --- |
| BF99 | Bevers, M. and Flather, C. H. *Numerically exploring habitat fragmentation effects on populations using cell-based coupled map lattices.* [Local cache](../references/pdf/bevers-flather-1999-habitat-fragmentation-coupled-map-lattices.pdf) · [Source](https://research.fs.usda.gov/download/treesearch/23813.pdf) | Published article, Theoretical Population Biology 55:61–76 (1999) | Abstract; patch-shape experiment, p. 5 |
| RH07 | Roques, L. and Hamel, F. *Mathematical analysis of the optimal habitat configurations for species persistence.* [Local cache](../references/pdf/roques-hamel-2007-optimal-habitat-configurations.pdf) · [Source](https://www.i2m.univ-amu.fr/perso/francois.hamel/rh.pdf) | Author manuscript of Mathematical Biosciences 210:34–59 (2007) | Pp. 1–4, 9 |
| LPL05 | Lutscher, F., Pachepsky, E. and Lewis, M. A. *The effect of dispersal patterns on stream populations.* [Local cache](../references/pdf/lutscher-pachepsky-lewis-2005-dispersal-stream-populations.pdf) · [Source](https://ualberta.scholaris.ca/bitstreams/180be11c-7f4d-4c8d-b8c1-2b8530ab3125/download) | Published article, SIAM Review 47:749–772 (2005), repository copy | Pp. 1–3, 5–6, 10 |
| CD02 | Cox, J. T. and Durrett, R. *The stepping stone model: new formulas expose old myths.* [Local cache](../references/pdf/cox-durrett-2002-stepping-stone-torus.pdf) · [Source](https://sites.math.duke.edu/~rtd/SS/AAP091.pdf) | Published article, Annals of Applied Probability 12:1348–1377 (2002), author-hosted | Abstract and introduction |
| C01 | Caracciolo, S., Gambassi, A., Gubinelli, M. and Pelissetto, A. *Finite-size critical behavior of the driven lattice gas.* [Local cache](../references/pdf/caracciolo-et-al-2001-driven-lattice-gas-finite-size-v1.pdf) · [Source](https://arxiv.org/pdf/cond-mat/0106221v1) | Preprint, arXiv:cond-mat/0106221v1 (2001); a later version is in J. Stat. Phys. 115:281–322 (2004) | Pp. 1–2, 7, 11 |
| LHN05 | Lieberman, E., Hauert, C. and Nowak, M. A. *Evolutionary dynamics on graphs.* [Local cache](../references/pdf/lieberman-hauert-nowak-2005-evolutionary-dynamics-graphs-manuscript.pdf) · [Source](https://legacy-www.math.harvard.edu/archive/153_fall_04/Additional_reading_material/evolutionary%20graph%20theory.pdf) | Author manuscript of Nature 433:312–316 (2005) | Pp. 3, 5–6 |
| AB94 | Adami, C. and Brown, C. T. *Evolutionary learning in the 2D artificial life system "Avida".* [Local cache](../references/pdf/adami-brown-1994-avida-evolutionary-learning-v1.pdf) · [Source](https://arxiv.org/pdf/adap-org/9405003v1) | Preprint, arXiv:adap-org/9405003v1, of Artificial Life IV (1994) | Full text |

## Findings

### Edges make compact patches better

- **BF99** (*source*). In a coupled map lattice with uniform dispersal, dispersal mortality is proportional to the non-habitat and fully occupied habitat around a cell (p. 1). The authors compared three patches of 144 cells each. At a 4 : 1 length-to-width ratio, early growth lagged and the upper population limit dropped. At 16 : 1, the patch fell below a "critical shape threshold" and could not support a long-term population (p. 5). Elongated patches were colonized faster; blocky ones were more resilient near extinction thresholds (p. 1).
- **RH07** (*source*). In a reaction–diffusion model with habitat and non-habitat regions, the habitat shapes that best support persistence are balls or stripes. Which is best depends on habitat abundance and on the growth-rate amplitude, a compromise between edge effects and domain-boundary effects (p. 1). The periodic case follows from the bounded one (p. 1). With stripes in a non-square period cell, wide stripes with wide gaps always beat narrow stripes with narrow gaps (p. 9).
- **Relevance** (*derived*). Both mechanisms need a region worse than habitat. On a homogeneous periodic domain, the principal eigenfunction of the linearized problem is constant, so the persistence threshold does not depend on the side lengths. TIDE's toroidal worlds have no non-habitat. A bounded world is a supported kernel variation (*code inspection*), and there edge arguments would apply; this is not proposed.

### Directional dispersal needs a downstream end

- **LPL05** (*source*). Individuals in streams are subject to predominantly unidirectional flow. The critical domain size grows with flow speed. Above a critical speed, a population cannot persist in an arbitrarily large domain, and at the same speed the upstream invasion speed becomes zero (p. 1; critical domain size, pp. 5–6, 10).
- **Relevance** (*derived*). These losses happen where individuals leave the domain downstream. On a periodic domain with uniform drift and otherwise isotropic rules, a frame moving with the drift removes it, so drift alone does not create a shape effect. TIDE's directionality is not movement. `RCCCJD` fetches from its east neighbor, offspring placement starts north, and a contested claim goes to the smallest x (*code inspection*).

### Isotropic drift timescales

- **CD02** (*source*). The stepping-stone model was studied on the two-dimensional square torus (p. 1). No source read here treats rectangular tori. Wilkins (2004) gives coalescence times in a rectangular habitat, but its full text was not retrieved ([unavailable references](../references/unavailable.md)).
- **Relevance** (*assessment*). Slower mixing along a long side could contribute to the difference between wide strips and squares. Whatever it contributes, an isotropic effect cannot separate a strip from its transpose (*derived*).

### Anisotropic systems scale with two lengths

- **C01** (*source*). The driven lattice gas is a kinetic Ising model on a periodic domain with biased jumps. Its "highly anisotropic" transition needed anisotropic finite-size scaling (p. 2). The scaling limit holds the anisotropic aspect ratio S = L∥^(1/(1+Δ)) / L⊥ fixed, with Δ = 2 in two dimensions (p. 7). Lattices were chosen at constant S, from 21 × 14 to 168 × 28 (p. 11).
- **Relevance** (*assessment*). With a preferred axis, the lengths along and across it are separate variables, and the ratio that keeps behavior comparable need not be 1. This fits the post hoc observation that W mattered more than H. It does not say why, or which way.

### Orientation of interaction against placement

- **LHN05** (*source*). On any triangular, square, hexagonal or similar lattice, and whenever the replacement weights are symmetric, a constant-fitness mutant has the well-mixed fixation probability (p. 3). More generally, a graph has the well-mixed fixation probability if and only if every vertex is replaced equally often (the isothermal theorem, p. 3), or, for weighted graphs, if it is a circulation (p. 5). In games on a directed cycle, player i places offspring into i + 1 and earns its payoff from one neighbor. The four orientations of that interaction give four different invasion conditions. For example, interacting with i + 1 favors the mutant if b > c, and interacting with i − 1 favors it if a > d. "Outcomes depend on the graph, the game, and the orientation" (p. 6).
- **Relevance** (*assessment*). In TIDE, the direction a dependent individual fetches from (east, set by the newborn bearing) and the direction its offspring are first placed (north) have a fixed relative orientation (*code inspection*). In one dimension, LHN05 shows that this kind of orientation alone can change which type is favored. This is the closest theoretical analogue found. It does not predict the two-dimensional strip outcome, and `RCCCJD`'s dependence is not a payoff game.

### Digital evolution

- **AB94** (*source*). Avida places genomes on an N × M grid with the topology of a torus (p. 1) and reports 20 × 20, 40 × 40 and 80 × 80 lattices (pp. 4–5). Spatial geometry is said to favor diversity (p. 1). No shape comparison is reported.
- **This repository.** [Geometry-01](../../kernel/runs/geometry-01/README.md) compared 8 × 8, 4 × 16 and 16 × 4 tori for encounters between a reader and a compatible live eastern neighbor. All three such encounters were in the wide 16 × 4 layout, and the report judged them too scarce to infer an advantage of a wider layout. The separate substrate model requires contested claims to "resolve via hash keys or symmetric rules, never fixed compass order" ([physical substrate model](../physical-substrate-model.md)). The reference VM v1 uses a fixed order (*code inspection*).

## What this means for the stage 3 options

These are *assessments*. The options are listed in the [strip-lattice-01 report](../../kernel/runs/strip-lattice-01/README.md#interpretation-and-limits); none is agreed.

- **Mechanisms that can be set aside for toroidal worlds:** edge effects and downstream loss.
- **What remains:** for the transposition, rules that distinguish the axes; for wide strips against squares, those rules and isotropic finite-size effects.
1. **Narrow.** Consistent with the search. Nothing found gives a shape-free account by N under anisotropic rules. Narrowing gives up predicting strips.
2. **Revise.** The anisotropic-scaling analogy supports treating the lengths along and across the fetch axis as separate variables, as option 2 does by varying W at a fixed H and H at a fixed W. No source predicts the sign or the exponent for TIDE, so a revision must state its own prediction before any run.
3. **Separate the asymmetries.** LHN05 points to the orientation of the partner direction relative to the placement direction as a variable that, alone, can change selection. A study-local fork that changes the newborn bearing or the placement start, with the kernel unchanged, would vary that orientation. The substrate model's keyed hash is one isotropic alternative for arbitration. Any fork needs its own agreed rule.

The literature does not favor one option. It does suggest that a revised account will need a length along the fetch axis and one across it, not N alone.

## Limits

- One searcher, English only, web search and direct PDF reads, no database search. Absence of a precedent is weak evidence.
- All transfers across model classes (reaction–diffusion, driven lattice gas, Moran process on graphs) are qualitative.
- Several leads were seen only through abstracts or search summaries. See below.
- Boerlijst and Hogeweg (1991) is in the manifest but was not re-read: its host's certificate chain failed verification in this container.

## Screened and not used

Seen through search results or abstracts only. No finding above depends on them.

- **Holyoak (2000),** *American Naturalist* 156:378–389. Arrangement of two to four protist microcosm patches. Patch number and corridors, not shape at a fixed area. Abstract only.
- **Wilkins (2004),** *Genetics* 168:2227–2244. Coalescence in a rectangular habitat. The PMC page returned a browser check, and Europe PMC returned a server error.
- **Cox (1989),** *Annals of Probability* 17:1333–1366. Voter-model consensus times on the torus. Project Euclid returned an HTML page instead of the PDF.
- **Bouin, Legendre, Lou and Slover (2021),** *Journal of Mathematical Biology* 82:36. Evolution of anisotropic diffusion. The direction is selected relative to resource heterogeneity, which a homogeneous torus lacks. Abstract read.
- **Spatial games and contact processes.** Studies compare one with two dimensions, square with triangular lattices, or report critical values on infinite strips. None varies aspect ratio at a fixed number of sites.
- **Evoloops and rock–paper–scissors lattices.** These vary space size on square lattices only.
- **Colombo et al. (2026),** arXiv:2605.30974. Geometric and mechanistic indicators of habitat loss. Preprint; search summary only.
