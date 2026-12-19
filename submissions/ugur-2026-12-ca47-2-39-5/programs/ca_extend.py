import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
import math
import argparse
import itertools
import numpy as np
from numba import njit
from multiprocessing import Pool

from ca_solver import build_structures, eval_cell_delta, apply_cell_change, verify_exact


def load_array(path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            if len(parts) == 1 and len(s) > 1 and s.isdigit():
                rows.append([int(ch) for ch in s])
            else:
                rows.append([int(x) for x in parts])
    return np.array(rows, dtype=np.int32)


def make_seed_array(B, add_rows, add_cols, v, rng):
    N0, k0 = B.shape
    N = N0 + add_rows
    k = k0 + add_cols
    A = np.empty((N, k), dtype=np.int32)
    A[:N0, :k0] = B
    if add_rows > 0:
        A[N0:, :k0] = rng.integers(0, v, size=(add_rows, k0), dtype=np.int32)
    if add_cols > 0:
        # Balanced random init for new columns
        for c in range(k0, k):
            col = np.array([i % v for i in range(N)], dtype=np.int32)
            rng.shuffle(col)
            A[:, c] = col
    return A


@njit(cache=True)
def build_cov_state(A, t, v, col_tuples, powers):
    N = A.shape[0]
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
    return cov, miss_list, miss_pos, num_miss


@njit(cache=True)
def run_ext_tabu(A_init, t, k, v, col_tuples, col_to_ct, col_to_pos, powers,
                 max_steps, tmin, tmax, seed):
    np.random.seed(seed)
    A = A_init.copy()
    N = A.shape[0]
    vt = v ** t
    cov, miss_list, miss_pos, num_miss = build_cov_state(A, t, v, col_tuples, powers)
    best_miss = num_miss
    best_A = A.copy()
    if num_miss == 0:
        return 0, best_A, 0

    tabu = np.zeros((N, k, v), dtype=np.int64)
    cand_r = np.empty(N * t, dtype=np.int32)
    cand_c = np.empty(N * t, dtype=np.int32)
    cand_v = np.empty(N * t, dtype=np.int32)
    target_vals = np.empty(t, dtype=np.int32)

    for step in range(1, max_steps + 1):
        m_idx = np.random.randint(0, num_miss)
        flat = miss_list[m_idx]
        ct_idx = flat // vt
        rem = flat - ct_idx * vt
        for j in range(t):
            target_vals[j] = rem // powers[j]
            rem -= target_vals[j] * powers[j]

        n_cand = 0
        for r in range(N):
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
            r = np.random.randint(0, N)
            for j in range(t):
                c = col_tuples[ct_idx, j]
                if A[r, c] != target_vals[j]:
                    cand_r[n_cand] = r
                    cand_c[n_cand] = c
                    cand_v[n_cand] = target_vals[j]
                    n_cand += 1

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
            pick = np.random.randint(0, n_cand)
            br, bc, bv = cand_r[pick], cand_c[pick], cand_v[pick]

        old_v = A[br, bc]
        num_miss = apply_cell_change(A, cov, miss_list, miss_pos, num_miss, br, bc, bv,
                                     t, v, vt, col_tuples, col_to_ct, col_to_pos, powers)
        tabu[br, bc, old_v] = step + np.random.randint(tmin, tmax + 1)

        if num_miss < best_miss:
            best_miss = num_miss
            best_A = A.copy()
            if best_miss == 0:
                return 0, best_A, step

    return best_miss, best_A, max_steps


@njit(cache=True)
def run_ext_sa(A_init, t, k, v, col_tuples, col_to_ct, col_to_pos, powers,
               max_steps, T_start, T_end, seed):
    np.random.seed(seed)
    A = A_init.copy()
    N = A.shape[0]
    vt = v ** t
    cov, miss_list, miss_pos, num_miss = build_cov_state(A, t, v, col_tuples, powers)
    best_miss = num_miss
    best_A = A.copy()
    if num_miss == 0:
        return 0, best_A, 0

    cand_r = np.empty(N * t, dtype=np.int32)
    cand_c = np.empty(N * t, dtype=np.int32)
    cand_v = np.empty(N * t, dtype=np.int32)
    target_vals = np.empty(t, dtype=np.int32)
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
        for r in range(N):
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
            r = np.random.randint(0, N)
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
    wid, mode, B, add_rows, add_cols, t, v, max_steps, seed, p1, p2 = args
    rng = np.random.default_rng(seed)
    A_init = make_seed_array(B, add_rows, add_cols, v, rng)
    k = A_init.shape[1]
    ct, c2ct, c2p, pw = build_structures(t, k, v)
    t0 = time.time()
    if mode == "tabu":
        bm, bA, steps = run_ext_tabu(A_init, t, k, v, ct, c2ct, c2p, pw, max_steps, int(p1), int(p2), seed)
    else:
        bm, bA, steps = run_ext_sa(A_init, t, k, v, ct, c2ct, c2p, pw, max_steps, float(p1), float(p2), seed)
    return wid, mode, bm, steps, time.time() - t0, bA


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", type=str, required=True)
    ap.add_argument("--add-rows", type=int, default=0)
    ap.add_argument("--add-cols", type=int, default=1)
    ap.add_argument("--t", type=int, required=True)
    ap.add_argument("--v", type=int, required=True)
    ap.add_argument("--steps", type=int, default=300000)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--seed", type=int, default=50000)
    ap.add_argument("--out", type=str, default="")
    args = ap.parse_args()

    B = load_array(args.base)
    N = B.shape[0] + args.add_rows
    k = B.shape[1] + args.add_cols
    print(f"Extending {args.base} ({B.shape[0]}x{B.shape[1]}) -> CA({N}; {args.t}, {k}, {args.v})")

    # Warm up JIT
    rng0 = np.random.default_rng(1)
    A0 = make_seed_array(B, args.add_rows, args.add_cols, args.v, rng0)
    ct, c2ct, c2p, pw = build_structures(args.t, k, args.v)
    run_ext_tabu(A0, args.t, k, args.v, ct, c2ct, c2p, pw, 10, 3, 8, 1)
    run_ext_sa(A0, args.t, k, args.v, ct, c2ct, c2p, pw, 10, 0.8, 0.1, 1)

    tasks = []
    for w in range(args.workers):
        if w < 12:
            # Ultra-low-tenure focused Tabu
            tmin = 1 + (w % 4)
            tmax = tmin + 2 + (w // 4) * 2
            tasks.append((w, "tabu", B, args.add_rows, args.add_cols, args.t, args.v, args.steps, args.seed + w, tmin, tmax))
        else:
            # Low-temp slow-cooling focused SA
            idx = w - 12
            T0 = [0.35, 0.50, 0.65, 0.80][idx]
            T1 = [0.03, 0.05, 0.07, 0.08][idx]
            tasks.append((w, "sa", B, args.add_rows, args.add_cols, args.t, args.v, args.steps * 15, args.seed + w, T0, T1))

    t0 = time.time()
    best_all = 10**9
    best_arr = None
    with Pool(args.workers) as pool:
        for wid, mode, bm, steps, dt, bA in pool.imap_unordered(worker_fn, tasks):
            if bm < best_all:
                best_all = bm
                best_arr = bA
            if bm == 0:
                print(f"HIT worker={wid} ({mode}) steps={steps} dt={dt:.1f}s")
                ok, info = verify_exact(bA, args.t, args.v)
                print(f"EXACT VERIFY: {ok} {info}")
                if ok and args.out:
                    np.savetxt(args.out, bA, fmt="%d")
                    print(f"Saved to {args.out}")
                pool.terminate()
                break
            else:
                print(f"  w={wid:2d} ({mode:4s}): best_miss={bm:3d} ({steps} steps, {dt:.1f}s)")
    print(f"DONE EXT CA({N}; {args.t}, {k}, {args.v}) | best_miss={best_all} | wall={time.time()-t0:.1f}s")
    if best_all > 0 and args.out and best_arr is not None:
        np.savetxt(args.out + f".miss{best_all}", best_arr, fmt="%d")


if __name__ == "__main__":
    main()
