Construction: covering perfect hash families (CPHFs) over GF(q), expanded to covering arrays by
the construction of Sherwood, Martirosyan and Colbourn 2006 (cphf-smc2006): row r of the family
gives one run per x in GF(q)^t with entry <x, u_{r,c}>, and the zero run is kept once
(n(q^t - 1) + 1 runs). Four of the arrays use the affine form. Each row of the family is rescaled
so that all its vectors have first coordinate 1, which is possible because each row has a
hyperplane that misses all of its points. The constant runs are then kept once
(n(q^t - q) + q runs). The families were found by two local searches over the entries
(permutation vectors), in the line of Walker and Colbourn 2009 (tabu-wc2009). The first is
weighted tabu search on single entries: pick an uncovered t-set; the candidates are entry changes
that make it independent in some row; the gain of all values of an entry is computed at once
from the hyperplanes spanned by the other t - 1 vectors of each affected t-set; when no move
improves, the weights of the uncovered t-sets go up by 1. The second is a weighted search that
re-optimises one whole column (all n entries) exactly per step.

Built from: nothing (every family was found from a random start; no starting arrays).

Program: https://github.com/falconcine/cphf-covering-arrays (commit 2c233b6). `src/cphf.c` (tabu search) and `src/cphf_col.c` (column re-optimisation), compiled with `cc -O3`; `tools/cphf_to_ca.py` (plain expansion) and `tools/affine_expand.py` (affine form). The searches are deterministic for a given seed; the commands and seeds, with the found families, are:
- CA(3064; 5, 16, 4): `./cphf 4 5 3 16 7200 1 OUT 5`, then `python3 tools/affine_expand.py OUT 4 5 CA.txt` (family `families/CPHF_3_16_GF4_t5.txt`)
- CA(4093; 5, 22, 4): `./cphf 4 5 4 22 7200 33 OUT 5 20`, then `python3 tools/cphf_to_ca.py OUT 4 5 CA.txt` (`families/CPHF_4_22_GF4_t5.txt`)
- CA(723; 5, 14, 3): `CPHF_AFFINE=1 ./cphf 3 5 3 14 7200 61 OUT 5 20`, then `python3 tools/affine_expand.py OUT 3 5 CA.txt` (`families/CPHF_3_14_GF3_t5_affine.txt`)
- CA(373; 3, 56, 5): `./cphf_col 5 3 3 56 7200 41 OUT 2`, then `python3 tools/cphf_to_ca.py OUT 5 3 CA.txt` (`families/CPHF_3_56_GF5_t3.txt`)
- CA(8184; 4, 21, 8): `./cphf_col 8 4 2 21 7200 71 OUT 2`, then `python3 tools/affine_expand.py OUT 8 4 CA.txt` (`families/CPHF_2_21_GF8_t4.txt`)
- CA(13113; 4, 23, 9): `./cphf_col 9 4 2 23 7200 82 OUT 2`, then `python3 tools/affine_expand.py OUT 9 4 CA.txt` (`families/CPHF_2_23_GF9_t4.txt`)

The fields are GF(4) = GF(2)[x]/(x^2+x+1), GF(8) = GF(2)[x]/(x^3+x+1) and GF(9) = GF(3)[x]/(x^2+1). The array files are byte-identical to the expansion output (SHA-256 in the repository's `SHA256SUMS`).

AI tools used: yes
