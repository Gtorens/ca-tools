/* cas_gpu.cu - CUDA driver: one chain of cas_core.h per GPU thread.
 * build: nvcc -O3 -arch=native -DCAS_T=3 cas_gpu.cu -o gcas3   (add -DCNT16 when N > 255; -DT clashes with CUDA headers)
 * usage: same options as cas_cpu (-k -v -N [-s START] [-c CHAINS] [-t SEC] [-o DIR] [--tabu L] [--noise P]
 *        [--seed S] [--descend] [--tag NAME] [--weights] [--sa T0 --samin X --sacool C]) plus
 *        --mem GB (device memory to use, default 90% of free).
 * Hits are checked on the host from scratch before they are written; "FOUND N file" on stdout. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <sys/stat.h>
#include <cuda_runtime.h>
#ifdef CAS_T
#define T CAS_T
#endif
#include "cas_core.h"

#define CK(x) do { cudaError_t e_ = (x); if (e_ != cudaSuccess) { fprintf(stderr, "CUDA %s at %s:%d\n", cudaGetErrorString(e_), __FILE__, __LINE__); exit(3); } } while (0)
static double now(void) { struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts); return ts.tv_sec + 1e-9 * ts.tv_nsec; }

__device__ int d_target;

__global__ void k_init(Chain *chs, int nch, uint8_t *mem, size_t bytes, int k, int v, int Nmax, long long nsets,
                       const int8_t *S, int Ns, int k0, int Nst, unsigned long long seed, int tabu, unsigned noise,
                       int wmode, float sa0, float samin, float sacool, const uint16_t *cmap)
{
    int id = blockIdx.x * blockDim.x + threadIdx.x;
    if (id >= nch) return;
    Chain ch;
    chain_layout(&ch, mem + (size_t)id * bytes, k, v, Nmax, nsets);
    ch.rng = seed * 1000003ULL + id + 1;
    for (int r = 0; r < Nst; r++)
        for (int c = 0; c < k; c++) {
            int sc = cmap ? cmap[(size_t)id * k + c] : c;    /* column of the start array */
            int x = (S && r < Ns && c < k0) ? S[(size_t)r * k0 + sc] : -1;
            ch.A[(size_t)r * k + c] = (uint8_t)(x >= 0 ? x : (int)rndn(&ch, v));
        }
    chain_start(&ch, Nst, seed * 1000003ULL + id + 1, tabu, noise);
    ch.wmode = wmode; ch.temp0 = ch.temp = sa0; ch.tmin = samin; ch.cool = sacool;
    if (ch.N > d_target) chain_lower(&ch, d_target);
    chs[id] = ch;
}

__global__ void k_run(Chain *chs, int nch, int steps)
{
    int id = blockIdx.x * blockDim.x + threadIdx.x;
    if (id >= nch) return;
    Chain ch = chs[id];
    int tg = d_target;
    if (tg < 1) return;
    if (ch.N > tg) chain_lower(&ch, tg);
    if (ch.status == ST_RUN) chain_run(&ch, steps);
    chs[id] = ch;
}

static int full_check(const uint8_t *A, int N, int k, int v)
{
    int vt = 1; for (int i = 0; i < T; i++) vt *= v;
    char *seen = (char *)malloc(vt);
    int s[T]; for (int i = 0; i < T; i++) s[i] = i;
    int ok = 1;
    for (;;) {
        memset(seen, 0, vt); int nz = 0;
        for (int r = 0; r < N; r++) {
            int idx = 0; for (int j = 0; j < T; j++) idx = idx * v + A[(size_t)r * k + s[j]];
            if (!seen[idx]) { seen[idx] = 1; nz++; }
        }
        if (nz != vt) { ok = 0; break; }
        int j = T - 1; while (j >= 0 && s[j] == k - T + j) j--;
        if (j < 0) break;
        s[j]++; for (int q = j + 1; q < T; q++) s[q] = s[q - 1] + 1;
    }
    free(seen); return ok;
}

static int read_array(const char *fn, int k, int v, int8_t **out, int *nrows, int *kcols)
{
    FILE *f = fopen(fn, "r"); if (!f) { perror(fn); return -1; }
    size_t cap = 1 << 20, n = 0; int *a = (int *)malloc(sizeof(int) * cap);
    char tok[64]; int tl = 0, col = 0, rows = 0, minv = 1 << 30, maxv = -1, c;
    for (;;) {
        c = fgetc(f);
        if (c == EOF || c == ' ' || c == '\t' || c == ',' || c == '\n' || c == '\r') {
            if (tl) {
                tok[tl] = 0; tl = 0;
                if (n >= cap) { cap *= 2; a = (int *)realloc(a, sizeof(int) * cap); }
                int x; if (!strcmp(tok, "NA") || !strcmp(tok, "-") || !strcmp(tok, "*") || !strcmp(tok, "x")) x = -1;
                else { x = atoi(tok); if (x < minv) minv = x; if (x > maxv) maxv = x; }
                a[n++] = x; col++;
            }
            if (c == '\n' || c == EOF) {
                if (col) { if (!*kcols) *kcols = col; if (col != *kcols || col > KMAX) { fprintf(stderr, "bad row %d in %s\n", rows + 1, fn); return -1; } rows++; col = 0; }
                if (c == EOF) break;
            }
        } else if (tl < 63) tok[tl++] = (char)c;
    }
    fclose(f);
    int shift = (minv == 1 && maxv == v) ? 1 : 0;
    int8_t *b = (int8_t *)malloc(n);
    for (size_t i = 0; i < n; i++) { int x = a[i] >= 0 ? a[i] - shift : -1; if (x >= v) { fprintf(stderr, "symbol out of range\n"); return -1; } b[i] = (int8_t)x; }
    free(a); *out = b; *nrows = rows; return 0;
}

int main(int argc, char **argv)
{
    int k = 0, v = 0, N = 0, chains = 0, tabu = 4, descend = 0, wmode = 0;
    double secs = 3600, noise = 0.01, sa0 = 0, samin = 0.05, sacool = 0.99999, memgb = 0;
    unsigned long long seed = 1;
    const char *start = NULL, *outdir = ".", *tag = "gcas";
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
        else if (!strcmp(argv[i], "--weights")) wmode = 1;
        else if (!strcmp(argv[i], "--sa")) sa0 = atof(argv[++i]);
        else if (!strcmp(argv[i], "--samin")) samin = atof(argv[++i]);
        else if (!strcmp(argv[i], "--sacool")) sacool = atof(argv[++i]);
        else if (!strcmp(argv[i], "--mem")) memgb = atof(argv[++i]);
        else { fprintf(stderr, "unknown argument %s\n", argv[i]); return 2; }
    }
    if (k < T || k > KMAX || v < 2 || v > VMAX || N < 1) { fprintf(stderr, "need -k (T..%d) -v (2..%d) -N\n", KMAX, VMAX); return 2; }
    int32_t hb[(T + 1) * (KMAX + 1)];
    binom_fill(hb);
    CK(cudaMemcpyToSymbol(c_binom, hb, sizeof hb));
    memcpy(h_binom, hb, sizeof hb);
    long long nsets = hb[T * (KMAX + 1) + k];
    if (nsets >= 2147483647LL) { fprintf(stderr, "too many column sets\n"); return 2; }
    int8_t *S = NULL; int Ns = 0, k0 = 0;
    if (start && read_array(start, k, v, &S, &Ns, &k0)) return 2;
    int Nst = Ns > N ? Ns : N, Nmax = Nst;
    if (Nmax > CNT_MAX) { fprintf(stderr, "N=%d needs -DCNT16\n", Nmax); return 2; }
    size_t bytes = (size_t)chain_bytes(k, v, Nmax, nsets);
    size_t freeb, totb; CK(cudaMemGetInfo(&freeb, &totb));
    size_t budget = memgb > 0 ? (size_t)(memgb * 1e9) : (size_t)(freeb * 0.88);
    int maxch = (int)(budget / (bytes + sizeof(Chain)));
    if (!chains || chains > maxch) chains = maxch;
    if (chains > 32768) chains = 32768;
    if (chains < 1) { fprintf(stderr, "one chain needs %.1f MB, not enough device memory\n", bytes / 1e6); return 2; }
    fprintf(stderr, "GPU T=%d k=%d v=%d N=%d start=%s rows=%d cols=%d chains=%d mem/chain=%.2f MB total=%.2f GB\n",
            T, k, v, N, start ? start : "random", Ns, k0, chains, bytes / 1e6, chains * (double)bytes / 1e9);
    mkdir(outdir, 0755);
    uint8_t *dmem; Chain *dch; int8_t *dS = NULL;
    CK(cudaMalloc(&dmem, (size_t)chains * bytes));
    CK(cudaMalloc(&dch, sizeof(Chain) * chains));
    if (S) { CK(cudaMalloc(&dS, (size_t)Ns * k0)); CK(cudaMemcpy(dS, S, (size_t)Ns * k0, cudaMemcpyHostToDevice)); }
    uint16_t *dmap = NULL;
    if (S && k0 > k) {   /* wider start array: chain i uses a random k-subset of its columns (chain 0: the first k) */
        uint16_t *hm = (uint16_t *)malloc(sizeof(uint16_t) * (size_t)chains * k);
        int *cm = (int *)malloc(sizeof(int) * k0);
        unsigned long long rs = seed * 0x9E3779B97F4A7C15ULL + 7;
        for (int i = 0; i < chains; i++) {
            for (int c = 0; c < k0; c++) cm[c] = c;
            if (i > 0) for (int c = 0; c < k; c++) {
                rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17;
                int j = c + (int)(rs % (unsigned long long)(k0 - c)); int x = cm[c]; cm[c] = cm[j]; cm[j] = x;
            }
            for (int c = 0; c < k; c++) hm[(size_t)i * k + c] = (uint16_t)cm[c];
        }
        CK(cudaMalloc(&dmap, sizeof(uint16_t) * (size_t)chains * k));
        CK(cudaMemcpy(dmap, hm, sizeof(uint16_t) * (size_t)chains * k, cudaMemcpyHostToDevice));
        free(hm); free(cm);
    }
    int target = N;
    CK(cudaMemcpyToSymbol(d_target, &target, sizeof target));
    unsigned noise16 = (unsigned)(noise * 65536 > 65535 ? 65535 : noise * 65536);
    int bs = 64, gs = (chains + bs - 1) / bs;
    double t0 = now();
    k_init<<<gs, bs>>>(dch, chains, dmem, bytes, k, v, Nmax, nsets, dS, Ns, k0, Nst, seed, tabu, noise16, wmode,
                       (float)sa0, (float)samin, (float)sacool, dmap);
    CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
    fprintf(stderr, "init %.1fs\n", now() - t0);
    Chain *hch = (Chain *)malloc(sizeof(Chain) * chains);
    uint8_t *hA = (uint8_t *)malloc((size_t)Nmax * k);
    int best_found = 1 << 30, steps = 256;
    double last_prog = now(); unsigned long long tot0 = 0;
    while (now() - t0 < secs && target >= 1) {
        double a = now();
        k_run<<<gs, bs>>>(dch, chains, steps);
        CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
        double el = now() - a;
        if (el < 0.3 && steps < (1 << 20)) steps *= 2; else if (el > 1.5 && steps > 16) steps /= 2;
        CK(cudaMemcpy(hch, dch, sizeof(Chain) * chains, cudaMemcpyDeviceToHost));
        for (int i = 0; i < chains; i++) {
            if (hch[i].status != ST_FOUND) continue;
            int n = hch[i].N;
            if (n >= best_found || n > target) continue;
            CK(cudaMemcpy(hA, hch[i].A, (size_t)n * k, cudaMemcpyDeviceToHost));
            if (!full_check(hA, n, k, v)) { fprintf(stderr, "INTERNAL ERROR chain %d: check fails\n", i); continue; }
            best_found = n;
            char fn[512];
            snprintf(fn, sizeof fn, "%s/CA_%d_%d_%d_%d_%s_g%d.txt", outdir, n, T, k, v, tag, i);
            FILE *f = fopen(fn, "w");
            for (int r = 0; r < n; r++) for (int c = 0; c < k; c++) fprintf(f, "%d%c", hA[(size_t)r * k + c], c == k - 1 ? '\n' : ' ');
            fclose(f);
            printf("FOUND %d %s chain=%d t=%.1fs\n", n, fn, i, now() - t0); fflush(stdout);
            target = descend ? n - 1 : 0;
            CK(cudaMemcpyToSymbol(d_target, &target, sizeof target));
        }
        if (now() - last_prog > 30) {
            last_prog = now();
            unsigned long long tot = 0; long long mu = -1; int mN = 0;
            for (int i = 0; i < chains; i++) {
                tot += hch[i].step;
                if (mN == 0 || hch[i].N < mN || (hch[i].N == mN && hch[i].best_unc < mu)) { mN = hch[i].N; mu = hch[i].best_unc; }
            }
            fprintf(stderr, "PROG t=%.0fs target=%d closest N=%d unc=%lld moves/s=%.3g steps/launch=%d\n",
                    last_prog - t0, target, mN, mu, (tot - tot0) / 30.0, steps);
            tot0 = tot;
        }
    }
    CK(cudaMemcpy(hch, dch, sizeof(Chain) * chains, cudaMemcpyDeviceToHost));
    long long mu = -1; int mN = 0;
    for (int i = 0; i < chains; i++)
        if (mN == 0 || hch[i].N < mN || (hch[i].N == mN && hch[i].best_unc < mu)) { mN = hch[i].N; mu = hch[i].best_unc; }
    printf("DONE best=%d time=%.1fs closest: N=%d uncovered=%lld\n", best_found == (1 << 30) ? -1 : best_found, now() - t0, mN, mu);
    return best_found == (1 << 30);
}
