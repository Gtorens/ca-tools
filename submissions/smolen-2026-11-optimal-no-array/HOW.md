# smolen-2026-11-optimal-no-array: 15 optimal sizes that had no array in the table

Each of these sizes equals its lower bound, so it is optimal, and the table cited it with no array behind it. These are copies of other authors' published arrays and designs, not new constructions, and each row is credited to the authors of its data.

Construction: named per row in claims.csv. Nine strength-2 orthogonal arrays from mutually orthogonal Latin squares (orders 10, 12, 14, 15, 18, 20, 21, 22 and 24), three strength-3 orthogonal arrays of Ji and Yin (orders 12, 15 and 21), and three strength-2 arrays over 6 symbols (two simulated annealing arrays of Cohen, one array of Kokkala et al. 2020).

Built from: the design database of SageMath (the Latin squares, difference and quasi-difference matrices, each with its source in claims.csv), and the data of the CAs package 0.25.2 (the other six). No Torres-Jimenez data is used.

Program: programs/build_sage.py (SageMath through passagemath 10.8.14) and programs/build.R (CAs 0.25.2) rebuild every file; from this folder, `python3 programs/build_sage.py .` and `Rscript programs/build.R .`. Each array was checked exactly with ca_verify.

AI tools used: yes
