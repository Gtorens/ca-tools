# How these arrays were built

Construction: Focused one-cell tabu search reduces the row count of 14
covering arrays by post-optimization. It alternates deleting a row that
covers few unique interactions and repairing uncovered interactions.
For repair, it selects an uncovered interaction, considers one-cell
changes on rows that already match its other entries, and scores moves
by their net effect on coverage. Tabu tenure discourages immediate
reversals. Each worker keeps tuple counts and cached row projections
across row deletions, and workers exchange the best covering array
found. The approach builds on Nayeri, Colbourn and Konjevod (2013),
[Randomized post-optimization of covering arrays](https://doi.org/10.1016/j.ejc.2012.07.017),
and uses tabu repair in the tradition of Nurmela (2004).

The 483-row witness uses two affine covering perfect hash blocks over
GF(3), found with a focused tabu search on column sets that fail the
rank condition in both blocks.

Built from: The files below are in `table/arrays/` at ca-tools commit
[`d89d7bcc4672`](https://github.com/chrispbsmolen/ca-tools/tree/d89d7bcc46729e1b04be2a377ab5494c38dca798/table/arrays).
The 483-row witness was built from scratch with no starting array.

| Submitted array | Table starting array | Starting-array authors | Lab intermediate |
| --- | --- | --- | --- |
| `CA_216_3_11_5.txt` | `CA_218_3_11_5.txt` | Matt Van Horn ([#147](https://github.com/chrispbsmolen/ca-tools/pull/147)) | — |
| `CA_594_3_11_7.txt` | `CA_612_3_11_7.txt` | Matt Van Horn ([#147](https://github.com/chrispbsmolen/ca-tools/pull/147)) | — |
| `CA_1183_3_12_9.txt` | `CA_1185_3_12_9.txt` | Oleksii Kukuiev ([#122](https://github.com/chrispbsmolen/ca-tools/pull/122)) | — |
| `CA_1868_3_14_10.txt` | `CA_1872_3_14_10.txt` | Oleksii Kukuiev ([#122](https://github.com/chrispbsmolen/ca-tools/pull/122)) | — |
| `CA_904_3_17_8.txt` | `CA_915_3_17_8.txt` | Matt Van Horn ([#147](https://github.com/chrispbsmolen/ca-tools/pull/147)) | — |
| `CA_936_3_18_8.txt` | `CA_959_3_18_8.txt` | Matt Van Horn ([#120](https://github.com/chrispbsmolen/ca-tools/pull/120)) | — |
| `CA_597_3_19_6.txt` | `CA_606_3_19_6.txt` | Matt Van Horn ([#147](https://github.com/chrispbsmolen/ca-tools/pull/147)) | — |
| `CA_1615_4_6_6.txt` | `CA_1620_4_6_6.txt` | Ferruh Ozbudak and Vladimir N. Potapov ([#102](https://github.com/chrispbsmolen/ca-tools/pull/102)) | — |
| `CA_326_4_24_3.txt` | `CA_329_4_24_3.txt` | Anthony Flowers ([#149](https://github.com/chrispbsmolen/ca-tools/pull/149)) | — |
| `CA_331_4_25_3.txt` | `CA_336_4_25_3.txt` | Anthony Flowers ([#149](https://github.com/chrispbsmolen/ca-tools/pull/149)) | — |
| `CA_897_5_16_3.txt` | `CA_916_5_16_3.txt` | Anthony Flowers ([#149](https://github.com/chrispbsmolen/ca-tools/pull/149)) | `CA_899_5_16_3.txt` (Scott Swingle) |
| `CA_1019_5_18_3.txt` | `CA_1028_5_18_3.txt` | Anthony Flowers ([#149](https://github.com/chrispbsmolen/ca-tools/pull/149)) | — |
| `CA_2431_6_14_3.txt` | `CA_2443_6_14_3.txt` | Willy Nilsson ([#143](https://github.com/chrispbsmolen/ca-tools/pull/143)) | `CA_2433_6_14_3.txt` (Scott Swingle) |
| `CA_248_6_18_2.txt` | `CA_255_6_18_2.txt` | Christopher Smolen ([smolen-2026-12-t6-orbit-cover](https://github.com/chrispbsmolen/ca-tools/tree/d89d7bcc46729e1b04be2a377ab5494c38dca798/submissions/smolen-2026-12-t6-orbit-cover)) | — |

The 1,620-row starting array uses the construction in
[Covering arrays from surjections over finite abelian groups](https://github.com/chrispbsmolen/ca-tools/blob/d89d7bcc46729e1b04be2a377ab5494c38dca798/submissions/ozbudak-potapov-2026-11/HOW.md)
by Ferruh Ozbudak and Vladimir N. Potapov.

Program: The reducer is `ca_fast_reduce.c`, published at
https://gist.github.com/biobootloader/a93121682a016091fbd73eb0378d7238
(SHA-256 `1cabe025d0c30bdc9eb6b7004f62ce07dd6277f35a4041f4be7cdb788d63d182`). Download it, then from the pinned ca-tools checkout,
build the reducer and run it on the table starting file:

```sh
gcc -O3 -march=native -fopenmp -o ca_fast_reduce ca_fast_reduce.c -lm
nice -n 10 ./ca_fast_reduce table/arrays/START.txt T V 0 60 3 OUT START_N
```

Replace `START.txt` with the starting filename above and use its
strength, alphabet size and row count for `T`, `V` and `START_N`.
Zero selects the input row count. The program sets its own seeds:
the setup seed is `0x123456789abcdef1` and worker `i` uses
`0x9e3779b97f4a7c15 * (i + 1) + 0xd1b54a32d192ed03` modulo
2^64. Each new fully covering best is saved as `OUT_N<number>.txt`.
Keep the checkpoint at the submitted row count. For the two
second-stage reductions, use the intermediate checkpoint and give
that stage 240 seconds:

```sh
nice -n 10 ./ca_fast_reduce FIRST_OUT_N899.txt 5 3 0 240 3 SECOND_OUT 899
nice -n 10 ./ca_fast_reduce FIRST_OUT_N2433.txt 6 3 0 240 3 SECOND_OUT 2433
```

Sixty seconds is the first-stage replay budget. Work sharing and
stagnation resets depend on wall-clock timing, so replay can return
different arrays or require additional search time.

The 483-row witness can be regenerated exactly using the following
two blocks. Each block is a 5-by-12 matrix over GF(3), with columns in
the submitted order.

```text
1 1 1 1 1 1 1 1 1 1 1 1
2 2 2 0 1 1 1 1 0 2 2 2
0 1 1 0 0 1 0 0 0 2 2 1
2 0 2 0 1 2 2 2 0 2 0 1
0 2 2 0 2 1 2 0 2 0 2 0
```

```text
1 1 1 1 1 1 1 1 1 1 1 1
2 2 2 0 1 1 2 2 0 1 2 1
0 1 1 0 0 2 1 2 0 1 2 1
2 1 2 0 0 2 2 1 1 1 0 0
0 2 0 0 2 2 2 1 2 1 0 2
```

Emit the three constant rows in order 0, 1, 2. For each block, in the
order shown, visit integers `i = 3, ..., 242`. Form the coefficient
vector with entries `floor(i / 3^j) mod 3`, for `j = 0, ..., 4`.
Emit that vector times the block modulo 3 as a space-separated line.
This gives exactly 3 + 2(243 - 3) = 483 rows. The lab search that found
the blocks is in `labs/algo-lab/projects/covering_arrays/cphf_almost.c`.

AI tools used: yes
