Construction: Refinement of a construction of Colbourn, Keri, Rivas Soriano, and Schlage-Puchta (2010, `fuse-ckrs2010`; Lemma 3.3 in the numbering of the authors' preprint, the journal version was not compared). Read in the notation used here, that lemma takes `q^2 + q(q - 1) - 1` cosets of size `q^(t - 2)`: column `infty` of the Bush orthogonal array is doubled and all `q(q - 1)` auxiliary blocks sit at the point `(0, 0)`. This translation into coset representatives is our reading, not a statement of the authors. For a prime power `q`, strength `2 <= t <= q + 2`, column count `k = q + 2`, and alphabet size `2 <= v <= q`, we take `m` cosets of the kernel code `K_t` of degree `<= t - 3` polynomials over `GF(q)` (identified with `{0, ..., q - 1}` in base `p` via the lexicographically smallest monic irreducible polynomial over `GF(p)`). Each coset representative `(c, d, a, b)` with `c, d in GF(q)` and `a, b in {0, ..., v - 1}` generates `q^(t - 2)` rows `(pi(P(0)), ..., pi(P(q - 1)), a, b)`, where `P(x) = a_0 + ... + a_{t - 3} x^(t - 3) + c x^(t - 2) + d x^(t - 1)` runs over `(a_0, ..., a_{t - 3}) in GF(q)^(t - 2)` and `pi(z) = z` for `z < v`, `pi(z) = 0` for `z >= v`. A mixed-level strength-2 condition on the `m x (q + 2)` representative table `M(R)` with columns `(c + alpha * d)_{alpha in GF(q)}, a, b` is sufficient for strength-`t` coverage of the lifted array (see https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/PHASE7_T2_REDUCTION.md).

Because both extra columns `a` and `b` are labelled freely over `AG(2, q)`, each symbol class of `a` or `b` only needs to block the `q` non-horizontal directions of `AG(2, q)` rather than all `q + 1` affine directions. Consequently, projective blocking-set sizes (Baer subplanes and linear trace blocking sets) apply instead of affine blocking-set sizes. Unlike projective double blocking sets formed from two disjoint Baer subplanes (Ball and Blokhuis 1996), each symbol class in `M(R)` is an individual blocking set of the `q` non-horizontal directions, and the representative list `R` is a distinct combinatorial object in the coset-lift table `M(R)`.

This submission (Package 1 of 3) consists of 3 deterministic arrays (total size 143.1074 MiB, every file at most 50 MiB), all strictly smaller than `chrispbsmolen/ca-tools` at commit `2be5ad698b2d84eed71d9bd1839c5d32d7153664` (`2026-11-29T05:56:48Z`, checked against `ca_table.csv.gz`, `ca_frame.csv`, `derived.csv`, open PRs `#98`, `#99`, `#100`, and Issues `#85`, `#86`). No claim of priority, originality, or improved asymptotics for `CAN(t, q + 2, q)` is made (for fixed `t`, `CAN(t, q + 2, q) <= (1 + o(1)) q^t` already follows from Bush orthogonal arrays over the next prime power with symbol fusion); all statements apply strictly to these 3 concrete cells:
1. Cubic `F_3`-linear trace blocking-set grid over `GF(27)` (2 arrays, deterministic, no search):
   Using the standard `F_3`-linear trace blocking set `B_tr` of size 37 in `PG(2, 27)` via `Tr(x) = x + x^3 + x^9`, affine realizations of size 36 with horizontal-line profile `m = 10` (`9, 3^9`) yield deterministic representative lists `m = 923` (`v = 24`) and `m = 948` (`v = 25`):
   - `CA(672867; 4, 29, 24)` (`m = 923`, `N = 923 * 27^2`, 46.9780 MiB)
   - `CA(691092; 4, 29, 25)` (`m = 948`, `N = 948 * 27^2`, 48.9302 MiB)
2. Baer-subplane grid, version v3, over `GF(16)` (1 array, deterministic, no search):
   Using cross-group `K`-promotion and redundant-slot recycling on a Baer-subplane grid over `GF(16)` (`n = 4`), yielding `m = 298` for `v = 14`:
   - `CA(1220608; 5, 18, 14)` (`m = 298`, `N = 298 * 16^3`, 47.1992 MiB)

Built from: nothing as starting arrays or ingredients (all 3 arrays are built from scratch over `GF(q)`; no existing table arrays and no Torres-Jimenez arrays were used as starts or ingredients). Conceptual and published foundations:
- Bush (1952, `oa-bush1952`): orthogonal arrays `OA(q^t; t, q + 1, q)` via polynomial evaluation over `GF(q)`.
- Colbourn, Keri, Rivas Soriano, and Schlage-Puchta (2010, `fuse-ckrs2010`): Lemma 3.3 (numbering of the authors' preprint; direct predecessor of the coset-lift framework).
- Bai (2026c, `polychrome-bai2026`, `doi:10.5281/zenodo.23787051`, full text checked externally, PDF not stored in our repository): Theorem 5.1, Proposition 5.4, and Corollary 5.3 on covering `AG(2, q)` by blocking sets with auxiliary rows.
- Bruen (1970) on Baer subplanes as minimal blocking sets; Bruck (1960) on partitions of `PG(2, q)` into Baer subplanes; linear trace blocking sets in `PG(2, q)`.

Program: Repository https://github.com/Justus42/covering-arrays-theory pinned at commit `4e11c365fc1175bac1eb59bedbcb6dd953d4640b` (Python 3 standard library only, no external packages, no search, deterministic). No code files are included in this submission folder. All scripts and fixed representative lists at the pinned commit:
- Finite field implementation (`gen_general_tqv.py`): https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/scripts/gen_general_tqv.py
- Deterministic strength-`t` coset lifter (`phase7_lift.py`): https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/scripts/phase7_lift.py
- Cubic trace-grid generator for `q = 27` (`phase9_q27_trace_check.py`): https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/scripts/phase9_q27_trace_check.py
- Baer-v3 generator for `q in {9, 16, 25}` (`phase8_baer_v3_explore.py`): https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/scripts/phase8_baer_v3_explore.py
- Representative lists:
  * `R_q27_v24_m923.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase9_explore/R_q27_v24_m923.txt
  * `R_q27_v25_m948.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase9_explore/R_q27_v25_m948.txt
  * `R_q16_v14_baer3_m298.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8_baer_v3/R_q16_v14_baer3_m298.txt

Exact deterministic regeneration commands (with the linked Python scripts and representative lists placed in the working directory):
- `python3 phase7_lift.py --q 27 --v 24 --reps R_q27_v24_m923.txt --check-m --t 4 --out CA_672867_4_29_24.txt`
- `python3 phase7_lift.py --q 27 --v 25 --reps R_q27_v25_m948.txt --check-m --t 4 --out CA_691092_4_29_25.txt`
- `python3 phase7_lift.py --q 16 --v 14 --reps R_q16_v14_baer3_m298.txt --check-m --t 5 --out CA_1220608_5_18_14.txt`

To regenerate the representative lists from scratch before lifting (use a separate output directory for each generator: `phase8_baer_v3_explore.py` deletes other `R_q*.txt` files in its output directory):
- `python3 phase9_q27_trace_check.py --save-dir lists_q27`
- `python3 phase8_baer_v3_explore.py --mode baer3-construct --out-dir lists_baer3`

The regenerated lists are byte-identical to the linked ones; to lift from them, pass the path, e.g. `--reps lists_q27/R_q27_v24_m923.txt`.

Documentation and logs at the pinned commit:
- Literature check note: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/LITERATURE_CHECK_PHASE8.md
- Cubic trace-grid log (`q = 27`): https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/phase9/EXPLORE_KERNEL_Q27_LOG.md
- Baer-v3 log (`q = 9, 16, 25`): https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/phase8/SPRINT_BAER3_PRIME_LOG.md
- Complete run log: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/RUN_LOG.md

AI tools used: yes
Extent of AI use: The mathematical analysis, the Python scripts, the verification runs, and the text of this submission were produced by AI systems (Gemini, Claude, and Antigravity). The submitter has no formal training in combinatorics. He directed the project, approved each step, and takes responsibility for the submission.

Verification: Each of the 3 arrays was regenerated byte-identically (SHA-256) from the pinned commit and verified exhaustively with `ca_verify` (https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/verifiers/ca_verify.c), with the standalone Python verifier `verify_independent.py` (https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/verifiers/verify_independent.py, GitHub Actions run `46141533293`), and with a third, separately written C counter `zaehler.c` (https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/scripts/pruefer/zaehler.c; GitHub Actions run `46252032700`, https://github.com/Justus42/covering-arrays-theory/actions/runs/46252032700). Negative controls (last row deleted) fail on all three programs.

Open items:
- The literature check is not exhaustive. In particular, Bruen, Mazzocca, and Polverino (2010, "Blocking sets, linear groups and transversal designs", Quaderni di Matematica, `doi:10.4399/97888548357195`) could only be checked bibliographically (abstract and full text inaccessible), and a prior connection to embedded transversal designs / covering arrays is not excluded.
- Independently of the general reduction notes, each of the 3 submitted arrays is verified exhaustively as a covering array.

Submitter: Justus Jeserigk, Independent researcher (j.jeserigk.dev@outlook.de). Released under CC BY 4.0.
