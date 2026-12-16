"""B1 弱来源命题的一张强连通、无非平凡自同构六点图。仅依赖标准库。

运行 python verify_asym6.py。点号从 1 起，ij 代表无序点对。跳过记作 00。
每晨先检查原价，再枚举不接触当前点的动作。后继按全称量词检查。
若无出邻仍须有合法动作。固定单锁时只冻结指定点对，其余动作可重翻或跳过。
"""
from functools import lru_cache
from itertools import combinations, permutations

V = tuple(range(1, 7))
PAIRS = tuple(combinations(V, 2))
PASS = (0, 0)
F = frozenset({(1, 3), (3, 5), (3, 6)})  # T6 中只反转这三对
LOCK = (2, 5)
NODES = 0


def beats(g, v, u):
    return (v < u) != ((min(u, v), max(u, v)) in g)


def neighbors(g, v):
    return tuple(u for u in V if u != v and beats(g, v, u))


def flip(g, a):
    return g if a == PASS else g ^ {a}


@lru_cache(None)
def win(g, v, r, strict=False, banned=frozenset()):
    global NODES
    if NODES >= 100_000:
        raise RuntimeError('state limit exceeded, no result')
    NODES += 1
    nb = neighbors(g, v)
    if len(nb) >= r:
        return ()
    good = []
    for a in PAIRS if strict else PAIRS+(PASS,):
        if v in a or a in banned:
            continue
        g2 = flip(g, a)
        banned2 = banned | {a} if strict else banned
        if all(win(g2, u, r-1, strict, banned2) for u in nb):
            good.append(a)
    return tuple(good)


def check(label, observed, expected):
    print(label, observed)
    if observed != expected:
        raise AssertionError((label, observed, expected))


if __name__ == '__main__':
    check('Out-neighbors:', [neighbors(F, v) for v in V],
          [(2,4,5,6), (3,4,5,6), (1,4), (5,6), (3,6), (3,)])
    cycle = (1,2,4,5,6,3,1)
    check('Hamilton cycle:', all(beats(F, u, v) for u,v in zip(cycle, cycle[1:])), True)
    check('Automorphisms:', sum(all(beats(F,u,v) == beats(F,p[u-1],p[v-1])
                                   for u,v in PAIRS) for p in permutations(V)), 1)
    check('Strict all starts in six days:', all(win(F,v,6,True) for v in V), True)
    check('Fail liberal budget five:', [v for v in V if not win(F,v,5)], [1,3])
    check('Common at 3:', win(F,3,6), ((1,2),))
    check('Strict at 3:', win(F,3,6,True), ((1,2),))
    check('Every other legal first action at 3 loses on move to 1:',
          all(not win(flip(F,a),1,5) for a in PAIRS+(PASS,) if 3 not in a and a != (1,2)), True)
    check('Liberal 25 at 1:', LOCK in win(F,1,6), True)
    check('Walk to 2 and ban 25 only:', win(flip(F,LOCK),2,5,False,frozenset({LOCK})), ())
    check('Independent strict starts at 1:', win(F,1,6,True),
          ((3,4), (3,5), (3,6), (4,5), (4,6), (5,6)))
    print('PASS, total states =', NODES)
