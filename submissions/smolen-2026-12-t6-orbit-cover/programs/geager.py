# geager.py (2026-12-01) - eager exact SAT for a binary CA(N; t, k, 2) invariant under a permutation group G
# of the columns. Generalizes eager.py of smolen-2026-11-t6-259at18 (which is the case G = Z17 x <9>, column 17 fixed).
# The array = all G-fixed words (constant on every G-orbit of columns) + for each word i with stabilizer H_i the |G|/|H_i|
# images of a word constant on the H_i-orbits of columns. Covering is G-invariant, so one clause per (G-orbit
# representative t-set S, pattern p): some row shows p on S. Each candidate row is a conjunction of word bits, encoded
# with one auxiliary variable per distinct conjunction (as eager.py). Deterministic: no random numbers.
import itertools, time, sys
from pysat.solvers import Cadical153

def closure(gens, k):
    e = tuple(range(k)); G = {e}; frontier = [e]
    while frontier:
        nf = []
        for g in frontier:
            for s in gens:
                h = tuple(s[g[x]] for x in range(k))   # s after g
                if h not in G: G.add(h); nf.append(h)
        frontier = nf
    return sorted(G)

def inverse(g):
    inv = [0] * len(g)
    for x, y in enumerate(g): inv[y] = x
    return tuple(inv)

def orbits_of(H, k):
    idv = [-1] * k; n = 0
    for x in range(k):
        if idv[x] < 0:
            for h in H: idv[h[x]] = n
            n += 1
    return idv, n

def solve(k, t, Ggens, words, budget, out=None, log=print, const_keep=None):
    """words: list of generator lists of the stabilizer subgroups H_i (each a subgroup of G). Returns (status, rows)."""
    G = closure(Ggens, k)
    corb, nco = orbits_of(G, k)
    consts = []
    for a in range(2 ** nco): consts.append([(a >> corb[x]) & 1 for x in range(k)])
    if const_keep is not None: consts = [consts[i] for i in const_keep]   # a chosen subset of the G-fixed words
    nv = 0; bitid = []; reps = []
    for Hg in words:
        H = set(closure(Hg, k)) if Hg else {tuple(range(k))}
        assert H <= set(G)
        idv, n = orbits_of(H, k); bitid.append([nv + i for i in idv]); nv += n
        seen = set(); rp = []
        for g in G:
            if g in seen: continue
            rp.append(inverse(g))
            for h in H: seen.add(tuple(g[h[x]] for x in range(k)))   # coset g H
        reps.append(rp)
    N = len(consts) + sum(len(r) for r in reps)
    sets = []; seen = set()
    for S in itertools.combinations(range(k), t):
        if S in seen: continue
        sets.append(S)
        for g in G: seen.add(tuple(sorted(g[x] for x in S)))
    log("G order %d, column orbits %d, const rows %d, words %d, rows N=%d, bits %d, t-set classes %d"
        % (len(G), nco, len(consts), len(words), N, nv, len(sets)))
    sol = Cadical153(); nxt = nv + 1; mv = {}; ncl = 0
    lit = lambda v: v + 1
    for S in sets:
        for p in range(2 ** t):
            pat = [(p >> q) & 1 for q in range(t)]
            if any(all(c[x] == pat[q] for q, x in enumerate(S)) for c in consts): continue
            cl = []; sk = set()
            for i in range(len(words)):
                for gi in reps[i]:
                    need = {}; ok = True
                    for q, x in enumerate(S):
                        b = bitid[i][gi[x]]
                        if need.setdefault(b, pat[q]) != pat[q]: ok = False; break
                    if not ok: continue
                    key = frozenset(need.items())
                    if key in sk: continue
                    sk.add(key)
                    v = mv.get(key)
                    if v is None:
                        v = nxt; nxt += 1; mv[key] = v
                        for b, bit in key: sol.add_clause([-v, lit(b) if bit else -lit(b)])
                    cl.append(v)
            if not cl:
                log("RESULT UNSAT (empty clause: a pattern no row can show) N=%d" % N); return "UNSAT", None
            sol.add_clause(cl); ncl += 1
    # global complement maps a solution to a solution (the constant rows are closed under complement): fix one bit
    if nv and const_keep is None: sol.add_clause([-lit(0)])   # only valid when the constant rows are closed under complement
    # equal stabilizer generator lists: lexicographic order of the bit vectors
    for i in range(len(words) - 1):
        if words[i] == words[i + 1]:
            a = sorted(set(bitid[i])); b = sorted(set(bitid[i + 1])); prev = None
            for j in range(len(a)):
                x, y = lit(a[j]), lit(b[j]); base = [] if prev is None else [-prev]
                sol.add_clause(base + [-x, y]); e = nxt; nxt += 1
                sol.add_clause(base + [x, y, e]); sol.add_clause(base + [-x, -y, e]); prev = e
    log("aux %d clauses %d" % (nxt - 1 - nv, ncl))
    sol.conf_budget(budget); t0 = time.time(); r = sol.solve_limited()
    st = {True: "SAT", False: "UNSAT", None: "BUDGET"}[r]
    log("RESULT %s N=%d time %.1f s" % (st, N, time.time() - t0))
    if not r: return st, None
    ms = set(l for l in sol.get_model() if l > 0); bits = [1 if lit(v) in ms else 0 for v in range(nv)]
    rows = [list(c) for c in consts]
    for i in range(len(words)):
        for gi in reps[i]: rows.append([bits[bitid[i][gi[x]]] for x in range(k)])
    if out:
        with open(out, "w") as f: f.write("\n".join(" ".join(map(str, r)) for r in rows) + "\n")
        log("wrote %s (%d rows)" % (out, len(rows)))
    return st, rows
