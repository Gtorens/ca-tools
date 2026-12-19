# How these arrays were built

Author: Matt Van Horn
Affiliation: independent
AI tools used: yes (coding assistant helped write the CUDA polish kernel, run the GPU row-peeling sweeps, verify the arrays, and format this submission).

Construction: Two-stage GPU missing-tuple guided tabu/simulated-annealing solver (`programs/cuda_ca_polish.cu`, compiled with `nvcc -O3 -std=c++17 -arch=sm_75` on NVIDIA T4):
1. For column-extension targets (`CA_1365_3_74_8.txt`, `CA_845_3_58_7.txt`, `CA_559_3_11_7.txt`, `CA_686_5_13_3.txt`): warm-start from a verified table array `CA(N0; t, k-1, v)` in `table/arrays/`, append one column and extra rows, greedily close remaining missing tuples, peel rows while keeping the base core frozen (`N_f = N0, k_f = k-1`), and then run a second full-unfreeze stage (`N_f = 0, k_f = 0`) deleting the row with minimum uniquely covered t-tuples at each step and repairing all missing tuples to `M = 0`.
2. For direct row-reduction targets (`CA_1655_3_13_10.txt`, `CA_1859_3_13_11.txt`, `CA_810_3_11_8.txt`): warm-start directly from the current verified table array in `table/arrays/` with `N_f = 0, k_f = 0`, iteratively delete the minimum-unique-loss row, and repair all missing t-tuples to `M = 0` via `cuda_ca_polish`.

Built from:
- Table array `table/arrays/CA_1727_3_13_10.txt` (Justus Jeserigk, `jeserigk-ckrs-coset-2026-11`, verified S7) -> `CA_1655_3_13_10.txt` (1727 -> 1655, -72 rows).
- Table array `table/arrays/CA_1023_3_73_8.txt` (Christopher Smolen, `smolen-2026-11-cae-run-1`, Raaphorst-Moura-Stevens, verified S7) -> `CA_1365_3_74_8.txt` (1406 -> 1365, -41 rows).
- Table array `table/arrays/CA_685_3_57_7.txt` (Christopher Smolen, `smolen-2026-11-cae-run-1`, Raaphorst-Moura-Stevens, verified S7) -> `CA_845_3_58_7.txt` (884 -> 845, -39 rows).
- Table array `table/arrays/CA_477_3_10_7.txt` (Oleksii Kukuiev, `kukuiev-2026-11-wave3`, verified S7) -> `CA_559_3_11_7.txt` (594 -> 559, -35 rows).
- Table array `table/arrays/CA_1870_3_13_11.txt` (Justus Jeserigk, `jeserigk-phase8-pkg3-2026-11`, verified S7) -> `CA_1859_3_13_11.txt` (1870 -> 1859, -11 rows).
- Table array `table/arrays/CA_812_3_11_8.txt` (Bai XunDi, `bai-xundi-2026-10-part1`, Zenodo 10.5281/zenodo.23787055, verified S7) -> `CA_810_3_11_8.txt` (812 -> 810, -2 rows).
- Table array `table/arrays/CA_483_5_12_3.txt` (Scott Swingle, `swingle-ca-reductions-2026-12`, affine GF(3) blocks, verified S7) -> `CA_686_5_13_3.txt` (687 -> 686, -1 row).

No Torres-Jimenez array or withdrawn array was used as an ingredient or start.

Program:
`programs/cuda_ca_polish.cu` in this submission folder:
```sh
nvcc -O3 -std=c++17 -arch=sm_75 programs/cuda_ca_polish.cu -o cuda_ca_polish
# Usage: ./cuda_ca_polish <in_ca.txt> <N> <N_f> <t> <k> <v> <k_f> <steps> <blocks> <p_walk> <out_sol.txt> <seed>
```

All 7 arrays were verified exhaustively over every C(k, t) column t-set with `ca_verify`, an independent zero-dependency Python verifier, and `tools/check_submission.py`.
