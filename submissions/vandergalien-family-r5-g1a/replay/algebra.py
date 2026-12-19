"""Polynomial and reciprocal-projective ingredients generated over GF(q)."""
import itertools
from functools import lru_cache
import numpy as np
from arrays import field
@lru_cache(None)
def points(q,t):
    return np.array([a for i in range(t) for suffix in itertools.product(range(q),repeat=t-i-1) for a in [(0,)*i+(1,)+suffix]],np.uint8)
@lru_cache(None)
def source(q,t,kind):
    A,M=field(q);neg=np.argmin(A,axis=1);one=np.arange(q);inv=np.argmax(M==1,axis=1)
    if kind=='poly':
        G=np.ones((q+1,t),np.uint8)
        for i in range(1,t):G[:q,i]=M[G[:q,i-1],one]
        G[-1,:]=0;G[-1,-1]=1
        if t==3 and q%2==0:G=np.vstack([G,[0,1,0]]).astype(np.uint8)
        return [G]
    assert t==3
    # A cubic without a field root defines the extension. Compute the reciprocal
    # projectively from the last two rows of the multiplication-by-x matrix.
    x=one;abc=next((a,b,c) for a in range(1,q) for b in range(q) for c in range(q) if np.all(A[A[A[M[M[x,x],x],M[c,M[x,x]]],M[b,x]],a]))
    a,b,c=[int(neg[s]) for s in abc];P=points(q,3);x,y,z=P.T
    X=np.stack([M[a,z],A[x,M[b,z]],A[y,M[c,z]]],axis=1)
    Y=np.stack([M[a,X[:,2]],A[X[:,0],M[b,X[:,2]]],A[X[:,1],M[c,X[:,2]]]],axis=1)
    m=np.stack([P,X,Y],axis=2);h=m[:,1,:];j=m[:,2,:]
    T=np.stack([A[M[h[:,(s+1)%3],j[:,(s+2)%3]],neg[M[h[:,(s+2)%3],j[:,(s+1)%3]]]] for s in range(3)],axis=1)
    norm=inv[T[np.arange(len(T)),np.argmax(T!=0,axis=1)]];T=M[T,norm[:,None]]
    assert len(np.unique(T,axis=0))==len(P)
    for line in P:
        vals=A[A[M[line[0],P[:,0]],M[line[1],P[:,1]]],M[line[2],P[:,2]]]
        arr=T[vals==0];ii,jj=np.triu_indices(len(arr),1);h,j=arr[ii],arr[jj]
        cp=np.stack([A[M[h[:,(s+1)%3],j[:,(s+2)%3]],neg[M[h[:,(s+2)%3],j[:,(s+1)%3]]]] for s in range(3)],axis=1)
        cp=M[cp,inv[cp[np.arange(len(cp)),np.argmax(cp!=0,axis=1)]][:,None]]
        assert len(np.unique(cp,axis=0))==len(cp)
    return [P,T]
@lru_cache(None)
def cyclic(q,g):
    A,M=field(q)
    for alpha in range(1,q):
        h=[1];b=int(M[1,alpha])
        while b!=1:h.append(b);b=int(M[b,alpha])
        if len(h)==q-1:break
    logs=np.zeros(q,np.int32);logs[h]=np.arange(q-1)
    return np.array(h,np.uint8),logs
def partial(q,t,v,kind,k,seed,rep,group=None,shared_maps=False):
    import math
    rng=np.random.default_rng(seed);A,M=field(q);G=source(q,t,kind);K=len(G[0]);cs=rng.choice(K,k,replace=False) if rep else np.arange(k);g=group or math.gcd(q-1,v);assert (q-1)%g==v%g==0
    h,logs=cyclic(q,g);stride=(q-1)//g;co=points(q,t);co=np.vstack([M[co,h[i]] for i in range(stride)])
    mats=[];firstmap=None
    for raw in G:
        y=np.zeros((len(co),k),np.uint8)
        for j in range(t):y=A[y,M[co[:,j,None],raw[cs,j][None,:]]]
        maps=np.full((k,q),255,np.uint8)
        for j in range(k):
            residues=rng.permutation(stride)[:v//g] if rep else np.arange(v//g)
            for i,z in enumerate(residues):maps[j,h[z+stride*np.arange(g)]]=i*g+np.arange(g)
        if firstmap is None:firstmap=maps
        if shared_maps:maps=firstmap
        mats.append(maps[np.arange(k)[None,:],y])
    return np.ascontiguousarray(np.vstack(mats)),g
