"""Check the two-list inequalities in integer units (all lengths multiplied by 3).
No table lookups, no claim about necessity for an arbitrary winning strategy.
Inputs: U3=3*T_A-2*n, R[0..N] cumulative ordinary tasks, signs: '+' if v->j else '-'.
Call scan(U3, R, signs) or run this file to compare with direct enumeration.
"""
from itertools import product

def scan(U3, R, signs):
    N = len(signs)
    assert U3 >= 0 and len(R) == N+1 and R[0]==0
    assert all(R[i] >= R[i-1] for i in range(1,N+1))
    assert set(signs) <= set("+-")
    Y=[0]
    for a in signs:
        Y.append(Y[-1]+(a=="+"))
    F=[2*Y[j]+N-Y[-1]-j for j in range(N+1)]
    # All capacities below are in units of 1/9.
    best=10**40
    E=[]
    for j in range(N+1):
        best=min(best,3*j-9*R[j])
        E.append(min(2*U3+6*j,3*U3+6*j+best))
    best=10**40
    for j in range(N,-1,-1):
        best=min(best,6*j-9*R[j])
        E[j]=min(E[j],3*U3+3*j+best)
    if any(9*R[j]>2*U3+6*j for j in range(N+1)):
        return [],E
    good=[]
    for j in range(N+1):
        if 9*F[j]<=E[j]:
            good.append(j)
        if 9*Y[j]>E[j]:
            break
    return good,E

def brute(U3,R,signs):
    N=len(signs)
    Y=[signs[:i].count("+") for i in range(N+1)]
    good=[]
    for b in range(N+1):
        f=Y[:b]+[Y[b]+signs[b:].count("-")]*(N+1-b)
        if any(9*max(R[i],f[i])>2*U3+6*i for i in range(N+1)):
            continue
        if all(3*max(R[i]+f[j],R[j]+f[i])<=U3+i+2*j
               for j in range(N+1) for i in range(j+1)):
            good.append(b)
    return good

if __name__=="__main__":
    seen=0
    for N in range(1,6):
        for changes in product(range(3),repeat=N):
            R=[0]
            for c in changes:
                R.append(R[-1]+c)
            for ss in product("+-",repeat=N):
                signs="".join(ss)
                for U3 in (0,2,3,5,8,11,15,21,36):
                    a,cap=scan(U3,R,signs)
                    assert all(cap[i]<=cap[i+1] for i in range(N))
                    assert a==brute(U3,R,signs)
                    seen+=1
    print("PASS",seen,"parameter combinations")

