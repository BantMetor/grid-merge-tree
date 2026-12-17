# Grid Merge Trees

**Online rectangle affine updates and sums on a fixed point set.** This repository contains a research draft, a C++17 implementation, proofs, and reproducible experiments.

[Paper (PDF)](output/pdf/grid-merge-trees.pdf) · [中文说明](README.zh-CN.md) · [Header](include/grid_merge.hpp) · [Benchmark data](experiments/results.csv) · [Related work](paper/related-work.md)

The coordinates stay fixed. For a rectangle, change every covered weight by `w ← a*w + b` or return the sum of the covered weights. The tree counts occupied cells and delays merging especially crowded strips. It needs neither a forbidden pattern nor a list of outliers.

## Main result in the plane

Let $E(b)$ be the largest number of occupied cells among all partitions of each rank order into $b$ consecutive intervals. If $E(b) \le Db+K$ for all $b$ and $1 \le D \le \sqrt n$, the same linear-space tree supports both operations in worst-case time

$$
O\!\left(D\left(1+\log\frac{n}{D^2}\right)+\sqrt K\right).
$$

The bound holds simultaneously for every admissible pair. The printed parameter $K$ measures excess cells. Deleting $k$ points to recover the linear occupancy condition suffices to use $K=k$.

| Support | Worst-case time per operation |
| --- | --- |
| Arbitrary planar support | $O(\sqrt n)$ |
| Constant number of monotone subsequences | $O(\log(n+1))$ |
| A fixed permutation pattern is avoided after deleting $k$ points | $O(\log(n+1)+\sqrt k)$, constant depends on the pattern |

Building from ranks costs $O(n(1+\log D)+K\log(n+1))$ time, always at most $O(n\log(n+1))$ using the universal pair. The permanent tree has at most $2n-1$ nodes. The paper proves a fixed-dimensional extension. The C++ header implements **two dimensions**.

The lower bound concerns **linear combinations of sums from one laminar family**. In such a family two sets must be disjoint or nested. We give explicit supports with matching dependence on the parameters. For every support, a grid encountered during construction also certifies a lower bound on the best possible worst-prefix term count in this model. The paper compares the traversal to this optimum within a logarithmic factor. The results leave general data structures with overlapping summaries open.

## Try it

```cpp
#include "grid_merge.hpp"
#include <iostream>
int main() {
    gmt::Tree t({1,3,0,2}, {10,20,30,40});
    t.apply({0,3,0,2}, {2,1}); // w <- 2*w+1
    t.apply({2,4,1,4}, {0,5}); // w <- 5
    std::cout << t.sum({0,4,0,4}) << "\n"; // 107
}
```

Pass the y ranks in x order, a nonempty permutation of 0 through n−1. Omitted weights start at zero. Coordinates with ties can be ranked consistently, moving query endpoints past entire tie groups. A box is `{x0,x1,y0,y1}` with exclusive upper endpoints. Empty boxes do nothing. Arithmetic wraps modulo $2^{64}$. Use `{1,b}` for addition, `{a,0}` for multiplication and `{0,b}` for assignment. Queries can push pending tags, so instances are mutable.

| Method | Meaning |
| --- | --- |
| `last_visits()` | Recursive calls during the last operation, including rejected boxes |
| `prefix_max()` | Exact maximum calls for a horizontal or vertical prefix, computed in linear time. For an arbitrary box the count is at most four times this value minus three. |
| `prefix_terms_lower_bound()` | Constant-time readout of the recorded lower bound on the best worst-prefix term count. The kd baseline has only the trivial value 1. |
| `node_count()` | Number of nodes after suppressing unary nodes |

## Reproduce

With Python 3.10+ and GCC supporting C++17, run these from the repository root.

```sh
python reproduce.py
python reproduce.py --benchmark
```

The first command builds and runs the example, differential tests and independent geometry checks, then verifies the recorded CSV. The second additionally reruns the benchmark into `build/results.csv` and compares deterministic fields with the tracked measurements. To use another compiler, set `CXX` to its executable. Timing varies. The checked-in run used GCC 16.2.0 on Windows and an Intel Core i5-1035G1. The recorded functional totals use libstdc++'s permutation shuffle.

The optional PDF build uses Python 3.12 with ReportLab and the STIX and DejaVu fonts shipped in Matplotlib. The included PDF can be read without these dependencies.

```sh
python -m pip install -r paper/requirements.txt
python paper/render.py
```

[Manuscript source](paper/manuscript.md) uses a small line-oriented format. Lines beginning with `@` insert generated figures and the table from the tracked CSV. References in the PDF are clickable.

## Evidence and limits

The [C++ checks](tests/results.txt) include all 5,913 permutations through size seven and 13,235,034 sum comparisons overall. [Independent checks](tests/geometry.txt) cover small grids, leaf orders, separated pairs and two exact path optima. All three layouts agreed on checksums for 105 traces, yielding 315 benchmark rows.

For the Layers family with 262,144 points, medians over three trials were as follows.

| Layout | Worst prefix calls | Mean calls on mixed random rectangles | Microseconds per operation |
| --- | ---: | ---: | ---: |
| Grid merge | 209 | 85.40 | 2.44 |
| Dyadic | 2,045 | 84.45 | 1.65 |
| Alternating median kd | 1,535 | 84.14 | 3.92 |

The adaptive layout improves the worst prefix on this example, while dyadic was faster on the sampled mixed trace. The benchmark includes seven synthetic families. The lower bound and separation proofs are independent of timing.

**Research status.** The manuscript, proposed proofs, and code were generated with AI assistance. This is a public research draft without independent review or submission. Adjacent strip merges and kd-tree aggregation have substantial prior literature. The proposed contributions are the simultaneous error-sensitive guarantee, the comparison to laminar sums, and the matching family of obstructions. Priority remains unverified.
