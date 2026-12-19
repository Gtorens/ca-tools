"""Replay a matrix from its projected root and bytewise edits, then verify its text digest."""
import gzip
import hashlib
import io
import json
import lzma
import sys
from pathlib import Path
import numpy as np
from arrays import Parent
from blockmath import rows
from singer_root import diagonal

def baseline(recipe, repository, external):
    p = recipe['root']
    if p['kind'] == 'arraydata':
        q,t=p['v'],p['t']
        add,mul,_,generators=diagonal(q,t,p['generator_seed'])
        indices=np.arange(q**t)
        a=np.unique(np.vstack([rows(chunk,g,q,add,mul) for g in generators for chunk in np.array_split(indices,16)]),axis=0)
    elif p['kind'] == 'bush':
        parent=Parent(p,repository)
        a=np.vstack([parent.rows(chunk,np.arange(p['k'])) for chunk in np.array_split(np.arange(p['n']),32)])
    else:
        path=(repository/'table'/'arrays'/p['file']) if p['kind']=='stored' else external/p['file']
        if not path.exists():path=external/p['file'].split('_'+p['sha'][:12])[0]
        if not path.exists() and p['kind']=='archive':path=external/('_'.join(p['file'].split('_')[:5])+'.txt')
        raw=path.read_bytes()
        if path.suffix=='.gz':raw=gzip.decompress(raw)
        assert hashlib.sha256(raw).hexdigest()==p['sha']
        a=np.loadtxt(io.BytesIO(raw.replace(b'NA',b'0').replace(b'*',b'0')),dtype=np.int16,ndmin=2)
        a=np.maximum(a,0).astype(np.uint8)
    for step in recipe['steps']:
        cols=step['columns']
        if step.get('fixed'):a=a[(a[:,step['fixed']]==step['symbols']).all(axis=1)]
        a=a[:,cols]
        if step.get('maps'):
            initial=step.get('initial_columns',cols)
            maps=np.array(step['maps'],np.uint8)[[initial.index(c) for c in cols]]
            a=maps[np.arange(len(cols))[None,:],a]
    return np.ascontiguousarray(a)
def rebuild(path,repository,external,out):
    recipe=json.loads(path.read_text())
    base=baseline(recipe,repository,external)
    n,k=recipe['shape']
    # Copy indexed rows from the projected root. Negative indices select literal edited rows.
    with np.load(io.BytesIO(lzma.decompress(path.with_suffix('.xz').read_bytes()))) as edits:
        ids=edits['indices']; literal=ids<0
        result=np.empty((n,k),np.uint8)
        result[~literal]=base[ids[~literal]];result[literal]=edits['edits']
    with out.open('wb') as f:np.savetxt(f,result,fmt='%d')
    assert hashlib.sha256(out.read_bytes()).hexdigest()==recipe['sha256']
if __name__=='__main__':rebuild(*map(Path,sys.argv[1:]))
