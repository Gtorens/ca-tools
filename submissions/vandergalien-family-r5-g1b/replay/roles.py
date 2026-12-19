"""Punctured CPHFs with rank-tested, disjoint coverage responsibilities per block."""
from pathlib import Path
import concurrent.futures,ctypes,hashlib,itertools,json,math,subprocess,sys
import numpy as np
from algebra import points,source,cyclic
from arrays import field
from blockmath import prod
from singer import matrices,rank_batch
from diagonal import diagonal
from explicit import record
B=Path(__file__).resolve().parent;P=ctypes.c_void_p;I=ctypes.c_int
def matrices_for(o,rep,seed):
    q,t,k=(o[s]for s in ('q','t','k'));rng=np.random.default_rng(seed);A,M=field(q)
    if o['kind']=='inverse':gs=np.stack([x.T for x in source(q,3,'inverse')])
    elif o['kind']=='singer':
        if t==4:A,M,inv,gs=matrices(q,4,2*(rep%2),rng)
        else:A,M,inv,gs=diagonal(q,t,seed)
    else:
        path=Path(__import__('os').environ['CA_REPO'])/'table/certificates'/o['parent']['file'];assert hashlib.sha256(path.read_bytes()).hexdigest()==o['parent']['sha']
        c=np.loadtxt(path,dtype=np.int64,ndmin=2);gs=((c[:,None,:]//q**np.arange(t-1,-1,-1)[None,:,None])%q).astype(np.uint8)
    cols=np.sort(rng.choice(gs.shape[2],k,replace=False));return A,M,gs[:,:,cols],cols.tolist()
def partition(o,A,M,gs,rep,rng):
    m,t,k=gs.shape;inv=np.argmax(M==1,axis=1);L=math.comb(k,t);ok=np.empty((m,L),np.bool_);it=itertools.combinations(range(k),t);pos=0
    while part:=list(itertools.islice(it,12000)):
        cs=np.array(part,np.int32)
        for h in range(m):ok[h,pos:pos+len(cs)]=rank_batch(gs[h],cs,A,M,inv)
        pos+=len(cs)
    if not ok.any(0).all():return None
    if rep%3==2:
        winner=np.argmax(rng.random(ok.shape)+ok*2,axis=0)
    else:
        perm=np.argsort(-ok.sum(1)) if rep%3==0 else rng.permutation(m)
        winner=perm[np.argmax(ok[perm],axis=0)]
    return winner
def cover(o,gs,win,A,M,seed,rep):
    q,t,k,v=(o[s]for s in ('q','t','k','v'));g=math.gcd(q-1,v);rng=np.random.default_rng(seed);h,_=cyclic(q,g);stride=(q-1)//g
    co=points(q,t);co=np.vstack([M[co,h[i]]for i in range(stride)]);L=math.comb(k,t)
    # Obligation lists are indexed by colex rank. The dense field-rank masks use lexicographic order.
    C=np.array([[math.comb(i,j+1)for j in range(t)]for i in range(k)])
    it=itertools.combinations(range(k),t);colex=np.empty(L,np.int32);pos=0
    while sub:=list(itertools.islice(it,16000)):
        cc=np.array(sub,np.int32);colex[pos:pos+len(cc)]=C[cc,np.arange(t)].sum(1);pos+=len(cc)
    mats=[];sizes=[];assignments=0
    for b,G in enumerate(gs):
        role=np.ascontiguousarray(win==b,np.uint8);nr=int(role.sum());sizes.append(nr)
        if not nr:continue
        if nr*len(co)>165e6:return None
        y=prod(co,G,A,M);mp=np.full((k,q),255,np.uint8)
        for c in range(k):
            residues=np.arange(v//g) if rep==0 else rng.permutation(stride)[:v//g]
            for i,z in enumerate(residues):mp[c,h[z+stride*np.arange(g)]]=i*g+np.arange(g)
        x=np.ascontiguousarray(mp[np.arange(k)[None,:],y]);keep=np.empty(len(x),np.uint8);st=np.zeros(2,np.int32);cr=np.empty_like(role);cr[colex]=role
        fn=ctypes.CDLL(str(Path('role_oblig.so').resolve())).obligations;fn.argtypes=[P,I,I,I,I,I,I,I,I,P,P,P]
        trials=max(2,min(280,int(170e6/(len(x)*g*k+L*2**t))))
        nn=fn(x.ctypes.data,len(x),k,t,v,g,seed+b,trials,trials,keep.ctypes.data,st.ctypes.data,cr.ctypes.data)
        if nn<0:return None
        assignments+=int(st[1]);x=np.ascontiguousarray(x[keep!=0]);blank=np.ascontiguousarray(x==255,np.uint8);x[blank!=0]=rng.integers(v,size=int(blank.sum()),dtype=np.uint8);keep=np.empty(len(x),np.uint8)
        fn=ctypes.CDLL(str(Path('role_pack.so').resolve())).pack;fn.argtypes=[P,P,I,I,I,I,I,I,I,P,P,P]
        nn=fn(x.ctypes.data,blank.ctypes.data,len(x),k,t,v,g,seed,0,keep.ctypes.data,st.ctypes.data,role.ctypes.data)
        if nn<0:raise ValueError(('block',o,nn))
        x=x[keep!=0]
        # Recode every block so one complete orbit is shared, with a uniform
        # class permutation and a cyclic shift in each coordinate.
        anchor=x[int(rng.integers(len(x)))];cl=x//g;ac=anchor//g;cl=np.where(cl==ac,0,np.where(cl==0,ac,cl))
        x=(cl*g+(x.astype(np.int16)-anchor%g)%g).astype(np.uint8)
        # Use a canonical representative for the cyclic action before uniting blocks.
        x=((x//g)*g+(x.astype(np.int16)-(x[:,:1]%g))%g).astype(np.uint8);mats.append(x)
    x=np.unique(np.vstack(mats),axis=0);return x,g,sizes,assignments
def run(job):
    o,rep=job;t,k,v,q=[o[s]for s in ('t','k','v','q')];seed=21679+rep*15467+q*331+k*821+t*191
    A,M,G,cols=matrices_for(o,rep,seed);coverage=partition(o,A,M,G,rep,np.random.default_rng(seed));d=Path('logs');d.mkdir(exist_ok=True);log=dict(t=t,k=k,v=v,q=q,cap=o['cap'],kind=o['kind'],complete=coverage is not None)
    path=d/f'{t}-{k}-{v}-{q}-{o["kind"]}-{seed}-{o["parent"]["file"][:5]}.json'
    if coverage is not None:
        res=cover(o,G,coverage,A,M,seed,rep)
        if res:
            x,g,sizes,edits=res;n=len(x)*g;log.update(n=n,role_sizes=sizes,patched=edits)
            if n<o['cap']:
                mat=np.ascontiguousarray(np.vstack([(x//g)*g+(x+h)%g for h in range(g)]));raw=subprocess.check_output([str(B/'format'),str(k)],input=mat.tobytes())
                if len(raw)<50*2**20:record(Path('results'),raw,dict(t=t,k=k,v=v,n=n,seed=seed,rep=rep,parent=o['parent'],q=q,group=g,columns=cols,role_sizes=sizes,patched=edits,kind=o['kind'],method='rank-partitioned CPHF with punctured orbit completion'))
    path.write_text(json.dumps(log))
