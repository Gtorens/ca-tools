# ca.rs: search program for the batzorig-2026-12-t2 arrays

One Rust file, no dependencies.

Build:

    rustc -O ca.rs -o ca

Run:

    ca v k N secs threads seed sym outdir

- v, k, N: symbols, columns, rows of the wanted CA(N; 2, k, v)
- secs: time limit in seconds
- threads: worker threads
- seed: random seed
- sym: 1 = prescribed automorphism search (used for every array), 0 = no group
- outdir: where CA_N_2_k_v.txt is written when an array is found

The program draws a small group <s, t> acting on columns (in cycles) and symbols,
splits the N rows into row orbits of the group and its cyclic subgroups, and finds
the starter rows by simulated annealing on orbit coverage. On success it prints the
group in the same form as the "group:" text in claims.csv.

Commands used for the 22 arrays (several threads share one pool, so a rerun can
give a different array than the one submitted; every rerun result should still be
checked with ca_verify.py):

    CA_26_2_16_4.txt       ca 4 16 26 50 10 12 1
    CA_27_2_18_4.txt       ca 4 18 27 50 10 12 1
    CA_31_2_36_4.txt       ca 4 36 31 50 10 12 1
    CA_34_2_9_5.txt        ca 5 9 34 50 10 12 1
    CA_35_2_10_5.txt       ca 5 10 35 50 10 12 1
    CA_37_2_12_5.txt       ca 5 12 37 50 10 12 1
    CA_39_2_15_5.txt       ca 5 15 39 50 10 12 1
    CA_54_2_13_6.txt       ca 6 13 54 50 10 12 1
    CA_56_2_14_6.txt       ca 6 14 56 50 10 12 1
    CA_62_2_21_6.txt       ca 6 21 62 50 10 12 1
    CA_66_2_25_6.txt       ca 6 25 66 50 10 12 1
    CA_67_2_27_6.txt       ca 6 27 67 150 10 21 1
    CA_55_2_9_7.txt        ca 7 9 55 90 10 21 1
    CA_70_2_12_7.txt       ca 7 12 70 150 10 21 1
    CA_76_2_15_7.txt       ca 7 15 76 90 10 21 1
    CA_77_2_16_7.txt       ca 7 16 81 50 10 12 1
    CA_81_2_18_7.txt       ca 7 18 81 90 10 21 1
    CA_84_2_20_7.txt       ca 7 20 84 90 10 21 1
    CA_100_2_16_8.txt      ca 8 16 100 90 10 21 1
    CA_107_2_20_8.txt      ca 8 20 107 50 10 12 1
    CA_110_2_21_8.txt      ca 8 21 110 90 10 21 1
    CA_187_2_27_10.txt     ca 10 27 187 90 10 21 1

Check on 2026-12-18: the CA(55; 2, 9, 7) command found a new array in 2 seconds on
a 10-thread PC, different from the submitted one, and ca_verify.py reported VERIFIED.
