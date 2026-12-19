#!/usr/bin/env python3
"""Self-contained byte-for-byte regenerator for all Round 5C covering-array witnesses.

Uses ONLY Python standard library (zero imports from solver or group libraries).
Supports all three Round 5C recipe families:
  1. aligned_cphf: multi-block (t-2)-restricted aligned linear-residual CPHF over GF(q).
  2. aligned_cphf_hybrid_patched: multi-block aligned near-CPHF + exact missing-tuple patch rows.
  3. group_orbit_tabu_reduced: explicit group-orbit development + deterministic tabu edit stages.
"""
import argparse
import hashlib
from itertools import product
import json
from pathlib import Path


def _gf_tables(q: int):
    if q in (2, 3, 5, 7, 11, 13):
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


def _expand_aligned_blocks(recipe: dict):
    q = int(recipe["v"])
    t = int(recipe["t"])
    k = int(recipe["k"])
    d = t - 2
    add, mul = _gf_tables(q)
    all_rows = set()
    for blk in recipe["blocks"]:
        B, W, pairs = blk["B"], blk["W"], blk["pairs"]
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
                        all_rows.add(tuple(add[brow[j]][comb_w[j]] for j in range(k)))
    return sorted(all_rows)


def _develop_group_orbits(recipe: dict):
    k = int(recipe["k"])
    gens = recipe["generators"]
    starters = recipe["starters"]
    all_rows = set()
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
        all_rows.update(orb)
    return sorted(all_rows)


def rebuild_recipe(recipe: dict) -> bytes:
    rtype = recipe.get("recipe_type", "aligned_cphf")
    if rtype == "aligned_cphf":
        rows = _expand_aligned_blocks(recipe)
        deletions = set(recipe.get("deleted_sorted_indices", []))
        if deletions:
            rows = [r for i, r in enumerate(rows) if i not in deletions]
    elif rtype == "aligned_cphf_hybrid_patched":
        base_rows = _expand_aligned_blocks(recipe)
        del_base = set(recipe.get("deleted_base_indices", []))
        if del_base:
            base_rows = [r for i, r in enumerate(base_rows) if i not in del_base]
        patch_rows = [tuple(int(x) for x in r) for r in recipe["patch_rows"]]
        rows = base_rows + patch_rows
        deletions = set(recipe.get("deleted_sorted_indices", []))
        if deletions:
            rows = [r for i, r in enumerate(rows) if i not in deletions]
    elif rtype == "group_orbit":
        rows = _develop_group_orbits(recipe)
        deletions = set(recipe.get("deleted_sorted_indices", []))
        if deletions:
            rows = [r for i, r in enumerate(rows) if i not in deletions]
    elif rtype == "group_orbit_tabu_reduced":
        rows = [list(r) for r in _develop_group_orbits(recipe)]
        init_del = set(recipe.get("initial_deleted_sorted_indices", []))
        if init_del:
            rows = [r for i, r in enumerate(rows) if i not in init_del]
        for stage in recipe.get("tabu_stages", []):
            for r_idx, c_idx, new_val in stage.get("cell_diffs", []):
                rows[r_idx][c_idx] = int(new_val)
            dset = set(stage.get("deleted_rows", []))
            if dset:
                rows = [r for i, r in enumerate(rows) if i not in dset]
        final_del = set(recipe.get("deleted_sorted_indices", []))
        if final_del:
            rows = [r for i, r in enumerate(rows) if i not in final_del]
        rows = [tuple(r) for r in rows]
    else:
        raise ValueError(f"Unsupported recipe_type: {rtype}")

    assert len(rows) == int(recipe["N"]), f"Expected {recipe['N']} rows, got {len(rows)}"
    return ("\n".join(" ".join(str(x) for x in r) for r in rows) + "\n").encode("ascii")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=None, help="Optional directory to write regenerated .txt files")
    args = ap.parse_args()

    rec_dir = Path(__file__).resolve().parent
    wit_dir = rec_dir.parent / "witnesses"
    out_dir = Path(args.out_dir) if args.out_dir else None
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)

    recipes = sorted(rec_dir.glob("CA_*.json"))
    assert recipes, f"No CA_*.json recipes found in {rec_dir}"
    for rp in recipes:
        rec = json.loads(rp.read_text())
        raw = rebuild_recipe(rec)
        sha = hashlib.sha256(raw).hexdigest()
        exp = rec.get("sha256")
        if exp:
            assert sha == exp, f"{rp.name}: SHA-256 mismatch ({sha} != {exp})"
        wp = wit_dir / f"{rp.stem}.txt"
        if wp.exists():
            assert wp.read_bytes() == raw, f"{rp.name}: byte mismatch against {wp}"
        if out_dir:
            (out_dir / f"{rp.stem}.txt").write_bytes(raw)
        print(f"OK {rp.stem:24s} ({len(raw)/1e6:5.2f} MB) sha256={sha}")
    print(f"\nALL {len(recipes)} ROUND 5C RECIPES VERIFIED BYTE-FOR-BYTE!")


if __name__ == "__main__":
    main()
