# CA(380; 4, 39, 3) by column extension of CA(336; 4, 38, 3)

Construction: column extension by simulated annealing, followed by row deletion and repair. A 39th column and extra rows are added to Craig Vander Galien's CA(336; 4, 38, 3), with the original 336 x 38 block kept fixed. The new column and new rows are filled in by simulated annealing over single-tuple repair moves: pick an uncovered 4-tuple, pick a row that differs from it in one of its four columns, and set that cell. Changes are accepted by the Metropolis rule with geometric cooling, then reheating. With `-shrink`, after each success the row that covers the fewest tuples uniquely is deleted and the search continues one row smaller. All deleted rows were added rows: the result is 336 original rows + 44 new rows.

Built from: table/arrays/CA_336_4_38_3.txt (Craig Vander Galien, group orbit). The previous best for this size, CA(381; 4, 39, 3) by Murdo Connochie (PR 247), was built from the same starting array.

Program: programs/ca_search.c in this folder (C, OpenMP). Build with `gcc -O3 -fopenmp -o ca_search ca_search.c -lm` (or `cl /O2 /openmp ca_search.c`), then run the three steps, each starting from the previous result:

    OMP_NUM_THREADS=12 ./ca_search -t 4 -v 3 -k 39 -N 389 -init CA_336_4_38_3.txt -freeze 336 38 -sa 1
    OMP_NUM_THREADS=12 ./ca_search -t 4 -v 3 -k 39 -N 388 -init CA_389_4_39_3.txt -freeze 336 38 -shrink -sa 1 -time 600
    OMP_NUM_THREADS=12 ./ca_search -t 4 -v 3 -k 39 -N 380 -init CA_381_4_39_3.txt -freeze 336 38 -shrink -sa 1 -time 1800

Default seed 12345. The threads share their best array as they shrink, so the exact array depends on thread timing. On a Ryzen 5 5500: step 1 reached 389 after 17 s; step 2 reached 381 after 514 s; step 3 reached 380 after 233 s, then got to 1 tuple short at 379 by the end of the 30 minutes. The first 336 rows and 38 columns of the submitted array equal CA_336_4_38_3.txt.

Checked with two independent programs (exhaustive over all C(39,4) = 82251 column 4-sets).

AI tools used: yes
