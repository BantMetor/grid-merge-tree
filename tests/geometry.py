"""Independent small-instance checks for the geometric arguments (Python 3.10+)."""
from itertools import combinations, permutations, product
from fractions import Fraction


def rank_grid(n, b):
    for cuts in combinations(range(1,n), b-1):
        yield tuple(sum(x >= c for c in cuts) for x in range(n))


def profile(p):
    # All square interval grids, not only grids visited by the algorithm.
    n = len(p)
    for b in range(1,n+1):
        labels = list(rank_grid(n,b))
        yield max(len(set(zip(u,(v[j] for j in p)))) for u,v in product(labels, repeat=2))


def simulate(coords):
    # Tuples of ranks, one entry for every axis. Independent set-based rounds.
    n, d = len(coords), len(coords[0])
    b, cells, data = n, set(coords), []
    while True:
        deg = [[sum(c[a] == i for c in cells) for i in range(b)] for a in range(d)]
        data.append((b, len(cells), max(map(max,deg))))
        if b == 1:
            return data
        good = [[i for i in range(0,b-1,2) if b*(r[i]+r[i+1]) <= 4*len(cells)] for r in deg]
        k = min(map(len,good))
        assert 6*k >= b and 2*k <= b
        maps = [[i-sum(j < i for j in row[:k]) for i in range(b)] for row in good]
        cells = {tuple(maps[a][x] for a,x in enumerate(c)) for c in cells}
        b -= k


def test_grids():
    total = 0
    for n in range(1,7):
        for p in permutations(range(n)):
            occ = list(profile(p))
            hist = simulate(list(enumerate(p)))
            for D in range(1,n+1):
                K = max([0]+[e-D*b for b,e in enumerate(occ,1)])
                for b,e,g in hist:
                    assert e <= D*b+K
                    assert g <= b and b*g <= 4*min(n,b*D+K)
                total += 1
    return total


def test_orders():
    # Evaluate all leaf orders on every permutation through length five.
    # Prefix transitions depend solely on the order, without a tree model.
    cases = 0
    for n in range(2,6):
        for p in permutations(range(n)):
            occ = list(profile(p))
            for order in permutations(range(n)):
                worst = max(sum((a<c) != (b<c) for a,b in zip(row,row[1:]))
                            for row in (order,tuple(p[x] for x in order))
                            for c in range(1,n))
                assert all(e-1 <= 2*(b-1)*worst for b,e in enumerate(occ,1))
                cases += 1
    return cases


def pi(k, t):
    # Apply 2413 to each base-four digit separately.
    if t == 1:
        return 0
    return 4*pi(k//4,t//4) + [1,3,0,2][k%4]


def tiles(m,h,d):
    # Integer coordinates in units of 1 / (4*m*t*m**(d-1)).
    t = 4**h
    count = m**(d-1)
    scale = 4*m*t*count
    points = []
    keys = []
    for macro in product(range(m),repeat=d):
        for k in range(t):
            loc = []
            for axis in range(d):
                tag = 0
                for j,x in enumerate(macro):
                    if j != axis:
                        tag = tag*m+x
                r = pi(k,t) if axis == 1 else k
                loc.append((4*macro[axis]+1)*t*count + 2*r*count + 2*tag+1)
            points.append(tuple(loc))
            keys.append((macro,k))
    return points,keys,scale


def test_tiles():
    total = 0
    for m,h,d in [(1,3,2),(2,3,2),(3,2,2),(4,2,2),(2,2,3),(3,1,3),(2,1,4)]:
        p,keys,scale = tiles(m,h,d)
        ranks = [{x:i for i,x in enumerate(sorted(col))} for col in zip(*p)]
        assert all(len(r)==len(p) for r in ranks)
        for b,e,g in simulate([tuple(a[x] for a,x in zip(ranks,pt)) for pt in p]):
            assert e <= (1+8*2**d*d)*m**(d-1)*b
            assert g <= b**(d-1)
        for i,j in combinations(range(len(p)),2):
            dist = max(abs(x-y) for x,y in zip(p[i],p[j]))
            for s in range(h+1):
                a,u = keys[i]
                b,v = keys[j]
                if a != b or (u >> (2*(h-s))) != (v >> (2*(h-s))):
                    assert dist * (2*m*4**s) >= scale
                    total += 1
    return total


def exact_path():
    # Minimum L-infinity Hamiltonian path by subset DP on two small examples.
    out = []
    for m,h in [(1,2),(2,1)]:
        p,_,scale = tiles(m,h,2)
        n = len(p)
        dist = [[max(abs(x-y) for x,y in zip(a,b)) for a in p] for b in p]
        dp = [[scale*n]*n for _ in range(1<<n)]
        for i in range(n):
            dp[1<<i][i] = 0
        for mask in range(1,1<<n):
            for i in range(n):
                prev = mask ^ (1<<i)
                if prev and mask & (1<<i):
                    dp[mask][i] = min(dp[prev][j]+dist[i][j] for j in range(n) if prev & (1<<j))
        best = Fraction(min(dp[-1]),scale)
        lower = Fraction(3,4)*sum(Fraction(m*m*4**s-1,2*m*4**s) for s in range(h+1))
        assert best >= lower
        out.append((m,h,str(best),str(lower)))
    return out


if __name__ == "__main__":
    print("grid profiles and degree bounds:",test_grids())
    print("leaf orders and supports:",test_orders())
    print("separated point-pair levels:",test_tiles())
    print("(m, h, optimum path, lower bound):",exact_path())
