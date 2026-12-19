# gcover.py (2026-12-01) - exact minimum G-invariant binary CA(N; t, k, 2) over ALL words with a small G-orbit.
# Exact set cover for any k <= 20 and t, by enumerating all 2^k words:
# universe = every G-orbit of words of size <= MAXORB; events = (G-class representative t-set S, pattern p);
# CP-SAT minimises the number of rows sum |O| x_O subject to every event covered by a chosen orbit.
# Deterministic with workers=1 and a fixed seed. Returns (status, best N, lower bound, rows).
import sys, time, itertools
import numpy as np
from ortools.sat.python import cp_model
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from geager import closure

def images(perm, arr, k):
    """apply the column permutation to every word in arr (uint32): bit x of w goes to bit perm[x]."""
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

def gcover(k, t, gens, maxorb, tlim, workers=2, seed=1, hint=None, log=print, out=None, interleave=False):
    G = closure(gens, k); t0 = time.time()
    W = np.arange(2 ** k, dtype=np.uint32); rep = W.copy()
    for g in G: rep = np.minimum(rep, images(g, W, k))
    reps, inv, cnt = np.unique(rep, return_inverse=True, return_counts=True)
    keep = cnt <= maxorb
    korb = np.nonzero(keep)[0]; idx = -np.ones(len(reps), dtype=np.int64); idx[korb] = np.arange(len(korb))
    wsel = np.nonzero(keep[inv])[0].astype(np.uint32)        # words in kept orbits
    worb = idx[inv[wsel]]                                       # their kept-orbit index
    # t-set representatives under G
    masks = np.array([sum(1 << x for x in S) for S in itertools.combinations(range(k), t)], dtype=np.uint32)
    mrep = masks.copy()
    for g in G: mrep = np.minimum(mrep, images(g, masks, k))
    srep = np.unique(mrep)
    log("k=%d t=%d |G|=%d orbits %d, kept (size<=%d) %d with %d words, t-set classes %d (%.1fs)"
        % (k, t, len(G), len(reps), maxorb, len(korb), len(wsel), len(srep), time.time() - t0))
    m = cp_model.CpModel(); x = [m.NewBoolVar("o%d" % i) for i in range(len(korb))]
    sizes = cnt[korb]; nev = 0; nlit = 0
    for s in srep:
        pos = [x_ for x_ in range(k) if (int(s) >> x_) & 1]
        pat = np.zeros(len(wsel), dtype=np.int64)
        for j, p in enumerate(pos): pat |= ((wsel >> p) & 1).astype(np.int64) << j
        key = np.unique(worb * 64 + pat) if t == 6 else np.unique(worb * (1 << t) + pat)
        base = 1 << t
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
    if interleave: sol.parameters.interleave_search = True   # deterministic with several workers
    log("events %d, literals %d; solving (tlim %ds, workers %d, interleave %s, seed %d)" % (nev, nlit, tlim, workers, interleave, seed))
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
