"""Reconstruct the array from field slopes, translation orbits and explicit edits.
All arithmetic uses Python's standard library."""
import argparse
import hashlib
import json
from pathlib import Path

def multiply(a,b):
    out=0
    while b:
        if b&1:
            out^=a
        a<<=1
        if a&32:
            a^=0b100101
        b>>=1
    return out

def inverse(x):
    return next((y for y in range(1,32) if multiply(x,y)==1),0)

def trace(x):
    total=x
    for _ in range(4):
        x=multiply(x,x)
        total^=x
    if total not in (0,1):
        raise ValueError("field trace outside the base field")
    return total

def orbit(seed):
    return {sum(((seed>>(x^shift))&1)<<x for x in range(32)) for shift in range(32)}

def field_seed(a):
    return sum(trace(multiply(a,inverse(x)))<<x for x in range(32))

def encode(rows):
    return ''.join(' '.join(f'{word:032b}'[::-1])+'\n' for word in sorted(rows)).encode('ascii')

def reconstruct(recipe):
    rows=set()
    for a in recipe['retained_slopes']:
        cur=orbit(field_seed(a))
        if not 1<=a<32 or len(cur)!=32 or cur&rows:
            raise ValueError('invalid field orbit')
        rows.update(cur)
    for item in recipe['translation_orbits']:
        w=int(item['representative'],16)
        cur=orbit(w)
        if min(cur)!=w or len(cur)!=item['length'] or rows&cur:
            raise ValueError('invalid additional orbit')
        rows.update(cur)
    miss={int(w,16) for w in recipe['remove_rows']}
    add={int(w,16) for w in recipe['add_rows']}
    if not miss<=rows or rows&add:
        raise ValueError('inconsistent row edits')
    rows=(rows-miss)|add
    result=encode(rows)
    if len(rows)!=recipe['num_rows'] or hashlib.sha256(result).hexdigest()!=recipe['sha256']:
        raise ValueError('reconstruction did not match the certificate')
    return result

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('output',type=Path)
    ap.add_argument('--recipe',type=Path,default=Path(__file__).with_name('recipe.json'))
    options=ap.parse_args()
    result=reconstruct(json.loads(options.recipe.read_text(encoding='utf-8')))
    options.output.write_bytes(result)
    print('Rebuilt',len(result)//64,'rows. SHA-256',hashlib.sha256(result).hexdigest())
