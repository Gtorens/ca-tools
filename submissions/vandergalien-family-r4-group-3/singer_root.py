import math
import numpy as np
from arrays import field
from blockmath import prod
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
