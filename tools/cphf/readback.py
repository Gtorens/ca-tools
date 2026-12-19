#!/usr/bin/env python3
"""readback.py - read a covering perfect hash family back from an array that is its expansion, and check it.

Written 2026-12-03 for table/cphf_families/ (table/CONVENTIONS.md section 7).

Why it works. In the expansion of a CPHF(n; k, q, t) (Sherwood, Martirosyan and Colbourn 2006; rules
smc-1 and smc-1-affine of tools/cphf_cert.py) the runs a family row r gives, beta . v_r[c] over
beta in GF(q)^t, are with the zero run a t-dimensional linear subspace S_r of GF(q)^k. In the affine
form every vector has first coordinate 1, so S_r also holds the q constant runs, which the array holds
once rather than once per row. "read" finds these subspaces among the rows of an array and writes a
basis of each as one family row: any basis gives an equivalent family (a change of basis keeps every
rank, so the same t-sets are covered), and its expansion has the same rows as the array in another
order. The read is not trusted: "verify" expands the family on its own and compares the two arrays as
multisets of rows, and only a listing that verifies goes into table/cphf_families/.

Field. GF(q) for q <= 32 with the codes of tools/cphf/cphfcheck.c (the residue for a prime, the sum
c_i p^i of the coordinates in the basis 1, x, ..., x^(e-1) modulo the Conway polynomial for q = p^e).
An array written in another coding of the same field is read with --poly f0,f1,... (x^e = -(f0 + f1 x
+ ...)); --to-conway then writes the family in the Conway coding and prints the symbol renaming a>b
under which its expansion equals the array (the relation "rows symbols ..." of CPHF_FAMILIES.csv).

Usage:
  readback.py read ARRAY t q OUT [--affine] [--poly f0,f1,...] [--to-conway]
        exit 0 family written; 1 the rows do not split into subspaces (not a plain expansion in this
        coding); 2 usage or format error
  readback.py verify FAMILY ARRAY t q [--affine] [--symbols a>b,a>b,...]
        exit 0 the expansion of FAMILY (rule smc-1, or smc-1-affine with --affine) and ARRAY, with its
        symbols renamed as listed, have the same rows; 1 they do not; 2 usage or format error
ARRAY may be gzipped (.gz). Needs numpy.
"""
import argparse
import gzip
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cphf_cert  # noqa: E402  (read_family: the family format of cphfcheck.c)

# x^e = -(f0 + f1 x + ...), the Conway polynomials of cphfcheck.c field_setup
CONWAY = {(2, 2): [1, 1], (2, 3): [1, 1], (2, 4): [1, 1], (2, 5): [1, 0, 1],
          (3, 2): [2, 2], (3, 3): [1, 2], (5, 2): [2, 4]}


def field(q, poly=None):
    """(ADD, MUL) tables of GF(q) as numpy arrays, in the coding of cphfcheck.c (or the given polynomial)"""
    p = next(d for d in range(2, q + 1) if q % d == 0)
    e, x = 0, 1
    while x < q:
        x *= p
        e += 1
    if x != q or q > 32:
        raise ValueError("q = %d is not a prime power up to 32" % q)
    a = np.arange(q)
    if e == 1:
        return (a[:, None] + a[None, :]) % q, (a[:, None] * a[None, :]) % q
    f = list(poly if poly is not None else CONWAY[(p, e)])
    f += [0] * (e - len(f))

    def digits(u):
        return [(u // p ** i) % p for i in range(e)]

    def code(ds):
        return sum(d * p ** i for i, d in enumerate(ds))
    ADD = np.zeros((q, q), dtype=np.int64)
    MUL = np.zeros((q, q), dtype=np.int64)
    for u in range(q):
        for w in range(q):
            cu, cw = digits(u), digits(w)
            ADD[u, w] = code([(cu[i] + cw[i]) % p for i in range(e)])
            prod = [0] * (2 * e)
            for i in range(e):
                for j in range(e):
                    prod[i + j] = (prod[i + j] + cu[i] * cw[j]) % p
            for d in range(2 * e - 2, e - 1, -1):
                c, prod[d] = prod[d], 0
                for i in range(e):
                    prod[d - e + i] = (prod[d - e + i] - c * f[i]) % p
            MUL[u, w] = code(prod[:e])
    # a field: every nonzero element has an inverse
    for u in range(1, q):
        if not any(MUL[u, w] == 1 for w in range(1, q)):
            raise ValueError("the polynomial does not give a field")
    return ADD, MUL


def to_conway(q, poly):
    """the renaming phi of the elements of GF(q) coded with poly to the Conway coding (a field isomorphism)"""
    ADDc, MULc = field(q)
    ADDf, MULf = field(q, poly)
    p = next(d for d in range(2, q + 1) if q % d == 0)
    e = round(np.log(q) / np.log(p))
    # the image of x: a root in the Conway field of the polynomial poly
    for a in range(q):
        pw, val = 1, 0
        coeff = list(poly) + [0] * (e - len(poly))
        for i in range(e):                       # val = sum f_i a^i + a^e
            val = ADDc[val, MULc[coeff[i], pw]]
            pw = MULc[pw, a]
        val = ADDc[val, pw]
        if val != 0:
            continue
        phi = [0] * q
        for u in range(q):
            s, pw = 0, 1
            for i in range(e):
                s = ADDc[s, MULc[(u // p ** i) % p, pw]]
                pw = MULc[pw, a]
            phi[u] = int(s)
        if all(phi[int(ADDf[x, y])] == ADDc[phi[x], phi[y]] and phi[int(MULf[x, y])] == MULc[phi[x], phi[y]]
               for x in range(q) for y in range(q)):
            return phi
    raise ValueError("no isomorphism found")


def read_array(path):
    op = gzip.open if path.endswith(".gz") else open
    with op(path, "rt") as fh:
        rows = [tuple(int(x) for x in line.split()) for line in fh if line.strip()]
    if not rows or any(len(r) != len(rows[0]) for r in rows):
        raise ValueError("%s: empty or ragged" % path)
    return rows


def span(basis, k, q, ADD, MUL):
    out = [np.zeros(k, dtype=np.int64)]
    for b in basis:
        out = [ADD[s, MUL[a, b]] for s in out for a in range(q)]
    return out


def read(path, t, q, affine, poly):
    """the family rows (lists of t numpy vectors) whose expansion has the rows of the array, or None"""
    ADD, MUL = field(q, poly)
    rows = read_array(path)
    k = len(rows[0])
    if any(x >= q for r in rows for x in r):
        raise ValueError("a symbol is not below q")
    pool = Counter(rows)
    shared = [tuple([b] * k) for b in range(q)] if affine else [tuple([0] * k)]
    for s in shared:
        if pool[s] < 1:
            return None
        pool[s] -= 1
    shared_set = set(shared)
    zero = tuple([0] * k)
    ones = np.ones(k, dtype=np.int64)

    def take(basis, y, avail):
        need = Counter()
        base = span(basis, k, q, ADD, MUL)
        for s in base:
            for a in range(1, q):
                tv = tuple(int(z) for z in ADD[s, MUL[a, y]])
                if tv == zero:
                    return None
                if affine and tv in shared_set:
                    continue
                need[tv] += 1
        return need if all(avail[x] >= c for x, c in need.items()) else None

    family, scan = [], 0
    while sum(pool.values()) > 0:
        while scan < len(rows) and (pool[rows[scan]] <= 0 or rows[scan] in shared_set):
            scan += 1
        if scan >= len(rows):
            return None
        basis = [ones] if affine else []
        avail = pool.copy()
        x = np.array(rows[scan], dtype=np.int64)
        need = take(basis, x, avail)
        if need is None:
            return None
        avail.subtract(need)
        basis.append(x)
        j = 0
        while len(basis) < t:
            while j < len(rows):
                y_t = rows[j]
                j += 1
                if avail[y_t] <= 0 or y_t in shared_set:
                    continue
                y = np.array(y_t, dtype=np.int64)
                need = take(basis, y, avail)
                if need is not None:
                    avail.subtract(need)
                    basis.append(y)
                    break
            else:
                return None
        pool = +avail
        family.append(basis)
    return family


def write_family(family, path, q, t, header, phi=None):
    with open(path, "w") as fh:
        fh.write("# " + header + "\n")
        for B in family:
            codes = np.zeros(len(B[0]), dtype=np.int64)
            for j in range(t):
                col = B[j] if phi is None else np.array(phi)[B[j]]
                codes = codes * q + col
            fh.write(" ".join(str(int(c)) for c in codes) + "\n")


def expand(fam_rows, q, t, affine):
    """the runs of the expansion (rule smc-1 or smc-1-affine of tools/cphf_cert.py), as a Counter of row
    tuples: the zero run, then for every row and every nonzero beta the run beta . v_r[c]; with affine
    the beta that are zero after their first coordinate are left out and the constant runs 1..q-1 added"""
    import itertools
    ADD, MUL = field(q)
    k = len(fam_rows[0])
    out = Counter()
    out[tuple([0] * k)] += 1
    for r in fam_rows:
        coords = [np.array([(c // q ** (t - 1 - j)) % q for c in r], dtype=np.int64) for j in range(t)]
        for beta in itertools.product(range(q), repeat=t):
            if not any(beta) or (affine and not any(beta[1:])):
                continue
            s = np.zeros(k, dtype=np.int64)
            for j in range(t):
                if beta[j]:
                    s = ADD[s, MUL[beta[j], coords[j]]]
            out[tuple(int(z) for z in s)] += 1
    if affine:
        for b in range(1, q):
            out[tuple([b] * k)] += 1
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="mode", required=True)
    r = sub.add_parser("read")
    r.add_argument("array"); r.add_argument("t", type=int); r.add_argument("q", type=int); r.add_argument("out")
    r.add_argument("--affine", action="store_true")
    r.add_argument("--poly")
    r.add_argument("--to-conway", action="store_true")
    v = sub.add_parser("verify")
    v.add_argument("family"); v.add_argument("array"); v.add_argument("t", type=int); v.add_argument("q", type=int)
    v.add_argument("--affine", action="store_true")
    v.add_argument("--symbols", default="")
    a = ap.parse_args(argv)
    try:
        if a.mode == "read":
            poly = [int(x) for x in a.poly.split(",")] if a.poly else None
            fam = read(a.array, a.t, a.q, a.affine, poly)
            if fam is None:
                print("not a plain expansion in this coding")
                return 1
            phi = to_conway(a.q, poly) if (poly and a.to_conway) else None
            head = "read back from %s by tools/cphf/readback.py; t=%d q=%d %s" % (
                os.path.basename(a.array), a.t, a.q, "affine" if a.affine else "plain")
            if phi:
                head += "; Conway coding, expansion equals the array with symbols " + \
                        ",".join("%d>%d" % (i, x) for i, x in enumerate(phi))
            write_family(fam, a.out, a.q, a.t, head, phi)
            print("family of %d rows written%s" % (len(fam), "; symbols " + ",".join(
                "%d>%d" % (i, x) for i, x in enumerate(phi)) if phi else ""))
            return 0
        fam_rows = cphf_cert.read_family(a.family, a.q, a.t)
        ren = {}
        for pair in filter(None, a.symbols.split(",")):
            s, d = pair.split(">")
            ren[int(s)] = int(d)
        arr = Counter(tuple(ren.get(x, x) for x in row) for row in read_array(a.array))
        exp = expand(fam_rows, a.q, a.t, a.affine)
        same = arr == exp
        print("rows %d vs %d; same rows: %s" % (sum(exp.values()), sum(arr.values()), same))
        return 0 if same else 1
    except (ValueError, OSError, cphf_cert.CertError) as e:
        print("error:", e)
        return 2


if __name__ == "__main__":
    sys.exit(main())
