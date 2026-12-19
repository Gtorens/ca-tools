// cuda_ca_polish.cu
// Warm-Start Frozen-Core GPU Guided Missing-Tuple Tabu Solver for CA(N; t, k, v) (t in 3..6).
// Key upgrades over cuda_ca_ext_t.cu:
//  1. Warm-start: preserves all cells in [0..min(N,N0)-1][0..min(k,k0)-1] from base_file!
//     (Allows peeling 1..5 rows off an exact CA and polishing M=10->0 in seconds!)
//  2. Always saves the true best_arr on every improvement (writes out_file on M==0, or out_file.near on M>0).
//  3. Adaptive p_walk cooling near M=0 for fast final convergence.

#include <cuda_runtime.h>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <cmath>
#include <vector>
#include <string>
#include <algorithm>

#define CUDA_CHECK(call) do { \
    cudaError_t _e = (call); \
    if (_e != cudaSuccess) { \
        fprintf(stderr, "CUDA error at %s:%d: %s\n", __FILE__, __LINE__, cudaGetErrorString(_e)); \
        return 2; \
    } \
} while (0)

#define THREADS 128
#define TABU_LEN 32
#define BUF_CAP 2048
#define MAX_T 6

struct ExtMeta {
    int N, N0, N_f;  // N_f = frozen rows on frozen cols [0..k_f-1]
    int k, k0, k_f;
    int t, v, vt;
    int num_tup;
    int ntup;
    int pow_v[MAX_T];
};

__device__ __forceinline__ uint64_t xorshift64(uint64_t &s) {
    s ^= s << 13;
    s ^= s >> 7;
    s ^= s << 17;
    return s;
}

__global__ void ca_polish_kernel(
    ExtMeta meta,
    const uint8_t* __restrict__ d_init,        // [N0 * k0]
    const int16_t* __restrict__ d_tcols,       // [num_tup * MAX_T]
    const int32_t* __restrict__ d_col_off,     // [k + 1]
    const int32_t* __restrict__ d_col_tidx,    // [total_adj]
    const uint8_t* __restrict__ d_col_tpos,    // [total_adj]
    uint8_t* __restrict__ d_arr_all,           // [gridDim.x * N * k]
    uint16_t* __restrict__ d_cnt_all,          // [gridDim.x * ntup]
    int32_t* __restrict__ d_miss_all,          // [gridDim.x * ntup]
    int32_t* __restrict__ d_misspos_all,       // [gridDim.x * ntup]
    int32_t* __restrict__ d_best_M,            // [gridDim.x]
    uint8_t* __restrict__ d_best_arr,          // [gridDim.x * N * k]
    int* __restrict__ d_found_flag,
    int max_steps,
    float p_walk,
    uint64_t base_seed
) {
    const int bid = blockIdx.x;
    const int tid = threadIdx.x;
    const int N = meta.N, N0 = meta.N0, N_f = meta.N_f;
    const int k = meta.k, k0 = meta.k0, k_f = meta.k_f;
    const int t = meta.t, v = meta.v, vt = meta.vt;
    const int num_tup = meta.num_tup, ntup = meta.ntup;

    uint8_t* g_arr = d_arr_all + (size_t)bid * N * k;
    uint16_t* g_cnt = d_cnt_all + (size_t)bid * ntup;
    int32_t* g_miss = d_miss_all + (size_t)bid * ntup;
    int32_t* g_misspos = d_misspos_all + (size_t)bid * ntup;

    __shared__ int s_M, s_best_M, s_step_done, s_improved;
    __shared__ uint64_t s_rng;
    __shared__ int s_pick_r, s_pick_c, s_pick_val, s_pick_old;
    __shared__ int s_tabu_r[TABU_LEN], s_tabu_c[TABU_LEN], s_tabu_head;
    __shared__ int s_tc[MAX_T], s_tv[MAX_T];
    __shared__ int s_cand_r[BUF_CAP], s_cand_c[BUF_CAP], s_cand_val[BUF_CAP], s_cand_cnt;
    __shared__ int s_best_delta[THREADS], s_best_idx[THREADS];
    __shared__ int s_pow_v[MAX_T];

    if (tid < MAX_T) s_pow_v[tid] = meta.pow_v[tid];
    if (tid == 0) {
        s_rng = base_seed ^ ((uint64_t)(bid + 1) * 0x9E3779B97F4A7C15ULL);
        xorshift64(s_rng);
        s_tabu_head = 0;
        for (int i = 0; i < TABU_LEN; i++) { s_tabu_r[i] = -1; s_tabu_c[i] = -1; }
        s_step_done = 0;
        s_improved = 0;
    }
    __syncthreads();

    uint64_t trng = base_seed ^ ((uint64_t)(bid * THREADS + tid + 1) * 0xBF58476D1CE4E5B9ULL);
    xorshift64(trng);
    for (int idx = tid; idx < N * k; idx += THREADS) {
        int r = idx / k;
        int c = idx % k;
        if (r < N0 && c < k0) {
            g_arr[idx] = d_init[r * k0 + c];
        } else {
            g_arr[idx] = (uint8_t)(xorshift64(trng) % (uint64_t)v);
        }
    }
    for (int idx = tid; idx < ntup; idx += THREADS) {
        g_cnt[idx] = 0;
        g_misspos[idx] = -1;
    }
    __syncthreads();

    // Count all tracked t-tuples
    for (int ti = tid; ti < num_tup; ti += THREADS) {
        int cols[MAX_T];
        for (int p = 0; p < t; p++) cols[p] = d_tcols[ti * MAX_T + p];
        int base = ti * vt;
        for (int r = 0; r < N; r++) {
            int code = 0;
            for (int p = 0; p < t; p++) code = code * v + (int)g_arr[r * k + cols[p]];
            g_cnt[base + code]++;
        }
    }
    __syncthreads();

    if (tid == 0) {
        int m = 0;
        for (int idx = 0; idx < ntup; idx++) {
            if (g_cnt[idx] == 0) { g_miss[m] = idx; g_misspos[idx] = m; m++; }
        }
        s_M = m;
        s_best_M = m;
        d_best_M[bid] = m;
        if (m == 0) atomicExch(d_found_flag, 1);
    }
    __syncthreads();

    for (int idx = tid; idx < N * k; idx += THREADS) {
        d_best_arr[(size_t)bid * N * k + idx] = g_arr[idx];
    }
    __syncthreads();

    for (int step = 0; step < max_steps; step++) {
        if (tid == 0) {
            if (s_M == 0 || ((step & 63) == 0 && *d_found_flag != 0)) s_step_done = 1;
            s_improved = 0;
        }
        __syncthreads();
        if (s_step_done) break;

        if (tid == 0) {
            int mi = (int)(xorshift64(s_rng) % (uint64_t)s_M);
            int enc = g_miss[mi];
            int ti = enc / vt;
            int rem = enc % vt;
            for (int p = t - 1; p >= 0; p--) {
                s_tv[p] = rem % v;
                rem /= v;
                s_tc[p] = d_tcols[ti * MAX_T + p];
            }
            s_cand_cnt = 0;
        }
        __syncthreads();

        for (int r = tid; r < N; r += THREADS) {
            int diff_pos = -1, diffs = 0;
            for (int p = 0; p < t; p++) {
                int c = s_tc[p];
                if ((int)g_arr[r * k + c] != s_tv[p]) {
                    diff_pos = p; diffs++;
                    if (diffs > 1) break;
                }
            }
            if (diffs == 1) {
                int c = s_tc[diff_pos];
                if (r >= N_f || c >= k_f) {
                    int pos = atomicAdd(&s_cand_cnt, 1);
                    if (pos < BUF_CAP) { s_cand_r[pos] = r; s_cand_c[pos] = c; s_cand_val[pos] = s_tv[diff_pos]; }
                }
            }
        }
        __syncthreads();
        if (tid == 0 && s_cand_cnt > BUF_CAP) s_cand_cnt = BUF_CAP;
        __syncthreads();

        if (s_cand_cnt == 0) {
            for (int r = tid; r < N; r += THREADS) {
                int diffs = 0, mpos = -1;
                for (int p = 0; p < t; p++) {
                    int c = s_tc[p];
                    if ((int)g_arr[r * k + c] != s_tv[p]) {
                        diffs++;
                        if (r >= N_f || c >= k_f) mpos = p;
                    }
                }
                if (diffs == 2 && mpos >= 0) {
                    int pos = atomicAdd(&s_cand_cnt, 1);
                    if (pos < BUF_CAP) { s_cand_r[pos] = r; s_cand_c[pos] = s_tc[mpos]; s_cand_val[pos] = s_tv[mpos]; }
                }
            }
            __syncthreads();
            if (tid == 0 && s_cand_cnt > BUF_CAP) s_cand_cnt = BUF_CAP;
            __syncthreads();
        }
        if (s_cand_cnt == 0) {
            if (tid == 0) {
                int r = (N > N_f) ? (N_f + (int)(xorshift64(s_rng) % (uint64_t)(N - N_f)))
                                  : (int)(xorshift64(s_rng) % (uint64_t)N);
                int p = (r >= N_f) ? (int)(xorshift64(s_rng) % (uint64_t)t) : (t - 1);
                int c = s_tc[p];
                if (r < N_f && c < k_f) {
                    for (int q = 0; q < t; q++) if (s_tc[q] >= k_f) { c = s_tc[q]; p = q; break; }
                }
                int nv = s_tv[p];
                if (nv == (int)g_arr[r * k + c]) nv = (nv + 1) % v;
                s_cand_r[0] = r; s_cand_c[0] = c; s_cand_val[0] = nv; s_cand_cnt = 1;
            }
            __syncthreads();
        }

        const int ncand = s_cand_cnt;
        const int stride = (ncand > 256) ? ((ncand + 255) / 256) : 1;
        int local_best_d = 1000000000, local_best_i = -1, local_ties = 0;

        for (int ci = tid * stride; ci < ncand; ci += THREADS * stride) {
            int r = s_cand_r[ci], c = s_cand_c[ci], nv = s_cand_val[ci];
            int ov = (int)g_arr[r * k + c];
            if (nv == ov) continue;
            bool is_tabu = false;
            for (int tb = 0; tb < TABU_LEN; tb++) {
                if (s_tabu_r[tb] == r && s_tabu_c[tb] == c) { is_tabu = true; break; }
            }
            int delta = 0;
            const int off0 = d_col_off[c], off1 = d_col_off[c + 1];
            const uint8_t* rowp = g_arr + r * k;
            for (int a = off0; a < off1; a++) {
                int ti = d_col_tidx[a], pos = (int)d_col_tpos[a];
                int code_old = 0;
                const int16_t* tcp = d_tcols + ti * MAX_T;
                for (int p = 0; p < t; p++) code_old = code_old * v + (int)rowp[tcp[p]];
                int code_new = code_old + (nv - ov) * s_pow_v[pos];
                int base = ti * vt;
                if (g_cnt[base + code_old] == 1) delta++;
                if (g_cnt[base + code_new] == 0) delta--;
            }
            if (is_tabu && (s_M + delta) >= s_best_M) delta += 100000;
            if (delta < local_best_d) {
                local_best_d = delta; local_best_i = ci; local_ties = 1;
            } else if (delta == local_best_d) {
                local_ties++;
                if ((xorshift64(trng) % (uint64_t)local_ties) == 0) local_best_i = ci;
            }
        }
        s_best_delta[tid] = local_best_d;
        s_best_idx[tid] = local_best_i;
        __syncthreads();

        if (tid == 0) {
            int best_d = 1000000000, best_i = -1, ties = 0;
            for (int i = 0; i < THREADS; i++) {
                if (s_best_idx[i] < 0) continue;
                int d = s_best_delta[i];
                if (d < best_d) { best_d = d; best_i = s_best_idx[i]; ties = 1; }
                else if (d == best_d) {
                    ties++;
                    if ((xorshift64(s_rng) % (uint64_t)ties) == 0) best_i = s_best_idx[i];
                }
            }
            float eff_pw = (s_M < 50) ? (p_walk * 0.08f) : ((s_M < 300) ? (p_walk * 0.30f) : p_walk);
            float u_rand = (float)(xorshift64(s_rng) & 0xFFFFFFULL) / (float)0x1000000ULL;
            if (best_i < 0 || (best_d > 0 && u_rand < eff_pw)) {
                best_i = (int)(xorshift64(s_rng) % (uint64_t)ncand);
            }
            s_pick_r = s_cand_r[best_i];
            s_pick_c = s_cand_c[best_i];
            s_pick_val = s_cand_val[best_i];
            s_pick_old = (int)g_arr[s_pick_r * k + s_pick_c];
            s_tabu_r[s_tabu_head] = s_pick_r;
            s_tabu_c[s_tabu_head] = s_pick_c;
            s_tabu_head = (s_tabu_head + 1) % TABU_LEN;
        }
        __syncthreads();

        if (s_pick_val != s_pick_old) {
            const int r = s_pick_r, c = s_pick_c, ov = s_pick_old, nv = s_pick_val;
            const int off0 = d_col_off[c], off1 = d_col_off[c + 1];
            if (tid == 0) s_cand_cnt = 0;
            __syncthreads();

            const uint8_t* rowp = g_arr + r * k;
            for (int a = off0 + tid; a < off1; a += THREADS) {
                int ti = d_col_tidx[a], pos = (int)d_col_tpos[a];
                int code_old = 0;
                const int16_t* tcp = d_tcols + ti * MAX_T;
                for (int p = 0; p < t; p++) code_old = code_old * v + (int)rowp[tcp[p]];
                int code_new = code_old + (nv - ov) * s_pow_v[pos];
                int base = ti * vt;
                uint16_t old_c = g_cnt[base + code_old] - 1;
                g_cnt[base + code_old] = old_c;
                if (old_c == 0) {
                    int p0 = atomicAdd(&s_cand_cnt, 1);
                    if (p0 < BUF_CAP) { s_cand_r[p0] = base + code_old; s_cand_c[p0] = 1; }
                }
                uint16_t new_c = g_cnt[base + code_new];
                g_cnt[base + code_new] = new_c + 1;
                if (new_c == 0) {
                    int p1 = atomicAdd(&s_cand_cnt, 1);
                    if (p1 < BUF_CAP) { s_cand_r[p1] = base + code_new; s_cand_c[p1] = 0; }
                }
            }
            __syncthreads();

            if (tid == 0) {
                g_arr[r * k + c] = (uint8_t)nv;
                int nchg = s_cand_cnt;
                if (nchg <= BUF_CAP) {
                    for (int i = 0; i < nchg; i++) {
                        int idx = s_cand_r[i];
                        if (s_cand_c[i] == 1) {
                            if (g_misspos[idx] < 0) {
                                int m = s_M; g_miss[m] = idx; g_misspos[idx] = m; s_M = m + 1;
                            }
                        } else {
                            int mp = g_misspos[idx];
                            if (mp >= 0) {
                                int last_m = s_M - 1, last_idx = g_miss[last_m];
                                g_miss[mp] = last_idx; g_misspos[last_idx] = mp;
                                g_misspos[idx] = -1; s_M = last_m;
                            }
                        }
                    }
                } else {
                    int m = 0;
                    for (int idx = 0; idx < ntup; idx++) {
                        if (g_cnt[idx] == 0) { g_miss[m] = idx; g_misspos[idx] = m; m++; }
                        else g_misspos[idx] = -1;
                    }
                    s_M = m;
                }
                if (s_M < s_best_M) {
                    s_best_M = s_M;
                    d_best_M[bid] = s_best_M;
                    s_improved = 1;
                    if (s_M == 0) atomicExch(d_found_flag, 1);
                }
            }
            __syncthreads();

            if (s_improved) {
                for (int idx = tid; idx < N * k; idx += THREADS) {
                    d_best_arr[(size_t)bid * N * k + idx] = g_arr[idx];
                }
                __syncthreads();
            }
        }
        if (s_M == 0) break;
    }
}

static void gen_tuples_rec(int start, int k, int t, int k_f, std::vector<int>& cur, std::vector<std::vector<int>>& out) {
    if ((int)cur.size() == t) {
        bool touches_free = false;
        for (int c : cur) if (c >= k_f) { touches_free = true; break; }
        if (touches_free) out.push_back(cur);
        return;
    }
    for (int c = start; c <= k - (t - (int)cur.size()); c++) {
        cur.push_back(c);
        gen_tuples_rec(c + 1, k, t, k_f, cur, out);
        cur.pop_back();
    }
}

int main(int argc, char** argv) {
    if (argc < 11) {
        fprintf(stderr, "Usage: %s base_file N N_f t k v k_f max_steps blocks p_walk out_file [seed=42]\n", argv[0]);
        return 1;
    }
    const char* base_file = argv[1];
    int N = atoi(argv[2]);
    int N_f = atoi(argv[3]);
    int t = atoi(argv[4]);
    int k = atoi(argv[5]);
    int v = atoi(argv[6]);
    int k_f = atoi(argv[7]);
    int max_steps = atoi(argv[8]);
    int blocks = atoi(argv[9]);
    float p_walk = (float)atof(argv[10]);
    const char* out_file = argv[11];
    uint64_t seed = (argc >= 13) ? (uint64_t)strtoull(argv[12], nullptr, 10) : 42ULL;

    FILE* fp = fopen(base_file, "r");
    if (!fp) { fprintf(stderr, "Cannot open %s\n", base_file); return 1; }
    std::vector<std::vector<uint8_t>> rows;
    char line[4096];
    while (fgets(line, sizeof(line), fp)) {
        std::vector<uint8_t> row;
        char* p = line;
        while (*p) {
            while (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n') p++;
            if (!*p) break;
            char* endp = nullptr;
            long val = strtol(p, &endp, 10);
            if (endp == p) break;
            row.push_back((uint8_t)val);
            p = endp;
        }
        if (!row.empty()) rows.push_back(row);
    }
    fclose(fp);
    int N0 = (int)rows.size();
    int k0 = N0 > 0 ? (int)rows[0].size() : 0;
    if (N0 == 0 || k0 == 0 || N < N_f || k < k0 || k_f > k0 || k_f < 0) return 1;
    std::vector<uint8_t> h_init((size_t)N0 * k0);
    for (int r = 0; r < N0; r++) for (int c = 0; c < k0; c++) h_init[(size_t)r * k0 + c] = rows[r][c];

    int vt = 1; for (int i = 0; i < t; i++) vt *= v;
    std::vector<int> cur; std::vector<std::vector<int>> tups;
    gen_tuples_rec(0, k, t, k_f, cur, tups);
    int num_tup = (int)tups.size(), ntup = num_tup * vt;

    std::vector<int16_t> h_tcols((size_t)num_tup * MAX_T, 0);
    std::vector<std::vector<std::pair<int, uint8_t>>> col_adj(k);
    for (int ti = 0; ti < num_tup; ti++) {
        for (int p = 0; p < t; p++) {
            int c = tups[ti][p];
            h_tcols[(size_t)ti * MAX_T + p] = (int16_t)c;
            col_adj[c].push_back({ti, (uint8_t)p});
        }
    }
    std::vector<int32_t> h_col_off(k + 1, 0), h_col_tidx;
    std::vector<uint8_t> h_col_tpos;
    for (int c = 0; c < k; c++) {
        h_col_off[c] = (int32_t)h_col_tidx.size();
        for (auto& pr : col_adj[c]) { h_col_tidx.push_back(pr.first); h_col_tpos.push_back(pr.second); }
    }
    h_col_off[k] = (int32_t)h_col_tidx.size();

    ExtMeta meta{};
    meta.N = N; meta.N0 = N0; meta.N_f = N_f; meta.k = k; meta.k0 = k0; meta.k_f = k_f;
    meta.t = t; meta.v = v; meta.vt = vt; meta.num_tup = num_tup; meta.ntup = ntup;
    int pw = 1; for (int p = t - 1; p >= 0; p--) { meta.pow_v[p] = pw; pw *= v; }

    size_t per_block = (size_t)N * k * 2 + (size_t)ntup * 10;
    size_t free_b = 0, total_b = 0;
    CUDA_CHECK(cudaMemGetInfo(&free_b, &total_b));
    size_t max_blk = (free_b * 80 / 100) / per_block;
    if ((size_t)blocks > max_blk && max_blk >= 1) blocks = (int)max_blk;

    uint8_t *d_init = nullptr, *d_arr = nullptr, *d_best = nullptr, *d_tpos = nullptr;
    int16_t *d_tcols = nullptr;
    int32_t *d_coff = nullptr, *d_tidx = nullptr, *d_miss = nullptr, *d_mpos = nullptr, *d_bM = nullptr;
    uint16_t *d_cnt = nullptr;
    int *d_flag = nullptr;

    CUDA_CHECK(cudaMalloc(&d_init, h_init.size()));
    CUDA_CHECK(cudaMalloc(&d_tcols, h_tcols.size() * sizeof(int16_t)));
    CUDA_CHECK(cudaMalloc(&d_coff, h_col_off.size() * sizeof(int32_t)));
    CUDA_CHECK(cudaMalloc(&d_tidx, h_col_tidx.size() * sizeof(int32_t)));
    CUDA_CHECK(cudaMalloc(&d_tpos, h_col_tpos.size()));
    CUDA_CHECK(cudaMalloc(&d_arr, (size_t)blocks * N * k));
    CUDA_CHECK(cudaMalloc(&d_best, (size_t)blocks * N * k));
    CUDA_CHECK(cudaMalloc(&d_cnt, (size_t)blocks * ntup * sizeof(uint16_t)));
    CUDA_CHECK(cudaMalloc(&d_miss, (size_t)blocks * ntup * sizeof(int32_t)));
    CUDA_CHECK(cudaMalloc(&d_mpos, (size_t)blocks * ntup * sizeof(int32_t)));
    CUDA_CHECK(cudaMalloc(&d_bM, (size_t)blocks * sizeof(int32_t)));
    CUDA_CHECK(cudaMalloc(&d_flag, sizeof(int)));

    CUDA_CHECK(cudaMemcpy(d_init, h_init.data(), h_init.size(), cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(d_tcols, h_tcols.data(), h_tcols.size() * sizeof(int16_t), cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(d_coff, h_col_off.data(), h_col_off.size() * sizeof(int32_t), cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(d_tidx, h_col_tidx.data(), h_col_tidx.size() * sizeof(int32_t), cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(d_tpos, h_col_tpos.data(), h_col_tpos.size(), cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemset(d_flag, 0, sizeof(int)));

    ca_polish_kernel<<<blocks, THREADS>>>(
        meta, d_init, d_tcols, d_coff, d_tidx, d_tpos,
        d_arr, d_cnt, d_miss, d_mpos, d_bM, d_best, d_flag,
        max_steps, p_walk, seed
    );
    CUDA_CHECK(cudaGetLastError());
    CUDA_CHECK(cudaDeviceSynchronize());

    std::vector<int32_t> h_bM(blocks);
    int h_flag = 0;
    CUDA_CHECK(cudaMemcpy(h_bM.data(), d_bM, (size_t)blocks * sizeof(int32_t), cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(&h_flag, d_flag, sizeof(int), cudaMemcpyDeviceToHost));

    int best_bid = 0;
    for (int b = 1; b < blocks; b++) if (h_bM[b] < h_bM[best_bid]) best_bid = b;
    printf("POLISH_RESULT: N=%d best_M=%d (block %d/%d) found=%d\n", N, h_bM[best_bid], best_bid, blocks, h_flag);
    fflush(stdout);

    std::vector<uint8_t> sol((size_t)N * k);
    CUDA_CHECK(cudaMemcpy(sol.data(), d_best + (size_t)best_bid * N * k, (size_t)N * k, cudaMemcpyDeviceToHost));

    std::string target_path = (h_bM[best_bid] == 0) ? std::string(out_file) : (std::string(out_file) + ".near");
    FILE* fo = fopen(target_path.c_str(), "w");
    if (fo) {
        for (int r = 0; r < N; r++)
            for (int c = 0; c < k; c++)
                fprintf(fo, "%u%c", (unsigned)sol[(size_t)r * k + c], (c + 1 == k) ? '\n' : ' ');
        fclose(fo);
        printf("SAVED: %s (M=%d)\n", target_path.c_str(), h_bM[best_bid]);
    }
    return 0;
}
