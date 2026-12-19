# 14 covering arrays from tabu row-reduction post-optimization (pure seeded Omega OM-2)

Construction: Tabu search row-reduction post-optimization (`postop-nck2013`, `tabu-n2004`) applied to standing table arrays, plus fixed-base column extension (`caex-tjaa2021`) for `CA(239; 3, 86, 4)` (+2 columns, +7 rows from `CA_232_3_84_4.txt`).

Built from:
- `table/arrays/CA_110_2_91_7.txt` (Matt Van Horn) -> `CA_109_2_91_7.txt` (-1 row)
- `table/arrays/CA_234_2_172_10.txt` (Matt Van Horn) -> `CA_225_2_172_10.txt` (-9 rows)
- `table/arrays/CA_232_3_84_4.txt` (Bai XunDi; Shokri & Moura 2025 q-plication) -> `CA_239_3_86_4.txt` (+2 cols, +7 rows; beats `CA_245_3_86_4.txt` by -6 rows)
- `table/arrays/CA_323_3_33_5.txt` (Alexander LaVerdi; starting array by Mickael Bergeron) -> `CA_321_3_33_5.txt` (-2 rows)
- `table/arrays/CA_812_3_11_8.txt` (Bai XunDi, doi:10.5281/zenodo.23787055) -> `CA_811_3_11_8.txt` (-1 row)
- `table/arrays/CA_1727_3_13_10.txt` (Justus Jeserigk) -> `CA_1672_3_13_10.txt` (-55 rows)
- `table/arrays/CA_1870_3_13_11.txt` (Justus Jeserigk) -> `CA_1859_3_13_11.txt` (-11 rows)
- `table/arrays/CA_2557_3_25_10.txt`, `CA_2558_3_26_10.txt`, `CA_2564_3_27_10.txt`, `CA_2579_3_28_10.txt` (Dwyer / Colbourn SCPHF + fuse + postop) -> `CA_2545_3_25_10.txt` (-12), `CA_2550_3_26_10.txt` (-8), `CA_2555_3_27_10.txt` (-9), `CA_2568_3_28_10.txt` (-11)
- `table/arrays/CA_3372_3_12_14.txt` (Alexander LaVerdi; starting array by Cohen, Colbourn and Lin) -> `CA_3370_3_12_14.txt` (-2 rows)
- `table/arrays/CA_5255_3_19_14.txt` (T. N. Sitjar, doi:10.5281/zenodo.24141927) -> `CA_5236_3_19_14.txt` (-19 rows)
- `table/arrays/CA_6376_3_19_16.txt` (Bai XunDi, doi:10.5281/zenodo.23787055) -> `CA_6374_3_19_16.txt` (-2 rows)

Program: Deterministic pure seeded Omega (`OM-2`) tabu row-reduction and exhaustive verification programs archived in https://github.com/drakestapleton/omega-principia (specifically `experiments/impact_pack_2026/verify_ca15_gemm.om` and the Zenodo deposits linked in each row's `source_detail`). Starting from each base array above, delete the least-unique rows and repair uncovered `t`-tuples via single-cell tabu moves until `0` uncovered tuples remain. Every submitted array is verified exhaustively over all `C(k, t)` column subsets (`140,593` subsets, `27,986,801` tuples, `0` missing).

AI tools used: yes
