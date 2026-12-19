"""Orbit families in conjugate-pair coordinates over the quadratic extension."""
from pathlib import Path
import concurrent.futures,ctypes,itertools,json,math,subprocess
import numpy as np
from singer import group,failures,choose,rank_batch
from blockmath import rows,align
from explicit import record
B=Path(__file__).resolve().parent
def diagonal(q,t,seed):
    rng=np.random.default_rng(seed);A,M,inv,seq,_=group(q,t,rng);L=q*q-1;U=q-1;log={u:i for i,u in enumerate(seq)}
    p=next(z for z in range(2,q+1) if q%z==0)
    if t==5 and p!=2:
        # Norm rho = -1, conjugate tau = -tau.
        neg=int(np.argmin(A[1]));r=int(rng.choice([h for h in range(L) if seq[(h*(q+1))%L]==(neg,0)]))
        z=int(rng.choice([h for h in range(1,L) if seq[(h*(q-1))%L]==(neg,0)]))
    elif t==5:
        r=U*int(rng.integers(1,q+1));z=log[(int(rng.integers(2,q)),0)]
    else:
        r=U*int(rng.integers(q+1));z=U*int(rng.integers(1,q)); 
    d=t-1;gs=[]
    for sign in (1,-1):
        cols=[]
        for orb in (0,1):
            for i in range(q+1):
                e=[(j*(i*U+orb*r)+(j%2)*orb*sign*z)%L for j in range(t)]
                offset=-e[2] if t==5 else e[-1]//U
                x=[seq[(v+offset)%L] for v in e]
                assert all(seq[(q*(v+offset))%L]==x[d-j] for j,v in enumerate(e))
                col=[digit for vv in x[:t//2] for digit in vv]
                if t%2:assert x[t//2]==(1,0);col.append(1)
                cols.append(col)
        gs.append(np.array(cols,np.uint8).T)
    return A,M,inv,np.stack(gs)
def run(job):
    q,t,targets,rep=job;seed=11939+q*277+t*353+rep*8501;rng=np.random.default_rng(seed);A,M,inv,gs=diagonal(q,t,seed);bad=failures(gs,q,t,A,M,inv)
    if t==5:assert not bad
    cs=max((choose(range(2*q+2),bad,rng) for _ in range(16)),key=len)
    stats=dict(q=q,t=t,rep=rep,full_width=2*q+2,uncovered=len(bad),certified_width=len(cs),trials=[])
    out=Path('logs');out.mkdir(exist_ok=True)
    for k,v,cap in sorted(targets,key=lambda x:(abs((2*q**t-q**(3 if t==5 else 1))-x[2]),-x[0]))[:15]:
        if k>len(cs):continue
        cols=sorted(rng.choice(cs,k,replace=False).tolist());g,h,d=align(gs[0][:,cols],gs[1][:,cols],A,M)
        if t==5:assert d>=3
        n=2*q**t-q**d
        if n>cap*1.05+12 or n*math.comb(k,t)>2.8e9:continue
        # Count the entire common subspace once, including the even coordinates
        # shared by the two generators of Theorem 6.2.
        ids=np.arange(q**t);ids1=ids[ids%(q**(t-d))!=0]
        build=lambda index,G:np.vstack([rows(index[i:i+12000],G,q,A,M) for i in range(0,len(index),12000)])
        mat=np.vstack([build(ids,g),build(ids1,h)])
        if q!=v:
            m=np.array([rng.permutation(q)%v for c in range(k)],np.uint8);mat=np.ascontiguousarray(m[np.arange(k)[None,:],mat])
        f=ctypes.CDLL(str(B/'merge.so')).merger;I=ctypes.c_int;P=ctypes.c_void_p;f.argtypes=[P,I,I,I,I,I,P]
        keep=np.empty(n,np.uint8);nn=f(mat.ctypes.data,n,k,t,v,seed,keep.ctypes.data);assert nn>=0
        stats['trials'].append([k,v,cap,n,nn,d])
        if nn<cap and nn<n:
            raw=subprocess.check_output([str(B/'format'),str(k)],input=mat[keep!=0].tobytes())
            if len(raw)<50*1024**2:record(Path('results'),raw,dict(t=t,k=k,v=v,n=nn,seed=seed,parent=dict(file=f'Singer diagonal over GF({q})',credit='Bai XunDi, two-row CPHF Theorem 6.2 and diagonal orbit experiments',refs='singer-bai2026;cphf-smc2006'),method='diagonal Singer orbits with exact shared rows and compatible row replacement'))
    (out/f'{t}-{q}-{rep}.json').write_text(json.dumps(stats))
