"""Rebuild each shipped round-three matrix from its recipe or canonical gzip witness."""
import base64,gzip,hashlib,json,subprocess,zlib
from pathlib import Path
import numpy as np
from arrays import Parent
from blockmath import align,tables,rows
def decoded(value):
    return np.cumsum(np.frombuffer(zlib.decompress(base64.b64decode(value)),dtype='<u4'),dtype=np.int64)
def chunks(r,up):
    t,k,v,n=[r[z] for z in ('t','k','v','n')];p=r['parent'];cols=r['columns'];q=p['v'];typ=r['type']
    assert len(cols)==k and len(set(cols))==k
    if typ=='arc':
        a,m=tables(q,p['poly']);g=np.array(p['g'],np.uint8);s=r['side'];g0,g1,d=align(g[s],g[1-s],a,m)
        mm=np.array(r['maps'],np.uint8)
        for i,g in enumerate((g0,g1)):
            for lo in range(0,q**t,16000):
                ids=np.arange(lo,min(q**t,lo+16000))
                if i:ids=ids[(ids%q**(t-d)!=0)&~np.isin(ids,r['removed'])]
                yield mm[np.arange(k)[None,:],rows(ids,g[:,cols],q,a,m)]
        return
    src=Parent(p,up)
    if typ=='fold':
        drop=decoded(r['removed_delta_u32_zlib']);assert len(drop)==len(np.unique(drop))==r['removed_count'] and min(drop)>=0 and max(drop)<src.n
        mm=np.array(r['maps'],np.uint8)
        for lo in range(0,src.n,16000):
            ids=np.arange(lo,min(src.n,lo+16000));ids=ids[~np.isin(ids,drop)]
            yield mm[np.arange(k)[None,:],src.rows(ids,cols)]
    elif typ=='derived':
        keep=decoded(r['kept_delta_u32_zlib'])
        for lo in range(0,len(keep),16000):yield src.rows(keep[lo:lo+16000],cols)
    else:raise ValueError(typ)
def write(r,up,formatter,dest,witness=None):
    if r['type'] in ('repair','explicit'):
        with gzip.open(witness,'rb') as fi,dest.open('wb') as fo:
            import shutil;shutil.copyfileobj(fi,fo)
    else:
        n=0
        with dest.open('wb') as f:
            with subprocess.Popen([str(formatter),str(r['k'])],stdin=subprocess.PIPE,stdout=f) as proc:
                for x in chunks(r,up):
                    assert x.shape[1]==r['k'] and (not len(x) or x.max()<r['v'])
                    proc.stdin.write(x.tobytes());n+=len(x)
                proc.stdin.close();assert proc.wait()==0
        assert n==r['n']
    with dest.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
