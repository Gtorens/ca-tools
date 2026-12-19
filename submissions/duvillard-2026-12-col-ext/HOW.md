# How these arrays were built

Author: Christophe Duvillard
Affiliation: Independent researcher
AI tools used: yes (an AI coding agent wrote the C extension solver, screened candidate table rungs, ran the search, and checked the arrays).

Construction: Three-phase fixed-base column extension with tracked-subset simulated annealing (`programs/caext3.c`). Starting from a verified table array `CA(N0; t, k0, v)` whose base cells are held fixed, the solver appends `cnew` columns and tracks only the `t`-sets that touch at least one new column (so base coverage is preserved by invariant):
1. Phase A: simulated annealing on the new column entries within the `N0` base rows to minimize uncovered `t`-tuples.
2. Phase B: greedy row completion, seeding each new row from an uncovered tuple and refining it by coordinate ascent (best of 16 candidates) until full coverage is reached.
3. Phase C: descending-`N` post-optimization that deletes the added row with the fewest uniquely covered tuples and repairs the uncovered tuples via Nurmela-style single-cell simulated annealing. Several arrays also ran fixed-base descent restarts (`NFIX=N0 KFIX=k0`) or chained extensions from an earlier array in this submission.

Built from:
- `CA_232_3_84_4.txt` (Shokri & Moura 2025 q-plication array built by Bai XunDi, doi:10.5281/zenodo.23787055) -> `CA_245_3_86_4.txt`
- `CA_364_3_336_4.txt` (Shokri & Moura 2025 / Shokri 2026 Cor. 5.2.12 array built by T. N. Sitjar) -> `CA_367_3_338_4.txt` -> `CA_371_3_339_4.txt`, `CA_385_3_343_4.txt`, `CA_397_3_350_4.txt`
- `CA_485_3_155_5.txt` (Shokri & Moura 2025 q-plication array built by Bai XunDi, doi:10.5281/zenodo.23787055) -> `CA_511_3_156_5.txt`
- `CA_769_3_775_5.txt` (Shokri & Moura 2025 / Shokri 2026 Thm 5.2.11 array built by T. N. Sitjar) -> `CA_774_3_776_5.txt` -> `CA_799_3_777_5.txt`
- `CA_4414_4_20_6.txt` (Bai XunDi, doi:10.5281/zenodo.23787055) -> `CA_5091_4_21_6.txt`
- `CA_7195_4_39_6.txt` (T. N. Sitjar, doi:10.5281/zenodo.24141927) -> `CA_7688_4_40_6.txt` and (via intermediate `7693x40` checkpoint) `CA_8065_4_41_6.txt`
- `CA_21708_5_10_6.txt` (Ferruh Ozbudak & Vladimir N. Potapov, `ozbudak-potapov-2026-11`) -> `CA_24579_5_11_6.txt`, `CA_27063_5_12_6.txt`
- `CA_436_6_31_2.txt` (Christopher Smolen, `smolen-2026-11-d12sweep`) -> `CA_458_6_32_2.txt`
- `CA_3439_6_17_3.txt` (Christopher Smolen, `smolen-2026-11-cae-run-6`) -> `CA_3819_6_18_3.txt`

No Torres-Jimenez array or withdrawn array was used as an ingredient or start.

Program:
`programs/caext3.c` in this submission folder. Compile with:
```sh
gcc -O3 -march=native -DFALL=32 -o caext3 programs/caext3.c -lm
```
Extension invocations (wall-clock bounded; exact final `N` can vary slightly across machines):
```sh
./caext3 table/arrays/CA_232_3_84_4.txt    3 4  84  2   260 13 1200 f_t3v4k86_s13 0 4 0.3  40
./caext3 table/arrays/CA_364_3_336_4.txt   3 4 336  2   395  3 1200 m_t3v4k338    0 4 0.3  40
./caext3 CA_367_3_338_4.txt                3 4 338  1   394  1  600 y_t3v4k339    0 4 0.3  60
./caext3 CA_367_3_338_4.txt                3 4 338  5   396  5  600 y_t3v4k343    0 4 0.3  90
./caext3 CA_367_3_338_4.txt                3 4 338 12   399 12  600 y_t3v4k350    0 4 0.3 120
./caext3 table/arrays/CA_485_3_155_5.txt   3 5 155  1   570  1 1300 t3v5k156_s1   0 4 0.3  40
gunzip -c table/arrays/CA_769_3_775_5.txt.gz > CA_769_3_775_5.txt   # stored gzipped (over 1 MiB)
./caext3 CA_769_3_775_5.txt                3 5 775  1   830  1 1300 t3v5k776_s1   0 4 0.3  60
./caext3 CA_774_3_776_5.txt                3 5 776  1   804  1  660 x_t3v5k777    0 4 0.3 150
./caext3 table/arrays/CA_4414_4_20_6.txt   4 6  20  1  5600  6 1500 t4v6k21_s6    0 4 0.3  60
./caext3 table/arrays/CA_7195_4_39_6.txt   4 6  39  1  8441  1  420 s_t4v6k40     0 4 0.3  40
./caext3 base40_7693.txt                   4 6  40  1  8500  1 1300 g_t4v6k41_s1  0 4 0.3  60
./caext3 table/arrays/CA_21708_5_10_6.txt  5 6  10  1 25882  1  420 s_t5v6k11     0 4 0.3  40
./caext3 table/arrays/CA_21708_5_10_6.txt  5 6  10  2 28000  1 1500 e_t5v6k12     0 4 0.3  60
./caext3 table/arrays/CA_436_6_31_2.txt    6 2  31  1   482  1  420 b_t6v2k32     0 4 0.3  25
./caext3 table/arrays/CA_3439_6_17_3.txt   6 3  17  1  4080  1  420 s_t6v3k18     0 4 0.3  40
```
Fixed-base descent restarts (for `k=21`, `k=40`, `k=11`, `k=12`, `k=18`) ran:
```sh
NFIX=<N0> KFIX=<k0> ./caext3 <checkpoint> <t> <v> <k> 0 <N-1> <seed> <seconds> <outprefix> 0 4 0.3
```
All 15 arrays were checked exhaustively over every `C(k, t)` column subset with `ca_verify` and `tools/check_submission.py`.
