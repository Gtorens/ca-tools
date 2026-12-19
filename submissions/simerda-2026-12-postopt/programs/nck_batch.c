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
static double wint = 0;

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

static void new_best(void) {
    if (N < bestN) {
        if (!fullcheck()) die("internal check failed");
        bestN = N; write_best();
    }
}

static int *ord, *flexc, *uniq;
static uint32_t *tsets;
static uint32_t *stampv; static uint8_t *c2; static uint32_t gen; static int *claim;
static int ordmode = 2, tgmode = 2; static long rcount;
static uint8_t *Ao; static double gt0, gt1, gt2;

static int nck_round(double prefill, int *target_io, int *stuck) {
    double tm0 = now();
    rcount++;
    int om = ordmode == 2 ? (int)(rcount % 3) : ordmode;
    int gm = tgmode == 2 ? (int)((rcount / 3) % 2) : tgmode;
    for (int i = 0; i < N; i++) ord[i] = i;
    for (int i = N - 1; i > 0; i--) { int j = rndn(i + 1); int x = ord[i]; ord[i] = ord[j]; ord[j] = x; }
    int *key = gm == 1 ? uniq : flexc;
    if (om == 0 || om == 2) {
        int *kk = om == 0 ? flexc : uniq; int mx = 0;
        for (int i = 0; i < N; i++) if (kk[i] > mx) mx = kk[i];
        int *bucket = calloc((size_t)mx + 2, sizeof(int)); int *tmp = malloc(N * sizeof(int));
        for (int i = 0; i < N; i++) bucket[(om == 0 ? kk[ord[i]] : mx - kk[ord[i]]) + 1]++;
        for (int i = 1; i <= mx + 1; i++) bucket[i] += bucket[i - 1];
        for (int i = 0; i < N; i++) tmp[bucket[om == 0 ? kk[ord[i]] : mx - kk[ord[i]]]++] = ord[i];
        memcpy(ord, tmp, N * sizeof(int)); free(tmp); free(bucket);
    }
    int target = -1;
    if (gm == 1) { long bu = 1L << 60; int ties = 0; for (int r = 0; r < N; r++) { if (uniq[r] < bu) { bu = uniq[r]; target = r; ties = 1; } else if (uniq[r] == bu) { ties++; if (rndn(ties) == 0) target = r; } } }
    else { int bf = -1, ties = 0; for (int r = 0; r < N; r++) { if (key[r] > bf) { bf = key[r]; target = r; ties = 1; } else if (key[r] == bf) { ties++; if (rndn(ties) == 0) target = r; } } }
    if (*target_io >= 0 && *target_io < N && *stuck < 50) target = *target_io;
    { int pos = -1; for (int i = 0; i < N; i++) if (ord[i] == target) { pos = i; break; } memmove(ord + pos, ord + pos + 1, (N - 1 - pos) * sizeof(int)); ord[N - 1] = target; }
    gt0 = now() - tm0;
    for (int i = 0; i < N; i++) memcpy(Ao + (size_t)i * K, A + (size_t)ord[i] * K, K);
    memset(need, 0, (size_t)N * K);
    memset(uniq, 0, N * sizeof(int));
    size_t ntar = 0;
    for (size_t s = 0; s < nsets; s++) {
        const uint8_t *sc = setcols + s * T;
        if (++gen == 0) { memset(stampv, 0, vt * sizeof(uint32_t)); gen = 1; }
        for (int i = 0; i < N; i++) {
            const uint8_t *row = Ao + (size_t)i * K; uint32_t x = 0;
            for (int j = 0; j < T; j++) x += row[sc[j]] * pw[j];
            if (stampv[x] != gen) { stampv[x] = gen; c2[x] = 1; claim[x] = i; uint8_t *nr = need + (size_t)ord[i] * K; for (int j = 0; j < T; j++) nr[sc[j]] = 1; if (i == N - 1) tsets[ntar++] = (uint32_t)s; }
            else if (c2[x] < 2) c2[x] = 2;
        }
        if ((size_t)N > vt / 2) { for (size_t x = 0; x < vt; x++) if (c2[x] == 1 && stampv[x] == gen) uniq[ord[claim[x]]]++; }
        else for (int i = 0; i < N; i++) {
            const uint8_t *row = Ao + (size_t)i * K; uint32_t x = 0;
            for (int j = 0; j < T; j++) x += row[sc[j]] * pw[j];
            if (c2[x] == 1) uniq[ord[i]]++;
        }
    }
    double tm1 = now(); gt1 = tm1 - tm0;
    int deleted = 0;
    for (int r = N - 1; r >= 0; r--) {
        int f = 0; const uint8_t *nr = need + (size_t)r * K; for (int c = 0; c < K; c++) f += !nr[c];
        flexc[r] = f;
    }
    for (int r = N - 1; r >= 0; r--) if (flexc[r] == K) { flexc[r] = flexc[N - 1]; uniq[r] = uniq[N - 1]; delete_row(r); deleted++; }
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
    gt2 = now() - tm1;
    if (moved == ntar) { flexc[target] = flexc[N - 1]; uniq[target] = uniq[N - 1]; delete_row(target); *target_io = -1; *stuck = 0; return 1; }
    for (int r = 0; r < N; r++) {
        if (r == target) continue;
        uint8_t *row = A + (size_t)r * K; const uint8_t *nr = need + (size_t)r * K;
        for (int c = 0; c < K; c++) if (!nr[c] && (prefill >= 1.0 || (rnd() >> 11) * (1.0 / 9007199254740992.0) < prefill)) row[c] = (uint8_t)rndn(V);
    }
    for (int r = 0; r < N; r++) { int f = 0; const uint8_t *nr = need + (size_t)r * K; for (int c = 0; c < K; c++) f += !nr[c]; flexc[r] = f; }
    if (*target_io == target) (*stuck)++; else { *target_io = target; *stuck = 0; }
    if (verbose > 1) { printf("  nck N=%d om=%d gm=%d target=%d resp=%zu moved=%zu flex=%d tcount=%.2f tmove=%.2f\n", N, om, gm, target, ntar, moved, flexc[target], tm1 - tm0, now() - tm1); fflush(stdout); }
    return 0;
}


static int B = 1; static int *tgl, *tgst, ntgl; static uint32_t *tsb; static size_t *ntb; static uint8_t *isT, *delm;

static int nck_round_b(double prefill) {
    double tm0 = now();
    rcount++;
    int om = ordmode == 2 ? (int)(rcount % 3) : ordmode;
    int gm = tgmode == 2 ? (int)((rcount / 3) % 2) : tgmode;
    for (int i = 0; i < N; i++) ord[i] = i;
    for (int i = N - 1; i > 0; i--) { int j = rndn(i + 1); int x = ord[i]; ord[i] = ord[j]; ord[j] = x; }
    if (om == 0 || om == 2) {
        int *kk = om == 0 ? flexc : uniq; int mx = 0;
        for (int i = 0; i < N; i++) if (kk[i] > mx) mx = kk[i];
        int *bucket = calloc((size_t)mx + 2, sizeof(int)); int *tmp = malloc(N * sizeof(int));
        for (int i = 0; i < N; i++) bucket[(om == 0 ? kk[ord[i]] : mx - kk[ord[i]]) + 1]++;
        for (int i = 1; i <= mx + 1; i++) bucket[i] += bucket[i - 1];
        for (int i = 0; i < N; i++) tmp[bucket[om == 0 ? kk[ord[i]] : mx - kk[ord[i]]]++] = ord[i];
        memcpy(ord, tmp, N * sizeof(int)); free(tmp); free(bucket);
    }
    memset(isT, 0, N);
    int m = 0;
    for (int i = 0; i < ntgl; i++) if (tgl[i] >= 0 && tgl[i] < N && tgst[i] < 50 && !isT[tgl[i]]) { tgl[m] = tgl[i]; tgst[m] = tgst[i]; isT[tgl[m]] = 1; m++; }
    ntgl = m;
    int bb = B < N / 2 ? B : N / 2;
    while (ntgl < bb) {
        int best = -1; long bk = -(1L << 60); int ties = 0;
        for (int r = 0; r < N; r++) {
            if (isT[r]) continue;
            long kv = gm == 1 ? -(long)uniq[r] : (long)flexc[r];
            if (kv > bk) { bk = kv; best = r; ties = 1; } else if (kv == bk) { ties++; if (rndn(ties) == 0) best = r; }
        }
        if (best < 0) break;
        tgl[ntgl] = best; tgst[ntgl] = 0; isT[best] = 1; ntgl++;
    }
    { int w = 0; for (int i = 0; i < N; i++) if (!isT[ord[i]]) ord[w++] = ord[i]; for (int b = 0; b < ntgl; b++) ord[w++] = tgl[b]; }
    for (int i = 0; i < N; i++) memcpy(Ao + (size_t)i * K, A + (size_t)ord[i] * K, K);
    memset(need, 0, (size_t)N * K);
    memset(uniq, 0, N * sizeof(int));
    for (int b = 0; b < ntgl; b++) ntb[b] = 0;
    int base = N - ntgl;
    for (size_t s = 0; s < nsets; s++) {
        const uint8_t *sc = setcols + s * T;
        if (++gen == 0) { memset(stampv, 0, vt * sizeof(uint32_t)); gen = 1; }
        for (int i = 0; i < N; i++) {
            const uint8_t *row = Ao + (size_t)i * K; uint32_t x = 0;
            for (int j = 0; j < T; j++) x += row[sc[j]] * pw[j];
            if (stampv[x] != gen) { stampv[x] = gen; c2[x] = 1; claim[x] = i; uint8_t *nr = need + (size_t)ord[i] * K; for (int j = 0; j < T; j++) nr[sc[j]] = 1; if (i >= base) { int b = i - base; tsb[(size_t)b * nsets + ntb[b]++] = (uint32_t)s; } }
            else if (c2[x] < 2) c2[x] = 2;
        }
        if ((size_t)N > vt / 2) { for (size_t x = 0; x < vt; x++) if (c2[x] == 1 && stampv[x] == gen) uniq[ord[claim[x]]]++; }
        else for (int i = 0; i < N; i++) {
            const uint8_t *row = Ao + (size_t)i * K; uint32_t x = 0;
            for (int j = 0; j < T; j++) x += row[sc[j]] * pw[j];
            if (c2[x] == 1) uniq[ord[i]]++;
        }
    }
    double tm1 = now(); gt1 = tm1 - tm0;
    memset(delm, 0, N);
    int ndel = 0;
    for (int r = 0; r < N; r++) {
        int f = 0; const uint8_t *nr = need + (size_t)r * K; for (int c = 0; c < K; c++) f += !nr[c];
        flexc[r] = f;
        if (f == K) { delm[r] = 1; ndel++; }
    }
    for (int b = 0; b < ntgl; b++) {
        int target = tgl[b];
        if (delm[target]) continue;
        const uint8_t *trow = A + (size_t)target * K;
        uint32_t *ts = tsb + (size_t)b * nsets; size_t nt = ntb[b];
        for (size_t i = nt; i > 1; i--) { size_t j = rndn((uint32_t)i); uint32_t x = ts[i - 1]; ts[i - 1] = ts[j]; ts[j] = x; }
        size_t moved = 0;
        for (size_t i = 0; i < nt; i++) {
            size_t s = ts[i]; const uint8_t *sc = setcols + s * T;
            int best = -1, bestch = 1 << 30, ties = 0;
            for (int r = 0; r < N; r++) {
                if (isT[r] || delm[r]) continue;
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
        if (moved == nt) { delm[target] = 1; ndel++; }
        else tgst[b]++;
        if (verbose > 1) { printf("  b=%d target=%d resp=%zu moved=%zu\n", b, target, nt, moved); fflush(stdout); }
    }
    gt2 = now() - tm1;
    for (int r = 0; r < N; r++) {
        if (isT[r] || delm[r]) continue;
        uint8_t *row = A + (size_t)r * K; const uint8_t *nr = need + (size_t)r * K;
        for (int c = 0; c < K; c++) if (!nr[c] && (prefill >= 1.0 || (rnd() >> 11) * (1.0 / 9007199254740992.0) < prefill)) row[c] = (uint8_t)rndn(V);
    }
    for (int r = 0; r < N; r++) { int f = 0; const uint8_t *nr = need + (size_t)r * K; for (int c = 0; c < K; c++) f += !nr[c]; flexc[r] = f; }
    if (ndel) {
        int *remap = malloc(N * sizeof(int)); int w = 0;
        for (int r = 0; r < N; r++) { if (delm[r]) { remap[r] = -1; continue; } remap[r] = w; if (w != r) { memcpy(A + (size_t)w * K, A + (size_t)r * K, K); flexc[w] = flexc[r]; uniq[w] = uniq[r]; } w++; }
        m = 0; for (int b = 0; b < ntgl; b++) { int nr2 = remap[tgl[b]]; if (nr2 >= 0) { tgl[m] = nr2; tgst[m] = tgst[b]; m++; } }
        ntgl = m; N = w; free(remap);
    }
    return ndel;
}

static void run_nck(double budget, int stallmax, double prefill) {
    double tend = now() + budget;
    ord = realloc(ord, N * sizeof(int)); flexc = calloc(N, sizeof(int)); uniq = calloc(N, sizeof(int)); tsets = realloc(tsets, nsets * sizeof(uint32_t));
    Ao = realloc(Ao, (size_t)N * K); stampv = calloc(vt, sizeof(uint32_t)); c2 = calloc(vt, 1); claim = calloc(vt, sizeof(int)); gen = 0;
    double lastw = now();
    tgl = calloc(B, sizeof(int)); tgst = calloc(B, sizeof(int)); ntgl = 0; tsb = malloc((size_t)B * nsets * sizeof(uint32_t)); ntb = calloc(B, sizeof(size_t)); isT = malloc(N); delm = malloc(N);
    int target = -1, stuck = 0, stall = 0; long rounds = 0;
    while (!timeup() && now() < tend && stall < stallmax) {
        int d = B > 1 ? nck_round_b(prefill) : nck_round(prefill, &target, &stuck); rounds++;
        if (d) { stall = 0; if (verbose) { printf("[%.1fs] nck: N=%d (round %ld) %.2f %.2f %.2f\n", now() - t0, N, rounds, gt0, gt1, gt2); fflush(stdout); } if (now() - lastw > wint) { new_best(); lastw = now(); } }
        else stall++;
    }
    new_best();
    if (verbose) { printf("[%.1fs] nck stop: N=%d rounds=%ld\n", now() - t0, N, rounds); fflush(stdout); }
    free(flexc); flexc = NULL; free(uniq); uniq = NULL; free(stampv); free(c2); free(claim);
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
            int r = rndn(N);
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
    while ((o = getopt(argc, argv, "i:t:v:k:o:m:T:s:S:p:R:n:u:z:w:a:qVhO:G:W:B:")) != -1) switch (o) {
        case 'i': in = optarg; break; case 't': T = atoi(optarg); break; case 'v': V = atoi(optarg); break; case 'k': keepk = atoi(optarg); break;
        case 'o': outdir = optarg; break; case 'm': mode = optarg; break; case 'T': tlimit = atof(optarg); break;
        case 's': seed = strtoull(optarg, NULL, 10); break; case 'S': stallmax = atoi(optarg); break;
        case 'p': prefill = atof(optarg); break; case 'R': perrow = atof(optarg); break; case 'n': tries = atoi(optarg); break;
        case 'u': tenure = atoi(optarg); break; case 'z': pnoise = atof(optarg); break; case 'w': useweights = atoi(optarg); break; case 'a': temp = atof(optarg); break;
        case 'O': ordmode = atoi(optarg); break; case 'G': tgmode = atoi(optarg); break; case 'W': wint = atof(optarg); break; case 'B': B = atoi(optarg); break;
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
        ord = malloc(N * sizeof(int)); flexc = calloc(N, sizeof(int)); uniq = calloc(N, sizeof(int)); tsets = malloc(nsets * sizeof(uint32_t)); Ao = malloc((size_t)N * K); stampv = calloc(vt, sizeof(uint32_t)); c2 = calloc(vt, 1); claim = calloc(vt, sizeof(int)); ordmode = 0; tgmode = 0;
        long minu = 1L << 60; double sumu = 0;
        for (int r = 0; r < N; r++) { const uint8_t *row = A + (size_t)r * K; long u = 0; for (size_t s = 0; s < nsets; s++) u += (cnt[s * vt + tup(row, s)] == 1); if (u < minu) minu = u; sumu += u; }
        int tg = -1, st = 0; int N0 = N;
        nck_round(1.0, &tg, &st);
        long fl = 0; int mx = 0; for (int r = 0; r < N; r++) { fl += flexc[r]; if (flexc[r] > mx) mx = flexc[r]; }
        printf("stat: N=%d k=%d flex_frac=%.4f max_row_flex=%d/%d min_unique=%ld mean_unique=%.1f deleted_in_one_round=%d sets_per_row=%zu\n", N0, K, (double)fl / ((double)N * K), mx, K, minu, sumu / N0, N0 - N, nsets);
        return 0;
    }
    if (!strcmp(mode, "nck") || !strcmp(mode, "both")) run_nck(!strcmp(mode, "both") ? tlimit * 0.5 : tlimit, stallmax, prefill);
    if (!strcmp(mode, "del") || !strcmp(mode, "both")) run_del(perrow, tries);
    printf("final: best N=%d (start %s)\n", bestN, in);
    return 0;
}
