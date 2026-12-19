import ctypes,concurrent.futures,json,math,os,subprocess,sys
from pathlib import Path
import numpy as np
from algebra import partial
from explicit import record
B=Path(__file__).resolve().parent;P=ctypes.c_void_p;I=ctypes.c_int
def optimize(part,g,v,t,seed,attempts):
    rng=np.random.default_rng(seed);n,k=part.shape;mask=np.ascontiguousarray(part==255,np.uint8)
    a=part.copy();a[mask!=0]=rng.integers(v,size=int(mask.sum()),dtype=np.uint8)
    f=ctypes.CDLL(str(Path('packer.so').resolve())).pack;f.argtypes=[P,P,I,I,I,I,I,I,I,P,P];active=np.ones(n,np.uint8);stats=np.zeros(2,np.int32)
    nn=f(a.ctypes.data,mask.ctypes.data,n,k,t,v,g,seed,attempts,active.ctypes.data,stats.ctypes.data)
    if nn<0:raise ValueError((nn,n,k,t,v,g))
    return a[active!=0],stats.tolist()
def run(task):
    o,rep,attempts=task;t,k,v,q=[o[s]for s in ('t','k','v','q')];seed=1499+t*431+k*347+v*953+rep*42071
    part,g=partial(q,t,v,o['kind'],k,seed,rep);a,stats=optimize(part,g,v,t,seed,attempts)
    n=len(a)*g;folder=Path('logs');folder.mkdir(exist_ok=True);(folder/f'{t}-{k}-{v}-{q}-{o["kind"]}-{rep}.json').write_text(json.dumps(dict(o,n=n,initial=len(part)*g,group=g,after_prune=stats[0]*g,edits=stats[1])))
    if n>=o['cap']:return
    rows=np.ascontiguousarray(np.vstack([(a//g)*g+(a+h)%g for h in range(g)]));raw=subprocess.check_output([str(B/'format'),str(k)],input=rows.tobytes())
    if len(raw)>=50*2**20:return
    name='Bose–Bush polynomial evaluation' if o['kind']=='poly' else 'reciprocal planes in PG(2,q), Raaphorst–Moura–Stevens'
    parent=dict(file=f'{name} over GF({q})',credit=name,refs='oa-bose1938;oa-bush1952' if o['kind']=='poly' else 'lfsr-rms2014',source_q=q)
    record(Path('results'),raw,dict(t=t,k=k,v=v,n=n,parent=parent,kind=o['kind'],q=q,seed=seed,rep=rep,group=g,method='punctured polynomial orbits with orbit-specific completion' if o['kind']=='poly' else 'punctured reciprocal projective orbits with orbit-specific completion',initial=len(part)*g,after_prune=stats[0]*g,edits=stats[1]))
