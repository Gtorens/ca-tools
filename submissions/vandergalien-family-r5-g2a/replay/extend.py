"""Exhaustively pair projective column choices to extend a heterogeneous strength-three certificate."""
from residual import *
from algebra import points
def options(group):
    k=len(group[0][1]);ii,jj=np.triu_indices(k,1);items=[(-1,[])]
    for s,H in group:
        A,M=field(s);neg=np.argmin(A,axis=1);h,j=H[ii],H[jj]
        cp=np.stack([A[M[h[:,(a+1)%3],j[:,(a+2)%3]],neg[M[h[:,(a+2)%3],j[:,(a+1)%3]]]]for a in range(3)],axis=1)
        dots=prod(points(s,3),cp.T,A,M)!=0
        masks=[int.from_bytes(x.tobytes(),'little') for x in np.packbits(dots,axis=1,bitorder='little')]
        items=[(old&m,vs+[row]) for old,vs in items for row,m in zip(points(s,3),masks) if old&m]
    return items
def adjacent(groups,rng):
    total=(1<<math.comb(len(groups[0][0][1]),2))-1;a,b=map(options,groups);rng.shuffle(a);rng.shuffle(b);sol=None;count=0
    for x,vs in a:
        missing=total^x
        for y,ws in b:
            if (y&missing)==missing:
                count+=1
                if rng.integers(count)==0:sol=[vs,ws]
                if count>=60:break
        if count>=60:break
    if sol is None:return None
    return [[(s,np.vstack([h,col])) for (s,h),col in zip(block,cs)]for block,cs in zip(groups,sol)]
def full(group):
    a=np.zeros((1,len(group[0][1])),np.uint8)
    for s,h in group:
        A,M=field(s);block=prod(vectors(s,3),h.T,A,M);a=(a[:,None,:]*s+block[None,:,:]).reshape(-1,len(h))
    return a
def disjoint(a,v,rng):
    k=a.shape[1];best=[]
    for rep in range(5):
        order=rng.permutation(len(a));taken=np.zeros((k,max(v,int(a.max())+1)),bool);picked=[]
        for r in order:
            if not taken[np.arange(k),a[r]].any():
                picked.append(int(r));taken[np.arange(k),a[r]]=1
                if len(picked)==v:break
        if len(picked)>len(best):best=picked
    return best
def mapped(a,d,idx,v,rng):
    k=a.shape[1];w=int(a.max())+1;mp=np.empty((k,w),np.uint8)
    for j in range(k):
        z=a[idx[:d],j];others=np.setdiff1d(np.arange(w),z);mp[j,z]=np.arange(d);mp[j,others]=np.r_[np.arange(d,v),rng.integers(v,size=w-v)]
    return np.ascontiguousarray(mp[np.arange(k)[None,:],a])
def emit(groups,seed,rep,path):
    k=len(groups[0][0][1]);rng=np.random.default_rng(seed);alph=[math.prod(s for s,h in group)for group in groups]
    eligible=[(v,cap) for v in range(max(3,min(alph)-6),min(25,min(alph))+1) if (cap:=CAP.get((k,v))) and sum(a**3 for a in alph)<cap*1.07]
    if not eligible:return []
    a,b=map(full,groups);ids=[disjoint(x,max(v for v,c in eligible),rng) for x in (a,b)];w=[]
    for v,cap in eligible:
        d=min(v,len(ids[0]),len(ids[1]));ma,mb=[mapped(x,d,i,v,rng)for x,i in zip((a,b),ids)];both=np.vstack((ma,mb));z=np.unique(both.view(np.dtype((np.void,k))).ravel(),return_index=True)[1];mat=np.ascontiguousarray(both[np.sort(z)])
        # Restrict the secondary deletion calculation to deficient primary triples.
        cs=np.array(list(itertools.combinations(range(k),3)),np.int32);ok=np.ones(len(cs),bool)
        for s,h in groups[0]:
            A,M=field(s);ok&=rank_batch(h.T,cs,A,M,np.argmax(M==1,axis=1))
        ds=np.ascontiguousarray(cs[~ok]);f=ctypes.CDLL(str(Path('supplement.so').resolve())).trim;f.argtypes=[P,I,P,I,I,I,I,P,I,P];keep=np.empty(len(mb),np.uint8)
        if len(ds)*len(ma)<500e6:
            n=f(ma.ctypes.data,len(ma),mb.ctypes.data,len(mb),k,3,v,ds.ctypes.data,len(ds),keep.ctypes.data)
            if n==-1:raise ValueError('rank check and expanded coverage disagree')
            if n>=0:
                y=np.vstack((ma,mb[keep!=0]));ii=np.unique(y.view(np.dtype((np.void,k))).ravel(),return_index=True)[1];mat=np.ascontiguousarray(y[np.sort(ii)])
        w.append([v,len(mat),d])
        if len(mat)<cap:
            raw=subprocess.check_output([str(B/'format'),str(k)],input=mat.tobytes())
            if len(raw)<50*2**20:record(Path('results'),raw,dict(t=3,k=k,v=v,q=max(max(s for s,h in group) for group in groups),n=len(mat),seed=seed,rep=rep,factors=[[s for s,h in g]for g in groups],generators=[[h.tolist()for s,h in g]for g in groups],aligned=d,method='projective column extension and residual completion of heterogeneous field blocks',parent=dict(file='Round-five heterogeneous generator '+path,credit='K. A. Bush and R. C. Bose; Sherwood, Martirosyan and Colbourn, covering perfect hash families',refs='cphf-smc2006;oa-bose1938;oa-bush1952')))
    return w
def run(job):
    x,rep=job
    if 'main' in x:factors=[[x['q']],x['factors']];gs=[[x['main']],x['supplements']]
    else:factors=x['factors'];gs=x['generators']
    groups=[[(s,np.array(h,np.uint8))for s,h in zip(a,b)] for a,b in zip(factors,gs)];orig=x['k'];seed=int(x['sha'][:7],16)+rep*731;rng=np.random.default_rng(seed);initial=orig if rep<3 else orig-min(4,rep-1)
    if initial<orig:
        cols=np.sort(rng.choice(orig,initial,replace=False));groups=[[(s,h[cols])for s,h in group] for group in groups]
    path=x['sha'];out=[]
    for k in range(initial,80):
        out.append([k,emit(groups,seed+k,rep,path)]);nxt=adjacent(groups,rng)
        if nxt is None:break
        groups=nxt
    (Path('logs')/f'{path}-{rep}.json').write_text(json.dumps(dict(t=3,k=orig,v=x['v'],start=initial,max_width=k,path=path,trials=out)))
