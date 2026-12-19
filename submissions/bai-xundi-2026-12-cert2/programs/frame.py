"""The stair step of table/ca_frame.csv: best(t, v, k) is the smallest N of a line with at least k columns."""
import csv, collections, bisect, os
ROOT = os.environ.get('CA_TOOLS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
def load():
    frame=list(csv.DictReader(open(ROOT+'/table/ca_frame.csv')))
    st=collections.defaultdict(list)
    for f in frame:
        st[(int(f['t']),int(f['v']))].append((int(f['k']),int(f['N']),f))
    for key in st: st[key].sort(key=lambda x:x[0])
    return st
class Frame:
    def __init__(self):
        self.st=load()
        self.ks={key:[x[0] for x in v] for key,v in self.st.items()}
    def best(self,t,v,k):
        """smallest N with at least k columns; returns (N, rung dict) or (None,None)"""
        if k<=t:
            return v**t if k==t else None, None
        key=(t,v)
        if key not in self.st: return None,None
        i=bisect.bisect_left(self.ks[key],k)
        if i>=len(self.st[key]): return None,None
        # staircase may be non-monotone in frame? take min over all >=k
        m=min(self.st[key][i:],key=lambda x:x[1])
        return m[1],m[2]
    def maxk(self,t,v):
        return self.ks[(t,v)][-1] if (t,v) in self.ks else 0
