# smolen-2026-11-cphf3stage-g6: 2 arrays of the 3-stage CPHF method at cited best known sizes that had no array

Construction: the 3-stage method of Izquierdo-Marquez, Torres-Jimenez, Acevedo-Juarez and Avila-George (2018), own
implementation: a covering perfect hash family found by simulated annealing (cphf_sa.c) and expanded to a covering
array (expand.py), rows added greedily, then row deletion and re-annealing (nck.c, casa.c), with ca_profile.c for
coverage counts.

Built from: nothing but the programs below. No array of another author is used as a start or an ingredient.

Program: programs/ (three_stage.py, expand.py, cphf_sa.c, ca_profile.c, casa.c, nck.c). They are the same files as
in smolen-2026-11-cphf3stage-g4 and smolen-2026-11-cae-run-6, with the same sha256. One search run of 2026-11-16
over 300 best known sizes without an array, in which the 3-stage method had 30 minutes per size, 8 workers. The
run was stopped before it finished, and these two arrays were written before that. Per array:
- CA(963; 5, 17, 3): `three_stage.py 5 3 17 963 3 work/5_3_17/cphf3 120 600 1800 1`
- CA(1034; 5, 18, 3): `three_stage.py 5 3 18 1034 4 work/5_3_18/cphf3 120 600 1800 1`
The runs are seeded but stopped by wall-clock time, so a rerun reaches an array of about the same size, not
necessarily the same array. The submitted files are the certificates.

Each array was checked exactly (ca_verify on all t-sets when built, and again before submission).

AI tools used: yes
