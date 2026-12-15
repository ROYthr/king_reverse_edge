"""Restricted cash experiments. Requires the original 10.keys, 10.vals and failures1.tsv.
python cash.py path/to/goal
"""
from pathlib import Path
from functools import lru_cache
from itertools import permutations
import sys, numpy as np
base=Path(sys.argv[1] if len(sys.argv)>1 else "../king_new/goal")
keys=np.memmap(base/"10.keys",dtype="<u8",mode="r")
vals=np.memmap(base/"10.vals",dtype="u1",mode="r").reshape(-1,2,10)
bits=[tuple(i for i in range(10) if x>>i&1) for x in range(1024)]
edges=[(i,j) for i in range(9,0,-1) for j in range(i-1,-1,-1)]
edgebit={(a,b):1<<z for z,(i,j) in enumerate(edges) for a,b in [(i,j),(j,i)]}
@lru_cache(180000)
def decode(mask):
    g=[1024-(2<<i) for i in range(10)]
    while mask:
        e=mask&-mask;mask-=e
        i,j=edges[e.bit_length()-1];g[i]^=1<<j;g[j]^=1<<i
    return tuple(g)
@lru_cache(180000)
def look(mask):
    g=decode(mask)
    color=[(len(bits[q]),tuple(sorted((len(bits[g[y]]) for y in bits[q]),reverse=True))) for q in g]
    groups={}
    for x,c in enumerate(color):groups.setdefault(c,[]).append(x)
    order=sorted(groups,reverse=True)
    seq=[groups[c] for c in order]
    def test(i,p,key):
        if i==len(seq):return key,p
        def add(q):
            new=key
            a=p+q
            for j in range(len(p),len(a)):
                for t in a[:j]:new=(new<<1)|((g[a[j]]>>t)&1)
            return test(i+1,a,new)
        return min(add(q) for q in permutations(seq[i]))
    key,p=test(0,(),0)
    idx=int(keys.searchsorted(np.uint64(key)))
    assert int(keys[idx])==key
    return tuple(tuple(int(row[p.index(i)]) for i in range(10)) for row in vals[idx])
def triangle(g,U,allowed):
    for a in bits[U]:
        for b in bits[g[a]&U]:
            for c in bits[g[b]&U]:
                if g[c]>>a&1 and not (allowed & (edgebit[a,b]|edgebit[b,c]|edgebit[c,a])):
                    yield (a,b,c)

from functools import lru_cache
def experiment(start, x0, T,limit=85000):
    # new sink y. When x->y has been reversed, a path through y necessarily goes to x.
    states=0
    actions={}
    @lru_cache(None)
    def go(U,x,changed):
        nonlocal states
        states+=1
        if states>limit:raise RuntimeError('limit')
        t=T-U.bit_count()-int(changed!=10)
        if x==10 and changed==10:return t>=1
        if t<=0:return False
        mask=start^U
        old=decode(mask)
        if x==10:N=1<<changed
        else:N=old[x]
        sink=(x!=10 and x!=changed)
        if len(bits[N])+int(sink)>=t:return False
        if x<10 and look(mask)[1][x]>t-int(changed==10 and False):return False
        choices=[]
        for j,e in enumerate(edges):
            if x in e or U>>j&1:continue
            s=look(mask^(1<<j))[1]
            if any(s[i]>=t for i in bits[N]):continue
            r=t-1-int(changed==10)
            if changed==10 and max((s[y] for y in bits[N]),default=0)>r:continue
            ys=sorted(bits[N],key=lambda y:s[y],reverse=True)
            if sink:ys.append(10)
            choices.append((max((s[y] for y in bits[N]),default=0),sum(s[y] for y in bits[N]),j,U|(1<<j),changed,ys))
        if changed==10:
            # restrict the one change to cases where it is legal
            s=look(mask)[1]
            if all(s[i]<t-1 for i in bits[N]):
                for v in range(10):
                    if x!=v and s[v]<=t-3:
                        choices.append((max((s[y] for y in bits[N]),default=0),sum(s[y] for y in bits[N])+s[v],45+v,U,v,bits[N]+(10,)))
        for _,__,j,Q,v,ys in sorted(choices):
            if all(go(Q,y,v) for y in ys):
                actions[U,x,changed]=j
                return True
        return False
    result=go(0,x0,10)
    print("positive-only",start,result,states,flush=True)
    if result:
        def verify(L,x):
            if (L,x) in seen:return
            seen.add((L,x))
            q=L>>45;v=10 if not q else q.bit_length()-1
            n=T-L.bit_count()
            assert n>0
            if x==10 and v==10:
                assert L.bit_count()<45
                return
            U=L&((1<<45)-1)
            nxt=list(bits[decode(start^U)[x]]) if x!=10 else [v]
            if x!=v and x!=10:nxt.append(10)
            assert len(nxt)<n
            j=actions[U,x,v];assert not L>>j&1
            assert x not in (edges[j] if j<45 else (10,j-45))
            for y in nxt:verify(L|1<<j,y)
        seen=set();verify(0,x0)
        print("OK verified",len(seen),flush=True)
    return result
if __name__=='__main__':
    experiment(19381111761457,1,14)

