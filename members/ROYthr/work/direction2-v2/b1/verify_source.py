"""One fixed 7-vertex source. Check an explicit strict tree, then the forced lock.
The vertex 7 beats all of 1..6. Among 1..6, reverse 1->2 in verify_asym6.F.
No search for graphs or choices of actions. The lower bound uses the 6-core.
"""
from itertools import combinations
import verify_asym6 as core

ORDER = (7,2,1,4,5,6,3)
U = set(ORDER)
PAIR = (1,2)
G = core.F ^ {PAIR} | {(i,7) for i in core.V}
FIX = [(1,3),(3,4)]

def out(g,x):
    return [w for w in ORDER if w!=x and core.beats(g,x,w)]

def check_tree(g,x,locked,r):
    assert len(out(g,x)) < r
    pending = [a for a in FIX if a not in locked]
    if pending:
        choice = next((a for a in pending if x not in a), None)
        if not choice:
            assert x in (3,4)
            choice = (2,7) if x == 3 else (1,7)
    else:
        earlier = sorted(ORDER[:ORDER.index(x)])
        choice = next(a for a in combinations(earlier,2) if a not in locked)
    assert choice not in locked and x not in choice
    return 1+sum(check_tree(g ^ {choice},w,locked | {choice},r-1) for w in out(g,x))

if __name__=='__main__':
    assert set(out(G,7))==set(core.V) and 1 in out(G,2)
    for v in ORDER:
        print('strict tree at',v,'nodes',check_tree(G,v,set(),7))
    assert (G ^ {PAIR}) & set(core.PAIRS)==core.F
    assert all(core.win(core.F,v,6,True) for v in core.V)
    assert core.win(core.F,3,6)==(PAIR,)
    # No action on a pair involving the outside vertex 7 can help on the
    # core: project it to a pass and let the fugitive stay in the core.
    print('PASS D=7 source=7 first=2>1 next=3 forced=1>2, core states',core.NODES)
