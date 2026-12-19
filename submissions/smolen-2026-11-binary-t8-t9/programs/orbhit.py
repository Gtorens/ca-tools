#!/usr/bin/env python3
# item141: smallest union of vertex orbits of the n-cube, under a chosen group, that meets every d-dimensional subcube.
# = smallest CA(N; n-d, n, 2) invariant under the group. Exact weighted hitting set by CP-SAT (optimal if it says OPTIMAL).
# usage: orbhit.py n d GROUP seconds OUT [upper]    GROUP = comma list of: cyc (shift by 1), cycK (shift by K), rev, comp,
#        mulM (index i -> M*i mod n), rotA-B, inM, flipA-B, none
import sys, itertools, time
from ortools.sat.python import cp_model
n=int(sys.argv[1]); d=int(sys.argv[2]); G=sys.argv[3].split(","); secs=float(sys.argv[4]); out=sys.argv[5]
ub=int(sys.argv[6]) if len(sys.argv)>6 else None
V=1<<n
def permmap(p):      # coordinate i goes to p[i]
    return lambda v: sum(((v>>i)&1)<<p[i] for i in range(n))
gens=[]
for g in G:
    if g=="none": continue
    if g=="cyc": gens.append(permmap([(i+1)%n for i in range(n)]))
    elif g.startswith("cyc"): k=int(g[3:]); gens.append(permmap([(i+k)%n for i in range(n)]))
    elif g=="rev": gens.append(permmap([n-1-i for i in range(n)]))
    elif g=="comp": gens.append(lambda v: v^(V-1))
    elif g.startswith("mul"): m=int(g[3:]); gens.append(permmap([(m*i)%n for i in range(n)]))
    elif g.startswith("rot"):            # rotA-B: cyclic shift of positions A..B-1, others fixed
        a_,b_=map(int,g[3:].split("-")); p=list(range(n))
        for i in range(a_,b_): p[i]=a_+(i-a_+1)%(b_-a_)
        gens.append(permmap(p))
    elif g.startswith("in"):             # inM: rotate inside each block of M consecutive positions
        M=int(g[2:]); gens.append(permmap([(i//M)*M+(i%M+1)%M for i in range(n)]))
    elif g.startswith("flip"):           # flipA-B: complement the bits A..B-1
        a_,b_=map(int,g[4:].split("-")); msk=sum(1<<i for i in range(a_,b_)); gens.append(lambda v,msk=msk: v^msk)
    else: raise SystemExit("unknown generator "+g)
par=list(range(V))
def find(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
for g in gens:
    for v in range(V):
        a,b=find(v),find(g(v))
        if a!=b: par[a]=b
orb={}
for v in range(V): orb.setdefault(find(v),[]).append(v)
ids={r:i for i,r in enumerate(orb)}; oid=[ids[find(v)] for v in range(V)]; size=[len(orb[r]) for r in orb]
# subcubes: (free mask, fixed bits). constraint = set of vertex orbits meeting it; dedupe
cons=set()
for free in itertools.combinations(range(n),d):
    fm=sum(1<<i for i in free); rest=[i for i in range(n) if i not in free]
    subs=[sum(((x>>j)&1)<<free[j] for j in range(d)) for x in range(1<<d)]
    for fx in range(1<<(n-d)):
        base=sum(((fx>>j)&1)<<rest[j] for j in range(n-d))
        cons.add(frozenset(oid[base|s] for s in subs))
# drop constraints that are supersets of others (cheap pass on singletons only)
m=cp_model.CpModel(); x=[m.NewBoolVar("o%d"%i) for i in range(len(size))]
for c in cons: m.AddBoolOr([x[i] for i in c])
tot=sum(size[i]*x[i] for i in range(len(size)))
if ub: m.Add(tot<=ub)
m.Minimize(tot)
s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=secs; s.parameters.num_workers=2
t0=time.time(); st=s.Solve(m)
name=s.StatusName(st)
print("n=%d d=%d group=%s: vertex orbits %d, constraints %d, status %s"%(n,d,sys.argv[3],len(size),len(cons),name),end="")
if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
    N=int(s.ObjectiveValue()); print(", N=%d, bound %d, %.0fs"%(N,int(s.BestObjectiveBound()),time.time()-t0))
    keys=list(orb)
    with open(out,"w") as f:
        for i,r in enumerate(keys):
            if s.Value(x[i]):
                for v in sorted(orb[r]): f.write(" ".join(str((v>>b)&1) for b in range(n))+"\n")
else: print(", %.0fs"%(time.time()-t0))
