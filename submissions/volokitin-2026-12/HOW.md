# volokitin-2026-12: Two covering arrays below the table (t=4, v=3, k=19 and t=5, v=2, k=17)

AI tools used: yes

## Summary of New Records (Baseline: `chrispbsmolen/ca-tools@main`, commit `9a4b533f5c9d19ce590705a0095f798614c9789d`, 2026-12-10)

| Array | Previous Table Best (`ca_frame.csv` / `derived.csv`) | New Size `N` | Improvement | SHA-256 |
| --- | --- | --- | --- | --- |
| `CA_261_4_19_3.txt` | `271` (`k=20`, CITED, Colbourn 2024-11 / CPHF 3-stage) | **261** | **-10 rows** | `bab0f5b0491ed489812ecd259dc56baf99235e0b567a3543876c91ff92faebbc` |
| `CA_94_5_17_2.txt` | `98` (`k=17`, VERIFIED 2026-11-10, `CA_98_5_17_2.txt`) | **94** | **-4 rows** | `f981197d9cba46ce826fb0cb856a19c5801c43eb5eec01f472aedfdf038cca9b` |

## Construction:

Both arrays were constructed in two stages from existing verified table arrays:

1. **Column Extension (`extend`, `caex-tjaa2021`):** Copy the `N0 x k0` starting array into the top-left of an `N x (k0 + 1)` matrix, greedily initialize the new column `k0` on rows `0..N0` and the `N - N0` extra rows to maximize newly covered `t`-tuples, freeze the starting array entries for the first `1000` moves, then unfreeze all entries and run a 24-thread hybrid of Nurmela focused tabu search (K. J. Nurmela, 2004, `tabu-n2004`), breakout-weighted tabu search, and simulated annealing (M. B. Cohen et al., 2003, `sa-cgmc2003`).
2. **Iterative Row-Deletion Post-Optimization (`--auto-reduce`, `postop-nck2013`):** Compute each row's unique `t`-tuple coverage count, delete a lowest-loss row (diversified across worker threads), and repair all uncovered `t`-tuples using the same Nurmela focused tabu / simulated annealing search (P. Nayeri, C. J. Colbourn, G. Konjevod, 2013), repeating `N -> N - 1` until stalling.

## Built from:

Both arrays start from verified, non-withdrawn arrays in `table/arrays/`:

1. **`CA_258_4_18_3.txt`** (`table/arrays/CA_258_4_18_3.txt`) — used to build `CA(261; 4, 19, 3)` (`CA_261_4_19_3.txt`).
   - Author / submission: Craig Vander Galien (`vandergalien-orbit-t4-t6-2026-12`, entered 2026-12-06)
   - SHA-256: `2ddfcf15e4ecd041360a9a3b923c64299a3c54dec3f3476c972e5b6916104378`
   - Starting `builds_on`: `group-ms2005`

2. **`CA_84_5_16_2.txt`** (`table/arrays/CA_84_5_16_2.txt`) — used to build `CA(94; 5, 17, 2)` (`CA_94_5_17_2.txt`).
   - Author / submission: Christopher Smolen (`smolen-2026-12-t5-signed-orbit`, entered 2026-12-05)
   - SHA-256: `bd79c908da9b968d7f19b96d2bfbe8ef927d2e77aa054db814407e77da72bc5a`
   - Starting `builds_on`: `group-ms2005` (signed-orbit CP-SAT recipe at `submissions/smolen-2026-12-t5-signed-orbit/programs`)

## Program:

Custom multi-threaded Rust solver `ca_hunter` compiled with `rustc 1.93.1` (`--release`, `lto = "fat"`), run on 24 threads on an Intel Core i7-13700K.

### Exact Commands, Seeds, and Settings

```powershell
# 1) CA(261; 4, 19, 3): solved N=270 in 12.66s, then auto-reduced 270 -> 261 (~2.5s total)
ca_hunter extend --t 4 --v 3 --k 19 --n 270 --base table/arrays/CA_258_4_18_3.txt --threads 24 --secs 120 --freeze-steps 1000 --seed 20261210 --auto-reduce --out records/T03

# 2) CA(94; 5, 17, 2): solved N=97 in 0.25s, then auto-reduced 97 -> 96 -> 95 -> 94 (~0.75s total)
ca_hunter extend --t 5 --v 2 --k 17 --n 97 --base table/arrays/CA_84_5_16_2.txt --threads 24 --secs 120 --freeze-steps 1000 --seed 20261210 --auto-reduce --out records/T05a
```

Key search parameters: `--threads 24`, `--secs 120` per stage, `--freeze-steps 1000` (initial column-extension freeze of base entries), `--seed 20261210`, `--auto-reduce` (iterative minimum-unique-loss row deletion + Nurmela focused tabu / SA repair).

### Exact Verification

Both arrays were verified exhaustively across all `C(k, t)` column `t`-sets and all `v^t` tuples using both `ca_verify.py` and an independent exhaustive Python/NumPy checker:

```text
$ python ca_verify.py CA_261_4_19_3.txt 4 3
VERIFIED: CA(N=261; t=4, k=19, v=3)

$ python ca_verify.py CA_94_5_17_2.txt 5 2
VERIFIED: CA(N=94; t=5, k=17, v=2)
```
