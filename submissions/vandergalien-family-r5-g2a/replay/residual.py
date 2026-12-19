"""Complete precisely the deficient minors of a rectangular field matrix with smaller field blocks."""
import collections,concurrent.futures,ctypes,itertools,json,math,subprocess,sys
from pathlib import Path
import numpy as np
from algebra import source
from arrays import field
from singer import rank_batch
from blockmath import prod
from explicit import record
P=ctypes.c_void_p;I=ctypes.c_int;B=Path(__file__).resolve().parent
def vectors(s,t):return (np.arange(s**t)[:,None]//s**np.arange(t)%s).astype(np.uint8)
def run(item):
    o,rep=item;t,k,v,q=(o[c]for c in ('t','k','v','q'));s0=2899+t*791+v*31+k*17+rep*9341;rng=np.random.default_rng(s0);A,M=field(q);base=source(q,t,'poly')[0];extra=k-len(base)
    if extra<0:return
    G=np.vstack([base,rng.integers(q,size=(extra,t),dtype=np.uint8)]).T
    inv=np.argmax(M==1,axis=1);missing=[];it=itertools.combinations(range(k),t)
    while block:=list(itertools.islice(it,12000)):
        cs=np.array(block,dtype=np.int32);missing.extend(cs[~rank_batch(G,cs,A,M,inv)])
    bad=np.array(missing,np.int32).reshape(-1,t);log=dict(t=t,k=k,v=v,q=q,deficient=len(bad),factors=o['factors']);path=Path('logs')/f'{t}-{k}-{v}-{q}-{rep}.json';sol=[]
    for s in o['factors']:
        a,m=field(s);h=rng.integers(s,size=(k,t),dtype=np.uint8);fit=ctypes.CDLL(str(Path('residual.so').resolve())).fit;fit.argtypes=[P,I,I,I,P,P,P,I,I,I]
        steps=max(30,min(9000,500000//max(len(bad)*t//k,1)));n=fit(h.ctypes.data,k,t,s,a.ctypes.data,m.ctypes.data,bad.ctypes.data,len(bad),steps,s0)
        log['unsatisfied']=n
        if n:break
        if len(bad):assert all(rank_batch(h.T,bad[i:i+12000],a,m,np.argmax(m==1,axis=1)).all() for i in range(0,len(bad),12000))
        sol.append(h)
    if len(sol)==len(o['factors']):
        x=prod(vectors(q,t),G,A,M)%v;z=np.zeros((1,k),np.uint8)
        for h,s in zip(sol,o['factors']):
            a,m=field(s);u=prod(vectors(s,t),h.T,a,m);z=(z[:,None,:]*s+u[None,:,:]).reshape(-1,k)
        y=np.unique(np.vstack((x,z)),axis=0);log['n']=len(y)
        if len(y)<o['cap']:
            raw=subprocess.check_output([str(B/'format'),str(k)],input=y.tobytes())
            if len(raw)<50*2**20:record(Path('results'),raw,dict(t=t,k=k,v=v,q=q,n=len(y),seed=s0,method='heterogeneous finite-field product on deficient column subsets',parent=dict(file=f'Polynomial block GF({q}) and field factors {o["factors"]}',credit='K. A. Bush and R. C. Bose; direct-product construction',refs='oa-bush1952;oa-bose1938'),deficient=len(bad),factors=o['factors'],main=G.T.tolist(),supplements=[h.tolist()for h in sol]))
    path.write_text(json.dumps(log))
