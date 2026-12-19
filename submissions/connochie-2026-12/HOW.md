# connochie-2026-12: Fourteen covering arrays below the table (t=4,5,6; v=2,3)

Author: Murdo Connochie (ORCID 0009-0003-7793-8216)
AI tools used: yes

## Summary of New Records (Baseline: `chrispbsmolen/ca-tools@main`, commit `42dafb1`, 2026-12-11)

| Array | Previous Table Best (`ca_frame.csv` / `derived.csv`) | New Size `N` | Improvement | SHA-256 |
| --- | --- | --- | --- | --- |
| `CA_307_4_28_3.txt` | `336` (`k=38`, VERIFIED, `CA_336_4_38_3.txt`) | **307** | **-29 rows** | `7c1e95b47660a18c851e8c0ef069e86b83c95bb615b7335ed46974b1ceeec86e` |
| `CA_313_4_29_3.txt` | `336` (`k=38`, VERIFIED, `CA_336_4_38_3.txt`) | **313** | **-23 rows** | `985055dc961e09b99c7ec0ee812c066f9a1a798d4672e50f04795d91e962a48c` |
| `CA_327_4_30_3.txt` | `336` (`k=38`, VERIFIED, `CA_336_4_38_3.txt`) | **327** | **-9 rows** | `a0b54cf1bebeb8d3e23d0a4291d01a481a4815ef756ec0da5e46ebeb85ca9a2e` |
| `CA_381_4_39_3.txt` | `390` (`k=44`, VERIFIED, `CA_390_4_44_3.txt`) | **381** | **-9 rows** | `7defcf99eee278932b858bafe6d1f04af155e47e946589414b56726a854518e5` |
| `CA_384_4_40_3.txt` | `390` (`k=44`, VERIFIED, `CA_390_4_44_3.txt`) | **384** | **-6 rows** | `bf271c7d899e15b0e0ced85b4da8d1e58b391184f8c4b7c6cc0be5fd6024fa33` |
| `CA_408_4_45_3.txt` | `441` (`k=49`, VERIFIED, `CA_441_4_49_3.txt`) | **408** | **-33 rows** | `9d9b4e6896d1f6543360889adb26c13065dae86619f70b586f983b85932ff135` |
| `CA_432_4_46_3.txt` | `441` (`k=49`, VERIFIED, `CA_441_4_49_3.txt`) | **432** | **-9 rows** | `b39eaaa1b85bb71d8df5c8ff914d1735178b23ad0a54cd0470cf4fab6a1bfd07` |
| `CA_461_4_51_3.txt` | `488` (`k=51`, CITED, `colbourn-2024-11-ug` / CPHF 3-stage) | **461** | **-27 rows** | `ea1c6f2a7b886fc9d8f22e1848a6597e373dc12dcf44d00fffad4867d19f862c` |
| `CA_479_4_52_3.txt` | `493` (`k=52`, VERIFIED, `CA_493_4_52_3.txt`) | **479** | **-14 rows** | `1d0441b8cd2aa7dcf7d93577067e31fc6c8bfe253ed25ddaea46a495886a07d3` |
| `CA_489_4_53_3.txt` | `497` (`k=53`, VERIFIED, `CA_497_4_53_3.txt`) | **489** | **-8 rows** | `798b5164400f87fe8edc9ca979b7301377937ccf0918e38dd08efef3099bab17` |
| `CA_494_4_54_3.txt` | `498` (`k=54`, VERIFIED, `CA_498_4_54_3.txt`) | **494** | **-4 rows** | `84fc139c56dd518f9fe8cac6a7b305e477ee396f2832e4cffddadcd3dc209f76` |
| `CA_1238_5_26_3.txt` | `1353` (`k=26`, VERIFIED, `CA_1353_5_26_3.txt`) | **1238** | **-115 rows** | `e7718b8dc0b798ed0621e5722b03eed4889d5bc9acf81cd2d2baf8e510065c6b` |
| `CA_1362_5_27_3.txt` | `1392` (`k=29`, VERIFIED, `CA_1392_5_29_3.txt`) | **1362** | **-30 rows** | `61cb423058dc4a15d2c466e5082d6c2c8d89bb75dd492ac0a1410877312e7469` |
| `CA_309_6_22_2.txt` | `330` (`k=22`, CITED earliest / tied VERIFIED `CA_330_6_22_2.txt`) | **309** | **-21 rows** | `c2b103d08bed90eee20ddbefa7f842d604f61eeb76b8b713ac8919ff565d2da9` |

## Construction:

Every array was constructed by combining two stages (and chained column extensions where noted):

1. **Column Extension (`extend`, `caex-tjaa2021`):** Copy the verified `N0 x k0` base array into the top-left of an `N x (k0 + 1)` matrix, greedily initialize the new column `k0` on rows `0..N0-1` and extra rows `N0..N-1` (with half the worker threads seeding uncovered `t`-tuples into extra rows and greedily filling remaining coordinates), keep the `N0 x k0` base submatrix frozen until convergence (up to `--freeze-steps 200000` or stagnation), restore the best frozen matrix before unfreezing, and run a multi-threaded portfolio where independent worker threads race to `0` uncovered tuples across three strategies: 50% breakout-weighted focused tabu (`tid % 2 == 1`), 25% unweighted Nurmela focused tabu (`tabu-n2004`, `tid % 4 == 0`), and 25% focused tabu with periodic simulated-annealing acceptance moves (`sa-cgmc2003`, `tid % 4 == 2`), all with best-basin anti-melt restoration.
2. **Iterative Row-Deletion Post-Optimization (`reduce` / `--auto-reduce`, `postop-nck2013`):** Compute each row's unique `t`-tuple coverage loss, delete a lowest-loss row (diversified across worker threads), and repair all uncovered `t`-tuples using the same portfolio, repeating `N -> N - 1` until stalling.

## Built from:

All arrays start from verified, non-withdrawn arrays in `table/arrays/`, each constructed by Craig Vander Galien:

1. **`table/arrays/CA_297_4_27_3.txt`** (`vandergalien-vetted-a-2026-12`, entered 2026-12-08, `builds_on`: `group-ms2005`, SHA-256 `fb4d6c90226a519698f3d70e7e70ab32c60681639266b2af6645533c441dfcb5`) — root base for `CA_307_4_28_3.txt`, chained to `CA_313_4_29_3.txt` (via intermediate `CA(308; 4, 28, 3)`) and `CA_327_4_30_3.txt` (via intermediate `CA(316; 4, 29, 3)`).
2. **`table/arrays/CA_336_4_38_3.txt`** (`vandergalien-vetted-a-2026-12`, entered 2026-12-08, `builds_on`: `group-ms2005;cyclotomy-c2010`, SHA-256 `95cad20768edd0923c052feae9755360114a2cc577730e8d075e2559bcab9e30`) — root base for `CA_381_4_39_3.txt`, chained to `CA_384_4_40_3.txt` (via intermediate `CA(382; 4, 39, 3)`).
3. **`table/arrays/CA_390_4_44_3.txt`** (`vandergalien-vetted-a-2026-12`, entered 2026-12-08, `builds_on`: `group-ms2005;cyclotomy-c2010`, SHA-256 `c06da10ac914045ee0de0cc4b26eb763f41aca8ef0c8bce8a859208b1b7d0234`) — root base for `CA_408_4_45_3.txt`, chained to `CA_432_4_46_3.txt`.
4. **`table/arrays/CA_444_4_50_3.txt`** (`vandergalien-vetted-a-2026-12`, entered 2026-12-08, `builds_on`: `group-ms2005;cyclotomy-c2010`, SHA-256 `e591a333f0f73284ebce8512ec98b7289c4e869627ce98b8748885122ee946ae`) — root base for `CA_461_4_51_3.txt`, chained successively to `CA_479_4_52_3.txt`, `CA_489_4_53_3.txt`, and `CA_494_4_54_3.txt`.
5. **`table/arrays/CA_978_5_25_3.txt`** (`vandergalien-vetted-a-2026-12`, entered 2026-12-08, `builds_on`: `group-ms2005;postop-nck2013`, SHA-256 `3acd0bca555137fb366b33a1aa7fefc482ca699d6387aea0c5c2924675538ef2`) — root base for `CA_1238_5_26_3.txt`, chained to `CA_1362_5_27_3.txt` (via intermediate `CA(1247; 5, 26, 3)`).
6. **`table/arrays/CA_292_6_21_2.txt`** (`vandergalien-orbit-t4-t6-2026-12`, entered 2026-12-06, `builds_on`: `group-ms2005;postop-nck2013;tabu-n2004`, SHA-256 `c7f2ba0350e2c19397782a6aeaa59d8f3e705a845d4f3425d8c60f47f7dfcdd3`) — base for `CA_309_6_22_2.txt`.

## Program:

Both source files are included in this submission directory:

- `programs/ca_hunter.cpp` — multi-threaded C++20 solver (`clang++ -O3 -mcpu=native -std=c++20 -pthread -o ca_hunter submissions/connochie-2026-12/programs/ca_hunter.cpp`, or `g++ -O3 -march=native -std=c++20 -pthread ...` on x86_64/Linux).
- `programs/verify_indep.cpp` — independent brute-force verifier (`clang++ -O3 -std=c++20 -o verify_indep submissions/connochie-2026-12/programs/verify_indep.cpp`).

Runs were performed on an Apple M4 (10 cores, 16 GB RAM, Apple Clang 21.0.0).

### Reproducibility Notes

- **Multi-threaded non-determinism:** Worker threads use deterministic per-thread seeds derived from `--seed`, but race independently on an atomic `stop_flag` under wall-clock limits (`--secs`, `--reduce-secs`). Re-running these commands will not necessarily reproduce byte-identical arrays across machines or thread schedules, though it reliably yields valid covering arrays of comparable sizes.
- **Intermediate arrays:** `ca_hunter` writes every intermediate size `N` to `--out` as `--auto-reduce` steps down `N -> N - 1`, so intermediate bases (`CA_308_4_28_3.txt`, `CA_316_4_29_3.txt`, `CA_382_4_39_3.txt`, `CA_1247_5_26_3.txt`) are generated directly by the preceding command in each chain.
- **Solver revision note:** The bundled `programs/ca_hunter.cpp` is the final tuned revision used for the `k=39..40`, `k=45..46`, `k=51..54`, `k=26..27` chains and final deep reductions (`CA_307`, `CA_313`, `CA_327`, `CA_309`). The earlier initial stages of the `k=28..30` and `k=22` chains (up to `CA_308`, `CA_316`, `CA_328`, `CA_310`) ran on an immediately preceding revision with 25% breakout-weighted threads (instead of 50%) and 1024-step timer checks (instead of 64-step).

### Commands, Seeds, and Settings

```bash
# t=4, v=3, k=28..30 chain from CA_297_4_27_3.txt
./ca_hunter extend --t 4 --v 3 --k 28 --n 335 --base table/arrays/CA_297_4_27_3.txt --threads 10 --secs 15 --freeze-steps 200000 --seed 20261211 --out out
./ca_hunter reduce --t 4 --v 3 --k 28 --base out/CA_335_4_28_3.txt --threads 10 --reduce-secs 15 --seed 20261211 --out out          # -> CA_308_4_28_3.txt
./ca_hunter reduce --t 4 --v 3 --k 28 --base out/CA_308_4_28_3.txt --threads 10 --reduce-secs 35 --seed 9928 --out out              # -> CA_307_4_28_3.txt
./ca_hunter extend --t 4 --v 3 --k 29 --n 335 --base out/CA_308_4_28_3.txt --threads 10 --secs 30 --reduce-secs 20 --freeze-steps 200000 --seed 1029 --auto-reduce --out out  # -> CA_316_4_29_3.txt
./ca_hunter reduce --t 4 --v 3 --k 29 --base out/CA_316_4_29_3.txt --threads 10 --reduce-secs 45 --seed 5029 --out out              # -> CA_313_4_29_3.txt
./ca_hunter extend --t 4 --v 3 --k 30 --n 335 --base out/CA_316_4_29_3.txt --threads 10 --secs 30 --reduce-secs 20 --freeze-steps 200000 --seed 1030 --auto-reduce --out out  # -> CA_328_4_30_3.txt
./ca_hunter reduce --t 4 --v 3 --k 30 --base out/CA_328_4_30_3.txt --threads 10 --reduce-secs 60 --seed 99930 --out out             # -> CA_327_4_30_3.txt

# t=4, v=3, k=39..40 chain from CA_336_4_38_3.txt
./ca_hunter extend --t 4 --v 3 --k 39 --n 389 --base table/arrays/CA_336_4_38_3.txt --threads 8 --secs 45 --reduce-secs 15 --freeze-steps 200000 --seed 7039 --auto-reduce --out out  # -> CA_383_4_39_3.txt
./ca_hunter reduce --t 4 --v 3 --k 39 --base out/CA_383_4_39_3.txt --threads 8 --reduce-secs 45 --seed 39001 --out out              # -> CA_382_4_39_3.txt
./ca_hunter reduce --t 4 --v 3 --k 39 --base out/CA_382_4_39_3.txt --threads 8 --reduce-secs 60 --seed 99939 --out out              # -> CA_381_4_39_3.txt
./ca_hunter extend --t 4 --v 3 --k 40 --n 389 --base out/CA_382_4_39_3.txt --threads 8 --secs 45 --reduce-secs 20 --freeze-steps 200000 --seed 40040 --auto-reduce --out out  # -> CA_385_4_40_3.txt
./ca_hunter reduce --t 4 --v 3 --k 40 --base out/CA_385_4_40_3.txt --threads 8 --reduce-secs 45 --seed 77401 --out out              # -> CA_384_4_40_3.txt

# t=4, v=3, k=45..46 chain from CA_390_4_44_3.txt
./ca_hunter extend --t 4 --v 3 --k 45 --n 440 --base table/arrays/CA_390_4_44_3.txt --threads 6 --secs 60 --reduce-secs 25 --freeze-steps 200000 --seed 45001 --auto-reduce --out out  # -> CA_418_4_45_3.txt
./ca_hunter reduce --t 4 --v 3 --k 45 --base out/CA_418_4_45_3.txt --threads 6 --reduce-secs 40 --seed 45111 --out out              # -> CA_408_4_45_3.txt
./ca_hunter extend --t 4 --v 3 --k 46 --n 440 --base out/CA_408_4_45_3.txt --threads 6 --secs 50 --reduce-secs 20 --freeze-steps 200000 --seed 46046 --auto-reduce --out out  # -> CA_434_4_46_3.txt
./ca_hunter reduce --t 4 --v 3 --k 46 --base out/CA_434_4_46_3.txt --threads 8 --reduce-secs 110 --seed 88461 --out out             # -> CA_432_4_46_3.txt

# t=4, v=3, k=51..54 chain from CA_444_4_50_3.txt
./ca_hunter extend --t 4 --v 3 --k 51 --n 487 --base table/arrays/CA_444_4_50_3.txt --threads 6 --secs 60 --reduce-secs 20 --freeze-steps 200000 --seed 51001 --auto-reduce --out out  # -> CA_461_4_51_3.txt
./ca_hunter extend --t 4 --v 3 --k 52 --n 492 --base out/CA_461_4_51_3.txt --threads 6 --secs 50 --reduce-secs 20 --freeze-steps 200000 --seed 51052 --auto-reduce --out out  # -> CA_479_4_52_3.txt
./ca_hunter extend --t 4 --v 3 --k 53 --n 496 --base out/CA_479_4_52_3.txt --threads 6 --secs 50 --reduce-secs 20 --freeze-steps 200000 --seed 51053 --auto-reduce --out out  # -> CA_489_4_53_3.txt
./ca_hunter extend --t 4 --v 3 --k 54 --n 497 --base out/CA_489_4_53_3.txt --threads 6 --secs 90 --reduce-secs 20 --freeze-steps 200000 --seed 77541 --auto-reduce --out out  # -> CA_495_4_54_3.txt
./ca_hunter reduce --t 4 --v 3 --k 54 --base out/CA_495_4_54_3.txt --threads 8 --reduce-secs 110 --seed 88541 --out out             # -> CA_494_4_54_3.txt

# t=5, v=3, k=26..27 chain from CA_978_5_25_3.txt
./ca_hunter extend --t 5 --v 3 --k 26 --n 1352 --base table/arrays/CA_978_5_25_3.txt --threads 6 --secs 45 --reduce-secs 15 --freeze-steps 200000 --seed 8026 --auto-reduce --out out   # -> CA_1256_5_26_3.txt
./ca_hunter reduce --t 5 --v 3 --k 26 --base out/CA_1256_5_26_3.txt --threads 6 --reduce-secs 45 --seed 26001 --out out             # -> CA_1247_5_26_3.txt
./ca_hunter reduce --t 5 --v 3 --k 26 --base out/CA_1247_5_26_3.txt --threads 6 --reduce-secs 60 --seed 77261 --out out             # -> CA_1246_5_26_3.txt
./ca_hunter reduce --t 5 --v 3 --k 26 --base out/CA_1246_5_26_3.txt --threads 8 --reduce-secs 130 --seed 88261 --out out            # -> CA_1238_5_26_3.txt
./ca_hunter extend --t 5 --v 3 --k 27 --n 1391 --base out/CA_1247_5_26_3.txt --threads 6 --secs 60 --reduce-secs 25 --freeze-steps 200000 --seed 27027 --auto-reduce --out out  # -> CA_1371_5_27_3.txt
./ca_hunter reduce --t 5 --v 3 --k 27 --base out/CA_1371_5_27_3.txt --threads 6 --reduce-secs 60 --seed 99927 --out out             # -> CA_1364_5_27_3.txt
./ca_hunter reduce --t 5 --v 3 --k 27 --base out/CA_1364_5_27_3.txt --threads 6 --reduce-secs 50 --seed 77271 --out out             # -> CA_1362_5_27_3.txt

# t=6, v=2, k=22 from CA_292_6_21_2.txt
./ca_hunter extend --t 6 --v 2 --k 22 --n 329 --base table/arrays/CA_292_6_21_2.txt --threads 10 --secs 20 --freeze-steps 200000 --seed 20261211 --out out
./ca_hunter reduce --t 6 --v 2 --k 22 --base out/CA_329_6_22_2.txt --threads 10 --reduce-secs 20 --seed 20261211 --out out          # -> CA_314_6_22_2.txt
./ca_hunter reduce --t 6 --v 2 --k 22 --base out/CA_314_6_22_2.txt --threads 10 --reduce-secs 45 --seed 20261213 --out out          # -> CA_310_6_22_2.txt
./ca_hunter reduce --t 6 --v 2 --k 22 --base out/CA_310_6_22_2.txt --threads 8 --reduce-secs 60 --seed 22002 --out out              # -> CA_309_6_22_2.txt
```

### Exact Verification

All 14 arrays were checked exhaustively across all `C(k, t)` column `t`-sets and all `v^t` tuples using three independent checkers (`ca_verify.c`, `ca_verify.py`, and `programs/verify_indep.cpp`), as well as `python3 tools/check_submission.py submissions/connochie-2026-12`.
