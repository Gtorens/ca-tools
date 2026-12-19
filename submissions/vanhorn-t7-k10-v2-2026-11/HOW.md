Construction: GPU-parallel simulated annealing with a 16-entry Nurmela-style tabu list targeting uncovered 7-tuples. Each CUDA block runs an independent Markov chain over the 220 x 10 binary array (with rows 0 and 1 fixed to the all-0 and all-1 constant rows on even blocks). At each step a block picks a uniformly random uncovered 7-tuple, evaluates all single-cell flips at Hamming distance 1 from that tuple in parallel across 128 threads, applies a tabu penalty when revisiting a recently flipped cell, and accepts improving or Metropolis moves along a 4-cycle geometric cooling schedule.

Built from: nothing. The array was built from scratch from random binary rows with no starting array and no external covering array ingredients.

Program: Source code and the verified array are in https://github.com/mvanhorn/beat-alphaevolve at commit 30ffaf1de1c683af6b2d94a7d5be9b8fbd00d0b8 (`ca_records_2026/cuda_ca_sa_v2.cu`). Build and run on an NVIDIA L4 GPU (`sm_89`):

```sh
nvcc -O3 -arch=sm_89 ca_records_2026/cuda_ca_sa_v2.cu -o cuda_ca_sa_v2
./cuda_ca_sa_v2 220 7 10 2 500000 232 1.0 0.04 CA_220_7_10_2.txt 0.10 2 4320 -
```

Block 44 reached 0 uncovered 7-tuples in 19.55 s. Expected canonical SHA-256: `937fa664b7a8439a5279238be1df230caa984ad768db56eca2d8b268efa3bbb7`. Verify exhaustively with `ca_verify`:

```sh
cc -O3 -pthread -o ca_verify ca_verify.c
./ca_verify CA_220_7_10_2.txt 7 2
```

AI tools used: yes
