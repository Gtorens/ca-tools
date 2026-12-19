#!/usr/bin/env python3
"""ell_cphf.py - write an elliptic two-block array as a two-row affine covering perfect hash family.

    python3 ell_cphf.py cert_ell_t<t>_q<q>.json CPHF_2_<k>_<q>_<t>.txt

Input: a certificate elliptic/certificates/cert_ell_t<t>_q<q>.json of supplement_C.zip in
doi:10.5281/zenodo.24055371 (curve, field, columns, basis of L((t+1)O), the shared subspace W
and the vectors w1, w2).

The two blocks of the array are C_1 = span(W, w1) and C_2 = span(W, w2), both of dimension t,
with W of dimension t - 1. Column P is the evaluation at the point P (for P = O: the coefficient of
the last basis monomial). Row i of the family lists, for every column, the values of that functional
on the basis (W, w_i) of C_i, so the two rows agree in the first t - 1 coordinates.

To make the family affine, the first coordinate is replaced by a combination u of the first t - 1
coordinates that is nonzero in every column (u is the first such vector in lexicographic order with
leading entry 1), and every column is scaled so that this coordinate is 1. The same change is made
in both rows, so they still agree in the first t - 1 coordinates. Linear independence of the vectors
of a row on a set of columns is not changed.

Output: 2 lines of k integers, each a vector of GF(q)^t in base q, most significant digit first,
field elements coded as in tools/cphf/cphfcheck.c of ca-tools (Conway polynomials). With the mode
"affine pairs t-1" the family gives CA(2q^t - q^(t-1); t, k, q).
"""
import itertools
import json
import sys

CONWAY = {(2, 2): [1, 1], (2, 3): [1, 1, 0], (2, 4): [1, 1, 0, 0], (2, 5): [1, 0, 1, 0, 0],
          (3, 2): [2, 2], (3, 3): [1, 2, 0], (5, 2): [2, 4]}    # x^e + sum f[i] x^i


def main(cert, out):
    d = json.load(open(cert))
    t, q, k = d['t'], d['q'], d['k']
    p = next(x for x in range(2, q + 1) if q % x == 0)
    e = 1
    while p ** e < q:
        e += 1

    def vec(a):
        return [(a // p ** i) % p for i in range(e)]

    def code(v):
        return sum(c * p ** i for i, c in enumerate(v))

    def pmul(a, b, red):                       # red: x^e = sum red[i] x^i
        prod = [0] * (2 * e)
        for i in range(e):
            for j in range(e):
                prod[i + j] = (prod[i + j] + a[i] * b[j]) % p
        for dd in range(2 * e - 2, e - 1, -1):
            c = prod[dd]
            prod[dd] = 0
            for i in range(e):
                prod[dd - e + i] = (prod[dd - e + i] + c * red[i]) % p
        return prod[:e]

    def tables(red):
        add = [[code([(x + y) % p for x, y in zip(vec(a), vec(b))]) for b in range(q)] for a in range(q)]
        mul = [[code(pmul(vec(a), vec(b), red)) for b in range(q)] for a in range(q)]
        return add, mul

    # arithmetic of the certificate's field
    if e == 1:
        ADD = [[(a + b) % q for b in range(q)] for a in range(q)]
        MUL = [[a * b % q for b in range(q)] for a in range(q)]
    else:
        red = [(-c) % p for c in d['field_poly_monic_low_to_high'][:e]]
        ADD, MUL = tables(red)

    def fpow(a, n):
        r = 1
        for _ in range(n):
            r = MUL[r][a]
        return r

    mons = d['basis_monomials_x^i_y^j']

    def ev(P, f):                              # value of the function f at the affine point P
        x, y = P
        s = 0
        for (i, j), c in zip(mons, f):
            if c:
                s = ADD[s][MUL[c][MUL[fpow(x, i)][fpow(y, j)]]]
        return s

    cols = [lambda f, P=P: ev(P, f) for P in d['affine_points']] + [lambda f: f[-1]]
    assert len(cols) == k
    W = d['W_messages']
    assert len(W) == t - 1
    blocks = [W + [d['w1']], W + [d['w2']]]
    V = [[[cf(b) for b in B] for cf in cols] for B in blocks]       # V[row][column] in GF(q)^t

    # isomorphism from the certificate's field to the Conway field of cphfcheck.c
    if e == 1:
        phi = list(range(q))
        CADD, CMUL = ADD, MUL
    else:
        conw = [(-c) % p for c in CONWAY[(p, e)]]
        CADD, CMUL = tables(conw)

        def cpow(a, n):
            r = [1] + [0] * (e - 1)
            for _ in range(n):
                r = pmul(r, a, conw)
            return r
        root = None
        for y in range(1, q):                  # a root of the certificate's polynomial in the Conway field
            yv = vec(y)
            lhs = cpow(yv, e)
            rhs = [0] * e
            for i, c in enumerate(red):
                pi = cpow(yv, i)
                rhs = [(rhs[j] + c * pi[j]) % p for j in range(e)]
            if lhs == rhs:
                root = yv
                break
        pows = [cpow(root, i) for i in range(e)]
        phi = []
        for a in range(q):
            cv = vec(a)
            r = [0] * e
            for i in range(e):
                r = [(r[j] + cv[i] * pows[i][j]) % p for j in range(e)]
            phi.append(code(r))
        assert sorted(phi) == list(range(q))
    V = [[[phi[x] for x in v] for v in row] for row in V]
    INV = [0] * q
    for a in range(1, q):
        for b in range(1, q):
            if CMUL[a][b] == 1:
                INV[a] = b

    def dot(u, s):
        r = 0
        for a, b in zip(u, s):
            r = CADD[r][CMUL[a][b]]
        return r

    m = t - 1
    for c in range(k):
        assert V[0][c][:m] == V[1][c][:m]
    S = [V[0][c][:m] for c in range(k)]
    u = None
    for cand in itertools.product(range(q), repeat=m):
        if next((x for x in cand if x), 0) != 1:
            continue
        if all(dot(cand, s) for s in S):
            u = cand
            break
    assert u is not None, 'no combination of the shared coordinates is nonzero in every column'
    piv = u.index(1)
    G = [list(u)] + [[1 if i == j else 0 for i in range(m)] for j in range(m) if j != piv]
    with open(out, 'w', newline='\n') as fo:
        for r in range(2):
            line = []
            for c in range(k):
                s = [dot(g, S[c]) for g in G] + [V[r][c][m]]
                lam = INV[s[0]]
                s = [CMUL[lam][x] for x in s]
                assert s[0] == 1
                line.append(sum(x * q ** (t - 1 - i) for i, x in enumerate(s)))
            fo.write(' '.join(map(str, line)) + '\n')
    print('%s: CPHF(2; %d, %d, %d), u = %s, N = %d' % (out, k, q, t, list(u), 2 * q ** t - q ** (t - 1)))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
