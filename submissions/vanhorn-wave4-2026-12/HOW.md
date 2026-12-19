# How these arrays were built

Author: Matt Van Horn
Affiliation: independent
AI tools used: yes (coding assistant helped run the GPU sweep, verify the arrays, and format this submission).

Construction: GPU missing-tuple guided simulated annealing column extension at fixed N (`programs/cuda_ca_ext2.cu`, compiled with `nvcc -O3 -arch=sm_75` on an NVIDIA T4 GPU). Each run warm-starts from a verified orthogonal-array base CA(N0; 2, k0, v) in `table/arrays/`, appends (N - N0) new rows and 1 new column, and anneals all cells (`u_free = k0`) across 256 independent per-block Markov chains with a missing-tuple list and incremental delta updates.

Built from:
- Table array `CA_81_2_10_9.txt` (Charles J. Colbourn, listed in Aaron Dwyer's CA_Database via `CAs::dwyerCA`, verified S5 orthogonal array) -> `CA_98_2_11_9.txt` (102 -> 98, -4 rows).
- Table array `CA_121_2_12_11.txt` (Christopher Smolen, CAs 0.24.4 `fuseBushtCA`, verified S7 orthogonal array) -> `CA_152_2_13_11.txt` (153 -> 152, -1 row).
No Torres-Jimenez array or withdrawn array was used as an ingredient or start.

Program:
`programs/cuda_ca_ext2.cu` in this submission folder:
```sh
nvcc -O3 -arch=sm_75 programs/cuda_ca_ext2.cu -o ca_ext2
./ca_ext2 table/arrays/CA_81_2_10_9.txt    98 11  9 10 490000 256 0.70 0.030 CA_98_2_11_9.txt   0.06 20261201
./ca_ext2 table/arrays/CA_121_2_12_11.txt 152 13 11 12 450000 256 0.70 0.030 CA_152_2_13_11.txt 0.06 20261201
```

Both arrays were checked exhaustively over every C(k, 2) column pair with `ca_verify` and `tools/check_submission.py`.
