# smolen-2026-11-cyclo-2: 64 more best known sizes by cyclotomic arrays

The arrays are not stored in this folder. Each has a construction certificate here, and tools/construction_cert.py rebuilds it and checks its strength.

Construction: the cyclotomic arrays of C. J. Colbourn, Covering arrays from cyclotomy, Des. Codes Cryptogr. 55 (2010) 201-219, as in smolen-2026-11-cyclo-1, here for strengths 3 to 5. For a prime p with v dividing p - 1 and a primitive root g, the class of a nonzero x is its exponent to base g, mod v. The plain array has entry the class of c - r (0 on the diagonal), p x p; the shifted array is the plain one with s added mod v for each s, and a last column s, vp x (p + 1). 23 of these sizes also need constant rows (all v of them for a shifted array, the symbols 1..v-1 for a plain one), which cyclo-1 takes since 2026-11-28 (constant_rows). Each size takes the first k columns. Every size equals the cited best known value ("Cyclotomy (Colbourn)"), and none had an array in the table.

Built from: nothing. No search and no starting array; every array is computed from p, v, g and the constant rows. No array of Torres-Jimenez is used.

Program: tools/construction_cert.py of this repository, kind cyclo-1 (tools/CONSTRUCTION_CERT.md, "cyclo-1"). The column maps x -> ax + b (a a power of g^v) carry the array onto itself and fix the constant rows, so every t-set of columns has the coverage of a set holding column 0 and one of 1, g, ..., g^(v-1); the checker runs ca_verify on exactly those sets. Each certificate was made by running that check and hashing the rebuilt array, about 2.5 hours for all 64 on two cores. Rebuild one with `python3 tools/construction_cert.py submissions/smolen-2026-11-cyclo-2/CA_3156_5_1051_3.cert.json --write CA.txt`.

Left out: 38 strength-6 binary sizes (p = 1231 to 2503), whose orbit check is 10^11 to 10^12 column sets, and three strength-5 ternary sizes (k = 6983, 7013, 10000) that are not cyclotomic arrays of this form.

AI tools used: yes
