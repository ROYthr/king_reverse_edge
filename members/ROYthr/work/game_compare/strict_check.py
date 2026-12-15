"""Verify the 31 success certificates. No lookup table or search code required.
The first city is numbered 1; edge 0 = (10,9), then (10,8), ... (2,1).
A bit of 1 means the larger endpoint wins.  A certificate row is: locked x flip.
"""
from pathlib import Path
from collections import Counter
from itertools import combinations
import gzip,sys
if not __debug__:raise RuntimeError("Keep assertions enabled")
cities=set(range(1,11))
pairs=list(combinations(range(1,11),2))
edges=sorted(pairs,key=lambda e:(-e[1],-e[0]))
idx={e:j for j,e in enumerate(edges)}
def arrow(state,x,y):
    return (x>y)==bool(state>>idx[min(x,y),max(x,y)]&1)
def out(state,x):
    return {y for y in cities-{x} if arrow(state,x,y)}
def check(root,start,T,d):
    seen=set()
    count=Counter()
    def walk(U,x):
        if (U,x) in seen:return
        seen.add((U,x))
        t=T-U.bit_count()
        assert t>0
        j=d[U,x]
        assert 0<=j<45 and x not in edges[j] and (U>>j)&1==0
        X=root^U
        Q=out(X,x)
        if t==3:
            count["t3"]+=1
            count["t3_deg"+str(len(Q))]+=1
        if len(Q)>=t:
            assert len(Q)==t==3
            assert all(not(U>>idx[e]&1) for e in combinations(sorted(Q),2))
            assert all(len(out(X,y)&Q)==1 for y in Q)
            assert not (set(edges[j])<=Q)
            assert all(out(X^(1<<j),y)<=Q for y in Q)
            assert sum(len(out(X,y)-Q) for y in Q)==1
            assert any(y in Q for y in edges[j])
            count['triangle_states']+=1
            count['outside_before']+=sum(len(out(X,y)-Q) for y in Q)
        for y in Q:
            count['transitions']+=1
            walk(U|(1<<j),y)
        if not Q:count['terminals']+=1
    walk(0,start)
    assert seen==set(d) and count['triangle_states']>0
    count['states']=len(seen)
    return count
def main():
    total=Counter();ids=set();cases=[]
    with gzip.open(Path(__file__).with_name("triangle31.txt.gz"),"rt",encoding="ascii") as f:
        for line in f:
            assert line.startswith("# ")
            i,root,x,T,n=map(int,line[2:].split())
            assert i not in ids and 0<=root<1<<45 and x in cities
            ids.add(i);rows={}
            for _ in range(n):
                l,y,a=map(int,next(f).split())
                rows[l,y]=a
            assert len(rows)==n
            c=check(root,x,T,rows);total.update(c)
            cases.append((i,root,x,T,c['triangle_states'],c['outside_before']))
    assert len(ids)==31
    if len(sys.argv)>1:
        data=[tuple(map(int,r.split())) for r in Path(sys.argv[1]).read_text().splitlines()]
        assert [z[:4] for z in cases]==[(r[0],r[1],r[2],r[4]) for r in data]
    print("PASS",len(ids),dict(total))
    print("cases needing an outside repair",sum(o>0 for *_,o in cases))
    print("example",next(z for z in cases if z[0]==6967145))
if __name__=='__main__':main()

