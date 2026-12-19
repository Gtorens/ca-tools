# Covering array CA(2864; 3, 15, 12) from tabu row-reduction post-optimization (pure seeded Omega OM-2)

Construction: Tabu search row-reduction post-optimization (`postop-nck2013`, `tabu-n2004`) applied in two deterministic stages starting from Justus Jeserigk's table array `CA_2912_3_15_12.txt` (PR #91), removing 48 rows total (`2912 -> 2898 -> 2864`; -33 rows below Craig Vander Galien's PR #191 `CA_2897_3_15_12.txt`).

Built from:
- `table/arrays/CA_2912_3_15_12.txt` (Justus Jeserigk, PR #91; closed-form coset-lift refinement of CKRS Lemma 3.3 over Bush OA in GF(13)) -> intermediate `CA_2898_3_15_12.txt` (-14 rows, archived at https://doi.org/10.5281/zenodo.24771241) -> `CA_2864_3_15_12.txt` (-34 further rows, -48 rows total, archived at https://doi.org/10.5281/zenodo.24909567).

Program: Deterministic pure seeded Omega (`OM-2`) incremental `O(91)` missing-tuple tabu row-reduction and exhaustive verification program archived in https://github.com/drakestapleton/omega-principia (`experiments/impact_pack_2026/phase6_reclaim_hunt.om`, SHA-256 `3b9fe02a2d18060f7a2d0eaa7e4d85761feb92c67a14d5eca89b710f5f14d4dd`, and Zenodo deposit https://doi.org/10.5281/zenodo.24909567). Starting from the base array above, delete the least-unique rows and repair uncovered 3-tuples via single-cell tabu moves until `0` uncovered tuples remain. The submitted array is verified exhaustively over all `C(15, 3) = 455` column subsets and `455 * 12^3 = 786,240` 3-tuples (`0` missing).

AI tools used: yes
