"""Power CT scan (Colbourn-Zhou 2012 Thm 2.1 with the Reed-Solomon hash family): N = M (N_ing - 1), k = q^e (+p)."""
import sys, csv, math, collections, os
sys.path.insert(0,'.')
from frame import Frame
ROOT = os.environ.get('CA_TOOLS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
BAD=('TJ2level_CAs','CAEX_CAs','TJcat')
def is_pp(n):
    if n<2: return False
    for p in range(2,n+1):
        if n%p==0:
            while n%p==0: n//=p
            return n==1
    return False
def turan(t,v):
    # max number of unequal pairs among t positions with v symbols
    a=[t//v+(1 if i<t%v else 0) for i in range(v)]
    return math.comb(t,2)-sum(math.comb(x,2) for x in a)
def load_manifest():
    man=list(csv.DictReader(open(ROOT+'/table/MANIFEST.csv')))
    rows=list(csv.DictReader(open(ROOT+'/table/ca_table.csv')))
    tier=collections.defaultdict(set)
    for r in rows:
        if r['array_sha256']: tier[r['array_sha256']].add(r['tier'])
    out=collections.defaultdict(list)
    for m in man:
        if any(b in m['source_detail'] for b in BAD): continue
        if m['status'] in ('screened',): continue
        out[int(m['v'])].append(dict(t=int(m['t']),k=int(m['k']),N=int(m['N']),file=m['file'],sha=m['sha256'],ver='VERIFIED' in tier[m['sha256']],src=m['source_id'],detail=m['source_detail']))
    return out
def best_ing(M,t,v,w):
    c=[x for x in M[v] if x['t']>=t and x['k']>=w]
    return min(c,key=lambda x:(x['N'],x['k'])) if c else None
if __name__=='__main__':
    F=Frame(); M=load_manifest()
    der=collections.defaultdict(list)
    for r in csv.DictReader(open(ROOT+'/table/derived.csv')):
        der[(int(r['t']),int(r['v']))].append((int(r['k']),int(r['N']),r['law']))
    wins=[]
    for t in range(3,7):
      for v in range(2,26):
        if (t,v) not in F.st: continue
        T=turan(t,v); maxk=F.maxk(t,v)
        cands={}
        for q in range(max(t,2),318):
            if not is_pp(q): continue
            for e in range(2,8):
                Mrows=(e-1)*T+1
                if Mrows>q+1: break
                for p in (0,1,2,3):
                    ing=best_ing(M,t,v,q+p)
                    if not ing: continue
                    k=q**e+p
                    if k>100000:
                        if p: continue
                        k=100000
                    small=math.comb(q+p,t)*ing['N']*t<=3*10**8
                    N=Mrows*(ing['N']-1) if small else (Mrows*ing['N'] if ing['ver'] else None)
                    if N is None: continue
                    if k not in cands or N<cands[k][0]: cands[k]=(N,q,e,p,Mrows,ing,small)
        # pareto
        front=[]; bestN=None
        for k in sorted(cands,reverse=True):
            if bestN is None or cands[k][0]<bestN:
                bestN=cands[k][0]; front.append((k,)+cands[k])
        for k,N,q,e,p,Mrows,ing,small in front:
            cur,f=F.best(t,v,k)
            if cur is not None and N<cur:
                wins.append((t,v,k,N,cur,'in',q,e,p,Mrows,ing['file'],small))
            elif cur is None:
                # compare with derived ladder at k'>=k
                dl=[x for x in der[(t,v)] if x[0]>=k]
                floor=min((x[1] for x in dl),default=None)
                flag='out' if (floor is None or N<=floor) else 'out-above-rule(%d)'%floor
                wins.append((t,v,k,N,None,flag,q,e,p,Mrows,ing['file'],small))
    for w in wins: print(w)
    print(len(wins), sum(1 for w in wins if w[5]=='in'), sum(1 for w in wins if w[5]=='out'))
