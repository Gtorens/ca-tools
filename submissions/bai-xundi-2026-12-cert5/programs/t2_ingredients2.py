"""Strength-2 arrays of the table: largest sets of pairwise disjoint rows on the first k, k-1, k-2 columns."""
import sys, csv, json, os, numpy as np, time
sys.path.insert(0,'.')
from calib import load_array, ROOT
def graphs(A, drops=(0,1,2)):
    """adjacency (rows that differ in every one of the first k-d columns) for each d in drops"""
    N,k=A.shape
    dmax=max(drops)
    kk=k-dmax
    rng=np.random.default_rng(1)
    cols=rng.choice(kk,size=min(kk,48),replace=False)
    S=A[:,cols]
    edges={d:[] for d in drops}
    for r in range(N-1):
        cand=np.nonzero(~(S[r+1:]==S[r]).any(axis=1))[0]+r+1
        if len(cand)==0: continue
        eq=(A[cand]==A[r])
        ok=~eq[:,:kk].any(axis=1)
        for d in sorted(drops,reverse=True):
            okd=ok & ~eq[:,kk:k-d].any(axis=1) if d<dmax else ok
            for c in cand[okd]: edges[d].append((r,int(c)))
    return edges
def max_clique(N, edges, limit, tmax=8.0):
    adj=[set() for _ in range(N)]
    for a,b in edges: adj[a].add(b); adj[b].add(a)
    best=[]; t0=time.time()
    # greedy first
    order=sorted(range(N),key=lambda x:-len(adj[x]))
    for start in order[:30]:
        if not adj[start]: break
        cl=[start]; P=set(adj[start])
        while P:
            u=max(P,key=lambda x:len(adj[x]&P)); cl.append(u); P&=adj[u]
        if len(cl)>len(best): best=cl
        if len(best)>=limit: return best[:limit]
    def bk(R,P,X):
        nonlocal best
        if time.time()-t0>tmax or len(best)>=limit: return
        if not P and not X:
            if len(R)>len(best): best=list(R)
            return
        if len(R)+len(P)<=len(best): return
        u=max(P|X,key=lambda x:len(adj[x]&P))
        for w in list(P-adj[u]):
            bk(R+[w],P&adj[w],X&adj[w]); P.remove(w); X.add(w)
    bk([],{i for i in range(N) if adj[i]},set())
    if not best: best=[0]
    return best[:limit]
def process(m):
    f=m['file']; p=ROOT+'/table/arrays/'+f
    if not os.path.exists(p):
        p=p+'.gz'
        if not os.path.exists(p): return None
    v=int(m['v']); k=int(m['k']); N=int(m['N'])
    A=load_array(p)
    if A.shape!=(N,k) or (A<0).any(): return None
    drops=[d for d in (0,1,2) if k-d>=2]
    E=graphs(A,drops)
    S={}
    for d in drops: S[d]=sorted(max_clique(N,E[d],v))
    return dict(file=os.path.basename(p),v=v,k=k,N=N,S={str(d):S[d] for d in drops},sha=m['sha256'],src=m['source_id'])
if __name__=='__main__':
    from multiprocessing import Pool
    man=[m for m in csv.DictReader(open(ROOT+'/table/MANIFEST.csv')) if m['t']=='2']
    out=[]
    with Pool(2) as pool:
        for i,r in enumerate(pool.imap_unordered(process,man,chunksize=4)):
            if r:
                out.append(r)
                print(r['file'],{d:len(s) for d,s in r['S'].items()},flush=True)
    json.dump(out,open('t2_ingredients2.json','w'))
    print('DONE')
