from itertools import combinations, product, combinations_with_replacement
from collections import Counter
from functools import lru_cache
def entropy(n):
    # If the worst successful route has length t, each root has <=(n-1)^(t-1) leaves.
    E=list(combinations(range(n),2)); m=len(E); M=1<<m
    B=(n-1)**m+1
    adj=[ [ [] for x in range(n)] for _ in range(M)]
    legal=[[1<<i for i,e in enumerate(E) if x not in e] for x in range(n)]
    for g in range(M):
        for j,(u,v) in enumerate(E):
            if g>>j&1:u,v=v,u
            adj[g][u].append(v)
    from math import inf
    def soft(g0,R):
        @lru_cache(None)
        def go(g,x,r):
            if r==0:return inf
            legal1=[e for e in legal[x] if R=='A' or not(e&(g0^g))]
            if not legal1:return inf
            if not adj[g][x]:return B
            best=inf
            for e in legal1:
                t=0
                for y in adj[g][x]:
                    t+=go(g^e,y,r-1)
                    if t>=best:break
                best=min(t,best)
            return B*best
        if R=='A':return go
        v=max(go(g0,x,m) for x in range(n))
        go.cache_clear();return v
    SA=soft(None,'A')
    def hard(g0,R):
        @lru_cache(None)
        def go(g,x,r):
            if r==0:return inf
            return min((1+max((go(g^e,y,r-1) for y in adj[g][x]),default=0)
                        for e in legal[x] if R=='A' or not(e&(g0^g))),default=inf)
        if R=='A':return go
        v=max(go(g0,x,m) for x in range(n))
        go.cache_clear();return v
    HA=hard(None,'A')
    C=Counter()
    for g in range(M):
        a=max(HA(g,x,m) for x in range(n))
        b=hard(g,'B')
        sa=max(SA(g,x,m) for x in range(n))
        sb=soft(g,'B')
        assert B**a<=sa<B**(a+1)
        assert B**b<=sb<B**(b+1)
        if g==0:print('transitive',n,'base',B, 'A,B',a,b,'values',sa,sb)
        C[b-a]+=1
    print('integer partition function',n,dict(C))
if __name__=='__main__':
    for n in [4,5]:entropy(n)

