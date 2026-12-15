/* cas_cpu.c - OpenMP driver: many independent chains of cas_core.h.
 *
 * build:  gcc -O3 -march=native -fopenmp -DT=3 cas_cpu.c -o cas3
 * usage:  cas3 -k K -v V -N N [-s START] [-c CHAINS] [-t SECONDS] [-o DIR]
 *              [--tabu L] [--noise P] [--seed S] [--descend] [--tag NAME]
 *   -N N      target number of rows (search for CA(N;T,K,V))
 *   -s START  start array (rows of symbols, NA, - or * = don't care, filled at
 *             random per chain); its rows are removed greedily down to N
 *   --descend after a hit at N keep going with N-1, N-2, ...
 * A complete array is checked from scratch before it is written to
 * DIR/CA_<N>_<T>_<K>_<V>_<tag>_c<chain>.txt; the line "FOUND N file" goes to
 * stdout. Progress lines "PROG" every 30 s go to stderr.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <omp.h>
#include <sys/stat.h>
#include "cas_core.h"

static double now(void) { struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts); return ts.tv_sec + 1e-9 * ts.tv_nsec; }

static int read_array(const char *fn, int k, int v, int **out, int *nrows, int *kcols)
{
    FILE *f = fopen(fn, "r");
    if (!f) { perror(fn); return -1; }
    int cap = 1024, n = 0;
    int *a = malloc(sizeof(int) * (size_t)cap * KMAX);
    char tok[64];
    int col = 0, minv = 1 << 30, maxv = -1;
    int c;
    /* tokenise by whitespace/commas, rows by newline */
    int tl = 0;
    for (;;) {
        c = fgetc(f);
        if (c == EOF || c == ' ' || c == '\t' || c == ',' || c == '\n' || c == '\r') {
            if (tl) {
                tok[tl] = 0; tl = 0;
                if (col >= KMAX) { fprintf(stderr, "row %d has more than %d entries\n", n + 1, KMAX); return -1; }
                if (n >= cap) { cap *= 2; a = realloc(a, sizeof(int) * (size_t)cap * KMAX); }
                int x;
                if (!strcmp(tok, "NA") || !strcmp(tok, "-") || !strcmp(tok, "*") || !strcmp(tok, "x")) x = -1;
                else { x = atoi(tok); if (x < minv) minv = x; if (x > maxv) maxv = x; }
                a[(size_t)n * KMAX + col++] = x;
            }
            if (c == '\n' || c == EOF) {
                if (col) {
                    if (!*kcols) *kcols = col;
                    if (col != *kcols) { fprintf(stderr, "row %d has %d entries, row 1 has %d\n", n + 1, col, *kcols); return -1; }
                    n++; col = 0; }
                if (c == EOF) break;
            }
        } else if (tl < 63) tok[tl++] = (char)c;
    }
    fclose(f);
    int shift = (minv == 1 && maxv == v) ? 1 : 0;
    int kc = *kcols;
    int *b = malloc(sizeof(int) * (size_t)(n ? n : 1) * kc);
    for (int r = 0; r < n; r++)
        for (int c = 0; c < kc; c++) {
            int x = a[(size_t)r * KMAX + c];
            if (x >= 0) x -= shift;
            if (x >= v) { fprintf(stderr, "symbol out of range in %s\n", fn); return -1; }
            b[(size_t)r * kc + c] = x;
        }
    free(a); a = b;
    *out = a; *nrows = n;
    return 0;
}

/* independent check: every T-set, every tuple, by brute force over rows */
static int full_check(const uint8_t *A, int N, int k, int v)
{
    int vt = 1; for (int i = 0; i < T; i++) vt *= v;
    char *seen = malloc(vt);
    int s[T];
    for (int i = 0; i < T; i++) s[i] = i;
    int ok = 1;
    for (;;) {
        memset(seen, 0, vt);
        int nz = 0;
        for (int r = 0; r < N; r++) {
            int idx = 0;
            for (int j = 0; j < T; j++) idx = idx * v + A[(size_t)r * k + s[j]];
            if (!seen[idx]) { seen[idx] = 1; nz++; }
        }
        if (nz != vt) { ok = 0; break; }
        int j = T - 1;
        while (j >= 0 && s[j] == k - T + j) j--;
        if (j < 0) break;
        s[j]++;
        for (int q = j + 1; q < T; q++) s[q] = s[q - 1] + 1;
    }
    free(seen);
    return ok;
}

int main(int argc, char **argv)
{
    int k = 0, v = 0, N = 0, chains = 0, tabu = 4, descend = 0, wmode = 0, rowmode = 0, stopat = 0;
    double secs = 3600, noise = 0.01, sa0 = 0, samin = 0.05, sacool = 0.99999;
    unsigned long long seed = 1;
    const char *start = NULL, *outdir = ".", *tag = "cas";
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "-k")) k = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-v")) v = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-N")) N = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-s")) start = argv[++i];
        else if (!strcmp(argv[i], "-c")) chains = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-t")) secs = atof(argv[++i]);
        else if (!strcmp(argv[i], "-o")) outdir = argv[++i];
        else if (!strcmp(argv[i], "--tabu")) tabu = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--noise")) noise = atof(argv[++i]);
        else if (!strcmp(argv[i], "--seed")) seed = strtoull(argv[++i], 0, 10);
        else if (!strcmp(argv[i], "--descend")) descend = 1;
        else if (!strcmp(argv[i], "--tag")) tag = argv[++i];
        else if (!strcmp(argv[i], "--sa")) sa0 = atof(argv[++i]);
        else if (!strcmp(argv[i], "--weights")) wmode = 1;
        else if (!strcmp(argv[i], "--rows")) rowmode = 1;
        else if (!strcmp(argv[i], "--stopat")) stopat = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--samin")) samin = atof(argv[++i]);
        else if (!strcmp(argv[i], "--sacool")) sacool = atof(argv[++i]);
        else { fprintf(stderr, "unknown argument %s\n", argv[i]); return 2; }
    }
    if (k < T || k > KMAX || v < 2 || v > VMAX || N < 1) { fprintf(stderr, "need -k (T..%d) -v (2..%d) -N\n", KMAX, VMAX); return 2; }
    binom_fill(c_binom);
    int64_t nsets = BINOM(k, T);
    if (nsets >= 2147483647) { fprintf(stderr, "too many column sets\n"); return 2; }
    int *S = NULL, Ns = 0, k0 = 0;
    if (start && read_array(start, k, v, &S, &Ns, &k0)) return 2;
    /* a start array with fewer columns gets random extra columns; fewer rows than N gets random rows */
    int Nst = Ns > N ? Ns : N;
    int Nmax = Nst;
    if (Nmax > CNT_MAX) { fprintf(stderr, "N=%d needs -DCNT16\n", Nmax); return 2; }
    if (!chains) chains = omp_get_max_threads();
    int64_t bytes = chain_bytes(k, v, Nmax, nsets);
    fprintf(stderr, "T=%d k=%d v=%d N=%d start=%s rows=%d cols=%d chains=%d mem/chain=%.1f MB tabu=%d noise=%g\n",
            T, k, v, N, start ? start : "random", Ns, k0, chains, bytes / 1e6, tabu, noise);
    mkdir(outdir, 0755);
    volatile int target = N;      /* rows every chain should search with */
    int best_found = 1 << 30;
    long long minunc = -1; int minunc_N = 0;
    double t0 = now(), last_prog = t0;
    uint16_t noise16 = (uint16_t)(noise * 65536 > 65535 ? 65535 : noise * 65536);

    #pragma omp parallel num_threads(chains)
    {
        int id = omp_get_thread_num();
        Chain ch;
        uint8_t *mem = aligned_alloc(16, (size_t)bytes);
        chain_layout(&ch, mem, k, v, Nmax, nsets);
        ch.rng = seed * 1000003ULL + id + 1;
        if (S) {
            /* columns of the start array to use: all if k0 <= k, else a random k-subset (chain 0: the first k) */
            int cm[KMAX];
            for (int c = 0; c < k0; c++) cm[c] = c;
            if (k0 > k && id > 0)
                for (int c = 0; c < k; c++) { int j = c + (int)rndn(&ch, (uint32_t)(k0 - c)); int x = cm[c]; cm[c] = cm[j]; cm[j] = x; }
            for (int r = 0; r < Nst; r++)
                for (int c = 0; c < k; c++) {
                    int x = (r < Ns && c < k0) ? S[(int64_t)r * k0 + cm[c]] : -1;
                    ch.A[(int64_t)r * k + c] = (uint8_t)(x >= 0 ? x : (int)rndn(&ch, v));
                }
            chain_start(&ch, Nst, seed * 1000003ULL + id + 1, tabu, noise16);
        } else {
            for (int64_t i = 0; i < (int64_t)N * k; i++) ch.A[i] = (uint8_t)rndn(&ch, v);
            chain_start(&ch, N, seed * 1000003ULL + id + 1, tabu, noise16);
        }
        ch.wmode = wmode; ch.rowmode = rowmode;
        ch.temp0 = ch.temp = (float)sa0; ch.tmin = (float)samin; ch.cool = (float)sacool;
        if (ch.N > target) chain_lower(&ch, target);
        uint64_t steps0 = ch.step;
        while (now() - t0 < secs) {
            int tg = target;
            if (tg < 1) break;
            if (ch.N > tg) chain_lower(&ch, tg);
            if (chain_run(&ch, 20000)) {
                int n = ch.N;
                int ok = full_check(ch.A, n, k, v);
                #pragma omp critical
                {
                    if (!ok) fprintf(stderr, "INTERNAL ERROR chain %d: incremental count says complete, check fails\n", id);
                    else if (n < best_found) {
                        best_found = n;
                        char fn[512];
                        snprintf(fn, sizeof fn, "%s/CA_%d_%d_%d_%d_%s_c%d.txt", outdir, n, T, k, v, tag, id);
                        FILE *f = fopen(fn, "w");
                        for (int r = 0; r < n; r++)
                            for (int c = 0; c < k; c++)
                                fprintf(f, "%d%c", ch.A[(size_t)r * k + c], c == k - 1 ? '\n' : ' ');
                        fclose(f);
                        printf("FOUND %d %s chain=%d t=%.1fs steps=%llu\n", n, fn, id, now() - t0, (unsigned long long)ch.step);
                        fflush(stdout);
                        target = (descend && n > stopat) ? n - 1 : 0;
                    }
                }
                if (!ok) break;
                if (target >= 1 && ch.N > target) chain_lower(&ch, target);
            }
            if (id == 0 && now() - last_prog > 30) {
                last_prog = now();
                fprintf(stderr, "PROG t=%.0fs N=%d unc=%lld best_unc=%lld steps/s=%.0f (chain 0)\n",
                        last_prog - t0, ch.N, (long long)ch.unc, (long long)ch.best_unc,
                        (ch.step - steps0) / (last_prog - t0));
            }
        }
        #pragma omp critical
        {
            if (ch.N < minunc_N || minunc_N == 0 || (ch.N == minunc_N && ch.best_unc < minunc)) { minunc = ch.best_unc; minunc_N = ch.N; }
        }
        free(mem);
    }
    printf("DONE best=%d time=%.1fs closest: N=%d uncovered=%lld\n", best_found == (1 << 30) ? -1 : best_found, now() - t0, minunc_N, minunc);
    return best_found == (1 << 30);
}
