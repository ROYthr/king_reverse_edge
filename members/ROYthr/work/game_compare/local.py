"""Check the last-slot lemma from its necessary numerical inequalities.
Each active vertex can have external edges, with the external endpoint irrelevant:
if it is used in a three-edge star, the proof treats that case separately.
"""
from itertools import combinations,combinations_with_replacement,product
from collections import Counter

def verify():
 counts=Counter()
 for k in [3,4,5,6]:
    pairs=list(combinations(range(k),2))
    for S in range({3:7,4:3,5:3,6:1}[k]):
        W=S+3
        for ls in combinations_with_replacement(range(S+1),k):
            if ls[0]+ls[1]<S: continue
            for demand in product([1,2], repeat=k):
                ds=[x+y for x,y in zip(demand,ls)]
                if sum(ds)>2*W or sum(ds)>W+len(pairs): continue
                if any(ds[x]>S+2 for x in range(k)): continue
                m0=max(0,sum(ds)-W)
                for r in range(m0,min(len(pairs),sum(ds)//2)+1):
                    for select in combinations(pairs,r):
                        need=ds[:]
                        for a,b in select:
                            need[a]-=1;need[b]-=1
                        if min(need)<0:continue
                        # dummy distinct endpoints cover only the responsible point
                        edges=select+tuple((i,) for i in range(k) for _ in range(need[i]))
                        def cover(U):
                            hit=[0]*k
                            for e in U:
                                for x in e:hit[x]+=1
                            return all(d<=z<=2 for d,z in zip(demand,hit))
                        assert any(cover(v) for v in combinations(edges,min(len(edges),3))), (k,S,ls,demand,edges)
                        counts[k]+=1
 print('necessary local patterns',dict(counts))
if __name__=="__main__":verify()

