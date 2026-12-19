"""Strength-2 products with constant rows (Colbourn and Torres-Jimenez 2013, Corollary 4.3; certificate kind
product-ctj-1 of ca-tools) over the arrays stored in the table.

A state is an array CA(N; 2, k, v) with a known list `disj` of pairwise disjoint rows (rows that differ in every
column). Product of X (first) and Y (second), removing the first a rows of X.disj and the first b of Y.disj,
a + b <= v:  k = X.k * Y.k,  N = X.N + Y.N - a - b, rows = rows of X not removed, then rows of Y not removed.
The rows of X.disj that stay are still pairwise disjoint in the product, and so are those of Y.disj.
"""
import sys, json, math, csv, collections, os, subprocess, pickle
sys.path.insert(0, '.')
from frame import Frame

ROOT = os.environ.get('CA_TOOLS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
KMAX = 100000
BAD = ('TJ2level_CAs', 'CAEX_CAs', 'TJcat')


def load_ingredients(path='t2_ingredients2.json'):
    ings = json.load(open(path))
    man = {r['sha256']: r for r in csv.DictReader(open(ROOT + '/table/MANIFEST.csv'))}
    tiers = collections.defaultdict(set)
    credit = {}
    for r in csv.DictReader(open(ROOT + '/table/ca_table.csv')):
        if r['array_sha256']:
            tiers[r['array_sha256']].add(r['tier'])
            if r['tier'] == 'VERIFIED':
                credit[r['array_sha256']] = r
    out = collections.defaultdict(list)
    for g in ings:
        m = man[g['sha']]
        if any(b in m['source_detail'] for b in BAD):
            continue
        if m['status'] == 'screened':
            continue
        ver = 'VERIFIED' in tiers[g['sha']]
        small = math.comb(g['k'], 2) * g['N'] <= 3 * 10 ** 8
        if not ver:
            continue        # keep to arrays the certificate can name by their table hash
        for d, S in g['S'].items():
            d = int(d)
            out[g['v']].append(dict(k=g['k'] - d, N=g['N'], disj=list(S), leaf=g, cut=(g['k'] - d if d else None),
                                    depth=0, row=credit.get(g['sha'])))
    return out


def s_of(x):
    return len(x['disj'])


def pareto(states):
    states = sorted(states, key=lambda x: (-x['k'], x['N'], -s_of(x), x['depth']))
    keep = []
    for x in states:
        if not any(y['k'] >= x['k'] and y['N'] <= x['N'] and s_of(y) >= s_of(x) for y in keep):
            keep.append(x)
    return keep


def product(X, Y, a, b, ky=None):
    """state of the product; ky cuts Y to its first ky columns"""
    kyy = ky or Y['k']
    S = X['disj'][:a]
    T = Y['disj'][:b]
    Sset, Tset = set(S), set(T)
    restX = [r - sum(1 for s in S if s < r) for r in X['disj'][a:]]
    restY = [(X['N'] - a) + r - sum(1 for s in T if s < r) for r in Y['disj'][b:]]
    disj = restX if len(restX) >= len(restY) else restY
    return dict(k=X['k'] * kyy, N=X['N'] + Y['N'] - a - b, disj=disj, prod=(X, Y, S, T, ky),
                depth=1 + max(X['depth'], Y['depth']))


def closure(v, base, rounds=4, maxdepth=4):
    P = pareto(base)
    for rd in range(rounds):
        new = []
        for X in P:
            for Y in P:
                k = X['k'] * Y['k']
                ky = None
                if k > KMAX:
                    ky = KMAX // X['k']
                    if ky < 2:
                        continue
                if 1 + max(X['depth'], Y['depth']) > maxdepth:
                    continue
                j = min(v, s_of(X) + s_of(Y))
                for a in {min(j, s_of(X)), j - min(j, s_of(Y))}:
                    new.append(product(X, Y, a, j - a, ky))
        P2 = pareto(P + new)
        if len(P2) == len(P) and all(a is b for a, b in zip(P2, P)):
            break
        P = P2
    return P


def describe(x):
    if 'leaf' in x:
        g = x['leaf']
        return 'CA(%d;2,%d,%d)%s[s=%d]' % (g['N'], g['k'], g['v'], ('|%d' % x['cut'] if x['cut'] else ''), s_of(x))
    X, Y, S, T, ky = x['prod']
    return '(%s x %s%s -%d-%d)' % (describe(X), describe(Y), ('|%d' % ky if ky else ''), len(S), len(T))


def leaves(x, acc=None):
    acc = acc if acc is not None else {}
    if 'leaf' in x:
        acc[x['leaf']['sha']] = x
    else:
        leaves(x['prod'][0], acc)
        leaves(x['prod'][1], acc)
    return acc


def cert_node(x, cut=None):
    """the certificate's description of an ingredient"""
    if 'leaf' in x:
        d = {"table": x['leaf']['sha']}
        c = cut or x['cut']
        if cut and x['cut']:
            c = min(cut, x['cut'])
        if c and c != x['leaf']['k']:
            d["columns"] = c
        return d
    X, Y, S, T, ky = x['prod']
    d = {"product": {"first": cert_node(X), "second": cert_node(Y, ky), "constant": [list(S), list(T)]},
         "N": x['N'], "k": x['k']}
    if cut and cut != x['k']:
        d["columns"] = cut
    return d


def cert_top(x, v):
    X, Y, S, T, ky = x['prod']
    return {"format": "construction-cert-1", "construction": "product-ctj-1", "t": 2, "v": v,
            "first": cert_node(X), "second": cert_node(Y, ky), "constant": [list(S), list(T)],
            "expected": {"N": x['N'], "k": x['k'], "array_sha256": "0" * 64}}


def run_cert(path):
    r = subprocess.run(['python3', ROOT + '/tools/construction_cert.py', path], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def find_wins(F, v, P):
    wins = []
    for x in P:
        if 'prod' not in x:
            continue
        cur, f = F.best(2, v, x['k'])
        if cur is None or x['N'] < cur:
            wins.append((x['k'], x['N'], cur, x))
    wins.sort(key=lambda w: (-w[0], w[1]))
    front = []
    bestN = None
    for w in wins:
        if bestN is None or w[1] < bestN:
            front.append(w)
            bestN = w[1]
    return front


if __name__ == '__main__':
    F = Frame()
    ING = load_ingredients()
    results = {}
    tin = tout = 0
    for v in sorted(ING):
        P = closure(v, ING[v])
        front = find_wins(F, v, P)
        results[v] = front
        ins = [w for w in front if w[2] is not None]
        tin += len(ins)
        tout += len(front) - len(ins)
        print('v=%d: %d leaves, %d states, in=%d out=%d (maxk %d)' % (v, len(ING[v]), len(P), len(ins), len(front) - len(ins), F.maxk(2, v)))
        for k, N, cur, x in front:
            if cur is not None or '-v' in sys.argv:
                print('   k=%d N=%d table=%s  %s' % (k, N, cur, describe(x)))
    print('total in', tin, 'out', tout)
    pickle.dump(results, open('t2_wins2.pkl', 'wb'))
