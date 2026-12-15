from functools import lru_cache
import sys

def reverse(N,a,b,mask):
    mask[a]^=1<<b
    mask[b]^=1<<a

def example(b):
    n=1+4*b
    bad=[(0,i) for i in range(1+3*b,n)]+[(1+3*i,3+3*i) for i in range(b)]
    into=[(1<<i)-1 for i in range(n)]
    for x,y in bad: reverse(n,x,y,into)
    return into

def calc(into):
    n=len(into)
    m=(1<<n)-1
    def members(S):
        while S:
            i=S&-S
            yield i.bit_length()-1
            S-=i
    cnt=1<<n
    opt=[0]*cnt
    p=[0]*cnt
    q=[0]*cnt
    F=[0]+[n*n]*n
    for S in range(1,cnt):
        a=n*n; c=n*n; d=n*n
        for x in members(S):
            X=1<<x
            l=(into[x]&S).bit_count()
            c=min(c,3*l-2+p[S-X])
            d=min(d,l-1+q[S-X])
            a=min(a,opt[S-X]+(into[x]&(m^S)).bit_count())
        p[S]=max(0,c); q[S]=max(0,d)
        opt[S]=a; j=S.bit_count()
        F[j]=min(F[j],a)
    return max(3*f-2*j for j,f in enumerate(F)),p[-1],max(f-j for j,f in enumerate(F)),q[-1],F
if __name__=="__main__":
    for b in range(1,5):
        v=calc(example(b))
        print(b,v)

