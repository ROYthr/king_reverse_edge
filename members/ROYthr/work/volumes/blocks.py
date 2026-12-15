"""Exact ordered-block parameter Q for small tournaments. Python 3.10+, no dependencies.
Usage: python blocks.py 8 6-2   (all edges point right except 6 -> 2)
       python blocks.py --check
"""
from itertools import combinations, permutations
from functools import lru_cache
import sys
import json


def graph(n, backward=()):
    rows = [(1 << n) - (2 << i) for i in range(n)]
    for u, v in backward:
        if not 1 <= v < u <= n or not (rows[v-1] >> (u-1)) & 1:
            raise ValueError("Invalid or duplicate edge, expected larger-smaller")
        rows[v-1] ^= 1 << (u-1)
        rows[u-1] |= 1 << (v-1)
    return rows


def points(s):
    while s:
        b = s & -s
        yield b.bit_length() - 1
        s -= b


def solve(rows):
    n = len(rows)
    incoming = [((1 << n)-1) ^ (1 << i) ^ rows[i] for i in range(n)]
    choice = {}
    inf = n*n + 2

    @lru_cache(None)
    def f(s, k):
        if not s:
            return 0 if k == 0 else inf
        m = s.bit_count()
        if not k <= m <= 3*k:
            return inf
        ans = inf
        for size in range(max(1, m - 3*(k-1)), min(3, m - k + 1)+1):
            for block in combinations(points(s), size):
                b = sum(1 << i for i in block)
                if size == 3 and any((rows[i] & b).bit_count() != 1 for i in block):
                    continue
                rest = s ^ b
                c = sum((incoming[i] & rest).bit_count() for i in block)
                if c + k >= ans:
                    continue
                value = c + max(k, f(rest, k-1))
                if value < ans:
                    ans = value
                    choice[s, k] = b
        return ans

    s = (1 << n) - 1
    best, k = min((f(s, l), l) for l in range((n+2)//3, n+1))
    ell = k
    prefix = []
    blocks = []
    total = 0
    while s:
        b = choice[s, k]
        s ^= b
        k -= 1
        total += sum((incoming[i] & s).bit_count() for i in points(b))
        prefix.append(total)
        blocks.append([i+1 for i in points(b)])
    assert max([0] + [a+ell-j for j,a in enumerate(prefix)]) == best
    f.cache_clear()
    return dict(n=n, Q=best, lambda_value=3*best-n, blocks=blocks,
                prefix=prefix, empty_blocks=best-ell)


def brute(rows):
    # Separate verification: enumerate every vertex order and every admissible cut.
    n = len(rows)
    ans = n*n+2
    def cut(order, pos, j, count, r):
        nonlocal ans
        if pos == n:
            ans = min(ans, j+r)
            return
        for end in range(pos+1, min(pos+3,n)+1):
            group = order[pos:end]
            if len(group) == 3:
                if not all(sum((rows[v]>>w)&1 for w in group)==1 for v in group):
                    continue
            a = count + sum((rows[v]>>w)&1 for w in group for v in order[end:])
            cut(order, end, j+1, a, max(r, a-j))
    for order in permutations(range(n)):
        cut(order, 0, 0, 0, 0)
    return ans


def thresholds(d):
    t=(d-1)//3
    B=d+d//2
    L=B-t
    q=L+(B+7)//2+1
    assert 2*(q-L)>B+7 and 2*(q-1-L)<=B+7
    # Check all m for which the lower bound on F is not already sufficient by m>=5.
    for m in range(5):
        for h in range(m//3+1):
            F=max(3*h,m*(m-1)//2-h-d)
            assert m+2*h-F <= d
    return dict(d=d,t=t,L=L,n=3*q+d,beta=2*L+d-2)


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        cases = 0
        for n in (3,4,5):
            e = [(v,u) for u,v in combinations(range(1,n+1),2)]
            for mask in range(1 << len(e)):
                g = graph(n,[e[i] for i in points(mask)])
                assert solve(g)["Q"] == brute(g)
                cases += 1
        print("Verified Q on", cases, "labeled tournaments.")
        for n in range(1, 11):
            assert solve(graph(n))["Q"] == (n+1)//2
        for d in range(3,8):
            print(thresholds(d))
    else:
        if len(sys.argv) < 2:
            raise SystemExit(__doc__)
        n = int(sys.argv[1])
        if n < 1:
            raise ValueError("n must be positive")
        g = graph(n, (tuple(map(int, arg.split("-"))) for arg in sys.argv[2:]))
        print(json.dumps(solve(g), indent=2))

