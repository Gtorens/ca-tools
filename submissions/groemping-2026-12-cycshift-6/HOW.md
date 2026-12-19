# How these arrays were built

Author: Ulrike Grömping

Construction: cyclotomy shift. The cyclotomic array A = cyc(p, 6) over GF(p) (Colbourn 2010; entry
in row r, column c the class of c - r, the exponent of a primitive root mod 6, 0 on the diagonal) is
shifted by several but not all s in Z_6, and the copies (A + s) mod 6 are stacked. The principle was
explained by Charles J. Colbourn (personal communication); Ulrike Grömping worked out the specifics,
and the arrays are those of the function `cycshiftCA` of the R package CAs.

These are the seven 6-level arrays of submission groemping-2026-12-cycshift, held back there because
the files are too large for the repository. They are given here as construction certificates: the
table builds each array from p, the primitive root and the shifts, and checks it exactly.

- CA(24172; 4, 6043, 6): s = 1, 2, 3, 4
- CA(26428; 4, 6607, 6): s = 1, 2, 3, 4
- CA(27849; 4, 9283, 6): s = 1, 2, 3
- CA(29217; 4, 9739, 6): s = 1, 2, 3
- CA(29649; 4, 9883, 6): s = 1, 2, 3
- CA(29793; 4, 9931, 6): s = 1, 2, 3
- CA(30297; 4, 10099, 6): s = 1, 2, 3

Built from: nothing; a direct construction over GF(p), with no table array as an ingredient or start.

Program: `tools/construction_cert.py` (cyclo-1 with shifts) builds each array from its certificate;
`cycshiftCA` of the R package CAs gives the same arrays.

The primitive root is the smallest one mod p; with it the same construction rebuilds the 3-level
arrays of groemping-2026-12-cycshift row for row.

Certificates prepared by Christopher Smolen from Ulrike Grömping's construction.

AI tools used: yes, in preparing the certificates; the construction is Ulrike Grömping's, made without AI.
