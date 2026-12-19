Construction: GPU-parallel simulated annealing with a 16-entry Nurmela-style tabu list over Z3-cyclic orbits of ternary rows (`v = 3`). Each base row `r` in `[0..126]` represents the 3-row orbit `{r, (r + 1) mod 3, (r + 2) mod 3}`, expanding 127 base rows to 381 rows (with base row 0 fixed to all zeros, giving the 3 constant rows `0^8`, `1^8`, `2^8`). Every 5-tuple is reduced to its canonical Z3 difference representative in `[0..80]`, cutting both row count and tuple space by 3x (`56 * 81 = 4,536` canonical tuples, resident in GPU shared memory). Each CUDA block runs an independent Markov chain: at every step it selects a uniformly random uncovered canonical 5-tuple, evaluates all single-cell base-row updates at Hamming distance 1 (with Hamming-2 fallback) in parallel across 128 threads, applies a tabu check, and accepts improving or Metropolis moves along a cyclic geometric cooling schedule.

Built from: nothing. The array was built from scratch from random ternary base rows with no starting array and no external covering array ingredients.

Program: Source code and the verified array are in https://github.com/mvanhorn/beat-alphaevolve at commit a25706c3d339212168cedfc4f2836e871648e850 (`ca_records_2026/cuda_ca_z3.cu`). Build and run on an NVIDIA L4 GPU (`sm_89`):

```sh
nvcc -O3 -arch=sm_89 ca_records_2026/cuda_ca_z3.cu -o cuda_ca_z3
./cuda_ca_z3 381 5 8 2500000 232 2.5 0.10 CA_381_5_8_3.txt 0.05 1 21866
```

Block 76 reached 0 uncovered canonical 5-tuples in 7.33 s. Expected canonical SHA-256: `7225cca269ff98caa80246f607db4999520d454a3ba8a24352020f6c6106d2c0`. Verify exhaustively with `ca_verify`:

```sh
cc -O3 -pthread -o ca_verify ca_verify.c
./ca_verify CA_381_5_8_3.txt 5 3
```

AI tools used: yes
