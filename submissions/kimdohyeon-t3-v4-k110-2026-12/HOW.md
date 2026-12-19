# How these arrays were built

Construction: partial field replication over GF(q), an extension of Colbourn, Martirosyan, Tran Van Trung and
Walker (2006), Theorem 3.4, in which the quadratic (conic) evaluation is replaced by evaluation of affine
functions at chosen points of the affine plane AG(2, q). Exact, with no search.

Let A be a strength-3 array with m columns over GF(q) and B a strength-2 array with d columns. Each replicated
original i gets a helper column lambda_i of B and a set P_i of points (u, w) in GF(q)^2 with distinct first
coordinates u, one output column per point. Condition: for every three output columns with the same lambda of
which at least two come from one original, their points are not collinear. Unreplicated originals stay single.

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
The conic P = {(u, u^2)} gives the CMTW Theorem 3.4 rows.

Triangles (q even, q >= 4, r not in {0, 1}): for z in GF(q)*, T_z = {(0, r z), (1, (1 + r) z), (r, r(1 + r) z)}.
A line through two points of T_z meets the third first coordinate at second coordinate 0, and all points have
nonzero second coordinate with z -> w injective for each first coordinate, so the condition holds for up to q - 1
triangles on one helper column: q - 1 originals, each with three copies, share one column of B.

Here q = 4, r = 2 (GF(4) = {0, 1, 2, 3} with XOR addition, 2 = x, 3 = x + 1), A = CA_152_3_38_4.txt (m = 38),
N = 152 + 3 N_B + 48. The first `full` helper columns carry three triangles each, helper column `full` carries
`tail` triangles when tail > 0, the remaining helper columns carry one conic (four copies), the rest of the 38
originals stay single (programs/algebra.py, triangle_layout and triangle_replication):

| k | N | helper B | d | full | tail |
|---|---|---|---|---|---|
| 110 | 272 | CA_24_2_12_4.txt | 12 | 12 | 0 |
| 114 | 275 | CA_25_2_13_4.txt | 13 | 12 | 2 |
| 117 | 278 | CA_26_2_15_4.txt | 15 | 11 | 2 |
| 131 | 284 | CA_28_2_24_4.txt | 24 | 7 | 0 |
| 135 | 287 | CA_29_2_27_4.txt | 27 | 5 | 2 |

Built from: CA_152_3_38_4.txt and the five strength-2 helpers above, all in table/arrays (their makers and
methods are on their table rows). No withdrawn array is used.

Program: programs/rebuild.py with programs/construct.py and programs/algebra.py in this folder. Deterministic;
it reproduced all five files byte for byte from table/arrays at commit 35de174ce89b4c3ab5991b08f1dea1a899a9fa0d:

    python3 submissions/kimdohyeon-t3-v4-k110-2026-12/programs/rebuild.py table/arrays OUT

Every array was checked exactly with ca_verify and, separately, with an independently written C verifier on all
column triples.

AI tools used: yes
