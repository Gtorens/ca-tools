/*
 * ca_search: tabu search for covering arrays CA(N; t, k, v).
 *
 * A covering array CA(N; t, k, v) is an N x k array over v symbols in which
 * every choice of t columns contains every one of the v^t possible t-tuples
 * in at least one row.
 *
 * Method (Nurmela-style tabu search, one independent search per thread):
 *   - keep, for every t-set of columns, how often each t-tuple is covered;
 *   - pick a random uncovered (t-set, tuple), and consider every single-cell
 *     change that makes some row cover it (rows that already match it in t-1
 *     of its t columns);
 *   - make the non-tabu change that leaves the fewest uncovered tuples;
 *   - a changed cell is tabu for `tenure` steps.
 * When a thread reaches zero uncovered tuples at size N, it saves the array
 * and (with -shrink) deletes the row covering the fewest tuples uniquely and
 * carries on at N-1. Threads that fall behind adopt the best array so far.
 *
 * Start: random, or from a file (-init). A start file with fewer columns gets
 * random new columns (column extension); with fewer or more rows it gets
 * random rows added or rows deleted.
 *
 * Usage:
 *   ca_search -t T -v V -k K -N N [-init FILE] [-time SEC] [-shrink]
 *             [-tenure X] [-seed S] [-outdir DIR]
 * Threads: OMP_NUM_THREADS (default: all).
 * Build:   cl /O2 /openmp ca_search.c     or   gcc -O3 -fopenmp ca_search.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
#include <math.h>

#define MAXT 4

static int T, V, K, NTARGET, VT, NS, PLEN;
static int *setcols;                 /* NS * T, columns of each t-set in increasing order */
typedef struct { int set, mc, oc[MAXT - 1], mo[MAXT - 1]; } Ent;
static Ent *plist;                   /* K * PLEN: for column c, every t-set containing c */
static int tenure = 0, shrink = 0, weighted = 1, mism_max = 1, nthreads = 1;
static double pwalk = 0, report_every = 10, next_report = 10;
static int debug = 0;
static int freeze_rows = 0, freeze_cols = 0;   /* cells (r < freeze_rows, c < freeze_cols) never change */
static double sa_t0 = 0, sa_t1 = 0.05;
static long long sa_period = 20000000;
static int tbest[256], tN[256];
static long long tsteps[256];
static double time_limit = 60;
static const char *outdir = ".";

/* shared best */
static int gbestN;
static unsigned char *gbestA;
static volatile int gversion = 0;    /* bumped whenever gbest changes */
static volatile int stop_all = 0;

typedef struct {
    int N;
    unsigned char *A;                /* N * K */
    uint16_t *cnt;                   /* NS * VT */
    int *unc, nunc, *upos;           /* uncovered list and positions (-1 = covered) */
    long long *tabu;                 /* N * K: step at which the cell last changed */
    uint32_t *w;                     /* NS * VT: weight of each tuple (weighted mode) */
    long long step;
    uint64_t rng;
    int bestunc;
    long long bumps;
} State;

static inline uint64_t rnd(State *s)
{
    s->rng ^= s->rng >> 12; s->rng ^= s->rng << 25; s->rng ^= s->rng >> 27;
    return s->rng * 0x2545F4914F6CDD1DULL;
}
static inline int rndn(State *s, int n) { return (int)((rnd(s) >> 33) % (uint64_t)n); }

static long long binom(int n, int r)
{
    if (r < 0 || r > n) return 0;
    long long b = 1;
    for (int i = 1; i <= r; i++) b = b * (n - r + i) / i;
    return b;
}

static void setup(void)
{
    VT = 1; for (int i = 0; i < T; i++) VT *= V;
    NS = (int)binom(K, T);
    PLEN = (int)binom(K - 1, T - 1);
    setcols = malloc(sizeof(int) * NS * T);
    plist = malloc(sizeof(Ent) * K * PLEN);
    int *fill = calloc(K, sizeof(int));
    int c[MAXT];
    for (int i = 0; i < T; i++) c[i] = i;
    for (int s = 0; s < NS; s++) {
        for (int i = 0; i < T; i++) setcols[s * T + i] = c[i];
        int mult[MAXT]; mult[0] = 1;
        for (int i = 1; i < T; i++) mult[i] = mult[i - 1] * V;
        for (int i = 0; i < T; i++) {
            Ent *e = &plist[c[i] * PLEN + fill[c[i]]++];
            e->set = s; e->mc = mult[i];
            int o = 0;
            for (int j = 0; j < T; j++) if (j != i) { e->oc[o] = c[j]; e->mo[o] = mult[j]; o++; }
        }
        /* next combination */
        int i = T - 1;
        while (i >= 0 && c[i] == K - T + i) i--;
        if (i < 0) break;
        c[i]++;
        for (int j = i + 1; j < T; j++) c[j] = c[j - 1] + 1;
    }
    free(fill);
}

static inline int code_of(const unsigned char *row, int s)
{
    int code = 0, m = 1;
    for (int i = 0; i < T; i++) { code += row[setcols[s * T + i]] * m; m *= V; }
    return s * VT + code;
}

static inline void unc_add(State *s, int idx) { s->upos[idx] = s->nunc; s->unc[s->nunc++] = idx; }
static inline void unc_del(State *s, int idx)
{
    int p = s->upos[idx], last = s->unc[--s->nunc];
    s->unc[p] = last; s->upos[last] = p; s->upos[idx] = -1;
}

static void state_alloc(State *s, int Nmax)
{
    s->A = malloc((size_t)Nmax * K);
    s->cnt = malloc(sizeof(uint16_t) * (size_t)NS * VT);
    s->unc = malloc(sizeof(int) * (size_t)NS * VT);
    s->upos = malloc(sizeof(int) * (size_t)NS * VT);
    s->tabu = malloc(sizeof(long long) * (size_t)Nmax * K);
    s->w = malloc(sizeof(uint32_t) * (size_t)NS * VT);
}

static void state_rebuild(State *s)
{
    memset(s->cnt, 0, sizeof(uint16_t) * (size_t)NS * VT);
    for (int r = 0; r < s->N; r++)
        for (int st = 0; st < NS; st++) s->cnt[code_of(s->A + (size_t)r * K, st)]++;
    s->nunc = 0;
    for (int i = 0; i < NS * VT; i++) { s->upos[i] = -1; if (!s->cnt[i]) unc_add(s, i); }
    for (int i = 0; i < s->N * K; i++) s->tabu[i] = -1000000000LL;
    for (int i = 0; i < NS * VT; i++) s->w[i] = 1;
    s->bestunc = s->nunc;
}

/* Weighted change: total weight of tuples that become uncovered minus
   total weight of tuples that become covered. */
static inline long long wdelta(const State *s, int r, int c, int b, int *dplain)
{
    const unsigned char *row = s->A + (size_t)r * K;
    int a = row[c];
    long long d = 0;
    int dp = 0;
    if (a == b) { *dplain = 0; return 0; }
    const Ent *e = &plist[c * PLEN];
    for (int i = 0; i < PLEN; i++, e++) {
        int base = e->set * VT;
        for (int j = 0; j < T - 1; j++) base += row[e->oc[j]] * e->mo[j];
        int io = base + a * e->mc, in = base + b * e->mc;
        if (s->cnt[io] == 1) { d += s->w[io]; dp++; }
        if (s->cnt[in] == 0) { d -= s->w[in]; dp--; }
    }
    *dplain = dp;
    return d;
}

/* Change in the number of uncovered tuples if cell (r,c) is set to b. */
static inline int delta(const State *s, int r, int c, int b)
{
    const unsigned char *row = s->A + (size_t)r * K;
    int a = row[c];
    if (a == b) return 0;
    int d = 0;
    const Ent *e = &plist[c * PLEN];
    for (int i = 0; i < PLEN; i++, e++) {
        int base = e->set * VT;
        for (int j = 0; j < T - 1; j++) base += row[e->oc[j]] * e->mo[j];
        d += (s->cnt[base + a * e->mc] == 1) - (s->cnt[base + b * e->mc] == 0);
    }
    return d;
}

static inline void apply(State *s, int r, int c, int b)
{
    unsigned char *row = s->A + (size_t)r * K;
    int a = row[c];
    if (a == b) return;
    const Ent *e = &plist[c * PLEN];
    for (int i = 0; i < PLEN; i++, e++) {
        int base = e->set * VT;
        for (int j = 0; j < T - 1; j++) base += row[e->oc[j]] * e->mo[j];
        int io = base + a * e->mc, in = base + b * e->mc;
        if (--s->cnt[io] == 0) unc_add(s, io);
        if (s->cnt[in]++ == 0) unc_del(s, in);
    }
    row[c] = (unsigned char)b;
}

/* Delete the row that covers the fewest tuples uniquely (random among near-ties). */
static void delete_row(State *s)
{
    int best = 1 << 30, pick = 0, nties = 0;
    for (int r = 0; r < s->N; r++) {
        int u = 0;
        for (int st = 0; st < NS; st++) if (s->cnt[code_of(s->A + (size_t)r * K, st)] == 1) u++;
        if (u < best) { best = u; pick = r; nties = 1; }
        else if (u == best && rndn(s, ++nties) == 0) pick = r;
    }
    memmove(s->A + (size_t)pick * K, s->A + (size_t)(pick + 1) * K, (size_t)(s->N - pick - 1) * K);
    s->N--;
}

static void save(const unsigned char *A, int N)
{
    char fn[512];
    snprintf(fn, sizeof fn, "%s/CA_%d_%d_%d_%d.txt", outdir, N, T, K, V);
    FILE *f = fopen(fn, "w");
    if (!f) { perror(fn); return; }
    for (int r = 0; r < N; r++) {
        for (int c = 0; c < K; c++) fprintf(f, c ? " %d" : "%d", A[(size_t)r * K + c]);
        fputc('\n', f);
    }
    fclose(f);
}

static unsigned char *read_init(const char *fn, int *n0, int *k0)
{
    FILE *f = fopen(fn, "r");
    if (!f) { perror(fn); exit(1); }
    size_t cap = 1 << 16, len = 0;
    unsigned char *buf = malloc(cap);
    char line[1 << 16];
    *n0 = 0; *k0 = -1;
    while (fgets(line, sizeof line, f)) {
        int k = 0; char *p = line, *tok;
        while ((tok = strtok(p, " \t\r\n,")) != NULL) {
            p = NULL;
            int val = (tok[0] == 'N') ? 255 : atoi(tok);   /* NA = don't care, filled later */
            if (len == cap) buf = realloc(buf, cap *= 2);
            buf[len++] = (unsigned char)val; k++;
        }
        if (!k) continue;
        if (*k0 < 0) *k0 = k;
        else if (k != *k0) { fprintf(stderr, "ragged row %d in %s\n", *n0 + 1, fn); exit(1); }
        (*n0)++;
    }
    fclose(f);
    return buf;
}

int main(int argc, char **argv)
{
    const char *init = NULL;
    uint64_t seed = 12345;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "-t")) T = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-v")) V = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-k")) K = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-N")) NTARGET = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-init")) init = argv[++i];
        else if (!strcmp(argv[i], "-time")) time_limit = atof(argv[++i]);
        else if (!strcmp(argv[i], "-shrink")) shrink = 1;
        else if (!strcmp(argv[i], "-plain")) weighted = 0;
        else if (!strcmp(argv[i], "-mism")) mism_max = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-debug")) debug = 1;
        else if (!strcmp(argv[i], "-freeze")) { freeze_rows = atoi(argv[++i]); freeze_cols = atoi(argv[++i]); }
        else if (!strcmp(argv[i], "-sa")) sa_t0 = atof(argv[++i]);
        else if (!strcmp(argv[i], "-sa_end")) sa_t1 = atof(argv[++i]);
        else if (!strcmp(argv[i], "-sa_period")) sa_period = atoll(argv[++i]);
        else if (!strcmp(argv[i], "-walk")) pwalk = atof(argv[++i]);
        else if (!strcmp(argv[i], "-report")) report_every = next_report = atof(argv[++i]);
        else if (!strcmp(argv[i], "-tenure")) tenure = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-seed")) seed = strtoull(argv[++i], NULL, 10);
        else if (!strcmp(argv[i], "-outdir")) outdir = argv[++i];
        else { fprintf(stderr, "unknown option %s\n", argv[i]); return 1; }
    }
    if (T < 2 || T > MAXT || V < 2 || V > 255 || K <= T || NTARGET < 1) {
        fprintf(stderr, "usage: %s -t T(2..%d) -v V -k K -N N [-init FILE] [-time SEC] [-shrink] [-tenure X] [-seed S] [-outdir DIR]\n", argv[0], MAXT);
        return 1;
    }
    setup();
    if (!tenure) tenure = 10;
    if (mism_max < 1) mism_max = 1;
    if (mism_max > T) mism_max = T;
    nthreads = omp_get_max_threads();
    if (nthreads > 256) { nthreads = 256; omp_set_num_threads(256); }
    for (int i = 0; i < 256; i++) tbest[i] = 1 << 30;
    fprintf(stderr, "CA(%d; %d, %d, %d): %d t-sets x %d tuples, %d threads, tenure %d, %.0f s\n",
            NTARGET, T, K, V, NS, VT, omp_get_max_threads(), tenure, time_limit);

    int n0 = 0, k0 = 0;
    unsigned char *A0 = init ? read_init(init, &n0, &k0) : NULL;
    if (A0) {
        if (k0 > K) { fprintf(stderr, "start file has %d columns, more than k = %d\n", k0, K); return 1; }
        fprintf(stderr, "start: %s (%d rows, %d columns)\n", init, n0, k0);
    }
    int Nmax = NTARGET > n0 ? NTARGET : n0;
    gbestN = NTARGET + 1;
    gbestA = malloc((size_t)Nmax * K);
    double t0 = omp_get_wtime();

    #pragma omp parallel
    {
        State s;
        int tid = omp_get_thread_num();
        state_alloc(&s, Nmax);
        s.rng = seed * 0x9E3779B97F4A7C15ULL + (uint64_t)(tid + 1) * 0xD1B54A32D192ED03ULL;
        for (int i = 0; i < 20; i++) rnd(&s);
        /* build the start array */
        int nstart = A0 ? n0 : NTARGET;
        s.N = nstart;
        for (int r = 0; r < nstart; r++)
            for (int c = 0; c < K; c++) {
                int val = (A0 && c < k0) ? A0[(size_t)r * k0 + c] : 255;
                s.A[(size_t)r * K + c] = (unsigned char)(val == 255 ? rndn(&s, V) : val);
            }
        while (s.N < NTARGET) {               /* add random rows */
            for (int c = 0; c < K; c++) s.A[(size_t)s.N * K + c] = (unsigned char)rndn(&s, V);
            s.N++;
        }
        state_rebuild(&s);
        while (s.N > NTARGET) { delete_row(&s); state_rebuild(&s); }
        int myversion = 0;
        s.step = 0; s.bumps = 0;
        tbest[tid] = s.bestunc;

        while (!stop_all) {
            if (s.nunc == 0) {
                int improved = 0;
                #pragma omp critical(best)
                {
                    if (s.N < gbestN) {
                        gbestN = s.N;
                        memcpy(gbestA, s.A, (size_t)s.N * K);
                        gversion++;
                        save(s.A, s.N);
                        improved = 1;
                        fprintf(stderr, "[%7.1f s] thread %2d: CA(%d; %d, %d, %d) found, saved\n",
                                omp_get_wtime() - t0, tid, s.N, T, K, V);
                    }
                }
                if (!shrink) { stop_all = 1; break; }
                (void)improved;
                myversion = -1;                /* adopt below */
            }
            if (debug && (s.step % 100000) == 0) {
                /* recount from scratch and compare with the running counts */
                int bad = 0, nunc2 = 0;
                for (int i = 0; i < NS * VT; i++) {
                    int c2 = 0, st2 = i / VT;
                    for (int r = 0; r < s.N; r++) if (code_of(s.A + (size_t)r * K, st2) == i) c2++;
                    if (c2 != s.cnt[i]) bad++;
                    if (!c2) nunc2++;
                    if ((s.upos[i] >= 0) != (c2 == 0)) bad++;
                }
                if (bad || nunc2 != s.nunc)
                    fprintf(stderr, "DEBUG thread %d step %lld: %d mismatches, nunc %d vs recount %d\n",
                            tid, s.step, bad, s.nunc, nunc2);
                else if (tid == 0) fprintf(stderr, "DEBUG step %lld ok (%d uncovered)\n", s.step, s.nunc);
            }
            if ((s.step & 0x3FF) == 0) {
                double el = omp_get_wtime() - t0;
                if (el > time_limit) break;
                if (tid == 0 && el >= next_report) {
                    int mb = 1 << 30;
                    for (int i = 0; i < nthreads; i++) if (tbest[i] < mb) mb = tbest[i];
                    fprintf(stderr, "[%7.1f s] N = %d: thread 0 has %d uncovered; fewest on any thread %d\n",
                            el, s.N, s.nunc, mb);
                    next_report = el + report_every;
                }
            }
            if (myversion != gversion && gbestN <= s.N) {
                /* someone has solved our size (or we have): continue from the best, one row fewer */
                #pragma omp critical(best)
                {
                    s.N = gbestN;
                    memcpy(s.A, gbestA, (size_t)s.N * K);
                    myversion = gversion;
                }
                state_rebuild(&s);
                delete_row(&s);
                state_rebuild(&s);
                tbest[tid] = s.bestunc;
                continue;
            }

            if (sa_t0 > 0) {
                /* Simulated annealing step: random uncovered tuple, random row that
                   differs from it in at most mism_max of its columns; make the row
                   cover it; keep the change by the Metropolis rule. The temperature
                   falls geometrically from sa_t0 to sa_t1 over sa_period steps, then
                   starts again. */
                double frac = (double)(s.step % sa_period) / sa_period;
                double temp = sa_t0 * pow(sa_t1 / sa_t0, frac);
                int u = s.unc[rndn(&s, s.nunc)];
                int st = u / VT, combo = u % VT, x[MAXT], cols[MAXT];
                for (int j = 0; j < T; j++) { x[j] = combo % V; combo /= V; cols[j] = setcols[st * T + j]; }
                int r = -1, mism = 0, mj[MAXT];
                for (int tries = 0; tries < 64; tries++) {
                    int rr = rndn(&s, s.N), fz = 0;
                    const unsigned char *row = s.A + (size_t)rr * K;
                    mism = 0;
                    for (int j = 0; j < T; j++) if (row[cols[j]] != x[j]) {
                        mj[mism++] = j;
                        if (rr < freeze_rows && cols[j] < freeze_cols) fz = 1;
                    }
                    if (!fz && mism >= 1 && mism <= mism_max) { r = rr; break; }
                }
                s.step++;
                if (r < 0) continue;
                int before = s.nunc, old[MAXT];
                for (int i = 0; i < mism; i++) {
                    old[i] = s.A[(size_t)r * K + cols[mj[i]]];
                    apply(&s, r, cols[mj[i]], x[mj[i]]);
                }
                int d = s.nunc - before;
                if (d > 0 && (rnd(&s) >> 11) * (1.0 / 9007199254740992.0) >= exp(-d / temp))
                    for (int i = mism - 1; i >= 0; i--) apply(&s, r, cols[mj[i]], old[i]);
                if (s.nunc < s.bestunc) { s.bestunc = s.nunc; tbest[tid] = s.bestunc; }
                continue;
            }
            /* One step: pick a random uncovered tuple and consider, for every row
               that differs from it in at most `mism_max` of its t columns, the
               change that makes that row cover it (1 to mism_max cells). */
            int u = s.unc[rndn(&s, s.nunc)];
            int st = u / VT, combo = u % VT, x[MAXT], cols[MAXT];
            for (int j = 0; j < T; j++) { x[j] = combo % V; combo /= V; cols[j] = setcols[st * T + j]; }
            long long bestd = (long long)1 << 60;
            int br = -1, nb = 0, ncand = 0, wr = -1;
            int walk = pwalk > 0 && (rnd(&s) >> 11) * (1.0 / 9007199254740992.0) < pwalk;
            for (int r = 0; r < s.N; r++) {
                const unsigned char *row = s.A + (size_t)r * K;
                int mism = 0, mj[MAXT], tabu = 0, fz = 0;
                for (int j = 0; j < T; j++) if (row[cols[j]] != x[j]) {
                    mj[mism++] = j;
                    if (s.step - s.tabu[(size_t)r * K + cols[j]] < tenure) tabu = 1;
                    if (r < freeze_rows && cols[j] < freeze_cols) fz = 1;
                }
                if (fz || mism == 0 || mism > mism_max) continue;
                if (walk) { if (rndn(&s, ++ncand) == 0) wr = r; continue; }
                long long d; int dp;
                if (mism == 1) {
                    d = weighted ? wdelta(&s, r, cols[mj[0]], x[mj[0]], &dp) : (dp = delta(&s, r, cols[mj[0]], x[mj[0]]));
                } else {
                    /* several cells: apply them one by one, then undo */
                    int old[MAXT], before = s.nunc, d1;
                    d = 0;
                    for (int i = 0; i < mism; i++) {
                        int c = cols[mj[i]];
                        old[i] = row[c];
                        if (weighted) d += wdelta(&s, r, c, x[mj[i]], &d1);
                        apply(&s, r, c, x[mj[i]]);
                    }
                    dp = s.nunc - before;
                    if (!weighted) d = dp;
                    for (int i = mism - 1; i >= 0; i--) apply(&s, r, cols[mj[i]], old[i]);
                }
                if (tabu && s.nunc + dp >= s.bestunc) continue;
                if (d < bestd) { bestd = d; br = r; nb = 1; }
                else if (d == bestd && rndn(&s, ++nb) == 0) br = r;
            }
            if (walk) br = wr;
            if (br < 0) {                       /* no candidate: force a random (unfrozen) row to cover it */
                if (freeze_rows > 0 && freeze_rows < s.N) br = freeze_rows + rndn(&s, s.N - freeze_rows);
                else if (freeze_rows > 0) { s.step++; continue; }
                else br = rndn(&s, s.N);
            }
            else if (!walk && weighted && bestd >= 0) {
                /* stuck: make every uncovered tuple more important */
                for (int i = 0; i < s.nunc; i++) s.w[s.unc[i]]++;
                if (++s.bumps % 4096 == 0)      /* keep weights bounded: halve them */
                    for (int i = 0; i < NS * VT; i++) s.w[i] = (s.w[i] + 1) >> 1;
            }
            for (int j = 0; j < T; j++) {
                if (s.A[(size_t)br * K + cols[j]] == x[j]) continue;
                apply(&s, br, cols[j], x[j]);
                s.tabu[(size_t)br * K + cols[j]] = s.step;
            }
            s.step++;
            if (s.nunc < s.bestunc) { s.bestunc = s.nunc; tbest[tid] = s.bestunc; }
        }
        tsteps[tid] = s.step;
        tN[tid] = s.N;
        tbest[tid] = s.bestunc;
    }
    {
        long long steps = 0; int mb = 1 << 30;
        for (int i = 0; i < nthreads; i++) { steps += tsteps[i]; if (tbest[i] < mb) mb = tbest[i]; }
        double el = omp_get_wtime() - t0;
        fprintf(stderr, "summary: %.1f s, %.3g steps (%.3g/s per thread), fewest uncovered reached at final N: %d\n",
                el, (double)steps, steps / el / nthreads, mb);
    }
    if (gbestN <= NTARGET) {
        fprintf(stderr, "best: CA(%d; %d, %d, %d) in %s\n", gbestN, T, K, V, outdir);
        return 0;
    }
    fprintf(stderr, "no CA(%d; %d, %d, %d) found in %.0f s\n", NTARGET, T, K, V, time_limit);
    return 2;
}
