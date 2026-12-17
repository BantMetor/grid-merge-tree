# What the draft builds on

This is a focused literature check. Coverage of indexing terminology, recent preprints, proceedings and journal revisions is incomplete. None of the observations below establishes priority.

| Source | Relevance and boundary |
| --- | --- |
| [Lau and Ritossa, ITCS 2021, §7](https://doi.org/10.4230/LIPIcs.ITCS.2021.35) | Decomposition of explicit point sets via kd-trees and reductions to one-dimensional problems. The present square-root exponent for arbitrary planar points should be treated as a baseline. |
| [Lu and Tao, Computational Geometry](https://doi.org/10.1016/j.comgeo.2023.102030) | Update/query tradeoffs for monoid addition and summation. Those bounds and the present results address different operation sets and parameters. |
| [Guillemot and Marx, SODA 2014](https://arxiv.org/abs/1307.3073) | Rectangle merges for pattern matching provide important context for partitioning permutation point sets. |
| [Berendsohn, Kozma and Opler, STOC 2024, extended version](https://arxiv.org/abs/2310.04236) | Sections 5 and 7 develop geometric merges and tour-length lower bounds. The logarithmic phenomenon on structured points has precedents. The draft interleaves local digit permutations in every tile to retain a factor proportional to the number of tile columns in the plane, then uses cut integration to bound laminar sums. |
| [Kozma and Opler, ESA 2026, Lemma 5](https://doi.org/10.4230/LIPIcs.ESA.2026.92) and [full version](https://arxiv.org/abs/2510.20382) | The closest decomposition precedent found. Nested divisions have bounded occupancy on avoiding inputs. The full construction already merges adjacent rows and columns using density constraints. Their static queries have strong space and time guarantees. This draft studies a particular synchronous threshold, arbitrary supports, affine changes to weights and a scale-dependent error analysis. |
| [Fekete, Lübbecke and Meijer, DCG 2008](https://doi.org/10.1007/s00454-008-9114-6) and [Har-Peled, arXiv 0907.1131](https://arxiv.org/abs/0907.1131) | Related measures count line intersections or range crossings in spanning structures. Our corollary uses only coordinate cuts. It does not improve a general hyperplane-crossing theorem. |
| [Marcus and Tardos, JCTA 2004](https://doi.org/10.1016/j.jcta.2004.04.002) | Supplies the linear bound for binary matrices avoiding a fixed permutation. Our update theorem itself has an elementary proof independent of this external fact. |

## Points for independent review

- Check whether a comparable additive-error bound has appeared under partition trees, low-stabbing paths, matrix contractions, error-tolerant pattern avoidance or dynamic range aggregation.
- Audit the simultaneous-degree argument, especially the survival of a heavy strip and the two geometric tails in equation (3).
- Check the compressed-trie count and the use of all scales in equation (5). Verify that interleaving preserves the coordinate separation used in the length argument.
- Examine the difference between linear combinations of a single laminar family and general dynamic structures. The former is an explicit restriction on the lower bound.
- For empirical publication, add application-derived workloads and larger repeated timing studies on more than one machine. The current synthetic tests support reproducibility and illustrate the theorems.
