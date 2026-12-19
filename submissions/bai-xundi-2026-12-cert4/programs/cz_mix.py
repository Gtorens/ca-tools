"""Power CZ (Colbourn and Zhou 2012, Theorem 2.2 with Lemma 2.3) for binary arrays with blocks that cover
different sets of weights (certificate kind powercz-1 of ca-tools).

The hash family is the Reed-Solomon family of the q^e polynomials of degree < e over GF(q); every row gets one
ingredient, a quilting array on q columns for a set of weights.  A weight w must be covered in more than
(e-1) w (t-w) rows.  The program chooses the cheapest numbers of blocks of each kind and writes the certificate.

Narrow rows: with --widths=w1,w2,.. (at most e widths, each below q) the rows at the points 0, 1, .. forbid the
values w_i..q-1, so that k = w1 w2 .. q^(e - number of widths); such a row takes a block on w_i columns, given
as name=file:wlo-whi@w.

Further columns: with --extra=p (prime q, no narrow rows) p columns are added that take a symbol of their own
(q, .., q+p-1) in every row, so k = q^e + p; the blocks then have q + p columns and the hash family is written
out in full (type explicit).

usage: cz_mix.py t q e OUTDIR [--widths=w1,w2,..] [--extra=p] [--no-check] name=file:wlo-whi[@w] [name=file:wlo-whi[@w] ...]
"""
import sys, os, json, hashlib, itertools, subprocess, re

ROOT = os.environ.get('CA_TOOLS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))


def best_mix(t, e, maxrows, kinds, have0=None, cost0=0):
    """kinds: list of (name, set of weights, rows); returns (N, counts) minimal; have0 and cost0 are the
    coverage counts and the rows of blocks already placed"""
    need = [(e - 1) * w * (t - w) + 1 for w in range(t + 1)]
    best = [None, None]
    n = len(kinds)

    def rec(i, left, have, cost, counts):
        if best[0] is not None and cost >= best[0]:
            return
        if all(h >= nd for h, nd in zip(have, need)):
            best[0], best[1] = cost, counts[:] + [0] * (n - len(counts))
            return
        if i == n or left == 0:
            return
        name, ws, rows = kinds[i]
        for c in range(left, -1, -1):
            h2 = [h + (c if w in ws else 0) for w, h in enumerate(have)]
            rec(i + 1, left - c, h2, cost + c * rows, counts + [c])
    rec(0, maxrows, list(have0) if have0 else [0] * (t + 1), cost0, [])
    return best[0], best[1]


if __name__ == '__main__':
    t, q, e, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    kinds, files, narrow, widths, extra = [], {}, {}, [], 0
    for a in sys.argv[5:]:
        if a.startswith('--widths='):
            widths = [int(x) for x in a.split('=')[1].split(',') if x]
        if a.startswith('--extra='):
            extra = int(a.split('=')[1])
        if a.startswith('--'):
            continue
        name, rest = a.split("=")
        wd = None
        if '@' in rest:
            rest, wd = rest.split('@')
            wd = int(wd)
        f, ws = rest.split(':')
        lo, hi = map(int, ws.split('-'))
        lines = [l.split() for l in open(os.path.join(out, f)) if l.strip()]
        assert all(len(l) == (wd or q + extra) for l in lines), '%s: wrong number of columns' % f
        kd = (name, set(range(lo, hi + 1)), len(lines))
        if wd:
            narrow.setdefault(wd, []).append(kd)
        else:
            kinds.append(kd)
        files[name] = (f, lo, hi)
    assert len(widths) <= e and all(w < q and w in narrow for w in widths)
    assert not (extra and widths)
    N, counts, pick = None, None, ()
    for choice in itertools.product(*[narrow[w] for w in widths]):
        have = [sum(1 for kd in choice if w in kd[1]) for w in range(t + 1)]
        n1, c1 = best_mix(t, e, q + 1 - len(widths), kinds, have, sum(kd[2] for kd in choice))
        if n1 is not None and (N is None or n1 < N):
            N, counts, pick = n1, c1, choice
    assert N is not None, 'no mix of these kinds covers every weight often enough'
    assign = [kd[0] for kd in pick]
    for (name, ws, rows), c in zip(kinds, counts):
        assign += [name] * c
    ing = {}
    for name in sorted(set(assign)):
        f, lo, hi = files[name]
        ing[name] = {"file": f, "sha256": hashlib.sha256(open(os.path.join(out, f), 'rb').read()).hexdigest(), "covers": {"weights": [lo, hi]}}
    p = [x for x in range(2, q + 1) if q % x == 0][0]
    assert p == q, 'prime q only here'
    k = q ** (e - len(widths))
    for w in widths:
        k *= w
    forb = [list(range(w, q)) for w in widths] + [[]] * (len(assign) - len(widths))
    cert = {"format": "construction-cert-1", "construction": "powercz-1", "t": t, "v": 2, "e": e, "field": {"q": q, "p": q, "m": 1},
            "family": {"type": "reed-solomon", "rows": [{"point": (i if i < q else "inf"), "forbidden": forb[i], "ingredient": a} for i, a in enumerate(assign)]},
            "ingredients": ing, "expected": {"N": N, "k": k, "array_sha256": "0" * 64}}
    if extra:
        # the Reed-Solomon family written out: column (c_0, .., c_{e-1}) in lexicographic order has the value
        # c_0 + c_1 x + .. at the point x; the further columns have their own symbols
        cols = list(itertools.product(range(q), repeat=e))
        fam = []
        for x, a in enumerate(assign):
            vals = [c[e - 1] for c in cols] if x == q else [sum(c[i] * pow(x, i, q) for i in range(e)) % q for c in cols]
            fam.append({"width": q + extra, "values": vals + list(range(q, q + extra)), "ingredient": a})
        k += extra
        del cert["field"]
        cert["family"] = {"type": "explicit", "rows": fam}
        cert["expected"]["k"] = k
    name = 'CA_%d_%d_%d_2.cert.json' % (N, t, k)
    path = os.path.join(out, name)
    json.dump(cert, open(path, 'w'), separators=(',', ':'))
    print('mix:', ', '.join(['%s (%d rows, narrow)' % (kd[0], kd[2]) for kd in pick] + ['%d x %s (%d rows)' % (c, kd[0], kd[2]) for kd, c in zip(kinds, counts) if c]), '-> N =', N, 'k =', k)
    if '--no-check' in sys.argv:
        sys.exit(0)
    chk = os.path.join(ROOT, 'tools', 'construction_cert.py')
    r = subprocess.run(['python3', chk, path], capture_output=True, text=True)
    o = r.stdout + r.stderr
    fails = [l for l in o.splitlines() if l.startswith('FAIL')]
    m = re.search(r'^N = (\d+)\s+k = (\d+).*sha256 = ([0-9a-f]{64})', o, re.M)
    if m and len(fails) == 1 and fails[0].startswith('FAIL [sha256]'):
        cert["expected"]["array_sha256"] = m.group(3)
        json.dump(cert, open(path, 'w'), separators=(',', ':'))
        r = subprocess.run(['python3', chk, path], capture_output=True, text=True)
        o = r.stdout + r.stderr
    print(name, 'VALID' if r.returncode == 0 and 'CERTIFICATE VALID' in o else 'REJECTED')
    if 'CERTIFICATE VALID' not in o:
        print(o[-2500:])
