"""fill.py - complete a cyclic quilting array that still has holes with a few extra rows.

usage: python3 fill.py t k wlo whi GENFILE OUT.txt [tries]

GENFILE has generator words (k entries 0/1 per line, as written by cycw).  The array is the k cyclic shifts of
every generator.  The (t-set, pattern) pairs with pattern weight in wlo..whi that no row shows are listed, and
extra rows (any binary words of length k) are added until none is left: a greedy cover over all 2^k words,
repeated with random tie-breaking, the shortest list kept.  The result is checked from scratch on every t-set
and written to OUT.txt.  Needs k <= 24.
"""
import sys, itertools, random
import numpy as np


def rows_of(gens, k):
    full = (1 << k) - 1
    out = []
    for g in gens:
        for s in range(k):
            out.append(((g << s) | (g >> (k - s))) & full if s else g)
    return out


def holes_of(rows, t, k, wlo, whi):
    """list of (mask, value) over the k columns for every missing wanted pattern"""
    R = np.array(rows, dtype=np.int64)
    want = [p for p in range(1 << t) if wlo <= bin(p).count('1') <= whi]
    res = []
    for c in itertools.combinations(range(k), t):
        idx = np.zeros(len(R), dtype=np.int64)
        for i, col in enumerate(c):
            idx |= ((R >> col) & 1) << i
        seen = np.zeros(1 << t, dtype=bool)
        seen[idx] = True
        for p in want:
            if not seen[p]:
                mask = sum(1 << col for col in c)
                val = sum(((p >> i) & 1) << col for i, col in enumerate(c))
                res.append((mask, val))
    return res


def greedy(holes, k, rng):
    W = np.arange(1 << k, dtype=np.int64)
    cov = [((W & m) == v) for m, v in holes]          # cov[h][w]
    alive = list(range(len(holes)))
    chosen = []
    while alive:
        score = np.zeros(1 << k, dtype=np.int32)
        for h in alive:
            score += cov[h]
        best = score.max()
        cand = np.flatnonzero(score == best)
        w = int(cand[rng.randrange(len(cand))])
        chosen.append(w)
        alive = [h for h in alive if not cov[h][w]]
    return chosen


def exact(holes, k, ub, limit=2000000):
    """smallest cover by depth-first search over the maximal coverage sets (only for at most 62 holes)"""
    n = len(holes)
    if n > 62:
        return None
    W = np.arange(1 << k, dtype=np.int64)
    cm = np.zeros(1 << k, dtype=np.int64)
    for h, (m, v) in enumerate(holes):
        cm |= ((W & m) == v).astype(np.int64) << h
    uniq, first = np.unique(cm, return_index=True)
    sets = sorted(((int(u), int(f)) for u, f in zip(uniq, first) if u), key=lambda x: -bin(x[0]).count('1'))
    keep = []
    for u, f in sets:                       # drop sets inside another one
        if not any(u & ~x == 0 for x, _ in keep):
            keep.append((u, f))
    full = (1 << n) - 1
    by = [[(u, f) for u, f in keep if (u >> h) & 1] for h in range(n)]
    big = max(bin(u).count('1') for u, _ in keep)
    best = [ub, None]
    nodes = [0]

    def dfs(cov, chosen):
        nodes[0] += 1
        if nodes[0] > limit:
            return
        if cov == full:
            if len(chosen) < best[0]:
                best[0] = len(chosen)
                best[1] = list(chosen)
            return
        rest = n - bin(cov).count('1')
        if len(chosen) + -(-rest // big) >= best[0]:
            return
        h = min((x for x in range(n) if not (cov >> x) & 1), key=lambda x: len(by[x]))
        for u, f in sorted(by[h], key=lambda x: -bin(x[0] & ~cov).count('1')):
            chosen.append(f)
            dfs(cov | u, chosen)
            chosen.pop()

    dfs(0, [])
    print('  exact search: %d maximal sets, largest covers %d holes, %d nodes%s' % (len(keep), big, nodes[0], ' (stopped at the limit)' if nodes[0] > limit else ''))
    return best[1]


def main():
    t, k, wlo, whi = map(int, sys.argv[1:5])
    gens = []
    for line in open(sys.argv[5]):
        b = line.split()
        if len(b) == k:
            gens.append(sum(int(x) << j for j, x in enumerate(b)))
    tries = int(sys.argv[7]) if len(sys.argv) > 7 else 20
    rows = rows_of(gens, k)
    holes = holes_of(rows, t, k, wlo, whi)
    print('generators %d, rows %d, holes %d' % (len(gens), len(rows), len(holes)))
    best = None
    rng = random.Random(1)
    if holes:
        for it in range(tries):
            ch = greedy(holes, k, rng)
            if best is None or len(ch) < len(best):
                best = ch
                print('  try %d: %d extra rows' % (it, len(ch)))
        ex = exact(holes, k, len(best))
        if ex is not None:
            best = ex
            print('  exact search: %d extra rows' % len(best))
    else:
        best = []
    allrows = rows + best
    left = holes_of(allrows, t, k, wlo, whi)
    assert not left, 'still %d holes' % len(left)
    with open(sys.argv[6], 'w') as f:
        for w in allrows:
            f.write(' '.join(str((w >> j) & 1) for j in range(k)) + '\n')
    print('OK N=%d (%d cyclic + %d extra), weights %d..%d on %d columns, strength %d -> %s'
          % (len(allrows), len(rows), len(best), wlo, whi, k, t, sys.argv[6]))


if __name__ == '__main__':
    main()
