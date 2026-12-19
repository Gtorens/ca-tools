import sys
fam=sys.argv[1]; q=int(sys.argv[2]); t=int(sys.argv[3]); out=sys.argv[4]
rows=[list(map(int,l.split())) for l in open(fam) if l.strip() and not l.startswith('#')]
def dig(x):
    d=[]
    for _ in range(t): d.append(x%q); x//=q
    return d[::-1]
V=[[dig(x) for x in r] for r in rows]
k=len(rows[0])
R=[[0]*k]
for vr in V:
    for b in range(q**t):
        bd=dig(b)
        if all(x==0 for x in bd[1:]): continue
        R.append([sum(bi*vi for bi,vi in zip(bd,vc))%q for vc in vr])
for b in range(1,q): R.append([b]*k)
with open(out,'w') as f:
    for r in R: f.write(' '.join(map(str,r))+'\n')
print(len(R),k)
