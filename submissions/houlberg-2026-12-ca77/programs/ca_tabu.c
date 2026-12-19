#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <math.h>

/*
 * High-Speed Covering Array CA(N; t, k, v) Solver v2
 * (Simulated Annealing + Tabu Hybrid, with Row-Deletion & Column-Extension Warm Start)
 *
 * Supports:
 *   - From-scratch balanced SA/Tabu search
 *   - Row-deletion warm start: --init <file> (when file has N_in > N rows, greedily drops
 *     minimum-damage rows down to N, then repairs!)
 *   - Column-extension warm start: --init <file> (when file has k_in < k cols, adds new
 *     columns initialized greedily to minimize uncovered tuples, then optimizes!)
 *   - Adaptive Simulated Annealing with reheating + targeted uncovered-tuple moves (both
 *     exact t-1 match moves AND general mismatch moves) + short tabu memory.
 *   - Built-in independent from-scratch exhaustive verification before writing any hit.
 */

static uint64_t rng_state;
static inline uint64_t rng_next(void) {
    uint64_t z = (rng_state += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}
static inline int rng_int(int bound) {
    return (int)(rng_next() % (uint64_t)bound);
}
static inline double rng_dbl(void) {
    return (double)(rng_next() >> 11) * (1.0 / 9007199254740992.0);
}

typedef struct {
    int N, t, k, v;
    int vt;
    int n_combs;
    int n_per_col;
    int total_tuples;
    uint8_t *A;
    uint16_t *cov;
    int *uncov_list;
    int *uncov_pos;
    int n_uncov;
    int *comb_cols;
    int *col_combs;
    int *col_pos_in_comb;
    int *col_stride;
    int pow_v[5];
} CAState;

static inline void uncov_add(CAState *S, int gid) {
    int pos = S->n_uncov++;
    S->uncov_list[pos] = gid;
    S->uncov_pos[gid] = pos;
}

static inline void uncov_del(CAState *S, int gid) {
    int pos = S->uncov_pos[gid];
    int last_pos = --S->n_uncov;
    if (pos != last_pos) {
        int last_gid = S->uncov_list[last_pos];
        S->uncov_list[pos] = last_gid;
        S->uncov_pos[last_gid] = pos;
    }
    S->uncov_pos[gid] = -1;
}

static int binom(int n, int r) {
    if (r < 0 || r > n) return 0;
    long long res = 1;
    for (int i = 1; i <= r; i++) res = res * (n - r + i) / i;
    return (int)res;
}

static void init_state(CAState *S, int N, int t, int k, int v) {
    memset(S, 0, sizeof(*S));
    S->N = N; S->t = t; S->k = k; S->v = v;
    S->pow_v[0] = 1;
    for (int i = 1; i <= 4; i++) S->pow_v[i] = S->pow_v[i - 1] * v;
    S->vt = S->pow_v[t];
    S->n_combs = binom(k, t);
    S->n_per_col = binom(k - 1, t - 1);
    S->total_tuples = S->n_combs * S->vt;

    S->A = calloc((size_t)N * k, 1);
    S->cov = calloc((size_t)S->total_tuples, sizeof(uint16_t));
    S->uncov_list = malloc((size_t)S->total_tuples * sizeof(int));
    S->uncov_pos = malloc((size_t)S->total_tuples * sizeof(int));
    S->comb_cols = malloc((size_t)S->n_combs * 4 * sizeof(int));
    S->col_combs = malloc((size_t)k * S->n_per_col * sizeof(int));
    S->col_pos_in_comb = malloc((size_t)k * S->n_per_col * sizeof(int));
    S->col_stride = malloc((size_t)k * S->n_per_col * sizeof(int));

    int *col_fill = calloc((size_t)k, sizeof(int));
    int cid = 0;
    if (t == 2) {
        for (int c0 = 0; c0 < k; c0++)
            for (int c1 = c0 + 1; c1 < k; c1++) {
                int *cc = &S->comb_cols[cid * 4];
                cc[0] = c0; cc[1] = c1;
                for (int p = 0; p < 2; p++) {
                    int c = cc[p], idx = c * S->n_per_col + col_fill[c]++;
                    S->col_combs[idx] = cid; S->col_pos_in_comb[idx] = p; S->col_stride[idx] = S->pow_v[1 - p];
                }
                cid++;
            }
    } else if (t == 3) {
        for (int c0 = 0; c0 < k; c0++)
            for (int c1 = c0 + 1; c1 < k; c1++)
                for (int c2 = c1 + 1; c2 < k; c2++) {
                    int *cc = &S->comb_cols[cid * 4];
                    cc[0] = c0; cc[1] = c1; cc[2] = c2;
                    for (int p = 0; p < 3; p++) {
                        int c = cc[p], idx = c * S->n_per_col + col_fill[c]++;
                        S->col_combs[idx] = cid; S->col_pos_in_comb[idx] = p; S->col_stride[idx] = S->pow_v[2 - p];
                    }
                    cid++;
                }
    } else if (t == 4) {
        for (int c0 = 0; c0 < k; c0++)
            for (int c1 = c0 + 1; c1 < k; c1++)
                for (int c2 = c1 + 1; c2 < k; c2++)
                    for (int c3 = c2 + 1; c3 < k; c3++) {
                        int *cc = &S->comb_cols[cid * 4];
                        cc[0] = c0; cc[1] = c1; cc[2] = c2; cc[3] = c3;
                        for (int p = 0; p < 4; p++) {
                            int c = cc[p], idx = c * S->n_per_col + col_fill[c]++;
                            S->col_combs[idx] = cid; S->col_pos_in_comb[idx] = p; S->col_stride[idx] = S->pow_v[3 - p];
                        }
                        cid++;
                    }
    } else {
        fprintf(stderr, "Unsupported t=%d\n", t);
        exit(1);
    }
    free(col_fill);
}

static void rebuild_coverage(CAState *S) {
    memset(S->cov, 0, (size_t)S->total_tuples * sizeof(uint16_t));
    int N = S->N, k = S->k, t = S->t, v = S->v, vt = S->vt;
    for (int r = 0; r < N; r++) {
        const uint8_t *row = &S->A[r * k];
        for (int cid = 0; cid < S->n_combs; cid++) {
            const int *cc = &S->comb_cols[cid * 4];
            int tid = 0;
            if (t == 2) tid = row[cc[0]] * v + row[cc[1]];
            else if (t == 3) tid = (row[cc[0]] * v + row[cc[1]]) * v + row[cc[2]];
            else tid = ((row[cc[0]] * v + row[cc[1]]) * v + row[cc[2]]) * v + row[cc[3]];
            S->cov[cid * vt + tid]++;
        }
    }
    S->n_uncov = 0;
    for (int gid = 0; gid < S->total_tuples; gid++) {
        if (S->cov[gid] == 0) uncov_add(S, gid);
        else S->uncov_pos[gid] = -1;
    }
}

static inline int eval_delta(const CAState *S, int r, int c, uint8_t new_val) {
    const uint8_t *row = &S->A[r * S->k];
    uint8_t old_val = row[c];
    if (old_val == new_val) return 0;
    int diff = (int)new_val - (int)old_val;
    int t = S->t, v = S->v, vt = S->vt;
    int base_idx = c * S->n_per_col;
    int np = S->n_per_col;
    const int *ccombs = &S->col_combs[base_idx];
    const int *cstr = &S->col_stride[base_idx];
    const uint16_t *cov = S->cov;
    int delta = 0;
    if (t == 2) {
        for (int i = 0; i < np; i++) {
            int cid = ccombs[i]; const int *cc = &S->comb_cols[cid * 4];
            int old_tid = row[cc[0]] * v + row[cc[1]];
            int new_tid = old_tid + diff * cstr[i];
            int b = cid * vt;
            if (cov[b + old_tid] == 1) delta++;
            if (cov[b + new_tid] == 0) delta--;
        }
    } else if (t == 3) {
        for (int i = 0; i < np; i++) {
            int cid = ccombs[i]; const int *cc = &S->comb_cols[cid * 4];
            int old_tid = (row[cc[0]] * v + row[cc[1]]) * v + row[cc[2]];
            int new_tid = old_tid + diff * cstr[i];
            int b = cid * vt;
            if (cov[b + old_tid] == 1) delta++;
            if (cov[b + new_tid] == 0) delta--;
        }
    } else {
        for (int i = 0; i < np; i++) {
            int cid = ccombs[i]; const int *cc = &S->comb_cols[cid * 4];
            int old_tid = ((row[cc[0]] * v + row[cc[1]]) * v + row[cc[2]]) * v + row[cc[3]];
            int new_tid = old_tid + diff * cstr[i];
            int b = cid * vt;
            if (cov[b + old_tid] == 1) delta++;
            if (cov[b + new_tid] == 0) delta--;
        }
    }
    return delta;
}

static void apply_move(CAState *S, int r, int c, uint8_t new_val) {
    uint8_t *row = &S->A[r * S->k];
    uint8_t old_val = row[c];
    if (old_val == new_val) return;
    int diff = (int)new_val - (int)old_val;
    int t = S->t, v = S->v, vt = S->vt;
    int base_idx = c * S->n_per_col;
    int np = S->n_per_col;
    const int *ccombs = &S->col_combs[base_idx];
    const int *cstr = &S->col_stride[base_idx];
    for (int i = 0; i < np; i++) {
        int cid = ccombs[i]; const int *cc = &S->comb_cols[cid * 4];
        int old_tid;
        if (t == 2) old_tid = row[cc[0]] * v + row[cc[1]];
        else if (t == 3) old_tid = (row[cc[0]] * v + row[cc[1]]) * v + row[cc[2]];
        else old_tid = ((row[cc[0]] * v + row[cc[1]]) * v + row[cc[2]]) * v + row[cc[3]];
        int new_tid = old_tid + diff * cstr[i];
        int old_gid = cid * vt + old_tid;
        int new_gid = cid * vt + new_tid;
        if (--S->cov[old_gid] == 0) uncov_add(S, old_gid);
        if (S->cov[new_gid]++ == 0) uncov_del(S, new_gid);
    }
    row[c] = new_val;
}

/* Load seed array from file; handles row deletion (N_in > N) and col extension (k_in < k) */
typedef struct {
    int N_in, k_in;
    uint8_t *data;
} SeedArray;

static int load_seed_file(const char *path, int v, SeedArray *out) {
    FILE *fp = fopen(path, "r");
    if (!fp) return 0;
    int cap_r = 256, nr = 0, nc = -1;
    uint8_t *buf = NULL;
    char line[4096];
    while (fgets(line, sizeof(line), fp)) {
        int vals[256], cnt = 0;
        char *p = line;
        while (*p) {
            while (*p == ' ' || *p == '\t' || *p == ',' || *p == '\r' || *p == '\n') p++;
            if (!*p) break;
            if (*p == '-' || *p == '*' || *p == 'x' || *p == 'X') {
                vals[cnt++] = rng_int(v);
                while (*p && *p != ' ' && *p != '\t' && *p != ',' && *p != '\r' && *p != '\n') p++;
            } else {
                char *endp;
                long x = strtol(p, &endp, 10);
                if (endp == p) break;
                vals[cnt++] = (int)((x >= 0 && x < v) ? x : rng_int(v));
                p = endp;
            }
        }
        if (cnt == 0) continue;
        if (nc < 0) {
            nc = cnt;
            buf = malloc((size_t)cap_r * nc);
        }
        if (cnt != nc) continue;
        if (nr >= cap_r) {
            cap_r *= 2;
            buf = realloc(buf, (size_t)cap_r * nc);
        }
        for (int c = 0; c < nc; c++) buf[nr * nc + c] = (uint8_t)vals[c];
        nr++;
    }
    fclose(fp);
    if (nr <= 0 || nc <= 0) { free(buf); return 0; }
    out->N_in = nr; out->k_in = nc; out->data = buf;
    return 1;
}

static void init_from_seed(CAState *S, const SeedArray *seed, int restart_idx) {
    int N = S->N, k = S->k, v = S->v;
    /* Random subset/order of rows if N_in >= N, preferring dropping a random low-damage row */
    int *row_idx = malloc((size_t)seed->N_in * sizeof(int));
    for (int i = 0; i < seed->N_in; i++) row_idx[i] = i;
    if (seed->N_in > N) {
        /* Pick random distinct rows to drop (varied per restart!) */
        int n_drop = seed->N_in - N;
        /* On restart 1, evaluate every single row drop if n_drop == 1! */
        if (n_drop == 1 && seed->k_in >= k && restart_idx == 1) {
            /* Compute row damage quickly by putting all rows except r_drop */
            int best_drop = 0, best_u = 1000000000;
            for (int dr = 0; dr < seed->N_in; dr++) {
                int out_r = 0;
                for (int r = 0; r < seed->N_in; r++) {
                    if (r == dr) continue;
                    memcpy(&S->A[out_r * k], &seed->data[r * seed->k_in], (size_t)k);
                    out_r++;
                }
                rebuild_coverage(S);
                if (S->n_uncov < best_u) { best_u = S->n_uncov; best_drop = dr; }
            }
            int out_r = 0;
            for (int r = 0; r < seed->N_in; r++) {
                if (r == best_drop) continue;
                memcpy(&S->A[out_r * k], &seed->data[r * seed->k_in], (size_t)k);
                out_r++;
            }
            rebuild_coverage(S);
            free(row_idx);
            return;
        } else {
            /* Shuffle row_idx and take first N */
            for (int i = seed->N_in - 1; i > 0; i--) {
                int j = rng_int(i + 1);
                int tmp = row_idx[i]; row_idx[i] = row_idx[j]; row_idx[j] = tmp;
            }
        }
    }
    int copy_r = (seed->N_in < N) ? seed->N_in : N;
    int copy_c = (seed->k_in < k) ? seed->k_in : k;
    for (int r = 0; r < copy_r; r++) {
        memcpy(&S->A[r * k], &seed->data[row_idx[r] * seed->k_in], (size_t)copy_c);
        for (int c = copy_c; c < k; c++) S->A[r * k + c] = (uint8_t)rng_int(v);
    }
    for (int r = copy_r; r < N; r++) {
        for (int c = 0; c < k; c++) S->A[r * k + c] = (uint8_t)rng_int(v);
    }
    /* Perturb a small fraction on restarts > 1 for diversity */
    if (restart_idx > 1 && copy_c == k) {
        int pert = (N * k) / 40 + 2;
        for (int p = 0; p < pert; p++) {
            int r = rng_int(N), c = rng_int(k);
            S->A[r * k + c] = (uint8_t)rng_int(v);
        }
    }
    rebuild_coverage(S);
    /* If column-extension (copy_c < k), do 2 fast greedy passes on the new columns first! */
    if (copy_c < k) {
        for (int pass = 0; pass < 3; pass++) {
            for (int c = copy_c; c < k; c++) {
                for (int r = 0; r < N; r++) {
                    int best_d = 0; uint8_t best_v = S->A[r * k + c];
                    for (uint8_t nv = 0; nv < (uint8_t)v; nv++) {
                        int d = eval_delta(S, r, c, nv);
                        if (d < best_d) { best_d = d; best_v = nv; }
                    }
                    if (best_v != S->A[r * k + c]) apply_move(S, r, c, best_v);
                }
            }
        }
    }
    free(row_idx);
}

static void init_random_balanced(CAState *S) {
    int N = S->N, k = S->k, v = S->v;
    for (int c = 0; c < k; c++) {
        for (int r = 0; r < N; r++) S->A[r * k + c] = (uint8_t)(r % v);
        for (int r = N - 1; r > 0; r--) {
            int j = rng_int(r + 1);
            uint8_t tmp = S->A[r * k + c]; S->A[r * k + c] = S->A[j * k + c]; S->A[j * k + c] = tmp;
        }
    }
    rebuild_coverage(S);
}

static int verify_from_scratch(const CAState *S) {
    int N = S->N, k = S->k, t = S->t, v = S->v, vt = S->vt;
    uint8_t *seen = malloc((size_t)vt);
    int missing = 0;
    for (int cid = 0; cid < S->n_combs; cid++) {
        memset(seen, 0, (size_t)vt);
        const int *cc = &S->comb_cols[cid * 4];
        for (int r = 0; r < N; r++) {
            const uint8_t *row = &S->A[r * k];
            int tid;
            if (t == 2) tid = row[cc[0]] * v + row[cc[1]];
            else if (t == 3) tid = (row[cc[0]] * v + row[cc[1]]) * v + row[cc[2]];
            else tid = ((row[cc[0]] * v + row[cc[1]]) * v + row[cc[2]]) * v + row[cc[3]];
            seen[tid] = 1;
        }
        for (int x = 0; x < vt; x++) if (!seen[x]) missing++;
    }
    free(seen);
    return missing;
}

static void save_array(const CAState *S, const char *path) {
    FILE *fp = fopen(path, "w");
    if (!fp) { perror("fopen"); return; }
    for (int r = 0; r < S->N; r++) {
        for (int c = 0; c < S->k; c++) {
            if (c) fputc(' ', fp);
            fprintf(fp, "%d", (int)S->A[r * S->k + c]);
        }
        fputc('\n', fp);
    }
    fclose(fp);
}

int main(int argc, char **argv) {
    if (argc < 7) {
        fprintf(stderr, "Usage: %s <N> <t> <k> <v> <max_seconds> <seed> [outfile] [--init seedfile]\n", argv[0]);
        return 1;
    }
    int N = atoi(argv[1]);
    int t = atoi(argv[2]);
    int k = atoi(argv[3]);
    int v = atoi(argv[4]);
    double max_sec = atof(argv[5]);
    uint64_t seed = strtoull(argv[6], NULL, 10);
    const char *outfile = (argc >= 8 && argv[7][0] != '-') ? argv[7] : "";
    const char *initfile = NULL;
    for (int i = 7; i < argc - 1; i++) {
        if (strcmp(argv[i], "--init") == 0) initfile = argv[i + 1];
    }
    rng_state = seed;

    CAState S;
    init_state(&S, N, t, k, v);

    SeedArray seed_arr = {0, 0, NULL};
    int has_seed = 0;
    if (initfile) {
        has_seed = load_seed_file(initfile, v, &seed_arr);
        if (!has_seed) { fprintf(stderr, "Failed to load --init %s\n", initfile); return 1; }
    }

    printf("CA SA+Tabu v2: CA(%d; t=%d, k=%d, v=%d) tuples=%d per_col=%d max_sec=%.1f seed=%llu init=%s\n",
           N, t, k, v, S.total_tuples, S.n_per_col, max_sec, (unsigned long long)seed,
           has_seed ? initfile : "random");
    fflush(stdout);

    struct timespec t0, tnow;
    clock_gettime(CLOCK_MONOTONIC, &t0);

    int global_best = S.total_tuples;
    uint64_t total_iters = 0;
    int restarts = 0;
    uint64_t *tabu = calloc((size_t)N * k * v, sizeof(uint64_t));
    int tabu_tenure = (N * k) / 14;
    if (tabu_tenure < 8) tabu_tenure = 8;
    if (tabu_tenure > 100) tabu_tenure = 100;

    /* SA temperature parameters (slow Torres-Jimenez cooling schedule!) */
    double T_init = (has_seed ? 1.5 : 3.5);
    double T_min = 0.06;
    int steps_per_temp = N * k * 8;
    if (steps_per_temp < 3000) steps_per_temp = 3000;
    if (steps_per_temp > 24000) steps_per_temp = 24000;
    double cool = 0.995;

    while (1) {
        clock_gettime(CLOCK_MONOTONIC, &tnow);
        double elapsed = (tnow.tv_sec - t0.tv_sec) + 1e-9 * (tnow.tv_nsec - t0.tv_nsec);
        if (elapsed >= max_sec) break;

        restarts++;
        if (has_seed) init_from_seed(&S, &seed_arr, restarts);
        else init_random_balanced(&S);
        memset(tabu, 0, (size_t)N * k * v * sizeof(uint64_t));

        if (S.n_uncov < global_best) {
            global_best = S.n_uncov;
            printf("[%.1fs] r=%d init uncov=%d\n", elapsed, restarts, global_best);
            fflush(stdout);
        }

        double T = has_seed ? ((S.n_uncov <= 10) ? 0.35 : ((S.n_uncov <= 40) ? 0.70 : 1.3)) : T_init;
        int run_best = S.n_uncov;
        uint64_t iter = 0, stagnant = 0;

        while (S.n_uncov > 0) {
            iter++;
            total_iters++;
            stagnant++;
            if ((iter & 4095ULL) == 0) {
                clock_gettime(CLOCK_MONOTONIC, &tnow);
                elapsed = (tnow.tv_sec - t0.tv_sec) + 1e-9 * (tnow.tv_nsec - t0.tv_nsec);
                if (elapsed >= max_sec) break;
            }
            if (iter % (uint64_t)steps_per_temp == 0) {
                T *= cool;
                if (T < T_min) {
                    /* Reheat once or restart if stagnant too long */
                    if (stagnant > (uint64_t)steps_per_temp * 450ULL) break;
                    T = (run_best <= 5) ? 0.30 : ((run_best <= 15) ? 0.55 : 1.1);
                }
            }

            /* 85% uncovered-tuple-focused move, 15% random cell move (critical for ergodicity!) */
            int r, c;
            uint8_t nv;
            if (rng_dbl() < 0.85) {
                int gid = S.uncov_list[rng_int(S.n_uncov)];
                int cid = gid / S.vt;
                int tid = gid % S.vt;
                const int *cc = &S.comb_cols[cid * 4];
                uint8_t vals[4];
                int tmp = tid;
                for (int p = t - 1; p >= 0; p--) { vals[p] = (uint8_t)(tmp % v); tmp /= v; }

                /* When close (n_uncov <= 40), scan ALL N rows for mism == 1 first (exact 1-cell repair)! */
                int best_r = -1, best_c = -1, best_d = 1000000000;
                uint8_t best_val = 0;
                int ties = 0;
                if (S.n_uncov <= 40) {
                    for (int rr = 0; rr < N; rr++) {
                        const uint8_t *row = &S.A[rr * k];
                        int mism = 0, mp = -1;
                        for (int p = 0; p < t; p++) {
                            if (row[cc[p]] != vals[p]) { mism++; mp = p; if (mism > 1) break; }
                        }
                        if (mism == 1) {
                            int cc_col = cc[mp];
                            uint8_t cand_v = vals[mp];
                            int d = eval_delta(&S, rr, cc_col, cand_v);
                            if (tabu[(size_t)(rr * k + cc_col) * v + cand_v] > iter && (S.n_uncov + d >= run_best)) continue;
                            if (d < best_d) { best_d = d; best_r = rr; best_c = cc_col; best_val = cand_v; ties = 1; }
                            else if (d == best_d && rng_int(++ties) == 0) { best_r = rr; best_c = cc_col; best_val = cand_v; }
                        }
                    }
                }
                if (best_r < 0) {
                    int tries = (S.n_uncov <= 40) ? 24 : 8;
                    for (int tr = 0; tr < tries; tr++) {
                        int rr = rng_int(N);
                        const uint8_t *row = &S.A[rr * k];
                        int mism_p[4], nm = 0;
                        for (int p = 0; p < t; p++) if (row[cc[p]] != vals[p]) mism_p[nm++] = p;
                        if (nm == 0) continue;
                        int chosen_p = mism_p[rng_int(nm)];
                        int cc_col = cc[chosen_p];
                        uint8_t cand_v = vals[chosen_p];
                        int d = eval_delta(&S, rr, cc_col, cand_v);
                        if (d < best_d || (d == best_d && nm == 1)) {
                            best_d = d; best_r = rr; best_c = cc_col; best_val = cand_v;
                            if (d < 0 && nm == 1) break;
                        }
                    }
                }
                if (best_r < 0) continue;
                r = best_r; c = best_c; nv = best_val;
                int delta = best_d;
                if (delta <= 0 || rng_dbl() < exp(-(double)delta / T)) {
                    uint8_t ov = S.A[r * k + c];
                    tabu[(size_t)(r * k + c) * v + ov] = iter + (uint64_t)(tabu_tenure + rng_int(9));
                    apply_move(&S, r, c, nv);
                }
            } else {
                r = rng_int(N);
                c = rng_int(k);
                uint8_t ov = S.A[r * k + c];
                nv = (uint8_t)((ov + 1 + rng_int(v - 1)) % v);
                int delta = eval_delta(&S, r, c, nv);
                if (delta <= 0 || rng_dbl() < exp(-(double)delta / T)) {
                    apply_move(&S, r, c, nv);
                }
            }

            if (S.n_uncov < run_best) {
                run_best = S.n_uncov;
                stagnant = 0;
                if (run_best < global_best) {
                    global_best = run_best;
                    clock_gettime(CLOCK_MONOTONIC, &tnow);
                    elapsed = (tnow.tv_sec - t0.tv_sec) + 1e-9 * (tnow.tv_nsec - t0.tv_nsec);
                    printf("[%.1fs] r=%d iter=%llu T=%.3f NEW BEST uncov=%d\n",
                           elapsed, restarts, (unsigned long long)total_iters, T, global_best);
                    fflush(stdout);
                }
            }
        }

        if (S.n_uncov == 0) {
            int check = verify_from_scratch(&S);
            clock_gettime(CLOCK_MONOTONIC, &tnow);
            elapsed = (tnow.tv_sec - t0.tv_sec) + 1e-9 * (tnow.tv_nsec - t0.tv_nsec);
            if (check == 0) {
                printf("HIT!! CERTIFIED CA(%d; t=%d, k=%d, v=%d) found in %.2fs (restarts=%d, iters=%llu)\n",
                       N, t, k, v, elapsed, restarts, (unsigned long long)total_iters);
                if (outfile && outfile[0]) {
                    save_array(&S, outfile);
                    printf("Saved to %s\n", outfile);
                }
                fflush(stdout);
                free(seed_arr.data);
                return 0;
            } else {
                fprintf(stderr, "ERROR: scratch check failed (%d missing)\n", check);
                free(seed_arr.data);
                return 3;
            }
        }
    }

    printf("Finished: restarts=%d total_iters=%llu global_best_uncov=%d\n",
           restarts, (unsigned long long)total_iters, global_best);
    free(seed_arr.data);
    return 2;
}
