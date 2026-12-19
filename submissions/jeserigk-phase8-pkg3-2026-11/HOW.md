Construction: Refinement of a construction of Colbourn, Keri, Rivas Soriano, and Schlage-Puchta (2010, `fuse-ckrs2010`; Lemma 3.3 in the numbering of the authors' preprint, the journal version was not compared). Read in the notation used here, that lemma takes `q^2 + q(q - 1) - 1` cosets of size `q^(t - 2)`: column `infty` of the Bush orthogonal array is doubled and all `q(q - 1)` auxiliary blocks sit at the point `(0, 0)`. This translation into coset representatives is our reading, not a statement of the authors. For a prime power `q`, strength `2 <= t <= q + 2`, column count `k = q + 2`, and alphabet size `2 <= v <= q`, we take `m` cosets of the kernel code `K_t` of degree `<= t - 3` polynomials over `GF(q)` (identified with `{0, ..., q - 1}` in base `p` via the lexicographically smallest monic irreducible polynomial over `GF(p)`). Each coset representative `(c, d, a, b)` with `c, d in GF(q)` and `a, b in {0, ..., v - 1}` generates `q^(t - 2)` rows `(pi(P(0)), ..., pi(P(q - 1)), a, b)`, where `P(x) = a_0 + ... + a_{t - 3} x^(t - 3) + c x^(t - 2) + d x^(t - 1)` runs over `(a_0, ..., a_{t - 3}) in GF(q)^(t - 2)` and `pi(z) = z` for `z < v`, `pi(z) = 0` for `z >= v` (identity when `v = q`). A mixed-level strength-2 condition on the `m x (q + 2)` representative table `M(R)` with columns `(c + alpha * d)_{alpha in GF(q)}, a, b` is sufficient for strength-`t` coverage of the lifted array (see https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/PHASE7_T2_REDUCTION.md).

Because both extra columns `a` and `b` are labelled freely over `AG(2, q)`, each symbol class of `a` or `b` only needs to block the `q` non-horizontal directions of `AG(2, q)` rather than all `q + 1` affine directions. Consequently, projective blocking-set sizes (Baer subplanes, trace blocking sets, and Redei-type blocking sets) apply instead of affine blocking-set sizes. Unlike projective double blocking sets formed from two disjoint Baer subplanes (Ball and Blokhuis 1996), each symbol class in `M(R)` is an individual blocking set of the `q` non-horizontal directions, and the representative list `R` is a distinct combinatorial object in the coset-lift table `M(R)`.

This submission (Package 3 of 3) consists of 22 arrays (total size 117.3971 MiB, every file at most 50 MiB), all smaller than the table at commit `f5af2d98cc3305c56a100a8aa3c006a5ad91bf27` (`2026-11-29T17:32:38Z`; checked against `ca_table.csv.gz`, `ca_frame.csv`, `derived.csv`, the submissions merged on 2026-11-29 that are not yet in the table files, open PRs `#106` to `#112`, and Issues `#85`, `#86`). Seventeen of the 22 cells supersede our own recent entries in the table: 16 from PR `#91` and 1 from PR `#88` (the PGL(2,19)-orbit array with `k = 29`, which also gave the value at `k = 27`). 8 of the 17 replacing arrays come from the Baer-subplane grid (version v3, no search); 9 come from CP-SAT representative lists computed in Phase 8 in a different class than the PR `#91` lists (blocking-set classes without a full horizontal line: Redei-class packing for `q = 11, 13, 17`, line pairs through a common point for `q = 19`). The PR `#91` lists were CP-SAT strength-2 lists without this class restriction (for example `m = 175` against `m = 170` at `q = 11`). The trace-Baer hybrid replaces none of our own rows. No claim of priority, originality, or improved asymptotics for `CAN(t, q + 2, q)` is made (for fixed `t`, `CAN(t, q + 2, q) <= (1 + o(1)) q^t` already follows from Bush orthogonal arrays over the next prime power with symbol fusion); all statements apply strictly to these 22 concrete cells. The 22 arrays fall into three classes:
1. Baer-subplane grid, version v3 (11 arrays, deterministic, no search):
   Cross-group `K`-promotion and redundant-slot recycling on a Baer-subplane grid over `GF(q)` for square prime powers `q in {9, 16, 25}`:
   - `q = 9, v = 9`: `m = 108` -> `t in {3, 4, 5, 6}` (4 arrays)
   - `q = 16, v = 14`: `m = 298` -> `t = 4` (1 array)
   - `q = 25, v = 20`: `m = 685` -> `t in {3, 4}` (2 arrays)
   - `q = 25, v in {21, 22, 23, 24}`: `m in {690, 708, 733, 762}` -> `t = 3` (4 arrays)
2. Trace-Baer hybrid over `GF(16)` (1 array, deterministic, no search):
   Combines `GF(16)` trace blocking sets with Baer-grid structure for `v = 15` (`m = 315`), lifted to `CA(80640; 4, 18, 15)`.
3. Blocking-set classes without a full horizontal line, chosen with CP-SAT (10 arrays from 5 fixed representative lists, deterministic lift):
   Using such classes (Redei-class packing for `q = 11, 13, 17`; line pairs through a common point for `q = 19`) and Google OR-Tools CP-SAT `9.15` to pack the heavy line (time-limited runs; optimality of `m` is open; the fixed archived lists are lifted deterministically and byte-identically):
   - `q = 11, v = 11`: `m = 170` -> `t in {3, 4, 5}` (3 arrays)
   - `q = 13, v = 13`: `m = 238` -> `t in {3, 4, 5}` (3 arrays)
   - `q = 17, v = 17`: `m = 412` -> `t = 4` (1 array)
   - `q = 19, v = 19`: `m = 513` -> `t in {3, 4}` (2 arrays)
   - `q = 23, v = 22`: `m = 722` -> `t = 4` (1 array)

Own rows superseded (table values at `chrispbsmolen/ca-tools` commit `f5af2d9`):

| `t` | `k` | `v` | old `N` | old row from | Phase-8 `N` | Delta | Phase-8 construction |
|---:|---:|---:|---:|---|---:|---:|---|
| 3 | 11 | 9 | 1044 | PR `#91` | 972 | -72 | Baer-v3 grid, `q = 9` |
| 3 | 13 | 11 | 1925 | PR `#91` | 1870 | -55 | CP-SAT list, Redei-class packing, `q = 11` |
| 3 | 15 | 13 | 3211 | PR `#91` | 3094 | -117 | CP-SAT list, Redei-class packing, `q = 13` |
| 3 | 21 | 19 | 10108 | PR `#91` | 9747 | -361 | CP-SAT list, line pairs through a common point, `q = 19` |
| 3 | 27 | 20 | 17670 | PR `#88` (`k = 29`) | 17125 | -545 | Baer-v3 grid, `q = 25` |
| 3 | 27 | 21 | 19025 | PR `#91` | 17250 | -1775 | Baer-v3 grid, `q = 25` |
| 4 | 11 | 9 | 9396 | PR `#91` | 8748 | -648 | Baer-v3 grid, `q = 9` |
| 4 | 13 | 11 | 21175 | PR `#91` | 20570 | -605 | CP-SAT list, Redei-class packing, `q = 11` |
| 4 | 15 | 13 | 41743 | PR `#91` | 40222 | -1521 | CP-SAT list, Redei-class packing, `q = 13` |
| 4 | 18 | 14 | 82432 | PR `#91` | 76288 | -6144 | Baer-v3 grid, `q = 16` |
| 4 | 19 | 17 | 122825 | PR `#91` | 119068 | -3757 | CP-SAT list, Redei-class packing, `q = 17` |
| 4 | 21 | 19 | 192052 | PR `#91` | 185193 | -6859 | CP-SAT list, line pairs through a common point, `q = 19` |
| 4 | 27 | 20 | 456250 | PR `#91` | 428125 | -28125 | Baer-v3 grid, `q = 25` |
| 5 | 11 | 9 | 84564 | PR `#91` | 78732 | -5832 | Baer-v3 grid, `q = 9` |
| 5 | 13 | 11 | 232925 | PR `#91` | 226270 | -6655 | CP-SAT list, Redei-class packing, `q = 11` |
| 5 | 15 | 13 | 542659 | PR `#91` | 522886 | -19773 | CP-SAT list, Redei-class packing, `q = 13` |
| 6 | 11 | 9 | 761076 | PR `#91` | 708588 | -52488 | Baer-v3 grid, `q = 9` |

Built from: nothing as starting arrays or ingredients (all 22 arrays are built from scratch over `GF(q)`; no existing table arrays and no Torres-Jimenez arrays were used as starts or ingredients). Conceptual and published foundations:
- Bush (1952, `oa-bush1952`): orthogonal arrays `OA(q^t; t, q + 1, q)` via polynomial evaluation over `GF(q)`.
- Colbourn, Keri, Rivas Soriano, and Schlage-Puchta (2010, `fuse-ckrs2010`): Lemma 3.3 (numbering of the authors' preprint; direct predecessor of the coset-lift framework).
- Bai (2026c, `polychrome-bai2026`, `doi:10.5281/zenodo.23787051`, full text checked externally, PDF not stored in our repository): Theorem 5.1, Proposition 5.4, and Corollary 5.3 on covering `AG(2, q)` by blocking sets with auxiliary rows.
- Sitjar (2026, `pgl-s2026`, `doi:10.5281/zenodo.23842218`): coset-union framework of Lemma 1 (for all 22 arrays).
- Bruen (1970) on Baer subplanes as minimal blocking sets; Bruck (1960) on partitions of `PG(2, q)` into Baer subplanes; Redei-type and trace blocking sets.

Related work: F. Ozbudak and V. N. Potapov (submissions `ozbudak-potapov-2026-11` and `ozbudak-potapov-2026-11-external`; supplementary record `doi:10.5281/zenodo.24653969`) also build covering arrays as unions of cosets of a subgroup, the kernel of a parity-check matrix. Their arrays were not used here; their manuscript was not available to us.

Program: Repository https://github.com/Justus42/covering-arrays-theory pinned at commit `4e11c365fc1175bac1eb59bedbcb6dd953d4640b` (pure Python 3 standard library only for all deterministic generators and lifters; Google OR-Tools `9.15` was used only to discover the 5 fixed Redei-class representative lists). No code files are included in this submission folder. All scripts and fixed representative lists at the pinned commit:
- Finite field implementation (`gen_general_tqv.py`): https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/scripts/gen_general_tqv.py
- Deterministic strength-`t` coset lifter (`phase7_lift.py`): https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/scripts/phase7_lift.py
- Baer-v3 generator (`phase8_baer_v3_explore.py`): https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/scripts/phase8_baer_v3_explore.py
- Trace-Baer hybrid generator (`phase8_q16_trace_hybrid.py`): https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/scripts/phase8_q16_trace_hybrid.py
- Representative lists:
  * `R_q9_v9_baer3_m108.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8_baer_v3/R_q9_v9_baer3_m108.txt
  * `R_q16_v14_baer3_m298.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8_baer_v3/R_q16_v14_baer3_m298.txt
  * `R_q16_v15_trace_m315.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8_q16_hybrid/R_q16_v15_trace_m315.txt
  * `R_q25_v20_baer3_m685.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8_baer_v3/R_q25_v20_baer3_m685.txt
  * `R_q25_v21_baer3_m690.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8_baer_v3/R_q25_v21_baer3_m690.txt
  * `R_q25_v22_baer3_m708.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8_baer_v3/R_q25_v22_baer3_m708.txt
  * `R_q25_v23_baer3_m733.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8_baer_v3/R_q25_v23_baer3_m733.txt
  * `R_q25_v24_baer3_m762.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8_baer_v3/R_q25_v24_baer3_m762.txt
  * `R_q11_m170.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8/R_q11_m170.txt
  * `R_q13_m238.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8/R_q13_m238.txt
  * `R_q17_m412.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8/R_q17_m412.txt
  * `R_q19_m513.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8/R_q19_m513.txt
  * `R_q23_v22_m722.txt`: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/data/phase8/R_q23_v22_m722.txt

Exact deterministic regeneration command (with the linked Python scripts and representative list in the working directory; omit `--v <v>` when `v == q`):
- `python3 phase7_lift.py --q <q> [--v <v>] --reps <list_file> --check-m --t <t> --out CA_<N>_<t>_<k>_<v>.txt`

Documentation and logs at the pinned commit:
- Literature check note: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/LITERATURE_CHECK_PHASE8.md
- Phase 8 overview: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/PHASE8_UEBERSICHT.md
- Baer-v3 log: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/phase8/SPRINT_BAER3_PRIME_LOG.md
- Trace-Baer hybrid log: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/phase8/SPRINT_BOUNDS_Q16_LOG.md
- Complete run log: https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/RUN_LOG.md

AI tools used: yes
Extent of AI use: The mathematical analysis, the Python scripts, the CP-SAT runs, the verification runs, and the text of this submission were produced by AI systems (Gemini, Claude, and Antigravity). The submitter has no formal training in combinatorics. He directed the project, approved each step, and takes responsibility for the submission.

Verification: Each of the 22 arrays was regenerated byte-identically (SHA-256) from the pinned commit and verified exhaustively with `ca_verify` (https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/verifiers/ca_verify.c), with the standalone Python verifier `verify_independent.py` (https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/verifiers/verify_independent.py), and with a third, separately written C counter `zaehler.c` (https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/scripts/pruefer/zaehler.c; 21 arrays locally on 2026-11-29, `CA(428125; 4, 27, 20)` in GitHub Actions run `46252032700`, https://github.com/Justus42/covering-arrays-theory/actions/runs/46252032700). Five of the 22 arrays were also counted with `np_count.py`, an unpublished ad-hoc script of the reviewing session (not in the repository). Negative controls (last row deleted) fail on all three programs.

Open items:
- The literature check is not exhaustive. In particular, Bruen, Mazzocca, and Polverino (2010, "Blocking sets, linear groups and transversal designs", Quaderni di Matematica, `doi:10.4399/97888548357195`) could only be checked bibliographically (abstract and full text inaccessible), and a prior connection to embedded transversal designs / covering arrays is not excluded.
- Optimality of the 5 CP-SAT representative counts `m in {170, 238, 412, 513, 722}` is open.
- Independently of the general reduction notes, each of the 22 submitted arrays is verified exhaustively as a covering array.

Submitter: Justus Jeserigk, Independent researcher (j.jeserigk.dev@outlook.de). Released under CC BY 4.0.
