# CA(482; 3, 13, 6) by column extension of CA(456; 3, 12, 6)

Construction: column extension by simulated annealing, followed by row deletion and repair. A 13th column and extra rows are added to CA(456; 3, 12, 6), with the original 456 x 12 block kept fixed. The new column and new rows are filled in by simulated annealing over single-tuple repair moves: pick an uncovered 3-tuple, pick a row that differs from it in one of its three columns, and set that cell. Changes are accepted by the Metropolis rule, with geometric cooling from temperature 1 to 0.05 over 5 x 10^7 steps, then reheating. After each success the row that covers the fewest tuples uniquely is deleted and the search continues one row smaller. Starting at 488 rows, the run reached 482 rows (456 original + 26 new). All deleted rows were added rows.

Built from: table/arrays/CA_456_3_12_6.txt (Kevin Grey, PSL(2, 5) orbits, zenodo.23877721)

Program: programs/ca_search.c in this folder (C, OpenMP). Build with `gcc -O3 -fopenmp -o ca_search ca_search.c -lm` (or `cl /O2 /openmp ca_search.c`), then run

    OMP_NUM_THREADS=12 ./ca_search -t 3 -v 6 -k 13 -N 488 -init CA_456_3_12_6.txt -freeze 456 12 -shrink -sa 1 -sa_period 50000000 -time 600

Default seed 12345. The threads share their best array as they shrink, so the exact array depends on thread timing. On a Ryzen 5 5500 the run reached 488 after 3.4 s and 482 after 27 s, then stayed 5 tuples short at 481 for the rest of the 10 minutes. The first 456 rows and 12 columns of the submitted array equal CA_456_3_12_6.txt.

AI tools used: yes
