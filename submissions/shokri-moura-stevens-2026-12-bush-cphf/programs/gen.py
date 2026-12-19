#!/usr/bin/env python3
"""Shokri-Moura-Stevens (arXiv 2612.15106) Construction 2.4: the CPHF((n-1)(t-1)+1; q^n+1, q, t), the SCPHF on q^n
columns, and for t = 3, q even, the CPHF on q^n+2 columns, written in the table's family format (vector of GF(q)^t
in base q, most significant coordinate first, GF(q) elements coded as in tools/cphf/cphfcheck.c).
Written for ca-tools from the paper alone; field arithmetic here is its own, not cphfcheck's.
usage: gen.py t q n kind OUT [g as coefficients low->high] [alphas comma-separated codes]
kind: cphf | scphf | cphf2"""
import sys, itertools
CONWAY = {(2,2):[1,1],(2,3):[1,1,0],(2,4):[1,1,0,0],(2,5):[1,0,1,0,0],(3,2):[2,2],(3,3):[1,2,0],(5,2):[2,4]}

class GF:
    def __init__(s, q):
        p = next(d for d in range(2, q + 1) if q % d == 0); e = 0; x = 1
        while x < q: x *= p; e += 1
        assert x == q; s.q, s.p, s.e = q, p, e
        f = CONWAY.get((p, e), [] if e == 1 else None); assert f is not None
        def vec(a): return [(a // p**i) % p for i in range(e)]
        def code(v): return sum(c * p**i for i, c in enumerate(v))
        s.add = [[code([(x + y) % p for x, y in zip(vec(a), vec(b))]) for b in range(q)] for a in range(q)]
        s.mul = [[0] * q for _ in range(q)]
        for a in range(q):
            for b in range(q):
                pr = [0] * (2 * e)
                for i, x in enumerate(vec(a)):
                    for j, y in enumerate(vec(b)): pr[i + j] = (pr[i + j] + x * y) % p
                for d in range(2 * e - 2, e - 1, -1):      # x^e = -(f0 + f1 x + ...)
                    c = pr[d]; pr[d] = 0
                    for i in range(e): pr[d - e + i] = (pr[d - e + i] - c * f[i]) % p
                s.mul[a][b] = code(pr[:e])
        s.neg = [next(b for b in range(q) if s.add[a][b] == 0) for a in range(q)]
        for a in range(1, q): assert all(s.mul[a][b] for b in range(1, q))   # no zero divisors

def pmulmod(F, a, b, g):
    """a*b mod g, polynomials over F as coefficient lists low->high, g monic of degree n"""
    n = len(g) - 1; pr = [0] * (2 * n)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                if y: pr[i + j] = F.add[pr[i + j]][F.mul[x][y]]
    for d in range(2 * n - 2, n - 1, -1):
        c = pr[d]
        if c:
            pr[d] = 0
            for i in range(n): pr[d - n + i] = F.add[pr[d - n + i]][F.neg[F.mul[c][g[i]]]]
    return pr[:n]

def ppow(F, a, ex, g):
    n = len(g) - 1; r = [1] + [0] * (n - 1); b = a
    while ex:
        if ex & 1: r = pmulmod(F, r, b, g)
        b = pmulmod(F, b, b, g); ex >>= 1
    return r

def irreducible(F, g):
    """Rabin: x^(q^n) = x mod g, and gcd(x^(q^(n/r)) - x, g) = 1 for each prime r | n (checked as: no nontrivial
    common factor, by testing that x^(q^(n/r)) - x is invertible mod g through a resultant-free route: brute force
    over all monic factors is avoided by checking roots of g in every subfield GF(q^d), d | n, d < n)."""
    n = len(g) - 1
    if n == 1: return True
    X = [0, 1] + [0] * (n - 2)
    xq = X
    for _ in range(n): xq = ppow(F, xq, F.q, g)
    if xq != X: return False
    for r in [d for d in range(2, n + 1) if n % d == 0 and all(d % e for e in range(2, d))]:
        h = X
        for _ in range(n // r): h = ppow(F, h, F.q, g)
        diff = [F.add[a][F.neg[b]] for a, b in zip(h, X)]
        if not any(diff): return False
        # gcd(diff, g) = 1 iff diff is a unit mod g, iff diff^(q^n - 1) = 1 when g is irreducible; use Euclid instead
        if pgcd_deg(F, g, diff) > 0: return False
    return True

def trim(a):
    a = list(a)
    while a and a[-1] == 0: a.pop()
    return a

def pgcd_deg(F, a, b):
    a, b = trim(a), trim(b)
    inv = [0] + [next(y for y in range(1, F.q) if F.mul[x][y] == 1) for x in range(1, F.q)]
    while b:
        a = a[:]                                   # a mod b
        while len(a) >= len(b):
            c = F.mul[a[-1]][inv[b[-1]]]; s = len(a) - len(b)
            for i, y in enumerate(b): a[s + i] = F.add[a[s + i]][F.neg[F.mul[c][y]]]
            a = trim(a)
        a, b = b, a
    return len(a) - 1

def find_g(F, n):
    for tail in itertools.product(range(F.q), repeat=n):
        g = list(tail) + [1]
        if g[0] and irreducible(F, g): return g
    raise SystemExit("no irreducible polynomial")

def build(t, q, n, kind, g=None, alphas=None):
    F = GF(q); g = g or find_g(F, n)
    assert len(g) == n + 1 and g[-1] == 1 and irreducible(F, g), "g must be monic irreducible of degree n"
    m = (n - 1) * (t - 1) + 1
    alphas = alphas if alphas is not None else list(range(m))
    assert len(set(alphas)) == len(alphas) and all(0 <= a < q for a in alphas)
    apow = [[1] for a in alphas]                   # a^0..a^(n-1) per alpha
    for L, a in zip(apow, alphas):
        for _ in range(n - 1): L.append(F.mul[L[-1]][a])
    rows = [[] for _ in alphas]
    for r in itertools.product(range(q), repeat=n):  # r = a0 + a1 theta + ..., column order by code of (a0..a_{n-1})
        r = list(r)                                   # coefficients a0..a_{n-1} of r in the basis 1, theta, ...
        pw = [[1] + [0] * (n - 1)]
        for _ in range(t - 1): pw.append(pmulmod(F, pw[-1], r, g))   # r^0, r^1, ..., r^(t-1)
        for ri, L in enumerate(apow):
            code = 0
            for coeffs in pw:                         # chi_{r^i}(alpha) = sum_j coeffs[j] alpha^j
                s = 0
                for cj, aj in zip(coeffs, L):
                    if cj: s = F.add[s][F.mul[cj][aj]]
                code = code * q + s
            rows[ri].append(code)
    if kind in ("cphf", "cphf2"):
        for R in rows: R.append(1)                    # (0, ..., 0, 1)
    if kind == "cphf2":
        assert t == 3 and q % 2 == 0
        for R in rows: R.append(q)                    # (0, 1, 0)
    return g, alphas, rows

if __name__ == "__main__":
    t, q, n = map(int, sys.argv[1:4]); kind, out = sys.argv[4], sys.argv[5]
    g = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 and sys.argv[6] else None
    al = [int(x) for x in sys.argv[7].split(",")] if len(sys.argv) > 7 else None
    g, al, rows = build(t, q, n, kind, g, al)
    with open(out, "w") as f:
        f.write("# Shokri-Moura-Stevens 2026 (arXiv 2612.15106) Construction 2.4, %s, t=%d q=%d n=%d, g=%s (low->high), alphas=%s\n" % (kind, t, q, n, g, al))
        for R in rows: f.write(" ".join(map(str, R)) + "\n")
    print("rows %d, columns %d, g %s, alphas %s" % (len(rows), len(rows[0]), g, al))
