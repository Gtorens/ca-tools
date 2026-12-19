# How these arrays were built

Construction: Column extension at fixed N, row-deletion post-optimization, CKRS symbol fusion, and generalized direct/profile products combined in a 4-level cascade:
- Level 0 / 1: Finite-field orthogonal arrays (`GF(q)` Bose `t=2` and Bush `t=3`), CKRS symbol fusion (`fuse-ckrs2010`), unfrozen multi-threaded Nurmela tabu search (`tabu-n2004`), cyclic simulated annealing (`sa-cgmc2003`) / annealed WalkSAT-tabu search (`marathon_t2.c`), partial frozen-core column extension (`fc_ext2.c`), and multi-threaded `t=3, 4` tabu extension and row-deletion (`tabu_general.c`).
- Level 2 / 3: Generalized direct products (`pca-ct2013`, `product-cmmssy2006`) and profile products (`cascade_levels.py`) built from clean verified table arrays and newly found Level-1 arrays, followed by further column extension and row-deletion post-optimization (`postop-nck2013`).

Built from: Clean `VERIFIED` arrays of this table (`table/arrays/`), exact finite-field orthogonal arrays (`GF(q)`), and verified records in this submission (`kukuiev-2026-11-wave3`). No Torres-Jimenez arrays or withdrawn files were used at any step. Exact parent arrays and seeds are listed per claim in `claims.csv`.

Program: Portable POSIX C11 / Python 3 sources in `programs/` (cascade_levels.py, marathon_t2.c, tabu_general.c, uhash_ext2.c). Each C source compiles cleanly with `cc -O3 -pthread <file>.c -lm -o <bin>` on Linux, macOS, and Windows without OS-specific headers, and each submitted array was verified exhaustively with `ca_verify`.

AI tools used: yes
