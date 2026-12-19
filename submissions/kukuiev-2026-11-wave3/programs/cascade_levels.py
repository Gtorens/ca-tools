#!/usr/bin/env python3
"""Multi-level algebraic, CKRS fusion, and product synthesizers for CA-Cascade."""

from __future__ import annotations

import os
import pathlib
from typing import Callable, Dict, List, Optional, Tuple

PRIME_POWERS_T2 = [3, 4, 5, 7, 8, 9, 11, 13, 16, 17, 19, 23, 25]
PRIME_POWERS_T3 = [3, 4, 5, 7, 8, 9]
NON_PP_T2 = [6, 10, 12, 14, 15, 18, 20, 21, 22, 24]


def write_array_atomic(path: pathlib.Path, rows: List[List[int]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(" ".join(str(x) for x in row) + "\n")
    os.replace(tmp, path)


def read_array_rows(path: pathlib.Path) -> List[List[int]]:
    rows: List[List[int]] = []
    min_s = 1 << 30
    with open(path, encoding="utf-8") as f:
        for line in f:
            toks = line.strip().split()
            if not toks:
                continue
            vals = [int(x) for x in toks]
            for v in vals:
                if v < min_s:
                    min_s = v
            rows.append(vals)
    if rows and min_s >= 1:
        max_s = max(max(r) for r in rows)
        if max_s - min_s + 1 <= max_s:
            rows = [[x - min_s for x in r] for r in rows]
    return rows


def gf_tables(q: int) -> Tuple[List[List[int]], List[List[int]]]:
    """Exact addition and multiplication tables for GF(q), prime power q <= 25."""
    if q in (2, 3, 5, 7, 11, 13, 17, 19, 23):
        add = [[(a + b) % q for b in range(q)] for a in range(q)]
        mul = [[(a * b) % q for b in range(q)] for a in range(q)]
        return add, mul

    specs = {
        4: (2, 2, [1, 1]),          # x^2 = 1 + x mod 2
        8: (2, 3, [1, 1, 0]),       # x^3 = 1 + x mod 2
        16: (2, 4, [1, 1, 0, 0]),   # x^4 = 1 + x mod 2
        9: (3, 2, [2, 0]),          # x^2 = 2 mod 3
        25: (5, 2, [3, 0]),         # x^2 = 3 mod 5
    }
    p, deg, red = specs[q]

    def to_poly(n: int) -> List[int]:
        return [(n // (p ** i)) % p for i in range(deg)]

    def to_int(c: List[int]) -> int:
        return sum((c[i] % p) * (p ** i) for i in range(deg))

    polys = [to_poly(n) for n in range(q)]
    add = [
        [to_int([(polys[a][i] + polys[b][i]) % p for i in range(deg)]) for b in range(q)]
        for a in range(q)
    ]
    mul = [[0] * q for _ in range(q)]
    for a in range(q):
        for b in range(q):
            prod = [0] * (2 * deg - 1)
            for i in range(deg):
                for j in range(deg):
                    prod[i + j] = (prod[i + j] + polys[a][i] * polys[b][j]) % p
            for d in range(2 * deg - 2, deg - 1, -1):
                coef = prod[d] % p
                if coef:
                    for k_idx in range(deg):
                        prod[d - deg + k_idx] = (prod[d - deg + k_idx] + coef * red[k_idx]) % p
                    prod[d] = 0
            mul[a][b] = to_int(prod[:deg])
    return add, mul


def build_bose_oa_t2(q: int, include_slope_col: bool = True) -> List[List[int]]:
    """Bose OA(q^2; 2, q+1, q) or OA(q^2; 2, q, q) with q pairwise-disjoint rows."""
    add, mul = gf_tables(q)
    rows: List[List[int]] = []
    for x in range(q):
        for y in range(q):
            row = [add[y][mul[m][x]] for m in range(q)]
            if include_slope_col:
                row.append(x)
            rows.append(row)
    return rows


def build_bush_oa_t3(q: int) -> List[List[int]]:
    """Bush OA(q^3; 3, q+1, q) or OA(q^3; 3, q+2, q) for even q."""
    add, mul = gf_tables(q)
    extra = q in (4, 8, 16)
    rows: List[List[int]] = []
    for a in range(q):
        for b in range(q):
            for c in range(q):
                row = []
                for x in range(q):
                    x2 = mul[x][x]
                    val = add[a][add[mul[b][x]][mul[c][x2]]]
                    row.append(val)
                row.append(c)
                if extra:
                    row.append(b)
                rows.append(row)
    return rows


def disjoint_row_set(rows: List[List[int]], cap: int, max_nodes: int = 4000) -> List[int]:
    """Finds up to `cap` mutually column-disjoint rows using bucketing + bounded search."""
    n = len(rows)
    if n == 0 or cap <= 0:
        return []
    k = len(rows[0])
    if cap == 1:
        return [0]

    # Constant rows first if already normalized or low-variety rows first
    buckets: Dict[int, List[int]] = {}
    for idx, row in enumerate(rows):
        buckets.setdefault(row[0], []).append(idx)

    adj: List[List[int]] = [[] for _ in range(n)]
    for i in range(n):
        ri = rows[i]
        r0 = ri[0]
        ai = adj[i]
        for sym0, idxs in buckets.items():
            if sym0 == r0:
                continue
            for j in idxs:
                if j <= i:
                    continue
                rj = rows[j]
                if all(ri[c] != rj[c] for c in range(1, k)):
                    ai.append(j)
                    adj[j].append(i)

    # Sort vertices by degree descending (constant/diverse rows have high degree)
    order = sorted(range(n), key=lambda i: -len(adj[i]))
    best = [order[0]] if order else []
    if all(len(a) == 0 for a in adj):
        return best

    # Fast greedy passes from top-16 high-degree vertices
    for start in order[:16]:
        cur = [start]
        cur_set = {start}
        for v in order:
            if v in cur_set:
                continue
            if len(cur) + len(adj[v]) < len(best):
                continue
            if all(v in adj[u] or u in adj[v] for u in cur):
                cur.append(v)
                cur_set.add(v)
                if len(cur) >= cap:
                    return cur
        if len(cur) > len(best):
            best = cur

    # Bounded backtracking from top-12 starting vertices
    nodes = 0
    adj_sets = [set(a) for a in adj]

    def dfs(cur: List[int], cands: List[int]) -> None:
        nonlocal best, nodes
        if len(cur) > len(best):
            best = list(cur)
        if len(best) >= cap or nodes >= max_nodes:
            return
        if len(cur) + len(cands) <= len(best):
            return
        for idx, v in enumerate(cands):
            nodes += 1
            if nodes >= max_nodes or len(best) >= cap:
                return
            av = adj_sets[v]
            nxt = [u for u in cands[idx + 1:] if u in av]
            cur.append(v)
            dfs(cur, nxt)
            cur.pop()

    for s in order[:12]:
        if len(best) >= cap or nodes >= max_nodes:
            break
        cands = sorted((u for u in adj_sets[s] if u != s), key=lambda u: -len(adj[u]))
        dfs([s], cands)

    return best[:cap]


def rename_rows_constant(rows: List[List[int]], chosen: List[int], vals: List[int], v_alpha: int) -> List[List[int]]:
    """Renames symbols per column so chosen[i] becomes constant with symbol vals[i]."""
    k = len(rows[0])
    out = [list(r) for r in rows]
    for c in range(k):
        perm: Dict[int, int] = {}
        for r_idx, val in zip(chosen, vals):
            perm[rows[r_idx][c]] = val
        used = set(perm.values())
        rest_src = [s for s in range(v_alpha) if s not in perm]
        rest_dst = [d for d in range(v_alpha) if d not in used]
        for s, d in zip(rest_src, rest_dst):
            perm[s] = d
        for r in range(len(rows)):
            out[r][c] = perm[rows[r][c]]
    return out


def ckrs_fuse(rows: List[List[int]], q_src: int, v_dst: int) -> Tuple[List[List[int]], int]:
    """CKRS symbol fusion q_src -> v_dst saving up to q_src - v_dst disjoint rows."""
    d_need = q_src - v_dst
    disj = disjoint_row_set(rows, min(q_src, max(d_need + v_dst, d_need)))
    r_d = min(len(disj), d_need)
    chosen = disj[:r_d]
    vals = [v_dst + i for i in range(r_d)]
    # Rename any additional disjoint rows to distinct symbols 0..min(v_dst, extra)-1
    extra = disj[r_d:r_d + v_dst]
    all_chosen = chosen + extra
    all_vals = vals + list(range(len(extra)))
    renamed = rename_rows_constant(rows, all_chosen, all_vals, q_src)
    drop = set(chosen)
    fused: List[List[int]] = []
    for idx, row in enumerate(renamed):
        if idx in drop:
            continue
        fused.append([x if x < v_dst else (x % v_dst) for x in row])
    cr = max(1, min(v_dst, len(extra)))
    return fused, cr


def build_generalized_product(
    rows_a: List[List[int]], cr_a: int, rows_b: List[List[int]], cr_b: int, v: int
) -> List[List[int]]:
    """Colbourn & Torres-Jimenez (2013, Cor. 4.3) generalized direct product."""
    sa = disjoint_row_set(rows_a, v)
    sb = disjoint_row_set(rows_b, v)
    ra = min(len(sa), v)
    rb = min(len(sb), v - ra)
    # Use cr estimates only as sanity lower bound; exact sa/sb gives true disjoint rows
    a2 = rename_rows_constant(rows_a, sa[:ra], list(range(ra)), v)
    b2 = rename_rows_constant(rows_b, sb[:rb], list(range(ra, ra + rb)), v)
    drop_a = set(sa[:ra])
    drop_b = set(sb[:rb])
    ar = [r for i, r in enumerate(a2) if i not in drop_a]
    br = [r for i, r in enumerate(b2) if i not in drop_b]
    k1, k2 = len(rows_a[0]), len(rows_b[0])
    out_rows: List[List[int]] = []
    seen = set()
    for a in ar:
        row = [a[i] for i in range(k1) for _ in range(k2)]
        tup = tuple(row)
        if tup not in seen:
            seen.add(tup)
            out_rows.append(row)
    for b in br:
        row = [b[j] for _ in range(k1) for j in range(k2)]
        tup = tuple(row)
        if tup not in seen:
            seen.add(tup)
            out_rows.append(row)
    return out_rows


def best_agree_pairs_v3(rows: List[List[int]], top_m: int = 4) -> List[Tuple[int, int, int]]:
    """Returns up to top_m (d_agree, i, j) row pairs with fewest agreements for v=3 profile product."""
    n = len(rows)
    if n < 3 or n > 200:
        return []
    k = len(rows[0])
    pairs: List[Tuple[int, int, int]] = []
    for i in range(n):
        ri = rows[i]
        for j in range(i + 1, n):
            rj = rows[j]
            d = sum(1 for c in range(k) if ri[c] == rj[c])
            pairs.append((d, i, j))
    pairs.sort()
    return pairs[:top_m]


def build_profile_product_v3(
    rows_a: List[List[int]], i: int, j: int, rows_b: List[List[int]], p: int, q: int
) -> List[List[int]]:
    """Profile product for v=3 (Colbourn & Torres-Jimenez 2013, Thm 4.2)."""
    def ren(A: List[List[int]], r0: int, r1: int, v0: int, v1: int) -> List[List[int]]:
        k = len(A[0])
        B = [list(r) for r in A]
        for c in range(k):
            perm = {A[r0][c]: v0}
            if A[r1][c] != A[r0][c]:
                perm[A[r1][c]] = v1
            src = [s for s in range(3) if s not in perm]
            dst = [d for d in range(3) if d not in perm.values()]
            for s, d in zip(src, dst):
                perm[s] = d
            for r in range(len(A)):
                B[r][c] = perm[A[r][c]]
        return B

    a2 = ren(rows_a, i, j, 0, 2)
    b2 = ren(rows_b, p, q, 1, 2)
    ka, lb = len(a2[0]), len(b2[0])
    k2_set = {c for c in range(ka) if a2[j][c] == 0}
    l2_set = {c for c in range(lb) if b2[q][c] == 1}
    cols = [(ca, cb) for ca in range(ka) for cb in range(lb) if not (ca in k2_set and cb in l2_set)]

    out: List[List[int]] = []
    for r in range(len(a2)):
        if r in (i, j):
            continue
        out.append([a2[r][ca] for ca, _ in cols])
    for r in range(len(b2)):
        if r in (p, q):
            continue
        out.append([b2[r][cb] for _, cb in cols])
    merged = [
        a2[j][ca] if ca in k2_set else (b2[q][cb] if cb in l2_set else 2)
        for ca, cb in cols
    ]
    out.append(merged)
    return out


def build_level0_seeds(
    cache_dir: pathlib.Path,
    clean_bases: List[dict],
    ensure_plain_fn: Callable[[str, Optional[pathlib.Path]], pathlib.Path],
) -> Tuple[List[dict], List[dict]]:
    """Materializes cached algebraic OAs and CKRS-fused seeds.

    Returns (alg_ingredients, fused_ingredients).
    """
    alg_dir = cache_dir / "algebraic"
    fused_dir = cache_dir / "fused"
    alg_dir.mkdir(parents=True, exist_ok=True)
    fused_dir.mkdir(parents=True, exist_ok=True)

    alg_list: List[dict] = []
    fused_list: List[dict] = []

    # 1. Bose OAs (t=2) for every prime power q <= 25
    bose_by_q: Dict[int, Tuple[pathlib.Path, pathlib.Path]] = {}
    for q in PRIME_POWERS_T2:
        n = q * q
        fn_full = f"OA_{n}_2_{q+1}_{q}.txt"
        p_full = alg_dir / fn_full
        if not p_full.exists():
            write_array_atomic(p_full, build_bose_oa_t2(q, include_slope_col=True))
        alg_list.append({
            "file": fn_full, "local_path": p_full, "t": 2, "v": q, "k": q + 1, "N": n, "cr": 1,
            "level": 0, "root_base_file": fn_full,
        })

        fn_disj = f"OA_{n}_2_{q}_{q}.txt"
        p_disj = alg_dir / fn_disj
        if not p_disj.exists():
            write_array_atomic(p_disj, build_bose_oa_t2(q, include_slope_col=False))
        alg_list.append({
            "file": fn_disj, "local_path": p_disj, "t": 2, "v": q, "k": q, "N": n, "cr": q,
            "level": 0, "root_base_file": fn_disj,
        })
        bose_by_q[q] = (p_full, p_disj)

    # 2. Bush OAs (t=3)
    bush_by_q: Dict[int, Tuple[pathlib.Path, int, int]] = {}
    for q in PRIME_POWERS_T3:
        n3 = q ** 3
        k3 = q + (2 if q in (4, 8, 16) else 1)
        fn3 = f"OA_{n3}_3_{k3}_{q}.txt"
        p3 = alg_dir / fn3
        if not p3.exists():
            write_array_atomic(p3, build_bush_oa_t3(q))
        alg_list.append({
            "file": fn3, "local_path": p3, "t": 3, "v": q, "k": k3, "N": n3, "cr": 1,
            "level": 0, "root_base_file": fn3,
        })
        bush_by_q[q] = (p3, k3, n3)

    # 3. CKRS Fused t=2 seeds for all non-prime-power alphabets
    for v_dst in NON_PP_T2:
        q = min(pp for pp in PRIME_POWERS_T2 if pp > v_dst)
        p_full, p_disj = bose_by_q[q]
        for tag, src_p, k_cols, expected_cr in [
            ("FUSE_OA", p_full, q + 1, 1),
            ("FUSE_OAC", p_disj, q, v_dst),
        ]:
            n_f = q * q - (q - v_dst)
            fn_f = f"{tag}_{n_f}_2_{k_cols}_{v_dst}.txt"
            dest = fused_dir / fn_f
            if not dest.exists():
                rows = read_array_rows(src_p)
                frows, cr_act = ckrs_fuse(rows, q, v_dst)
                write_array_atomic(dest, frows)
            else:
                cr_act = expected_cr
            fused_list.append({
                "file": fn_f, "local_path": dest, "t": 2, "v": v_dst, "k": k_cols, "N": n_f,
                "cr": cr_act, "level": 0, "root_base_file": f"Bose OA({q*q};2,{k_cols},{q})",
            })

        # Also fuse up to 4 clean verified table arrays with alphabet q > v_dst (q - v_dst <= 3)
        cands = [
            b for b in clean_bases
            if b["t"] == 2 and v_dst < b["v"] <= v_dst + 3 and b["k"] <= 600 and b["N"] <= 850
        ]
        cands.sort(key=lambda b: (-b["k"], b["N"]))
        for b in cands[:4]:
            src_fn = b["file"]
            stem = pathlib.Path(src_fn).stem
            tag_fn = f"FUSE_v{v_dst}_from_{stem}.txt"
            dest = fused_dir / tag_fn
            if not dest.exists():
                src_p = ensure_plain_fn(src_fn, None)
                rows = read_array_rows(src_p)
                frows, cr_act = ckrs_fuse(rows, b["v"], v_dst)
                write_array_atomic(dest, frows)
                n_f, k_f = len(frows), len(frows[0])
            else:
                frows = read_array_rows(dest)
                n_f, k_f = len(frows), len(frows[0])
                cr_act = max(1, min(v_dst, len(disjoint_row_set(frows, v_dst))))
            fused_list.append({
                "file": tag_fn, "local_path": dest, "t": 2, "v": v_dst, "k": k_f, "N": n_f,
                "cr": cr_act, "level": 0, "root_base_file": src_fn,
            })

    # 4. CKRS Fused t=3 seeds (OA + clean table arrays with q - v == 1 and N <= 1000)
    for q_src, v_dst in [(7, 6), (8, 7), (8, 6)]:
        p3, k3, n3 = bush_by_q[q_src]
        fn_f3 = f"FUSE_OA3_{n3 - (q_src - v_dst)}_3_{k3}_{v_dst}.txt"
        dest3 = fused_dir / fn_f3
        if not dest3.exists():
            frows, cr_act = ckrs_fuse(read_array_rows(p3), q_src, v_dst)
            write_array_atomic(dest3, frows)
            n_f3 = len(frows)
        else:
            frows = read_array_rows(dest3)
            n_f3 = len(frows)
            cr_act = 1
        fused_list.append({
            "file": fn_f3, "local_path": dest3, "t": 3, "v": v_dst, "k": k3, "N": n_f3,
            "cr": cr_act, "level": 0, "root_base_file": f"Bush OA({n3};3,{k3},{q_src})",
        })

    for b in clean_bases:
        if b["t"] == 3 and b["N"] <= 1000 and b["k"] <= 20 and b["v"] in (7, 11):
            v_dst = b["v"] - 1
            stem = pathlib.Path(b["file"]).stem
            fn_f3 = f"FUSE_v{v_dst}_from_{stem}.txt"
            dest3 = fused_dir / fn_f3
            if not dest3.exists():
                frows, cr_act = ckrs_fuse(read_array_rows(ensure_plain_fn(b["file"], None)), b["v"], v_dst)
                write_array_atomic(dest3, frows)
            else:
                frows = read_array_rows(dest3)
                cr_act = 1
            fused_list.append({
                "file": fn_f3, "local_path": dest3, "t": 3, "v": v_dst, "k": len(frows[0]), "N": len(frows),
                "cr": cr_act, "level": 0, "root_base_file": b["file"],
            })

    return alg_list, fused_list


def synthesize_level2_products(
    t2_ingredients: List[dict],
    bounds,
    verify_ok_fn: Callable[[int, int, int, int], bool],
    verify_rows_and_store_cb: Callable[[List[List[int]], int, int, str, str, int], Optional[dict]],
    cache_prod_dir: pathlib.Path,
    ensure_plain_fn: Callable[[str, Optional[pathlib.Path]], pathlib.Path],
) -> Tuple[List[dict], List[dict], List[dict]]:
    """Finds direct Generalized & Profile Product records (Level 2) and emits Level-3 seeds.

    Returns (direct_hits, l3_cliff_targets, l3_postop_targets).
    """
    cache_prod_dir.mkdir(parents=True, exist_ok=True)
    by_v: Dict[int, List[dict]] = {}
    for ing in t2_ingredients:
        if ing["t"] == 2 and ing["k"] <= 500 and ing["N"] <= 850:
            by_v.setdefault(ing["v"], []).append(ing)

    direct_hits: List[dict] = []
    l3_cliffs: List[dict] = []
    l3_postops: List[dict] = []

    rows_cache: Dict[str, List[List[int]]] = {}

    def get_rows(ing: dict) -> List[List[int]]:
        key = ing["file"]
        if key not in rows_cache:
            p = ensure_plain_fn(ing["file"], ing.get("local_path"))
            rows_cache[key] = read_array_rows(p)
        return rows_cache[key]

    for v in range(3, 26):
        raw_ings = by_v.get(v, [])
        if len(raw_ings) < 1:
            continue

        # Keep minimal-N frontier per (k, cr_bucket) plus top-25 balanced ingredients
        best_per_kcr: Dict[Tuple[int, int], dict] = {}
        for ing in raw_ings:
            key = (ing["k"], min(v, ing.get("cr", 1)))
            prev = best_per_kcr.get(key)
            if prev is None or ing["N"] < prev["N"]:
                best_per_kcr[key] = ing
        frontier = sorted(best_per_kcr.values(), key=lambda x: (x["N"], -x["k"]))[:25]

        # Collect candidate product pairs up to k <= 4000
        v_cliffs: List[dict] = []
        v_postops: List[dict] = []
        cited_checked = 0
        seen_kp_np = set()

        for idx_a, a in enumerate(frontier):
            for b in frontier[idx_a:]:
                kp = a["k"] * b["k"]
                if kp > 4000 or kp < 6:
                    continue
                save = min(v, a.get("cr", 1) + b.get("cr", 1))
                np_est = a["N"] + b["N"] - save
                if not verify_ok_fn(np_est, 2, v, kp):
                    continue
                sig = (kp, np_est)
                if sig in seen_kp_np:
                    continue
                seen_kp_np.add(sig)

                best_tab = bounds.get_best(2, v, kp)
                tier = bounds.table_tier.get((2, v, kp), "")

                # Direct table win or CITED verification!
                if np_est < best_tab or (np_est == best_tab and tier == "CITED" and cited_checked < 4 and np_est * kp <= 1_000_000):
                    prows = build_generalized_product(get_rows(a), a.get("cr", 1), get_rows(b), b.get("cr", 1), v)
                    n_act, k_act = len(prows), len(prows[0])
                    if n_act < bounds.get_best(2, v, k_act) or (
                        n_act == bounds.get_best(2, v, k_act) and bounds.table_tier.get((2, v, k_act)) == "CITED"
                    ):
                        rec = verify_rows_and_store_cb(
                            prows, 2, v,
                            f"gen_prod({a['file']}x{b['file']})",
                            f"{a.get('root_base_file', a['file'])} x {b.get('root_base_file', b['file'])}",
                            2,
                        )
                        if rec is not None:
                            direct_hits.append(rec)
                            if rec["classification"] == "equals_best":
                                cited_checked += 1

                # Profile product bonus for v == 3 (saves up to 3 rows)
                if v == 3 and kp <= 3200 and a["N"] <= 80 and b["N"] <= 80:
                    pa_list = best_agree_pairs_v3(get_rows(a), top_m=2)
                    pb_list = best_agree_pairs_v3(get_rows(b), top_m=2)
                    if pa_list and pb_list:
                        d1, i1, j1 = pa_list[0]
                        d2, i2, j2 = pb_list[0]
                        k_pp = kp - d1 * d2
                        n_pp = a["N"] + b["N"] - 3
                        if k_pp >= 6 and n_pp < bounds.get_best(2, 3, k_pp) and verify_ok_fn(n_pp, 2, 3, k_pp):
                            pprows = build_profile_product_v3(get_rows(a), i1, j1, get_rows(b), i2, j2)
                            rec = verify_rows_and_store_cb(
                                pprows, 2, 3,
                                f"profile_prod({a['file']}x{b['file']})",
                                f"{a.get('root_base_file', a['file'])} x {b.get('root_base_file', b['file'])}",
                                2,
                            )
                            if rec is not None:
                                direct_hits.append(rec)

                # Level-3 search seed: product adjacent to a table cliff
                best_next = bounds.get_best(2, v, kp + 1)
                if best_next < (1 << 29) and best_next >= np_est + 2 and kp <= 1600:
                    if verify_ok_fn(best_next - 1, 2, v, kp + 1):
                        rel_jump = (best_next - np_est) / max(1, np_est)
                        speed = min(150.0, 2_000_000.0 / max(500, np_est * kp))
                        fn = f"PROD_{np_est}_2_{kp}_{v}__{pathlib.Path(a['file']).stem[:14]}x{pathlib.Path(b['file']).stem[:14]}.txt"
                        out_p = cache_prod_dir / fn

                        def make_mat(ra=a, rb=b, vv=v, dest=out_p):
                            def _mat() -> pathlib.Path:
                                if not dest.exists():
                                    pr = build_generalized_product(get_rows(ra), ra.get("cr", 1), get_rows(rb), rb.get("cr", 1), vv)
                                    write_array_atomic(dest, pr)
                                return dest
                            return _mat

                        v_cliffs.append({
                            "id": f"L3_prod_cliff:{fn}",
                            "pool": "L3_prod_cliff",
                            "t": 2, "v": v, "k0": kp, "N0": np_est, "level": 3,
                            "base_file": fn,
                            "local_path": out_p,
                            "materialize_fn": make_mat(),
                            "root_base_file": f"{a.get('root_base_file', a['file'])} x {b.get('root_base_file', b['file'])}",
                            "score": rel_jump * 120.0 + speed,
                        })

                if np_est <= bounds.get_best(2, v, kp) and np_est > bounds.get_lb(2, v, kp) and kp <= 450 and np_est <= 600:
                    if verify_ok_fn(np_est - 1, 2, v, kp):
                        fn_po = f"PROD_{np_est}_2_{kp}_{v}__{pathlib.Path(a['file']).stem[:14]}x{pathlib.Path(b['file']).stem[:14]}.txt"
                        out_po = cache_prod_dir / fn_po

                        def make_mat_po(ra=a, rb=b, vv=v, dest=out_po):
                            def _mat() -> pathlib.Path:
                                if not dest.exists():
                                    pr = build_generalized_product(get_rows(ra), ra.get("cr", 1), get_rows(rb), rb.get("cr", 1), vv)
                                    write_array_atomic(dest, pr)
                                return dest
                            return _mat

                        speed = min(150.0, 2_000_000.0 / max(500, np_est * kp))
                        v_postops.append({
                            "id": f"L3_prod_postop:{fn_po}",
                            "pool": "t2_postop",
                            "t": 2, "v": v, "k0": kp, "N0": np_est, "level": 3,
                            "base_file": fn_po,
                            "local_path": out_po,
                            "materialize_fn": make_mat_po(),
                            "root_base_file": f"{a.get('root_base_file', a['file'])} x {b.get('root_base_file', b['file'])}",
                            "score": speed + min(30.0, (np_est - bounds.get_lb(2, v, kp)) * 2.0),
                        })

        v_cliffs.sort(key=lambda x: -x["score"])
        v_postops.sort(key=lambda x: -x["score"])
        l3_cliffs.extend(v_cliffs[:6])
        l3_postops.extend(v_postops[:4])

    return direct_hits, l3_cliffs, l3_postops
