# How this array was built

Construction: Row-deletion post-optimization (`postop-nck2013`) using simulated annealing (`sa-cgmc2003`) with tabu repair (`tabu-n2004`). Starting from the verified table array `CA(78; 3, 29, 3)` (`table/arrays/CA_78_3_29_3.txt`, PR #122 by Oleksii Kukuiev), the search drops one row to `N = 77` and repairs all uncovered 3-way interactions over `v = 3` across all 3,654 column triples.

Built from: Clean `VERIFIED` table array `table/arrays/CA_78_3_29_3.txt` (PR #122, Oleksii Kukuiev, built from Christopher Smolen's `CA(75; 3, 28, 3)`). No Torres-Jimenez arrays or withdrawn files were used at any step.

Program: Portable C99 source in `programs/ca_tabu.c`. Compiles cleanly with `cc -O3 -o ca_tabu programs/ca_tabu.c -lm`. Exact command:

```sh
./ca_tabu 77 3 29 3 600 8203645 CA_77_3_29_3.txt --init table/arrays/CA_78_3_29_3.txt
```

This reached `uncov = 0` in 0.74 seconds (restart 1, 76,853 iterations) and was exhaustively verified on all 3,654 column triples (`98,658` tuples) by both the official `ca_verify` C checker and an independent Python verifier.

AI tools used: yes
