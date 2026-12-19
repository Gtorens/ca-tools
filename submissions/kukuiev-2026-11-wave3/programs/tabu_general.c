/* tabu_general.c - Multi-threaded Nurmela-style Tabu Search / WalkSAT for CA(N; t, k, v).
 * Pure C11 + pthreads, deterministic splitmix64 PRNG per thread (seed + tid).
 * Optimized for small/medium t (t=2,3,4) and general v >= 2.
 * Supports optional -i initfile (reads k0 <= k columns, n0 <= N rows; fills rest randomly)
 * and -lockk <k_lock> (do not modify columns 0..k_lock-1 in rows 0..n_lock-1, or free all).
 *
 * Compile:
 *   zig cc -target x86_64-windows-gnu -O3 -march=native -pthread tabu_general.c -o tabu_general.exe
 *
 * Usage:
 *   tabu_general N t k v seed maxsec threads outfile [-tenure T] [-stag S] [-i initfile] [-lockcols L -lockrows R] [-d Nmin]
 */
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

static int g_N, g_t, g_k, g_v, g_threads = 8;
static int g_tenure = 5;
static long long g_stag = 80000;
static double g_maxsec = 60.0;
static uint64_t g_seed = 1;
static const char *g_outfile = NULL;
static const char *g_initfile = NULL;
static int g_lockcols = 0, g_lockrows = 0;
static int g_Nmin = -1;

static uint8_t *g_initA = NULL;
static int g_initN = 0, g_initK = 0;

static volatile int g_found = 0;
static pthread_mutex_t g_lock = PTHREAD_MUTEX_INITIALIZER;
static int g_best_N_saved = 1 << 30;

static long long nCk(int n, int k) {
    if (k < 0 || k > n) return 0;
    if (k == 0 || k == n) return 1;
    if (k > n - k) k = n - k;
    long long res = 1;
    for (int i = 1; i <= k; i++) res = res * (n - k + i) / i;
    return res;
}

typedef struct {
    int tid;
} ThreadArg;

static void load_init_file(const char *path) {
    FILE *f = fopen(path, "r");
    if (!f) { fprintf(stderr, "Cannot open init file %s\n", path); exit(2); }
    int cap_r = 1024, nr = 0, nc = -1;
    uint8_t *buf = malloc((size_t)cap_r * g_k);
    char line[65536];
    while (fgets(line, sizeof(line), f)) {
        int c = 0;
        uint8_t row[4096];
        char *p = line;
        while (*p) {
            while (*p == ' ' || *p == '\t' || *p == ',' || *p == '\r' || *p == '\n') p++;
            if (!*p) break;
            long val = strtol(p, &p, 10);
            if (c < g_k) row[c] = (uint8_t)val;
            c++;
        }
        if (c == 0) continue;
        if (nc < 0) nc = c < g_k ? c : g_k;
        if (nr >= cap_r) { cap_r *= 2; buf = realloc(buf, (size_t)cap_r * g_k); }
        memcpy(buf + (size_t)nr * g_k, row, nc);
        nr++;
    }
    fclose(f);
    g_initA = buf;
    g_initN = nr;
    g_initK = nc;
    fprintf(stderr, "Loaded init %s: %d rows x %d cols\n", path, nr, nc);
}

/* Dense enumeration of C(k, t) sets and per-column incidence for fast incremental updates */
typedef struct {
    uint16_t c[6];
} TSet;

typedef struct {
    int32_t set_idx;
    uint8_t pos;       /* position of this column inside set (0..t-1) */
    uint8_t oc[5];     /* other t-1 columns */
    uint32_t stride;   /* v^(t-1 - pos) */
    uint32_t strides[5];
} ColInc;

static int g_vt;
static long long g_nsets;
static long long g_ninc;
static TSet *g_sets;
static ColInc **g_col_inc;
static uint32_t g_powv[8];

static void build_comb_tables(void) {
    g_powv[0] = 1;
    for (int i = 1; i <= g_t; i++) g_powv[i] = g_powv[i - 1] * (uint32_t)g_v;
    g_vt = (int)g_powv[g_t];
    g_nsets = nCk(g_k, g_t);
    g_ninc = nCk(g_k - 1, g_t - 1);
    g_sets = malloc((size_t)g_nsets * sizeof(TSet));
    long long *fill = calloc(g_k, sizeof(long long));
    g_col_inc = malloc((size_t)g_k * sizeof(ColInc *));
    for (int c = 0; c < g_k; c++) g_col_inc[c] = malloc((size_t)g_ninc * sizeof(ColInc));

    int cur[6];
    for (int i = 0; i < g_t; i++) cur[i] = i;
    long long idx = 0;
    while (1) {
        for (int i = 0; i < g_t; i++) g_sets[idx].c[i] = (uint16_t)cur[i];
        for (int pos = 0; pos < g_t; pos++) {
            int c = cur[pos];
            ColInc *ci = &g_col_inc[c][fill[c]++];
            ci->set_idx = (int32_t)idx;
            ci->pos = (uint8_t)pos;
            ci->stride = g_powv[g_t - 1 - pos];
            int oi = 0;
            for (int q = 0; q < g_t; q++) {
                if (q == pos) continue;
                ci->oc[oi] = (uint8_t)cur[q];
                ci->strides[oi] = g_powv[g_t - 1 - q];
                oi++;
            }
        }
        idx++;
        int q = g_t - 1;
        while (q >= 0 && cur[q] == g_k - g_t + q) q--;
        if (q < 0) break;
        cur[q]++;
        for (int r = q + 1; r < g_t; r++) cur[r] = cur[r - 1] + 1;
    }
    free(fill);
}

static void save_array(const char *path, const uint8_t *A, int N, int k) {
    FILE *f = fopen(path, "w");
    if (!f) { perror(path); return; }
    for (int r = 0; r < N; r++) {
        for (int c = 0; c < k; c++) {
            if (c) fputc(' ', f);
            fprintf(f, "%d", A[(size_t)r * k + c]);
        }
        fputc('\n', f);
    }
    fclose(f);
}

static void *worker_fn(void *arg) {
    int tid = ((ThreadArg *)arg)->tid;
    Rng rng;
    rng.s = g_seed + (uint64_t)tid * 1000003ULL + 1234567ULL;
    for (int i = 0; i < 10; i++) rng_next(&rng);

    int N = g_N;
    const int k = g_k, t = g_t, v = g_v, vt = g_vt;
    const long long nsets = g_nsets, ninc = g_ninc;
    const long long tot_tuples = nsets * vt;

    uint8_t *A = malloc((size_t)N * k);
    uint8_t *bestA = malloc((size_t)N * k);
    uint16_t *cnt = calloc((size_t)tot_tuples, sizeof(uint16_t));
    int32_t *pos_in_u = malloc((size_t)tot_tuples * sizeof(int32_t));
    int32_t *ulist = malloc((size_t)tot_tuples * sizeof(int32_t));
    int64_t *tabu = calloc((size_t)N * k * v, sizeof(int64_t));

    /* Init A */
    for (int r = 0; r < N; r++) {
        for (int c = 0; c < k; c++) {
            if (g_initA && r < g_initN && c < g_initK) {
                A[(size_t)r * k + c] = g_initA[(size_t)r * k + c];
            } else {
                A[(size_t)r * k + c] = (uint8_t)rng_int(&rng, v);
            }
        }
    }

    int nu = 0;
    #define REBUILD_COUNTS() do { \
        memset(cnt, 0, (size_t)tot_tuples * sizeof(uint16_t)); \
        for (long long s = 0; s < nsets; s++) { \
            const uint16_t *sc = g_sets[s].c; \
            uint16_t *cs = cnt + s * vt; \
            for (int r = 0; r < N; r++) { \
                const uint8_t *row = A + (size_t)r * k; \
                int tup = 0; \
                for (int q = 0; q < t; q++) tup = tup * v + row[sc[q]]; \
                cs[tup]++; \
            } \
        } \
        nu = 0; \
        for (long long key = 0; key < tot_tuples; key++) { \
            if (cnt[key] == 0) { pos_in_u[key] = nu; ulist[nu++] = (int32_t)key; } \
            else pos_in_u[key] = -1; \
        } \
    } while (0)

    REBUILD_COUNTS();
    int best_nu = nu;
    memcpy(bestA, A, (size_t)N * k);

    double t_start = wall_sec();
    int64_t iter = 0, last_imp = 0;

    typedef struct { int r, c, nv; int delta; } Move;
    Move *cands = malloc((size_t)N * t * sizeof(Move));

    while (!g_found) {
        if (nu == 0) {
            pthread_mutex_lock(&g_lock);
            if (N < g_best_N_saved) {
                g_best_N_saved = N;
                char fn[1024];
                if (g_Nmin > 0) snprintf(fn, sizeof(fn), "%s_%d.txt", g_outfile, N);
                else snprintf(fn, sizeof(fn), "%s", g_outfile);
                save_array(fn, A, N, k);
                printf("SOLVED thread=%d seed=%llu N=%d t=%d k=%d v=%d iter=%lld time=%.2fs -> %s\n",
                       tid, (unsigned long long)(g_seed + tid * 1000003ULL + 1234567ULL),
                       N, t, k, v, (long long)iter, wall_sec() - t_start, fn);
                fflush(stdout);
            }
            if (g_Nmin < 0 || N <= g_Nmin) g_found = 1;
            pthread_mutex_unlock(&g_lock);
            if (g_found) break;

            /* Descent: sort rows by unique tuples and pick among top-8 lowest (diversified across threads) */
            int nr_avail = N - g_lockrows;
            if (nr_avail <= 0) break;
            long long *u_arr = malloc((size_t)nr_avail * sizeof(long long));
            int *ord = malloc((size_t)nr_avail * sizeof(int));
            for (int idx = 0; idx < nr_avail; idx++) {
                int r = g_lockrows + idx;
                long long u = 0;
                const uint8_t *row = A + (size_t)r * k;
                for (long long s = 0; s < nsets; s++) {
                    const uint16_t *sc = g_sets[s].c;
                    int tup = 0;
                    for (int q = 0; q < t; q++) tup = tup * v + row[sc[q]];
                    if (cnt[s * vt + tup] == 1) u++;
                }
                u_arr[idx] = u;
                ord[idx] = r;
            }
            for (int a = 1; a < nr_avail; a++) {
                int x = ord[a]; long long ux = u_arr[a]; int b = a - 1;
                while (b >= 0 && u_arr[b] > ux) { u_arr[b + 1] = u_arr[b]; ord[b + 1] = ord[b]; b--; }
                u_arr[b + 1] = ux; ord[b + 1] = x;
            }
            int top = nr_avail < 8 ? nr_avail : 8;
            int best_r = ord[rng_int(&rng, top)];
            free(u_arr); free(ord);
            if (best_r != N - 1) memcpy(A + (size_t)best_r * k, A + (size_t)(N - 1) * k, k);
            N--;
            REBUILD_COUNTS();
            best_nu = nu;
            memcpy(bestA, A, (size_t)N * k);
            memset(tabu, 0, (size_t)N * k * v * sizeof(int64_t));
            last_imp = iter;
            continue;
        }

        if ((iter & 4095) == 0) {
            if (wall_sec() - t_start >= g_maxsec) break;
        }

        /* Stagnation kick */
        if (iter - last_imp > g_stag) {
            memcpy(A, bestA, (size_t)N * k);
            int kicks = 3;
            for (int i = 0; i < kicks; i++) {
                int r = rng_int(&rng, N);
                int c = rng_int(&rng, k);
                if (r < g_lockrows && c < g_lockcols) continue;
                A[(size_t)r * k + c] = (uint8_t)rng_int(&rng, v);
            }
            REBUILD_COUNTS();
            memset(tabu, 0, (size_t)N * k * v * sizeof(int64_t));
            last_imp = iter;
            continue;
        }

        iter++;
        int32_t ukey = ulist[rng_int(&rng, nu)];
        int32_t s_idx = ukey / vt;
        int tup = ukey % vt;
        const uint16_t *sc = g_sets[s_idx].c;
        int target[6];
        int tmp = tup;
        for (int q = t - 1; q >= 0; q--) { target[q] = tmp % v; tmp /= v; }

        /* Collect 1-change moves that cover ukey */
        int nc = 0;
        for (int r = 0; r < N; r++) {
            const uint8_t *row = A + (size_t)r * k;
            int diff_q = -1, ndiff = 0;
            for (int q = 0; q < t; q++) {
                if (row[sc[q]] != target[q]) { diff_q = q; ndiff++; if (ndiff > 1) break; }
            }
            if (ndiff == 1) {
                int c = sc[diff_q];
                if (r < g_lockrows && c < g_lockcols) continue;
                cands[nc++] = (Move){r, c, target[diff_q], 0};
            }
        }

        /* Fallback if no row at Hamming distance 1 (rare for t>=3) */
        if (nc == 0) {
            int best_hd = t + 1, best_r = -1;
            for (int r = 0; r < N; r++) {
                const uint8_t *row = A + (size_t)r * k;
                int hd = 0;
                for (int q = 0; q < t; q++) if (row[sc[q]] != target[q]) hd++;
                if (hd < best_hd) { best_hd = hd; best_r = r; }
            }
            for (int q = 0; q < t; q++) {
                int c = sc[q];
                if (best_r >= 0 && A[(size_t)best_r * k + c] != target[q] && !(best_r < g_lockrows && c < g_lockcols)) {
                    cands[nc++] = (Move){best_r, c, target[q], 0};
                }
            }
            if (nc == 0) continue;
        }

        /* Evaluate delta for each candidate */
        int best_non_tabu_d = 1 << 30, best_non_tabu_idx = -1, n_ties_nt = 0;
        int best_any_d = 1 << 30, best_any_idx = -1, n_ties_any = 0;

        for (int m = 0; m < nc; m++) {
            int r = cands[m].r, c = cands[m].c, nv = cands[m].nv;
            const uint8_t *row = A + (size_t)r * k;
            int ov = row[c];
            const ColInc *inc = g_col_inc[c];
            int d = 0;
            for (long long e = 0; e < ninc; e++) {
                const ColInc *ci = &inc[e];
                uint32_t base_t = 0;
                for (int q = 0; q < t - 1; q++) base_t += (uint32_t)row[ci->oc[q]] * ci->strides[q];
                const uint16_t *cs = cnt + (size_t)ci->set_idx * vt;
                uint32_t old_t = base_t + (uint32_t)ov * ci->stride;
                uint32_t new_t = base_t + (uint32_t)nv * ci->stride;
                d += (cs[old_t] == 1) - (cs[new_t] == 0);
            }
            cands[m].delta = d;
            if (d < best_any_d) { best_any_d = d; best_any_idx = m; n_ties_any = 1; }
            else if (d == best_any_d && rng_int(&rng, ++n_ties_any) == 0) best_any_idx = m;

            int is_tabu = (tabu[((size_t)r * k + c) * v + nv] > iter);
            if (!is_tabu || (nu + d < best_nu)) {
                if (d < best_non_tabu_d) { best_non_tabu_d = d; best_non_tabu_idx = m; n_ties_nt = 1; }
                else if (d == best_non_tabu_d && rng_int(&rng, ++n_ties_nt) == 0) best_non_tabu_idx = m;
            }
        }

        int pick = (best_non_tabu_idx >= 0) ? best_non_tabu_idx : best_any_idx;
        if (pick < 0) continue;

        int r = cands[pick].r, c = cands[pick].c, nv = cands[pick].nv;
        uint8_t *row = A + (size_t)r * k;
        int ov = row[c];
        const ColInc *inc = g_col_inc[c];
        for (long long e = 0; e < ninc; e++) {
            const ColInc *ci = &inc[e];
            uint32_t base_t = 0;
            for (int q = 0; q < t - 1; q++) base_t += (uint32_t)row[ci->oc[q]] * ci->strides[q];
            size_t off = (size_t)ci->set_idx * vt;
            uint32_t old_key = (uint32_t)(off + base_t + (uint32_t)ov * ci->stride);
            uint32_t new_key = (uint32_t)(off + base_t + (uint32_t)nv * ci->stride);
            if (--cnt[old_key] == 0) {
                pos_in_u[old_key] = nu;
                ulist[nu++] = (int32_t)old_key;
            }
            if (cnt[new_key]++ == 0) {
                int32_t p = pos_in_u[new_key];
                int32_t last = ulist[--nu];
                ulist[p] = last;
                pos_in_u[last] = p;
                pos_in_u[new_key] = -1;
            }
        }
        row[c] = (uint8_t)nv;
        tabu[((size_t)r * k + c) * v + ov] = iter + g_tenure + rng_int(&rng, 3);
        if (nu < best_nu) {
            best_nu = nu;
            memcpy(bestA, A, (size_t)N * k);
            last_imp = iter;
        }
    }

    if (!g_found && tid == 0) {
        fprintf(stderr, "thread 0 finished without 0: best_nu=%d (N=%d)\n", best_nu, N);
    }

    free(cands);
    free(A); free(bestA); free(cnt); free(pos_in_u); free(ulist); free(tabu);
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 9) {
        fprintf(stderr, "usage: tabu_general N t k v seed maxsec threads outfile [-tenure T] [-stag S] [-i initfile] [-lockcols L] [-lockrows R] [-d Nmin]\n");
        return 2;
    }
    g_N = atoi(argv[1]);
    g_t = atoi(argv[2]);
    g_k = atoi(argv[3]);
    g_v = atoi(argv[4]);
    g_seed = strtoull(argv[5], NULL, 10);
    g_maxsec = atof(argv[6]);
    g_threads = atoi(argv[7]);
    g_outfile = argv[8];

    for (int i = 9; i < argc; i++) {
        if (!strcmp(argv[i], "-tenure") && i + 1 < argc) g_tenure = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-stag") && i + 1 < argc) g_stag = atoll(argv[++i]);
        else if (!strcmp(argv[i], "-i") && i + 1 < argc) g_initfile = argv[++i];
        else if (!strcmp(argv[i], "-lockcols") && i + 1 < argc) g_lockcols = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-lockrows") && i + 1 < argc) g_lockrows = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-d") && i + 1 < argc) g_Nmin = atoi(argv[++i]);
        else { fprintf(stderr, "Unknown arg %s\n", argv[i]); return 2; }
    }

    if (g_initfile) load_init_file(g_initfile);
    build_comb_tables();
    if (g_threads < 1) g_threads = 1;
    if (g_threads > 64) g_threads = 64;

    pthread_t *th = malloc((size_t)g_threads * sizeof(pthread_t));
    ThreadArg *ta = malloc((size_t)g_threads * sizeof(ThreadArg));
    for (int i = 0; i < g_threads; i++) {
        ta[i].tid = i;
        pthread_create(&th[i], NULL, worker_fn, &ta[i]);
    }
    for (int i = 0; i < g_threads; i++) pthread_join(th[i], NULL);
    free(th); free(ta);
    return g_found ? 0 : 1;
}
