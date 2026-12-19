# How these arrays were built

Construction: partial field replication over GF(q), an extension of Colbourn, Martirosyan, Tran Van Trung and
Walker (2006), Theorem 3.4, in which the quadratic (conic) evaluation is replaced by evaluation of affine
functions at chosen points of the affine plane AG(2, q), with several replicated originals sharing one helper
column. The point sets ("palettes") were found by computer search; the arrays themselves follow exactly, with
no search.

Let A be a strength-3 array with m columns over GF(q) and B a strength-2 array with d columns. Each replicated
original i gets a helper column lambda_i of B and a set P_i of points (u, w) in GF(q)^2 with distinct first
coordinates u, one output column per point. Condition: for every three output columns with the same lambda of
which at least two come from one original, their points are not collinear (and no point is used twice on one
lambda). Unreplicated originals stay single.

| rows | output column of original i at point (u, w) | single column |
|---|---|---|
| each row of A | A_i | A_i |
| each row of B and s in GF(q)* | B_{lambda_i} + s u | 0 |
| each a, b in GF(q), c in GF(q)* | a + b u + c w | c |

So CAN(3, K, q) <= N_A + (q - 1) N_B + q^2 (q - 1), K the number of output columns.

Proof sketch. Three different originals: A. Two columns of one original with equal targets: A. Two columns of
one original with targets x != y at first coordinates u != u': s = (y - x)/(u' - u). If the third column has a
different lambda, the B block covers it (strength 2 of B). If the third is single with target 0, the B block;
with target z != 0, take c = z and solve the two linear equations for a, b. If all three share lambda (at least
two from one original), the points are not collinear, so a + b u + c w = target has a unique solution (a, b, c):
c != 0 is in the last block, c = 0 and b != 0 in the B block with s = b, b = c = 0 means equal targets (A).
With one original per lambda and P = {(u, u^2)} this is the CMTW Theorem 3.4 construction.

Palettes used (all coordinates are in the recipes; programs/algebra.py, palette_replication, checks the
condition before building). GF(8) and GF(9) arithmetic as in programs/construct.py (GF(8) modulus x^3 + x + 1,
GF(9) modulus x^2 + 1). Examples: in GF(8) three originals with five points each on one helper column add 12
columns; eight triangles plus two pairs add 18. The conic adds q - 1 columns for one original.

| file | q | base A (table) | helper B (table, first d columns) | d | K | N = N_A + (q-1) N_B + q^2 (q-1) |
|---|---|---|---|---|---|---|
| CA_1912_3_212_8.txt | 8 | CA_1016_3_66_8.txt | CA_64_2_9_8.txt | 9 | 212 | 1016 + 7*64 + 448 |
| CA_1919_3_226_8.txt | 8 | CA_1023_3_73_8.txt | CA_64_2_9_8.txt | 9 | 226 | 1023 + 7*64 + 448 |
| CA_2017_3_245_8.txt | 8 | CA_1023_3_73_8.txt | CA_78_2_11_8.txt | 11 | 245 | 1023 + 7*78 + 448 |
| CA_2753_3_271_9.txt | 9 | CA_1457_3_91_9.txt | CA_81_2_10_9.txt | 10 | 271 | 1457 + 8*81 + 648 |
| CA_2840_3_1039_8.txt (external.csv) | 8 | CA_1552_3_194_8.txt | CA_120_2_80_8.txt | 80 | 1039 | 1552 + 7*120 + 448 |
| CA_2847_3_1042_8.txt (external.csv) | 8 | CA_1552_3_194_8.txt | CA_121_2_81_8.txt | 81 | 1042 | 1552 + 7*121 + 448 |

The last two arrays are about 6 MB each; they are in a zip attached to a release of the submitter's fork and
named in external.csv, because the submitter can upload only through the browser.

Built from: only arrays in table/arrays, listed above (their makers and methods are on their table rows). No
withdrawn array is used.

Program: programs/rebuild.py with programs/construct.py and programs/algebra.py and the six recipes in recipes/.
Deterministic; it reproduced all six files byte for byte from table/arrays at commit
35de174ce89b4c3ab5991b08f1dea1a899a9fa0d:

    python3 submissions/kimdohyeon-t3-v8-v9-palettes-2026-12/programs/rebuild.py table/arrays OUT

Every array was checked exactly on all column triples with an independently written C verifier.

AI tools used: yes
