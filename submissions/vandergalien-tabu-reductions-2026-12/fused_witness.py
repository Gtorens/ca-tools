"""Expand an accepted two-block CPHF, then fuse two symbols in each column and omit three rows."""
from pathlib import Path
import argparse,hashlib,sys,tempfile,subprocess
import numpy as np
def translates(codes,q,gap):
    p=next(z for z in range(2,q+1) if q%z==0)
    powers=[1]
    while powers[-1]*p<q:powers.append(powers[-1]*p)
    base=np.array([[0]*len(codes[0]),*[[n%q for n in row] for row in codes]],dtype=np.int16)
    return np.vstack([sum((((base//pw)%p+(c//pw)%p)%p)*pw for pw in powers) for c in range(gap)])
def build(upstream,checker,family,q,d,output,gap=1):
    sys.path.insert(0,str(upstream/'tools'));import cphf_cert as cc
    codes=cc.read_family(family,q,4);k=len(codes[0])
    if len(codes)!=2 or cc.pairs_problem(codes,q,4,[d]):raise ValueError('pair restriction')
    if any(c//q**3!=1 for row in codes for c in row):raise ValueError('affine coordinate')
    targets=translates(codes,q,gap)
    if not 1<=gap<=5 or 3*gap>=2**4 or len(np.unique(targets,axis=0))!=3*gap:raise ValueError('invalid selected rows')
    relabel=np.empty((k,q),np.int16)
    for col in range(k):
        groups=[{x} for x in range(q)]
        def join(x,y):
            i=next(j for j,g in enumerate(groups) if x in g)
            j=next(j for j,g in enumerate(groups) if y in g)
            if i!=j:groups[i].update(groups.pop(j))
        for triple in targets[:,col].reshape(-1,3):
            symbols=set(map(int,triple))
            if len(symbols)>2:raise ValueError('not fusible')
            if len(symbols)==1:symbols.add((min(symbols)+1)%q)
            join(*sorted(symbols))
        while len(groups)>q-gap:
            join(min(groups[0]),min(groups[-1]))
        assert len(groups)==q-gap
        for label,g in enumerate(sorted(groups,key=min)):
            for x in g:relabel[col,x]=label
        assert all(sum(relabel[col]==relabel[col,x])>=2 for x in targets[:,col])
    with tempfile.TemporaryDirectory() as tmp:
        aff=Path(tmp)/'aff';paired=Path(tmp)/'paired'
        subprocess.run([str(checker),str(family),'4',str(q),'expand',str(aff),'affine'],check=True,stdout=subprocess.DEVNULL)
        with aff.open('rb') as inp,paired.open('wb') as out:pn=cc.filter_pairs(inp,out,2,q,4,[d])
        assert pn==2*q**4-q**d
        a=np.fromstring(paired.read_bytes(),dtype=np.int16,sep=' ').reshape(pn,k)
        missing=np.stack([np.all(a==row,axis=1) for row in targets])
        if list(missing.sum(axis=1))!=[1]*(3*gap):raise ValueError('source rows absent or not unique')
        changed=relabel[np.arange(k)[None,:],a[~missing.any(axis=0)]]
        assert changed.shape==(pn-3*gap,k)
        np.savetxt(output,changed,fmt='%d')
    return pn-3*gap
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for a in ('upstream','checker','family'):p.add_argument(a,type=Path)
    for a in ('q','d'):p.add_argument(a,type=int)
    p.add_argument('output',type=Path);p.add_argument('--gap',type=int,default=1);ns=p.parse_args();print(build(**vars(ns)))
