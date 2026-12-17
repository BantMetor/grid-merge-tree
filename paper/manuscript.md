# Grid Merge Trees for Adaptive Orthogonal Range Updates

! Fixed supports, additive outliers and a tight bound for laminar sums

## Abstract

We study online box updates and sums on a fixed set of weighted points. For a planar support of size n, suppose every partition into b intervals on each axis has at most Db + K occupied cells. We construct one linear-space tree, without D or K, that supports affine updates and sums in worst-case time O(D(1 + log(n/D²)) + √K) for 1 ≤ D ≤ √n. The analysis applies simultaneously to every admissible pair. In particular, k arbitrary exceptions to a fixed pattern-avoidance condition cost an additive O(√k). A scan gives the exact maximum prefix traversal cost. On every support, the operation bound is within a logarithmic factor of the optimal worst prefix term count among laminar families. We show that both terms are necessary up to constants on explicit families for representations by linear combinations of sums from one laminar family. The construction and obstruction extend to any fixed dimension. We also give examples that separate the tree from two standard partition rules and report experiments with modular weights.

## 1   A range operation on a scattered set

A collection of records has two immutable keys and one mutable score. A request applies the same affine map to every score whose keys lie in given intervals. A later request sums scores over an independently chosen rectangle. Even a very narrow strip can touch many subtrees if the points are repeatedly split at fixed ranks. The location of this strip can matter more than the area of a query.

@intro

Our construction decides which neighboring intervals to join by counting the occupied cells incident to each interval. A strip meeting too many cells may survive several rounds. Enough other strips merge for the entire process to finish in logarithmically many rounds. The key estimate controls the largest degree at each scale, including strips inherited unchanged from earlier rounds. It separates persistent structure from a finite budget of additional cells.

The main contributions are the simultaneous bound with an additive error term, a matching obstruction within the laminar model, and explicit separations for two common choices of partition. All results concern fixed coordinates. The score updates can depend on earlier answers.

---

## 2   Context and model

### Prior work

Lau and Ritossa [1, §7] reduce range problems on explicit point sets to one-dimensional ranges via kd-tree subtrees. Their paper also gives conditional hardness results for several operation pairs. Lu and Tao [2] give a near-linear-space tradeoff for monoid additions and sums. In the plane the square-root scale for general supports is familiar. Our target is a structural bound for a single hierarchy handling both updates and queries. We make no improvement claim for the unrestricted worst-case exponent.

Guillemot and Marx [3] develop geometric merges for pattern matching. Berendsohn, Kozma and Opler [4] use distance-balanced merges for optimization on pattern-avoiding supports. Kozma and Opler [5, Lemma 5] obtain nested divisions of prescribed sizes with bounded strip occupancy, and support fast static geometric queries. Their full proof uses adjacent row and column merges with a tunable density threshold. The idea of merging sparse strips and the existence of balanced divisions on avoiding inputs thus have clear precedents. In particular, a logarithmic traversal bound on fixed-pattern inputs is also suggested by those divisions at geometric scales, with appropriate local refinements.

Here the threshold is reset to four times the current average degree. Disjoint pairs on all axes are selected from the same snapshot. We exploit the resulting scale dependence, including the intermediate regime where an additive cell budget dominates. The lower bound uses the connection between geometric orderings and stabbing, studied for example in [6,7]. We use only cuts perpendicular to coordinate axes.

### Points, boxes and grids

Fix a constant dimension d ≥ 2 and n ≥ 1 points. Assume distinct coordinates on each axis and replace them by ranks 0 through n−1. A planar instance is described by a permutation. Ties can be broken consistently by record identifier, with query endpoints translated past whole tie classes. The structural parameters then refer to this chosen ranking. Real endpoints can be translated in O(d log(n+1)) time by binary search on sorted coordinates.

A grid with b strips per axis partitions each rank order independently into b nonempty consecutive intervals. A cell is a Cartesian product of intervals, and is occupied if it contains a point. Let E(b) be the maximum number of occupied cells over such grids. For D ≥ 1 write

= K(D) = max over 1 ≤ b ≤ n of max{0, E(b) − Db}.

We call (D,K) admissible when K ≥ K(D). The algorithm never evaluates this maximum. Deleting k points from a support and restricting a grid to the survivors leaves at most b strips per axis. Empty strips may be discarded. If the survivors occupy at most Db cells for every such division, then (D,k) is admissible. Any new point adds at most one occupied cell per grid.

Scalar operations cost constant time in a fixed ring with identity. Intervals are half open. Storage is counted in words, including indices and the constant-size summary at each node.

---

## 3   Simultaneous coarsening

> Theorem 1. Put α = (d−1)/d and p = 1/α. In fixed dimension d there is a deterministic tree on n ranked points, using O(n) words, with worst-case box affine update and box sum time
= O( D(1 + log(n/D<sup>p</sup>)) + K<sup>α</sup> ) .                                      (1)
For the same tree, (1) holds for every admissible 1 ≤ D ≤ n<sup>α</sup> and 0 ≤ K ≤ n. Rank-space construction takes O(n(1 + log D) + K log(n+1)) time and always O(n log(n+1)). Constants may depend on d. For d = 2 we have p = 2 and α = 1/2.

### Construction

Start with b = n singleton strips on each axis and a leaf for each point. At a given stage let e be the actual number of occupied cells. The degree of a strip is the number of occupied cells in it. The degrees sum to e separately on each axis. Apply the following rule until b = 1.

@algorithm

A new cell has at most 2<sup>d</sup> old occupied children, since at most two old strips form each new strip. Give it their tight bounding box, number of points and total score. For a single child reuse its node. Each retained internal node has at least two children, so at most 2n−1 nodes survive. The final occupied cell gives the root.

### Progress and the inherited degree

> Lemma 2. For b ≥ 2 the next strip count b′ lies in [b/2, 5b/6]. At every stage the maximum strip degree g satisfies
= g ≤ min { b<sup>d−1</sup>, 4n/b, 4D + 4K/b } .                                 (2)

Proof. On any axis the costs of the disjoint candidate pairs sum to at most e. Fewer than b/4 pairs have cost greater than 4e/b. At least b/6 pairs remain, by rounding (for b = 2,3,4,5 there is at least one, and for b ≥ 6 use ⌊b/2⌋ ≥ b/2−1/2). The smallest eligible count over all axes still meets this bound. No more than half the strips disappear.

At birth a merged strip has degree at most the sum of its parents’ degrees. Merging the other axes can only identify cells. A surviving strip that was last formed at count B ≥ b had birth degree at most 4 min{n/B, D + K/B}, and its degree has never increased since. The initial singleton strips have degree one. The other d−1 axes give the remaining bound b<sup>d−1</sup>. This proves (2).

---

## 4   Cost of an operation

### Lazy propagation

Store a pending map z ↦ az + c, initially the identity. On a fully covered node of size s and sum S, applying z ↦ uz + v replaces S by uS + vs and the map by (ua, uc + v). This is chronological composition, so setting u to zero also handles overwrite. A full query returns the stored sum. A disjoint node contributes nothing. Otherwise push the tag to all children, reset it, recurse, and recompute the sum after updates. By induction, pushing preserves every represented leaf value and the aggregate at the parent. The disjoint child sets partition that parent, which proves correctness.

### Boundary accounting

A bounding box that intersects a request without lying inside it straddles at least one of its 2d boundary cuts. At any stage a given cut passes through the interior of at most one strip on its axis. Every node born at that stage represents one occupied cell. Thus at most 2dg nodes born there can require descent. Tight boxes suffice even when no point lies inside a partially intersected request. Charging child calls to these nodes, plus one root call, bounds the cost by O(1 + ∑ g), summed over stage counts b.

To sum (2), write A = b<sup>d−1</sup> and split the bound into
= min { A, 4n/b, 4D } + min { A, 4K/b } .                            (3)
This is an upper bound by subadditivity of truncation. Below D<sup>1/(d−1)</sup> sum the first term using A. Above n/D use 4n/b. Both tails cost O(D) by geometric progress. Between them there are O(1 + log(n/D<sup>p</sup>)) stages, each costing O(D). For K ≥ 1 split the second term at K<sup>1/d</sup>. The two geometric tails cost O(K<sup>α</sup>). For 0 ≤ K &lt; 1 summing 4K/b suffices. This proves the operation bound, including n = 1. Taking D = n<sup>α</sup> and K = 0 always works since E(b) ≤ min{n, b<sup>d</sup>}.

### Construction cost

Use arrays of degrees and old-to-new strip indices. Stable counting sorts on the d new indices group the e records by parent in O(b + e) time and space. Keep two reusable buffers and the retained nodes. Counts b sum to O(n). For b ≥ n/D there are O(1 + log D) stages at cost O(n) each. At smaller b, summing Db + K costs O(n + K log(n+1)). Initial comparison sorting of unranked keys costs an additional O(n log(n+1)). This completes Theorem 1.

### A checkable certificate

For each internal node of arity a, add a to the cuts strictly separating its smallest and largest point on each axis. Prefix sums of difference arrays give all loads in O(n) time. If the largest load is L, the exact maximum number of calls on an axis prefix is 1 + L. Every straddling node and all its ancestors are partial for that prefix. A general box uses at most 1 + 2dL calls, by the union bound over its faces.

---

## 5   A lower bound for a single laminar family

Two subsets are laminar if they are disjoint or one contains the other. Consider a fixed family of pairwise laminar sets whose stored values are their sums. To answer a box, its indicator vector must be a linear combination of the indicators of the selected sets. This permits signed coefficients and cancellation over any nontrivial ring. Costs here count the selected sums. We exclude auxiliary nonlaminar aggregates and general encodings of the weights.

> Theorem 3. For every integer m ≥ 2 and h ≥ 0 there is a ranked support with n = m<sup>d</sup>4<sup>h</sup> points. Write Δ = m<sup>d−1</sup>. Its maximum E(b)/b lies between Δ and C<sub>d</sub>Δ. In every laminar representation some axis prefix requires Ω(Δ(1 + h)) terms. Equivalently the scale is Δ(1 + log(n/Δ<sup>p</sup>)).

### The interleaved copies

Divide the unit cube into m equal intervals on each axis. In each of the m<sup>d</sup> resulting tiles place t = 4<sup>h</sup> points, in the central half of the tile along each axis. The local permutation π applies the zero-based substitution (1,3,0,2) independently to every base-four digit of k, including leading zeroes. Write r<sub>2</sub>(k) = π(k) and r<sub>a</sub>(k) = k for a ≠ 2. For tile index vector i with entries 0,…,m−1, let j<sub>a</sub>(i) be the base-m integer encoded by the other d−1 entries in axis order. Use the coordinates

= x<sub>a</sub>(i,k) = [ i<sub>a</sub> + 1/4 + (r<sub>a</sub>(k) + (j<sub>a</sub>(i) + 1/2)/Δ) / (2t) ] / m .          (4)

These coordinates have no ties. In the plane the x order is lexicographic on (i<sub>1</sub>, k, i<sub>2</sub>), and the y order on (i<sub>2</sub>, π(k), i<sub>1</sub>). Offsets interleave copies sharing a tile strip, preserving their full geometric scale. We use actual coordinates to prove a statement about ranks.

@tiles

### Why a path suffices

Complete a laminar family with the universe and singleton leaves and take any depth-first leaf order. Every original set is an interval of that order. A sum of q scaled indicators changes value at most 2q times between adjacent leaves. We will force many changes in one prefix in every order. The argument also applies to any collection of canonical subsets contiguous in one fixed order.

### A lower certificate from any grid

Let Q be the least possible worst prefix term count over laminar families for this support, including the full prefix. In a leaf order for an optimal family, each of the d(b−1) grid cuts changes side at most 2Q times. Visiting e distinct cells requires at least e−1 changes of cell, each crossing some cut. Thus Q ≥ ⌈(e−1)/(2d(b−1))⌉ for b ≥ 2. Keeping the largest such bound over construction stages, and at least one, costs one scalar. This lower certificate concerns terms, whereas §4 counts calls.

---

## 6   Proof of the obstruction

### Counting occupied grid cells

Within a single tile form the complete four-way trie of k, reading the most significant digits first. Each subtree is consecutive in every local axis order because π permutes digits independently. Suppose q grid cuts separate local points, counting axes and ignoring repetitions of the same local cut. For each cut mark the lowest common ancestor of the two consecutive leaves that it separates in the corresponding axis order.

If q = 0 the tile contributes one cell. Otherwise keep the root and all paths to marks. Call root, marks and branching vertices special. There are at most 2q special vertices since leaves of this retained tree are marked. Every child subtree hanging directly off a special vertex outside the retained tree contributes one cell. There are at most four per special vertex.

Between consecutive special vertices, all cuts internal to the top nonspecial node are internal to the bottom special subtree. Indeed, their marks are descendants, and the intervening path has neither a mark nor a branch. Every leaf hanging off this path lies outside the bottom subtree’s consecutive interval on each axis. On any axis the leaf therefore lies in the first or last grid strip meeting the top node. These leaves together meet at most 2<sup>d</sup> grid cells per path. The resulting bound per tile is 1 + O<sub>d</sub>(q), independent of h.

Each axis cut is internal to at most m<sup>d−1</sup> tiles. For b ≥ m, summation gives E(b) ≤ m<sup>d</sup> + O<sub>d</sub>(bΔ). For b &lt; m, use b<sup>d</sup> ≤ bΔ. The tile grid itself has E(m) = m<sup>d</sup>. This proves the claimed density estimates.

### Counting crossings

For level s = 0,…,h, group points by tile and the first s digits of k. There are N<sub>s</sub> = m<sup>d</sup>4<sup>s</sup> nonempty groups. Two points in different groups have maximum-coordinate distance at least δ<sub>s</sub> = 1/(2m4<sup>s</sup>). Different tiles have a central-half gap. Inside a tile, at the first different digit, two distinct entries of 2413 differ by at least two in position or in value. Hence an entire child interval separates them along one of the first two axes, even with the offsets in (4).

In any Hamiltonian path at least N<sub>s</sub>−1 edges join different groups at level s. For an edge of length ℓ in the maximum norm, all applicable δ<sub>s</sub> sum to at most 4ℓ/3 by geometric decay. Consequently the total length satisfies
= ∑ ℓ ≥ (3/4) ∑<sub>s</sub> δ<sub>s</sub>(N<sub>s</sub>−1) ≥ (3/16) Δ(h+1) .                       (5)

The integral over unit cut positions of the number of path crossings on an axis equals the sum of absolute edge differences on that axis. Summing these integrals over d axes dominates (5). Some cut avoiding all points has at least (3/(16d))Δ(h+1) crossings. Its prefix needs at least half that many interval terms. This proves Theorem 3.

### Comparison with the best laminar family on each support

> Corollary 4. For Q as in §5, every box operation visits O(Q(1 + max{0, log(n/Q<sup>p</sup>)})) nodes. The same bound holds with Q replaced by the lower certificate recorded during adaptive construction.

Proof. Denote the recorded bound by B. At every actual stage e ≤ 1 + 2d(b−1)B ≤ 2dbB. The proof of Theorem 1 only uses the inequalities for these stages. Take D = 2dB and K = 0 when D ≤ n<sup>α</sup>, and use the universal bound otherwise. This gives the assertion for B. The same argument works with Q since Q ≥ B. In particular the structure is within an O(log(n+1)) factor of the optimum worst prefix term count. This comparison does not assume that the optimum family itself supports updates efficiently.

---

## 7   Consequences and limits

### Sharpness with outliers

For the supports of Theorem 3 use D = min{C<sub>d</sub>Δ, n<sup>α</sup>} and K = 0. Theorem 1 gives O(Δ(1+h)), as D ≥ Δ and D ≤ C<sub>d</sub>Δ. To see the contribution of arbitrary points, take k = r<sup>d</sup> points with one in each cell of an r-by-…-by-r grid, breaking ties as in (4) with h = 0. Place these in a second cube above the first in all coordinate orders. Deleting them restores the first example. A prefix of the combined order restricts to any desired prefix on either cube, and restricting a laminar family preserves laminarity. The combined lower bound is

= Ω( max{Δ(1+h), k<sup>α</sup>} ) = Ω( Δ(1+h) + k<sup>α</sup> ) .

For k at most the size of the first example, replacing n by n+k in (1) changes the logarithm by at most a constant. For larger k the new universal bound is already O(k<sup>α</sup>). Alternatively a diagonal majority plus the r-grid forces the additive term with a constant-density core. The tightness claim concerns these worst-case families. An individual support may have much lower complexity.

### Pattern avoidance in the plane

If an occupied-cell matrix contains a fixed permutation pattern σ, selecting a witness from each of its distinct rows and columns realizes σ on the points. Thus avoidance is inherited by the occupied-cell matrix. The Marcus–Tardos theorem [8] bounds its number of ones by c<sub>σ</sub>b. The same reasoning permits empty strips on the restricted set. With k exceptions, Theorem 1 yields O<sub>σ</sub>(log(n+1) + √k) time, using the universal bound if c<sub>σ</sub> exceeds √n. A union of s increasing or decreasing subsequences also satisfies E(b) ≤ s(2b−1), by counting strip transitions on each subsequence.

### Axis-parallel stabbing

A spanning tree crossed by at most T edges at each axis cut gives E(b) ≤ 1 + d(b−1)T, since its projection to occupied grid cells must be connected. Conversely the depth-first order of our tree changes side at most once per boundary between the children of each straddling node. Thus (1) also bounds the axis-parallel stabbing number of its Hamiltonian path, counting cuts off the points. Substituting D = dT with the universal fallback gives the bound of Corollary 4 with T in place of Q for n ≥ 2. This argument uses the axis orders. It does not address arbitrary hyperplanes as in [7].

### A geometric corollary

For the planar examples, even Euclidean traveling-salesman tours have length Ω(m(1+h)) in the unit square by (5). In the rectangle-merge convention of [4, §2], these examples have width O(m). Process all tiles in synchronized bottom-up levels. Within each parent group merge its four children one at a time. Throughout the level, intersection of x projections is possible only within the same macro column and same parent digit prefix, hence with at most 4m live rectangles including the rectangle itself. The y argument uses the permuted prefix. Once each tile holds one rectangle, coarsen adjacent macro columns one pair at a time, merging corresponding tiles row by row. During a pair's processing, a joint column holds at most 2m rectangles and a row at most m. Finally merge the single column. This proves the width claim.

Theorem 3.18 of [4] uses inflation of grids for a width-dependent tour lower bound. Here interleaving retains the local length scale over h levels. We do not identify grid density with twin-width or assert a general upper bound in terms of twin-width alone.

---

## 8   Two explicit separations

Let n = m² for a power of two m ≥ 4. The baseline called dyadic merges every disjoint adjacent pair on both axes at each stage and suppresses unary nodes. Our kd baseline recursively splits at the median by count, alternating axes from x. All trees use tight boxes and the same descent rule. We compare the cost of the prefix x &lt; m.

### Two thin runs

Read the y ranks in x order. List 0, m, 2m, …, (m−1)m, then 1, m+1, …, (m−1)m+1, then all remaining ranks in increasing order. These are three increasing runs. Hence Theorem 1 gives O(log n) time for every rectangle.

At dyadic width 2m, the first column intersects m/2 occupied rows. Each of these cells contains points on both sides of x = m, from different width-m child columns. Its node survives compression, straddles the cut and must descend. This costs Ω(√n) visits. The same argument applies unchanged to the first two runs in the next family.

@separation

### Geometric layers

For a = 1, 2, 4, …, m in order, append all y ranks whose residue modulo m belongs to [⌊a/2⌋, a), in increasing order within this layer. There are 1 + log<sub>2</sub>m runs, giving O(log² n) time for the adaptive tree.

Consider the kd nodes reached by always taking the lower x child and both y children. After j pairs of splits there are 2<sup>j</sup> such nodes, each with m/2<sup>j</sup> consecutive blocks of y ranks (a block is m consecutive ranks aligned at a multiple of m), containing precisely residues 0 through m/2<sup>j</sup>−1 in each block. This follows by induction. The lower half in x keeps exactly the earlier residue layers, and the y median then halves the number of equally populated blocks.

At j = log<sub>2</sub>m−1, each of m/2 nodes contains both residues 0 and 1. They lie on opposite sides of the prefix cut. Thus every such node and all its ancestors are visited, for Ω(√n) kd calls. These proofs apply to the stated split rules. Variants with other choices of median axis or nonlocal summaries may behave differently.

---

## 9   Implementation and experiments

The C++17 implementation stores unsigned 64-bit sums with wraparound, so arithmetic is exact modulo 2<sup>64</sup>. Children occupy up to four index slots. All three layouts use the same code for summaries, lazy maps, bounding boxes and visit counters. We count the root and every recursive call, including calls rejected by a bounding box. A tag pushed to a child is constant local work and adds no call. Only the adaptive layout uses the degree test.

### Protocol

We used GCC 16.2.0 with -O3 -DNDEBUG on Windows, on an Intel Core i5-1035G1. For each n from 4<sup>5</sup> through 4<sup>9</sup>, each family and each of three trials, all layouts received identical points and a shared trace. Layout order rotated by trial. Each trace alternated 1,024 affine updates and 1,024 queries from zero scores. On each axis two independent pseudorandom ranks define the inclusive span. The multiplier is sampled from 0 through 3, with a 64-bit offset. Timing excludes construction and certificate computation. Each statistic is a separate median of three trials. Checksums matched on all 105 traces.

@table

The diagonal is the identity. Needle moves the multiples of m = √n to the front of the identity. Double and Layers are from §8. Noise permutes the y ranks of m sampled positions of the identity before any operations. Tiles uses (4) with four tiles per axis. Shuffle uses a pseudorandom permutation. The implementation uses fixed seeds and explicit remainder-based sampling.

### Reading the results

On Layers the adaptive tree cuts the largest prefix traversal by a factor of 9.8 relative to dyadic and 7.3 relative to kd. Its mean call count on random rectangles is slightly higher than both. On Noise the dyadic tree has a smaller maximum. On Shuffle the median recorded lower certificate is 82 terms for the grid merge tree. This compares with 1,754 calls for the worst prefix. The certificate can be loose. For the largest Tiles and Shuffle instances the grid layouts have identical visit statistics, yet the timings vary. Short traces, allocator effects and a single machine limit timing conclusions. The evidence for the asymptotic separations is the proof in §8.

---

## 10   Verification and open questions

The functional harness enumerates all 5,913 permutations of lengths one through seven. For every nonempty rank rectangle it queries, updates, checks that rectangle again, and checks the whole set. State persists across the sequence. A second phase includes larger permutations, all three layouts, nested maps, out-of-bounds coordinates and empty ranges. Across both phases the direct array oracle checked 13,235,034 sums after or between 4,644,115 updates. On each of 6,273 trees we compared the certificate against an explicit scan of prefixes, totaling 218,178 measured prefix calls at the top level.

An independent Python script enumerates square grids on all permutations through length six for 5,039 permutation–parameter cases. For 15,016 pairs of supports and leaf orders through length five it checks the grid transition inequality of §5. It also checks 289,434 separated pairs at specified levels of (4) and computes exact shortest maximum-norm paths by subset dynamic programming on two 16-point sets. The optima 39/32 and 39/16 exceed the bounds 81/128 and 81/64 from the first inequality of (5). These finite tests complement the arguments and cannot certify them.

The lower bound leaves open what can be attained by a small number of overlapping families, or by structures specialized to a particular update algebra. The worst prefix certificate can also guide selection among several completed hierarchies. Maintaining comparable guarantees when points are inserted or deleted would require additional machinery.

## References

[1] Joshua Lau and Angus Ritossa. Algorithms and Hardness for Multidimensional Range Updates and Queries. ITCS 2021, article 35. DOI 10.4230/LIPIcs.ITCS.2021.35.

[2] Shangqi Lu and Yufei Tao. Range updates and range sum queries on multidimensional points with monoid weights. Computational Geometry, article 102030. DOI 10.1016/j.comgeo.2023.102030.

[3] Sylvain Guillemot and Dániel Marx. Finding small patterns in permutations in linear time. SODA 2014. arXiv 1307.3073.

[4] Benjamin Aram Berendsohn, László Kozma and Michal Opler. Optimization with pattern-avoiding input. STOC 2024. Theorem numbers refer to arXiv 2310.04236.

[5] László Kozma and Michal Opler. Compact Representations of Pattern-Avoiding Permutations. ESA 2026, article 92. DOI 10.4230/LIPIcs.ESA.2026.92. Full version at arXiv 2510.20382.

[6] Sándor P. Fekete, Marco E. Lübbecke and Henk Meijer. Minimizing the Stabbing Number of Matchings, Trees, and Triangulations. Discrete &amp; Computational Geometry 40, 595–621 (2008). DOI 10.1007/s00454-008-9114-6.

[7] Sariel Har-Peled. Approximating Spanning Trees with Low Crossing Number. arXiv 0907.1131.

[8] Adam Marcus and Gábor Tardos. Excluded permutation matrices and the Stanley–Wilf conjecture. Journal of Combinatorial Theory A 107, 153–160 (2004). DOI 10.1016/j.jcta.2004.04.002.

! Research draft generated with AI assistance, including the proofs and code. No independent review or priority claim. Code, test logs and benchmark data accompany the manuscript.
