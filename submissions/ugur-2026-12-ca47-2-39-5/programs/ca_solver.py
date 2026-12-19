import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import sys
import time
import math
import json
import itertools
import argparse
import numpy as np
from numba import njit
from multiprocessing import Pool


def build_structures(t, k, v):
    """Precompute column-tuple index tables for O(C(k-1, t-1)) incremental updates."""
    col_tuples = np.array(list(itertools.combinations(range(k), t)), dtype=np.int32)
    num_ct = len(col_tuples)
    # For each column c, list of (ct_idx, pos_in_ct)
    ct_per_col = math.comb(k - 1, t - 1)
    col_to_ct = np.empty((k, ct_per_col), dtype=np.int32)
    col_to_pos = np.empty((k, ct_per_col), dtype=np.int32)
    counts = np.zeros(k, dtype=np.int32)
    for idx in range(num_ct):
        for p in range(t):
            c = col_tuples[idx, p]
            j = counts[c]
            col_to_ct[c, j] = idx
            col_to_pos[c, j] = p
            counts[c] = j + 1
    powers = np.array([v ** (t - 1 - p) for p in range(t)], dtype=np.int32)
    return col_tuples, col_to_ct, col_to_pos, powers


@njit(cache=True)
def eval_cell_delta(A, cov, r, c, new_v, t, v, col_tuples, col_to_ct, col_to_pos, powers):
    old_v = A[r, c]
    if old_v == new_v:
        return 0
    ct_list = col_to_ct[c]
    pos_list = col_to_pos[c]
    m = len(ct_list)
    delta = 0
    for i in range(m):
        ct_idx = ct_list[i]
        p = pos_list[i]
        # Compute base value tuple index
        val_old = 0
        for j in range(t):
            val_old += A[r, col_tuples[ct_idx, j]] * powers[j]
        val_new = val_old + (new_v - old_v) * powers[p]
        if cov[ct_idx, val_old] == 1:
            delta += 1
        if cov[ct_idx, val_new] == 0:
            delta -= 1
    return delta


@njit(cache=True)
def apply_cell_change(A, cov, miss_list, miss_pos, num_miss, r, c, new_v, t, v, vt,
                      col_tuples, col_to_ct, col_to_pos, powers):
    old_v = A[r, c]
    if old_v == new_v:
        return num_miss
    ct_list = col_to_ct[c]
    pos_list = col_to_pos[c]
    m = len(ct_list)
    for i in range(m):
        ct_idx = ct_list[i]
        p = pos_list[i]
        val_old = 0
        for j in range(t):
            val_old += A[r, col_tuples[ct_idx, j]] * powers[j]
        val_new = val_old + (new_v - old_v) * powers[p]

        c_old = cov[ct_idx, val_old] - 1
        cov[ct_idx, val_old] = c_old
        if c_old == 0:
            # Became missing
            flat = ct_idx * vt + val_old
            miss_pos[flat] = num_miss
            miss_list[num_miss] = flat
            num_miss += 1

        c_new = cov[ct_idx, val_new] + 1
        cov[ct_idx, val_new] = c_new
        if c_new == 1:
            # No longer missing
            flat = ct_idx * vt + val_new
            pos = miss_pos[flat]
            num_miss -= 1
            last_flat = miss_list[num_miss]
            miss_list[pos] = last_flat
            miss_pos[last_flat] = pos
            miss_pos[flat] = -1

    A[r, c] = new_v
    return num_miss


@njit(cache=True)
def init_state(N, t, k, v, col_tuples, powers, seed):
    np.random.seed(seed)
    A = np.random.randint(0, v, size=(N, k)).astype(np.int32)
    # WLOG row 0 is all zeros
    for c in range(k):
        A[0, c] = 0
    num_ct = len(col_tuples)
    vt = v ** t
    cov = np.zeros((num_ct, vt), dtype=np.int32)
    for r in range(N):
        for ct_idx in range(num_ct):
            val = 0
            for j in range(t):
                val += A[r, col_tuples[ct_idx, j]] * powers[j]
            cov[ct_idx, val] += 1
    miss_list = np.empty(num_ct * vt, dtype=np.int32)
    miss_pos = np.full(num_ct * vt, -1, dtype=np.int32)
    num_miss = 0
    for ct_idx in range(num_ct):
        for val in range(vt):
            if cov[ct_idx, val] == 0:
                flat = ct_idx * vt + val
                miss_pos[flat] = num_miss
                miss_list[num_miss] = flat
                num_miss += 1
    return A, cov, miss_list, miss_pos, num_miss


@njit(cache=True)
def run_tabu(N, t, k, v, col_tuples, col_to_ct, col_to_pos, powers,
             max_steps, tenure_min, tenure_max, seed, noise_prob):
    A, cov, miss_list, miss_pos, num_miss = init_state(N, t, k, v, col_tuples, powers, seed)
    best_miss = num_miss
    best_A = A.copy()
    if num_miss == 0:
        return 0, best_A, 0

    vt = v ** t
    tabu = np.zeros((N, k, v), dtype=np.int64)
    # Buffers for candidate moves
    cand_r = np.empty(N * t, dtype=np.int32)
    cand_c = np.empty(N * t, dtype=np.int32)
    cand_v = np.empty(N * t, dtype=np.int32)
    target_vals = np.empty(t, dtype=np.int32)

    for step in range(1, max_steps + 1):
        # Pick random missing tuple
        m_idx = np.random.randint(0, num_miss)
        flat = miss_list[m_idx]
        ct_idx = flat // vt
        rem = flat - ct_idx * vt
        for j in range(t):
            target_vals[j] = rem // powers[j]
            rem -= target_vals[j] * powers[j]

        # Collect all 1-cell moves (r, c, new_v) that cover (ct_idx, target_vals)
        # Skip row 0 (WLOG fixed all-0)
        n_cand = 0
        for r in range(1, N):
            mismatches = 0
            miss_j = -1
            for j in range(t):
                c = col_tuples[ct_idx, j]
                if A[r, c] != target_vals[j]:
                    mismatches += 1
                    miss_j = j
                    if mismatches > 1:
                        break
            if mismatches == 1:
                cand_r[n_cand] = r
                cand_c[n_cand] = col_tuples[ct_idx, miss_j]
                cand_v[n_cand] = target_vals[miss_j]
                n_cand += 1

        if n_cand == 0:
            # Fallback: pick row with minimum mismatches (usually 2) and flip one mismatched cell
            best_mm = t + 1
            for r in range(1, N):
                mm = 0
                for j in range(t):
                    if A[r, col_tuples[ct_idx, j]] != target_vals[j]:
                        mm += 1
                if mm < best_mm:
                    best_mm = mm
            for r in range(1, N):
                mm = 0
                for j in range(t):
                    if A[r, col_tuples[ct_idx, j]] != target_vals[j]:
                        mm += 1
                if mm == best_mm:
                    for j in range(t):
                        c = col_tuples[ct_idx, j]
                        if A[r, c] != target_vals[j]:
                            cand_r[n_cand] = r
                            cand_c[n_cand] = c
                            cand_v[n_cand] = target_vals[j]
                            n_cand += 1

        if np.random.random() < noise_prob:
            # Random walk move among candidates
            pick = np.random.randint(0, n_cand)
            br, bc, bv = cand_r[pick], cand_c[pick], cand_v[pick]
        else:
            best_delta = 1000000000
            ties = 0
            br, bc, bv = cand_r[0], cand_c[0], cand_v[0]
            for idx in range(n_cand):
                r = cand_r[idx]
                c = cand_c[idx]
                nv = cand_v[idx]
                d = eval_cell_delta(A, cov, r, c, nv, t, v, col_tuples, col_to_ct, col_to_pos, powers)
                is_tabu = tabu[r, c, nv] > step
                if is_tabu and (num_miss + d >= best_miss):
                    continue
                if d < best_delta:
                    best_delta = d
                    br, bc, bv = r, c, nv
                    ties = 1
                elif d == best_delta:
                    ties += 1
                    if np.random.randint(0, ties) == 0:
                        br, bc, bv = r, c, nv
            if best_delta == 1000000000:
                # All tabu: pick random candidate
                pick = np.random.randint(0, n_cand)
                br, bc, bv = cand_r[pick], cand_c[pick], cand_v[pick]

        old_v = A[br, bc]
        num_miss = apply_cell_change(A, cov, miss_list, miss_pos, num_miss, br, bc, bv,
                                     t, v, vt, col_tuples, col_to_ct, col_to_pos, powers)
        tenure = np.random.randint(tenure_min, tenure_max + 1)
        tabu[br, bc, old_v] = step + tenure

        if num_miss < best_miss:
            best_miss = num_miss
            best_A = A.copy()
            if best_miss == 0:
                return 0, best_A, step

    return best_miss, best_A, max_steps


@njit(cache=True)
def run_sa(N, t, k, v, col_tuples, col_to_ct, col_to_pos, powers,
           max_steps, T_start, T_end, seed):
    A, cov, miss_list, miss_pos, num_miss = init_state(N, t, k, v, col_tuples, powers, seed)
    best_miss = num_miss
    best_A = A.copy()
    if num_miss == 0:
        return 0, best_A, 0

    vt = v ** t
    cand_r = np.empty(N * t, dtype=np.int32)
    cand_c = np.empty(N * t, dtype=np.int32)
    cand_v = np.empty(N * t, dtype=np.int32)
    target_vals = np.empty(t, dtype=np.int32)

    # Geometric cooling with periodic reheat if stuck
    cool = (T_end / T_start) ** (1.0 / max_steps)
    T = T_start

    for step in range(1, max_steps + 1):
        m_idx = np.random.randint(0, num_miss)
        flat = miss_list[m_idx]
        ct_idx = flat // vt
        rem = flat - ct_idx * vt
        for j in range(t):
            target_vals[j] = rem // powers[j]
            rem -= target_vals[j] * powers[j]

        n_cand = 0
        for r in range(1, N):
            mismatches = 0
            miss_j = -1
            for j in range(t):
                c = col_tuples[ct_idx, j]
                if A[r, c] != target_vals[j]:
                    mismatches += 1
                    miss_j = j
                    if mismatches > 1:
                        break
            if mismatches == 1:
                cand_r[n_cand] = r
                cand_c[n_cand] = col_tuples[ct_idx, miss_j]
                cand_v[n_cand] = target_vals[miss_j]
                n_cand += 1

        if n_cand == 0:
            r = np.random.randint(1, N)
            for j in range(t):
                c = col_tuples[ct_idx, j]
                if A[r, c] != target_vals[j]:
                    cand_r[n_cand] = r
                    cand_c[n_cand] = c
                    cand_v[n_cand] = target_vals[j]
                    n_cand += 1

        pick = np.random.randint(0, n_cand)
        br, bc, bv = cand_r[pick], cand_c[pick], cand_v[pick]
        d = eval_cell_delta(A, cov, br, bc, bv, t, v, col_tuples, col_to_ct, col_to_pos, powers)

        if d <= 0 or np.random.random() < math.exp(-d / T):
            num_miss = apply_cell_change(A, cov, miss_list, miss_pos, num_miss, br, bc, bv,
                                         t, v, vt, col_tuples, col_to_ct, col_to_pos, powers)
            if num_miss < best_miss:
                best_miss = num_miss
                best_A = A.copy()
                if best_miss == 0:
                    return 0, best_A, step

        T *= cool

    return best_miss, best_A, max_steps


def worker_fn(args):
    wid, mode, N, t, k, v, max_steps, seed, p1, p2, p3 = args
    col_tuples, col_to_ct, col_to_pos, powers = build_structures(t, k, v)
    t0 = time.time()
    if mode == "tabu":
        best_miss, best_A, steps = run_tabu(
            N, t, k, v, col_tuples, col_to_ct, col_to_pos, powers,
            max_steps, int(p1), int(p2), seed, float(p3)
        )
    else:
        best_miss, best_A, steps = run_sa(
            N, t, k, v, col_tuples, col_to_ct, col_to_pos, powers,
            max_steps, float(p1), float(p2), seed
        )
    dt = time.time() - t0
    return wid, mode, best_miss, steps, dt, best_A


def verify_exact(A, t, v):
    N, k = A.shape
    vt = v ** t
    powers = [v ** (t - 1 - p) for p in range(t)]
    for cols in itertools.combinations(range(k), t):
        seen = set()
        for r in range(N):
            val = 0
            for j in range(t):
                val += int(A[r, cols[j]]) * powers[j]
            seen.add(val)
        if len(seen) < vt:
            return False, (cols, vt - len(seen))
    return True, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--N", type=int, required=True)
    ap.add_argument("--t", type=int, required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--v", type=int, required=True)
    ap.add_argument("--steps", type=int, default=200000)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--seed", type=int, default=1000)
    ap.add_argument("--out", type=str, default="")
    args = ap.parse_args()

    # Warm up JIT in main process so workers load from cache cleanly
    ct, c2ct, c2p, pw = build_structures(args.t, args.k, args.v)
    run_tabu(args.N, args.t, args.k, args.v, ct, c2ct, c2p, pw, 10, 3, 8, 1, 0.02)
    run_sa(args.N, args.t, args.k, args.v, ct, c2ct, c2p, pw, 10, 1.0, 0.1, 1)

    tasks = []
    for w in range(args.workers):
        if w < args.workers * 3 // 4:
            # Focused Tabu (Nurmela-style) with diverse tenures (zero noise!)
            tmin = 2 + (w % 4) * 3
            tmax = tmin + 4 + (w // 4) * 5
            noise = 0.0
            tasks.append((w, "tabu", args.N, args.t, args.k, args.v, args.steps, args.seed + w, tmin, tmax, noise))
        else:
            # Focused SA with diverse cooling
            T0 = [2.0, 1.5, 1.0, 0.8][w % 4]
            T1 = [0.08, 0.12, 0.15, 0.20][w % 4]
            tasks.append((w, "sa", args.N, args.t, args.k, args.v, args.steps * 10, args.seed + w, T0, T1, 0.0))

    t0 = time.time()
    best_overall = 10**9
    best_arr = None
    with Pool(processes=args.workers) as pool:
        for wid, mode, bm, steps, dt, arr in pool.imap_unordered(worker_fn, tasks):
            if bm < best_overall:
                best_overall = bm
                best_arr = arr
            if bm == 0:
                print(f"HIT! worker={wid} ({mode}) steps={steps} dt={dt:.1f}s")
                ok, info = verify_exact(arr, args.t, args.v)
                print(f"EXACT VERIFY: {ok} {info}")
                if ok and args.out:
                    np.savetxt(args.out, arr, fmt="%d")
                    print(f"Saved to {args.out}")
                pool.terminate()
                break
            else:
                print(f"  w={wid:2d} ({mode:4s}): best_miss={bm:3d} ({steps} steps, {dt:.1f}s)")
    print(f"DONE CA({args.N}; {args.t}, {args.k}, {args.v}) | best_miss={best_overall} | wall={time.time()-t0:.1f}s")
    if best_overall > 0 and args.out and best_arr is not None:
        np.savetxt(args.out + f".miss{best_overall}", best_arr, fmt="%d")


if __name__ == "__main__":
    main()
