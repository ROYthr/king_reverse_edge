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
    for S in range({3:7,4:5,5:3,6:1}[k]):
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
                        counts[k,S]+=1
 print("local",dict(sorted(counts.items())),sum(counts.values()))
if __name__=="__main__":verify()

def offline(de, n, k):
    # Each pair is a simple edge, deadline in three-day slots.
    edges=list(de)
    for j in range(1,k+1):
        for i in range(j+1):
            for v in range(n):
                assert sum(d<=i or (d<=j and v in e) for e,d in ((e,de[e]) for e in edges))<=i+2*j
    slots=[]
    for j in range(k,0,-1):
        early=[e for e in edges if de[e]<j]
        tail=[e for e in edges if de[e]>=j]
        S=3*(j-1)-len(early)
        assert S>=0
        slack=[min(i+2*(j-1)-sum(de[e]<=i or v in e for e in early) for i in range(j)) for v in range(n)]
        need=[max(0,sum(v in e for e in tail)-slack[v]) for v in range(n)]
        def candidates():
            for r in range(max(0,len(tail)-S),min(len(tail),3)+1):
                for part in combinations(tail,r):
                    if all(need[v]<=sum(v in e for e in part)<=2 for v in range(n)):
                        yield part
        last=next(candidates())
        slots.append(last)
        for e in last: edges.remove(e)
    assert not edges
    slots.reverse()
    return slots

def brute():
    # All choices: absent, due at slot 1, 2 or 3.
    for n in [3,4,5]:
        E=list(combinations(range(n),2))
        k=3 if n<=4 else 2
        cnt=0
        for ds in product(range(k+1),repeat=len(E)):
            ev={e:d for e,d in zip(E,ds) if d}
            if len(ev)>3*k:continue
            if any(sum(d<=i or (d<=j and v in e) for e,d in ev.items())>i+2*j
                   for j in range(1,k+1) for i in range(j+1) for v in range(n)):
                continue
            result=offline(ev,n,k)
            assert sum(map(len,result))==len(ev)
            for j,part in enumerate(result,1):
                assert all(ev[e]>=j for e in part)
                assert len(part)<=3 and max(sum(v in e for e in part) for v in range(n))<=2
            cnt+=1
        print('offline',n,k,cnt)
def online():
    # All transitions on <= 7 vertices up to relabeling of the old edges.
    n=7; E=list(combinations(range(n),2))
    # Representatives of simple edge sets of size 0, 1, 2, 3 up to labels.
    olds=[[],[(0,1)],[(0,1),(2,3)],[(0,1),(1,2)],
          [(0,1),(2,3),(4,5)],[(0,1),(1,2),(3,4)],
          [(0,1),(0,2),(0,3)],[(0,1),(1,2),(2,3)],[(0,1),(1,2),(0,2)]]
    cases=0
    for old in olds[:4]:
        for r in range(4):
            for new in combinations([e for e in E if e not in old],r):
                if any(sum(x in e for e in new)>2 for x in range(n)):continue
                states={(tuple(old),new,0)}
                for day in range(3):
                    nxt=set()
                    for a,b,mask in states:
                        for x in range(n):
                            if (mask>>x)&1:continue
                            h=mask|1<<x
                            choices=[e for e in a if x not in e] or [e for e in b if x not in e]
                            if len(a)==1 and x in a[0]:
                                other=sum(a[0])-x
                                choices=[e for e in choices if other in e] or choices
                            if not choices:nxt.add((a,b,h))
                            for e in choices:nxt.add((tuple(f for f in a if f!=e),tuple(f for f in b if f!=e),h))
                    states=nxt
                assert max(len(a)+len(b) for a,b,h in states)<=2
                cases+=1
    print("online",cases)
if __name__=='__main__':
    brute()
    online()

