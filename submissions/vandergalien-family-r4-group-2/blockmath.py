"""Field operations and canonical row-space descriptions for pairs of evaluation codes."""
import numpy as np
def tables(q,poly=None):
    p=next(i for i in range(2,q+1) if q%i==0)
    a=np.arange(q,dtype=np.int64)
    if p==q:return ((a[:,None]+a)%q).astype(np.uint8),((a[:,None]*a)%q).astype(np.uint8)
    if poly is None:
        poly={4:[1,1],8:[1,1,0],9:[2,2],16:[1,1,0,0],25:[2,4],27:[1,2,0]}[q]
    if poly[-1]==1 and p**(len(poly)-1)==q:poly=poly[:-1]
    e=len(poly);assert p**e==q
    d=(a[:,None]//p**np.arange(e))%p
    add=((d[:,None,:]+d[None,:,:])%p)@(p**np.arange(e))
    mul=np.empty((q,q),np.uint8)
    for u in range(q):
        for v in range(q):
            z=np.convolve(d[u],d[v])
            for c in range(2*e-2,e-1,-1):z[c-e:c]-=z[c]*np.array(poly)
            mul[u,v]=(z[:e]%p)@(p**np.arange(e))
    return add.astype(np.uint8),mul
def prod(x,y,A,M):
    x=np.asarray(x,dtype=np.uint8);y=np.asarray(y,dtype=np.uint8);z=np.zeros((len(x),y.shape[1]),np.uint8)
    for i in range(y.shape[0]):z=A[z,M[x[:,i,None],y[i,None,:]]]
    return z
def echelon(x,A,M):
    x=np.array(x,dtype=np.uint8,copy=True);row=0;piv=[];neg=np.argmin(A,axis=1);inv=np.argmax(M==1,axis=1)
    for c in range(x.shape[1]):
        choices=np.flatnonzero(x[row:,c])
        if not len(choices):continue
        i=row+choices[0];x[[i,row]]=x[[row,i]];x[row]=M[inv[x[row,c]],x[row]]
        f=x[:,c].copy();f[row]=0;x=A[x,M[neg[f,None],x[row,None,:]]];piv.append(c);row+=1
        if row==len(x):break
    return x[:row],piv
def null(x,A,M):
    a,p=echelon(x,A,M);f=[i for i in range(x.shape[1]) if i not in p]
    n=np.eye(x.shape[1],dtype=np.uint8)[f];n[:,p]=np.argmin(A,axis=1)[a[:,f].T];return n
def align(left,right,A,M):
    l,p=echelon(left,A,M);b,_=echelon(right,A,M)
    delta=A[b,np.argmin(A,axis=1)[prod(b[:,p],l,A,M)]]
    common=null(delta.T,A,M);_,piv=echelon(common,A,M)
    extra=np.eye(len(b),dtype=np.uint8)[[i for i in range(len(b)) if i not in piv]]
    return l,prod(np.vstack([common,extra]),b,A,M),len(common)
def rows(indices,g,q,A,M):
    coeff=(np.asarray(indices)[:,None]//q**np.arange(len(g)-1,-1,-1))%q
    return prod(coeff,g,A,M)
