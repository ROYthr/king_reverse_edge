from pathlib import Path
import numpy as np
from collections import Counter
import sys
p=Path(sys.argv[1] if len(sys.argv)>1 else "goal")
keys=np.memmap(p/"10.keys",dtype="<u8",mode="r")
vals=np.memmap(p/"10.vals",dtype="u1",mode="r").reshape(-1,2,10)
N=10
bits=[tuple(i for i in range(N) if u>>i&1) for u in range(1<<N)]
sz=[u.bit_count() for u in range(1<<N)]
def trial(g):
 a=[(1<<i)-1 for i in range(N)]
 for i in range(9,0,-1):
  for j in range(i-1,-1,-1):
   if g&1:a[i]^=1<<j;a[j]^=1<<i
   g>>=1
 cost=[0]+[1000]*1023; pref=[0]+[1000]*10
 cA=[0]*1024;cS=[0]*1024
 for s in range(1,1024):
    h=sz[s]; t=1023^s
    for i in bits[s]:
        d=sz[a[i]&~(s^(1<<i))]
        cost[s]=min(cost[s],cost[s^(1<<i)]+d)
    pref[h]=min(pref[h],cost[s])
    cA[s]=min(max(0,3*sz[a[i]&s]-2+cA[s^(1<<i)]) for i in bits[s])
    cS[s]=min(max(0,sz[a[i]&s]-1+cS[s^(1<<i)]) for i in bits[s])
 return max(3*pref[j]-2*j for j in range(11)),max(pref[j]-j for j in range(11)),cA[-1],cS[-1],cost[-1]
if __name__=='__main__':
 C=Counter();cs=[];ms=[-99]*4;ex=[None]*4
 for idx in np.unique(np.r_[np.arange(100),np.linspace(0,len(keys)-1,2500,dtype=int),np.array([6967145])]):
    a,s=map(int,vals[idx].max(axis=1))
    y=trial(int(keys[idx]))
    r=[y[0]-3*a+20,y[1]-s+10,y[2]-3*a+20,y[3]-s+10]
    C[tuple(r)]+=1
    for i in range(4):
        if r[i]>ms[i]:ms[i]=r[i];ex[i]=(int(idx),int(keys[idx]),a,s,y)
 print(ms,ex)
 print('excessA',sum(m for (x,y,v,w),m in C.items() if v>0),'S',sum(m for (x,y,v,w),m in C.items() if w>0))
 print(C.most_common(10))
 print('total',sum(C.values()),'incompatible',sum(m for (x,y,v,w),m in C.items() if x!=v or y!=w))
 print('gaps',Counter({k:sum(m for (x,y,v,w),m in C.items() if (v-x,w-y)==k) for k in {(v-x,w-y) for (x,y,v,w) in C}}))

