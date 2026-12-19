"""Reading an array file of table/arrays/ (plain or .gz)."""
import gzip, os, numpy as np
ROOT = os.environ.get('CA_TOOLS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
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
