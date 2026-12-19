# How these arrays were built

AI tools used: yes (Google Antigravity assisted with solver design, sweep orchestration, and packaging).

Construction: Frozen-core and full-matrix multi-threaded Nurmela-style tabu search column extension at fixed N (Nurmela 2004; Torres-Jimenez, Acevedo-Juarez and Avila-George 2021).

Built from:
- Table array `CA_120_2_80_8.txt` (`CA(120; 2, 80, v)`, Christopher Smolen, verified table row).
- Table array `CA_135_2_99_8.txt` (`CA(135; 2, 99, v)`, Christopher Smolen, verified table row).
- Table array `CA_160_2_100_9.txt` (`CA(160; 2, 100, v)`, Christopher Smolen, verified table row).
- Table array `CA_225_2_170_10.txt` (`CA(225; 2, 170, v)`, Alexander LaVerdi, verified table row).
- Table array `CA_238_2_1000_9.txt` (`CA(238; 2, 1000, v)`, Christopher Smolen, verified table row).
- Table array `CA_240_2_144_11.txt` (`CA(240; 2, 144, v)`, Christopher Smolen, verified table row).
- Table array `CA_336_2_196_13.txt` (`CA(336; 2, 196, v)`, Christopher Smolen, verified table row).
- Table array `CA_373_2_251_13.txt` (`CA(373; 2, 251, v)`, Christopher Smolen, verified table row).
- Table array `CA_528_2_323_16.txt` (`CA(528; 2, 323, v)`, Christopher Smolen, verified table row).
- Table array `CA_560_2_361_16.txt` (`CA(560; 2, 361, v)`, Christopher Smolen, verified table row).
- Table array `CA_702_2_441_18.txt` (`CA(702; 2, 441, v)`, Christopher Smolen, verified table row).
- Table array `CA_720_2_400_19.txt` (`CA(720; 2, 400, v)`, Christopher Smolen, verified table row).
No Torres-Jimenez array or withdrawn array was used as an ingredient or start.

Program:
`programs/fc_ext2.c` in this submission folder (`cc -O3 -pthread -o fc_ext2 programs/fc_ext2.c`):
```sh
cc -O3 -pthread -o fc_ext2 programs/fc_ext2.c
./fc_ext2 127 82 8 <base_seed> 25 8 out table/arrays/CA_120_2_80_8.txt 80 80 16  # thread seed 923282691 -> CA_127_2_82_8.txt
./fc_ext2 137 102 8 <base_seed> 25 8 out table/arrays/CA_135_2_99_8.txt 99 99 16  # thread seed 920275990 -> CA_137_2_102_8.txt
./fc_ext2 139 103 8 <base_seed> 25 8 out table/arrays/CA_135_2_99_8.txt 99 99 16  # thread seed 919275989 -> CA_139_2_103_8.txt
./fc_ext2 165 102 9 <base_seed> 25 8 out table/arrays/CA_160_2_100_9.txt 100 100 16  # thread seed 923282722 -> CA_165_2_102_9.txt
./fc_ext2 240 1024 9 <base_seed> 25 8 out table/arrays/CA_238_2_1000_9.txt 1000 30 16  # thread seed 922276301 -> CA_240_2_1024_9.txt
./fc_ext2 228 171 10 <base_seed> 25 8 out table/arrays/CA_225_2_170_10.txt 170 170 16  # thread seed 925276399 -> CA_228_2_171_10.txt
./fc_ext2 244 145 11 <base_seed> 25 8 out table/arrays/CA_240_2_144_11.txt 144 144 16  # thread seed 919276498 -> CA_244_2_145_11.txt
./fc_ext2 344 197 13 <base_seed> 25 8 out table/arrays/CA_336_2_196_13.txt 196 196 16  # thread seed 921276806 -> CA_344_2_197_13.txt
./fc_ext2 377 252 13 <base_seed> 25 8 out table/arrays/CA_373_2_251_13.txt 251 100 16  # thread seed 922276943 -> CA_377_2_252_13.txt
./fc_ext2 539 324 16 <base_seed> 25 8 out table/arrays/CA_528_2_323_16.txt 323 60 16  # thread seed 920277301 -> CA_539_2_324_16.txt
./fc_ext2 563 362 16 <base_seed> 25 8 out table/arrays/CA_560_2_361_16.txt 361 60 16  # thread seed 923282846 -> CA_563_2_362_16.txt
./fc_ext2 706 442 18 <base_seed> 25 8 out table/arrays/CA_702_2_441_18.txt 441 40 16  # thread seed 919282865 -> CA_706_2_442_18.txt
./fc_ext2 758 401 19 <base_seed> 25 8 out table/arrays/CA_720_2_400_19.txt 400 40 16  # thread seed 923277933 -> CA_758_2_401_19.txt
```

All arrays were verified exhaustively using `ca_verify.c`.
