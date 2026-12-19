Construction: Two constructions, one per group of arrays.

1. Coset lift of a representative list over the Bush code, three extra columns (12 arrays, `k = q + 3`, `v = q`, `q in {7, 8, 9, 11, 13}`, `t in {4, 5, 6}`). Over `GF(q)`, a list `R_3` of `m` representatives `(c0, c1, c2, a, b, c)` gives the rows
   `(g(x) + c0 x^(t-3) + c1 x^(t-2) + c2 x^(t-1) for x in GF(q), a, b, c)`
   for every representative and every polynomial `g` of degree at most `t - 4`, so `N = m * q^(t-3)` and `k = q + 3`. The first `q` columns are columns of the Bush orthogonal array (Bush 1952, `oa-bush1952`); attaching extra columns to cosets of a Reed-Solomon subcode follows the coset construction of Colbourn, Keri, Rivas Soriano and Schlage-Puchta (2010, `fuse-ckrs2010`, Lemma 3.3 in the numbering of the authors' preprint). The construction generalizes the constructions with two extra columns, CKRS Lemma 3.3 and Theorem 6.2 of Bai XunDi (`polychrome-bai2026`), to three extra columns. The lists were found by local search; for each list the covering conditions of the model were checked exactly by a program, and **each array in this submission was also generated and checked exhaustively as an array** (both verifiers below). We claim only these twelve arrays; no general theorem about this construction is claimed here. The method note linked in `builds_on` states the conditions on `R_3` and the open points.
   - `CA(4249; 4, 10, 7)`, `CA(29743; 5, 10, 7)`, `CA(208201; 6, 10, 7)` (`m = 607`)
   - `CA(58496; 5, 11, 8)`, `CA(467968; 6, 11, 8)` (`m = 914`)
   - `CA(11871; 4, 12, 9)`, `CA(106839; 5, 12, 9)`, `CA(961551; 6, 12, 9)` (`m = 1319`)
   - `CA(26587; 4, 14, 11)`, `CA(292457; 5, 14, 11)` (`m = 2417`)
   - `CA(52338; 4, 16, 13)`, `CA(680394; 5, 16, 13)` (`m = 4026`)

2. Two new columns over the Bush code from line-polychromatic colourings, then post-optimization (1 array, `CA(7056; 4, 11, 8)`). Starting array `CA(7203; 4, 11, 8)`: the construction of Bai XunDi (Theorem 6.2 of `polychrome-bai2026`) over `GF(8)`, with two balanced line-polychromatic 4-colourings of `AG(2, 8)` that share hyperoval slices, and 35 repair rows. Then row-deletion post-optimization (delete a row, repair the lost tuples by local search; the method of Nayeri, Colbourn and Konjevod, `postop-nck2013`, in our own implementation) from 7203 to 7056 rows.

Built from: nothing from the table. Group 1 is built from scratch from the lists `R_3` in our repository (links below). Group 2 starts from our own array `CA(7203; 4, 11, 8)`, rebuilt by the program below; no table array was used.

Program: Repository https://github.com/Justus42/covering-arrays-theory pinned at commit `6aa2d80cd1fae119803126b287ca14efd3a60711`.

Group 1 (Python 3 standard library only, deterministic, no search at this step):
- Lift and checker: https://github.com/Justus42/covering-arrays-theory/blob/6aa2d80cd1fae119803126b287ca14efd3a60711/scripts/phase9_m3_lift.py (needs `scripts/gen_general_tqv.py` from the same commit in the same directory)
- Lists: https://github.com/Justus42/covering-arrays-theory/tree/6aa2d80cd1fae119803126b287ca14efd3a60711/data/phase9_m3 (`R3_q7_fullbg3_opt_paws_m607.txt`, `R3_q8_fullbg3_opt_paws_m914.txt`, `R3_q9_fullbg3_opt_paws_m1319.txt`, `R3_q11_fullbg3_opt_paws_m2417.txt`, `R3_q13_fullbg3_opt_paws_m4026.txt`; SHA-256 in `SHA256SUMS` there)
- Commands (one per array; `Q`, `T`, list as in the table above):
  `python3 phase9_m3_lift.py --q Q --reps LIST --check-m3 --mode full-bg3`
  `python3 phase9_m3_lift.py --q Q --reps LIST --lift --t T --out CA_N_T_K_Q.txt`
- Method note (conditions on `R_3`, scope, open points): https://github.com/Justus42/covering-arrays-theory/blob/6aa2d80cd1fae119803126b287ca14efd3a60711/docs/THEOREMS.md (section 2)

Group 2:
- Starting array: `python3 gen_t4_q8_nearbush.py --mode k11-polychrom --out start_q8_k11.txt` (https://github.com/Justus42/covering-arrays-theory/blob/6aa2d80cd1fae119803126b287ca14efd3a60711/scripts/gen_t4_q8_nearbush.py), SHA-256 of the start `cb222f4828c3d843b167b58959f69c08dbd557f60f4146f57e8fbd6d67d7c68e`
- Post-optimization (Rust, no external crates): https://github.com/Justus42/covering-arrays-theory/tree/6aa2d80cd1fae119803126b287ca14efd3a60711/solvers/t4_postop, `cargo build --release`, then
  `t4_postop --input start_q8_k11.txt --v 8 --threads 1 --seed 5211 --time-limit-secs 150 --stagnation-secs 60 --target-n 7056 --out CA_7056_4_11_8.txt` (reproduced twice byte-identically)

Checks: every array was checked exhaustively over all `t`-sets of columns by three programs: `ca_verify` (ca-tools source, SHA-256 `689441c99288ef94ec6b2209cd61d88e00f567dd7290f8b260a562d056ab54d1`), a separately written Python verifier, and a separately written C counter of missing tuples; each with a negative control (last row deleted, rejected by all three). SHA-256 of the files in `SHA256SUMS`.

AI tools used: yes (lists, programs and documents were produced with Gemini and Antigravity and with Claude; checks and cross-readings by Claude in separate sessions)
