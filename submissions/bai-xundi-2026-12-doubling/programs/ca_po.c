/* ca_po.c - post-optimisation of a covering array by row deletion and tabu repair.
 *
 * Usage: ca_po FILE t v seconds seed OUTPREFIX [budget0] [stop_at_N]
 *
 * Start from a covering array CA(N; t, k, v). Repeatedly delete one row (one with few
 * uniquely covered t-tuples) and repair the uncovered tuples by Nurmela's tabu search:
 * pick an uncovered tuple at random, list the rows that would cover it after a change of
 * one cell, apply the best non-tabu change (number of uncovered tuples is the cost).
 * When the cost reaches 0 the smaller array is written to OUTPREFIX_best.txt.
 * Don't-care entries of the input are filled with 0.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#include <math.h>

#ifdef BIGCNT
typedef uint32_t cnt_t;
#else
typedef uint16_t cnt_t;
#endif

static int N, k, t, v;
static uint8_t *A;          /* N rows of k */
static long nsub;           /* C(k,t) */
static int *subcols;        /* nsub * t */
static long V;              /* v^t */
static long pw[8];
static cnt_t *cnt;          /* nsub * V */
static int *ncolsubs;       /* per column: number of subsets containing it */
static int **colsubs;       /* per column: subset ids */
static uint8_t **colpos;    /* per column: position of the column inside the subset */

/* ---------- rng ---------- */
static uint64_t rs[2];
static inline uint64_t rnd(void) {
    uint64_t s1 = rs[0], s0 = rs[1];
    rs[0] = s0; s1 ^= s1 << 23;
    rs[1] = s1 ^ s0 ^ (s1 >> 17) ^ (s0 >> 26);
    return rs[1] + s0;
}
static inline uint32_t rndn(uint32_t n) { return (uint32_t)((rnd() >> 11) % n); }

/* ---------- uncovered set: array + open addressing hash (key -> position) ---------- */
static uint64_t *unc; static long U = 0, ucap = 0;
static uint64_t *hkey; static int32_t *hval; static uint64_t hmask; static long hused = 0;
#define HEMPTY UINT64_MAX
#define HTOMB (UINT64_MAX - 1)
static inline uint64_t hmix(uint64_t x) { x ^= x >> 33; x *= 0xff51afd7ed558ccdULL; x ^= x >> 33; x *= 0xc4ceb9fe1a85ec53ULL; x ^= x >> 33; return x; }
static void hinit(long cap) {
    long sz = 1024; while (sz < cap * 4) sz <<= 1;
    free(hkey); free(hval);
    hkey = malloc(sz * sizeof(uint64_t)); hval = malloc(sz * sizeof(int32_t));
    for (long i = 0; i < sz; i++) hkey[i] = HEMPTY;
    hmask = sz - 1; hused = 0;
}
static void hput(uint64_t key, int32_t val) {
    uint64_t h = hmix(key) & hmask;
    while (hkey[h] != HEMPTY && hkey[h] != HTOMB && hkey[h] != key) h = (h + 1) & hmask;
    if (hkey[h] == HEMPTY) hused++;
    hkey[h] = key; hval[h] = val;
}
static long hfind(uint64_t key) {
    uint64_t h = hmix(key) & hmask;
    while (hkey[h] != HEMPTY) { if (hkey[h] == key) return (long)h; h = (h + 1) & hmask; }
    return -1;
}
static void hrebuild(void) {
    hinit(U + 1024 > ucap ? U + 1024 : ucap);
    for (long i = 0; i < U; i++) hput(unc[i], (int32_t)i);
}
static inline void unc_add(uint64_t key) {
    if (U == ucap) { ucap = ucap ? ucap * 2 : 4096; unc = realloc(unc, ucap * sizeof(uint64_t)); }
    unc[U] = key;
    if ((uint64_t)(hused + 1) * 2 > hmask) { U++; hrebuild(); return; }
    hput(key, (int32_t)U); U++;
}
static inline void unc_del(uint64_t key) {
    long h = hfind(key);
    if (h < 0) { fprintf(stderr, "unc_del: key missing\n"); exit(3); }
    long p = hval[h];
    hkey[h] = HTOMB;
    U--;
    if (p != U) { unc[p] = unc[U]; long h2 = hfind(unc[p]); hval[h2] = (int32_t)p; }
}

/* ---------- setup ---------- */
static void build_subsets(void) {
    nsub = 1; for (int i = 0; i < t; i++) nsub = nsub * (k - i) / (i + 1);
    subcols = malloc(sizeof(int) * nsub * t);
    int c[8]; for (int i = 0; i < t; i++) c[i] = i;
    long s = 0;
    for (;;) {
        for (int i = 0; i < t; i++) subcols[s * t + i] = c[i];
        s++;
        int i = t - 1; while (i >= 0 && c[i] == k - t + i) i--;
        if (i < 0) break;
        c[i]++; for (int j = i + 1; j < t; j++) c[j] = c[j - 1] + 1;
    }
    ncolsubs = calloc(k, sizeof(int));
    for (long x = 0; x < nsub * t; x++) ncolsubs[subcols[x]]++;
    colsubs = malloc(k * sizeof(int *)); colpos = malloc(k * sizeof(uint8_t *));
    for (int j = 0; j < k; j++) { colsubs[j] = malloc(sizeof(int) * ncolsubs[j]); colpos[j] = malloc(ncolsubs[j]); ncolsubs[j] = 0; }
    for (long s2 = 0; s2 < nsub; s2++) for (int i = 0; i < t; i++) {
        int j = subcols[s2 * t + i]; colsubs[j][ncolsubs[j]] = (int)s2; colpos[j][ncolsubs[j]] = (uint8_t)i; ncolsubs[j]++;
    }
    pw[0] = 1; for (int i = 1; i <= t; i++) pw[i] = pw[i - 1] * v;
    V = pw[t];
}
static inline long tidx(const uint8_t *row, long s) {
    const int *c = subcols + s * t; long x = 0;
    for (int i = 0; i < t; i++) x += row[c[i]] * pw[i];
    return x;
}
static void recount(void) {
    memset(cnt, 0, sizeof(cnt_t) * nsub * V);
    for (int r = 0; r < N; r++) { const uint8_t *row = A + (long)r * k; for (long s = 0; s < nsub; s++) cnt[s * V + tidx(row, s)]++; }
    U = 0; hinit(4096);
    for (long x = 0; x < nsub * V; x++) if (!cnt[x]) unc_add((uint64_t)x);
}

/* ---------- moves ---------- */
static inline int delta_cell(int r, int j, int b) {
    const uint8_t *row = A + (long)r * k; int a = row[j]; int d = 0;
    const int *subs = colsubs[j]; const uint8_t *pos = colpos[j]; int n = ncolsubs[j];
    for (int x = 0; x < n; x++) {
        long s = subs[x]; long io = tidx(row, s); long in = io + (long)(b - a) * pw[pos[x]];
        const cnt_t *cs = cnt + s * V;
        d += (cs[io] == 1) - (cs[in] == 0);
    }
    return d;
}
static inline void apply_cell(int r, int j, int b) {
    uint8_t *row = A + (long)r * k; int a = row[j];
    const int *subs = colsubs[j]; const uint8_t *pos = colpos[j]; int n = ncolsubs[j];
    for (int x = 0; x < n; x++) {
        long s = subs[x]; long io = tidx(row, s); long in = io + (long)(b - a) * pw[pos[x]];
        cnt_t *cs = cnt + s * V;
        if (--cs[io] == 0) unc_add((uint64_t)(s * V + io));
        if (cs[in]++ == 0) unc_del((uint64_t)(s * V + in));
    }
    row[j] = (uint8_t)b;
}
static void remove_row(int r) {
    uint8_t *row = A + (long)r * k;
    for (long s = 0; s < nsub; s++) { long x = s * V + tidx(row, s); if (--cnt[x] == 0) unc_add((uint64_t)x); }
    if (r != N - 1) memcpy(row, A + (long)(N - 1) * k, k);
    N--;
}
static void write_array(const char *path) {
    FILE *f = fopen(path, "w"); if (!f) { perror(path); exit(2); }
    for (int r = 0; r < N; r++) { for (int j = 0; j < k; j++) fprintf(f, j ? " %d" : "%d", A[(long)r * k + j]); fputc('\n', f); }
    fclose(f);
}
static double now(void) { struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts); return ts.tv_sec + ts.tv_nsec * 1e-9; }

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage: ca_po FILE t v seconds seed OUTPREFIX [budget0] [stop_at_N]\n"); return 2; }
    const char *file = argv[1]; t = atoi(argv[2]); v = atoi(argv[3]); double secs = atof(argv[4]);
    uint64_t seed = strtoull(argv[5], 0, 10); const char *pref = argv[6];
    long budget0 = argc > 7 ? atol(argv[7]) : 20000; int stopN = argc > 8 ? atoi(argv[8]) : 0;
    rs[0] = seed * 0x9E3779B97F4A7C15ULL + 1; rs[1] = seed ^ 0xD1B54A32D192ED03ULL; for (int i = 0; i < 20; i++) rnd();
    /* read */
    FILE *f = fopen(file, "r"); if (!f) { perror(file); return 2; }
    size_t cap = 1 << 20, len = 0; char *buf = malloc(cap); int ch; long vals = 0, lines = 0; int cap_a = 1 << 16; int *tmp = malloc(sizeof(int) * cap_a);
    int inline_cols = 0, firstk = -1; (void)len; (void)buf;
    char tok[64]; int tl = 0;
    for (;;) {
        ch = fgetc(f);
        if (ch == EOF || ch == ' ' || ch == '\t' || ch == ',' || ch == '\n' || ch == '\r') {
            if (tl) { tok[tl] = 0; int val = (tok[0] == 'N' || tok[0] == '*' || tok[0] == 'x' || (tok[0] == '-' )) ? 0 : atoi(tok);
                if (vals == cap_a) { cap_a *= 2; tmp = realloc(tmp, sizeof(int) * cap_a); } tmp[vals++] = val; inline_cols++; tl = 0; }
            if (ch == '\n' || ch == EOF) { if (inline_cols) { if (firstk < 0) firstk = inline_cols; else if (inline_cols != firstk) { fprintf(stderr, "ragged row %ld\n", lines); return 2; } lines++; inline_cols = 0; } }
            if (ch == EOF) break;
        } else if (tl < 63) tok[tl++] = (char)ch;
    }
    fclose(f);
    N = (int)lines; k = firstk;
    int mn = 1 << 30, mx = -1; for (long i = 0; i < vals; i++) { if (tmp[i] < mn) mn = tmp[i]; if (tmp[i] > mx) mx = tmp[i]; }
    int shift = (mx == v) ? 1 : 0;
    A = malloc((long)N * k); for (long i = 0; i < vals; i++) { int x = tmp[i] - shift; if (x < 0) x = 0; A[i] = (uint8_t)x; }
    free(tmp);
    build_subsets();
    cnt = malloc(sizeof(cnt_t) * nsub * V); if (!cnt) { fprintf(stderr, "no memory for counts\n"); return 2; }
#ifndef BIGCNT
    if (N > 65000) { fprintf(stderr, "N too large for 16-bit counts, compile with -DBIGCNT\n"); return 2; }
#endif
    recount();
    double T0 = now();
    fprintf(stderr, "start N=%d k=%d t=%d v=%d nsub=%ld V=%ld uncovered=%ld\n", N, k, t, v, nsub, V, U);
    if (U) { fprintf(stderr, "INPUT NOT COVERING\n"); return 1; }
    int N0 = N; (void)N0;
    uint8_t *save = malloc((long)N * k); int saveN;
    int *tabu = malloc(sizeof(int) * (long)N * k);
    int *uniq = malloc(sizeof(int) * N);
    int *candr = malloc(sizeof(int) * N * 2), *candp = malloc(sizeof(int) * N * 2);
    char path[1024]; snprintf(path, sizeof path, "%s_best.txt", pref);
    long budget = budget0; long total_moves = 0; int fails = 0;
    while (now() - T0 < secs && N > stopN) {
        /* choose row to delete: among rows with fewest uniquely covered tuples */
        for (int r = 0; r < N; r++) { const uint8_t *row = A + (long)r * k; int u = 0; for (long s = 0; s < nsub; s++) u += (cnt[s * V + tidx(row, s)] == 1); uniq[r] = u; }
        int best = 0; for (int r = 1; r < N; r++) if (uniq[r] < uniq[best]) best = r;
        int pick = best;
        if (fails > 0) { /* randomise among the lowest ones after a failure */
            int lim = uniq[best] + (int)(uniq[best] * 0.25 * fails) + fails * 2; int c = 0;
            for (int r = 0; r < N; r++) if (uniq[r] <= lim) { c++; if (rndn(c) == 0) pick = r; }
        }
        memcpy(save, A, (long)N * k); saveN = N;
        remove_row(pick);
        long U0 = U;
        memset(tabu, 0, sizeof(int) * (long)N * k);
        long it = 0; long bestU = U;
        while (U > 0 && it < budget) {
            if ((it & 1023) == 0 && now() - T0 >= secs) break;
            uint64_t key = unc[rndn((uint32_t)U)]; long s = (long)(key / V); long idx = (long)(key % V);
            const int *c = subcols + s * t; int tv[8]; for (int i = 0; i < t; i++) tv[i] = (int)((idx / pw[i]) % v);
            int nc = 0;
            for (int r = 0; r < N; r++) {
                const uint8_t *row = A + (long)r * k; int mism = 0, mp = -1;
                for (int i = 0; i < t; i++) if (row[c[i]] != tv[i]) { mism++; mp = i; if (mism > 1) break; }
                if (mism == 1) { candr[nc] = r; candp[nc] = mp; nc++; }
            }
            int bd = 1 << 30, bn = 0, br = -1, bp = -1;
            for (int x = 0; x < nc; x++) {
                int r = candr[x], p = candp[x]; int j = c[p];
                int d = delta_cell(r, j, tv[p]);
                if (tabu[(long)r * k + j] > it && !(U + d < bestU)) continue;
                if (d < bd) { bd = d; bn = 1; br = r; bp = p; }
                else if (d == bd) { bn++; if (rndn(bn) == 0) { br = r; bp = p; } }
            }
            if (br < 0) { /* everything tabu or no candidate: random row, set whole tuple */
                int r = rndn(N); for (int i = 0; i < t; i++) if (A[(long)r * k + c[i]] != tv[i]) apply_cell(r, c[i], tv[i]);
            } else {
                int j = c[bp]; apply_cell(br, j, tv[bp]); tabu[(long)br * k + j] = (int)(it + 4 + rndn(8));
            }
            if (U < bestU) bestU = U;
            it++;
        }
        total_moves += it;
        if (U == 0) {
            write_array(path);
            fprintf(stderr, "[%8.1fs] N=%d (deleted row uniq=%d, U0=%ld, moves=%ld, budget=%ld)\n", now() - T0, N, uniq[pick], U0, it, budget);
            fails = 0; budget = budget0;
        } else {
            /* restore */
            N = saveN; memcpy(A, save, (long)N * k); recount();
            fails++; if (budget < budget0 * 64) budget = budget + budget / 2;
            if (fails % 5 == 0) fprintf(stderr, "[%8.1fs] N=%d stuck: fails=%d bestU=%ld budget=%ld\n", now() - T0, N, fails, bestU, budget);
        }
    }
    write_array(path);
    fprintf(stderr, "done N=%d total_moves=%ld time=%.1f\n", N, total_moves, now() - T0);
    printf("%d\n", N);
    return 0;
}
