# 22 strength-two covering arrays, v = 4 to 10

Construction: prescribed automorphism search. Each array is a union of row
orbits of a small group <s, t>: s moves the columns in cycles (lengths dividing
m) and turns the symbols by a fixed permutation when a cycle wraps round; t is a
symbol permutation of order g with s^m = t^e. Several starter rows, of full and
short orbits, are chosen by simulated annealing that counts the pairs not yet
covered up to the group. The search draws many such groups at random and keeps
the most promising. The group of each array is given in claims.csv
(source_detail, "group: ..."). This is the cover-starter / group construction
idea of Meagher and Stevens (2005) and Lobb, Colbourn, Danziger, Stevens and
Torres-Jimenez (2012), with more than one starter row and more general groups.

Built from: N/A (every array was built from scratch; no table array was used)

Program: programs/ca.rs, the submitter's own search program (one Rust file, no
dependencies; build with rustc -O ca.rs -o ca), run as
"ca v k N seconds threads seed 1 outdir" with the settings in claims.csv.
programs/README.md explains the arguments and lists the exact command of each
of the 22 arrays. It runs 10 threads, so a rerun may return a different array
of the same size. Program added on 2026-12-19 (sent by email on 2026-12-18).
CA(55; 2, 9, 7) is one row above the proven lower bound CAN(2, 9, 7) >= 54
(Smolen 2026, Zenodo 25096169).

Every array was checked with the table's ca_verify.py before sending.

AI tools used: yes
