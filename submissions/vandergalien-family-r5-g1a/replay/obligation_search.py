import concurrent.futures,ctypes,json,math,subprocess,sys
from pathlib import Path
import numpy as np
from algebra import partial
from orbit_search import optimize,P,I,B,record
def run(arg):
    o,rep,trial=arg;t,k,v,q=[o[x] for x in ('t','k','v','q')];seed=2153+t*733+k*601+v*389+rep*3169
    a,g=partial(q,t,v,o['kind'],k,seed,rep,o.get('group'));n=len(a);keep=np.empty(n,np.uint8);stats=np.zeros(2,np.int32)
    f=ctypes.CDLL(str(Path('obligations.so').resolve())).obligations;f.argtypes=[P,I,I,I,I,I,I,I,I,P,P]
    attempts=max(2,min(trial,int(180000000/(n*g*k+math.comb(k,t)*2**t))))
    nn=f(a.ctypes.data,n,k,t,v,g,seed,attempts,max(15,attempts),keep.ctypes.data,stats.ctypes.data)
    if nn<0:raise ValueError((nn,o))
    b,p=optimize(np.ascontiguousarray(a[keep!=0]),g,v,t,seed,0);N=len(b)*g;d=Path('logs');d.mkdir(exist_ok=True)
    (d/f'{t}-{k}-{v}-{q}-{o["kind"]}-{rep}.json').write_text(json.dumps(dict(o,n=N,erased=(n-nn)*g,attempts=int(stats[0]),filled=int(stats[1]),group=g)))
    if N>=o['cap']:return
    mat=np.ascontiguousarray(np.vstack([(b//g)*g+(b+h)%g for h in range(g)]));raw=subprocess.check_output([str(B/'format'),str(k)],input=mat.tobytes())
    if len(raw)>=50*2**20:return
    author='K. A. Bush and R. C. Bose' if o['kind']=='poly' else 'S. Raaphorst, L. Moura and B. Stevens'
    parent=dict(file=f'{o["kind"]} field generators over GF({q})',credit=author,refs='oa-bush1952;oa-bose1938' if o['kind']=='poly' else 'lfsr-rms2014')
    record(Path('results'),raw,dict(t=t,k=k,v=v,n=N,parent=parent,kind=o['kind'],q=q,group=g,seed=seed,rep=rep,attempts=attempts,erased=(n-nn)*g,patched=int(stats[1]),method='targeted completion of punctured finite-field orbits'))
