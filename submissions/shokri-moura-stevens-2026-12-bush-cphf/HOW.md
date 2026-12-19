# How it was built

Construction: the generalized Bush construction of K. Shokri, L. Moura and B. Stevens, "Covering perfect hash
families from a generalization of Bush's orthogonal array construction", arXiv:2612.15106 (2026), Construction 2.4
and Theorem 2.5. For a prime power q, n >= 2 and m = (n-1)(t-1)+1 <= q, take GF(q^n) = GF(q)[x]/(g) with g monic
irreducible of degree n. For r = a_0 + a_1 x + ... + a_{n-1} x^{n-1} in GF(q^n) let chi_r(alpha) = a_0 + a_1 alpha
+ ... + a_{n-1} alpha^{n-1}. Row alpha of the family (m distinct alpha in GF(q)) has in column r the vector
(1, chi_r(alpha), chi_{r^2}(alpha), ..., chi_{r^{t-1}}(alpha)), and the last column is (0, ..., 0, 1). This is a
CPHF(m; q^n + 1, q, t) (Theorem 2.5(1)). Without the last column it is a Sherwood family SCPHF(m; q^n, q, t)
(Theorem 2.5(2)), expanded by the affine rule.

Built from: nothing but finite-field arithmetic (no starting arrays).

Program: programs/gen.py in this folder, written from the paper alone, with its own field arithmetic (GF(q) for
q = 4, 8, 9, 16, 25 by the Conway polynomials that tools/cphf/cphfcheck.c uses for its codes). Each family file
names its g and its rows alpha in its first line. For example

    python3 programs/gen.py 4 11 3 cphf CPHF_7_1332_11_4.txt

The program reproduces the paper's Example 2.7 for q = 5, n = 2, t = 4: with g = x^2 + x + 2 the three-row families
on alpha in {0, 1, 3}, {0, 1, 4}, {0, 3, 4} and {1, 3, 4} are CPHFs and {0, 1, 2} is not (80 uncovered 4-sets),
as the paper reports.

AI tools used: no

programs/gen.py was written for the table from the paper. The families are checked exactly by the table's own
certificate check (tools/cphf/cphfcheck.c).
