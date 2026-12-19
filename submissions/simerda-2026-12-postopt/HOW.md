# How these arrays were built

Author: Filip Šimerda

Construction: post-optimization of existing covering arrays by row elimination. Each run deletes rows that no t-tuple depends on (randomized post-optimization of Nayeri, Colbourn and Konjevod 2013), moving uniquely covered tuples into free cells of other rows first. When that stalls, a row is deleted anyway and the uncovered tuples are repaired by a tabu search on single cells (Nurmela 2004). The batch version (`nck_batch.c`) handles several target rows per round and alternates the row order (free cells, random, unique tuples). The multi version (`nck_multi.c`) tries to delete several rows per round and rolls back on failure. For CA(7066; 4, 40, 6) the starting array comes from a covering perfect hash family: the certificate `table/certificates/CPHF_3_49_7_4.txt` (Katsutoshi Hashimoto 2026, doi:10.5281/zenodo.24707785) expanded by the affine rule gives CA(7189; 4, 49, 7) (same sha256 as the table row, 9c77e7ed...), fusing one symbol gives CA(7187; 4, 49, 6), and the first 40 columns of that are post-optimized.

Built from:
- `CA_2912_3_15_12.txt` (table row, Justus Jeserigk) -> `CA_2873_3_15_12.txt`
- `CA_99187_4_19_14.txt.gz` (table row, Craig Vander Galien, from a parent array by Justus Jeserigk) -> `CA_98991_4_19_14.txt`
- `CA_76288_4_18_14.txt.gz` (table row, Justus Jeserigk) -> `CA_75878_4_18_14.txt`
- `CA_80640_4_18_15.txt.gz` (table row, Justus Jeserigk) -> `CA_80517_4_18_15.txt`
- `table/certificates/CPHF_3_49_7_4.txt` (Katsutoshi Hashimoto, doi:10.5281/zenodo.24707785) -> CA(7189; 4, 49, 7) -> CA(7187; 4, 49, 6) -> `CA_7066_4_40_6.txt`

No withdrawn array was used.

Program:
`programs/` in this folder. Compile with `cc -O3 -march=native -o nck nck_X.c -lm`. Unzip a `.gz` start first (`gunzip -c table/arrays/<file>.gz > <file>`). Every run is bounded by wall-clock time (`-T`), so a rerun ends at a slightly different N. Each file is the last version of the tool; the earlier stages of a chain ran earlier versions of the same file.

CA(2873; 3, 15, 12), `nck_batch.c`:
```sh
./nck -i CA_2912_3_15_12.txt -t 3 -v 12 -o c0 -m both -T 1200 -R 120 -s 11          # 2904
./nck -i CA_2904_3_15_12.txt -t 3 -v 12 -o o2 -m nck -T 40 -O 2 -G 2 -s 5 -S 1000000                # 2899
./nck -i CA_2899_3_15_12.txt -t 3 -v 12 -o c0b -m nck -T 1800 -O 2 -G 2 -s 21 -S 100000000          # 2890
./nck -i CA_2890_3_15_12.txt -t 3 -v 12 -o c0c -m nck -T 1500 -O 2 -G 2 -B 4 -s 101 -S 100000000    # 2884 on the way
./nck -i CA_2884_3_15_12.txt -t 3 -v 12 -o c0e -m nck -T 3600 -O 2 -G 2 -B 8 -s 103 -S 100000000    # 2873
```

CA(98991; 4, 19, 14), `nck_batch.c`:
```sh
./nck -i CA_99187_4_19_14.txt -t 4 -v 14 -o c11 -m nck -T 1500 -s 12                                # 99172 taken on
./nck -i CA_99172_4_19_14.txt -t 4 -v 14 -o c11b -m nck -T 3000 -O 2 -G 2 -s 31 -S 100000000 -W 120 # 99139
./nck -i CA_99139_4_19_14.txt -t 4 -v 14 -o c11w -m nck -T 50 -O 2 -G 2 -B 16 -s 43 -S 100000000    # 99125
./nck -i CA_99125_4_19_14.txt -t 4 -v 14 -o c11c -m nck -T 4200 -O 2 -G 2 -B 64 -s 51 -S 100000000 -W 90   # 98991
```

CA(75878; 4, 18, 14), `nck_multi.c`:
```sh
./nck -i CA_76288_4_18_14.txt -t 4 -v 14 -o t1_m3 -m mck -M 64 -W 60 -T 2700 -S 100000 -s 3   # 76117
./nck -i CA_76117_4_18_14.txt -t 4 -v 14 -o t1_b -m del -R 120 -n 40 -T 2400 -s 6         # 76114
./nck -i CA_76114_4_18_14.txt -t 4 -v 14 -o t1_b2 -m del -R 120 -n 40 -W 120 -T 2400 -s 8   # 75949
./nck -i CA_75949_4_18_14.txt -t 4 -v 14 -o t1_b3 -m del -R 120 -n 40 -W 120 -T 840 -s 11   # 75902
./nck -i CA_75902_4_18_14.txt -t 4 -v 14 -o t1_b4 -m del -R 120 -n 40 -W 120 -T 540 -s 14   # 75878
```

CA(80517; 4, 18, 15), `nck_del.c`:
```sh
./nck -i CA_80640_4_18_15.txt -t 4 -v 15 -o c2 -m del -T 1500 -R 120 -n 3 -s 3            # 80594
./nck -i CA_80594_4_18_15.txt -t 4 -v 15 -o c2b -m del -T 3600 -R 120 -n 5 -s 5 -W 120    # 80517
```

CA(7066; 4, 40, 6), `expand_cphf.py`, `tools/cphf/fuse2.c` of ca-tools and `nck_del.c`:
```sh
python3 expand_cphf.py table/certificates/CPHF_3_49_7_4.txt 7 4 CA_7189_4_49_7.txt
cc -O2 -o fuse2 tools/cphf/fuse2.c
./fuse2 6 4 2000 1 CA_7187_4_49_6.txt < CA_7189_4_49_7.txt
./nck -i CA_7187_4_49_6.txt -t 4 -v 6 -k 40 -o v6k40 -m both -T 3000 -R 120 -s 11        # 7168
./nck -i CA_7168_4_40_6.txt -t 4 -v 6 -o v6k40b -m both -T 4200 -R 120 -s 31 -W 150       # 7066
```

AI tools used: yes
