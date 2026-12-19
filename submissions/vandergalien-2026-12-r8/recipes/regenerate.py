"""Expand stored generator columns and literal patch rows, independent of search."""
import sys,itertools,gzip,json,hashlib
from pathlib import Path
def field(q):
    def op(a,b):
        if q in (4,8,16):
            u,z=a,0
            for j in range(q.bit_length()-1):
                if b&(1<<j):z^=u
                u*=2
                if u>=q:u^=q+3
            return a^b,z
        if q==25:
            a1,a0=divmod(a,5);b1,b0=divmod(b,5)
            return (a0+b0)%5+5*((a1+b1)%5),(a0*b0-2*a1*b1)%5+5*((a1*b0+a0*b1)%5)
        if q==9:
            a1,a0=divmod(a,3);b1,b0=divmod(b,3)
            return (a0+b0)%3+3*((a1+b1)%3),(a0*b0+a1*b1)%3+3*((a1*b0+a0*b1-a1*b1)%3)
        assert q in (2,3,5,7,11,13,17,19,23)
        return (a+b)%q,a*b%q
    return tuple([[op(i,j)[z] for j in range(q)]for i in range(q)] for z in (0,1))
def text(rows):
    return b''.join(b' '.join(str(int(x)).encode() for x in row)+b'\n' for row in rows)
def expand(r,natural=False):
    q,t,k=r['v'],r['t'],r['k'];add,mul=field(q);rows={}
    for i,M in enumerate(r['matrices']):
        assert len(M)==k and all(len(v)==t and all(0<=x<q for x in v) for v in M)
        basis=list(zip(*M))
        block=[bytes(k)]
        for a in basis:
            nxt=[]
            for c in range(q):
                b=bytes(mul[c][x] for x in a)
                nxt.extend(bytes(add[x][y] for x,y in zip(p,b)) for p in block)
            block=nxt
        if 'maps' in r:
            maps=r['maps'][i]
            block=[bytes(m[x]for m,x in zip(maps,row)) for row in block]
        rows.update(dict.fromkeys(block))
    return list(rows) if natural else sorted(rows)
def orbits(r,natural=False,representatives=False):
    # Coefficient representatives have first nonzero coordinate one.
    q,t,k,v=r['q'],r['t'],r.get('original_width',r['k']),r['v'];g=r['generator']
    add,mul=field(q);log={};x=1
    for i in range(v):log[x]=i;x=mul[x][g]
    def dot(a,b):
        z=0
        for i,j in zip(a,b):z=add[z][mul[i][j]]
        return z
    assert q==v+1 and len(log)==v
    reps=[];i=0
    for M in r['matrices']:
        assert len(M)==k and all(len(u)==t for u in M)
        for a in itertools.product(range(q),repeat=t):
            u=a[::-1]
            if next((x for x in u if x),0)!=1:continue
            x=iter(r['free'][i]);i+=1
            vals=[dot(col,u) for col in M]
            row=bytes(log[z] if z else ord(next(x))-65 for z in vals)
            assert next(x,None) is None
            reps.append(row)
    assert i==len(r['free']) and i*v==r['base']
    reps.extend(bytes(ord(z)-65 for z in R)for R in r['extra'])
    assert all(len(R)==k and max(R)<v for R in reps)
    if 'selected_columns'in r:
        from operator import itemgetter
        take=itemgetter(*r['selected_columns'])
        reps=[bytes(take(p))for p in reps]
    if representatives:return reps
    tables=[bytes((i+h)%v for i in range(256)) for h in range(v)]
    rows=dict.fromkeys(row.translate(table) for row in reps for table in tables)
    return list(rows) if natural else sorted(rows)
def recover(r):
    if r.get('type')=='multiplicative':result=orbits(r)
    else:
        base=expand(r);assert len(base)==r['base']
        result=base+[bytes(p) for p in r['patch']]
    assert len(set(result))==len(result)==r['N']
    data=text(result)
    assert hashlib.sha256(data).hexdigest()==r['sha256']
    return data

if __name__=='__main__':
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path('replay')
    out.mkdir(exist_ok=True,parents=True)
    for p in sorted(Path(__file__).parent.glob('CA_*.json')):
        a=recover(json.loads(p.read_text()))
        f=out/(p.stem+'.txt')
        if f.exists() and f.read_bytes()!=a:raise ValueError(str(f))
        if not f.exists():f.write_bytes(a)
        print(f.name,hashlib.sha256(a).hexdigest())
