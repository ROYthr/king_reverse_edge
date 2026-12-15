from pathlib import Path
import numpy as np
from collections import Counter
from functools import lru_cache
import math, itertools
base=Path('goal')
v=np.memmap(base/'10.vals',dtype='u1',mode='r').reshape(-1,2,10)
k=np.memmap(base/'10.keys',dtype='<u8',mode='r')
b=np.memmap(base/'b10.bin',dtype='<u2',mode='r')
f=np.memmap(base/'s10.bin',dtype='<u2',mode='r')
assert np.all(k[1:]>k[:-1]) and k[0]==0 and k[-1] < 2**45
N=10
ALL=1023
bits=[list(j for j in range(N) if u>>j&1) for u in range(1024)]
def rows(mask):
 a=[(1<<N)-(2<<i) for i in range(N)]
 q=0
 for j in range(9,0,-1):
  for i in range(j-1,-1,-1):
   if mask>>q&1:
    a[j]^=1<<i
    a[i]^=1<<j
   q+=1
 return a
def metrics(mask):
 a=rows(mask)
 cost=[0]*1024
 for u in range(1,1024):
  cost[u]=min((a[i]&u).bit_count()+cost[u^(1<<i)] for i in bits[u])
 return cost[-1],min(cost[ALL^(1<<i)] for i in range(10)),10-max(u.bit_count() for u,x in enumerate(cost) if x==0)
hist=Counter(); mhist=Counter();mfail=Counter();slack=Counter();tight=Counter();fixed=Counter()
rows_examined=0
for start in range(0,len(k),250000):
 w=v[start:start+250000].astype('i2')
 A=w[:,0].max(1); C=w[:,1].max(1); B=b[start:start+len(w)].astype('i2')
 gap=B-A;dif=C-A
 def add(table,n,dec):
  for code,num in enumerate(np.bincount(n)):
   if num:table[dec(code)]+=int(num)
 add(hist, 400*A+20*C+B,lambda i:(i//400,i//20%20,i%20))
 add(slack,10*dif+gap,lambda i:(i//10,i%10))
 add(fixed,(w[:,1]-w[:,0]).flatten(),lambda i:i)
 for j in np.flatnonzero((gap>=2)|(dif==3)|(f[start:start+len(w)]!=0)):
  idx=start+j
  me=metrics(int(k[idx]))
  if gap[j]>=2:mhist[(int(gap[j]),int(A[j]),*me)]+=1
  if f[idx]:mfail[me]+=1
  if dif[j]==3:tight[(int(A[j]),int(B[j]),*me)]+=1
  rows_examined+=1
print('A,s*,B',sorted(hist.items()))
print('s*-A vs B-A', sorted(slack.items()))
print('fixed s*-a',sorted(fixed.items()))
print('>=2 A,beta,rem,fvs',sorted(mhist.items()))
print('exception',sorted(mfail.items()),'Tight',sorted(tight.items()), 'checked',rows_examined)
print('B-A>=2 by beta', {j:sum(m for (p,a,h,x,y),m in mhist.items() if h==j) for j in range(12)})
print('B-A>=2 by fvs', {j:sum(m for (p,a,h,x,y),m in mhist.items() if y==j) for j in range(7)})
print('B-A>=2 covered small or one',sum(m for (p,a,h,x,y),m in mhist.items() if h<=4 or y<=1))
print('prior comparison filters',sum(m for (p,a,h,x,y),m in mhist.items() if a==7 or h<=4 or y<=1))

