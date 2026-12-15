"""Restricted cash experiments. Requires the original 10.keys, 10.vals and failures1.tsv.
python cash.py path/to/goal
"""
from pathlib import Path
from functools import lru_cache
from itertools import permutations
import sys, numpy as np
base=Path(sys.argv[1])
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
def check(start,x0,T,mode,limit=500000):
    calls=0
    actions={}
    @lru_cache(None)
    def win(locked,x):
        nonlocal calls
        calls+=1
        if calls>limit:raise RuntimeError("limit")
        d=T-locked.bit_count()
        if d<=0:return False
        m=start^locked;g=decode(m);N=g[x];deg=len(bits[N])
        if deg>=d:
            if deg>d or mode=='strict':return False
            if mode=='any':ok=next(triangle(g,N,locked),None)
            elif mode=='dom':ok=next((p for p in triangle(g,N,locked) if all((g[y]&N).bit_count()==deg-2 for y in p)),None)
            elif mode=='third':ok=deg>=3
            elif mode=='alltri':ok=next(triangle(g,N,0),None)
            elif mode=='late':ok=(d==3)
            elif mode=='late3tri':ok=(d==3 and next(triangle(g,N,locked),None))
            elif mode=='any4':ok=deg>=4 and next(triangle(g,N,locked),None)
            else:raise ValueError()
            if not ok:return False
        if look(m)[0][x]>d:return False
        if not N:
            for j,e in enumerate(edges):
                if x not in e and not locked>>j&1:
                    actions[locked,x]=j
                    return True
            return False
        # Heuristic only; the s* value is never a lower bound for relaxed modes.
        choices=[]
        for j,e in enumerate(edges):
            if x in e or locked>>j&1:continue
            a,s=look(m^(1<<j))
            if max(a[y] for y in bits[N])>=d:continue
            ys=sorted(bits[N],key=lambda y:(s[y],a[y]),reverse=True)
            choices.append((max(s[y] for y in ys),sum(s[y] for y in ys),j,ys))
        for _,__,j,ys in sorted(choices):
            if all(win(locked|(1<<j),y) for y in ys):
                actions[locked,x]=j
                return True
        return False
    ans=win(0,x0);win.cache_clear()
    assert ans
    return actions

import gzip
def compact(start,x0,T,actions):
    seen={}
    def walk(L,x):
        if (L,x) in seen:return
        e=actions[L,x]
        seen[L,x]=e
        for y in bits[decode(start^L)[x]]:
            walk(L|(1<<e),y)
    walk(0,x0)
    return seen
with gzip.open('triangle31.txt.gz','wt',encoding='ascii') as f:
    for line in (base/"failures1.tsv").read_text().splitlines():
        idx,mask,x,a,s,t,g,*_=map(int,line.split())
        assert look(mask)[0][x-1]==a and look(mask)[1][x-1]==s
        actions=check(mask,x-1,s,'late3tri')
        c=compact(mask,x-1,s,actions)
        print(idx,len(c),flush=True)
        print('#',idx,mask,x,s,len(c),file=f)
        for (L,y),e in sorted(c.items()):
            print(L,y+1,e,file=f)

