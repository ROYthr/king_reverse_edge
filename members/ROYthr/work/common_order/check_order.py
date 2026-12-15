"""Reproduce the family and test the height-sampling proof (Python 3.10+)."""
from itertools import permutations
import math, random

def bits(s):
    while s:
        v=s&-s
        yield v.bit_length()-1
        s-=v

def example(b):
    n=4*b+1
    into=[(1<<x)-1 for x in range(n)]
    for x,y in [(0,i) for i in range(3*b+1,n)]+[(3*j+1,3*j+3) for j in range(b)]:
        into[x]^=1<<y
        into[y]^=1<<x
    return into

def order_cost(into,p):
    mask=(1<<len(p))-1
    f=[0]
    for x in p:
        mask^=1<<x
        f.append(f[-1]+(into[x]&mask).bit_count())
    return f

def dp(into):
    n=len(into); allmask=(1<<n)-1
    d=[0]*(1<<n); f=[n*n]*(n+1);f[0]=0
    a=d.copy(); b=d.copy()
    for u in range(1,1<<n):
        y=z=r=n*n
        for x in bits(u):
            v=u^(1<<x)
            r=min(r,d[v]+(into[x]&(allmask^u)).bit_count())
            c=(into[x]&u).bit_count()
            y=min(y,3*c-2+a[v])
            z=min(z,c-1+b[v])
        d[u]=r
        a[u]=max(y,0);b[u]=max(z,0)
        j=u.bit_count();f[j]=min(f[j],r)
    return (max(3*c-2*i for i,c in enumerate(f)),a[-1],
            max(c-i for i,c in enumerate(f)),b[-1]),f

def brute(into):
    n=len(into)
    m=[n*n]*(n+1)
    x=y=n*n
    for p in permutations(range(n)):
        q=order_cost(into,p)
        x=min(x,max(3*c-2*i for i,c in enumerate(q)))
        y=min(y,max(c-i for i,c in enumerate(q)))
        m=[min(c,t) for c,t in zip(m,q)]
    return (max(3*c-2*i for i,c in enumerate(m)),x,max(c-i for i,c in enumerate(m)),y),m

def topo(g,D):
    result=[]
    while D:
        for x in bits(D):
            if g[x]&D==0:
                result.append(x);D^=1<<x;break
        else:raise AssertionError("cycle")
    return result

def simulate(n,rng,kind='dense'):
    # Random tournaments. The king delays for a while, then repairs earlier edges.
    V=(1<<n)-1
    g=[0]*n
    for x in range(n):
        for y in range(x):
            if kind=='dense':rev=rng.randrange(2)
            elif kind=='cycles':rev=x==y+2 and y%3==0
            elif kind=='sparse':rev=rng.randrange(2*n)==0
            else:rev=False
            u,v=(x,y) if rev else (y,x)
            g[u]|=1<<v
    ori=[V^(1<<x)^g[x] for x in range(n)]
    clean=ori[:]
    x=max(range(n),key=lambda u:g[u].bit_count())
    delay=rng.randrange(0,n+1) if kind=="dense" else 0
    log=[]
    changes=[]
    def move(x):
        random_time=len(changes)<delay
        v=[y for y in range(n) if y!=x]
        if random_time:
            s,t=rng.sample(v,2)
        else:
            q=[(a,b) for a in v for b in bits(g[a]&((1<<a)-1)) if b!=x]
            if not q and all(g[a]&((1<<a)-1)==0 for a in range(n)):
                changes.append(None);return
            if q:s,t=rng.choice(q)
            else:
                s,t=next((j,j+1) for j in range(n-1) if x!=j and x!=j+1)
        if not g[s]>>t&1:s,t=t,s
        changes.append(s)
        clean[t]&=~(1<<s);clean[s]&=~(1<<t)
        g[t]^=1<<s;g[s]^=1<<t
    # A pass is allowed in this auxiliary experiment (in the ordered end).
    move(x)
    while True:
        d=[row.bit_count() for row in g]
        h=d[x]
        Q=g[x];R=Q
        for a in bits(Q):R|=g[a]
        P=R^Q;A=V^(R|(1<<x))
        topo(clean,A)
        order=topo(clean,A|(1<<x))
        now=len(changes)
        snapshot=g[:]
        if not R:
            log.append((now,h,h,P,A,R,order,g[:]))
            break
        M=max(d[i] for i in bits(R))
        via=next(((u,y) for y in bits(P) if sum(d[v]>=max(M,h)+4 for v in bits(A&g[y]))>=2
                 for u in bits(Q) if g[u]>>y&1),None)
        if via:
            u,y=via
            high=[w for w in bits(g[y]&A) if d[w]>=max(M,h)+4]
            move(u);move(y)
            z=next(w for w in high if g[y]>>w&1);move(z)
        else:
            y=max(bits(R),key=lambda w:(d[w],int(w in bits(Q)),(g[w]&(A|Q)).bit_count()))
            if g[x]>>y&1:
                z=y;move(z)
            else:
                u=next(w for w in bits(Q) if g[w]>>y&1)
                move(u)
                z=max(bits(g[u]),key=lambda w:(g[w].bit_count(),w==y));move(z)
        hp=g[z].bit_count()
        if hp<=h:
            assert M<=hp+1
        log.append((now,h,hp,P,A,R,order,snapshot))
        x=z
        if len(changes)>5*n*n:raise AssertionError("unexpected long trial")
    # On a trace we have no optimal minimax guarantee. Use a deterministic
    # certificate: the smallest bound for (5) on this particular trace.
    def seq(row):
        now,h,hp,P,A,R,o,snap=row
        indeg=[0]*n
        for v in range(n):indeg[n-1-snap[v].bit_count()]+=1
        s=0;D=[0]
        for p in range(1,n+1):
            D.append(D[-1]+p-1-s);s+=indeg[p-1]
        assert min(D)>=0
        if hp<=h:
            b=P.bit_count()
            assert D[n-h]>=b*(b-1)//2
            assert sum((snap[v]&(V^R)).bit_count() for v in bits(P))<=(7 if hp<h else 9)*b
        return D
    Ds=[seq(row) for row in log]
    for pos in range(1,len(log)):
        assert all(log[pos][0]+a>=log[pos-1][0]+b for a,b in zip(Ds[pos],Ds[pos-1]))
    sizes=[];pre=[]
    for f in [2,3]:
        W=max(3*(now+D[p])-f*p for (now,h,*_),D in zip(log,Ds) for p in range(n-h,n+1))
        ok=[j for j,(now,h,hp,P,*_) in enumerate(log) if hp<=h and W>=3*(now+9*P.bit_count())]
        start=ok[-1] if ok else 0
        i0,h0,_,P0,_,_,_,_=log[start]
        a=n-h0
        pre.append((len(ok),i0,a))
        m0=a-P0.bit_count() if ok else 0
        e0=9*P0.bit_count() if ok else 0
        L=max(0,W-3*i0)
        assert L<=72*(a+16) and m0>=a-8*math.sqrt(a+16) and e0<=72*math.sqrt(a+16)
        prefix=0;pos=start;marks={}
        for l in range(a,n):
            while log[pos][2]>=n-l: pos+=1
            now,h,hp,P,A,R,o,snap=log[pos]
            assert n-h<=l<n-hp
            X=l-(n-R.bit_count())
            assert X==l-(n-h)+P.bit_count() and X>=0
            D=Ds[pos];assert D[l]-D[l-1]>=X-1 and X*(X-1)//2<=D[l]
            prefix+=X
            assert 3*prefix<=3*(l-a+1)+W+f*l-3*i0
            marks[l]=(X,pos)
        # First pass tests the paper's group sizes. The second uses many
        # shorter groups so that small instances also exercise transitions.
        for quick in [False,True]:
            s=a;group=[]
            while s<n:
                w=math.isqrt(s+15)+1 if quick else math.ceil(10*math.sqrt(s+16))+100
                if s+w>n:break
                l=min(range(s,s+w),key=lambda t:marks[t][0])
                group.append((l,marks[l][1]))
                s+=w
            sizes.append(len(group))
            order=[];seen=set();paid=e0;B=0
            if ok:
                order.extend(log[start][6]);seen.update(order)
                assert 3*order_cost(ori,order+list(set(range(n))-seen))[len(order)]<=W
            for l,pos in group+[(n,len(log)-1)]:
                now,h,hp,P,A,R,o,snap=log[pos]
                B+=P.bit_count()
                if not quick:
                    assert B<=2.9*(math.sqrt(l+16)+10)
                old=len(order)
                order.extend(v for v in o if v not in seen)
                seen.update(o)
                fees=order_cost(ori,order+list(set(range(n))-seen))
                assert fees[len(order)]<=now+paid+7*B
                if not quick and old<len(order):
                    assert old+1>=l-28*math.sqrt(l+16)-202
            assert sorted(order)==list(range(n))
            if not quick:
                assert all(3*c<=W+f*j+3*(121*math.sqrt(j)+4640) for j,c in enumerate(order_cost(ori,order)) if j)
    if kind!='dense':return sizes+[len(log),len(changes)]
    return len(log),len(changes),sum(sizes[1::2]),sum(z[0]>0 for z in pre),sum(j[2]>j[1] for j in log)

if __name__=="__main__":
    for b in range(1,5):
        res,f=dp(example(b))
        assert res[1]==3*b-1 and res[3]==b-1
        if b==1:assert (res,f)==brute(example(b))
        print('b, (3L2/3,3C2/3,L1,C1), F_j:',b,res,f,flush=True)
    rng=random.Random(74281)
    totals=[0]*5
    for n in (6,9,13,18,24,32):
        for _ in range(50):
            t=simulate(n,rng)
            totals=[x+y for x,y in zip(t,totals)]
    print('300 trajectories: segments,days,shortgroups,prewrites,up',totals)
    for kind in ['ordered','cycles','sparse']:
        for n in [48,160,336]:
            print(kind,n,simulate(n,rng,kind))

