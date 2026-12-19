# sgcover.py - exact minimum G-invariant binary CA(N; t, k, 2) for SIGNED column groups.
# A group element is (perm, flip): word w -> P(w) xor flip, P moving bit x to bit perm[x]. Permuting and complementing
# columns both preserve the covering property, so G may mix them.
# A G-invariant array covers every pattern on a t-set S iff it covers every pattern on each representative of S's orbit
# under the permutation parts (G maps the array onto itself and the patterns on S bijectively onto those on perm(S)).
# Universe: every G-orbit of words of size <= maxorb; CP-SAT minimises the rows.
import sys, time, itertools
import numpy as np
from ortools.sat.python import cp_model

def sclosure(gens, k, cap=100000):
    e = (tuple(range(k)), 0); G = {e}; frontier = [e]
    while frontier:
        nf = []
        for (gp, gf) in frontier:
            for (sp, sf) in gens:
                hp = tuple(sp[gp[x]] for x in range(k))
                pf = 0
                for x in range(k):
                    if (gf >> x) & 1: pf |= 1 << sp[x]
                h = (hp, pf ^ sf)
                if h not in G:
                    G.add(h); nf.append(h)
                    if len(G) > cap: raise ValueError("group larger than cap")
        frontier = nf
    return sorted(G)

def images(perm, arr, k):
    out = np.zeros_like(arr)
    for b in range(0, k, 8):
        tab = np.zeros(256, dtype=np.uint32)
        for v in range(256):
            m = 0
            for i in range(8):
                if (v >> i) & 1 and b + i < k: m |= 1 << perm[b + i]
            tab[v] = m
        out |= tab[(arr >> b) & 255]
    return out

def sgcover(k, t, gens, maxorb, tlim, workers=2, seed=1, hint=None, log=print, out=None, maxwork=None, G=None):
    if G is None: G = sclosure(gens, k)
    t0 = time.time()
    W = np.arange(2 ** k, dtype=np.uint32); rep = W.copy()
    for (p, f) in G: rep = np.minimum(rep, images(p, W, k) ^ np.uint32(f))
    reps, inv, cnt = np.unique(rep, return_inverse=True, return_counts=True)
    keep = cnt <= maxorb
    korb = np.nonzero(keep)[0]; idx = -np.ones(len(reps), dtype=np.int64); idx[korb] = np.arange(len(korb))
    wsel = np.nonzero(keep[inv])[0].astype(np.uint32)
    worb = idx[inv[wsel]]
    perms = sorted({p for (p, f) in G})
    masks = np.array([sum(1 << x for x in S) for S in itertools.combinations(range(k), t)], dtype=np.uint32)
    mrep = masks.copy()
    for p in perms: mrep = np.minimum(mrep, images(p, masks, k))
    srep = np.unique(mrep)
    sizes_all = np.bincount(cnt[korb]) if len(korb) else []
    log("k=%d t=%d |G|=%d (perm part %d) orbits %d, kept (size<=%d) %d with %d words, t-set classes %d (%.1fs) orbit sizes %s"
        % (k, t, len(G), len(perms), len(reps), maxorb, len(korb), len(wsel), len(srep), time.time() - t0,
           {i: int(c) for i, c in enumerate(sizes_all) if c}))
    if maxwork and len(wsel) * len(srep) > maxwork:
        log("TOOBIG: %d kept words x %d t-set classes > %d" % (len(wsel), len(srep), maxwork)); return "TOOBIG", None, None, None
    m = cp_model.CpModel(); x = [m.NewBoolVar("o%d" % i) for i in range(len(korb))]
    sizes = cnt[korb]; nev = 0; nlit = 0; base = 1 << t
    for s in srep:
        pos = [x_ for x_ in range(k) if (int(s) >> x_) & 1]
        pat = np.zeros(len(wsel), dtype=np.int64)
        for j, p in enumerate(pos): pat |= ((wsel >> p) & 1).astype(np.int64) << j
        key = np.unique(worb * base + pat)
        ob = key // base; pb = key % base
        order = np.argsort(pb, kind="stable"); ob = ob[order]; pb = pb[order]
        bounds = np.searchsorted(pb, np.arange(base + 1))
        for p in range(base):
            lst = ob[bounds[p]:bounds[p + 1]]
            if len(lst) == 0:
                log("INFEASIBLE: pattern %d on t-set %s is shown by no kept orbit" % (p, pos)); return "INFEASIBLE", None, None, None
            m.AddBoolOr([x[i] for i in lst]); nev += 1; nlit += len(lst)
    obj = sum(int(sizes[i]) * x[i] for i in range(len(korb)))
    m.Minimize(obj)
    if hint is not None: m.Add(obj <= hint)
    sol = cp_model.CpSolver(); sol.parameters.max_time_in_seconds = tlim
    sol.parameters.num_workers = workers; sol.parameters.random_seed = seed
    log("events %d, literals %d; solving (tlim %ds, workers %d)" % (nev, nlit, tlim, workers))
    st = sol.Solve(m); name = sol.StatusName(st)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        N = int(round(sol.ObjectiveValue())); lb = int(np.ceil(sol.BestObjectiveBound() - 1e-6))
        chosen = [i for i in range(len(korb)) if sol.Value(x[i])]
        rows = wsel[np.isin(worb, chosen)]
        log("RESULT %s N=%d lower bound %d, orbits %d, sizes %s (%.1fs)" % (name, N, lb, len(chosen),
            sorted(int(sizes[i]) for i in chosen), time.time() - t0))
        if out:
            with open(out, "w") as f:
                for w in sorted(int(r) for r in rows): f.write(" ".join(str((w >> c) & 1) for c in range(k)) + "\n")
        return name, N, lb, rows
    log("RESULT %s (no solution%s) (%.1fs)" % (name, ", bound %s" % hint if hint else "", time.time() - t0))
    return name, None, None, None
