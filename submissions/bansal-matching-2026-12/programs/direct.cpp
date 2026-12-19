#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <string_view>
#ifdef NDEBUG
#error Build with assertions enabled to verify every repair
#endif
#include <numeric>
#include <vector>
using namespace std;
struct Field {
    int q, add[32][32]{}, mul[32][32]{}, neg[32]{}, inv[32]{};
    explicit Field(int size) : q(size) {
        int p = q, n = 1, tail = 0;
        if (q == 16)
            p = 2, n = 4, tail = 3;
        if (q == 25)
            p = 5, n = 2, tail = 2;
        if (q == 27)
            p = 3, n = 3, tail = 7;
        for (int x = 0; x < q; x++)
            for (int y = 0; y < q; y++) {
                for (int i = 0, w = 1; i < n; i++, w *= p)
                    add[x][y] += ((x / w + y / w) % p) * w;
                if (!add[x][y])
                    neg[x] = y;
            }
        for (int x = 0; x < q; x++)
            for (int y = 0; y < q; y++) {
                int v = 0, a = x;
                for (int b = y; b; b /= p) {
                    for (int j = 0; j < b % p; j++)
                        v = add[v][a];
                    int carry = a * p / q;
                    a = a * p % q;
                    while (carry--)
                        a = add[a][neg[tail]];
                }
                mul[x][y] = v;
                if (v == 1)
                    inv[x] = y;
            }
        for (int x = 1; x < q; x++)
            assert(inv[x]);
    }
};
struct Solver : Field {
    using Poly = array<uint8_t, 4>;
    struct Basis {
        array<uint8_t, 4> col;
        Poly card[4];
    };
    struct Demand {
        int row, subset;
    };
    struct Node {
        int id, prev, slot;
    };
    int t, d, k, N;
    vector<Poly> coef;
    vector<uint8_t> cells;
    vector<int> targets, owner;
    vector<Basis> bases;
    vector<Demand> demands;
    vector<Node> queue;

    Solver(int strength, int field, int erased, uint32_t seed)
        : Field(field), t(strength), d(erased), k(q + 1), N(q * q * q * (t == 4 ? q : 1)) {
        assert(t == 3 || t == 4);
        vector<int> shift(k);
        for (int &x : shift) {
            seed ^= seed << 13;
            seed ^= seed >> 17;
            seed ^= seed << 5;
            x = seed % q;
        }
        coef.resize(N);
        cells.resize(N * k);
        targets.resize(N);
        vector<int> hits(N);
        for (int r = 0; r < N; r++) {
            for (int a = r, j = 0; j < t; j++, a /= q)
                coef[r][j] = a % q;
            for (int x = 0; x < k; x++) {
                int v = coef[r][t - 1];
                if (x < q)
                    for (int j = t - 2; j >= 0; j--)
                        v = add[mul[v][x]][coef[r][j]];
                cells[r * k + x] = add[v][neg[shift[x]]];
                hits[r] += cells[r * k + x] < d;
            }
        }
        iota(targets.begin(), targets.end(), 0);
        stable_sort(targets.begin(), targets.end(),
                    [&](int x, int y) { return hits[x] > hits[y]; });
        Basis b{};
        combinations(b, 0, 0);
    }
    // Precompute the degree < t cardinal polynomial for each point
    // of each t-set, including the leading-coefficient column.
    void combinations(Basis &b, int pos, int first) {
        if (pos < t) {
            for (int y = first; y <= k - t + pos; y++) {
                b.col[pos] = y;
                combinations(b, pos + 1, y + 1);
            }
            return;
        }
        for (int i = 0; i < t; i++) {
            Poly poly{1};
            int y = b.col[i], den = 1;
            for (int j = 0; j < t; j++)
                if (i != j) {
                    int z = b.col[j];
                    if (z == q)
                        continue;
                    if (y != q)
                        den = mul[den][add[y][neg[z]]];
                    for (int a = t - 1; a >= 0; a--)
                        poly[a] = add[(a ? poly[a - 1] : 0)][mul[neg[z]][poly[a]]];
                }
            for (int a = 0; a < t; a++)
                b.card[i][a] = mul[poly[a]][inv[den]];
        }
        bases.push_back(b);
    }
    int slot(int row, int x, int e) const {
        // At a finite column the value determines the constant coefficient.
        int group = x == q ? row % (N / q) : row / q;
        return (group * k + x) * d + e;
    }
    // A slot is a particular retired cell in a retained row. A search
    // marks queued slots with -2, then restores every off-path owner.
    bool augment(int id, const vector<bool> &removed) {
        queue.clear();
        queue.push_back({id, -1, -1});
        bool ok = false;
        for (int l = 0; l < (int)queue.size() && !ok; l++) {
            auto [r, s] = demands[queue[l].id];
            auto &b = bases[s];
            for (int j = 0; j < t && !ok; j++) {
                int x = b.col[j], val = cells[r * k + x];
                for (int e = 0; e < d; e++) {
                    int c = add[e][neg[val]], w = 0;
                    for (int a = t - 1; a >= 0; a--)
                        w = w * q + add[coef[r][a]][mul[c][b.card[j][a]]];
                    if (removed[w])
                        continue;
                    int u = slot(w, x, e);
                    if (owner[u] == -1) {
                        for (int p = l; p != -1; p = queue[p].prev) {
                            owner[u] = queue[p].id;
                            u = queue[p].slot;
                        }
                        ok = true;
                        break;
                    }
                    if (owner[u] >= 0) {
                        queue.push_back({owner[u], l, u});
                        owner[u] = -2;
                    }
                }
            }
        }
        for (auto &n : queue)
            if (n.slot >= 0 && owner[n.slot] == -2)
                owner[n.slot] = n.id;
        return ok;
    }
    bool solve(int count, bool emit) {
        vector<bool> removed(N);
        for (int i = 0; i < count; i++)
            removed[targets[i]] = true;
        owner.assign(k * N / q * d, -1);
        demands.clear();
        for (int i = 0; i < count; i++) {
            int r = targets[i];
            for (int s = 0; s < (int)bases.size(); s++) {
                auto &b = bases[s];
                bool need = true;
                for (int j = 0; j < t; j++)
                    if (cells[r * k + b.col[j]] < d) {
                        need = false;
                        break;
                    }
                if (!need)
                    continue;
                demands.push_back({r, s});
                if (!augment((int)demands.size() - 1, removed)) {
                    return false;
                }
            }
        }
        vector<bool> served(demands.size());
        for (int r = 0; r < N; r++)
            if (!removed[r]) {
                for (int x = 0; x < k; x++) {
                    int e = cells[r * k + x], v = e;
                    if (e < d) {
                        int i = owner[slot(r, x, e)];
                        v = d;
                        if (i >= 0) {
                            assert(!served[i]);
                            served[i] = true;
                            auto [p, s] = demands[i];
                            auto &b = bases[s];
                            int found = 0;
                            for (int j = 0; j < t; j++) {
                                int y = b.col[j];
                                if (x == y)
                                    found++;
                                else
                                    assert(cells[r * k + y] == cells[p * k + y]);
                            }
                            assert(found == 1);
                            v = cells[p * k + x];
                        }
                    }
                    assert(v >= d && v < q);
                    if (emit)
                        printf("%d%c", v - d, x == q ? '\n' : ' ');
                }
            }
        assert(find(served.begin(), served.end(), false) == served.end());
        return true;
    }
};
struct Case {
    int t, q, d, seed, remove;
};
constexpr Case cases[] = {
    {3, 16, 1, 3, 17},  {3, 19, 1, 1, 15},  {3, 23, 1, 11, 13}, {3, 25, 1, 28, 13},
    {3, 27, 2, 52, 34}, {4, 11, 1, 2, 207}, {4, 16, 2, 7, 480}, {4, 16, 1, 7, 135},
    {4, 19, 2, 7, 402}, {4, 19, 1, 7, 106}, {4, 23, 3, 7, 665}, {4, 23, 2, 7, 291},
    {4, 23, 1, 7, 92},
};
int main(int argc, char **argv) {
    bool verify = argc == 1;
    for (auto c : cases) {
        int k = c.q + 1, v = c.q - c.d;
        char name[64];
        snprintf(name, sizeof(name), "%d-%d-%d", c.t, k, v);
        if (!verify && (argc != 2 || string_view(argv[1]) != name))
            continue;
        Solver solver(c.t, c.q, c.d, c.seed);
        if (!solver.solve(c.remove, !verify)) {
            fprintf(stderr, "No complete matching for %s\n", name);
            return 1;
        }
        fprintf(stderr, "CA(%d; %d,%d,%d): %zu interactions restored\n", solver.N - c.remove,
                c.t, k, v, solver.demands.size());
        if (!verify)
            return fflush(stdout) == 0 ? 0 : 1;
    }
    if (verify)
        return 0;
    fprintf(
        stderr,
        "Run with no arguments to check all cases, or give a listed t-k-v triple to emit.\n");
    return 2;
}
