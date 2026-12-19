# How these arrays were built

Construction: partial Chateauneuf-Kreher (Roux-type) doubling over the cyclic group Z_v. Exact, with no search.

Take a strength-3 array A with m columns over Z_v and choose d <= m of its columns to double. Each chosen column
gets one twin. Let B be a strength-2 array with d + 1 columns (d columns if d = m). The new array is

- every row of A, with each twin equal to its original column;
- for each shift s = 1, ..., v-1 and each row of B: chosen column i gets B_i, its twin gets B_i + s (mod v), and
  every column that is not doubled gets the shared value B_{d+1}.

A triple with three different original columns is covered by A. A triple made of a column, its twin and a third
column asks for symbols (x, y, z). If x = y it is covered by A. Otherwise the shift s = y - x and the strength-2
property of B on the pair (column i, column of the third original) cover it; all undoubled columns may share one
B column because a triple contains at most one twin pair. So

    CAN(3, m + d, v) <= CAN(3, m, v) + (v - 1) CAN(2, d + 1, v).

With d = m this is the Chateauneuf-Kreher doubling. It is the v-symbol form of the binary partial doubling in
submissions/smolen-2026-11-t3-partial-doubling-1333 (one shared helper column for all undoubled columns).

For v = 6 the helper B is the partitioned covering array product (Colbourn et al. 2006, Theorem 3.2) of
CA_42_2_8_6.txt and/or CA_46_2_9_6.txt (8 + 8 standardized columns): CA(78; 2, 64, 6), CA(82; 2, 72, 6),
CA(86; 2, 80, 6), truncated to d + 1 columns.

| v | k | N | base A (table file) | doubled d | helper B (table file) | N = N_A + (v-1) N_B |
|---|---|---|---|---|---|---|
| 2 | 265 | 47 | CA_37_3_140_2.txt | 125 | CA_10_2_126_2.txt | 37 + 10 |
| 6 | 167 | 1014 | CA_624_3_104_6.txt | 63 | product of CA_42_2_8_6 x CA_42_2_8_6 (78 rows) | 624 + 5*78 |
| 6 | 175 | 1034 | CA_624_3_104_6.txt | 71 | product of CA_42_2_8_6 x CA_46_2_9_6 (82 rows) | 624 + 5*82 |
| 6 | 183 | 1054 | CA_624_3_104_6.txt | 79 | product of CA_46_2_9_6 x CA_46_2_9_6 (86 rows) | 624 + 5*86 |
| 10 | 136 | 3559 | CA_2659_3_133_10.txt | 3 | CA_100_2_4_10.txt | 2659 + 9*100 |
| 12 | 189 | 5975 | CA_4391_3_183_12.txt.gz | 6 | CA_144_2_7_12.txt | 4391 + 11*144 |
| 12 | 195 | 6195 | CA_4391_3_183_12.txt.gz | 12 | CA_164_2_13_12.txt | 4391 + 11*164 |
| 12 | 196 | 6206 | CA_4391_3_183_12.txt.gz | 13 | CA_165_2_14_12.txt | 4391 + 11*165 |
| 12 | 197 | 6239 | CA_4391_3_183_12.txt.gz | 14 | CA_168_2_15_12.txt | 4391 + 11*168 |
| 12 | 198 | 6437 | CA_4391_3_183_12.txt.gz | 15 | CA_186_2_16_12.txt | 4391 + 11*186 |
| 18 | 26 | 12353 | CA_6845_3_20_18.txt | 6 | CA_324_2_7_18.txt | 6845 + 17*324 |
| 24 | 34 | 28871 | CA_15623_3_26_24.txt | 8 | CA_576_2_9_24.txt | 15623 + 23*576 |

The doubled columns are the first d columns of A, the helper uses the first d + 1 columns of B, and exact
duplicate rows are removed (none occur in these twelve arrays).

Built from: only arrays already in the table, listed above under table/arrays/ (their makers and methods are on
their table rows). No withdrawn array is used.

Program: programs/rebuild.py with programs/construct.py in this folder. Deterministic; it reproduced all twelve
files byte for byte from table/arrays at commit 35de174ce89b4c3ab5991b08f1dea1a899a9fa0d:

    python3 submissions/kimdohyeon-t3-partial-doubling-2026-12/programs/rebuild.py table/arrays OUT

Every array was checked exactly with ca_verify and, separately, with an independently written C verifier on all
column triples.

AI tools used: yes
