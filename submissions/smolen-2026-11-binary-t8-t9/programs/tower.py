#!/usr/bin/env python3
# item141: tower step (Torres-Jimenez, Izquierdo-Marquez, Kacker, Kuhn 2015): from A on k columns make
# [A | 0] over [A xor tau | 1] on k+1 columns. usage: tower.py IN tau OUT   (tau a 0/1 string of length k; "all" = try every tau, print which work)
import sys, itertools
A=[[int(x) for x in l.split()] for l in open(sys.argv[1]) if l.strip()]; k=len(A[0]); t=None
def build(tau): return [r+[0] for r in A]+[[a^b for a,b in zip(r,tau)]+[1] for r in A]
def ok(B,t):
    n=len(B[0]); cols=[0]*n
    for i,r in enumerate(B):
        for j,b in enumerate(r):
            if b: cols[j]|=1<<i
    full=(1<<len(B))-1
    for cs in itertools.combinations(range(n),t):
        if n-1 in cs: continue              # a set with the new column is covered because A and A xor tau each have strength t-1; only sets of t old columns can fail
        for pat in range(1<<t):
            m=full
            for i,c in enumerate(cs): m&=cols[c] if (pat>>i)&1 else full^cols[c]
            if not m: return False
    return True
if sys.argv[2]=="all":
    t=int(sys.argv[3]); good=[]
    for x in range(1<<k):
        tau=[(x>>i)&1 for i in range(k)]
        if ok(build(tau),t): good.append("".join(map(str,tau)))
    print(len(good),"translations work:",good[:20])
else:
    tau=[int(c) for c in sys.argv[2]]; B=build(tau); open(sys.argv[3],"w").write("\n".join(" ".join(map(str,r)) for r in B)+"\n")
