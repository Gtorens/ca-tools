"""Develop projective column orbits under a Singer action, then shorten on nonseparating sets."""
import itertools,math,concurrent.futures,json,sys,subprocess,ctypes
from pathlib import Path
import numpy as np
from arrays import field
from blockmath import prod,echelon,rows
from explicit import record
B=Path(__file__).resolve().parent
def group(q,t,rng):
    A,M=field(q);neg=np.argmin(A,axis=1);inv=np.argmax(M==1,axis=1);p=next(i for i in range(2,q+1) if q%i==0)
    z=np.arange(q)
    def power(a,e):
        x=1
        for _ in range(e):x=M[x,a]
        return x
    for a in rng.permutation(q):
        for b in rng.permutation(q-1)+1:
            if np.any(M[z,z]==A[M[a,z],b]):continue
            def mult(u,v):
                x,y=u;w,h=v;yh=M[y,h]
                return int(A[M[x,w],M[b,yh]]),int(A[A[M[x,h],M[y,w]],M[a,yh]])
            seq=[(1,0)];cur=(0,1)
            while cur!=(1,0) and len(seq)<q*q:
                seq.append(cur);cur=mult(cur,(0,1))
            if len(seq)==q*q-1:break
        else:continue
        break
    n=q+1;d=t-1;S=np.zeros((t,t),np.uint8)
    for i in range(t):
        for j in range(i+1):
            S[i,d-j]=M[M[power(b,d-i),math.comb(i,j)%p],power(a,i-j)]
    def orbit(x,j=1):
        out=[];v=np.array(x,np.uint8)[:,None]
        for _ in range(n):
            out.append(v[:,0].copy())
            for _ in range(j):v=prod(S,v,A,M)
        return np.array(out,np.uint8).T
    return A,M,inv,seq,orbit
def matrices(q,t,rep,rng):
    A,M,inv,seq,orb=group(q,t,rng);L=q*q-1;h=q+1
    if t==4 and rep%2==0:
        # Bai, Definition 3.1: lambda is primitive and mu=lambda^(q-1).
        beta=(q-1)*(1 if rep<3 else -1);theta=1 if rep<3 else -1
        a0=[];b0=[]
        for j in (0,1):
            for i in range(h):
                a0.append([*seq[(3*i+j*beta)%L],*seq[((q+2)*i)%L]])
                b0.append([*seq[((q-1)*i+j*theta)%L],1-j,j])
        return A,M,inv,np.array([np.array(a0).T,np.array(b0).T],np.uint8)
    first=np.eye(t,dtype=np.uint8)[0];steps=[s for s in range(1,h) if math.gcd(s,h)==1]
    r=int(rng.choice(steps));x=rng.integers(q,size=t,dtype=np.uint8);y=rng.integers(q,size=t,dtype=np.uint8)
    if not np.any(x):x[0]=1
    if not np.any(y):y[1]=1
    return A,M,inv,np.stack([np.hstack([orb(first),orb(x)]),np.hstack([orb(first,r),orb(y,r)])])
def rank_batch(g,c,A,M,inv):
    a=g.T[c].copy();nb,t,_=a.shape;idx=np.arange(nb);ok=np.ones(nb,bool);neg=np.argmin(A,axis=1)
    for i in range(t):
        col=a[:,i:,i];p=np.argmax(col!=0,axis=1)+i;ok&=(col!=0).any(axis=1)
        v=a[idx,p].copy();a[idx,p]=a[:,i];a[:,i]=v
        f=M[a[:,i+1:,i],inv[a[:,i,i]][:,None]]
        a[:,i+1:]=A[a[:,i+1:],M[neg[f][:,:,None],a[:,i,None,:]]]
    return ok
def failures(gs,q,t,A,M,inv):
    # Every simultaneous orbit rotation is an invertible projectivity in each
    # block. Test anchored representatives, then restore every rotated support.
    h=q+1;K=2*h;bad=set()
    for anchor,avail in [(0,range(1,K)),(h,range(h+1,K))]:
        it=itertools.combinations(avail,t-1)
        while ll:=list(itertools.islice(it,14000)):
            c=np.column_stack((np.full(len(ll),anchor),np.array(ll)))
            miss=~rank_batch(gs[0],c,A,M,inv)&~rank_batch(gs[1],c,A,M,inv)
            for C in c[miss]:
                for rot in range(h):bad.add(tuple(sorted(int(z//h*h+(z%h+rot)%h) for z in C)))
    return sorted(bad)
def choose(cols,fail,rng):
    alive=set(cols);bad=[set(c) for c in fail if set(c)<=alive]
    while bad:
        cnt=np.bincount([c for h in bad for c in h],minlength=max(alive)+1);c=int(rng.choice(np.flatnonzero(cnt==cnt.max())));alive.remove(c);bad=[h for h in bad if c not in h]
    return sorted(alive)
def run(job):
    o,rep=job;q,t=o['q'],o['t'];seed=35089+q*1471+t*121+rep*7101;rng=np.random.default_rng(seed)
    A,M,inv,gs=matrices(q,t,rep,rng);K=2*(q+1);bad=failures(gs,q,t,A,M,inv)
    cs=max((choose(range(K),bad,rng) for _ in range(6)),key=len);steps=[]
    # Find affine charts on both orbit families, using compatible zero supports
    # when a full-width nowhere-zero form is unavailable.
    for g in gs:
        coeff=rng.integers(q,size=(4500,t),dtype=np.uint8);prodv=prod(coeff,g,A,M)
        scores=(prodv[:,cs]!=0).sum(axis=1);best=int(np.argmax(scores));steps.append(prodv[best])
    cs=[c for c in cs if all(z[c]!=0 for z in steps)]
    eligible=[x for x in o['targets'] if x[0]<=len(cs)];stats=dict(t=t,q=q,seed=seed,all_width=K,uncovered_before=len(bad),certified_width=len(cs),eligible=len(eligible),attempts=[])
    if eligible:
        # The actual shared subspace and any further stored-row reduction can
        # earn a new cell. Never submit the published two-block size itself.
        k,v,cap=min(eligible,key=lambda x:(2*q**t-q-x[2],-x[0]));cols=rng.choice(cs,k,replace=False)
        G=[M[g[:,cols],inv[z[cols]][None,:]] for g,z in zip(gs,steps)]
        d=2*t-len(echelon(np.vstack(G),A,M)[0]);union=2*q**t-q**d
        if math.comb(k,t)*union<2.2e9:
            mats=[np.vstack([rows(np.arange(i,min(i+15000,q**t)),gg,q,A,M) for i in range(0,q**t,15000)]) for gg in G]
            # Global symbol permutations preserve the constants and can align
            # additional nonconstant words. Test the actual distinct rows.
            perm=np.arange(q,dtype=np.uint8) if rep%2==0 else rng.permutation(q).astype(np.uint8)
            x=np.unique(np.vstack([mats[0],perm[mats[1]]]),axis=0)
            if v!=q:
                maps=np.array([rng.permutation(q)%v for c in range(k)],np.uint8);x=maps[np.arange(k)[None,:],x]
            x=np.ascontiguousarray(x);start=len(x);fn=ctypes.CDLL(str(B/'merge.so')).merger;I=ctypes.c_int;P=ctypes.c_void_p;fn.argtypes=[P,I,I,I,I,I,P]
            keep=np.empty(len(x),np.uint8);n=fn(x.ctypes.data,len(x),k,t,v,seed,keep.ctypes.data);assert n>=0
            stats['attempts'].append([k,v,cap,start,n,d]);x=x[keep!=0]
            if n<cap:
                raw=subprocess.check_output([str(B/'format'),str(k)],input=x.tobytes())
                if len(raw)<50*1024**2:record(Path('results'),raw,dict(t=t,k=k,v=v,n=n,seed=seed,parent=dict(file=f'Singer action GF({q}), seed {seed}',credit='Bai XunDi, Singer orbit and symmetric-power CPHFs; independent restriction search',refs='cphf-smc2006;cphf-cl2018'),method='Singer-orbit CPHF shortening, affine normalization and compatible row replacement'))
    out=Path('singer_logs');out.mkdir(exist_ok=True);(out/f'{t}-{q}-{rep}.json').write_text(json.dumps(stats))
