"""Replay a projection, symbol fusion, or column extension from its recorded parent."""
import gzip
import argparse
import hashlib
import json
from pathlib import Path

def normalized(data):
    return [bytes(max(0,int(x)) if x not in (b'NA',b'*') else 0 for x in line.split()) for line in data.replace(b',',b' ').splitlines() if line.strip()]

def baseline(rows, recipe):
    if recipe.get('slice'):
        col,symbol=recipe['slice']
        rows=[r for r in rows if r[col]==symbol]
    columns=recipe['columns']
    maps=recipe.get('symbol_maps')
    if maps:
        return list(dict.fromkeys(bytes(m[r[c]] for c,m in zip(columns,maps)) for r in rows))
    offset=recipe.get('offset',0)
    return list(dict.fromkeys(bytes(r[c]-offset for c in columns) for r in rows))

def regenerate(recipe,data):
    if hashlib.sha256(data).hexdigest()!=recipe['parent_sha256']:
        raise ValueError('Unexpected parent bytes for '+recipe['parent'])
    start=baseline(normalized(data),recipe)
    if recipe['order']=='sorted':start.sort()
    result=[]
    for op in recipe['operations']:
        if 'copy' in op:
            i,n=op['copy'];result.extend(start[i:i+n])
        elif 'append_col' in op:
            i,tails=op['append_col']
            result.extend(start[i+j]+bytes(tail) for j,tail in enumerate(tails))
        else:result.extend(op['insert'])
    text=''.join(' '.join(map(str,r))+'\n' for r in result).encode()
    if hashlib.sha256(text).hexdigest()!=recipe['sha256']:raise ValueError('Output digest mismatch')
    return text

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('recipe','parent','output'):p.add_argument(key,type=Path)
    a=p.parse_args();a.output.write_bytes(regenerate(json.loads(gzip.decompress(a.recipe.read_bytes())),a.parent.read_bytes()))
