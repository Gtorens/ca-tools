/* ca_count (2026-11-29) - exact strength-t coverage checker for covering arrays whose
 * ca_verify does not fit in memory.
 *
 * Same arguments, input conventions, stdout lines and exit codes as ca_verify.c, so that
 * tools/check_submission.py and tools/ca_shard_merge.py read its output unchanged:
 *
 *   ca_count FILE t v [threads] [SHARD/NSHARDS[/p]] [--fail-fast]
 *   exit 0 = full coverage verified, 1 = coverage gaps found, 2 = error
 *
 * Method. Every t-set of columns c0 < c1 < ... < c(t-1) is checked on its own: the rows are
 * read once, each row's value tuple on the t columns is marked in a bitmap of v^t bits, and the
 * t-set covers when every bit is set. To avoid recomputing the first t-1 columns for every last
 * column d, the tuple of a row on c0..c(j) is kept as an integer class (class(j) = class(j-1) * v
 * + A[r][c(j)]), one array of N classes per depth, along a depth-first enumeration of the
 * (t-1)-sets. The work is C(k,t) passes over N rows. Memory: the array (N k bytes, column-major),
 * and per thread t-1 class arrays of N 32-bit integers and one bitmap of v^t bits. ca_verify
 * instead keeps bitsets of all rows for every (column, value) and per class of v^(t-1), which is
 * much faster but needs far more memory on arrays with millions of rows.
 *
 * A row with a don't-care ('-', '*', 'NA', 'x') in one of the t columns contributes nothing to
 * that t-set, as in ca_verify. Shards: SHARD/NSHARDS keeps the t-sets whose smallest column is
 * SHARD mod NSHARDS. SHARD/NSHARDS/p keeps those whose first two columns (a, b) are pair number
 * SHARD mod NSHARDS in lexicographic order (t >= 3). The shards partition the C(k,t) t-sets as in
 * ca_verify, and each prints the number of t-sets it checked.
 *
 * Gap examples: at most ten, the lexicographically first gapped t-sets with the smallest missing
 * tuple of each. ca_verify chooses its ten examples differently. The verdict, the number of
 * gapped t-sets and the number of missing tuples are the same.
 *
 * Build: cc -O3 -pthread -o ca_count ca_count.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <ctype.h>
#include <pthread.h>
#include <time.h>

#define MAX_MISS_REPORT 10
#define WILDCARD -1
#define MAXT 31
#define MAXNT 64
#define BAD 0xFFFFFFFFu
#define VT_MAX (1LL << 34)            /* bitmap of at most 2 GB per thread */

static int N, K, T, V, NT = 4;
static long long VT;
static int8_t *C;                     /* column-major: C[c*N + r] */
static int shard_i = 0, shard_n = 1, pair_mode = 0, fail_fast = 0;
static int n_units, *unit_a, *unit_b;
static volatile int g_stop = 0;
static int next_unit = 0;
static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;

typedef struct { int cols[MAXT]; long long tuple; } Example;
typedef struct {
    long long combos, gaps, missing;
    Example ex[MAX_MISS_REPORT]; int n_ex;
    uint32_t *cls[MAXT]; uint64_t *bm; int cols[MAXT];
} Work;

static void die(const char *m) { fprintf(stderr, "%s\n", m); exit(2); }
static void *xcalloc(size_t n, size_t s) { void *p = calloc(n, s); if (!p) die("alloc fail"); return p; }

static int cmp_cols(const int *a, const int *b) {
    for (int i = 0; i < T; i++) if (a[i] != b[i]) return a[i] < b[i] ? -1 : 1;
    return 0;
}
static int cmp_example(const void *x, const void *y) {
    const Example *a = x, *b = y;
    int c = cmp_cols(a->cols, b->cols);
    if (c) return c;
    return a->tuple < b->tuple ? -1 : a->tuple > b->tuple;
}
static void keep_example(Work *w, long long tuple) {
    Example e; memcpy(e.cols, w->cols, sizeof e.cols); e.tuple = tuple;
    if (w->n_ex < MAX_MISS_REPORT) { w->ex[w->n_ex++] = e; }
    else if (cmp_example(&e, &w->ex[w->n_ex - 1]) < 0) w->ex[w->n_ex - 1] = e;
    else return;
    qsort(w->ex, w->n_ex, sizeof(Example), cmp_example);
}

/* class array for depth j (column w->cols[j]) from depth j-1 */
static void make_class(Work *w, int j) {
    const int8_t *col = C + (size_t)w->cols[j] * N;
    uint32_t *out = w->cls[j];
    if (j == 0) {
        for (int r = 0; r < N; r++) out[r] = col[r] == WILDCARD ? BAD : (uint32_t)col[r];
    } else {
        const uint32_t *in = w->cls[j - 1];
        for (int r = 0; r < N; r++)
            out[r] = (in[r] == BAD || col[r] == WILDCARD) ? BAD : in[r] * (uint32_t)V + (uint32_t)col[r];
    }
}

/* check the t-set w->cols[0..T-1], the first T-1 of whose classes are in w->cls[T-2] */
static void check_tset(Work *w) {
    size_t words = (size_t)((VT + 63) / 64);
    memset(w->bm, 0, words * 8);
    const int8_t *col = C + (size_t)w->cols[T - 1] * N;
    uint64_t *bm = w->bm;
    if (T == 1) {
        for (int r = 0; r < N; r++) if (col[r] != WILDCARD) bm[col[r] >> 6] |= 1ULL << (col[r] & 63);
    } else {
        const uint32_t *cl = w->cls[T - 2];
        for (int r = 0; r < N; r++) {
            uint32_t c = cl[r];
            if (c == BAD || col[r] == WILDCARD) continue;
            uint64_t idx = (uint64_t)c * (uint64_t)V + (uint64_t)col[r];
            bm[idx >> 6] |= 1ULL << (idx & 63);
        }
    }
    w->combos++;
    long long seen = 0;
    size_t full = (size_t)(VT / 64);
    for (size_t i = 0; i < full; i++) seen += __builtin_popcountll(bm[i]);
    int rest = (int)(VT % 64);
    if (rest) seen += __builtin_popcountll(bm[full] & ((1ULL << rest) - 1));
    if (seen == VT) return;
    w->gaps++; w->missing += VT - seen;
    for (long long i = 0; i < VT; i++)
        if (!((bm[i >> 6] >> (i & 63)) & 1)) { keep_example(w, i); break; }
    if (fail_fast) g_stop = 1;
}

/* depth-first over columns w->cols[j..T-1], each larger than the one before */
static void dfs(Work *w, int j) {
    if (g_stop) return;
    if (j == T - 1) {
        for (int d = w->cols[j - 1] + 1; d < K && !g_stop; d++) {
            w->cols[j] = d;
            check_tset(w);
        }
        return;
    }
    for (int c = w->cols[j - 1] + 1; c <= K - (T - j) && !g_stop; c++) {
        w->cols[j] = c;
        make_class(w, j);
        dfs(w, j + 1);
    }
}

static void *worker(void *arg) {
    Work *w = arg;
    for (;;) {
        pthread_mutex_lock(&mu);
        int u = next_unit++;
        pthread_mutex_unlock(&mu);
        if (u >= n_units || g_stop) break;
        w->cols[0] = unit_a[u];
        if (T == 1) { check_tset(w); continue; }
        make_class(w, 0);
        if (pair_mode) {
            w->cols[1] = unit_b[u];
            make_class(w, 1);
            if (T == 2) check_tset(w); else dfs(w, 2);
        } else {
            dfs(w, 1);
        }
    }
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr, "usage: %s FILE t v [threads] [SHARD/NSHARDS[/p]] [--fail-fast]\n", argv[0]);
        return 2;
    }
    const char *path = argv[1];
    T = atoi(argv[2]); V = atoi(argv[3]);
    int saw_threads = 0;
    for (int i = 4; i < argc; i++) {
        if (!strcmp(argv[i], "--fail-fast")) { fail_fast = 1; continue; }
        if (strchr(argv[i], '/')) {
            char mode = 0;
            int got = sscanf(argv[i], "%d/%d/%c", &shard_i, &shard_n, &mode);
            if ((got != 2 && !(got == 3 && mode == 'p')) || shard_n < 1 || shard_i < 0 || shard_i >= shard_n) {
                fprintf(stderr, "bad shard spec %s (want SHARD/NSHARDS or SHARD/NSHARDS/p with 0 <= SHARD < NSHARDS)\n", argv[i]);
                return 2;
            }
            pair_mode = got == 3;
            continue;
        }
        if (!saw_threads) { NT = atoi(argv[i]); saw_threads = 1; continue; }
        fprintf(stderr, "unexpected argument %s\n", argv[i]);
        return 2;
    }
    if (pair_mode && T < 3) { fprintf(stderr, "shards by column pairs need t >= 3\n"); return 2; }
    if (T < 1 || T > MAXT || V < 2 || V > 127 || NT < 1 || NT > MAXNT) { fprintf(stderr, "bad parameters\n"); return 2; }
    VT = 1;
    for (int i = 0; i < T; i++) {
        VT *= V;
        if (VT > VT_MAX) { fprintf(stderr, "v^t above 2^34, out of range for ca_count\n"); return 2; }
    }
    if (T > 1 && VT / V > 0xFFFFFFFELL) { fprintf(stderr, "v^(t-1) too large\n"); return 2; }

    /* ---- read the array (the tokenizer of ca_verify) ---- */
    FILE *f = fopen(path, "r");
    if (!f) { fprintf(stderr, "cannot open %s\n", path); return 2; }
    size_t cap = 1 << 20, n_entries = 0;
    int8_t *buf = malloc(cap);
    if (!buf) die("alloc fail");
    int cols = -1, cur_cols = 0, minv = 127, maxv = -2;
    char *line = NULL; size_t lcap = 0; ssize_t llen;
    while ((llen = getline(&line, &lcap, f)) != -1) {
        char *p = line;
        cur_cols = 0;
        int any = 0;
        while (*p) {
            while (*p && (*p == ' ' || *p == '\t' || *p == ',' || *p == '\r' || *p == '\n')) p++;
            if (!*p) break;
            long val;
            if (*p == '-' && !isdigit((unsigned char)p[1])) { val = WILDCARD; p++; }
            else if ((*p == '*') || (*p == 'x') || (*p == 'X')) { val = WILDCARD; p++; }
            else if ((p[0] == 'N' || p[0] == 'n') && (p[1] == 'A' || p[1] == 'a')) { val = WILDCARD; p += 2; }
            else if (isdigit((unsigned char)*p) || (*p == '-' && isdigit((unsigned char)p[1]))) val = strtol(p, &p, 10);
            else { p++; continue; }
            if (val > 127 || val < -128) { fprintf(stderr, "symbol %ld out of range for v=%d\n", val, V); return 2; }
            if (n_entries >= cap) { cap <<= 1; buf = realloc(buf, cap); if (!buf) die("alloc fail"); }
            buf[n_entries++] = (int8_t)val;
            if (val != WILDCARD) { if (val < minv) minv = (int)val; if (val > maxv) maxv = (int)val; }
            cur_cols++; any = 1;
        }
        if (!any) continue;
        if (cols == -1) cols = cur_cols;
        else if (cur_cols != cols) { fprintf(stderr, "ragged row (got %d entries, expected %d)\n", cur_cols, cols); return 2; }
    }
    free(line);
    fclose(f);
    if (cols < T) { fprintf(stderr, "fewer columns than t\n"); return 2; }
    K = cols; N = (int)(n_entries / cols);
    int shift = 0;
    if (minv == 1 && maxv == V) shift = 1;
    else if (minv == 0 && maxv == V - 1) shift = 0;
    else if (maxv - shift >= V || minv < WILDCARD) {
        fprintf(stderr, "symbols out of range for v=%d (saw %d..%d)\n", V, minv, maxv);
        return 2;
    }
    C = malloc((size_t)N * K);
    if (!C) die("alloc fail");
    for (int r = 0; r < N; r++)
        for (int c = 0; c < K; c++) {
            int8_t x = buf[(size_t)r * K + c];
            C[(size_t)c * N + r] = (x == WILDCARD) ? WILDCARD : (int8_t)(x - shift);
        }
    free(buf);

    size_t per_thread = (size_t)(T > 1 ? T - 1 : 0) * N * 4 + (size_t)((VT + 63) / 64) * 8;
    fprintf(stderr, "read %d rows x %d columns over v=%d (t=%d, %d threads); memory %.2f GB array + %.2f GB per thread\n",
            N, K, V, T, NT, (double)N * K / 1e9, per_thread / 1e9);
    if (pair_mode)
        fprintf(stderr, "shard %d of %d by column pairs: column sets whose first two columns (a, b) are pair %d mod %d "
                "in lexicographic order\n", shard_i, shard_n, shard_i, shard_n);
    else if (shard_n > 1)
        fprintf(stderr, "shard %d of %d: column sets whose smallest column is %d mod %d\n", shard_i, shard_n, shard_i, shard_n);

    /* ---- work units: smallest column a, or pair (a, b), in this shard ---- */
    unit_a = xcalloc((size_t)K * K + 1, sizeof(int));
    unit_b = xcalloc((size_t)K * K + 1, sizeof(int));
    if (pair_mode) {
        long long p = 0;
        for (int a = 0; a <= K - T; a++)
            for (int b = a + 1; b <= K - T + 1; b++, p++)
                if (p % shard_n == shard_i) { unit_a[n_units] = a; unit_b[n_units] = b; n_units++; }
    } else {
        for (int a = shard_i; a <= K - T; a += shard_n) unit_a[n_units++] = a;
    }

    struct timespec ts0, ts1;
    clock_gettime(CLOCK_MONOTONIC, &ts0);
    Work *w = xcalloc(NT, sizeof(Work));
    pthread_t th[MAXNT];
    for (int i = 0; i < NT; i++) {
        for (int j = 0; j + 1 < T; j++) w[i].cls[j] = malloc((size_t)N * 4);
        w[i].bm = malloc((size_t)((VT + 63) / 64) * 8);
        for (int j = 0; j + 1 < T; j++) if (!w[i].cls[j]) die("alloc fail");
        if (!w[i].bm) die("alloc fail");
        pthread_create(&th[i], NULL, worker, &w[i]);
    }
    long long combos = 0, gaps = 0, mtup = 0;
    int na = 0;
    Example all[MAXNT * MAX_MISS_REPORT];
    for (int i = 0; i < NT; i++) {
        pthread_join(th[i], NULL);
        combos += w[i].combos; gaps += w[i].gaps; mtup += w[i].missing;
        for (int j = 0; j < w[i].n_ex; j++) all[na++] = w[i].ex[j];
    }
    clock_gettime(CLOCK_MONOTONIC, &ts1);
    double secs = (ts1.tv_sec - ts0.tv_sec) + 1e-9 * (ts1.tv_nsec - ts0.tv_nsec);
    fprintf(stderr, "checked %lld column sets in %.2f s (ca_count%s)\n", combos, secs, g_stop ? ", stopped early" : "");

    char shard_tag[64] = "";
    if (pair_mode) snprintf(shard_tag, sizeof shard_tag, " (shard %d/%d pairs)", shard_i, shard_n);
    else if (shard_n > 1) snprintf(shard_tag, sizeof shard_tag, " (shard %d/%d)", shard_i, shard_n);
    if (gaps == 0) {
        printf("VERIFIED%s: CA(N=%d; t=%d, k=%d, v=%d) - all %lld column sets fully cover all %lld tuples\n",
               shard_tag, N, T, K, V, combos, VT);
        return 0;
    }
    printf("NOT A COVERING ARRAY%s: %lld of %lld column sets have gaps (%lld missing tuples total)\n",
           shard_tag, gaps, combos, mtup);
    qsort(all, na, sizeof(Example), cmp_example);
    for (int i = 0; i < na && i < MAX_MISS_REPORT; i++) {
        printf("  missing: columns (");
        for (int q = 0; q < T; q++) printf("%d%s", all[i].cols[q], q < T - 1 ? "," : "");
        printf(") tuple (");
        long long idx = all[i].tuple;
        int digs[MAXT];
        for (int q = T - 1; q >= 0; q--) { digs[q] = (int)(idx % V); idx /= V; }
        for (int q = 0; q < T; q++) printf("%d%s", digs[q], q < T - 1 ? "," : "");
        printf(")\n");
    }
    return 1;
}
