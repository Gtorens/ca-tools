/* uhash_ext2.c - Memory-Compact Multi-Threaded Tabu Search Extender & Row-Deletion Solver (t=2).
 *
 * Pure POSIX C11 + pthreads, deterministic splitmix64 PRNG per thread (seed + tid).
 * Features:
 *   1. Exact 255-saturated uint8_t upper-triangular pair counts (1 byte per pair tuple for any N)
 *      recomputing cleanly only on rare >=255 saturation decrements.
 *   2. Open-addressed uncovered-tuple hash table with Knuth Algorithm R backward-shift deletion
 *      (zero tombstones, tiny L3 cache footprint even for K > 1800).
 *   3. Two modes:
 *      - ext:    Extend init_file (N0 x k0) to N rows and up to K_max columns (100% unfrozen).
 *      - rowdel: Construct CA(N; 2, K, v) from scratch with FIXC=v permanent constant rows
 *                and descend N via lowest-unique-tuple row deletion.
 *
 * Compile:
 *   cc -O3 -pthread -o uhash_ext2 uhash_ext2.c
 *
 * Usage:
 *   uhash_ext2 ext N K_max v seed max_sec threads out_prefix init_file k0 [ncoltry]
 *   uhash_ext2 rowdel N_start K v seed max_sec threads out_prefix N_min [ncoltry]
 */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#include <pthread.h>

typedef struct { uint64_t s; } Rng;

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

static inline uint64_t hash64(uint64_t x) {
    x ^= x >> 33;
    x *= 0xff51afd7ed558ccdULL;
    x ^= x >> 33;
    x *= 0xc4ceb9fe1a85ec53ULL;
    x ^= x >> 33;
    return x;
}

static int g_mode_ext = 1; /* 1=ext, 0=rowdel */
static int g_N = 0, g_K = 0, g_V = 0, g_VV = 0, g_threads = 8;
static int g_k0 = 0, g_n0 = 0, g_N_min = 0, g_ncoltry = 24;
static uint64_t g_seed = 1;
static double g_maxsec = 20.0;
static const char *g_outprefix = NULL;
static uint8_t *g_initA = NULL;

static volatile int g_stop = 0;
static pthread_mutex_t g_lock = PTHREAD_MUTEX_INITIALIZER;
static int g_best_k_saved = 0;
static int g_best_N_saved = 1 << 30;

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

typedef struct {
    int N, K, K_alloc, V, VV, KM, fixc;
    uint8_t *A;        /* N_max x K_alloc */
    uint8_t *cnt;      /* npairs * VV (1 byte saturated at 255) */
    int64_t *tri_row;  /* K_alloc: starting pair index of row a */
    uint64_t *ht_key;  /* UINT64_MAX = empty */
    int32_t *ht_val;
    size_t ht_cap, ht_mask;
    uint64_t *ul;
    int64_t ul_cap, nu;
} Ctx;

static inline int64_t tri_idx(const Ctx *w, int a, int b) {
    return w->tri_row[a] + (int64_t)(b - a - 1);
}

static void ht_rehash(Ctx *w, size_t new_cap) {
    free(w->ht_key);
    free(w->ht_val);
    w->ht_cap = new_cap;
    w->ht_mask = new_cap - 1;
    w->ht_key = malloc(new_cap * sizeof(uint64_t));
    w->ht_val = malloc(new_cap * sizeof(int32_t));
    for (size_t i = 0; i < new_cap; i++) w->ht_key[i] = UINT64_MAX;
    for (int64_t i = 0; i < w->nu; i++) {
        uint64_t key = w->ul[i];
        size_t sl = (size_t)hash64(key) & w->ht_mask;
        while (w->ht_key[sl] != UINT64_MAX) sl = (sl + 1) & w->ht_mask;
        w->ht_key[sl] = key;
        w->ht_val[sl] = (int32_t)i;
    }
}

static inline void unc_add(Ctx *w, int a, int b, int tup) {
    if (w->nu + 2 >= w->ul_cap) {
        w->ul_cap *= 2;
        w->ul = realloc(w->ul, (size_t)w->ul_cap * sizeof(uint64_t));
    }
    if ((size_t)(w->nu * 2 + 16) >= w->ht_cap) {
        ht_rehash(w, w->ht_cap * 2);
    }
    uint64_t key = ((uint64_t)a * (uint64_t)w->K_alloc + (uint64_t)b) * (uint64_t)w->VV + (uint64_t)tup;
    int32_t idx = (int32_t)w->nu;
    w->ul[w->nu++] = key;
    size_t sl = (size_t)hash64(key) & w->ht_mask;
    while (w->ht_key[sl] != UINT64_MAX) sl = (sl + 1) & w->ht_mask;
    w->ht_key[sl] = key;
    w->ht_val[sl] = idx;
}

static inline void unc_del(Ctx *w, int a, int b, int tup) {
    uint64_t key = ((uint64_t)a * (uint64_t)w->K_alloc + (uint64_t)b) * (uint64_t)w->VV + (uint64_t)tup;
    size_t sl = (size_t)hash64(key) & w->ht_mask;
    while (w->ht_key[sl] != key) {
        if (w->ht_key[sl] == UINT64_MAX) return;
        sl = (sl + 1) & w->ht_mask;
    }
    int32_t p = w->ht_val[sl];
    uint64_t last = w->ul[--w->nu];
    if ((int64_t)p < w->nu) {
        w->ul[p] = last;
        size_t ls = (size_t)hash64(last) & w->ht_mask;
        while (w->ht_key[ls] != last) ls = (ls + 1) & w->ht_mask;
        w->ht_val[ls] = p;
    }
    /* Knuth Algorithm R backward-shift deletion */
    size_t i = sl;
    size_t j = (i + 1) & w->ht_mask;
    while (w->ht_key[j] != UINT64_MAX) {
        uint64_t jk = w->ht_key[j];
        size_t home = (size_t)hash64(jk) & w->ht_mask;
        if (((i - home) & w->ht_mask) < ((j - home) & w->ht_mask)) {
            w->ht_key[i] = jk;
            w->ht_val[i] = w->ht_val[j];
            i = j;
        }
        j = (j + 1) & w->ht_mask;
    }
    w->ht_key[i] = UINT64_MAX;
}

static inline int cell_delta(const Ctx *w, int r, int c, int nv) {
    const int K = w->K_alloc, V = w->V, VV = w->VV, KM = w->KM;
    const uint8_t *row = w->A + (size_t)r * (size_t)K;
    int ov = row[c];
    if (ov == nv) return 0;
    int d = 0;
    /* j < c: pair (j, c), index yj * V + v_c */
    for (int j = 0; j < c; j++) {
        const uint8_t *q = w->cnt + (size_t)tri_idx(w, j, c) * (size_t)VV;
        int yv = row[j] * V;
        d += (q[yv + ov] == 1) - (q[yv + nv] == 0);
    }
    /* j > c: pair (c, j), index v_c * V + yj */
    const uint8_t *base = w->cnt + (size_t)w->tri_row[c] * (size_t)VV;
    const int o1 = ov * V, n1 = nv * V;
    for (int j = c + 1; j < KM; j++) {
        const uint8_t *q = base + (size_t)(j - c - 1) * (size_t)VV;
        int yj = row[j];
        d += (q[o1 + yj] == 1) - (q[n1 + yj] == 0);
    }
    return d;
}

/* Slow exact recount only for rare saturated (>= 255) entry being decremented */
static uint8_t exact_recount_pair(const Ctx *w, int a, int b, int va, int vb, int skip_r) {
    const int N = w->N, K = w->K_alloc;
    int tot = 0;
    for (int r = 0; r < N; r++) {
        if (r == skip_r) continue;
        const uint8_t *row = w->A + (size_t)r * (size_t)K;
        if (row[a] == va && row[b] == vb) {
            if (++tot >= 255) return 255;
        }
    }
    return (uint8_t)tot;
}

static inline void cell_apply(Ctx *w, int r, int c, int nv) {
    const int K = w->K_alloc, V = w->V, VV = w->VV, KM = w->KM;
    uint8_t *row = w->A + (size_t)r * (size_t)K;
    int ov = row[c];
    if (ov == nv) return;

    /* j < c: canonical pair (j, c), tuple = yj * V + v_c */
    for (int j = 0; j < c; j++) {
        uint8_t *q = w->cnt + (size_t)tri_idx(w, j, c) * (size_t)VV;
        int yj = row[j];
        int ot = yj * V + ov, nt = yj * V + nv;
        if (q[ot] < 255) {
            if (--q[ot] == 0) unc_add(w, j, c, ot);
        } else {
            uint8_t nv_cnt = exact_recount_pair(w, j, c, yj, ov, r);
            q[ot] = nv_cnt;
            if (nv_cnt == 0) unc_add(w, j, c, ot);
        }
        if (q[nt] == 0) unc_del(w, j, c, nt);
        if (q[nt] < 255) q[nt]++;
    }

    /* j > c: canonical pair (c, j), tuple = v_c * V + yj */
    uint8_t *base = w->cnt + (size_t)w->tri_row[c] * (size_t)VV;
    for (int j = c + 1; j < KM; j++) {
        uint8_t *q = base + (size_t)(j - c - 1) * (size_t)VV;
        int yj = row[j];
        int ot = ov * V + yj, nt = nv * V + yj;
        if (q[ot] < 255) {
            if (--q[ot] == 0) unc_add(w, c, j, ot);
        } else {
            uint8_t nv_cnt = exact_recount_pair(w, c, j, ov, yj, r);
            q[ot] = nv_cnt;
            if (nv_cnt == 0) unc_add(w, c, j, ot);
        }
        if (q[nt] == 0) unc_del(w, c, j, nt);
        if (q[nt] < 255) q[nt]++;
    }

    row[c] = (uint8_t)nv;
}

static void add_column_and_count(Ctx *w) {
    const int N = w->N, K = w->K_alloc, V = w->V, VV = w->VV, c = w->KM;
    for (int j = 0; j < c; j++) {
        uint8_t *q = w->cnt + (size_t)tri_idx(w, j, c) * (size_t)VV;
        memset(q, 0, (size_t)VV);
        for (int r = 0; r < N; r++) {
            const uint8_t *row = w->A + (size_t)r * (size_t)K;
            int t = row[j] * V + row[c];
            if (q[t] < 255) q[t]++;
        }
        for (int t = 0; t < VV; t++) {
            if (q[t] == 0) unc_add(w, j, c, t);
        }
    }
    w->KM++;
}

static void rebuild_all_counts(Ctx *w) {
    w->nu = 0;
    for (size_t i = 0; i < w->ht_cap; i++) w->ht_key[i] = UINT64_MAX;
    int target_KM = w->KM;
    w->KM = 0;
    for (int c = 0; c < target_KM; c++) add_column_and_count(w);
}

static void init_newcol_greedy(Ctx *w, int c, int ntry, Rng *rng, uint8_t *bestcol, double t0) {
    const int N = w->N, K = w->K_alloc, V = w->V, fc = w->fixc;
    int64_t best_nu = -1;
    int max_pass = (c < 200) ? 4 : 2;
    for (int tr = 0; tr < ntry; tr++) {
        if (tr > 0 && wall_sec() - t0 >= g_maxsec) break;
        if (tr > 0) {
            for (int r = fc; r < N; r++) cell_apply(w, r, c, rng_int(rng, V));
        }
        for (int pass = 0; pass < max_pass; pass++) {
            int ch = 0;
            for (int r = fc; r < N; r++) {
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
    for (int r = fc; r < N; r++) cell_apply(w, r, c, bestcol[r]);
}

typedef struct { int tid; } TArg;

static void *worker_fn(void *arg) {
    int tid = ((TArg *)arg)->tid;
    uint64_t tseed = g_seed + (uint64_t)tid * 1000003ULL + 42424242ULL;
    Rng rng = {tseed};
    for (int i = 0; i < 12; i++) rng_next(&rng);

    const int K = g_K, V = g_V, VV = g_VV;
    const int tenure = 3 + (tid % 3);
    const int64_t stag_limit = 45000;

    Ctx W;
    W.N = g_N; W.K = K; W.K_alloc = K; W.V = V; W.VV = VV; W.KM = 0;
    W.fixc = g_mode_ext ? 0 : V;

    W.tri_row = malloc((size_t)K * sizeof(int64_t));
    int64_t acc = 0;
    for (int a = 0; a < K; a++) {
        W.tri_row[a] = acc;
        acc += (K - 1 - a);
    }
    size_t total_pairs = (size_t)acc;
    W.cnt = calloc(total_pairs * (size_t)VV, sizeof(uint8_t));
    W.A = malloc((size_t)g_N * (size_t)K);

    size_t est_ht = 65536;
    while (est_ht < (size_t)K * (size_t)VV * 2ULL && est_ht < (1ULL << 20)) est_ht *= 2;
    W.ht_cap = est_ht;
    W.ht_mask = est_ht - 1;
    W.ht_key = malloc(est_ht * sizeof(uint64_t));
    W.ht_val = malloc(est_ht * sizeof(int32_t));
    for (size_t i = 0; i < est_ht; i++) W.ht_key[i] = UINT64_MAX;
    W.ul_cap = (int64_t)est_ht;
    W.ul = malloc((size_t)W.ul_cap * sizeof(uint64_t));
    W.nu = 0;

    int64_t *tabu = calloc((size_t)g_N * (size_t)K, sizeof(int64_t));
    int *cand_r = malloc((size_t)(2 * g_N + 8) * sizeof(int));
    int *cand_c = malloc((size_t)(2 * g_N + 8) * sizeof(int));
    uint8_t *cand_v = malloc((size_t)(2 * g_N + 8));
    uint8_t *bestcol = malloc((size_t)g_N);

    double t0 = wall_sec();

    if (g_mode_ext) {
        if (g_initA) {
            for (int r = 0; r < g_n0; r++) {
                memcpy(W.A + (size_t)r * (size_t)K, g_initA + (size_t)r * (size_t)g_k0, (size_t)g_k0);
            }
        }
        for (int r = g_n0; r < W.N; r++) {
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
        for (int c = 0; c < g_k0; c++) add_column_and_count(&W);
    } else {
        /* Mode rowdel: fix first V rows as constant rows 0..V-1, build K columns via greedy init */
        for (int r = 0; r < V; r++) {
            for (int c = 0; c < K; c++) W.A[(size_t)r * (size_t)K + c] = (uint8_t)r;
        }
        for (int r = V; r < W.N; r++) {
            for (int c = 0; c < K; c++) W.A[(size_t)r * (size_t)K + c] = (uint8_t)rng_int(&rng, V);
        }
        for (int c = 0; c < K; c++) {
            add_column_and_count(&W);
            if (c >= 1 && W.nu > 0) {
                init_newcol_greedy(&W, c, (g_ncoltry < 8 ? g_ncoltry : 8), &rng, bestcol, t0);
            }
        }
    }

    int64_t iter = 0, best_nu = W.nu, last_imp = 0;

    while (!g_stop) {
        if (W.nu == 0) {
            if (g_mode_ext) {
                if (W.KM > g_k0) {
                    pthread_mutex_lock(&g_lock);
                    if (W.KM > g_best_k_saved) {
                        g_best_k_saved = W.KM;
                        char fn[512];
                        snprintf(fn, sizeof(fn), "%s_N%d_k%d.txt", g_outprefix, W.N, W.KM);
                        save_array(fn, W.A, W.N, K, W.KM);
                        printf("SOLVED N=%d k=%d v=%d tid=%d seed=%llu time=%.2fs -> %s\n",
                               W.N, W.KM, V, tid, (unsigned long long)tseed, wall_sec() - t0, fn);
                        fflush(stdout);
                    }
                    pthread_mutex_unlock(&g_lock);
                }
                if (W.KM >= K) break;
                int c = W.KM;
                for (int r = 0; r < W.N; r++) W.A[(size_t)r * (size_t)K + c] = (uint8_t)rng_int(&rng, V);
                add_column_and_count(&W);
                int ntry = (c < 150) ? g_ncoltry : (c < 350 ? 4 : 2);
                init_newcol_greedy(&W, c, ntry, &rng, bestcol, t0);
                best_nu = W.nu;
                last_imp = iter;
                continue;
            } else {
                pthread_mutex_lock(&g_lock);
                if (W.N < g_best_N_saved) {
                    g_best_N_saved = W.N;
                    char fn[512];
                    snprintf(fn, sizeof(fn), "%s_N%d_k%d.txt", g_outprefix, W.N, K);
                    save_array(fn, W.A, W.N, K, K);
                    printf("SOLVED N=%d k=%d v=%d tid=%d seed=%llu time=%.2fs -> %s\n",
                           W.N, K, V, tid, (unsigned long long)tseed, wall_sec() - t0, fn);
                    fflush(stdout);
                }
                pthread_mutex_unlock(&g_lock);
                if (W.N <= g_N_min || W.N <= V + 1) break;

                /* Row deletion: pick among top-4 rows r >= V with fewest unique pair-tuples */
                int nr = W.N - V;
                int *u_arr = malloc((size_t)nr * sizeof(int));
                int *ord = malloc((size_t)nr * sizeof(int));
                for (int idx = 0; idx < nr; idx++) {
                    int r = V + idx;
                    const uint8_t *row = W.A + (size_t)r * (size_t)K;
                    int u = 0;
                    for (int a = 0; a < K - 1; a++) {
                        int va = row[a] * V;
                        const uint8_t *base = W.cnt + (size_t)W.tri_row[a] * (size_t)VV + (size_t)va;
                        for (int b = a + 1; b < K; b++) {
                            if (base[(size_t)(b - a - 1) * (size_t)VV + row[b]] == 1) u++;
                        }
                    }
                    u_arr[idx] = u;
                    ord[idx] = r;
                }
                for (int a = 1; a < nr; a++) {
                    int xr = ord[a], xu = u_arr[a], b = a - 1;
                    while (b >= 0 && u_arr[b] > xu) { u_arr[b + 1] = u_arr[b]; ord[b + 1] = ord[b]; b--; }
                    u_arr[b + 1] = xu; ord[b + 1] = xr;
                }
                int top = nr < 4 ? nr : 4;
                int drop_r = ord[rng_int(&rng, top)];
                free(u_arr); free(ord);
                if (drop_r != W.N - 1) {
                    memcpy(W.A + (size_t)drop_r * (size_t)K, W.A + (size_t)(W.N - 1) * (size_t)K, (size_t)K);
                }
                W.N--;
                rebuild_all_counts(&W);
                memset(tabu, 0, (size_t)W.N * (size_t)K * sizeof(int64_t));
                best_nu = W.nu;
                last_imp = iter;
                continue;
            }
        }

        if ((iter & 2047) == 0 && wall_sec() - t0 >= g_maxsec) break;

        iter++;
        uint64_t pick_u = W.ul[rng_int(&rng, (int)W.nu)];
        int ut = (int)(pick_u % (uint64_t)VV);
        uint64_t up = pick_u / (uint64_t)VV;
        int a = (int)(up / (uint64_t)K), b = (int)(up % (uint64_t)K);
        int x = ut / V, y = ut % V;

        int nc = 0;
        for (int r = W.fixc; r < W.N; r++) {
            const uint8_t *row = W.A + (size_t)r * (size_t)K;
            if (row[a] == x) {
                cand_r[nc] = r; cand_c[nc] = b; cand_v[nc] = (uint8_t)y; nc++;
            } else if (row[b] == y) {
                cand_r[nc] = r; cand_c[nc] = a; cand_v[nc] = (uint8_t)x; nc++;
            }
        }
        if (nc == 0) {
            int r = W.fixc + rng_int(&rng, W.N - W.fixc);
            if (rng_int(&rng, 2) == 0) {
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
            int kicks = (W.N - W.fixc) / 4 + 1;
            for (int q = 0; q < kicks; q++) {
                int r = W.fixc + rng_int(&rng, W.N - W.fixc);
                int c = rng_int(&rng, W.KM);
                cell_apply(&W, r, c, rng_int(&rng, V));
            }
            last_imp = iter;
            best_nu = W.nu;
        }
    }

    free(cand_r); free(cand_c); free(cand_v); free(bestcol);
    free(W.A); free(W.cnt); free(W.tri_row); free(W.ht_key); free(W.ht_val); free(W.ul); free(tabu);
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 10) {
        fprintf(stderr,
            "Usage:\n"
            "  uhash_ext2 ext N K_max v seed max_sec threads out_prefix init_file k0 [ncoltry]\n"
            "  uhash_ext2 rowdel N_start K v seed max_sec threads out_prefix N_min [ncoltry]\n");
        return 2;
    }
    if (strcmp(argv[1], "ext") == 0) g_mode_ext = 1;
    else if (strcmp(argv[1], "rowdel") == 0) g_mode_ext = 0;
    else { fprintf(stderr, "Mode must be ext or rowdel\n"); return 2; }

    g_N = atoi(argv[2]);
    g_K = atoi(argv[3]);
    g_V = atoi(argv[4]);
    g_VV = g_V * g_V;
    g_seed = strtoull(argv[5], NULL, 10);
    g_maxsec = atof(argv[6]);
    g_threads = atoi(argv[7]);
    g_outprefix = argv[8];
    if (g_threads < 1) g_threads = 1;
    if (g_threads > 32) g_threads = 32;

    if (g_mode_ext) {
        if (argc < 11) { fprintf(stderr, "Missing init_file k0\n"); return 2; }
        const char *init_file = argv[9];
        g_k0 = atoi(argv[10]);
        g_ncoltry = (argc >= 12) ? atoi(argv[11]) : 24;
        g_best_k_saved = g_k0;
        if (strcmp(init_file, "-") != 0) load_init(init_file, g_k0);
    } else {
        g_N_min = atoi(argv[9]);
        g_ncoltry = (argc >= 11) ? atoi(argv[10]) : 16;
    }

    pthread_t *th = malloc((size_t)g_threads * sizeof(pthread_t));
    TArg *ta = malloc((size_t)g_threads * sizeof(TArg));
    for (int i = 0; i < g_threads; i++) {
        ta[i].tid = i;
        pthread_create(&th[i], NULL, worker_fn, &ta[i]);
    }
    for (int i = 0; i < g_threads; i++) pthread_join(th[i], NULL);
    free(th); free(ta); free(g_initA);

    if (g_mode_ext) return (g_best_k_saved > g_k0) ? 0 : 1;
    return (g_best_N_saved <= g_N) ? 0 : 1;
}
