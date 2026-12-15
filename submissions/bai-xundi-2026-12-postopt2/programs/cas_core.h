/* cas_core.h - local search for covering arrays CA(N; T, k, v), one chain per
 * CPU thread or per GPU thread. The same source is compiled by gcc (OpenMP
 * driver cas_cpu.c) and by nvcc (driver cas_gpu.cu), so the logic tested on
 * the CPU is the logic that runs on the card.
 *
 * Strength T is a compile-time constant (-DT=2..5). Coverage counts are kept
 * for every T-set of columns and every v^T value tuple. A move changes one
 * cell. Moves come from a random uncovered tuple: every row that
 * matches it in all but one of its T columns gives the move "set that cell",
 * which covers the tuple. The best non-tabu move by the change in the number
 * of uncovered tuples is taken (aspiration when it beats the best so far),
 * with a small probability of a random candidate instead (the greedy/tabu
 * plus random-walk scheme of TCA, Lin et al. 2015). When no row is one cell
 * away, the closest row is forced to the tuple.
 *
 * When every tuple is covered the chain reports the array (status FOUND) and
 * the driver may lower the target: rows are then removed one at a time, each
 * time the row that alone covers the fewest tuples, and the search goes on
 * with N - 1 rows.
 */
#ifndef CAS_CORE_H
#define CAS_CORE_H

#include <stdint.h>
#include <math.h>

#ifdef __CUDACC__
#define HD __host__ __device__
#define DEV __device__
#else
#define HD
#define DEV
#endif

#ifndef T
#error "compile with -DT=2..5"
#endif
#if T < 2 || T > 5
#error "T must be 2..5"
#endif

#ifdef CNT16
typedef uint16_t cnt_t;
#define CNT_MAX 65535
#else
typedef uint8_t cnt_t;
#define CNT_MAX 255
#endif

#if T == 2
#define KMAX 4096
#elif T == 3
#define KMAX 1024
#elif T == 4
#define KMAX 512
#else
#define KMAX 256
#endif

#define VMAX 32
#define MAXCAND 64

/* binomials C(n, i) for i = 0..T, n = 0..KMAX; filled by binom_init on the
 * host and copied to constant memory by the GPU driver */
#ifdef __CUDACC__
__constant__ int32_t c_binom[(T + 1) * (KMAX + 1)];
static int32_t h_binom[(T + 1) * (KMAX + 1)];
#ifdef __CUDA_ARCH__
#define BINOM(n, i) (c_binom[(i) * (KMAX + 1) + (n)])
#else
#define BINOM(n, i) (h_binom[(i) * (KMAX + 1) + (n)])
#endif
#else
static int32_t c_binom[(T + 1) * (KMAX + 1)];
#define BINOM(n, i) (c_binom[(i) * (KMAX + 1) + (n)])
#endif

static void binom_fill(int32_t *b)
{
    for (int i = 0; i <= T; i++)
        for (int n = 0; n <= KMAX; n++) {
            long double x = 1;
            if (n < i) x = 0;
            else for (int j = 0; j < i; j++) x = x * (n - j) / (j + 1);
            long long y = (long long)(x + 0.5L);
            b[i * (KMAX + 1) + n] = (y > 2147483647LL) ? 2147483647 : (int32_t)y;
        }
}

enum { ST_RUN = 0, ST_FOUND = 1 };

typedef struct {
    int k, v, N, Nmax;
    int vt;              /* v^T */
    int pw[T];           /* pw[j] = v^(T-1-j): weight of the j-th smallest column */
    int64_t nsets;       /* C(k, T) */
    uint8_t *A;          /* Nmax * k, row-major */
    cnt_t *cnt;          /* nsets * vt */
    uint16_t *unc_set;   /* uncovered tuples per T-set */
    int32_t *setlist;    /* T-sets with an uncovered tuple */
    int32_t *setpos;     /* position in setlist or -1 */
    uint32_t *tabu;      /* Nmax * k: step of the last change of the cell */
    int32_t nlist;
    int64_t unc, best_unc;
    uint64_t step, rng;
    int status;
    int found_N;
    int tabu_len;        /* tabu tenure in steps */
    uint32_t noise;      /* probability of a random candidate, out of 2^16 */
    int32_t *uniq;       /* Nmax scratch for row removal */
    float temp, temp0, tmin, cool;  /* simulated annealing; temp0 = 0 means tabu mode */
    uint16_t *w;         /* tuple weights (nsets * vt), used when wmode */
    int wmode;
    int rowmode;         /* candidates = whole-row moves onto the tuple (TCA neighbourhood) */
} Chain;

HD static inline uint64_t rnd(Chain *ch)
{   /* xorshift64* */
    uint64_t x = ch->rng;
    x ^= x >> 12; x ^= x << 25; x ^= x >> 27;
    ch->rng = x;
    return x * 0x2545F4914F6CDD1DULL;
}
HD static inline uint32_t rndn(Chain *ch, uint32_t n) { return (uint32_t)((rnd(ch) >> 32) % n); }

/* rank of a sorted T-set (combinatorial number system) */
HD static inline int64_t set_rank(const int *s)
{
    int64_t r = 0;
    for (int i = 0; i < T; i++) r += BINOM(s[i], i + 1);
    return r;
}

HD static inline void set_unrank(int64_t r, int k, int *s)
{
    for (int i = T; i >= 1; i--) {
        int lo = i - 1, hi = k - 1;          /* largest a with C(a,i) <= r */
        while (lo < hi) {
            int mid = (lo + hi + 1) >> 1;
            if (BINOM(mid, i) <= r) lo = mid; else hi = mid - 1;
        }
        s[i - 1] = lo;
        r -= BINOM(lo, i);
    }
}

HD static inline void list_add(Chain *ch, int64_t set)
{
    ch->setpos[set] = ch->nlist;
    ch->setlist[ch->nlist++] = (int32_t)set;
}
HD static inline void list_del(Chain *ch, int64_t set)
{
    int32_t p = ch->setpos[set];
    int32_t last = ch->setlist[--ch->nlist];
    ch->setlist[p] = last;
    ch->setpos[last] = p;
    ch->setpos[set] = -1;
}

/* recompute everything from A (rows 0..N-1) */
HD static void chain_recount(Chain *ch)
{
    int k = ch->k;
    int64_t tot = ch->nsets * ch->vt;
    for (int64_t i = 0; i < tot; i++) ch->cnt[i] = 0;
    int s[T];
    for (int i = 0; i < T; i++) s[i] = i;
    for (int64_t rank = 0; rank < ch->nsets; rank++) {
        int64_t base = rank * ch->vt;
        for (int r = 0; r < ch->N; r++) {
            const uint8_t *row = ch->A + (int64_t)r * k;
            int idx = 0;
            for (int j = 0; j < T; j++) idx += row[s[j]] * ch->pw[j];
            if (ch->cnt[base + idx] < CNT_MAX) ch->cnt[base + idx]++;
        }
        /* next T-set in colex order (matches set_rank order) */
        int j = 0;
        while (j < T - 1 && s[j] + 1 == s[j + 1]) { s[j] = j; j++; }
        s[j]++;
    }
    ch->unc = 0;
    ch->nlist = 0;
    for (int64_t set = 0; set < ch->nsets; set++) {
        int u = 0;
        const cnt_t *c = ch->cnt + set * ch->vt;
        for (int i = 0; i < ch->vt; i++) u += (c[i] == 0);
        ch->unc_set[set] = (uint16_t)u;
        ch->setpos[set] = -1;
        ch->unc += u;
        if (u) list_add(ch, set);
    }
    ch->best_unc = ch->unc;
}

/* Iterate over the (T-1)-subsets of the columns other than c. For each, the
 * full sorted T-set is in s[], p is the position of c in it.
 * Runs the trailing block with variables: s (int[T]), p (int), rank (int64). */
#define FOR_SETS_WITH(c, k, ...)                                            \
    do {                                                                     \
        int _id[T];                                                          \
        for (int _i = 0; _i < T - 1; _i++) _id[_i] = _i;                     \
        int _m = (k) - 1;                                                    \
        if (_m >= T - 1) for (;;) {                                          \
            int s[T]; int p = 0;                                             \
            { int _o = 0; int _ins = 0;                                      \
              for (int _i = 0; _i < T - 1; _i++) {                           \
                  int _col = _id[_i] < (c) ? _id[_i] : _id[_i] + 1;          \
                  if (!_ins && _col > (c)) { p = _o; s[_o++] = (c); _ins = 1; } \
                  s[_o++] = _col; }                                          \
              if (!_ins) { p = _o; s[_o++] = (c); } }                        \
            int64_t rank = set_rank(s);                                      \
            __VA_ARGS__                                                      \
            int _j = T - 2;                                                  \
            while (_j >= 0 && _id[_j] == _m - (T - 1) + _j) _j--;            \
            if (_j < 0) break;                                               \
            _id[_j]++;                                                       \
            for (int _q = _j + 1; _q < T - 1; _q++) _id[_q] = _id[_q - 1] + 1; \
        }                                                                    \
    } while (0)

/* change in uncovered count (positive = fewer uncovered) if A[r][c] := b */
HD static int64_t eval_delta(const Chain *ch, int r, int c, int b)
{
    const uint8_t *row = ch->A + (int64_t)r * ch->k;
    int a = row[c];
    if (a == b) return 0;
    int64_t gain = 0;
    FOR_SETS_WITH(c, ch->k, {
        int64_t base = rank * ch->vt;
        for (int j = 0; j < T; j++) if (j != p) base += row[s[j]] * ch->pw[j];
        int64_t io = base + a * ch->pw[p], in = base + b * ch->pw[p];
        if (ch->wmode) {
            if (ch->cnt[in] == 0) gain += ch->w[in];
            if (ch->cnt[io] == 1) gain -= ch->w[io];
        } else gain += (ch->cnt[in] == 0) - (ch->cnt[io] == 1);
    });
    return gain;
}

HD static inline void cnt_inc(Chain *ch, int64_t set, int64_t idx)
{
    if (ch->cnt[idx] == 0) {
        ch->unc--;
        if (--ch->unc_set[set] == 0) list_del(ch, set);
    }
    if (ch->cnt[idx] < CNT_MAX) ch->cnt[idx]++;
}
HD static inline void cnt_dec(Chain *ch, int64_t set, int64_t idx)
{
    /* a saturated counter is never decremented to a false zero: with
       CNT_MAX >= N it cannot saturate; the driver enforces N <= CNT_MAX */
    if (--ch->cnt[idx] == 0) {
        ch->unc++;
        if (ch->unc_set[set]++ == 0) list_add(ch, set);
    }
}

HD static void apply_raw(Chain *ch, int r, int c, int b)
{
    uint8_t *row = ch->A + (int64_t)r * ch->k;
    int a = row[c];
    if (a == b) return;
    FOR_SETS_WITH(c, ch->k, {
        int64_t base = rank * ch->vt;
        for (int j = 0; j < T; j++) if (j != p) base += row[s[j]] * ch->pw[j];
        cnt_dec(ch, rank, base + a * ch->pw[p]);
        cnt_inc(ch, rank, base + b * ch->pw[p]);
    });
    row[c] = (uint8_t)b;
}

HD static void apply_move(Chain *ch, int r, int c, int b)
{
    uint8_t *row = ch->A + (int64_t)r * ch->k;
    int a = row[c];
    if (a == b) return;
    FOR_SETS_WITH(c, ch->k, {
        int64_t base = rank * ch->vt;
        for (int j = 0; j < T; j++) if (j != p) base += row[s[j]] * ch->pw[j];
        cnt_dec(ch, rank, base + a * ch->pw[p]);
        cnt_inc(ch, rank, base + b * ch->pw[p]);
    });
    row[c] = (uint8_t)b;
    ch->tabu[(int64_t)r * ch->k + c] = (uint32_t)ch->step;
}

/* remove row r: its tuples lose one count; the last row moves into its place */
HD static void remove_row(Chain *ch, int r)
{
    int k = ch->k;
    const uint8_t *row = ch->A + (int64_t)r * k;
    int s[T];
    for (int i = 0; i < T; i++) s[i] = i;
    for (int64_t rank = 0; rank < ch->nsets; rank++) {
        int idx = 0;
        for (int j = 0; j < T; j++) idx += row[s[j]] * ch->pw[j];
        cnt_dec(ch, rank, rank * ch->vt + idx);
        int j = 0;
        while (j < T - 1 && s[j] + 1 == s[j + 1]) { s[j] = j; j++; }
        s[j]++;
    }
    int last = ch->N - 1;
    if (r != last) {
        for (int c = 0; c < k; c++) {
            ch->A[(int64_t)r * k + c] = ch->A[(int64_t)last * k + c];
            ch->tabu[(int64_t)r * k + c] = ch->tabu[(int64_t)last * k + c];
        }
    }
    ch->N--;
}

/* remove the row that alone covers the fewest tuples (ties at random) */
HD static void remove_best_row(Chain *ch)
{
    int k = ch->k, N = ch->N;
    for (int r = 0; r < N; r++) ch->uniq[r] = 0;
    int s[T];
    for (int i = 0; i < T; i++) s[i] = i;
    for (int64_t rank = 0; rank < ch->nsets; rank++) {
        int64_t base = rank * ch->vt;
        for (int r = 0; r < N; r++) {
            const uint8_t *row = ch->A + (int64_t)r * k;
            int idx = 0;
            for (int j = 0; j < T; j++) idx += row[s[j]] * ch->pw[j];
            if (ch->cnt[base + idx] == 1) ch->uniq[r]++;
        }
        int j = 0;
        while (j < T - 1 && s[j] + 1 == s[j + 1]) { s[j] = j; j++; }
        s[j]++;
    }
    int best = 0, nb = 0;
    for (int r = 0; r < N; r++) {
        if (r == 0 || ch->uniq[r] < ch->uniq[best]) { best = r; nb = 1; }
        else if (ch->uniq[r] == ch->uniq[best]) { nb++; if (rndn(ch, nb) == 0) best = r; }
    }
    remove_row(ch, best);
    ch->best_unc = ch->unc;
}

/* raise the weight of every uncovered tuple by one */
HD static void bump_weights(Chain *ch)
{
    for (int32_t i = 0; i < ch->nlist; i++) {
        int64_t base = (int64_t)ch->setlist[i] * ch->vt;
        for (int x = 0; x < ch->vt; x++)
            if (ch->cnt[base + x] == 0 && ch->w[base + x] < 65535) ch->w[base + x]++;
    }
}

/* one move; returns 1 if the array became complete */
HD static int chain_step(Chain *ch)
{
    int k = ch->k, v = ch->v, N = ch->N;
    if (ch->unc == 0) return 1;
    /* random uncovered tuple: random listed set, then a zero in it */
    int64_t set = ch->setlist[rndn(ch, (uint32_t)ch->nlist)];
    const cnt_t *c = ch->cnt + set * ch->vt;
    int off = (int)rndn(ch, (uint32_t)ch->vt), tup = -1;
    for (int i = 0; i < ch->vt; i++) {
        int x = off + i; if (x >= ch->vt) x -= ch->vt;
        if (c[x] == 0) { tup = x; break; }
    }
    if (tup < 0) return 0;  /* cannot happen */
    int cols[T], vals[T];
    set_unrank(set, k, cols);
    { int x = tup; for (int j = T - 1; j >= 0; j--) { vals[j] = x % v; x /= v; } }

    int cr[MAXCAND], cc[MAXCAND], cv[MAXCAND], nc = 0, seen = 0;
    int minmis = T + 1, minrow = 0, nmin = 0;
    for (int r = 0; r < N; r++) {
        const uint8_t *row = ch->A + (int64_t)r * k;
        int mis = 0, mc = 0;
        for (int j = 0; j < T; j++) if (row[cols[j]] != vals[j]) { mis++; mc = j; }
        if (mis == 1) {
            seen++;
            if (nc < MAXCAND) { cr[nc] = r; cc[nc] = cols[mc]; cv[nc] = vals[mc]; nc++; }
            else { int q = (int)rndn(ch, (uint32_t)seen); if (q < MAXCAND) { cr[q] = r; cc[q] = cols[mc]; cv[q] = vals[mc]; } }
        }
        if (mis < minmis) { minmis = mis; minrow = r; nmin = 1; }
        else if (mis == minmis) { nmin++; if (rndn(ch, (uint32_t)nmin) == 0) minrow = r; }
    }
    ch->step++;
    if (ch->rowmode) {
        /* every row (sampled up to MAXCAND) may be moved onto the tuple; exact gain by apply + revert */
        int best = -1, nb = 0, bt = -1, nbt = 0;
        int64_t bg = -((int64_t)1 << 62), bgt = bg;
        int nsamp = N < MAXCAND ? N : MAXCAND;
        int randpick = (uint32_t)(rnd(ch) >> 48) < ch->noise;
        for (int q = 0; q < nsamp; q++) {
            int r = N <= MAXCAND ? q : (int)rndn(ch, (uint32_t)N);
            uint8_t *row = ch->A + (int64_t)r * k;
            int oldv[T], mcol[T], mval[T], nm = 0, tabu_hit = 0;
            for (int j = 0; j < T; j++) if (row[cols[j]] != vals[j]) {
                uint32_t tl = ch->tabu[(int64_t)r * k + cols[j]];
                if (tl != 0 && (uint32_t)((uint32_t)ch->step - tl) <= (uint32_t)ch->tabu_len) tabu_hit = 1;
                oldv[nm] = row[cols[j]]; mcol[nm] = cols[j]; mval[nm] = vals[j]; nm++;
            }
            if (nm == 0) continue;
            if (randpick) { nb++; if (rndn(ch, (uint32_t)nb) == 0) best = r; continue; }
            int64_t u0 = ch->unc;
            for (int i = 0; i < nm; i++) apply_raw(ch, r, mcol[i], mval[i]);
            int64_t g = u0 - ch->unc;
            for (int i = nm - 1; i >= 0; i--) apply_raw(ch, r, mcol[i], oldv[i]);
            if (tabu_hit && u0 - g >= ch->best_unc) {
                if (g > bgt) { bgt = g; bt = r; nbt = 1; } else if (g == bgt) { nbt++; if (rndn(ch, (uint32_t)nbt) == 0) bt = r; }
                continue;
            }
            if (g > bg) { bg = g; best = r; nb = 1; } else if (g == bg) { nb++; if (rndn(ch, (uint32_t)nb) == 0) best = r; }
        }
        if (best < 0) best = bt;
        if (best >= 0)
            for (int j = 0; j < T; j++)
                if (ch->A[(int64_t)best * k + cols[j]] != vals[j]) apply_move(ch, best, cols[j], vals[j]);
        if (ch->unc < ch->best_unc) ch->best_unc = ch->unc;
        return ch->unc == 0;
    }
    if (nc == 0) {
        /* force the closest row onto the tuple */
        for (int j = 0; j < T; j++)
            if (ch->A[(int64_t)minrow * k + cols[j]] != vals[j]) apply_move(ch, minrow, cols[j], vals[j]);
    } else if (ch->temp0 > 0) {
        /* simulated annealing: one random candidate (or, with probability noise, a random cell and
           value anywhere), Metropolis acceptance */
        int i = (int)rndn(ch, (uint32_t)nc);
        if ((uint32_t)(rnd(ch) >> 48) < ch->noise) {
            cr[i] = (int)rndn(ch, (uint32_t)N); cc[i] = (int)rndn(ch, (uint32_t)k);
            int a = ch->A[(int64_t)cr[i] * k + cc[i]];
            cv[i] = (a + 1 + (int)rndn(ch, (uint32_t)(v - 1))) % v;
        }
        int64_t g = eval_delta(ch, cr[i], cc[i], cv[i]);
        int acc = g >= 0;
        if (!acc) {
            float u = (float)((rnd(ch) >> 40) + 1) * (1.0f / 16777217.0f);
#ifdef __CUDA_ARCH__
            acc = u < __expf((float)g / ch->temp);
#else
            acc = u < expf((float)g / ch->temp);
#endif
        }
        if (acc) apply_move(ch, cr[i], cc[i], cv[i]);
        ch->temp *= ch->cool;
        if (ch->temp < ch->tmin) ch->temp = ch->temp0;
    } else {
        int pick = -1;
        if ((uint32_t)(rnd(ch) >> 48) < ch->noise) pick = (int)rndn(ch, (uint32_t)nc);
        else {
            int64_t bestg = -((int64_t)1 << 62), bestt = -((int64_t)1 << 62);
            int pt = -1, nb = 0, ntb = 0;
            for (int i = 0; i < nc; i++) {
                int64_t g = eval_delta(ch, cr[i], cc[i], cv[i]);
                uint32_t tl = ch->tabu[(int64_t)cr[i] * k + cc[i]];
                int istabu = tl != 0 && (uint32_t)((uint32_t)ch->step - tl) <= (uint32_t)ch->tabu_len;
                if (istabu && (ch->wmode || ch->unc - g >= ch->best_unc)) {
                    if (g > bestt) { bestt = g; pt = i; ntb = 1; }
                    else if (g == bestt) { ntb++; if (rndn(ch, (uint32_t)ntb) == 0) pt = i; }
                    continue;
                }
                if (g > bestg) { bestg = g; pick = i; nb = 1; }
                else if (g == bestg) { nb++; if (rndn(ch, (uint32_t)nb) == 0) pick = i; }
            }
            if (pick < 0) pick = pt;
            if (ch->wmode && bestg <= 0) bump_weights(ch);
        }
        apply_move(ch, cr[pick], cc[pick], cv[pick]);
    }
    if (ch->unc < ch->best_unc) ch->best_unc = ch->unc;
    return ch->unc == 0;
}

/* run up to nsteps moves; stops when complete */
HD static int chain_run(Chain *ch, int64_t nsteps)
{
    for (int64_t i = 0; i < nsteps; i++)
        if (chain_step(ch)) { ch->status = ST_FOUND; ch->found_N = ch->N; return 1; }
    return 0;
}

/* sizes of the per-chain buffers in bytes, 16-byte aligned */
HD static inline int64_t al16(int64_t x) { return (x + 15) & ~(int64_t)15; }
HD static int64_t chain_bytes(int k, int v, int Nmax, int64_t nsets)
{
    int64_t vt = 1; for (int i = 0; i < T; i++) vt *= v;
    return al16((int64_t)Nmax * k) + al16(nsets * vt * (int64_t)sizeof(cnt_t)) + al16(nsets * 2)
         + al16(nsets * 4) * 2 + al16((int64_t)Nmax * k * 4) + al16((int64_t)Nmax * 4)
         + al16(nsets * vt * 2);
}
/* lay the buffers out in mem; mem may be a device pointer (no access here) */
HD static void chain_layout(Chain *ch, uint8_t *mem, int k, int v, int Nmax, int64_t nsets)
{
    ch->k = k; ch->v = v; ch->Nmax = Nmax; ch->nsets = nsets;
    ch->vt = 1; for (int i = 0; i < T; i++) ch->vt *= v;
    for (int j = 0; j < T; j++) { int x = 1; for (int q = 0; q < T - 1 - j; q++) x *= v; ch->pw[j] = x; }
    int64_t o = 0;
    ch->A = mem + o; o += al16((int64_t)Nmax * k);
    ch->cnt = (cnt_t *)(mem + o); o += al16(nsets * ch->vt * (int64_t)sizeof(cnt_t));
    ch->unc_set = (uint16_t *)(mem + o); o += al16(nsets * 2);
    ch->setlist = (int32_t *)(mem + o); o += al16(nsets * 4);
    ch->setpos = (int32_t *)(mem + o); o += al16(nsets * 4);
    ch->tabu = (uint32_t *)(mem + o); o += al16((int64_t)Nmax * k * 4);
    ch->uniq = (int32_t *)(mem + o); o += al16((int64_t)Nmax * 4);
    ch->w = (uint16_t *)(mem + o); o += al16(nsets * ch->vt * 2);
}

/* set up a chain whose A already holds N rows (host or device) */
HD static void chain_start(Chain *ch, int N, uint64_t seed, int tabu_len, uint32_t noise)
{
    ch->N = N;
    ch->rng = seed * 0x9E3779B97F4A7C15ULL + 0x632BE59BD9B4E019ULL;
    if (!ch->rng) ch->rng = 1;
    for (int i = 0; i < 4; i++) rnd(ch);
    for (int64_t i = 0; i < (int64_t)ch->Nmax * ch->k; i++) ch->tabu[i] = 0;
    ch->step = 1;
    ch->status = ST_RUN;
    ch->found_N = 0;
    ch->tabu_len = tabu_len;
    ch->noise = noise;
    ch->temp0 = 0; ch->temp = 0; ch->tmin = 0; ch->cool = 1; ch->rowmode = 0; ch->wmode = 0;
    for (int64_t i = 0; i < ch->nsets * ch->vt; i++) ch->w[i] = 1;
    chain_recount(ch);
}

/* bring the chain down to target rows (greedy removal) */
HD static void chain_lower(Chain *ch, int target)
{
    while (ch->N > target) remove_best_row(ch);
    ch->status = ST_RUN;
}

#endif
