# bai-xundi-2026-12-cyclic: 29 binary covering arrays of strength 7 and 8 and 9 from cyclic words closed under complement

Construction: group construction of covering arrays (K. Meagher and B. Stevens, Group construction of covering
arrays, J. Combin. Des. 13 (2005) 70-77, doi:10.1002/jcd.20035) with the cyclic shift of the columns and the
complementation of the symbols: the rows are the cyclic shifts of m generator words of length k and of their
complements, N = 2 m n, where the shift acts on n = k - F columns and F columns (F = 0 or 1) are fixed points
(a fixed column keeps the bit of the word in all its shifts). Such an array is invariant under the group, so it
is a covering array of strength t as soon as one t-set of columns of every orbit shows all 2^t patterns. The words
were found by simulated annealing (M. B. Cohen, P. B. Gibbons, W. B. Mugridge and C. J. Colbourn, Constructing
test suites for interaction testing, ICSE 2003) on these orbits; the cost is the number of (orbit, pattern)
pairs that no row shows, a move flips one bit of one word, half of the moves aimed at a missing pattern as in
the tabu search of K. J. Nurmela (2004).

The arrays (table = the smallest N of table/ca_frame.csv at this k, main at 79be673) and the runs that found them:

    CA(680; 7, 20, 2)  m = 17;  table 790, table/derived.csv 790;  `python3 programs/drive.py 7 20 18 1 90 900 1.0 11` then `INIT=programs/starts/init2_k20.txt python3 programs/drive.py 7 20 17 1 600 2400 1.0 61`
    CA(714; 7, 21, 2)  m = 17;  table 906, table/derived.csv 1128;  `python3 programs/drive.py 7 21 19 1 90 900 1.0 11` then `MMIN=17 INIT=programs/starts/init2_k21.txt python3 programs/drive.py 7 21 17 1 600 1800 1.0 61`
    CA(792; 7, 22, 2)  m = 18;  table 906, table/derived.csv 1128;  `python3 programs/drive.py 7 22 18 1 90 900 1.0 11` then `MMIN=17 INIT=programs/starts/init2_k22.txt python3 programs/drive.py 7 22 17 1 600 1800 1.0 61` then `MMIN=17 INIT=programs/starts/init2_k22.txt BIN=programs/cycwh python3 programs/drive.py 7 22 17 1 600 1800 0.5 231`
    CA(828; 7, 23, 2)  m = 18;  table 906, table/derived.csv 1128;  `python3 programs/drive.py 7 23 18 1 90 900 1.0 11` then `MMIN=17 INIT=programs/starts/init2_k23.txt python3 programs/drive.py 7 23 17 1 600 1800 1.0 61` then `MMIN=17 INIT=programs/starts/init2_k23.txt BIN=programs/cycwh python3 programs/drive.py 7 23 17 1 600 1800 0.5 231`
    CA(864; 7, 24, 2)  m = 18;  table 4048, table/derived.csv 1128;  `python3 programs/drive.py 7 24 20 1 90 900 1.0 11` then `MMIN=17 INIT=programs/starts/init2_k24.txt python3 programs/drive.py 7 24 17 1 600 1800 1.0 61` then `MMIN=17 INIT=programs/starts/init2_k24.txt BIN=programs/cycwh python3 programs/drive.py 7 24 17 1 600 1800 0.5 231`
    CA(900; 7, 25, 2)  m = 18;  table 4600, table/derived.csv 1356;  `python3 programs/drive.py 7 25 22 1 90 900 1.0 11` then `MMIN=17 INIT=programs/starts/init2_k25.txt python3 programs/drive.py 7 25 17 1 600 1800 1.0 61` then `MMIN=17 INIT=programs/starts/init2_k25.txt BIN=programs/cycwh python3 programs/drive.py 7 25 17 1 600 1800 0.5 231`
    CA(936; 7, 26, 2)  m = 18;  table 5200, table/derived.csv 1590;  `python3 programs/drive.py 7 26 24 1 90 900 1.0 11` then `MMIN=17 INIT=programs/starts/init2_k26.txt python3 programs/drive.py 7 26 17 1 600 1800 1.0 61` then `MMIN=17 INIT=programs/starts/init2_k26.txt BIN=programs/cycwh python3 programs/drive.py 7 26 17 1 600 1800 0.5 231`
    CA(972; 7, 27, 2)  m = 18;  table 5850, table/derived.csv 1629;  `python3 programs/drive.py 7 27 26 1 90 900 1.0 11` then `MMIN=17 INIT=programs/starts/init2_k27.txt python3 programs/drive.py 7 27 17 1 600 1800 1.0 61` then `MMIN=17 INIT=programs/starts/init2_k27.txt BIN=programs/cycwh python3 programs/drive.py 7 27 17 1 600 1800 0.5 231`
    CA(1008; 7, 28, 2)  m = 18;  table 6552, table/derived.csv 1629;  `python3 programs/drive.py 7 28 28 1 90 900 1.0 11` then `MMIN=17 INIT=programs/starts/init2_k28.txt python3 programs/drive.py 7 28 17 1 600 1800 1.0 61` then `MMIN=17 INIT=programs/starts/init2_k28.txt BIN=programs/cycwh python3 programs/drive.py 7 28 17 1 600 1800 0.5 231`
    CA(1044; 7, 29, 2)  m = 18;  table 7308, table/derived.csv 1629;  `python3 programs/drive.py 7 29 30 1 90 900 1.0 11` then `MMIN=17 INIT=programs/starts/init2_k29.txt python3 programs/drive.py 7 29 17 1 600 1800 1.0 61` then `MMIN=17 INIT=programs/starts/init2_k29.txt BIN=programs/cycwh python3 programs/drive.py 7 29 17 1 600 1800 0.5 231`
    CA(1080; 7, 30, 2)  m = 18;  table 8120, table/derived.csv 1629;  `python3 programs/drive.py 7 30 31 1 90 900 1.0 11` then `MMIN=17 INIT=programs/starts/init2_k30.txt python3 programs/drive.py 7 30 17 1 600 1800 1.0 61` then `MMIN=17 INIT=programs/starts/init2_k30.txt BIN=programs/cycwh python3 programs/drive.py 7 30 17 1 600 1800 0.5 231`
    CA(1116; 7, 31, 2)  m = 18;  table 8990, table/derived.csv 1885;  `python3 programs/drive.py 7 31 32 1 90 900 1.0 11` then `MMIN=17 INIT=programs/starts/init2_k31.txt python3 programs/drive.py 7 31 17 1 600 1800 1.0 61` then `MMIN=17 INIT=programs/starts/init2_k31.txt BIN=programs/cycwh python3 programs/drive.py 7 31 17 1 600 1800 0.5 231`
    CA(1152; 7, 32, 2)  m = 18;  table 9920, table/derived.csv 2141;  `python3 programs/drive.py 7 32 30 1 90 900 1.0 11` then `MMIN=17 INIT=programs/starts/init2_k32.txt python3 programs/drive.py 7 32 17 1 600 1800 1.0 61` then `MMIN=17 INIT=programs/starts/init2_k32.txt BIN=programs/cycwh python3 programs/drive.py 7 32 17 1 600 1800 0.5 231`
    CA(1156; 8, 17, 2)  m = 34;  table 1245, table/derived.csv 1958;  `BIN=programs/cycw64 python3 programs/drive.py 8 17 36 1 300 1800 1.0 51` then `BIN=programs/cycwh python3 programs/drive.py 8 17 36 1 300 1800 0.5 213`
    CA(1296; 8, 18, 2)  m = 36;  table 1462, table/derived.csv 1958;  `BIN=programs/cycw64 python3 programs/drive.py 8 18 34 1 300 1800 1.0 51` then `BIN=programs/cycwh python3 programs/drive.py 8 18 38 1 300 1800 0.5 212`
    CA(1368; 8, 19, 2)  m = 36;  table 1462, table/derived.csv 1958;  `BIN=programs/cycw64 python3 programs/drive.py 8 19 37 1 300 1800 1.0 51` then `BIN=programs/cycwh python3 programs/drive.py 8 19 38 1 300 1800 0.5 211`
    CA(1872; 8, 24, 2)  m = 39;  table 12650, table/derived.csv 2663;  `BIN=programs/cycw64 python3 programs/drive.py 8 24 40 1 150 2400 1.0 21` then `DESCEND=2 STALL=300 RELOAD=120 INIT=programs/starts/init_t8_k24_c.txt BIN=programs/cycwh python3 programs/drive.py 8 24 39 1 0 1200 0.5 540`
    CA(1950; 8, 25, 2)  m = 39;  table 14950, table/derived.csv 2906;  `BIN=programs/cycw64 python3 programs/drive.py 8 25 42 1 300 1800 1.0 51` then `DESCEND=2 STALL=300 RELOAD=120 INIT=programs/starts/init_t8_k25_c.txt BIN=programs/cycwh python3 programs/drive.py 8 25 41 1 0 1200 0.5 539`
    CA(2080; 8, 26, 2)  m = 40;  table 17550, table/derived.csv 3038;  `BIN=programs/cycw64 python3 programs/drive.py 8 26 42 1 300 1800 1.0 51` then `DESCEND=2 STALL=300 RELOAD=120 INIT=programs/starts/init_t8_k26_c.txt BIN=programs/cycwh python3 programs/drive.py 8 26 41 1 0 1200 0.5 538`
    CA(2160; 8, 27, 2)  m = 40;  table 20475, table/derived.csv 3259;  `BIN=programs/cycw64 python3 programs/drive.py 8 27 43 1 300 1800 1.0 51` then `DESCEND=2 STALL=300 RELOAD=120 INIT=programs/starts/init_t8_k27_c.txt BIN=programs/cycwh python3 programs/drive.py 8 27 42 1 0 1200 0.5 537`
    CA(2240; 8, 28, 2)  m = 40;  table 23751, table/derived.csv 3259;  `BIN=programs/cycw64 python3 programs/drive.py 8 28 44 1 300 1800 1.0 51` then `DESCEND=2 STALL=300 RELOAD=120 INIT=programs/starts/init_t8_k28_c.txt BIN=programs/cycwh python3 programs/drive.py 8 28 43 1 0 1200 0.5 536`
    CA(2378; 8, 29, 2)  m = 41;  table 27405, table/derived.csv 3259;  `BIN=programs/cycw64 python3 programs/drive.py 8 29 45 1 300 1800 1.0 51` then `DESCEND=2 STALL=300 RELOAD=120 INIT=programs/starts/init_t8_k29_c.txt BIN=programs/cycwh python3 programs/drive.py 8 29 44 1 0 1200 0.5 535`
    CA(2520; 8, 30, 2)  m = 42;  table 31465, table/derived.csv 3259;  `BIN=programs/cycw64 python3 programs/drive.py 8 30 46 1 300 1800 1.0 51` then `DESCEND=2 STALL=300 RELOAD=120 INIT=programs/starts/init_t8_k30_c.txt BIN=programs/cycwh python3 programs/drive.py 8 30 46 1 0 1200 0.5 534`
    CA(2542; 8, 31, 2)  m = 41;  table 35960, table/derived.csv 3259;  `BIN=programs/cycw64 python3 programs/drive.py 8 31 47 1 300 1800 1.0 51` then `DESCEND=2 STALL=300 RELOAD=120 INIT=programs/starts/init_t8_k31_c.txt BIN=programs/cycwh python3 programs/drive.py 8 31 46 1 0 1200 0.5 533`
    CA(2688; 8, 32, 2)  m = 42;  table 40920, table/derived.csv 4131;  `BIN=programs/cycw64 python3 programs/drive.py 8 32 48 1 300 1800 1.0 51` then `DESCEND=2 STALL=300 RELOAD=120 INIT=programs/starts/init_t8_k32_c.txt BIN=programs/cycwh python3 programs/drive.py 8 32 47 1 0 1200 0.5 532`
    CA(2772; 8, 33, 2)  m = 42;  table 46376, table/derived.csv 5003;  `BIN=programs/cycw64 python3 programs/drive.py 8 33 50 1 300 1800 1.0 51` then `DESCEND=2 STALL=300 RELOAD=120 INIT=programs/starts/init_t8_k33_c.txt BIN=programs/cycwh python3 programs/drive.py 8 33 47 1 0 1200 0.5 531`
    CA(4750; 9, 25, 2)  m = 95;  table 5540, table/derived.csv 5540;  `BIN=programs/cycw10 python3 programs/drive.py 9 25 104 1 600 2400 1.0 91` then `DESCEND=2 STALL=600 RELOAD=300 INIT=programs/starts/init_t9_k25_c.txt BIN=programs/cycwh python3 programs/drive.py 9 25 95 1 0 2400 0.5 517`
    CA(5510; 9, 29, 2)  m = 95;  table 6519, table/derived.csv 10289;  `BIN=programs/cycw10 python3 programs/drive.py 9 29 112 1 600 2400 1.0 91` then `RELOAD=120 BIN=programs/cycwh python3 programs/drive.py 9 29 112 1 900 5400 0.5 221`
    CA(6000; 9, 30, 2)  m = 100;  table 6519, table/derived.csv 10289;  `BIN=programs/cycw10 python3 programs/drive.py 9 30 114 1 600 2400 1.0 91` then `DESCEND=2 STALL=900 RELOAD=300 BIN=programs/cycwh python3 programs/drive.py 9 30 114 1 0 3000 0.5 504`

Built from: nothing; no array of the table is an ingredient or a start.

Program: programs/cycw7.c (t <= 8, k <= 32), programs/cycw64.c (the same with 64-bit words, k <= 64),
programs/cycf.c (cycw64.c with F fixed columns, option -x F), programs/cycw10.c (cycf.c for t <= 10) and
programs/cycwh.c (cycw10.c for arrays closed under complement with one counter per pair {p, complement of p}
of patterns: half the memory and work; its cost is half that of cycw10.c, so its T = 0.5 is cycw10.c's T = 1.0;
it reads patterns with the BMI2 instruction PEXT); `cc -O3 -march=native -o cycw7 cycw7.c -lm`, likewise for
the others. Arguments: t k m wlo whi seed seconds T prefix [-i words] [-r reload] [-c 1] [-x F]; wlo = 0 and
whi = t ask for a covering array, -c 1 for the complements. programs/drive.py runs them with m decreasing from
m0: `python3 programs/drive.py t k m0 comp seconds_per_try total_seconds T seed` (environment BIN = the program,
FIX = F, INIT = a start, MMIN = the smallest m to try, RELOAD = the -r value), each success restarts from its
words less one, each failure from its best state with the next seed. Every array of this folder was found by
the program named in its source_detail. The annealing depends on the seed and on timing, so the words in programs/words/ are its record:
`python3 programs/regen.py programs/words/<file> [F [comp]]` rebuilds every array file of this folder exactly
(source_detail gives the call). programs/cycver.c is a fast exact check of such an array: it checks that the
rows are invariant under the cyclic shift of the columns and then one t-set of every rotation class
(`cc -O3 -march=native -pthread -o cycver cycver.c`, `./cycver CA_N_t_k_2.txt t threads`); every array here was
also checked in full by tools/check_submission.py.

AI tools used: yes
