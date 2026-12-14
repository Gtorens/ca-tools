"""Power CZ (Reed-Solomon family, powercz-1) over table ingredients with narrow rows and +p columns.
Candidates for every t=3..6, v=2..25: q prime power, e, M=(e-1)T+1 rows, up to 2 narrow rows (points inf, 0)
of widths w1,w2 (<= q), p extra columns. Ingredients: VERIFIED non-TJ table arrays of exactly the width
(strength >= t), or (if the quilting check is small) a column cut of a wider one, as a file.
Prints the Pareto front of each (t,v) that is below the frame at k and not above derived.csv at k'>=k."""
import sys, csv, math, collections, itertools, os, bisect, json
sys.path.insert(0, '.')
from frame import Frame
ROOT = os.environ.get('CA_TOOLS', '../ca-tools')
BAD = ('TJ2level_CAs', 'CAEX_CAs', 'TJcat')
def is_pp(n):
    if n < 2: return False
    for p in range(2, n + 1):
        if n % p == 0:
            while n % p == 0: n //= p
            return n == 1
def turan(t, v):
    a = [t // v + (1 if i < t % v else 0) for i in range(v)]
    return math.comb(t, 2) - sum(math.comb(x, 2) for x in a)
man = list(csv.DictReader(open(ROOT + '/table/MANIFEST.csv')))
tier = collections.defaultdict(set)
for r in csv.DictReader(open(ROOT + '/table/ca_table.csv')):
    if r['array_sha256']: tier[r['array_sha256']].add(r['tier'])
arrs = collections.defaultdict(list)   # (v) -> list
for m in man:
    if any(b in m['source_detail'] for b in BAD): continue
    if m['status'] == 'screened': continue
    if 'VERIFIED' not in tier[m['sha256']]: continue
    arrs[int(m['v'])].append((int(m['t']), int(m['k']), int(m['N']), m['file'], m['sha256']))
def ing(t, v, w):
    """cheapest ingredient of exactly width w: ('table', N, file) or ('cut', N, file)"""
    best = None
    for (tt, kk, NN, f, sh) in arrs[v]:
        if tt < t: continue
        if kk == w:
            c = (NN, 0, 'table', f, sh)
        elif kk > w and math.comb(w, t) * NN * t <= 3 * 10 ** 8:
            c = (NN, 1, 'cut', f, sh)
        else:
            continue
        if best is None or c < best: best = c
    return best
F = Frame()
der = collections.defaultdict(list)
for r in csv.DictReader(open(ROOT + '/table/derived.csv')):
    der[(int(r['t']), int(r['v']))].append((int(r['k']), int(r['N'])))
def dermin(t, v, k):
    return min((N for kk, N in der[(t, v)] if kk >= k), default=None)
out = []
TS = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else [3, 4, 5, 6]
for t in TS:
    for v in range(2, 26):
        if (t, v) not in F.st: continue
        T = turan(t, v); kmax = F.maxk(t, v)
        cache = {}
        def I(w):
            if w not in cache: cache[w] = ing(t, v, w)
            return cache[w]
        cands = {}
        for q in range(t, 400):
            if not is_pp(q): continue
            for e in (2, 3, 4):
                M = (e - 1) * T + 1
                if M > q + 1: break
                if q ** (e - 1) * t > kmax * 2 and e > 2: pass
                for p in range(0, 4):
                    full = I(q + p)
                    if not full: continue
                    # narrow widths: n=0,1,2
                    ws = [w for w in range(max(t - p, 1), q) if I(w + p)]
                    opts = [()] + [(w,) for w in ws] + [(w1, w2) for i, w1 in enumerate(ws) for w2 in ws[i:]]
                    for nw in opts:
                        if len(nw) > M: continue
                        kr = q ** e
                        for w in nw: kr = kr // q * w
                        k = kr + p
                        if k <= q + p or k > kmax: continue
                        N = (M - len(nw)) * full[0] + sum(I(w + p)[0] for w in nw)
                        if k not in cands or N < cands[k][0]:
                            cands[k] = (N, q, e, M, p, nw)
        front = []; bestN = None
        for k in sorted(cands, reverse=True):
            if bestN is None or cands[k][0] < bestN:
                bestN = cands[k][0]; front.append((k,) + cands[k])
        for k, N, q, e, M, p, nw in front:
            cur, f = F.best(t, v, k)
            if cur is None or N >= cur: continue
            dm = dermin(t, v, k)
            ok = dm is None or N <= dm
            out.append(dict(t=t, v=v, k=k, N=N, cur=cur, der=dm, ok=ok, q=q, e=e, M=M, p=p, nw=list(nw),
                            full=I(q + p)[2:4], narrow=[I(w + p)[2:4] for w in nw]))
for o in out:
    print(o['t'], o['v'], o['k'], o['N'], 'table', o['cur'], 'der', o['der'], 'OK' if o['ok'] else 'above-der', 'q=%d e=%d M=%d p=%d nw=%s' % (o['q'], o['e'], o['M'], o['p'], o['nw']), o['full'][0])
json.dump(out, open('pcz_front.json', 'w'))
print('total', len(out), 'ok', sum(o['ok'] for o in out))
