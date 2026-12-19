"""plan6.py - which Power CZ mixes (t = 6, v = 2, e = 3) with narrow rows or further columns are worth a certificate.

For every q of QS (environment variable, default 17,19,23; only the q with blocks on q columns in DIR) and every
choice of at most three narrow widths, and for q^3 + p columns (p = 1..4, with the blocks on q + p columns), the
cheapest mix of the blocks in DIR is computed (cz_mix.best_mix).  A mix is kept when no other one has at least as
many columns and fewer rows, it is below the frame of the table at its k, and k is at most the widest row of the
table.  Prints the cz_mix.py command lines.

usage: python3 plan6.py DIR
"""
import sys, os, itertools
sys.path.insert(0, '.')
import cz_mix
from frame import Frame

D = sys.argv[1]
T, E = 6, 3


def nrows(f):
    return sum(1 for l in open(os.path.join(D, f)) if l.strip())


# blocks by number of columns: name -> (file, lo, hi)
BL = {}
for f in sorted(os.listdir(D)):
    if not f.endswith('.txt'):
        continue
    base = f[:-4]
    kind, w = base.rsplit('_', 1)
    w = int(w)
    rng = {'F1': (1, 6), 'F0': (0, 5), 'S13': (1, 3), 'S123': (1, 3), 'S35': (3, 5), 'S345': (3, 5), 'S24': (2, 4),
           'S14': (1, 4), 'S25': (2, 5), 'S15': (1, 5)}[kind]
    BL.setdefault(w, {})[kind + '_' + str(w)] = (f, rng[0], rng[1])

res = []
MEMO = {}
QS = [int(x) for x in os.environ.get('QS', '17,19,23').split(',')]
for q in QS:
    if q not in BL:
        continue
    wide = [(n, set(range(lo, hi + 1)), nrows(f)) for n, (f, lo, hi) in BL[q].items()]
    ws = sorted(w for w in BL if w < q)
    for n in range(0, E + 1):
        for widths in itertools.combinations_with_replacement(ws, n):
            best = None
            for choice in itertools.product(*[[(nm, set(range(lo, hi + 1)), nrows(f)) for nm, (f, lo, hi) in BL[w].items()] for w in widths]):
                have = [sum(1 for kd in choice if x in kd[1]) for x in range(T + 1)]
                key = (q, n, tuple(have))
                if key not in MEMO:
                    MEMO[key] = cz_mix.best_mix(T, E, q + 1 - n, wide, have, 0)[0]
                n1 = MEMO[key]
                if n1 is not None:
                    n1 += sum(kd[2] for kd in choice)
                if n1 is not None and (best is None or n1 < best):
                    best = n1
            k = q ** (E - n)
            for w in widths:
                k *= w
            res.append((k, best, q, widths))
for q in QS:
    for p in range(1, 5):
        if q + p not in BL:
            continue
        wide = [(n, set(range(lo, hi + 1)), nrows(f)) for n, (f, lo, hi) in BL[q + p].items()]
        n1 = cz_mix.best_mix(T, E, q + 1, wide, None, 0)[0]
        if n1 is not None:
            res.append((q ** E + p, n1, q, ('+%d' % p,)))
res = [r for r in res if r[1] is not None]
MAXK = Frame().maxk(6, 2)
res = [r for r in res if r[0] <= MAXK]
print('# table max k', MAXK)
res.sort(key=lambda x: (-x[0], x[1]))
F = Frame()
front, bestN = [], None
for k, N, q, widths in res:
    if bestN is None or N < bestN:
        bestN = N
        cur, _ = F.best(6, 2, k)
        if cur is None or N < cur:
            front.append((k, N, q, widths, cur))
for k, N, q, widths, cur in sorted(front):
    if widths and str(widths[0]).startswith('+'):
        p = int(widths[0][1:])
        args = ' '.join('%s=%s:%d-%d' % (n, f, lo, hi) for n, (f, lo, hi) in BL[q + p].items())
        print('# k=%d N=%d table=%s q=%d extra=%d' % (k, N, cur, q, p))
        print('python3 cz_mix.py 6 %d 3 %s --extra=%d %s' % (q, D, p, args))
        continue
    args = ' '.join('%s=%s:%d-%d%s' % (n, f, lo, hi, '' if w == q else '@%d' % w) for w in sorted(BL) if w == q or w in widths for n, (f, lo, hi) in BL[w].items())
    print('# k=%d N=%d table=%s q=%d widths=%s' % (k, N, cur, q, ','.join(map(str, widths)) or '-'))
    print('python3 cz_mix.py 6 %d 3 %s %s%s' % (q, D, ('--widths=%s ' % ','.join(map(str, widths))) if widths else '', args))
