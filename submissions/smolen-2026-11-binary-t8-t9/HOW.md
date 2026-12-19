# smolen-2026-11-binary-t8-t9, CA(442; 8, 11, 2) and CA(884; 9, 12, 2)

Two binary covering arrays of strength 8 and 9, built by Christopher Smolen on 2026-11-11.

Construction: the tower step of J. Torres-Jimenez, I. Izquierdo-Marquez, R. N. Kacker and D. R. Kuhn (Tower of covering arrays, Discrete Appl. Math. 190-191 (2015) 141-146, doi 10.1016/j.dam.2015.03.010), applied twice to a new base array. From a strength t array A on k columns and a translation tau, the step stacks the rows of A with a 0 appended over the rows of A plus tau (mod 2) with a 1 appended. The result is a strength t + 1 array on k + 1 columns exactly when A and A plus tau together cover every set of t + 1 of the k old columns. The base array is a CA(221; 7, 10, 2) that is a union of orbits of the dihedral group on the 10 columns (cyclic shifts and reversal) acting on the 1024 binary words, chosen by OR-Tools CP-SAT minimizing the number of rows (solver status FEASIBLE, so 221 is not proven smallest for the group). Its rows are also invariant under the column map x -> 3x mod 10. The first step uses tau = 0101010101 and gives CA(442; 8, 11, 2). The second uses tau = 11111111111 on that array and gives CA(884; 9, 12, 2).

Built from: nothing but the programs below. The base CA(221; 7, 10, 2) is not entered in the table. It is the first 221 rows of CA_442_8_11_2.txt with the last column removed, so anyone can recover it from this submission.

Program: programs/orbhit.py (Python 3 with OR-Tools CP-SAT, 2 workers) and programs/tower.py (Python 3, standard library). The commands were

    python3 programs/orbhit.py 10 3 cyc,rev 200 base221.txt
    python3 programs/tower.py base221.txt 0101010101 CA_442_8_11_2.txt
    python3 programs/tower.py CA_442_8_11_2.txt 11111111111 CA_884_9_12_2.txt

The solver ran 200 seconds and reported FEASIBLE, so a rerun may return a different 221-row union of orbits. To rebuild these exact files, take the base from CA_442_8_11_2.txt as said above and run the two tower.py commands, which are deterministic. `python3 programs/tower.py base221.txt all 8` lists the translations that work for the base (two of 1024, 0101010101 and its complement). Each array was checked exactly with ca_verify on all column t-sets.

AI tools used: yes
