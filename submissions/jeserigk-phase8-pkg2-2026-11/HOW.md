Construction: Refinement of a construction of Colbourn, Keri, Rivas Soriano, and Schlage-Puchta (2010, `fuse-ckrs2010`; Lemma 3.3 in the numbering of the authors' preprint, the journal version was not compared). Read in the notation used here, that lemma takes `q^2 + q(q - 1) - 1` cosets of size `q^(t - 2)`: column `infty` of the Bush orthogonal array is doubled and all `q(q - 1)` auxiliary blocks sit at the point `(0, 0)`. This translation into coset representatives is our reading, not a statement of the authors. For a prime power `q`, strength `2 <= t <= q + 2`, column count `k = q + 2`, and alphabet size `2 <= v <= q`, we take `m` cosets of the kernel code `K_t` of degree `<= t - 3` polynomials over `GF(q)` (identified with `{0, ..., q - 1}` in base `p` via the lexicographically smallest monic irreducible polynomial over `GF(p)`). Each coset representative `(c, d, a, b)` with `c, d in GF(q)` and `a, b in {0, ..., v - 1}` generates `q^(t - 2)` rows `(pi(P(0)), ..., pi(P(q - 1)), a, b)`, where `P(x) = a_0 + ... + a_{t - 3} x^(t - 3) + c x^(t - 2) + d x^(t - 1)` runs over `(a_0, ..., a_{t - 3}) in GF(q)^(t - 2)` and `pi(z) = z` for `z < v`, `pi(z) = 0` for `z >= v` (identity when `v = q`). A mixed-level strength-2 condition on the `m x (q + 2)` representative table `M(R)` with columns `(c + alpha * d)_{alpha in GF(q)}, a, b` is sufficient for strength-`t` coverage of the lifted array (see https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/PHASE7_T2_REDUCTION.md).

Because both extra columns `a` and `b` are labelled freely over `AG(2, q)`, each symbol class of `a` or `b` only needs to block the `q` non-horizontal directions of `AG(2, q)` rather than all `q + 1` affine directions. Consequently, projective blocking-set sizes (Baer subplanes of size `q + sqrt(q)` in `AG(2, q)` after removing one point at infinity) apply instead of affine blocking-set sizes. Unlike projective double blocking sets formed from two disjoint Baer subplanes (Ball and Blokhuis 1996), each symbol class in `M(R)` is an individual blocking set of the `q` non-horizontal directions, and the representative list `R` is a distinct combinatorial object in the coset-lift table `M(R)`.

This submission (Package 2 of 3) consists of 5 deterministic arrays for `q = 25, t = 4, k = 27, v in {21, 22, 23, 24, 25}` (total size 149.6851 MiB, every file at most 50 MiB), all smaller than the table at commit `f5af2d98cc3305c56a100a8aa3c006a5ad91bf27` (`2026-11-29T17:32:38Z`; checked against `ca_table.csv.gz`, `ca_frame.csv`, `derived.csv`, the submissions merged on 2026-11-29 that are not yet in the table files, open PRs `#106` to `#110`, and Issues `#85`, `#86`). No claim of priority, originality, or improved asymptotics for `CAN(t, q + 2, q)` is made (for fixed `t`, `CAN(t, q + 2, q) <= (1 + o(1)) q^t` already follows from Bush orthogonal arrays over the next prime power with symbol fusion); all statements apply strictly to these 5 concrete cells. All 5 arrays use the deterministic Baer-v3 construction over `GF(25)` (`n = 5`, cross-group `K`-promotion and redundant-slot recycling, no search):
- `CA(431250; 4, 27, 21)` (`m = 690`, `N = 690 * 25^2`, 27.1446 MiB)
- `CA(442500; 4, 27, 22)` (`m = 708`, `N = 708 * 25^2`, 28.3021 MiB)
- `CA(458125; 4, 27, 23)` (`m = 733`, `N = 733 * 25^2`, 29.7552 MiB)
- `CA(476250; 4, 27, 24)` (`m = 762`, `N = 762 * 25^2`, 31.4021 MiB)
- `CA(494375; 4, 27, 25)` (`m = 791`, `N = 791 * 25^2`, 33.0812 MiB)

Built from: nothing as starting arrays or ingredients (all 5 arrays are built from scratch over `GF(25)`; no existing table arrays and no Torres-Jimenez arrays were used as starts or ingredients). Conceptual and published foundations:
- Bush (1952, `oa-bush1952`): orthogonal arrays `OA(q^t; t, q + 1, q)` via polynomial evaluation over `GF(q)`.
- Colbourn, Keri, Rivas Soriano, and Schlage-Puchta (2010, `fuse-ckrs2010`): Lemma 3.3 (numbering of the authors' preprint; direct predecessor of the coset-lift framework).
- Sitjar (2026, `pgl-s2026`, `doi:10.5281/zenodo.23842218`): coset-union framework of Lemma 1. The same framework underlies the arrays of our earlier submission `jeserigk-phase8-pkg1-2026-11`, whose `HOW.md` omits this line.
- Bai (2026c, `polychrome-bai2026`, `doi:10.5281/zenodo.23787051`, full text checked externally, PDF not stored in our repository): Theorem 5.1, Proposition 5.4, and Corollary 5.3 on covering `AG(2, q)` by blocking sets with auxiliary rows.
- Bruen (1970) on Baer subplanes as minimal blocking sets; Bruck (1960) on partitions of `PG(2, q)` into Baer subplanes.

Related work: F. Ozbudak and V. N. Potapov (submissions `ozbudak-potapov-2026-11` and `ozbudak-potapov-2026-11-external`; supplementary record `doi:10.5281/zenodo.24653969`) also build covering arrays as unions of cosets of a subgroup, the kernel of a parity-check matrix. Their arrays were not used here; their manuscript was not available to us.

Program: Repository https://github.com/Justus42/covering-arrays-theory pinned at commit `4e11c365fc1175bac1eb59bedbcb6dd953d4640b` (Python 3 standard library only, no external packages, no search, deterministic). No code files are included in this submission folder. All scripts and fixed representative lists at the pinned commit:
- Finite field implementation (`gen_general_tqv.py`): https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/scripts/gen_general_tqv.py
- Deterministic strength-`t` coset lifter (`phase7_lift.py`): https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/scripts/phase7_lift.py
- Baer-v3 generator for `q in {9, 16, 25}` (`phase8_baer_v3_explore.py`): https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/scripts/phase8_baer_v3_explore.py
- Representative lists:
  * `R_q25_v21_baer3_m690.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8_baer_v3/R_q25_v21_baer3_m690.txt
  * `R_q25_v22_baer3_m708.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8_baer_v3/R_q25_v22_baer3_m708.txt
  * `R_q25_v23_baer3_m733.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8_baer_v3/R_q25_v23_baer3_m733.txt
  * `R_q25_v24_baer3_m762.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8_baer_v3/R_q25_v24_baer3_m762.txt
  * `R_q25_v25_baer3_m791.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8_baer_v3/R_q25_v25_baer3_m791.txt

Exact deterministic regeneration commands (with the linked Python scripts and representative lists placed in the working directory):
- `python3 phase7_lift.py --q 25 --v 21 --reps R_q25_v21_baer3_m690.txt --check-m --t 4 --out CA_431250_4_27_21.txt`
- `python3 phase7_lift.py --q 25 --v 22 --reps R_q25_v22_baer3_m708.txt --check-m --t 4 --out CA_442500_4_27_22.txt`
- `python3 phase7_lift.py --q 25 --v 23 --reps R_q25_v23_baer3_m733.txt --check-m --t 4 --out CA_458125_4_27_23.txt`
- `python3 phase7_lift.py --q 25 --v 24 --reps R_q25_v24_baer3_m762.txt --check-m --t 4 --out CA_476250_4_27_24.txt`
- `python3 phase7_lift.py --q 25 --reps R_q25_v25_baer3_m791.txt --check-m --t 4 --out CA_494375_4_27_25.txt`

To regenerate the representative lists from scratch before lifting (in a separate output directory: `phase8_baer_v3_explore.py` deletes other `R_q*.txt` files in its output directory):
- `python3 phase8_baer_v3_explore.py --mode baer3-construct --out-dir lists_baer3`

The regenerated lists are byte-identical to the linked ones; to lift from them, pass the path, e.g. `--reps lists_baer3/R_q25_v21_baer3_m690.txt`.

Documentation and logs at the pinned commit:
- Literature check note: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/LITERATURE_CHECK_PHASE8.md
- Baer-v3 log (`q = 9, 16, 25`): https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/phase8/SPRINT_BAER3_PRIME_LOG.md
- Complete run log: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/RUN_LOG.md

AI tools used: yes
Extent of AI use: The mathematical analysis, the Python scripts, the verification runs, and the text of this submission were produced by AI systems (Gemini, Claude, and Antigravity). The submitter has no formal training in combinatorics. He directed the project, approved each step, and takes responsibility for the submission.

Verification: Each of the 5 arrays was regenerated byte-identically (SHA-256) from the pinned commit and verified exhaustively with `ca_verify` (https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/verifiers/ca_verify.c), with the standalone Python verifier `verify_independent.py` (https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/verifiers/verify_independent.py, GitHub Actions run `46141533293`), and with a third, separately written C counter `zaehler.c` (https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/scripts/pruefer/zaehler.c; 4 arrays in GitHub Actions run `46252032700`, https://github.com/Justus42/covering-arrays-theory/actions/runs/46252032700; `CA(494375; 4, 27, 25)` locally on 2026-11-29). Negative controls (last row deleted) fail on all three programs.

Open items:
- The literature check is not exhaustive. In particular, Bruen, Mazzocca, and Polverino (2010, "Blocking sets, linear groups and transversal designs", Quaderni di Matematica, `doi:10.4399/97888548357195`) could only be checked bibliographically (abstract and full text inaccessible), and a prior connection to embedded transversal designs / covering arrays is not excluded.
- Independently of the general reduction notes, each of the 5 submitted arrays is verified exhaustively as a covering array.

Submitter: Justus Jeserigk, Independent researcher (j.jeserigk.dev@outlook.de). Released under CC BY 4.0.
