#include "grid_merge.hpp"
#include <chrono>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
using namespace gmt;
using std::vector;
using Clock = std::chrono::steady_clock;
using Rng = std::mt19937_64;

static void shuffle(vector<int>& a, Rng& rng) {
    for (int i = int(a.size()); i>1; --i) std::swap(a[i-1], a[rng()%i]);
}
static int digits(int k, int t) {
    const int p[] = {1,3,0,2};
    int y = 0;
    for (int z=1; z<t; z*=4) { y += p[k%4]*z; k/=4; }
    return y;
}
static vector<int> points(std::string family, int m, Rng& rng) {
    int n = m*m;
    vector<int> a(n);
    std::iota(a.begin(),a.end(),0);
    if (family=="shuffle") shuffle(a,rng);
    if (family=="needle") {
        int x = m;
        for (int j=0; j<n; ++j) {
            if (j%m == 0) a[j/m] = j;
            else a[x++] = j;
        }
    }
    if (family=="double") {
        int x = 2*m;
        for (int j=0; j<n; ++j) {
            if (j%m < 2) a[(j%m)*m+j/m] = j;
            else a[x++] = j;
        }
    }
    if (family=="layers") {
        int x = 0;
        for (int hi=1; hi<=m; hi*=2)
            for (int j=0; j<m; ++j)
                for (int r=hi/2; r<hi; ++r) a[x++] = j*m+r;
    }
    if (family=="noise") {
        vector<int> order = a;
        shuffle(order,rng);
        order.resize(m);
        vector<int> vals = order;
        shuffle(vals,rng);
        for (int j=0; j<m; ++j) a[order[j]]=vals[j];
    }
    if (family=="tiles") {
        // x digits (i,k,j), y digits (j,pi(k),i). Fix d=4.
        const int d = 4, t = n/(d*d);
        for (int i=0; i<d; ++i) for (int j=0; j<d; ++j) for (int k=0; k<t; ++k)
            a[(i*t+k)*d+j]=(j*t+digits(k,t))*d+i;
    }
    return a;
}
struct Op { Box box; bool change; Affine f; };
static vector<Op> workload(int n, int count, Rng& rng) {
    vector<Op> ops;
    auto coord = [&]{return int(rng()%n);};
    for (int i=0; i<count; ++i) {
        int a=coord(), b=coord(), c=coord(), d=coord();
        if (a>b) std::swap(a,b);
        if (c>d) std::swap(c,d);
        ops.push_back({{a,b+1,c,d+1},(i%2)==0,{rng()%4,rng()}});
    }
    return ops;
}
static double micros(Clock::time_point a, Clock::time_point b) {
    return std::chrono::duration<double,std::micro>(b-a).count();
}
int main() {
    const int count = 2048;
    std::cout<<"family,n,trial,layout,nodes,prefix_max,term_lower,mean_visits,build_ms,us_per_op,checksum\n";
    for (int m : {32,64,128,256,512}) {
        const int n = m*m;
        for (std::string family : {"diagonal","needle","double","layers","noise","tiles","shuffle"}) {
            for (int trial=0; trial<3; ++trial) {
                Rng rng(402901+trial+n), queries(77227+trial+n);
                auto p = points(family,m,rng);
                const auto ops = workload(n,count,queries);
                Word reference = 0;
                for (int step=0; step<3; ++step) {
                    int idx = (step+trial)%3;
                    auto mode = std::array{Layout::grid_merge, Layout::dyadic, Layout::kd}[idx];
                    auto start = Clock::now();
                    Tree tree(p,{},mode);
                    auto built = Clock::now();
                    Word digest=0, visits=0;
                    for (const auto& op : ops) {
                        if (op.change) tree.apply(op.box,op.f);
                        else digest = digest*1000003 + tree.sum(op.box);
                        visits += tree.last_visits();
                    }
                    auto done = Clock::now();
                    if (step && digest != reference) throw std::runtime_error("checksum");
                    reference = digest;
                    std::cout<<family<<','<<n<<','<<trial<<','<<
                        std::array{"gmt","dyadic","kd"}[idx]<<','<<tree.node_count()<<','
                        <<tree.prefix_max()<<','<<tree.prefix_terms_lower_bound()<<','
                        <<std::fixed<<std::setprecision(4)
                        <<double(visits)/count<<','<<micros(start,built)/1000<<','
                        <<micros(built,done)/count<<','<<digest<<'\n';
                }
            }
            std::cout.flush();
        }
    }
}
