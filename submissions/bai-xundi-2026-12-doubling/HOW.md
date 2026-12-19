# bai-xundi-2026-12-doubling: six strength-3 arrays below the table by Chateauneuf-Kreher doubling

Construction: the doubling of M. Chateauneuf and D. L. Kreher, On the state of strength-three covering arrays,
J. Combin. Des. 10 (2002) 217-238, doi:10.1002/jcd.10002 (as Theorem 2 of Cohen, Colbourn and Ling 2008): from
A = CA(N3; 3, h, v) and B = CA(N2; 2, h, v), the rows (a, a) for the rows a of A and (b, b + d) for the rows b of B
and d = 1, ..., v-1 (symbols modulo v) form a CA(N3 + (v-1) N2; 3, 2h, v). Three of the six arrays (k = 22 and 24
with v = 10, k = 40 with v = 18) were then post-optimised: a row is deleted and the triples it alone covered are
covered again by changing entries of other rows (the post-optimisation of Nayeri, Colbourn and Konjevod 2013,
doi:10.1016/j.ejc.2012.07.017, with the tabu repair of Nurmela 2004, doi:10.1016/S0166-218X(03)00291-9); this
took 3, 1 and 5 rows off.

Built from: rows of the table only (VERIFIED arrays of table/arrays/), named with their array_sha256 in
claims.csv: CA(22; 3, 33, 2) of Pengfei Lian, CA(23; 3, 35, 2) and CA(6845; 3, 20, 18) of Tianqi Tang,
CA(1289; 3, 11, 10), CA(1296; 3, 12, 10), CA(116; 2, 12, 10), CA(357; 2, 20, 18) and CA(621; 2, 26, 24) of Oleksii
Kukuiev, CA(15623; 3, 26, 24) of Christopher Smolen, and the Kleitman-Spencer-Katona array CA(8; 2, 35, 2). No
array of J. Torres-Jimenez is an ingredient or a start (Rule 6).

Program: `python3 programs/ck_double.py A.txt B.txt v OUT.txt` writes the doubled array (the six commands are in
claims.csv, column source_detail; they give the files CA_30_3_66_2.txt, CA_31_3_70_2.txt, CA_29906_3_52_24.txt of
this folder and the starts CA_2333_3_22_10.txt, CA_2340_3_24_10.txt, CA_12914_3_40_18.txt). The post-optimiser is
`programs/ca_po.c` (cc -O3 -o ca_po ca_po.c; `ca_po START.txt 3 v seconds seed outprefix budget`, here seed 7 and
budgets 20000, 20000 and 30000 moves for the first repair). It is a stochastic search stopped by hand, so the
three post-optimised files are their own record; every array of this folder was checked with ca_verify.

AI tools used: yes
