#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <stdexcept>
#include <utility>
#include <vector>

namespace gmt {
// Ranks 0..n-1, rectangular ranges are half open. Scalars are in Z/(2^64).
using Word = std::uint64_t;
struct Box { int x0, x1, y0, y1; };
struct Affine { Word a = 1, b = 0; };
enum class Layout { grid_merge, dyadic, kd };

class Tree {
    struct Node {
        Box box;
        int size = 1, degree = 0;
        std::array<int,4> child{};
        Word sum = 0;
        Affine tag{};
    };
    struct Cell { int x, y, node; };
    std::vector<Node> nodes;
    int n, root = -1;
    std::uint64_t visits = 0;
    std::int64_t term_bound = 1;

    int join(const std::array<int,4>& ids, int count) {
        if (count == 1) return ids[0];  // suppress all unary nodes
        Node p{};
        p.box = nodes[ids[0]].box;
        p.child = ids;
        p.degree = count;
        p.size = 0;
        for (int j = 0; j < count; ++j) {
            const Node& q = nodes[ids[j]];
            p.box.x0 = std::min(p.box.x0,q.box.x0);
            p.box.x1 = std::max(p.box.x1,q.box.x1);
            p.box.y0 = std::min(p.box.y0,q.box.y0);
            p.box.y1 = std::max(p.box.y1,q.box.y1);
            p.sum += q.sum;
            p.size += q.size;
        }
        nodes.push_back(p);
        return int(nodes.size())-1;
    }

    // Both axes use the OLD grid. A pair costs the sum of its two degrees.
    static int eligible(const std::vector<int>& d, int cap) {
        int k = 0;
        for (int i = 0; i+1 < int(d.size()); i += 2) k += (d[i]+d[i+1] <= cap);
        return k;
    }
    static void remap(std::vector<int>& d, int cap, int k) {
        int j = 0;
        for (int i = 0; i < int(d.size()); ) {
            bool take = k && !(i&1) && i+1 < int(d.size()) && d[i]+d[i+1] <= cap;
            d[i++] = j;
            if (take) { d[i++] = j; --k; }
            ++j;
        }
    }
    static void counting_sort(const std::vector<Cell>& from, std::vector<Cell>& to,
                              std::vector<int>& pos, int b, int Cell::*axis) {
        pos.assign(b,0);
        for (Cell c : from) ++pos[c.*axis];
        int total = 0;
        for (int& v : pos) { int old = v; v = total; total += old; }
        for (Cell c : from) to[pos[c.*axis]++] = c;
    }
    int construct_grid(bool dyadic) {
        std::vector<Cell> cells, scratch;
        std::vector<int> dx,dy,pos;
        cells.reserve(n);
        for (int i = 0; i < n; ++i) cells.push_back({i,nodes[i].box.y0,i});
        for (int b = n; b > 1; ) {
            // Each of 2(b-1) cuts changes side at most 2q times in any
            // leaf order representing all prefixes with q laminar sums.
            std::int64_t denom = 4LL*(b-1);
            term_bound = std::max(term_bound,(std::int64_t(cells.size())-1+denom-1)/denom);
            dx.assign(b,0); dy.assign(b,0);
            for (Cell c : cells) { ++dx[c.x]; ++dy[c.y]; }
            int cap = dyadic ? n : int(4LL*int(cells.size())/b);
            int k = std::min(eligible(dx,cap),eligible(dy,cap));
            if (!k) throw std::logic_error("coarsening stalled");
            remap(dx,cap,k); remap(dy,cap,k);
            b -= k;
            for (Cell& c : cells) { c.x = dx[c.x]; c.y = dy[c.y]; }
            scratch.resize(cells.size());
            counting_sort(cells,scratch,pos,b,&Cell::y);
            counting_sort(scratch,cells,pos,b,&Cell::x);
            int out = 0;
            for (int i = 0; i < int(cells.size()); ) {
                Cell c = cells[i];
                std::array<int,4> ids{};
                int count = 0;
                do { ids[count++] = cells[i++].node; }
                while (i < int(cells.size()) && cells[i].x == c.x && cells[i].y == c.y);
                cells[out++] = {c.x,c.y,join(ids,count)};
            }
            cells.resize(out);
        }
        return cells.front().node;
    }
    int construct_kd(std::vector<int>& ids, int lo, int hi, bool y) {
        if (hi-lo == 1) return ids[lo];
        const int mid = lo+(hi-lo)/2;
        std::nth_element(ids.begin()+lo,ids.begin()+mid,ids.begin()+hi,[&](int i, int j) {
            return y ? nodes[i].box.y0 < nodes[j].box.y0 : i < j;
        });
        int a = construct_kd(ids,lo,mid,!y);
        int b = construct_kd(ids,mid,hi,!y);
        return join({a,b,0,0},2);
    }
    void put(int u, Affine f) {
        Node& v = nodes[u];
        v.sum = f.a*v.sum + f.b*Word(v.size);
        v.tag = {f.a*v.tag.a, f.a*v.tag.b+f.b};
    }
    template<bool update>
    Word visit(int u, const Box& r, Affine f) {
        ++visits;
        Node& v = nodes[u];
        const Box& b = v.box;
        if (b.x1 <= r.x0 || r.x1 <= b.x0 || b.y1 <= r.y0 || r.y1 <= b.y0) return 0;
        if (r.x0 <= b.x0 && b.x1 <= r.x1 && r.y0 <= b.y0 && b.y1 <= r.y1) {
            if constexpr (update) put(u,f);
            return v.sum;
        }
        if (v.tag.a != 1 || v.tag.b != 0) {
            for (int j = 0; j < v.degree; ++j) put(v.child[j], v.tag);
            v.tag = {};
        }
        Word sum = 0;
        for (int j = 0; j < v.degree; ++j) {
            int c = v.child[j];
            Word answer = visit<update>(c,r,f);
            if constexpr (update) sum += nodes[c].sum;
            else sum += answer;
        }
        if constexpr (update) v.sum = sum;
        return sum;
    }
    static bool empty(Box r) { return r.x0 >= r.x1 || r.y0 >= r.y1; }
public:
    explicit Tree(const std::vector<int>& y, const std::vector<Word>& w = {},
                  Layout layout = Layout::grid_merge) : n(int(y.size())) {
        if (y.empty() || y.size() > 1'000'000'000 || (!w.empty() && y.size() != w.size()))
            throw std::invalid_argument("expected 1..10^9 points and optional matching weights");
        nodes.reserve(2*y.size()-1);
        std::vector<int> ids(n,-1);
        for (int i = 0; i < n; ++i) {
            if (y[i] < 0 || y[i] >= n || ids[y[i]] != -1)
                throw std::invalid_argument("y must be a zero-based permutation");
            ids[y[i]] = i;
            Node leaf{};
            leaf.box = {i,i+1,y[i],y[i]+1};
            leaf.sum = w.empty() ? 0 : w[i];
            nodes.push_back(leaf);
        }
        root = layout == Layout::kd ? construct_kd(ids,0,n,false)
                                    : construct_grid(layout == Layout::dyadic);
    }
    void apply(Box r, Affine f) {
        visits = 0;
        if (!empty(r)) visit<true>(root,r,f);
    }
    Word sum(Box r) {
        visits = 0;
        return empty(r) ? 0 : visit<false>(root,r,{});
    }
    std::uint64_t last_visits() const { return visits; }
    std::size_t node_count() const { return nodes.size(); }
    // Lower bound for the best possible worst prefix term count in the
    // single-laminar-family model. The kd baseline observes no grids.
    std::int64_t prefix_terms_lower_bound() const { return term_bound; }
    // Exact maximum number of calls for a rank prefix, including the root.
    // Every rectangle takes <= 1 + 4*(prefix_max()-1) calls.
    std::int64_t prefix_max() const {
        std::vector<std::int64_t> x(n+1), y(n+1);
        for (const Node& v : nodes) if (v.degree) {
            x[v.box.x0+1] += v.degree; x[v.box.x1] -= v.degree;
            y[v.box.y0+1] += v.degree; y[v.box.y1] -= v.degree;
        }
        std::int64_t a = 0,b = 0,best = 0;
        for (int i = 0; i < n; ++i) {
            a += x[i]; b += y[i];
            best = std::max({a,b,best});
        }
        return 1+best;
    }
};
} // namespace gmt
