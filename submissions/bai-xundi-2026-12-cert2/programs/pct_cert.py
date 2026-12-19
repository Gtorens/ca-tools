"""Power CT certificates (Colbourn and Zhou 2012, Theorem 2.1 with the Reed-Solomon hash family; certificate kind
powercz-1 of ca-tools).

k = q^e + p columns: the q^e polynomials of degree < e over GF(q) and p further columns that take a symbol of
their own (q, q+1, ...) in every row.  M = (e-1) * tau_max + 1 rows, one block per row.  Every block is the
ingredient CA(N0; t, q+p, v), with rows that were made constant removed where the species count allows it.

usage: pct_cert.py t v q e p INGREDIENT_FILE [kcut]   (certificates and ingredient files go to certs_pct/)
With PCT_FORCE_FILE=1 an ingredient above the size limit of the quick exhaustive check is still written as a file.
"""
import sys, os, json, math, hashlib, itertools, re, subprocess, csv
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calib import load_array
from t2_ingredients2 import graphs, max_clique

ROOT = os.environ.get('CA_TOOLS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
OUT = 'certs_pct'
os.makedirs(OUT, exist_ok=True)


def turan(t, v):
    a = [t // v + (1 if i < t % v else 0) for i in range(v)]
    return math.comb(t, 2) - sum(math.comb(x, 2) for x in a)


def prime_power(q):
    for p in range(2, q + 1):
        if q % p == 0:
            m = 0
            while q % p == 0:
                q //= p
                m += 1
            assert q == 1
            return p, m


def field(q):
    """(p, m, modulus, mul) of GF(q); elements are 0..q-1, base-p digits least significant first"""
    p, m = prime_power(q)
    if m == 1:
        return p, m, None, lambda a, b: a * b % p
    def digits(x):
        return [(x // p ** i) % p for i in range(m)]
    def pmulmod(a, b, mod):
        r = [0] * (2 * m - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                r[i + j] = (r[i + j] + x * y) % p
        for i in range(2 * m - 2, m - 1, -1):
            c = r[i]
            if c:
                for j in range(m + 1):
                    r[i - m + j] = (r[i - m + j] - c * mod[j]) % p
        return r[:m]
    for low in itertools.product(range(p), repeat=m):
        mod = list(low) + [1]
        if mod[0] == 0:
            continue
        # irreducible iff no zero divisors
        tab = [[sum(d * p ** i for i, d in enumerate(pmulmod(digits(a), digits(b), mod))) for b in range(q)]
               for a in range(q)]
        if all(tab[a][b] != 0 for a in range(1, q) for b in range(1, q)):
            return p, m, mod, lambda a, b, tab=tab: tab[a][b]
    raise ValueError


def add_fn(q):
    p, m = prime_power(q)
    if m == 1:
        return lambda a, b: (a + b) % p
    def add(a, b):
        r = 0
        for i in range(m):
            r += ((a // p ** i + b // p ** i) % p) * p ** i
        return r
    return add


def family_rows(q, e, npoints):
    """values of the q^e polynomials at the points 0..npoints-1 (point q means 'inf'), columns in lexicographic
    order of (c_0, ..., c_{e-1})"""
    p, m, mod, mul = field(q)
    add = add_fn(q)
    cols = list(itertools.product(range(q), repeat=e))
    rows = []
    for x in range(npoints):
        if x == q:
            rows.append([c[e - 1] for c in cols])
            continue
        pw = [1]
        for i in range(1, e):
            pw.append(mul(pw[-1], x))
        row = []
        for c in cols:
            s = 0
            for i in range(e):
                s = add(s, mul(c[i], pw[i]))
            row.append(s)
        rows.append(row)
    return rows, (p, m, mod)


def disjoint_rows(A, v):
    E = graphs(A, (0,))
    return sorted(max_clique(A.shape[0], E[0], v, tmax=20.0))


def relabel(A, rows, syms, v):
    """exchange symbols in every column so that rows[i] reads syms[i]; other symbols keep their order"""
    B = A.copy()
    N, k = A.shape
    for c in range(k):
        src = [int(A[r, c]) for r in rows]
        perm = {s: d for s, d in zip(src, syms)}
        rest_s = [s for s in range(v) if s not in perm]
        rest_d = [d for d in range(v) if d not in syms]
        perm.update(zip(rest_s, rest_d))
        lut = np.array([perm[s] for s in range(v)])
        B[:, c] = lut[A[:, c]]
    return B


def write_ing(name, A):
    path = os.path.join(OUT, name)
    txt = ''.join(' '.join(map(str, r)) + '\n' for r in A.tolist())
    open(path, 'w').write(txt)
    return hashlib.sha256(txt.encode()).hexdigest()


def species_all(t, v):
    out = []
    def rec(i, left, cur):
        if i == v - 1:
            out.append(cur + [left]); return
        for c in range(left, -1, -1):
            rec(i + 1, left - c, cur + [c])
    rec(0, t, [])
    return out


def build(t, v, q, e, p, ing_file, kcut=None, table_sha=None, tag=''):
    T = turan(t, v)
    M = (e - 1) * T + 1
    assert M <= q + 1, 'not enough evaluation points'
    A = load_array(ing_file)
    N0, w0 = A.shape
    assert w0 >= q + p
    A = A[:, :q + p].copy()
    small = math.comb(q + p, t) * N0 * t <= 3 * 10 ** 8 or os.environ.get('PCT_FORCE_FILE')
    k = q ** e + p
    ingredients = {}
    assign = []
    if small:
        S = disjoint_rows(A, v)
        s = len(S)
        if v == 2:
            if s >= 2:
                S = S[:2]
                B = relabel(A, S, [0, 1], v)
                B = np.delete(B, S, axis=0)
                ingredients['mid'] = dict(file='Q_%s_mid.txt' % tag, sha256=write_ing('Q_%s_mid.txt' % tag, B), covers={"weights": [1, t - 1]})
                full = relabel(A, S, [0, 1], v)
                ingredients['full'] = dict(file='Q_%s_full.txt' % tag, sha256=write_ing('Q_%s_full.txt' % tag, full), covers={"weights": [0, t]})
                assign = ['full'] + ['mid'] * (M - 1)
            else:
                r = S[0]
                B0 = np.delete(relabel(A, [r], [0], v), [r], axis=0)
                B1 = 1 - B0
                ingredients['no0'] = dict(file='Q_%s_no0.txt' % tag, sha256=write_ing('Q_%s_no0.txt' % tag, B0), covers={"weights": [1, t]})
                ingredients['no1'] = dict(file='Q_%s_no1.txt' % tag, sha256=write_ing('Q_%s_no1.txt' % tag, B1), covers={"weights": [0, t - 1]})
                assign = ['no0' if i % 2 == 0 else 'no1' for i in range(M)]
        else:
            allsp = species_all(t, v)
            s2 = min(s, v // 2)
            if (M - 1) * s >= M * s2:
                B = np.delete(relabel(A, S, list(range(s)), v), S, axis=0)
                cov = [sp for sp in allsp if not (max(sp) == t and sp.index(t) < s)]
                ingredients['cut'] = dict(file='Q_%s_cut.txt' % tag, sha256=write_ing('Q_%s_cut.txt' % tag, B), covers={"species": cov})
                if table_sha:
                    ingredients['full'] = dict(table=table_sha, covers={"all": True})
                else:
                    ingredients['full'] = dict(file='Q_%s_full.txt' % tag, sha256=write_ing('Q_%s_full.txt' % tag, A), covers={"all": True})
                assign = ['full'] + ['cut'] * (M - 1)
            else:
                S2 = S[:s2]
                for j, name in enumerate(('cutA', 'cutB')):
                    syms = list(range(j * s2, (j + 1) * s2))
                    B = np.delete(relabel(A, S2, syms, v), S2, axis=0)
                    cov = [sp for sp in allsp if not (max(sp) == t and sp.index(t) in syms)]
                    ingredients[name] = dict(file='Q_%s_%s.txt' % (tag, name), sha256=write_ing('Q_%s_%s.txt' % (tag, name), B), covers={"species": cov})
                assign = ['cutA' if i % 2 == 0 else 'cutB' for i in range(M)]
    else:
        assert table_sha, 'a large ingredient must be a table array'
        assert w0 == q + p, 'a table ingredient is used with all its columns'
        ingredients['full'] = dict(table=table_sha, covers={"all": True})
        assign = ['full'] * M
    cert = {"format": "construction-cert-1", "construction": "powercz-1", "t": t, "v": v, "e": e}
    if p == 0:
        pp, m, mod = None, None, None
        pp, m, mod, _ = field(q)
        f = {"q": q, "p": pp, "m": m}
        if m > 1:
            f["modulus"] = mod
        cert["field"] = f
        fam = {"type": "reed-solomon", "rows": [{"point": (i if i < q else "inf"), "forbidden": [], "ingredient": assign[i]} for i in range(M)]}
        if kcut and kcut < k:
            fam["column_limit"] = kcut
            k = kcut
        cert["family"] = fam
    else:
        rows, _ = family_rows(q, e, M)
        fam = {"type": "explicit", "rows": [{"width": q + p, "values": rows[i] + list(range(q, q + p)), "ingredient": assign[i]} for i in range(M)]}
        cert["family"] = fam
    cert["ingredients"] = ingredients
    return cert, k, M


def rows_of(cert, table_N):
    n = 0
    for r in cert["family"]["rows"]:
        ing = cert["ingredients"][r["ingredient"]]
        if "table" in ing:
            n += table_N
        else:
            n += sum(1 for _ in open(os.path.join(OUT, ing["file"])))
    return n


def run(t, v, q, e, p, ing_file, kcut=None):
    man = {m['file']: m for m in csv.DictReader(open(ROOT + '/table/MANIFEST.csv'))}
    base = os.path.basename(ing_file)
    m = man.get(base) or man.get(base.replace('.gz', ''))
    ver = False
    if m:
        ver = any(r['array_sha256'] == m['sha256'] and r['tier'] == 'VERIFIED' for r in csv.DictReader(open(ROOT + '/table/ca_table.csv')))
    tag = '%d_%d_%d_%d_%d' % (t, v, q, e, p)
    cert, k, M = build(t, v, q, e, p, ing_file, kcut, table_sha=(m['sha256'] if ver else None), tag=tag)
    N = rows_of(cert, int(m['N']) if m else 0)
    cert["expected"] = {"N": N, "k": k, "array_sha256": "0" * 64}
    name = 'CA_%d_%d_%d_%d.cert.json' % (N, t, k, v)
    path = os.path.join(OUT, name)
    json.dump(cert, open(path, 'w'), separators=(',', ':'))
    r = subprocess.run(['python3', ROOT + '/tools/construction_cert.py', path], capture_output=True, text=True)
    out = r.stdout + r.stderr
    fails = [l for l in out.splitlines() if l.startswith('FAIL')]
    mm = re.search(r'^N = (\d+)\s+k = (\d+).*sha256 = ([0-9a-f]{64})', out, re.M)
    status = 'REJECTED'
    if mm and len(fails) == 1 and fails[0].startswith('FAIL [sha256]'):
        cert["expected"]["array_sha256"] = mm.group(3)
        json.dump(cert, open(path, 'w'), separators=(',', ':'))
        r = subprocess.run(['python3', ROOT + '/tools/construction_cert.py', path], capture_output=True, text=True)
        out = r.stdout + r.stderr
        if r.returncode == 0 and 'CERTIFICATE VALID' in out:
            status = 'VALID'
    print(name, status, 'M=%d' % M, os.path.getsize(path), flush=True)
    if status != 'VALID':
        print(out[-3000:], flush=True)
    return name, status, N, k


if __name__ == '__main__':
    a = sys.argv[1:]
    run(int(a[0]), int(a[1]), int(a[2]), int(a[3]), int(a[4]), a[5], int(a[6]) if len(a) > 6 else None)
