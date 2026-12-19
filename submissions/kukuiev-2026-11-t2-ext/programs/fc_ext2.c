/* fc_ext2.c - High-Speed Multi-threaded Tabu Search Extender for strength-2 Covering Arrays.
 *
 * Pure POSIX C11 + pthreads, deterministic splitmix64 PRNG per thread (seed + tid).
 * Combines full uint16_t pair-counting (no N <= 255 limit!) with optional frozen-core
 * tracking (u_free < k0) for ultra-wide arrays, Nurmela-style cell tabu search,
 * 4-pass greedy-descent column initialization (newcol), and incremental perturbation kicks.
 *
 * Compile:
 *   cc -O3 -pthread -o fc_ext2 fc_ext2.c
 *
 * Usage:
 *   fc_ext2 N K_max v seed max_sec threads out_prefix init_file k0 [u_free] [ncoltry]
 */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#include <pthread.h>

typedef struct {
    uint64_t s;
} Rng;

static inline uint64_t rng_next(Rng *r) {
    uint64_t z = (r->s += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

static inline int rng_int(Rng *r, int n) {
    return (int)(rng_next(r) % (uint64_t)n);
}

static double wall_sec(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + 1e-9 * ts.tv_nsec;
}

static int g_N, g_K, g_V, g_VV, g_threads = 8;
static int g_k0 = 0, g_n0 = 0, g_k_frozen = 0, g_n_act = 0, g_ncoltry = 24;
static uint64_t g_seed = 1;
static double g_maxsec = 20.0;
static const char *g_outprefix = NULL;
static uint8_t *g_initA = NULL; /* g_n0 x g_k0 */

static volatile int g_stop = 0;
static pthread_mutex_t g_lock = PTHREAD_MUTEX_INITIALIZER;
static int g_best_k_saved = 0;

static void load_init(const char *path, int k0) {
    FILE *f = fopen(path, "r");
    if (!f) { perror(path); exit(2); }
    int cap_r = 2048, nr = 0;
    uint8_t *buf = malloc((size_t)cap_r * (size_t)k0);
    size_t line_cap = 131072;
    char *line = malloc(line_cap);
    while (fgets(line, (int)line_cap, f)) {
        int c = 0;
        char *p = line;
        while (*p) {
            while (*p == ' ' || *p == '\t' || *p == ',' || *p == '\r' || *p == '\n') p++;
            if (!*p) break;
            long val = strtol(p, &p, 10);
            if (c < k0) {
                if (nr >= cap_r) {
                    cap_r *= 2;
                    buf = realloc(buf, (size_t)cap_r * (size_t)k0);
                }
                buf[(size_t)nr * (size_t)k0 + (size_t)c] = (uint8_t)val;
            }
            c++;
        }
        if (c > 0) nr++;
    }
    free(line);
    fclose(f);

    int min_s = g_V + 10, max_s = -1;
    for (size_t i = 0; i < (size_t)nr * (size_t)k0; i++) {
        if (buf[i] < min_s) min_s = buf[i];
        if (buf[i] > max_s) max_s = buf[i];
    }
    if (min_s >= 1 && max_s == g_V) {
        for (size_t i = 0; i < (size_t)nr * (size_t)k0; i++) buf[i]--;
    }

    if (nr > g_N) nr = g_N;
    g_initA = buf;
    g_n0 = nr;
}

static void save_array(const char *path, const uint8_t *A, int N, int stride, int km) {
    FILE *f = fopen(path, "w");
    if (!f) { perror(path); return; }
    for (int r = 0; r < N; r++) {
        const uint8_t *row = A + (size_t)r * (size_t)stride;
        for (int c = 0; c < km; c++) {
            if (c) fputc(' ', f);
            fprintf(f, "%d", row[c]);
        }
        fputc('\n', f);
    }
    fclose(f);
}

typedef struct { int tid; } TArg;

static inline int64_t pair_id(int a, int b) {
    return (int64_t)(b - g_k_frozen) * (int64_t)g_K + (int64_t)a;
}

typedef struct {
    int N, K, V, VV, kf, KM;
    uint8_t *A;
    uint16_t *cnt;
    int32_t *pos;
    int64_t *ul;
    int64_t nu;
} WorkerCtx;

static inline void unc_add(WorkerCtx *w, int a, int b, int tup) {
    int64_t e = pair_id(a, b) * (int64_t)w->VV + (int64_t)tup;
    w->pos[e] = (int32_t)w->nu;
    w->ul[w->nu++] = (((int64_t)a * (int64_t)w->K + (int64_t)b) * (int64_t)w->VV + (int64_t)tup);
}

static inline void unc_del(WorkerCtx *w, int a, int b, int tup) {
    int64_t e = pair_id(a, b) * (int64_t)w->VV + (int64_t)tup;
    int32_t p = w->pos[e];
    int64_t last = w->ul[--w->nu];
    w->ul[p] = last;
    int64_t lt = last % w->VV, lp = last / w->VV;
    int la = (int)(lp / w->K), lb = (int)(lp % w->K);
    w->pos[pair_id(la, lb) * (int64_t)w->VV + lt] = p;
    w->pos[e] = -1;
}

static inline int cell_delta(const WorkerCtx *w, int r, int c, int nv) {
    const int K = w->K, V = w->V, VV = w->VV, kf = w->kf, KM = w->KM;
    const uint8_t *row = w->A + (size_t)r * (size_t)K;
    int ov = row[c];
    if (ov == nv) return 0;
    int d = 0;
    if (c >= kf) {
        const uint16_t *base = w->cnt + (size_t)(c - kf) * (size_t)K * (size_t)VV;
        const int o1 = ov * V, n1 = nv * V;
        for (int j = 0; j < KM; j++) {
            if (j == c) continue;
            const uint16_t *q = base + (size_t)j * (size_t)VV;
            int yj = row[j];
            d += (q[o1 + yj] == 1) - (q[n1 + yj] == 0);
        }
    } else {
        for (int j = kf; j < KM; j++) {
            const uint16_t *q = w->cnt + (size_t)(j - kf) * (size_t)K * (size_t)VV + (size_t)c * (size_t)VV;
            int yj = row[j];
            d += (q[yj * V + ov] == 1) - (q[yj * V + nv] == 0);
        }
    }
    return d;
}

static inline void cell_apply(WorkerCtx *w, int r, int c, int nv) {
    const int K = w->K, V = w->V, VV = w->VV, kf = w->kf, KM = w->KM;
    uint8_t *row = w->A + (size_t)r * (size_t)K;
    int ov = row[c];
    if (ov == nv) return;
    if (c >= kf) {
        uint16_t *base = w->cnt + (size_t)(c - kf) * (size_t)K * (size_t)VV;
        for (int j = 0; j < KM; j++) {
            if (j == c) continue;
            int yj = row[j];
            uint16_t *q = base + (size_t)j * (size_t)VV;
            int ca = c < j ? c : j, cb = c < j ? j : c;
            if (--q[ov * V + yj] == 0) unc_add(w, ca, cb, (c < j) ? (ov * V + yj) : (yj * V + ov));
            if (q[nv * V + yj]++ == 0) unc_del(w, ca, cb, (c < j) ? (nv * V + yj) : (yj * V + nv));
            if (j >= kf) {
                uint16_t *qt = w->cnt + (size_t)(j - kf) * (size_t)K * (size_t)VV + (size_t)c * (size_t)VV;
                qt[yj * V + ov]--;
                qt[yj * V + nv]++;
            }
        }
    } else {
        for (int j = kf; j < KM; j++) {
            int yj = row[j];
            uint16_t *q = w->cnt + (size_t)(j - kf) * (size_t)K * (size_t)VV + (size_t)c * (size_t)VV;
            if (--q[yj * V + ov] == 0) unc_add(w, c, j, ov * V + yj);
            if (q[yj * V + nv]++ == 0) unc_del(w, c, j, nv * V + yj);
        }
    }
    row[c] = (uint8_t)nv;
}

static void add_active_col(WorkerCtx *w) {
    const int N = w->N, K = w->K, V = w->V, VV = w->VV, kf = w->kf, c = w->KM;
    uint16_t *cnt_c = w->cnt + (size_t)(c - kf) * (size_t)K * (size_t)VV;
    memset(cnt_c, 0, (size_t)c * (size_t)VV * sizeof(uint16_t));
    for (int j = kf; j < c; j++) {
        memset(w->cnt + (size_t)(j - kf) * (size_t)K * (size_t)VV + (size_t)c * (size_t)VV,
               0, (size_t)VV * sizeof(uint16_t));
    }
    for (int r = 0; r < N; r++) {
        const uint8_t *row = w->A + (size_t)r * (size_t)K;
        int vc = row[c];
        for (int j = 0; j < c; j++) {
            int vj = row[j];
            cnt_c[(size_t)j * (size_t)VV + vc * V + vj]++;
            if (j >= kf) {
                w->cnt[(size_t)(j - kf) * (size_t)K * (size_t)VV + (size_t)c * (size_t)VV + vj * V + vc]++;
            }
        }
    }
    for (int j = 0; j < c; j++) {
        const uint16_t *q = cnt_c + (size_t)j * (size_t)VV;
        for (int vc = 0; vc < V; vc++) {
            for (int vj = 0; vj < V; vj++) {
                if (q[vc * V + vj] == 0) unc_add(w, j, c, vj * V + vc);
            }
        }
    }
    w->KM++;
}

static void init_newcol_greedy(WorkerCtx *w, int c, int ntry, Rng *rng, uint8_t *bestcol, double t0) {
    const int N = w->N, K = w->K, V = w->V;
    int64_t best_nu = -1;
    int max_pass = (c < 200) ? 4 : 2;
    for (int tr = 0; tr < ntry; tr++) {
        if (tr > 0 && wall_sec() - t0 >= g_maxsec) break;
        if (tr > 0) {
            for (int r = 0; r < N; r++) cell_apply(w, r, c, rng_int(rng, V));
        }
        for (int pass = 0; pass < max_pass; pass++) {
            int ch = 0;
            for (int r = 0; r < N; r++) {
                int bv = w->A[(size_t)r * (size_t)K + c];
                int bd = 0;
                for (int val = 0; val < V; val++) {
                    int d = cell_delta(w, r, c, val);
                    if (d < bd) { bd = d; bv = val; }
                }
                if (bd < 0) { cell_apply(w, r, c, bv); ch = 1; }
            }
            if (!ch || w->nu == 0) break;
        }
        if (best_nu < 0 || w->nu < best_nu) {
            best_nu = w->nu;
            for (int r = 0; r < N; r++) bestcol[r] = w->A[(size_t)r * (size_t)K + c];
            if (best_nu == 0) break;
        }
    }
    for (int r = 0; r < N; r++) cell_apply(w, r, c, bestcol[r]);
}

static void *worker_fn(void *arg) {
    int tid = ((TArg *)arg)->tid;
    uint64_t tseed = g_seed + (uint64_t)tid * 1000003ULL + 918273645ULL;
    Rng rng = {tseed};
    for (int i = 0; i < 12; i++) rng_next(&rng);

    const int N = g_N, K = g_K, V = g_V, VV = g_VV;
    const int kf = g_k_frozen, n_act = g_n_act;
    const int tenure = 3 + (tid % 3);
    const int64_t stag_limit = 45000;

    WorkerCtx W;
    W.N = N; W.K = K; W.V = V; W.VV = VV; W.kf = kf; W.KM = kf;
    W.A = malloc((size_t)N * (size_t)K);
    W.cnt = calloc((size_t)n_act * (size_t)K * (size_t)VV, sizeof(uint16_t));
    size_t pos_len = (size_t)n_act * (size_t)K * (size_t)VV;
    W.pos = malloc(pos_len * sizeof(int32_t));
    memset(W.pos, -1, pos_len * sizeof(int32_t));
    W.ul = malloc(pos_len * sizeof(int64_t));
    W.nu = 0;

    int64_t *tabu = calloc((size_t)N * (size_t)K, sizeof(int64_t));

    if (g_initA) {
        for (int r = 0; r < g_n0; r++) {
            memcpy(W.A + (size_t)r * (size_t)K, g_initA + (size_t)r * (size_t)g_k0, (size_t)g_k0);
        }
    }
    for (int r = g_n0; r < N; r++) {
        uint8_t *dst = W.A + (size_t)r * (size_t)K;
        if ((tid & 1) == 0 && (r - g_n0) < V) {
            uint8_t val = (uint8_t)((r - g_n0 + tid / 2) % V);
            for (int c = 0; c < g_k0; c++) dst[c] = val;
        } else if (g_n0 > 0) {
            int src_r = rng_int(&rng, g_n0);
            uint8_t perm[64];
            for (int s = 0; s < V; s++) perm[s] = (uint8_t)s;
            for (int s = V - 1; s > 0; s--) {
                int q = rng_int(&rng, s + 1);
                uint8_t tmp = perm[s]; perm[s] = perm[q]; perm[q] = tmp;
            }
            const uint8_t *src = W.A + (size_t)src_r * (size_t)K;
            for (int c = 0; c < g_k0; c++) dst[c] = perm[src[c]];
        } else {
            for (int c = 0; c < g_k0; c++) dst[c] = (uint8_t)rng_int(&rng, V);
        }
    }

    for (int c = kf; c < g_k0; c++) add_active_col(&W);

    int *cand_r = malloc((size_t)(2 * N + 8) * sizeof(int));
    int *cand_c = malloc((size_t)(2 * N + 8) * sizeof(int));
    uint8_t *cand_v = malloc((size_t)(2 * N + 8));
    uint8_t *bestcol = malloc((size_t)N);

    double t0 = wall_sec();
    int64_t iter = 0, best_nu = W.nu, last_imp = 0;

    while (!g_stop) {
        if (W.nu == 0) {
            if (W.KM > g_k0) {
                pthread_mutex_lock(&g_lock);
                if (W.KM > g_best_k_saved) {
                    g_best_k_saved = W.KM;
                    char fn[512];
                    snprintf(fn, sizeof(fn), "%s_N%d_k%d.txt", g_outprefix, N, W.KM);
                    save_array(fn, W.A, N, K, W.KM);
                    printf("SOLVED N=%d k=%d v=%d tid=%d seed=%llu time=%.2fs -> %s\n",
                           N, W.KM, V, tid, (unsigned long long)tseed, wall_sec() - t0, fn);
                    fflush(stdout);
                }
                pthread_mutex_unlock(&g_lock);
            }
            if (W.KM >= K) break;

            int c = W.KM;
            for (int r = 0; r < N; r++) W.A[(size_t)r * (size_t)K + c] = (uint8_t)rng_int(&rng, V);
            add_active_col(&W);
            int ntry = (c < 150) ? g_ncoltry : (c < 350 ? 4 : 2);
            init_newcol_greedy(&W, c, ntry, &rng, bestcol, t0);
            best_nu = W.nu;
            last_imp = iter;
            continue;
        }

        if ((iter & 2047) == 0 && wall_sec() - t0 >= g_maxsec) break;

        iter++;
        int64_t pick_u = W.ul[rng_int(&rng, (int)W.nu)];
        int ut = (int)(pick_u % VV), up = (int)(pick_u / VV);
        int a = up / K, b = up % K;
        int x = ut / V, y = ut % V;

        int nc = 0;
        for (int r = 0; r < N; r++) {
            const uint8_t *row = W.A + (size_t)r * (size_t)K;
            if (row[a] == x) {
                cand_r[nc] = r; cand_c[nc] = b; cand_v[nc] = (uint8_t)y; nc++;
            } else if (row[b] == y && (a >= kf || r >= g_n0)) {
                cand_r[nc] = r; cand_c[nc] = a; cand_v[nc] = (uint8_t)x; nc++;
            }
        }
        if (nc == 0) {
            int r = rng_int(&rng, N);
            if ((a >= kf || r >= g_n0) && rng_int(&rng, 2) == 0) {
                cand_r[0] = r; cand_c[0] = a; cand_v[0] = (uint8_t)x;
            } else {
                cand_r[0] = r; cand_c[0] = b; cand_v[0] = (uint8_t)y;
            }
            nc = 1;
        }

        int bd = 1 << 30, nb = 0, bi = -1;
        for (int i = 0; i < nc; i++) {
            int d = cell_delta(&W, cand_r[i], cand_c[i], cand_v[i]);
            int is_tb = (tabu[(size_t)cand_r[i] * (size_t)K + cand_c[i]] > iter) && !(W.nu + d < best_nu);
            if (is_tb) continue;
            if (d < bd) { bd = d; nb = 1; bi = i; }
            else if (d == bd && rng_int(&rng, ++nb) == 0) bi = i;
        }
        if (bi < 0) bi = rng_int(&rng, nc);

        cell_apply(&W, cand_r[bi], cand_c[bi], cand_v[bi]);
        tabu[(size_t)cand_r[bi] * (size_t)K + cand_c[bi]] = iter + tenure;

        if (W.nu < best_nu) {
            best_nu = W.nu;
            last_imp = iter;
        } else if (iter - last_imp > stag_limit) {
            int kicks = N / 4 + 1;
            for (int q = 0; q < kicks; q++) {
                int r, c;
                if (N > g_n0 && rng_int(&rng, 4) == 0) {
                    r = g_n0 + rng_int(&rng, N - g_n0);
                    c = rng_int(&rng, W.KM);
                } else {
                    r = rng_int(&rng, N);
                    c = kf + rng_int(&rng, W.KM - kf);
                }
                cell_apply(&W, r, c, rng_int(&rng, V));
            }
            last_imp = iter;
            best_nu = W.nu;
        }
    }

    free(cand_r); free(cand_c); free(cand_v); free(bestcol);
    free(W.A); free(W.cnt); free(W.pos); free(W.ul); free(tabu);
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 10) {
        fprintf(stderr, "Usage: fc_ext2 N K_max v seed max_sec threads out_prefix init_file k0 [u_free] [ncoltry]\n");
        return 2;
    }
    g_N = atoi(argv[1]);
    g_K = atoi(argv[2]);
    g_V = atoi(argv[3]);
    g_VV = g_V * g_V;
    g_seed = strtoull(argv[4], NULL, 10);
    g_maxsec = atof(argv[5]);
    g_threads = atoi(argv[6]);
    g_outprefix = argv[7];
    const char *init_file = argv[8];
    g_k0 = atoi(argv[9]);
    int u_free = (argc >= 11) ? atoi(argv[10]) : g_k0;
    g_ncoltry = (argc >= 12) ? atoi(argv[11]) : 24;

    if (g_threads < 1) g_threads = 1;
    if (g_threads > 32) g_threads = 32;
    if (u_free < 0) u_free = 0;
    if (u_free > g_k0) u_free = g_k0;
    g_k_frozen = g_k0 - u_free;
    g_n_act = g_K - g_k_frozen;
    if (g_n_act < 1) {
        fprintf(stderr, "Nothing to extend: K=%d <= k_frozen=%d\n", g_K, g_k_frozen);
        return 2;
    }
    g_best_k_saved = g_k0;

    if (strcmp(init_file, "-") != 0) load_init(init_file, g_k0);

    pthread_t *th = malloc((size_t)g_threads * sizeof(pthread_t));
    TArg *ta = malloc((size_t)g_threads * sizeof(TArg));
    for (int i = 0; i < g_threads; i++) {
        ta[i].tid = i;
        pthread_create(&th[i], NULL, worker_fn, &ta[i]);
    }
    for (int i = 0; i < g_threads; i++) pthread_join(th[i], NULL);
    free(th); free(ta); free(g_initA);
    return (g_best_k_saved > g_k0) ? 0 : 1;
}
