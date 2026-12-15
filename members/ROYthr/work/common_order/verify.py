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
            y=max(bits(R),key=lambda w:(d[w],(g[w]&(A|Q)).bit_count()))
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
    # Use the actual duration as the deadline and the degree bound as the cost.
    T=len(changes)
    start=next(i for i,row in enumerate(log) if row[0]>=T-5*n and row[2]<=row[1])
    i0,h0,_,P0,A0,R0,O0,_=log[start]
    assert P0.bit_count()<=5*math.sqrt(n)
    # Find a legal reference order without computing a minimum order:
    # the actual trajectory breaks every cycle in R0 along this continuation.
    ref=topo(clean,R0)
    # Snapshot is collected separately in log; reconstruct via saved rows.
    g0=log[start][7]
    low=[]
    for j,v in enumerate(ref):
        l=sum(1 for u in ref[j+1:] if not(g0[v]>>u&1))
        low.append(max(0,len(ref)-1-j-l-changes[i0:].count(v)))
    assert sum(range(len(low)))-sum(low)<=10*n
    pick=[]
    for t in reversed(range(h0)):
        j=next(i for i in range(start,len(log)) if log[i][1]>t and log[i][2]<=t)
        now,h,hp,P,A,R,o,_=log[j]
        E=max(0,sum(v<=t+1 for v in low)-t-2)
        O=(R&~R0).bit_count()
        C=1+E+O
        assert P.bit_count()<=C
        assert (R&R0).bit_count()<=t+2+E
        assert sum((log[j][7][x]&(A|(V^(R|A)))).bit_count() for x in bits(P))<=7*P.bit_count()
        pick.append((t,j,C))
    assert sum(c for _,_,c in pick)<=17*n
    w=max(1,math.ceil(math.sqrt(n)))
    best=min(range(w),key=lambda u:sum(c for t,j,c in pick if t%w==u))
    chosen=sorted({start,len(log)-1}|{j for t,j,c in pick if t%w==best})
    order=[];visited=set()
    for j in chosen:
        now,h,hp,P,A,R,o,_=log[j]
        order.extend(v for v in o if v not in visited)
        visited.update(o)
        K=order_cost(ori,order+[v for v in range(n) if v not in visited])
        assert K[len(order)]<=now+9*P0.bit_count()+7*sum(c for t,j,c in pick if t%w==best)
    assert sorted(order)==list(range(n))
    for factor in [2,3]:
        M=max(3*i+factor*h for i,h,*_ in log)
        assert all(3*f<=M-factor*(n-j)+3*(10*P0.bit_count()+w+2+136*n/w+7*math.sqrt(n)) for j,f in enumerate(order_cost(ori,order)))

    # Extra local checks, with the actual degree-time envelope along the trace.
    sizes=[]
    for factor in [2,3]:
        W3=max(3*i+factor*h for i,h,*_ in log)-factor*n
        W3=max(W3, 0)
        k0=n-log[0][1]
        assert k0<=4*math.sqrt(W3/3+1)
        heights=[]
        for l in range(k0,n):
            t=n-l-1
            pos=next(j for j,z in enumerate(log) if z[1]>t and z[2]<=t)
            now,h,hp,P,A,R,order,snap=log[pos]
            heights.append((l,pos,P.bit_count()))
            assert 3*sum(z[2] for z in heights)<=2*W3+9*l+3
            # For these experiments use an actual certified deadline depending
            # on the full strategy only in the global proof, not in sampling.
        B=(W3+2)//3+1
        q=1;sample=[]
        while q<n:
            top=B if q==1 else 2*(q-1)
            w=math.isqrt(top-1)+1
            pts=[z for z in heights if q<=z[0]<=top]
            for k in range(0,len(pts)-w+1,w):
                sample.append(min(pts[k:k+w],key=lambda z:z[2]))
            q=top+1
        sizes.append(len(sample))
        order=[];visited=set()
        for j in sorted({pos for _,pos,_ in sample}|{len(log)-1}):
            now,h,hp,P,A,R,o,_=log[j]
            order.extend(v for v in o if v not in visited)
            visited.update(o)
            cost=order_cost(ori,order+[v for v in range(n) if v not in visited])
            assert cost[len(order)]<=now+7*sum(c for _,pos,c in sample if pos<=j)
        assert sorted(order)==list(range(n))
    if kind!='dense':return sizes+[len(log),len(changes)]
    return len(log),len(changes),len(pick),sum(c for _,_,c in pick),sum(j[2]>j[1] for j in log)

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
    print('300 trajectories: segments,days,levels,sumC,up',totals)
    for kind in ['ordered','cycles','sparse']:
        for n in [48,99,150]:
            print(kind,n,simulate(n,rng,kind))

