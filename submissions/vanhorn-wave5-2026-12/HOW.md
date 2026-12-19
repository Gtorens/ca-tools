# How these arrays were built

Author: Matt Van Horn
Affiliation: independent
AI tools used: yes (coding assistant helped run the GPU sweeps, verify the arrays, and format this submission).

Construction: GPU frozen-core missing-tuple guided simulated annealing column extension at fixed N (`programs/cuda_ca_ext2.cu` for t=2 and `programs/cuda_ca_ext3.cu` for t=3, compiled with `nvcc -O3 -arch=sm_89` on NVIDIA L4 and `-arch=sm_75` on NVIDIA T4). Each run warm-starts from a verified table array CA(N0; t, k0, v) in `table/arrays/`, appends (N - N0) rows and 1 column, freezes the first (k0 - u_free) columns on the first N0 rows, and runs 128 to 256 independent per-block Markov chains with a missing-tuple list and incremental delta updates.

Built from:
- Table array `CA_848_3_16_8.txt` (Abdullah Baig, Zenodo 10.5281/zenodo.24447195, verified S7) -> `CA_915_3_17_8.txt` (941 -> 915, -26 rows).
- Table array `CA_477_3_10_7.txt` (Oleksii Kukuiev, pr-122 from Aaron Dwyer's CA_479_3_10_7.txt, verified S7) -> `CA_612_3_11_7.txt` (637 -> 612, -25 rows).
- Table array `CA_564_3_18_6.txt` (Alexander LaVerdi, starting from Christopher Smolen's CA_591_3_18_6.txt, verified S7) -> `CA_606_3_19_6.txt` (614 -> 606, -8 rows).
- Table array `CA_185_3_10_5.txt` (Christopher Smolen, CK_NRB starter construction, verified S7) -> `CA_218_3_11_5.txt` (224 -> 218, -6 rows).
- Table array `CA_169_2_14_13.txt` (Christopher Smolen, fused Bush orthogonal array, verified S7) -> `CA_212_2_15_13.txt` (215 -> 212, -3 rows).
- Table array `CA_168_2_15_12.txt` (Christopher Smolen, projection of Bose orthogonal array, verified S7) -> `CA_186_2_16_12.txt` (188 -> 186, -2 rows).
- Table array `CA_228_2_171_10.txt` (Oleksii Kukuiev, extending Alexander LaVerdi's CA_225_2_170_10.txt, verified S7) -> `CA_234_2_172_10.txt` (236 -> 234, -2 rows).

No Torres-Jimenez array or withdrawn array was used as an ingredient or start.

Programs:
`programs/cuda_ca_ext2.cu` and `programs/cuda_ca_ext3.cu` in this submission folder:
```sh
nvcc -O3 -arch=sm_89 programs/cuda_ca_ext2.cu -o ca_ext2
nvcc -O3 -arch=sm_89 programs/cuda_ca_ext3.cu -o ca_ext3

./ca_ext3 table/arrays/CA_848_3_16_8.txt   915  17  8  5 1170000 128 1.2 0.020 CA_915_3_17_8.txt   0.08 25489
./ca_ext3 table/arrays/CA_477_3_10_7.txt   612  11  7 10 3000000 128 1.1 0.015 CA_612_3_11_7.txt   0.08 8172
./ca_ext3 table/arrays/CA_564_3_18_6.txt   606  19  6  6 2000000 128 1.1 0.015 CA_606_3_19_6.txt   0.08 2242
./ca_ext3 table/arrays/CA_185_3_10_5.txt   218  11  5 10 1950000 128 1.2 0.020 CA_218_3_11_5.txt   0.08 10468
./ca_ext2 table/arrays/CA_169_2_14_13.txt  212  15 13 14 2500000 256 1.0 0.010 CA_212_2_15_13.txt  0.08 4656
./ca_ext2 table/arrays/CA_168_2_15_12.txt  186  16 12 15 3500000 256 1.2 0.005 CA_186_2_16_12.txt  0.12 9414
./ca_ext2 table/arrays/CA_228_2_171_10.txt 234 172 10  8 1170000 128 1.0 0.020 CA_234_2_172_10.txt 0.08 9826
```

All 7 arrays were verified exhaustively over every C(k, t) column t-set with `ca_verify`, an independent zero-dependency Python verifier, and `tools/check_submission.py`.
