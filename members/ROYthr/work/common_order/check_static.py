"""Independent checks of pages 17-18. Requires check_order.py and Python 3.10+."""
from check_order import dp, order_cost, brute
from fractions import Fraction

def verify(t):
    b=14*t; a=21*t+2; n=a+b+1; v=0
    A=list(range(1,a+1)); B=list(range(a+1,n))
    H=[(1<<x)-1 for x in range(n)]
    repairs=[]
    def reverse(x,y):
        assert H[y]&(1<<x)
        H[y]^=1<<x
        H[x]^=1<<y
        repairs.append((x,y))
    for y in B:reverse(v,y)
    for first in range(b+3,a+1,7):
        for u in range(first,first+7):
            for w in range(u+4,first+7): reverse(u,w)
    assert len(repairs)==20*t
    rho=A[:b+2]+[v]+A[b+2:]+B
    filled=(n-20*t) if t%2 else 0
    if filled:assert filled%2==0
    count=[0]*n
    for x,y in repairs:
        count[x]+=1
    mask=0;incoming=0;inside=0
    for j,x in enumerate(rho,1):
        # y -> x with y to the right, minus x -> y with y to the left
        incoming+=(H[x]&~mask).bit_count()-(mask&~H[x]).bit_count()
        inside+=sum(x==u and (mask>>w&1) or x==w and (mask>>u&1) for u,w in repairs)
        mask|=1<<x
        Z=incoming+inside+(filled if j==n else 0)
        assert Z<=j
    assert inside==20*t and incoming==0
    # Natural repaired order has no backwards edge.
    end=H[:]
    for x,y in repairs:
        end[y]^=1<<x;end[x]^=1<<y
    assert end==[(1<<x)-1 for x in range(n)]
    C=order_cost(H,A+B+[v])
    assert max(3*c-2*i for i,c in enumerate(C))<=a+18*t
    assert max(c-i for i,c in enumerate(C))<=6*t
    assert b-13>=13*t-4 and b-13>=6*t-7
    # Endgame bounds at either stopping criterion.
    for r,z in [(8*t,0),(7*t,b-1)]:
        k=a-2*r+z
        L=3*r+1-2*r
        assert 4*(Fraction(k+1,2)-Fraction(L,k))>L
        assert 5*r+2*z-5>=3*(13*t+1) and r+z-4>=6*t
    print('t,n,A,B,designated,paired filler,max(P_j-j):',t,n,a,b,len(repairs),filled,max(c-i for i,c in enumerate(C)))

if __name__=="__main__":
    h=[sum(1<<((x-i)%7) for i in range(1,4)) for x in range(7)]
    assert dp(h)==brute(h)
    assert order_cost(h,range(7))==[0,3,5,6,6,6,6,6]
    print("7-cycle block DP agrees with all 5040 permutations")
    for t in [12,13,17,24,35,51]:
        verify(t)

