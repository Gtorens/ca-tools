#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
#include <signal.h>
#include <unistd.h>
#include <sys/stat.h>
#include <math.h>

static int N, K, T, V;
static int cap;
static uint8_t *A;
static uint8_t *need;
static uint8_t *cnt;
static size_t nsets, vt, total;
static uint8_t *setcols;
static uint32_t *pw;
static uint32_t **clist;
static uint8_t **cpos;
static size_t clen;
static uint64_t rng_s = 88172645463325252ULL;
static double t0, tlimit = 60;
static const char *outdir = ".";
static int bestN;
static volatile sig_atomic_t stopflag = 0;
static int verbose = 1;
static double wint = 0, lastw = -1e18;

static inline uint64_t rnd(void) { rng_s ^= rng_s << 13; rng_s ^= rng_s >> 7; rng_s ^= rng_s << 17; return rng_s; }
static inline uint32_t rndn(uint32_t n) { return (uint32_t)((rnd() >> 11) % n); }
static double now(void) { struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts); return ts.tv_sec + ts.tv_nsec * 1e-9; }
static int timeup(void) { return stopflag || now() - t0 > tlimit; }
static void onsig(int s) { (void)s; stopflag = 1; }

static size_t binom(int n, int r) { if (r < 0 || r > n) return 0; size_t b = 1; for (int i = 1; i <= r; i++) b = b * (n - r + i) / i; return b; }

static void die(const char *m) { fprintf(stderr, "error: %s\n", m); exit(2); }

static void read_array(const char *path) {
    FILE *f;
    int isgz = strlen(path) > 3 && !strcmp(path + strlen(path) - 3, ".gz");
    if (!strcmp(path, "-")) f = stdin;
    else if (isgz) { char cmd[4096]; snprintf(cmd, sizeof cmd, "gzip -dc '%s'", path); f = popen(cmd, "r"); }
    else f = fopen(path, "r");
    if (!f) die("cannot open input");
    size_t bufcap = 1 << 20, len = 0; char *buf = malloc(bufcap);
    size_t r;
    while ((r = fread(buf + len, 1, bufcap - len - 1, f)) > 0) { len += r; if (bufcap - len < 2) { bufcap *= 2; buf = realloc(buf, bufcap); } }
    buf[len] = 0;
    if (isgz) pclose(f); else if (f != stdin) fclose(f);
    int rowsc = 0, kk = -1; size_t acap = 1 << 16, an = 0; int *vals = malloc(acap * sizeof(int));
    char *p = buf;
    while (*p) {
        char *eol = strchr(p, '\n'); if (eol) *eol = 0;
        int c = 0; char *q = p;
        while (*q) {
            while (*q == ' ' || *q == '\t' || *q == ',' || *q == '\r') q++;
            if (!*q) break;
            char *st = q; while (*q && *q != ' ' && *q != '\t' && *q != ',' && *q != '\r') q++;
            char sv = *q; *q = 0;
            int x;
            if (!strcmp(st, "-") || !strcmp(st, "*") || !strcasecmp(st, "x") || !strcasecmp(st, "na") || !strcmp(st, "-1")) x = -1; else x = atoi(st);
            *q = sv;
            if (an == acap) { acap *= 2; vals = realloc(vals, acap * sizeof(int)); }
            vals[an++] = x; c++;
        }
        if (c > 0) { if (kk < 0) kk = c; else if (c != kk) die("ragged rows"); rowsc++; }
        if (!eol) break; p = eol + 1;
    }
    free(buf);
    if (rowsc == 0) die("empty input");
    N = rowsc; K = kk;
    int mn = 1 << 30, mx = -1;
    for (size_t i = 0; i < an; i++) if (vals[i] >= 0) { if (vals[i] < mn) mn = vals[i]; if (vals[i] > mx) mx = vals[i]; }
    int shift = (mn == 1 && mx == V) ? 1 : 0;
    cap = N;
    A = malloc((size_t)N * K);
    for (size_t i = 0; i < an; i++) {
        int x = vals[i];
        if (x < 0) A[i] = (uint8_t)rndn(V);
        else { x -= shift; if (x < 0 || x >= V) die("symbol out of range"); A[i] = (uint8_t)x; }
    }
    free(vals);
}

static void setup(void) {
    nsets = binom(K, T);
    vt = 1; for (int i = 0; i < T; i++) vt *= V;
    total = nsets * vt;
    pw = malloc(T * sizeof(uint32_t));
    for (int j = 0; j < T; j++) { uint32_t w = 1; for (int i = 0; i < T - 1 - j; i++) w *= V; pw[j] = w; }
    setcols = malloc(nsets * T);
    clen = binom(K - 1, T - 1);
    clist = malloc(K * sizeof(uint32_t *)); cpos = malloc(K * sizeof(uint8_t *));
    size_t *fill = calloc(K, sizeof(size_t));
    for (int c = 0; c < K; c++) { clist[c] = malloc(clen * sizeof(uint32_t)); cpos[c] = malloc(clen); }
    int cols[16]; for (int j = 0; j < T; j++) cols[j] = j;
    for (size_t s = 0; s < nsets; s++) {
        for (int j = 0; j < T; j++) { setcols[s * T + j] = (uint8_t)cols[j]; int c = cols[j]; clist[c][fill[c]] = (uint32_t)s; cpos[c][fill[c]] = (uint8_t)j; fill[c]++; }
        int j = T - 1; while (j >= 0 && cols[j] == K - T + j) j--;
        if (j < 0) break;
        cols[j]++; for (int i = j + 1; i < T; i++) cols[i] = cols[i - 1] + 1;
    }
    free(fill);
    cnt = malloc(total);
    if (!cnt) die("out of memory for counts");
    need = malloc((size_t)cap * K);
}

static inline uint32_t tup(const uint8_t *row, size_t s) {
    const uint8_t *sc = setcols + s * T; uint32_t x = 0;
    for (int j = 0; j < T; j++) x += row[sc[j]] * pw[j];
    return x;
}

static void build_counts(void) {
    memset(cnt, 0, total);
    for (int r = 0; r < N; r++) {
        const uint8_t *row = A + (size_t)r * K;
        for (size_t s = 0; s < nsets; s++) { uint8_t *p = cnt + s * vt + tup(row, s); if (*p < 255) (*p)++; }
    }
}

static size_t count_uncovered(void) { size_t z = 0; for (size_t i = 0; i < total; i++) z += (cnt[i] == 0); return z; }

static int fullcheck(void) { build_counts(); return count_uncovered() == 0; }

static void write_best(void) {
    char path[4096], tmp[4200];
    snprintf(path, sizeof path, "%s/CA_%d_%d_%d_%d.txt", outdir, N, T, K, V);
    snprintf(tmp, sizeof tmp, "%s.tmp%d", path, (int)getpid());
    FILE *f = fopen(tmp, "w"); if (!f) die("cannot write output");
    for (int r = 0; r < N; r++) { const uint8_t *row = A + (size_t)r * K; for (int c = 0; c < K; c++) fprintf(f, c ? " %d" : "%d", row[c]); fputc('\n', f); }
    fclose(f); rename(tmp, path);
    if (verbose) { printf("[%.1fs] wrote %s\n", now() - t0, path); fflush(stdout); }
}

static void delete_row(int r) {
    if (r != N - 1) memcpy(A + (size_t)r * K, A + (size_t)(N - 1) * K, K);
    N--;
}

static int pendN = 1 << 30;
static void new_best(void) {
    if (N < bestN && now() - lastw < wint) { pendN = N; return; }
    if (N < bestN) {
        lastw = now(); pendN = 1 << 30;
        if (!fullcheck()) die("internal check failed");
        bestN = N; write_best();
    }
}

static int *ord, *flexc;
static uint32_t *tsets;

static int nck_round(double prefill, int *target_io, int *stuck) {
    for (int i = 0; i < N; i++) ord[i] = i;
    for (int i = N - 1; i > 0; i--) { int j = rndn(i + 1); int x = ord[i]; ord[i] = ord[j]; ord[j] = x; }
    for (int i = 1; i < N; i++) { int x = ord[i], j = i; while (j > 0 && flexc[ord[j - 1]] > flexc[x]) { ord[j] = ord[j - 1]; j--; } ord[j] = x; }
    int target = ord[N - 1];
    if (*target_io >= 0 && *target_io < N && *stuck < 50) {
        int tg = *target_io, pos = -1;
        for (int i = 0; i < N; i++) if (ord[i] == tg) { pos = i; break; }
        if (pos >= 0) { memmove(ord + pos, ord + pos + 1, (N - 1 - pos) * sizeof(int)); ord[N - 1] = tg; target = tg; }
    }
    memset(cnt, 0, total);
    memset(need, 0, (size_t)N * K);
    size_t ntar = 0;
    for (int i = 0; i < N; i++) {
        int r = ord[i]; const uint8_t *row = A + (size_t)r * K; uint8_t *nr = need + (size_t)r * K;
        int ist = (r == target);
        for (size_t s = 0; s < nsets; s++) {
            uint8_t *p = cnt + s * vt + tup(row, s);
            if (!*p) { *p = 1; const uint8_t *sc = setcols + s * T; for (int j = 0; j < T; j++) nr[sc[j]] = 1; if (ist) tsets[ntar++] = (uint32_t)s; }
        }
    }
    int deleted = 0;
    for (int r = N - 1; r >= 0; r--) {
        int f = 0; const uint8_t *nr = need + (size_t)r * K; for (int c = 0; c < K; c++) f += !nr[c];
        flexc[r] = f;
    }
    for (int r = N - 1; r >= 0; r--) if (flexc[r] == K) { flexc[r] = flexc[N - 1]; delete_row(r); deleted++; }
    if (deleted) { *target_io = -1; *stuck = 0; return deleted; }
    const uint8_t *trow = A + (size_t)target * K;
    for (size_t i = ntar; i > 1; i--) { size_t j = rndn((uint32_t)i); uint32_t x = tsets[i - 1]; tsets[i - 1] = tsets[j]; tsets[j] = x; }
    size_t moved = 0;
    for (size_t i = 0; i < ntar; i++) {
        size_t s = tsets[i]; const uint8_t *sc = setcols + s * T;
        int best = -1, bestch = 1 << 30, ties = 0;
        for (int r = 0; r < N; r++) {
            if (r == target) continue;
            const uint8_t *row = A + (size_t)r * K, *nr = need + (size_t)r * K;
            int ch = 0, ok = 1;
            for (int j = 0; j < T; j++) { int c = sc[j]; if (row[c] != trow[c]) { if (nr[c]) { ok = 0; break; } ch++; } }
            if (!ok) continue;
            if (ch < bestch) { bestch = ch; best = r; ties = 1; }
            else if (ch == bestch) { ties++; if (rndn(ties) == 0) best = r; }
        }
        if (best < 0) continue;
        uint8_t *row = A + (size_t)best * K, *nr = need + (size_t)best * K;
        for (int j = 0; j < T; j++) { int c = sc[j]; row[c] = trow[c]; nr[c] = 1; }
        moved++;
    }
    if (moved == ntar) { flexc[target] = flexc[N - 1]; delete_row(target); *target_io = -1; *stuck = 0; return 1; }
    for (int r = 0; r < N; r++) {
        if (r == target) continue;
        uint8_t *row = A + (size_t)r * K; const uint8_t *nr = need + (size_t)r * K;
        for (int c = 0; c < K; c++) if (!nr[c] && (prefill >= 1.0 || (rnd() >> 11) * (1.0 / 9007199254740992.0) < prefill)) row[c] = (uint8_t)rndn(V);
    }
    for (int r = 0; r < N; r++) { int f = 0; const uint8_t *nr = need + (size_t)r * K; for (int c = 0; c < K; c++) f += !nr[c]; flexc[r] = f; }
    if (*target_io == target) (*stuck)++; else { *target_io = target; *stuck = 0; }
    if (verbose > 1) { printf("  nck N=%d target=%d resp=%zu moved=%zu flex=%d\n", N, target, ntar, moved, flexc[target]); fflush(stdout); }
    return 0;
}

static void run_nck(double budget, int stallmax, double prefill) {
    double tend = now() + budget;
    ord = realloc(ord, N * sizeof(int)); flexc = calloc(N, sizeof(int)); tsets = realloc(tsets, nsets * sizeof(uint32_t));
    int target = -1, stuck = 0, stall = 0; long rounds = 0;
    while (!timeup() && now() < tend && stall < stallmax) {
        int d = nck_round(prefill, &target, &stuck); rounds++;
        if (d) { stall = 0; if (verbose) { printf("[%.1fs] nck: N=%d (round %ld)\n", now() - t0, N, rounds); fflush(stdout); } new_best(); }
        else stall++;
    }
    if (verbose) { printf("[%.1fs] nck stop: N=%d rounds=%ld\n", now() - t0, N, rounds); fflush(stdout); }
    free(flexc); flexc = NULL;
}


static uint32_t *own; static uint8_t *dead; static int mcand = 64;
static int *ucr, *ucc; static uint8_t *ucv, *ucn; static uint64_t *uoi; static uint32_t *uov; static size_t ucap2;
static int *bk;

static int multi_round(double prefill) {
    for (int i = 0; i < N; i++) ord[i] = i;
    for (int i = N - 1; i > 0; i--) { int j = rndn(i + 1); int x = ord[i]; ord[i] = ord[j]; ord[j] = x; }
    {
        int *tmp = malloc(N * sizeof(int)); int cntb[300]; memset(cntb, 0, sizeof cntb);
        for (int i = 0; i < N; i++) cntb[flexc[ord[i]] + 1]++;
        for (int f = 1; f <= K + 1; f++) cntb[f] += cntb[f - 1];
        for (int i = 0; i < N; i++) tmp[cntb[flexc[ord[i]]]++] = ord[i];
        memcpy(ord, tmp, N * sizeof(int)); free(tmp);
    }
    memset(own, 0xFF, total * sizeof(uint32_t));
    memset(need, 0, (size_t)N * K);
    memset(dead, 0, N);
    for (int i = 0; i < N; i++) {
        int r = ord[i]; const uint8_t *row = A + (size_t)r * K; uint8_t *nr = need + (size_t)r * K;
        for (size_t s = 0; s < nsets; s++) {
            uint32_t *p = own + s * vt + tup(row, s);
            if (*p == 0xFFFFFFFFu) { *p = (uint32_t)r; const uint8_t *sc = setcols + s * T; for (int j = 0; j < T; j++) nr[sc[j]] = 1; }
        }
    }
    int deleted = 0;
    for (int r = 0; r < N; r++) { int f = 0; const uint8_t *nr = need + (size_t)r * K; for (int c = 0; c < K; c++) f += !nr[c]; flexc[r] = f; if (f == K) { dead[r] = 1; deleted++; } }
    int nb = 0;
    for (int f = K - 1; f >= 0 && nb < mcand; f--) for (int i = N - 1; i >= 0 && nb < mcand; i--) { int r = ord[i]; if (!dead[r] && flexc[r] == f) bk[nb++] = r; }
    size_t movedlast = 0, ntarlast = 0;
    for (int ci = 0; ci < nb; ci++) {
        int tg = bk[ci]; if (dead[tg]) continue;
        const uint8_t *trow = A + (size_t)tg * K;
        size_t ntar = 0;
        for (size_t s = 0; s < nsets; s++) if (own[s * vt + tup(trow, s)] == (uint32_t)tg) tsets[ntar++] = (uint32_t)s;
        for (size_t i = ntar; i > 1; i--) { size_t j = rndn((uint32_t)i); uint32_t x = tsets[i - 1]; tsets[i - 1] = tsets[j]; tsets[j] = x; }
        size_t lc = 0, lo = 0, moved = 0; int ok = 1;
        if (ucap2 < ntar * T + 16) { ucap2 = ntar * T + 16; ucr = realloc(ucr, ucap2 * sizeof(int)); ucc = realloc(ucc, ucap2 * sizeof(int)); ucv = realloc(ucv, ucap2); ucn = realloc(ucn, ucap2); uoi = realloc(uoi, ucap2 * 8); uov = realloc(uov, ucap2 * 4); }
        for (size_t i = 0; i < ntar; i++) {
            size_t s = tsets[i]; const uint8_t *sc = setcols + s * T;
            int best = -1, bestch = 1 << 30, ties = 0;
            for (int r = 0; r < N; r++) {
                if (r == tg || dead[r]) continue;
                const uint8_t *row = A + (size_t)r * K, *nr = need + (size_t)r * K;
                int ch = 0, okk = 1;
                for (int j = 0; j < T; j++) { int c = sc[j]; if (row[c] != trow[c]) { if (nr[c]) { okk = 0; break; } ch++; } }
                if (!okk) continue;
                if (ch < bestch) { bestch = ch; best = r; ties = 1; }
                else if (ch == bestch) { ties++; if (rndn(ties) == 0) best = r; }
            }
            if (best < 0) { ok = 0; if (ci < nb - 1) break; else continue; }
            uint8_t *row = A + (size_t)best * K, *nr = need + (size_t)best * K;
            for (int j = 0; j < T; j++) { int c = sc[j]; ucr[lc] = best; ucc[lc] = c; ucv[lc] = row[c]; ucn[lc] = nr[c]; lc++; row[c] = trow[c]; nr[c] = 1; }
            size_t idx = s * vt + tup(trow, s); uoi[lo] = idx; uov[lo] = own[idx]; lo++; own[idx] = (uint32_t)best;
            moved++;
        }
        if (ok) { dead[tg] = 1; deleted++; continue; }
        if (ci < nb - 1) {
            while (lc > 0) { lc--; A[(size_t)ucr[lc] * K + ucc[lc]] = ucv[lc]; need[(size_t)ucr[lc] * K + ucc[lc]] = ucn[lc]; }
            while (lo > 0) { lo--; own[uoi[lo]] = uov[lo]; }
        } else { movedlast = moved; ntarlast = ntar; }
    }
    if (deleted) {
        int m = 0;
        for (int r = 0; r < N; r++) if (!dead[r]) { if (m != r) memcpy(A + (size_t)m * K, A + (size_t)r * K, K); flexc[m] = flexc[r]; m++; }
        N = m;
        return deleted;
    }
    for (int r = 0; r < N; r++) {
        uint8_t *row = A + (size_t)r * K; const uint8_t *nr = need + (size_t)r * K;
        for (int c = 0; c < K; c++) if (!nr[c] && (prefill >= 1.0 || (rnd() >> 11) * (1.0 / 9007199254740992.0) < prefill)) row[c] = (uint8_t)rndn(V);
    }
    for (int r = 0; r < N; r++) { int f = 0; const uint8_t *nr = need + (size_t)r * K; for (int c = 0; c < K; c++) f += !nr[c]; flexc[r] = f; }
    if (verbose > 1) { printf("  mck N=%d cand=%d last moved=%zu/%zu\n", N, nb, movedlast, ntarlast); fflush(stdout); }
    return 0;
}

static void run_mck(double budget, int stallmax, double prefill) {
    double tend = now() + budget;
    ord = realloc(ord, N * sizeof(int)); flexc = calloc(N, sizeof(int)); tsets = realloc(tsets, nsets * sizeof(uint32_t));
    own = malloc(total * sizeof(uint32_t)); dead = malloc(N); bk = malloc((mcand + 1) * sizeof(int));
    if (!own) die("out of memory for owners");
    int stall = 0; long rounds = 0;
    while (!timeup() && now() < tend && stall < stallmax) {
        int d = multi_round(prefill); rounds++;
        if (d) { stall = 0; if (verbose) { printf("[%.1fs] mck: N=%d (-%d, round %ld)\n", now() - t0, N, d, rounds); fflush(stdout); } new_best(); }
        else stall++;
    }
    if (verbose) { printf("[%.1fs] mck stop: N=%d rounds=%ld\n", now() - t0, N, rounds); fflush(stdout); }
    if (N < bestN) { wint = 0; new_best(); }
    free(flexc); flexc = NULL; free(own); own = NULL;
}

static uint64_t *ulist; static size_t ulen, ucap; static size_t nunc;
static uint32_t *lastch; static uint64_t iter;

static inline void upush(size_t idx) { if (ulen == ucap) { ucap = ucap ? ucap * 2 : 1024; ulist = realloc(ulist, ucap * sizeof(uint64_t)); } ulist[ulen++] = idx; }
static int cmpu64(const void *a, const void *b) { uint64_t x = *(const uint64_t *)a, y = *(const uint64_t *)b; return x < y ? -1 : x > y; }

static void apply(int r, int c, int nv) {
    uint8_t *row = A + (size_t)r * K; int ov = row[c];
    if (ov == nv) return;
    const uint32_t *L = clist[c]; const uint8_t *P = cpos[c];
    for (size_t e = 0; e < clen; e++) {
        size_t s = L[e]; uint32_t x = tup(row, s); int64_t dx = (int64_t)(nv - ov) * pw[P[e]];
        uint8_t *a = cnt + s * vt + x, *b = cnt + s * vt + (uint32_t)((int64_t)x + dx);
        if (*a < 255) { (*a)--; if (*a == 0) { nunc++; upush(s * vt + x); } }
        if (*b == 0) nunc--;
        if (*b < 255) (*b)++;
    }
    row[c] = (uint8_t)nv;
}

static uint64_t *hk; static uint32_t *hv; static size_t hcap, hn;
static void hreset(void) { if (!hk) { hcap = 1 << 16; hk = malloc(hcap * 8); hv = malloc(hcap * 4); } memset(hk, 0, hcap * 8); hn = 0; }
static inline uint32_t W(uint64_t key) {
    size_t m = hcap - 1, h = (size_t)((key * 0x9E3779B97F4A7C15ULL) >> 20) & m;
    while (hk[h]) { if (hk[h] == key + 1) return hv[h]; h = (h + 1) & m; }
    return 1;
}
static void Wadd(uint64_t key, uint32_t inc) {
    if (2 * (hn + 1) > hcap) {
        size_t oc = hcap; uint64_t *ok = hk; uint32_t *ov = hv;
        hcap *= 2; hk = calloc(hcap, 8); hv = malloc(hcap * 4); hn = 0;
        for (size_t i = 0; i < oc; i++) if (ok[i]) { size_t m = hcap - 1, h = (size_t)(((ok[i] - 1) * 0x9E3779B97F4A7C15ULL) >> 20) & m; while (hk[h]) h = (h + 1) & m; hk[h] = ok[i]; hv[h] = ov[i]; hn++; }
        free(ok); free(ov);
    }
    size_t m = hcap - 1, h = (size_t)((key * 0x9E3779B97F4A7C15ULL) >> 20) & m;
    while (hk[h]) { if (hk[h] == key + 1) { hv[h] += inc; return; } h = (h + 1) & m; }
    hk[h] = key + 1; hv[h] = 1 + inc; hn++;
}

static inline long delta(int r, int c, int nv, int *du) {
    const uint8_t *row = A + (size_t)r * K; int ov = row[c]; long d = 0; int u = 0;
    const uint32_t *L = clist[c]; const uint8_t *P = cpos[c];
    for (size_t e = 0; e < clen; e++) {
        size_t s = L[e]; uint32_t x = tup(row, s); int64_t dx = (int64_t)(nv - ov) * pw[P[e]];
        const uint8_t *base = cnt + s * vt; uint32_t y = (uint32_t)((int64_t)x + dx);
        if (base[x] == 1) { u--; d -= hn ? W(s * vt + x) : 1; }
        if (base[y] == 0) { u++; d += hn ? W(s * vt + y) : 1; }
    }
    *du = u;
    return d;
}

static void rebuild_ulist(void) {
    uint64_t *u = ulist; size_t m = 0;
    for (size_t i = 0; i < ulen; i++) if (cnt[u[i]] == 0) u[m++] = u[i];
    ulen = m;
    if (ulen > 2 * nunc + 64) {
        qsort(u, ulen, sizeof(uint64_t), cmpu64);
        m = 0; for (size_t i = 0; i < ulen; i++) if (i == 0 || u[i] != u[i - 1]) u[m++] = u[i];
        ulen = m;
    }
}

static int pick_unc(size_t *out) {
    uint64_t *u = ulist;
    while (ulen > 0) {
        size_t i = rndn((uint32_t)ulen);
        if (cnt[u[i]] == 0) { *out = u[i]; return 1; }
        u[i] = u[--ulen];
    }
    return 0;
}

static int tenure = 10;
static int useweights = 1;
static double temp = 0;
static double pnoise = 0.01;

static int repair(double budget) {
    double tend = now() + budget;
    ulen = 0; nunc = 0; hreset();
    for (size_t i = 0; i < total; i++) if (!cnt[i]) { nunc++; upush(i); }
    size_t bestu = nunc; int *cr = malloc(sizeof(int) * (size_t)N * T), *cc = malloc(sizeof(int) * (size_t)N * T), *cv = malloc(sizeof(int) * (size_t)N * T);
    uint8_t tv[16];
    while (nunc > 0) {
        iter++;
        if ((iter & 255) == 0) { if (timeup() || now() > tend) break; if (ulen > 4 * nunc + 4096) rebuild_ulist(); }
        size_t u; if (!pick_unc(&u)) { rebuild_ulist(); if (!pick_unc(&u)) break; }
        size_t s = u / vt; uint32_t x = (uint32_t)(u % vt);
        const uint8_t *sc = setcols + s * T;
        for (int j = 0; j < T; j++) tv[j] = (uint8_t)((x / pw[j]) % V);
        int nc = 0;
        for (int r = 0; r < N; r++) {
            const uint8_t *row = A + (size_t)r * K; int mis = 0, mp = -1;
            for (int j = 0; j < T; j++) if (row[sc[j]] != tv[j]) { mis++; mp = j; if (mis > 1) break; }
            if (mis == 1) { cr[nc] = r; cc[nc] = sc[mp]; cv[nc] = tv[mp]; nc++; }
        }
        if (nc == 0) {
            int r = rndn(N), bm = T + 1, bt = 0;
            for (int q = 0; q < N; q++) { const uint8_t *row = A + (size_t)q * K; int mis = 0; for (int j = 0; j < T; j++) mis += row[sc[j]] != tv[j]; if (mis < bm) { bm = mis; r = q; bt = 1; } else if (mis == bm) { bt++; if (rndn(bt) == 0) r = q; } }
            for (int j = 0; j < T; j++) { apply(r, sc[j], tv[j]); lastch[(size_t)r * K + sc[j]] = (uint32_t)iter; }
            continue;
        }
        if (temp > 0) {
            int i = rndn(nc), du; delta(cr[i], cc[i], cv[i], &du);
            if (du >= 0 || (rnd() >> 11) * (1.0 / 9007199254740992.0) < exp(du / temp)) apply(cr[i], cc[i], cv[i]);
            if (nunc < bestu) bestu = nunc;
            continue;
        }
        int bi = -1, ties = 0; long bd = -(1L << 60);
        if ((rnd() >> 11) * (1.0 / 9007199254740992.0) < pnoise) bi = rndn(nc);
        else for (int i = 0; i < nc; i++) {
            int du; long d = delta(cr[i], cc[i], cv[i], &du);
            int tabu = lastch[(size_t)cr[i] * K + cc[i]] && iter - lastch[(size_t)cr[i] * K + cc[i]] < (uint64_t)tenure;
            if (tabu && !((long)nunc - du < (long)bestu)) continue;
            if (d > bd) { bd = d; bi = i; ties = 1; } else if (d == bd) { ties++; if (rndn(ties) == 0) bi = i; }
        }
        if (bi < 0) bi = rndn(nc);
        apply(cr[bi], cc[bi], cv[bi]); lastch[(size_t)cr[bi] * K + cc[bi]] = (uint32_t)iter;
        if (useweights && bd <= 0) { for (size_t i = 0; i < ulen; i++) if (cnt[ulist[i]] == 0) Wadd(ulist[i], 1); }
        if (nunc < bestu) bestu = nunc;
        if (verbose > 1 && (iter % 20000) == 0) { printf("    iter=%llu unc=%zu best=%zu\n", (unsigned long long)iter, nunc, bestu); fflush(stdout); }
    }
    free(cr); free(cc); free(cv);
    return nunc == 0;
}

static void run_del(double perrow, int tries) {
    uint8_t *save = malloc((size_t)N * K);
    lastch = calloc((size_t)N * K, sizeof(uint32_t));
    int fails = 0;
    while (!timeup()) {
        int saveN = N; memcpy(save, A, (size_t)N * K);
        build_counts();
        long bu = 1L << 60; int br = -1, ties = 0;
        for (int r = 0; r < N; r++) {
            const uint8_t *row = A + (size_t)r * K; long u = 0;
            for (size_t s = 0; s < nsets; s++) u += (cnt[s * vt + tup(row, s)] == 1);
            if (fails > 0) u += rndn(1 + (uint32_t)(u / 4 + fails));
            if (u < bu) { bu = u; br = r; ties = 1; } else if (u == bu) { ties++; if (rndn(ties) == 0) br = r; }
        }
        const uint8_t *row = A + (size_t)br * K;
        for (size_t s = 0; s < nsets; s++) { uint8_t *p = cnt + s * vt + tup(row, s); if (*p < 255) (*p)--; }
        delete_row(br);
        memset(lastch, 0, (size_t)N * K * sizeof(uint32_t));
        if (verbose) { printf("[%.1fs] del: removed row (unique=%ld), N=%d, repairing\n", now() - t0, bu, N); fflush(stdout); }
        if (repair(perrow)) { fails = 0; new_best(); }
        else {
            if (verbose) { printf("[%.1fs] del: repair failed (unc=%zu)\n", now() - t0, nunc); fflush(stdout); }
            N = saveN; memcpy(A, save, (size_t)N * K);
            if (++fails >= tries) break;
        }
    }
    free(save); free(lastch); lastch = NULL;
}

static void usage(void) {
    fprintf(stderr,
        "nck -i IN -t T -v V [-k KEEP_FIRST_K_COLS] [-o OUTDIR] [-m nck|del|both|fix|stat] [-T SEC] [-s SEED]\n"
        "    [-S STALL] [-p PREFILL] [-R SEC_PER_ROW] [-n TRIES] [-u TENURE] [-z NOISE] [-w 0|1] [-a TEMP] [-q|-V]\n"
        "IN: array file (rows of symbols, '-' = don't care, .gz ok, '-' = stdin)\n"
        "Writes OUTDIR/CA_N_t_k_v.txt for every new smaller N (checked internally).\n");
    exit(2);
}

int main(int argc, char **argv) {
    const char *in = NULL, *mode = "both"; int stallmax = 20000, tries = 5, keepk = 0; double prefill = 1.0, perrow = 60; uint64_t seed = 0;
    int o;
    while ((o = getopt(argc, argv, "i:t:v:k:o:m:T:s:S:p:R:n:u:z:w:a:M:W:qVh")) != -1) switch (o) {
        case 'i': in = optarg; break; case 't': T = atoi(optarg); break; case 'v': V = atoi(optarg); break; case 'k': keepk = atoi(optarg); break;
        case 'o': outdir = optarg; break; case 'm': mode = optarg; break; case 'T': tlimit = atof(optarg); break;
        case 's': seed = strtoull(optarg, NULL, 10); break; case 'S': stallmax = atoi(optarg); break;
        case 'p': prefill = atof(optarg); break; case 'R': perrow = atof(optarg); break; case 'n': tries = atoi(optarg); break;
        case 'u': tenure = atoi(optarg); break; case 'z': pnoise = atof(optarg); break; case 'w': useweights = atoi(optarg); break; case 'a': temp = atof(optarg); break; case 'M': mcand = atoi(optarg); break; case 'W': wint = atof(optarg); break;
        case 'q': verbose = 0; break; case 'V': verbose = 2; break; default: usage();
    }
    if (!in || T < 2 || T > 16 || V < 2 || V > 255) usage();
    if (seed) { rng_s ^= seed * 0x9E3779B97F4A7C15ULL; if (!rng_s) rng_s = 1; for (int i = 0; i < 20; i++) rnd(); }
    signal(SIGINT, onsig); signal(SIGTERM, onsig);
    t0 = now();
    mkdir(outdir, 0755);
    read_array(in);
    if (keepk > 0 && keepk < K) { for (int r = 0; r < N; r++) memmove(A + (size_t)r * keepk, A + (size_t)r * K, keepk); K = keepk; }
    if (K < T) die("k < t");
    setup();
    printf("input: N=%d t=%d k=%d v=%d sets=%zu tuples=%zu mem=%.1fMB\n", N, T, K, V, nsets, total, total / 1048576.0); fflush(stdout);
    build_counts();
    size_t u0 = count_uncovered();
    if (u0) {
        printf("input is NOT a covering array: %zu uncovered tuples\n", u0);
        if (strcmp(mode, "fix")) return 1;
        lastch = calloc((size_t)N * K, sizeof(uint32_t));
        if (!repair(tlimit)) { printf("fix failed: %zu uncovered\n", nunc); return 1; }
        if (!fullcheck()) die("internal check failed");
        write_best(); printf("fixed at N=%d\n", N); return 0;
    }
    bestN = N;
    if (!strcmp(mode, "stat")) {
        ord = malloc(N * sizeof(int)); flexc = calloc(N, sizeof(int)); tsets = malloc(nsets * sizeof(uint32_t));
        long minu = 1L << 60; double sumu = 0;
        for (int r = 0; r < N; r++) { const uint8_t *row = A + (size_t)r * K; long u = 0; for (size_t s = 0; s < nsets; s++) u += (cnt[s * vt + tup(row, s)] == 1); if (u < minu) minu = u; sumu += u; }
        int tg = -1, st = 0; int N0 = N;
        nck_round(1.0, &tg, &st);
        long fl = 0; int mx = 0; for (int r = 0; r < N; r++) { fl += flexc[r]; if (flexc[r] > mx) mx = flexc[r]; }
        printf("stat: N=%d k=%d flex_frac=%.4f max_row_flex=%d/%d min_unique=%ld mean_unique=%.1f deleted_in_one_round=%d sets_per_row=%zu\n", N0, K, (double)fl / ((double)N * K), mx, K, minu, sumu / N0, N0 - N, nsets);
        return 0;
    }
    if (!strcmp(mode, "nck") || !strcmp(mode, "both")) run_nck(!strcmp(mode, "both") ? tlimit * 0.5 : tlimit, stallmax, prefill);
    if (!strcmp(mode, "mck") || !strcmp(mode, "mboth")) run_mck(!strcmp(mode, "mboth") ? tlimit * 0.5 : tlimit, stallmax, prefill);
    if (!strcmp(mode, "del") || !strcmp(mode, "both") || !strcmp(mode, "mboth")) { if (N < bestN) { wint = 0; new_best(); } run_del(perrow, tries); }
    if (N < bestN) { wint = 0; new_best(); }
    printf("final: best N=%d (start %s)\n", bestN, in);
    return 0;
}
