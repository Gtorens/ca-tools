// Multi-threaded Focused-Tabu + Breakout-Weighted Tabu + Simulated Annealing Covering Array Hunter
// Features:
//  - Separate uint16_t cov array for maximum L2 cache locality (2 bytes/tuple)
//  - Dynamic frozen-core phase (restores best frozen array before unfreezing)
//  - Nurmela focused d_H=1 candidate search with anti-melt best-basin restoration
//  - Built-in independent full-array verification before accepting any 0-uncovered solution

#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <mutex>
#include <numeric>
#include <random>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

namespace fs = std::filesystem;

struct ColSubset {
    uint32_t s;
    uint32_t s_vt;
    uint16_t stride;
};

struct Problem {
    int t = 0;
    int v = 0;
    int k = 0;
    uint32_t vt = 0;
    uint32_t M = 0;
    uint32_t T_total = 0;
    std::vector<std::array<int, 8>> subset_cols;
    std::vector<uint16_t> place_val;
    std::vector<std::vector<ColSubset>> col_subsets;

    void init(int t_, int v_, int k_) {
        t = t_;
        v = v_;
        k = k_;
        vt = 1;
        for (int i = 0; i < t; ++i) vt *= static_cast<uint32_t>(v);
        place_val.resize(t);
        uint32_t p = 1;
        for (int i = t - 1; i >= 0; --i) {
            place_val[i] = static_cast<uint16_t>(p);
            p *= static_cast<uint32_t>(v);
        }

        subset_cols.clear();
        col_subsets.assign(k, {});
        std::vector<int> cur(t);
        for (int i = 0; i < t; ++i) cur[i] = i;
        while (true) {
            uint32_t s_idx = static_cast<uint32_t>(subset_cols.size());
            uint32_t s_vt = s_idx * vt;
            std::array<int, 8> arr{};
            for (int i = 0; i < t; ++i) {
                arr[i] = cur[i];
                col_subsets[cur[i]].push_back({s_idx, s_vt, place_val[i]});
            }
            subset_cols.push_back(arr);

            int idx = t - 1;
            while (idx >= 0 && cur[idx] == k - t + idx) idx--;
            if (idx < 0) break;
            cur[idx]++;
            for (int j = idx + 1; j < t; ++j) cur[j] = cur[j - 1] + 1;
        }
        M = static_cast<uint32_t>(subset_cols.size());
        T_total = M * vt;
    }
};

static bool load_array_file(const std::string& path, int v, std::vector<uint8_t>& data, int& N_out, int& k_out) {
    std::ifstream in(path);
    if (!in) return false;
    std::vector<std::vector<int>> rows;
    std::string line;
    int min_v = 1000000, max_v = -1000000;
    while (std::getline(in, line)) {
        for (char& ch : line) if (ch == ',' || ch == ';') ch = ' ';
        std::istringstream iss(line);
        std::string tok;
        std::vector<int> r;
        while (iss >> tok) {
            int val = std::stoi(tok);
            r.push_back(val);
            min_v = std::min(min_v, val);
            max_v = std::max(max_v, val);
        }
        if (!r.empty()) rows.push_back(std::move(r));
    }
    if (rows.empty()) return false;
    N_out = static_cast<int>(rows.size());
    k_out = static_cast<int>(rows[0].size());
    int shift = (min_v == 1 && max_v == v) ? 1 : 0;
    data.resize(static_cast<size_t>(N_out) * k_out);
    for (int r = 0; r < N_out; ++r) {
        if (static_cast<int>(rows[r].size()) != k_out) return false;
        for (int c = 0; c < k_out; ++c) {
            int x = rows[r][c] - shift;
            if (x < 0 || x >= v) return false;
            data[static_cast<size_t>(r) * k_out + c] = static_cast<uint8_t>(x);
        }
    }
    return true;
}

static void save_array_file(const std::string& path, const std::vector<uint8_t>& A, int N, int k) {
    std::ofstream out(path);
    for (int r = 0; r < N; ++r) {
        for (int c = 0; c < k; ++c) {
            if (c) out << ' ';
            out << static_cast<int>(A[static_cast<size_t>(r) * k + c]);
        }
        out << '\n';
    }
}

static uint64_t independent_uncov_count(const Problem& prob, const std::vector<uint8_t>& A, int N) {
    uint64_t uncov = 0;
    std::vector<uint8_t> seen(prob.vt);
    for (uint32_t s = 0; s < prob.M; ++s) {
        std::fill(seen.begin(), seen.end(), 0);
        const auto& cols = prob.subset_cols[s];
        uint32_t covered = 0;
        for (int r = 0; r < N; ++r) {
            const uint8_t* row = &A[static_cast<size_t>(r) * prob.k];
            uint32_t code = 0;
            for (int j = 0; j < prob.t; ++j) {
                code = code * static_cast<uint32_t>(prob.v) + row[cols[j]];
            }
            if (!seen[code]) {
                seen[code] = 1;
                covered++;
            }
        }
        uncov += (prob.vt - covered);
    }
    return uncov;
}

static std::vector<uint32_t> compute_unique_row_losses(const Problem& prob, const std::vector<uint8_t>& A, int N) {
    std::vector<uint16_t> cov(prob.T_total, 0);
    std::vector<int32_t> owner(prob.T_total, -1);
    for (int r = 0; r < N; ++r) {
        const uint8_t* row = &A[static_cast<size_t>(r) * prob.k];
        for (uint32_t s = 0; s < prob.M; ++s) {
            const auto& cols = prob.subset_cols[s];
            uint32_t code = 0;
            for (int j = 0; j < prob.t; ++j) {
                code = code * static_cast<uint32_t>(prob.v) + row[cols[j]];
            }
            uint32_t u = s * prob.vt + code;
            uint16_t c = ++cov[u];
            if (c == 1) owner[u] = r;
            else owner[u] = -1;
        }
    }
    std::vector<uint32_t> losses(N, 0);
    for (uint32_t u = 0; u < prob.T_total; ++u) {
        if (cov[u] == 1 && owner[u] >= 0) {
            losses[owner[u]]++;
        }
    }
    return losses;
}

struct SolverState {
    const Problem& prob;
    int N;
    std::vector<uint8_t> A;
    std::vector<uint8_t> frozen;
    std::vector<uint16_t> cov;
    std::vector<uint16_t> weight;
    std::vector<uint32_t> uncov_list;
    std::vector<int32_t> uncov_pos;
    std::vector<uint16_t> row_tuples;
    std::vector<uint16_t> subset_tuples;
    std::vector<uint64_t> tabu_until;
    std::vector<uint8_t> match_pos;

    SolverState(const Problem& p, int n, bool need_weights)
        : prob(p), N(n),
          A(static_cast<size_t>(n) * p.k, 0),
          frozen(static_cast<size_t>(n) * p.k, 0),
          cov(p.T_total, 0),
          weight(need_weights ? p.T_total : 0, 1),
          uncov_pos(p.T_total, -1),
          row_tuples(static_cast<size_t>(n) * p.M, 0),
          subset_tuples(static_cast<size_t>(p.M) * n, 0),
          tabu_until(static_cast<size_t>(n) * p.k * p.v, 0),
          match_pos(p.vt, 0xFF) {}

    void rebuild_tables() {
        std::fill(cov.begin(), cov.end(), 0);
        std::fill(uncov_pos.begin(), uncov_pos.end(), -1);
        uncov_list.clear();

        for (int r = 0; r < N; ++r) {
            const uint8_t* row = &A[static_cast<size_t>(r) * prob.k];
            uint16_t* rt = &row_tuples[static_cast<size_t>(r) * prob.M];
            for (uint32_t s = 0; s < prob.M; ++s) {
                const auto& cols = prob.subset_cols[s];
                uint32_t code = 0;
                for (int j = 0; j < prob.t; ++j) {
                    code = code * static_cast<uint32_t>(prob.v) + row[cols[j]];
                }
                rt[s] = static_cast<uint16_t>(code);
                subset_tuples[static_cast<size_t>(s) * N + r] = static_cast<uint16_t>(code);
                cov[s * prob.vt + code]++;
            }
        }
        for (uint32_t u = 0; u < prob.T_total; ++u) {
            if (cov[u] == 0) {
                uncov_pos[u] = static_cast<int32_t>(uncov_list.size());
                uncov_list.push_back(u);
            }
        }
    }

    inline int32_t eval_move_unweighted(int r, int c, int new_sym) const {
        int old_sym = A[static_cast<size_t>(r) * prob.k + c];
        int32_t d_uncov = 0;
        const uint16_t* rt = &row_tuples[static_cast<size_t>(r) * prob.M];
        const int diff = new_sym - old_sym;
        const auto* cs_ptr = prob.col_subsets[c].data();
        const size_t cs_len = prob.col_subsets[c].size();
        for (size_t i = 0; i < cs_len; ++i) {
            const uint32_t s = cs_ptr[i].s;
            const uint32_t s_base = cs_ptr[i].s_vt;
            const uint16_t old_code = rt[s];
            const uint16_t new_code = static_cast<uint16_t>(static_cast<int>(old_code) + diff * static_cast<int>(cs_ptr[i].stride));
            d_uncov += (cov[s_base + old_code] == 1) ? 1 : 0;
            d_uncov -= (cov[s_base + new_code] == 0) ? 1 : 0;
        }
        return d_uncov;
    }

    inline std::pair<int32_t, int64_t> eval_move_weighted(int r, int c, int new_sym) const {
        int old_sym = A[static_cast<size_t>(r) * prob.k + c];
        int32_t d_uncov = 0;
        int64_t d_w = 0;
        const uint16_t* rt = &row_tuples[static_cast<size_t>(r) * prob.M];
        const int diff = new_sym - old_sym;
        const auto* cs_ptr = prob.col_subsets[c].data();
        const size_t cs_len = prob.col_subsets[c].size();
        for (size_t i = 0; i < cs_len; ++i) {
            const uint32_t s = cs_ptr[i].s;
            const uint32_t s_base = cs_ptr[i].s_vt;
            const uint16_t old_code = rt[s];
            const uint16_t new_code = static_cast<uint16_t>(static_cast<int>(old_code) + diff * static_cast<int>(cs_ptr[i].stride));
            const uint32_t old_u = s_base + old_code;
            const uint32_t new_u = s_base + new_code;
            if (cov[old_u] == 1) {
                d_uncov += 1;
                d_w += static_cast<int64_t>(weight[old_u]);
            }
            if (cov[new_u] == 0) {
                d_uncov -= 1;
                d_w -= static_cast<int64_t>(weight[new_u]);
            }
        }
        return {d_uncov, d_w};
    }

    inline void apply_move(int r, int c, int new_sym) {
        size_t idx_rc = static_cast<size_t>(r) * prob.k + c;
        int old_sym = A[idx_rc];
        if (old_sym == new_sym) return;
        A[idx_rc] = static_cast<uint8_t>(new_sym);
        const int diff = new_sym - old_sym;
        uint16_t* rt = &row_tuples[static_cast<size_t>(r) * prob.M];

        for (const auto& cs : prob.col_subsets[c]) {
            uint32_t s = cs.s;
            uint32_t s_base = cs.s_vt;
            uint16_t old_code = rt[s];
            uint16_t new_code = static_cast<uint16_t>(static_cast<int>(old_code) + diff * static_cast<int>(cs.stride));
            rt[s] = new_code;
            subset_tuples[static_cast<size_t>(s) * N + r] = new_code;

            uint32_t old_u = s_base + old_code;
            uint32_t new_u = s_base + new_code;

            if (--cov[old_u] == 0) {
                uncov_pos[old_u] = static_cast<int32_t>(uncov_list.size());
                uncov_list.push_back(old_u);
            }
            if (cov[new_u]++ == 0) {
                int32_t pos = uncov_pos[new_u];
                uint32_t last_u = uncov_list.back();
                uncov_list[pos] = last_u;
                uncov_pos[last_u] = pos;
                uncov_list.pop_back();
                uncov_pos[new_u] = -1;
            }
        }
    }
};

static void init_extend(SolverState& st, const std::vector<uint8_t>& A0, int N0, int k0,
                        std::mt19937_64& rng, bool plant_uncov_extra) {
    const Problem& prob = st.prob;
    std::fill(st.frozen.begin(), st.frozen.end(), 0);
    for (int r = 0; r < N0; ++r) {
        for (int c = 0; c < k0; ++c) {
            st.A[static_cast<size_t>(r) * prob.k + c] = A0[static_cast<size_t>(r) * k0 + c];
            st.frozen[static_cast<size_t>(r) * prob.k + c] = 1;
        }
        for (int c = k0; c < prob.k; ++c) {
            st.A[static_cast<size_t>(r) * prob.k + c] = static_cast<uint8_t>(rng() % prob.v);
        }
    }
    for (int r = N0; r < st.N; ++r) {
        for (int c = 0; c < prob.k; ++c) {
            st.A[static_cast<size_t>(r) * prob.k + c] = static_cast<uint8_t>(rng() % prob.v);
        }
    }
    st.rebuild_tables();

    std::vector<int> row_order(N0);
    std::iota(row_order.begin(), row_order.end(), 0);
    for (int pass = 0; pass < 3; ++pass) {
        std::shuffle(row_order.begin(), row_order.end(), rng);
        for (int r : row_order) {
            for (int c = k0; c < prob.k; ++c) {
                int old_sym = st.A[static_cast<size_t>(r) * prob.k + c];
                int best_sym = old_sym;
                int32_t best_d = 0;
                int tie = 1;
                for (int sym = 0; sym < prob.v; ++sym) {
                    if (sym == old_sym) continue;
                    int32_t du = st.eval_move_unweighted(r, c, sym);
                    if (du < best_d) {
                        best_d = du;
                        best_sym = sym;
                        tie = 1;
                    } else if (du == best_d && (rng() % (++tie) == 0)) {
                        best_sym = sym;
                    }
                }
                if (best_sym != old_sym) st.apply_move(r, c, best_sym);
            }
        }
    }

    if (st.N > N0) {
        std::vector<uint8_t> fixed(prob.k, 0);
        std::vector<int> col_order(prob.k);
        std::iota(col_order.begin(), col_order.end(), 0);
        for (int r = N0; r < st.N; ++r) {
            std::fill(fixed.begin(), fixed.end(), 0);
            if (plant_uncov_extra && !st.uncov_list.empty()) {
                uint32_t u = st.uncov_list[rng() % st.uncov_list.size()];
                uint32_t s = u / prob.vt;
                uint32_t code = u % prob.vt;
                std::array<int, 8> tvals{};
                uint32_t tmp = code;
                for (int j = prob.t - 1; j >= 0; --j) {
                    tvals[j] = static_cast<int>(tmp % prob.v);
                    tmp /= prob.v;
                }
                const auto& cols = prob.subset_cols[s];
                for (int j = 0; j < prob.t; ++j) {
                    int c = cols[j];
                    fixed[c] = 1;
                    if (st.A[static_cast<size_t>(r) * prob.k + c] != tvals[j]) {
                        st.apply_move(r, c, tvals[j]);
                    }
                }
            }
            std::shuffle(col_order.begin(), col_order.end(), rng);
            for (int c : col_order) {
                if (fixed[c]) continue;
                int old_sym = st.A[static_cast<size_t>(r) * prob.k + c];
                int best_sym = old_sym;
                int32_t best_d = 0;
                int tie = 1;
                for (int sym = 0; sym < prob.v; ++sym) {
                    if (sym == old_sym) continue;
                    int32_t du = st.eval_move_unweighted(r, c, sym);
                    if (du < best_d) {
                        best_d = du;
                        best_sym = sym;
                        tie = 1;
                    } else if (du == best_d && (rng() % (++tie) == 0)) {
                        best_sym = sym;
                    }
                }
                if (best_sym != old_sym) st.apply_move(r, c, best_sym);
            }
        }
    }
}

static void init_scratch(SolverState& st, std::mt19937_64& rng) {
    const Problem& prob = st.prob;
    std::fill(st.frozen.begin(), st.frozen.end(), 0);
    for (int r = 0; r < st.N; ++r) {
        for (int c = 0; c < prob.k; ++c) {
            st.A[static_cast<size_t>(r) * prob.k + c] = static_cast<uint8_t>(rng() % prob.v);
        }
    }
    st.rebuild_tables();
    std::vector<int> col_order(prob.k);
    std::iota(col_order.begin(), col_order.end(), 0);
    for (int pass = 0; pass < 2; ++pass) {
        for (int r = 0; r < st.N; ++r) {
            std::shuffle(col_order.begin(), col_order.end(), rng);
            for (int c : col_order) {
                int old_sym = st.A[static_cast<size_t>(r) * prob.k + c];
                int best_sym = old_sym;
                int32_t best_d = 0;
                int tie = 1;
                for (int sym = 0; sym < prob.v; ++sym) {
                    if (sym == old_sym) continue;
                    int32_t du = st.eval_move_unweighted(r, c, sym);
                    if (du < best_d) {
                        best_d = du;
                        best_sym = sym;
                        tie = 1;
                    } else if (du == best_d && (rng() % (++tie) == 0)) {
                        best_sym = sym;
                    }
                }
                if (best_sym != old_sym) st.apply_move(r, c, best_sym);
            }
        }
    }
}

struct CandMove {
    int r;
    int c;
    int sym;
};

struct SearchResult {
    bool solved = false;
    uint32_t best_uncov = std::numeric_limits<uint32_t>::max();
    std::vector<uint8_t> best_A;
    uint64_t total_steps = 0;
    double elapsed_sec = 0.0;
};

static SearchResult run_parallel_search(
    const Problem& prob, int N, int mode_type,
    const std::vector<uint8_t>* base_A, int base_N, int base_k,
    int threads, double max_secs, uint64_t freeze_steps, uint64_t seed, bool verbose = false)
{
    std::atomic<bool> stop_flag{false};
    std::atomic<bool> solved_flag{false};
    std::atomic<uint32_t> global_best_uncov{std::numeric_limits<uint32_t>::max()};
    std::atomic<uint64_t> global_steps{0};
    std::mutex res_mtx;
    SearchResult final_res;

    std::vector<int> drop_candidates;
    if (mode_type == 2 && base_A != nullptr) {
        auto losses = compute_unique_row_losses(prob, *base_A, base_N);
        drop_candidates.resize(base_N);
        std::iota(drop_candidates.begin(), drop_candidates.end(), 0);
        std::sort(drop_candidates.begin(), drop_candidates.end(), [&](int a, int b) {
            return losses[a] < losses[b];
        });
    }

    auto t_start = std::chrono::steady_clock::now();

    std::vector<std::thread> pool;
    for (int tid = 0; tid < threads; ++tid) {
        pool.emplace_back([&, tid]() {
            std::mt19937_64 rng(seed ^ (0x9e3779b97f4a7c15ULL * (tid + 1)));
            // 0: Pure Nurmela Focused Tabu (fastest L2 cache!)
            // 1: Breakout-Weighted Focused Tabu (50% of threads!)
            // 2: Focused Tabu + gentle SA
            int strat = (tid % 2 == 1) ? 1 : ((tid % 4 == 2) ? 2 : 0);
            SolverState st(prob, N, strat == 1);

            bool freeze_active = false;
            uint64_t max_freeze = 0;
            if (mode_type == 1) {
                if (tid % 4 == 0) max_freeze = freeze_steps;
                else if (tid % 4 == 1) max_freeze = freeze_steps / 2;
                else if (tid % 4 == 2) max_freeze = freeze_steps * 2;
                else max_freeze = std::min<uint64_t>(freeze_steps, 5000);
                freeze_active = (max_freeze > 0);
                init_extend(st, *base_A, base_N, base_k, rng, (tid % 2 == 0));
            } else if (mode_type == 2) {
                int pick_idx = tid % std::min(base_N, std::max(4, threads));
                int drop_r = drop_candidates[pick_idx];
                int dst = 0;
                for (int r = 0; r < base_N; ++r) {
                    if (r == drop_r) continue;
                    std::copy_n(&(*base_A)[static_cast<size_t>(r) * prob.k], prob.k,
                                &st.A[static_cast<size_t>(dst) * prob.k]);
                    dst++;
                }
                st.rebuild_tables();
            } else {
                init_scratch(st, rng);
            }

            uint32_t thread_best = static_cast<uint32_t>(st.uncov_list.size());
            std::vector<uint8_t> thread_best_A = st.A;
            {
                std::lock_guard<std::mutex> lk(res_mtx);
                if (thread_best < final_res.best_uncov) {
                    final_res.best_uncov = thread_best;
                    final_res.best_A = st.A;
                    global_best_uncov.store(thread_best, std::memory_order_relaxed);
                }
            }
            if (verbose && tid < 3) {
                std::lock_guard<std::mutex> lk(res_mtx);
                std::cout << "  [tid=" << tid << " strat=" << strat << " max_freeze=" << max_freeze
                          << "] init_uncov=" << thread_best << "\n";
            }
            if (thread_best == 0 && independent_uncov_count(prob, st.A, N) == 0) {
                std::lock_guard<std::mutex> lk(res_mtx);
                if (!solved_flag.exchange(true)) {
                    final_res.solved = true;
                    final_res.best_uncov = 0;
                    final_res.best_A = st.A;
                }
                stop_flag.store(true);
                return;
            }

            std::vector<CandMove> cands;
            cands.reserve(256);
            std::array<int, 8> tsyms{};
            std::vector<uint16_t> clear_list;
            clear_list.reserve(64);

            int frozen_tenure_min = std::max(6, std::min(28, (N * prob.k) / 180));
            int unfrozen_tenure_min = (tid % 2 == 0) ? 5 : std::max(6, std::min(24, (N * prob.k) / 220));
            int unfrozen_tenure_span = (tid % 2 == 0) ? 8 : std::max(6, unfrozen_tenure_min);

            uint64_t step = 0;
            uint64_t last_improve_step = 0;
            uint64_t freeze_patience = 12000;
            uint64_t restore_patience = 25000;
            double sa_temp = 0.40;

            auto collect_cands_for_tuple = [&](uint32_t u, bool use_freeze) {
                uint32_t s = u / prob.vt;
                uint16_t target_code = static_cast<uint16_t>(u % prob.vt);
                uint32_t tmp = target_code;
                for (int j = prob.t - 1; j >= 0; --j) {
                    tsyms[j] = static_cast<int>(tmp % prob.v);
                    tmp /= prob.v;
                }

                clear_list.clear();
                for (int pos = 0; pos < prob.t; ++pos) {
                    for (int alt = 0; alt < prob.v; ++alt) {
                        if (alt == tsyms[pos]) continue;
                        uint16_t d1 = static_cast<uint16_t>(
                            static_cast<int>(target_code) + (alt - tsyms[pos]) * static_cast<int>(prob.place_val[pos]));
                        st.match_pos[d1] = static_cast<uint8_t>(pos);
                        clear_list.push_back(d1);
                    }
                }

                cands.clear();
                const uint16_t* st_ptr = &st.subset_tuples[static_cast<size_t>(s) * N];
                const auto& scols = prob.subset_cols[s];
                for (int r = 0; r < N; ++r) {
                    uint8_t pos = st.match_pos[st_ptr[r]];
                    if (pos != 0xFF) {
                        int c = scols[pos];
                        if (!use_freeze || !st.frozen[static_cast<size_t>(r) * prob.k + c]) {
                            cands.push_back({r, c, tsyms[pos]});
                        }
                    }
                }
                for (uint16_t d1 : clear_list) st.match_pos[d1] = 0xFF;

                if (cands.empty()) {
                    int best_hd = prob.t + 1;
                    for (int r = 0; r < N; ++r) {
                        int hd = 0;
                        int unfrozen_diff = 0;
                        uint32_t code = st_ptr[r];
                        for (int j = prob.t - 1; j >= 0; --j) {
                            int sym = static_cast<int>(code % prob.v);
                            code /= prob.v;
                            if (sym != tsyms[j]) {
                                hd++;
                                int c = scols[j];
                                if (!use_freeze || !st.frozen[static_cast<size_t>(r) * prob.k + c]) {
                                    unfrozen_diff++;
                                }
                            }
                        }
                        if (unfrozen_diff > 0 && hd <= best_hd) {
                            if (hd < best_hd) {
                                best_hd = hd;
                                cands.clear();
                            }
                            uint32_t code2 = st_ptr[r];
                            for (int j = prob.t - 1; j >= 0; --j) {
                                int sym = static_cast<int>(code2 % prob.v);
                                code2 /= prob.v;
                                if (sym != tsyms[j]) {
                                    int c = scols[j];
                                    if (!use_freeze || !st.frozen[static_cast<size_t>(r) * prob.k + c]) {
                                        cands.push_back({r, c, tsyms[j]});
                                    }
                                }
                            }
                        }
                    }
                }
            };

            while (!stop_flag.load(std::memory_order_relaxed)) {
                if ((step & 63ULL) == 0) {
                    auto now = std::chrono::steady_clock::now();
                    double secs = std::chrono::duration<double>(now - t_start).count();
                    if (verbose && tid < 3 && (step % 32768ULL == 0) && step > 0) {
                        std::lock_guard<std::mutex> lk(res_mtx);
                        std::cout << "  [tid=" << tid << " t=" << std::fixed << std::setprecision(1) << secs
                                  << "s step=" << step << " frz=" << freeze_active << "] cur=" << st.uncov_list.size()
                                  << " best=" << thread_best << " global=" << global_best_uncov.load() << "\n";
                    }
                    if (secs >= max_secs) {
                        stop_flag.store(true);
                        break;
                    }
                }

                if (freeze_active && (step >= max_freeze || (step - last_improve_step >= freeze_patience))) {
                    freeze_active = false;
                    st.A = thread_best_A;
                    st.rebuild_tables();
                    std::fill(st.tabu_until.begin(), st.tabu_until.end(), 0);
                    last_improve_step = step;
                }

                uint32_t cur_uncov = static_cast<uint32_t>(st.uncov_list.size());
                if (cur_uncov == 0) {
                    if (independent_uncov_count(prob, st.A, N) == 0) {
                        std::lock_guard<std::mutex> lk(res_mtx);
                        if (!solved_flag.exchange(true)) {
                            final_res.solved = true;
                            final_res.best_uncov = 0;
                            final_res.best_A = st.A;
                        }
                        stop_flag.store(true);
                        break;
                    } else {
                        st.rebuild_tables();
                        cur_uncov = static_cast<uint32_t>(st.uncov_list.size());
                    }
                }

                uint32_t melt_margin = std::max<uint32_t>(60, thread_best / 2 + 30);
                uint64_t cur_restore_pat = (thread_best <= 10) ? 3000 : restore_patience;
                if (!freeze_active && ((cur_uncov > thread_best + melt_margin) || (step - last_improve_step >= cur_restore_pat))) {
                    st.A = thread_best_A;
                    st.rebuild_tables();
                    std::fill(st.tabu_until.begin(), st.tabu_until.end(), 0);
                    cur_uncov = static_cast<uint32_t>(st.uncov_list.size());
                    last_improve_step = step;
                    if (strat == 1) {
                        for (uint32_t uu : st.uncov_list) {
                            if (st.weight[uu] < 10000) st.weight[uu] += 1;
                        }
                    } else if (strat == 2) {
                        sa_temp = 0.50;
                    }
                    if (cur_uncov > 0) {
                        int kicks = (rng() % 3) + 1;
                        for (int q = 0; q < kicks; ++q) {
                            uint32_t uu = st.uncov_list[rng() % cur_uncov];
                            collect_cands_for_tuple(uu, false);
                            if (!cands.empty()) {
                                const auto& mv = cands[rng() % cands.size()];
                                st.apply_move(mv.r, mv.c, mv.sym);
                            }
                        }
                        cur_uncov = static_cast<uint32_t>(st.uncov_list.size());
                    }
                }

                uint32_t u = 0;
                if (strat == 1 && cur_uncov > 4 && (rng() % 3 == 0)) {
                    uint16_t bw = 0;
                    for (int q = 0; q < 4; ++q) {
                        uint32_t cu = st.uncov_list[rng() % cur_uncov];
                        if (st.weight[cu] >= bw) {
                            bw = st.weight[cu];
                            u = cu;
                        }
                    }
                } else {
                    u = st.uncov_list[rng() % cur_uncov];
                }

                collect_cands_for_tuple(u, freeze_active);
                if (cands.empty()) {
                    if (freeze_active) {
                        freeze_active = false;
                        collect_cands_for_tuple(u, false);
                    }
                    if (cands.empty()) {
                        step++;
                        continue;
                    }
                }

                CandMove best_mv{-1, -1, -1};
                int32_t best_du = std::numeric_limits<int32_t>::max();
                int64_t best_score = std::numeric_limits<int64_t>::max();
                int tie_count = 0;

                CandMove fallback_mv{-1, -1, -1};
                int64_t fallback_score = std::numeric_limits<int64_t>::max();
                int32_t fallback_du = std::numeric_limits<int32_t>::max();
                int fallback_tie = 0;

                bool sa_accepted = false;
                if (strat == 2 && cands.size() > 1 && (rng() % 16 == 0)) {
                    const auto& mv = cands[rng() % cands.size()];
                    int32_t du = st.eval_move_unweighted(mv.r, mv.c, mv.sym);
                    if (du <= 0 || std::uniform_real_distribution<double>(0.0, 1.0)(rng) < std::exp(-static_cast<double>(du) / sa_temp)) {
                        best_mv = mv;
                        best_du = du;
                        sa_accepted = true;
                    }
                }

                if (!sa_accepted) {
                    if (strat == 1) {
                        for (const auto& mv : cands) {
                            auto [du, dw] = st.eval_move_weighted(mv.r, mv.c, mv.sym);
                            int64_t new_uncov = static_cast<int64_t>(cur_uncov) + du;
                            if (new_uncov == 0) {
                                best_mv = mv;
                                best_du = du;
                                break;
                            }
                            bool is_tabu = st.tabu_until[(static_cast<size_t>(mv.r) * prob.k + mv.c) * prob.v + mv.sym] > step;
                            bool aspired = (new_uncov < static_cast<int64_t>(thread_best));
                            if (!is_tabu || aspired) {
                                if (dw < best_score || (dw == best_score && du < best_du)) {
                                    best_score = dw;
                                    best_du = du;
                                    best_mv = mv;
                                    tie_count = 1;
                                } else if (dw == best_score && du == best_du && (rng() % (++tie_count) == 0)) {
                                    best_mv = mv;
                                }
                            }
                            if (dw < fallback_score || (dw == fallback_score && du < fallback_du)) {
                                fallback_score = dw;
                                fallback_du = du;
                                fallback_mv = mv;
                                fallback_tie = 1;
                            } else if (dw == fallback_score && du == fallback_du && (rng() % (++fallback_tie) == 0)) {
                                fallback_mv = mv;
                            }
                        }
                    } else {
                        for (const auto& mv : cands) {
                            int32_t du = st.eval_move_unweighted(mv.r, mv.c, mv.sym);
                            int64_t new_uncov = static_cast<int64_t>(cur_uncov) + du;
                            if (new_uncov == 0) {
                                best_mv = mv;
                                best_du = du;
                                break;
                            }
                            bool is_tabu = st.tabu_until[(static_cast<size_t>(mv.r) * prob.k + mv.c) * prob.v + mv.sym] > step;
                            bool aspired = (new_uncov < static_cast<int64_t>(thread_best));
                            if (!is_tabu || aspired) {
                                if (du < best_du) {
                                    best_du = du;
                                    best_mv = mv;
                                    tie_count = 1;
                                } else if (du == best_du && (rng() % (++tie_count) == 0)) {
                                    best_mv = mv;
                                }
                            }
                            if (du < fallback_du) {
                                fallback_du = du;
                                fallback_mv = mv;
                                fallback_tie = 1;
                            } else if (du == fallback_du && (rng() % (++fallback_tie) == 0)) {
                                fallback_mv = mv;
                            }
                        }
                    }
                    if (best_mv.r < 0) best_mv = fallback_mv;
                }

                if (best_mv.r >= 0) {
                    int old_sym = st.A[static_cast<size_t>(best_mv.r) * prob.k + best_mv.c];
                    st.apply_move(best_mv.r, best_mv.c, best_mv.sym);

                    uint64_t tenure = freeze_active
                        ? static_cast<uint64_t>(frozen_tenure_min + (rng() % std::max(4, frozen_tenure_min)))
                        : static_cast<uint64_t>(unfrozen_tenure_min + (rng() % unfrozen_tenure_span));
                    st.tabu_until[(static_cast<size_t>(best_mv.r) * prob.k + best_mv.c) * prob.v + old_sym] = step + tenure;

                    uint32_t after_uncov = static_cast<uint32_t>(st.uncov_list.size());
                    if (after_uncov < thread_best) {
                        thread_best = after_uncov;
                        thread_best_A = st.A;
                        last_improve_step = step;
                        if (after_uncov < global_best_uncov.load(std::memory_order_relaxed)) {
                            std::lock_guard<std::mutex> lk(res_mtx);
                            if (after_uncov < final_res.best_uncov) {
                                final_res.best_uncov = after_uncov;
                                final_res.best_A = st.A;
                                global_best_uncov.store(after_uncov, std::memory_order_relaxed);
                            }
                        }
                    }
                }

                uint64_t bump_interval = (thread_best <= 15) ? 250 : 1500;
                if (strat == 1 && ((step - last_improve_step) % bump_interval == bump_interval - 1)) {
                    for (uint32_t uu : st.uncov_list) {
                        if (st.weight[uu] < 10000) st.weight[uu] += 1;
                    }
                }
                if (strat == 2) {
                    sa_temp = std::max(0.05, sa_temp * 0.9999);
                }

                step++;
            }

            global_steps.fetch_add(step, std::memory_order_relaxed);
        });
    }

    for (auto& th : pool) th.join();
    auto t_end = std::chrono::steady_clock::now();
    final_res.elapsed_sec = std::chrono::duration<double>(t_end - t_start).count();
    final_res.total_steps = global_steps.load();
    return final_res;
}

int main(int argc, char** argv) {
    if (argc < 2) {
        std::cerr << "Usage: ca_hunter <extend|reduce|scratch> --t T --v V --k K [--n N] [--base FILE] "
                     "[--threads 10] [--secs 60] [--reduce-secs 60] [--freeze-steps 200000] [--seed 42] "
                     "[--auto-reduce] [--verbose] [--out DIR]\n";
        return 2;
    }
    std::string mode = argv[1];
    int t = 0, v = 0, k = 0, N = 0;
    std::string base_path, out_dir = ".";
    int threads = 10;
    double secs = 60.0;
    double reduce_secs = 60.0;
    uint64_t freeze_steps = 200000;
    uint64_t seed = 20261211;
    bool auto_reduce = false;
    bool verbose = false;

    for (int i = 2; i < argc; ++i) {
        std::string arg = argv[i];
        auto need = [&](const std::string& name) -> std::string {
            if (i + 1 >= argc) {
                std::cerr << "Missing value for " << name << "\n";
                std::exit(2);
            }
            return argv[++i];
        };
        if (arg == "--t") t = std::stoi(need(arg));
        else if (arg == "--v") v = std::stoi(need(arg));
        else if (arg == "--k") k = std::stoi(need(arg));
        else if (arg == "--n") N = std::stoi(need(arg));
        else if (arg == "--base") base_path = need(arg);
        else if (arg == "--threads") threads = std::stoi(need(arg));
        else if (arg == "--secs") secs = std::stod(need(arg));
        else if (arg == "--reduce-secs") reduce_secs = std::stod(need(arg));
        else if (arg == "--freeze-steps") freeze_steps = std::stoull(need(arg));
        else if (arg == "--seed") seed = std::stoull(need(arg));
        else if (arg == "--auto-reduce") auto_reduce = true;
        else if (arg == "--verbose") verbose = true;
        else if (arg == "--out") out_dir = need(arg);
        else {
            std::cerr << "Unknown arg: " << arg << "\n";
            return 2;
        }
    }

    if (t <= 0 || v <= 1 || k < t) {
        std::cerr << "Invalid parameters t=" << t << " v=" << v << " k=" << k << "\n";
        return 2;
    }
    fs::create_directories(out_dir);

    Problem prob;
    prob.init(t, v, k);
    std::cout << "Problem CA(?; t=" << t << ", k=" << k << ", v=" << v << "): M=" << prob.M
              << " subsets, total_tuples=" << prob.T_total << ", threads=" << threads << "\n";

    std::vector<uint8_t> cur_A;
    int cur_N = N;

    if (mode == "extend" || mode == "reduce") {
        int base_N = 0, base_k = 0;
        if (!load_array_file(base_path, v, cur_A, base_N, base_k)) {
            std::cerr << "Failed to load base array " << base_path << "\n";
            return 2;
        }
        std::cout << "Loaded base " << base_path << ": " << base_N << " x " << base_k << "\n";

        if (mode == "extend") {
            if (cur_N < base_N) {
                std::cerr << "Target N=" << cur_N << " < base_N=" << base_N << "\n";
                return 2;
            }
            auto res = run_parallel_search(prob, cur_N, 1, &cur_A, base_N, base_k,
                                           threads, secs, freeze_steps, seed, verbose);
            std::cout << "[extend N=" << cur_N << "] solved=" << res.solved
                      << " best_uncov=" << res.best_uncov
                      << " steps=" << res.total_steps
                      << " time=" << std::fixed << std::setprecision(2) << res.elapsed_sec << "s"
                      << " (" << std::setprecision(0) << (res.total_steps / std::max(0.001, res.elapsed_sec)) << " steps/s)\n";
            if (!res.solved) return 1;
            cur_A = std::move(res.best_A);
            std::string fn = out_dir + "/CA_" + std::to_string(cur_N) + "_" + std::to_string(t) + "_"
                           + std::to_string(k) + "_" + std::to_string(v) + ".txt";
            save_array_file(fn, cur_A, cur_N, k);
            std::cout << "Saved " << fn << "\n";
        } else {
            cur_N = base_N;
            auto_reduce = true;
            if (base_k != k) {
                std::cerr << "Reduce mode expects base_k == k\n";
                return 2;
            }
            uint64_t chk = independent_uncov_count(prob, cur_A, cur_N);
            if (chk != 0) {
                std::cerr << "Base array is not a CA (uncov=" << chk << ")\n";
                return 2;
            }
        }
    } else if (mode == "scratch") {
        auto res = run_parallel_search(prob, cur_N, 0, nullptr, 0, 0,
                                       threads, secs, 0, seed, verbose);
        std::cout << "[scratch N=" << cur_N << "] solved=" << res.solved
                  << " best_uncov=" << res.best_uncov
                  << " steps=" << res.total_steps
                  << " time=" << std::fixed << std::setprecision(2) << res.elapsed_sec << "s"
                  << " (" << std::setprecision(0) << (res.total_steps / std::max(0.001, res.elapsed_sec)) << " steps/s)\n";
        if (!res.solved) return 1;
        cur_A = std::move(res.best_A);
        std::string fn = out_dir + "/CA_" + std::to_string(cur_N) + "_" + std::to_string(t) + "_"
                       + std::to_string(k) + "_" + std::to_string(v) + ".txt";
        save_array_file(fn, cur_A, cur_N, k);
        std::cout << "Saved " << fn << "\n";
    } else {
        std::cerr << "Unknown mode: " << mode << "\n";
        return 2;
    }

    if (auto_reduce) {
        int round_idx = 0;
        while (cur_N > static_cast<int>(prob.vt)) {
            int next_N = cur_N - 1;
            auto res = run_parallel_search(prob, next_N, 2, &cur_A, cur_N, k,
                                           threads, reduce_secs, 0, seed + (++round_idx) * 100003ULL, verbose);
            std::cout << "[reduce N=" << cur_N << " -> " << next_N << "] solved=" << res.solved
                      << " best_uncov=" << res.best_uncov
                      << " steps=" << res.total_steps
                      << " time=" << std::fixed << std::setprecision(2) << res.elapsed_sec << "s\n";
            if (!res.solved) break;
            cur_N = next_N;
            cur_A = std::move(res.best_A);
            std::string fn = out_dir + "/CA_" + std::to_string(cur_N) + "_" + std::to_string(t) + "_"
                           + std::to_string(k) + "_" + std::to_string(v) + ".txt";
            save_array_file(fn, cur_A, cur_N, k);
            std::cout << "Saved " << fn << "\n";
        }
    }

    return 0;
}
