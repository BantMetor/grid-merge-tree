#include "grid_merge.hpp"
#include <iostream>
#include <numeric>
#include <random>
#include <string>
using namespace gmt;
using std::vector;
static std::uint64_t checks = 0, prefixes = 0, trees = 0, updates = 0;
static void require(bool ok, const char* why) {
    if (!ok) throw std::runtime_error(why);
}

struct Check {
    int n;
    const vector<int>& p;
    vector<Word> values;
    Tree t;
    std::uint64_t bound;
    Check(const vector<int>& perm, Layout mode)
        : n(int(perm.size())), p(perm), values(n,7), t(perm,values,mode) {
        ++trees;
        require(t.node_count() <= 2*p.size()-1, "space");
        std::uint64_t worst = 0;
        for (int i = 1; i <= n; ++i) {
            t.sum({0,i,0,n});
            worst = std::max(worst,t.last_visits());
            t.sum({0,n,0,i});
            worst = std::max(worst,t.last_visits());
        }
        prefixes += 2*n;
        require(worst == std::uint64_t(t.prefix_max()),"prefix maximum");
        require(t.prefix_terms_lower_bound() >= 1 &&
                t.prefix_terms_lower_bound() <= t.prefix_max(),"prefix term bound");
        bound = 1+4*(worst-1);
    }
    bool in(int i, Box b) const {
        return b.x0 <= i && i < b.x1 && b.y0 <= p[i] && p[i] < b.y1;
    }
    void update(Box r, Affine f) {
        t.apply(r,f);
        require(t.last_visits() <= bound,"update bound");
        for (int i=0; i<n; ++i) if (in(i,r)) values[i] = f.a*values[i]+f.b;
        ++updates;
    }
    void query(Box r) {
        Word v = 0;
        for (int i=0; i<n; ++i) if (in(i,r)) v += values[i];
        require(t.sum(r) == v,"sum mismatch");
        require(t.last_visits() <= bound,"query bound");
        ++checks;
    }
};

int main() {
    // One point per cell of the order-32 grid. For powers of two, until
    // this scale all pairs have equal cost. ceil((32^2-1)/(4*31)) = 9.
    vector<int> grid(1024);
    for (int i=0; i<1024; ++i) grid[i] = (i%32)*32+i/32;
    require(Tree(grid).prefix_terms_lower_bound()==9,"grid obstruction");
    for (vector<int> bad : vector<vector<int>>{{},{0,0},{-1},{1}}) {
        try { Tree x(bad); require(false,"input validation"); }
        catch (const std::invalid_argument&) {}
    }
    try { Tree x({0},{1,2}); require(false,"weight count"); }
    catch (const std::invalid_argument&) {}
    for (int n=1; n<=7; ++n) {
        vector<int> p(n);
        std::iota(p.begin(),p.end(),0);
        do {
            Check s(p,Layout::grid_merge);
            for (int a=0; a<n; ++a) for (int b=a+1; b<=n; ++b)
            for (int c=0; c<n; ++c) for (int d=c+1; d<=n; ++d) {
                Box r{a,b,c,d};
                s.query(r);
                s.update(r,{Word((a+b+c+d)%4),Word(1+a+2*c)});
                s.query(r);
                s.query({0,n,0,n});
            }
            for (int i=0; i<n; ++i) s.query({i,i+1,0,n});
        } while (std::next_permutation(p.begin(),p.end()));
    }
    std::cout<<"exhaustive permutations="<<trees<<" sum_checks="<<checks<<"\n";
    std::mt19937_64 rng(89310013);
    for (Layout mode : {Layout::grid_merge, Layout::kd, Layout::dyadic}) {
        for (int rep=0; rep<120; ++rep) {
            int n = rep==119 ? 4097 : int(rng()%320)+1;
            vector<int> p(n);
            std::iota(p.begin(),p.end(),0);
            std::shuffle(p.begin(),p.end(),rng);
            Check s(p,mode);
            auto coord = [&] {return int(rng()%Word(n+5))-2;};
            for (int j=0; j<1600; ++j) {
                Box r{coord(),coord(),coord(),coord()};
                if (j%13) {
                    if (r.x0>r.x1) std::swap(r.x0,r.x1);
                    if (r.y0>r.y1) std::swap(r.y0,r.y1);
                }
                if (j%31==0) r = {0,n,0,n};
                if (j%5<3) s.update(r,{(j%3==0 ? rng() : Word(j%3-1)),rng()});
                else s.query(r);
            }
            for (int i=0; i<n; ++i) s.query({i,i+1,0,n});
        }
    }
    std::cout<<"ok trees="<<trees<<" updates="<<updates<<" sum_checks="<<checks
             <<" prefix_visits_checked="<<prefixes<<"\n";
}
