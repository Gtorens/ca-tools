# How these arrays were built

AI tools used: yes (Google Antigravity assisted with search orchestration, solver scripts, and packaging).

Construction: Tabu search (Nurmela 2004), column extension at fixed N (Torres-Jimenez, Acevedo-Juarez and Avila-George 2021), and row-deletion post-optimization (Nayeri, Colbourn and Konjevod 2013).

Built from:
- Random start for CA(42; 2, 8, 6).
- Table array CA_28_2_24_4.txt (recursive Bose construction, Christopher Smolen) for CA(30; 2, 30, 4) and CA(32; 2, 37, 4).
- Table array CA_55_2_55_5.txt (frozen-core extension of recursive Bose PCA, Christopher Smolen) for CA(56; 2, 60, 5).
- Table array CA_37_2_72_4.txt (frozen-core extension of PCA direct product, Christopher Smolen) for CA(36; 2, 66, 4).
- Table array CA_120_2_80_8.txt (recursive Bose construction, Christopher Smolen) for CA(124; 2, 81, 8).
- Table array CA_160_2_100_9.txt (recursive Bose construction, Christopher Smolen) for CA(162; 2, 101, 9).
No Torres-Jimenez array or withdrawn array was used as an ingredient or start.

Program:
1. `tools/own_arrays/ext2.c` (at `ca-tools` commit `2be5ad6`, compiled with `-O3`):
   - `FIXC=6 SAT=0 TENURE=3 STAG=50000 NEWCOLTRY=20 ./ext2 42 8 6 107 18 pref - 4` -> CA(42; 2, 8, 6)
   - `FIXC=0 SAT=0 TENURE=5 STAG=30000 NEWCOLTRY=30 ./ext2 30 30 4 4003 25 pref CA_28_2_24_4.txt 24` -> CA(30; 2, 30, 4)
   - `FIXC=0 SAT=0 TENURE=3 STAG=30000 NEWCOLTRY=30 ./ext2 32 37 4 5001 20 pref CA_30_2_30_4.txt 30` -> CA(32; 2, 37, 4)
   - `FIXC=0 SAT=0 TENURE=3 STAG=30000 NEWCOLTRY=30 ./ext2 56 60 5 7001 20 pref CA_55_2_55_5.txt 55` -> CA(56; 2, 60, 5)
   - `FIXC=0 SAT=0 TENURE=4 STAG=40000 NEWCOLTRY=30 ./ext2 124 98 8 8001 20 pref CA_120_2_80_8.txt 80` -> CA(124; 2, 81, 8)
   - `FIXC=0 SAT=0 TENURE=4 STAG=40000 NEWCOLTRY=30 ./ext2 162 120 9 8001 20 pref CA_160_2_100_9.txt 100` -> CA(162; 2, 101, 9)
2. `programs/tabu_general.c` in this submission folder (`cc -O3 -pthread -o tabu_general programs/tabu_general.c`), cutting `table/arrays/CA_37_2_72_4.txt` to its first 66 columns (`cut_66.txt`):
   - `./tabu_general 37 2 66 4 9001 25 8 pref -tenure 3 -stag 15000 -i cut_66.txt -d 36` (thread 3 with derived seed `4243577` produced `CA_36_2_66_4.txt`).

All arrays were verified in full using `ca_verify.c`.
