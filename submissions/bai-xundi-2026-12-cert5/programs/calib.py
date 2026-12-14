import gzip, os, numpy as np, subprocess, hashlib
import os as _os
ROOT=_os.environ.get('CA_TOOLS','../ca-tools')
def load_array(path):
    """returns int array with -1 for don't care, 0-based"""
    op=gzip.open if path.endswith('.gz') else open
    rows=[]
    with op(path,'rt') as f:
        for line in f:
            line=line.strip()
            if not line: continue
            toks=line.replace(',',' ').split()
            rows.append([-1 if x in('NA','-','*','x','-1') else int(x) for x in toks])
    A=np.array(rows,dtype=np.int32)
    return A
def find_file(ref):
    p=os.path.join(ROOT,ref)
    if os.path.exists(p): return p
    if os.path.exists(p+'.gz'): return p+'.gz'
    return None
def save_array(A,path):
    with open(path,'w') as f:
        for r in A:
            f.write(' '.join('NA' if x<0 else str(int(x)) for x in r)+'\n')
def sha(path):
    return hashlib.sha256(open(path,'rb').read()).hexdigest()
def verify(path,t,v,threads=4,timeout=3600):
    r=subprocess.run(['ca_verify',path,str(t),str(v),str(threads)],capture_output=True,text=True,timeout=timeout)
    return r.returncode, r.stdout.strip().splitlines()[-3:]
