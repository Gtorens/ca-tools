#!/usr/bin/env python3
"""Completely independent pure-Python verifier for CA(N; t, k, v).
Uses NO imports from groups_gen.py or orbits_gen.cpp.
Checks:
  1. File syntax, dimensions (N x k), symbol range (0..v-1), distinct rows, SHA-256.
  2. Exhaustive t-way coverage across all C(k, t) * v^t interactions (missing == 0).
  3. Exhaustive row essentiality for ALL N rows in a single pass (every row is the unique
     witness for at least one (t-subset, tuple) interaction).
  4. Optional byte-for-byte rebuild from a JSON recipe containing explicit generators and starters.
"""
import argparse
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path


def parse_array(path: Path, n: int, k: int, v: int):
    raw = path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    lines = raw.decode("ascii").splitlines()
    if len(lines) != n:
        raise ValueError(f"Expected {n} lines, got {len(lines)}")
    rows = []
    for idx, line in enumerate(lines, 1):
        parts = line.split()
        if len(parts) != k:
            raise ValueError(f"Line {idx}: expected {k} cols, got {len(parts)}")
        row = tuple(int(x) for x in parts)
        if any(x < 0 or x >= v for x in row):
            raise ValueError(f"Line {idx}: symbol out of range 0..{v-1}")
        rows.append(row)
    return rows, sha, raw


def verify_coverage_and_essentiality(rows, t: int, k: int, v: int):
    n = len(rows)
    distinct_rows = len(set(rows))
    vt = v ** t
    cols_mat = list(zip(*rows))
    essential = [False] * n
    missing = 0
    tested = 0

    for cols in combinations(range(k), t):
        tested += vt
        proj = list(zip(*(cols_mat[c] for c in cols)))
        counts = Counter(proj)
        if len(counts) < vt:
            missing += vt - len(counts)
        if len(counts) > 0:
            # Mark every row whose projected tuple occurs uniquely in this t-subset
            for r_idx, tup in enumerate(proj):
                if counts[tup] == 1:
                    essential[r_idx] = True

    ess_count = sum(essential)
    redundant_indices = [i for i, flag in enumerate(essential) if not flag]
    return {
        "n": n,
        "t": t,
        "k": k,
        "v": v,
        "distinct_rows": distinct_rows,
        "tested": tested,
        "missing": missing,
        "essential_rows": ess_count,
        "redundant_count": len(redundant_indices),
        "redundant_indices": redundant_indices[:50],
    }


def _develop_orbit_rows(k: int, gens, starters, deletions=None):
    """Independent BFS orbit development from explicit generators."""
    all_rows = set()
    orbit_sizes = []
    for st in starters:
        w0 = tuple(int(x) for x in st)
        orb = {w0}
        q = [w0]
        for w in q:
            for g in gens:
                nxt = [0] * k
                for src in range(k):
                    dst, smap = g[src]
                    nxt[dst] = smap[w[src]]
                tn = tuple(nxt)
                if tn not in orb:
                    orb.add(tn)
                    q.append(tn)
        orbit_sizes.append(len(orb))
        all_rows.update(orb)
    sorted_rows = sorted(all_rows)
    if deletions:
        del_set = set(deletions)
        sorted_rows = [r for i, r in enumerate(sorted_rows) if i not in del_set]
    return sorted_rows, orbit_sizes


def _gf_tables(q: int):
    """Self-contained GF(q) add/mul tables for prime powers q in {2,3,4,5,7,8,9}."""
    if q in (2, 3, 5, 7):
        add = [[(a + b) % q for b in range(q)] for a in range(q)]
        mul = [[(a * b) % q for b in range(q)] for a in range(q)]
        return add, mul
    polys = {
        4: (2, 2, (1, 1)),       # x^2 + x + 1 over GF(2)
        8: (2, 3, (1, 1, 0)),    # x^3 + x + 1 over GF(2)
        9: (3, 2, (2, 1)),       # x^2 + x + 2 over GF(3)
    }
    p, r, poly = polys[q]
    def to_vec(x):
        out = []
        for _ in range(r):
            out.append(x % p)
            x //= p
        return out
    def from_vec(v):
        x = 0
        for c in reversed(v):
            x = x * p + (c % p)
        return x
    vecs = [to_vec(i) for i in range(q)]
    add = [[from_vec([(vecs[a][i] + vecs[b][i]) % p for i in range(r)]) for b in range(q)] for a in range(q)]
    def mul_poly(va, vb):
        prod = [0] * (2 * r - 1)
        for i in range(r):
            for j in range(r):
                prod[i + j] = (prod[i + j] + va[i] * vb[j]) % p
        for deg in range(2 * r - 2, r - 1, -1):
            c = prod[deg]
            if c:
                for j in range(r):
                    prod[deg - r + j] = (prod[deg - r + j] - c * poly[j]) % p
        return prod[:r]
    mul = [[from_vec(mul_poly(vecs[a], vecs[b])) for b in range(q)] for a in range(q)]
    return add, mul


def _expand_aligned_cphf_rows(recipe: dict):
    """Self-contained expansion of a multi-block (t-2)-restricted aligned linear-residual CPHF."""
    from itertools import product
    q = int(recipe["v"])
    k = int(recipe["k"])
    t = int(recipe["t"])
    d = t - 2
    add, mul = _gf_tables(q)
    all_rows = set()
    block_sizes = []
    for blk in recipe["blocks"]:
        B = blk["B"]
        W = blk["W"]
        pairs = blk["pairs"]
        assert len(B) == d and all(len(r) == k for r in B)
        b_combos = []
        for alpha in product(range(q), repeat=d):
            row = [0] * k
            for r_idx in range(d):
                a = alpha[r_idx]
                if a:
                    br = B[r_idx]
                    ma = mul[a]
                    for j in range(k):
                        row[j] = add[row[j]][ma[br[j]]]
            b_combos.append(row)
        blk_rows = set()
        m = int(blk.get("m", len(pairs)))
        for pid, (r1, r2) in enumerate(pairs):
            w1, w2 = W[r1], W[r2]
            cr = range(1, q) if pid >= m else range(q)
            for c1 in cr:
                m1 = mul[c1]
                for c2 in cr:
                    m2 = mul[c2]
                    comb_w = [add[m1[w1[j]]][m2[w2[j]]] for j in range(k)]
                    for brow in b_combos:
                        blk_rows.add(tuple(add[brow[j]][comb_w[j]] for j in range(k)))
        block_sizes.append(len(blk_rows))
        all_rows.update(blk_rows)
    sorted_rows = sorted(all_rows)
    deletions = set(recipe.get("deleted_sorted_indices", []))
    if deletions:
        sorted_rows = [r for i, r in enumerate(sorted_rows) if i not in deletions]
    return sorted_rows, block_sizes


def rebuild_from_recipe(recipe: dict):
    """Independent rebuild from JSON recipe (group orbits, derived slice/proj, or aligned_cphf)."""
    if recipe.get("recipe_type") == "aligned_cphf":
        sorted_rows, orbit_sizes = _expand_aligned_cphf_rows(recipe)
        text = "\n".join(" ".join(str(x) for x in r) for r in sorted_rows) + "\n"
        raw = text.encode("ascii")
        return sorted_rows, raw, hashlib.sha256(raw).hexdigest(), orbit_sizes
    deriv = recipe.get("derivation")
    if deriv is not None:
        parent_k = int(recipe["parent_k"])
        parent_rows, orbit_sizes = _develop_orbit_rows(
            parent_k,
            recipe["generators"],
            recipe["starters"],
            recipe.get("parent_deleted_sorted_indices"),
        )
        dtype = deriv["type"]
        if dtype == "slice":
            col = int(deriv["fix_col"])
            sym = int(deriv["fix_sym"])
            cur_rows = sorted({r[:col] + r[col + 1:] for r in parent_rows if r[col] == sym})
        elif dtype == "proj":
            if "drop_cols" in deriv:
                drops = set(int(c) for c in deriv["drop_cols"])
                cur_rows = sorted({tuple(x for idx, x in enumerate(r) if idx not in drops) for r in parent_rows})
            else:
                col = int(deriv["drop_col"])
                cur_rows = sorted({r[:col] + r[col + 1:] for r in parent_rows})
        else:
            raise ValueError(f"Unknown derivation type: {dtype}")
        deletions = set(recipe.get("deleted_sorted_indices", []))
        if deletions:
            cur_rows = [r for i, r in enumerate(cur_rows) if i not in deletions]
        sorted_rows = cur_rows
    else:
        sorted_rows, orbit_sizes = _develop_orbit_rows(
            int(recipe["k"]),
            recipe["generators"],
            recipe["starters"],
            recipe.get("deleted_sorted_indices"),
        )

    text = "\n".join(" ".join(str(x) for x in r) for r in sorted_rows) + "\n"
    raw = text.encode("ascii")
    return sorted_rows, raw, hashlib.sha256(raw).hexdigest(), orbit_sizes


def main():
    p = argparse.ArgumentParser()
    p.add_argument("array")
    p.add_argument("n", type=int)
    p.add_argument("t", type=int)
    p.add_argument("k", type=int)
    p.add_argument("v", type=int)
    p.add_argument("--recipe", default=None, help="Optional JSON recipe to verify byte-for-byte rebuild")
    args = p.parse_args()

    path = Path(args.array)
    rows, sha, raw = parse_array(path, args.n, args.k, args.v)
    res = verify_coverage_and_essentiality(rows, args.t, args.k, args.v)
    res["sha256"] = sha

    if args.recipe:
        rec = json.loads(Path(args.recipe).read_text())
        _, raw_rebuilt, sha_rebuilt, orb_sizes = rebuild_from_recipe(rec)
        res["recipe_byte_match"] = (raw == raw_rebuilt)
        res["recipe_sha256"] = sha_rebuilt
        res["recipe_orbit_sizes"] = orb_sizes

    print(json.dumps(res))
    ok = (
        res["missing"] == 0
        and res["distinct_rows"] == args.n
        and (res.get("recipe_byte_match", True))
    )
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
