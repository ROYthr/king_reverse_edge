"""精确计算带标号初始定向的差值分布 P_n(z)。需 Python 3.10+，无第三方依赖。
用法：python polynomial.py 5
使用逐位布尔运算同时处理所有定向。规模为指数级，建议在普通电脑上只运行 n=4,5,6。
n=7 及以上请优先使用随附的 verify.cjs 做同构类检验。
"""
from functools import lru_cache, reduce
from itertools import combinations
from operator import and_
import sys


def distribution(n):
    if n < 4:
        raise ValueError("n >= 4")
    vertices = range(n)
    edges = list(combinations(vertices, 2))
    m = len(edges)
    size = 1 << m
    all_bits = (1 << size) - 1
    incident = [[] for _ in vertices]
    for j, (a, b) in enumerate(edges):
        step = 1 << j
        # 第 g 位为初图 g 的第 j 个方向位。方向 1 表示 a -> b。
        mask = (all_bits // ((1 << step) + 1)) << step
        incident[a].append((b, step, mask))
        incident[b].append((a, step, all_bits ^ mask))
    allowed = [[1 << j for j, edge in enumerate(edges) if x not in edge]
               for x in vertices]

    def thresholds(rule_b):
        @lru_cache(None)
        def layer(t, s):
            # 返回 n 个整数，第 x 个整数的第 g 位为 U(t,s,x) 在初图 g 上的值。
            if t == 0:
                return (0,) * n
            result = []
            for x in vertices:
                blocked = [(y, mask if s & flag else all_bits ^ mask)
                           for y, flag, mask in incident[x]]
                choices = 0
                for edge in allowed[x]:
                    if rule_b and s & edge:
                        continue
                    sub = layer(t - 1, s ^ edge)
                    ok = all_bits
                    for y, cannot_go in blocked:
                        ok &= cannot_go | sub[y]
                    choices |= ok
                result.append(choices)
            return tuple(result)

        cumulative = [0]
        for t in range(1, m + 1):
            won = reduce(and_, layer(t, 0))
            cumulative.append(won)
            if won == all_bits:
                layer.cache_clear()
                return cumulative
        raise ArithmeticError("有初图不能保证围困")

    A, B = thresholds(False), thresholds(True)
    counts = [0] * len(B)
    for a in range(1, len(A)):
        for b in range(a, len(B)):
            # 两个差集的交集保证使用同一个初图。
            counts[b-a] += ((A[a] ^ A[a-1]) & (B[b] ^ B[b-1])).bit_count()
    assert sum(counts) == size
    while counts[-1] == 0:
        counts.pop()
    return counts


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    coefficients = distribution(n)
    print("n =", n, "  P (ascending coefficients) =", coefficients,
          "  Delta =", len(coefficients)-1)

