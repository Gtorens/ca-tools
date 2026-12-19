"""Finite-field polynomial rows, public parents, and rendering compact fusion recipes."""
from pathlib import Path
import gzip,hashlib,itertools,json,os,subprocess
import numpy as np
def field(q):
    p=next(i for i in range(2,q+1) if q%i==0)
    coeff={4:[1,1],8:[1,1,0],9:[2,2],16:[1,1,0,0],25:[2,4],27:[1,2,0],32:[1,0,1,0,0]}.get(q,[0])
    e=len(coeff)
    if p**e!=q:raise ValueError(q)
    digits=[np.array([(i//p**j)%p for j in range(e)]) for i in range(q)]
    def enc(v):return sum(int(x%p)*p**i for i,x in enumerate(v))
    add=np.empty((q,q),np.uint8);mul=add.copy()
    for i,x in enumerate(digits):
        for j,y in enumerate(digits):
            product=np.convolve(x,y)
            for k in range(len(product)-1,e-1,-1):product[k-e:k]-=product[k]*np.array(coeff)
            add[i,j]=enc(x+y);mul[i,j]=enc(product[:e])
    return add,mul
class Parent:
    def __init__(self,meta,up):
        self.meta=meta;self.t=meta['t'];self.q=meta['v'];self.k=meta['k'];self.n=meta['n'];self.matrix=None
        if meta['kind']=='bush':
            self.add,self.mul=field(self.q); q=self.q;t=self.t
            points=np.ones((t,q+1),np.uint8)
            for j in range(1,t):points[j,:q]=self.mul[points[j-1,:q],np.arange(q)]
            points[:-1,q]=0;self.points=points
            self.powers=np.array([q**j for j in reversed(range(t))],dtype=np.int64)
        else:
            f=up/'table/arrays'/meta['file']
            raw=gzip.decompress(f.read_bytes()) if f.suffix=='.gz' else f.read_bytes()
            assert hashlib.sha256(raw).hexdigest()==meta['sha']
            import io
            a=np.loadtxt(io.BytesIO(raw.replace(b'NA',b'-1').replace(b'*',b'-1')),ndmin=2,dtype=np.int16)
            assert a.shape==(self.n,self.k) and a.max()<self.q
            a[a<0]=0;self.matrix=a.astype(np.uint8)
    def rows(self,ids,cols):
        if self.matrix is not None:return self.matrix[np.ix_(ids,cols)]
        co=(np.asarray(ids)[:,None]//self.powers)%self.q
        a=np.zeros((len(ids),len(cols)),np.uint8)
        for j in range(self.t):a=self.add[a,self.mul[co[:,j,None],self.points[j,cols][None,:]]]
        return a
def render(recipe,up,writer,output):
    parent=Parent(recipe['parent'],up);cols=recipe['columns']
    erase=recipe['type']=='erasure'
    if erase:
        maps=np.zeros((len(cols),parent.q),np.uint8);bad=np.zeros_like(maps,dtype=bool)
        for i,subset in enumerate(recipe['bad']):
            assert len(set(subset))==parent.q-recipe['v']
            bad[i,subset]=True;maps[i,~bad[i]]=np.arange(recipe['v'])
    else:
        maps=np.array(recipe['maps'],dtype=np.uint8);omit=np.array(recipe['removed'],dtype=np.int64)
        assert len(set(omit))==len(omit) and omit.min()>=0 and omit.max()<parent.n
    assert len(set(cols))==len(cols);written=0;source_index=0
    post=np.array(recipe.get('prune_rows',[]),dtype=np.int64)
    with output.open('wb') as f:
        proc=subprocess.Popen([str(writer),str(len(cols))],stdin=subprocess.PIPE,stdout=f)
        try:
            for start in range(0,parent.n,20000):
                ids=np.arange(start,min(start+20000,parent.n))
                if not erase:ids=ids[~np.isin(ids,omit)]
                values=parent.rows(ids,cols)
                if erase:values=values[bad[np.arange(len(cols))[None,:],values].sum(axis=1)<=len(cols)-recipe['t']]
                if len(post):
                    ix=np.arange(source_index,source_index+len(values));source_index+=len(values)
                    values=values[~np.isin(ix,post)]
                written+=len(values);mat=maps[np.arange(len(cols))[None,:],values]
                proc.stdin.write(mat.tobytes())
        finally:proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError('canonical output failed')

    assert written==recipe['n']
