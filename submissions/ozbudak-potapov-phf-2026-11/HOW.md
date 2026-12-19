# A covering array of strength 3 with 10816 columns over six symbols

One covering array of Ferruh Ozbudak and Vladimir N. Potapov, a CA(2478; 3, 10816, 6). It is constructed in the paper
F. Ozbudak and V. N. Potapov, Covering arrays from surjections over finite abelian groups (manuscript, 2026).
A part of the results was presented in the invited talk of the first author at SETA 2026 (Wuhan, September 2026).
The other arrays of the paper are in the folder ozbudak-potapov-2026-11.

Construction: The power construction with a perfect hash family, in which the constant rows of the ingredient are
used only once (a special case of the constructions of Colbourn and Torres-Jimenez, Heterogeneous hash families and
covering arrays, 2010), applied to the cyclotomic array of order 103 with six symbols (Colbourn, Covering arrays
from cyclotomy, 2010) and to a perfect hash family PHF(4; 10816, 104, 3) which is obtained from the fields F_8 and
F_13. The array is submitted as a construction certificate of the kind powercz-1 with e = 2 (Colbourn and Zhou,
Improving two recursive constructions for covering arrays, 2012).

Built from: nothing from the table. The cyclotomic array is generated from the formula given below. It is the file
cyclo624.txt of this folder, and cyclo618.txt is the same array without its six constant rows. The table contains
a CA(624; 3, 104, 6) from cyclotomy which is credited to Christopher Smolen; that file was not used here.

AI tools used: yes

Program: From the root of ca-tools the command

    python3 tools/construction_cert.py submissions/ozbudak-potapov-phf-2026-11/phf10816.json --write CA_2478_3_10816_6.txt

checks the certificate and writes the array. The files of this folder are rebuilt exactly from the following
description.

  chi : F_103 -> Z_6 is the map with chi(0) = 0 and chi(5^l) = l mod 6 for 0 <= l <= 101 (5 is a primitive root
  modulo 103).
  A_0 is the array with 618 rows and 104 columns whose rows are the pairs (zeta, g), g = 0, ..., 5 (outer loop),
  zeta = 0, ..., 102, whose columns are zeta' = 0, ..., 102 and one further column, the column 103. The entry in the
  row (zeta, g) is chi(zeta' - zeta) + g mod 6 in the column zeta' and g in the column 103. This is the file
  cyclo618.txt. Together with the six constant rows g = 0, ..., 5, which are written first, it is a
  CA(624; 3, 104, 6); this is the file cyclo624.txt.
  F_8 = F_2[Y]/(Y^3 + Y + 1), and the element c_0 + c_1 Y + c_2 Y^2 is written as the integer c_0 + 2 c_1 + 4 c_2.
  The columns of the new array are the vectors (c1, c2, d1, d2) in F_8^2 x F_13^2 in lexicographic order, that is
  the column with the number j + 1 belongs to j = ((8 c1 + c2) 13 + d1) 13 + d2, 0 <= j < 10816.
  For i = 1, ..., 4 let psi_i(c1, c2, d1, d2) = (c1 zeta_i + c2, d1 zeta'_i + d2) in F_8 x F_13, where zeta_i is the
  element of F_8 with the integer i - 1 and zeta'_i = i - 1 in F_13. The element (a, b) of F_8 x F_13 is the column
  13 a + b of A_0. Two distinct columns have the same image under at most one of the four maps, so that for any
  three columns one of the maps is injective on them.

The certificate phf10816.json lists the four maps psi_1, ..., psi_4 as the four rows of an explicit family of
width 104, the value for the column j being the number 13 a + b above. The first row has the ingredient
cyclo624.txt, which covers all triples, and the other three rows have the ingredient cyclo618.txt, which covers
the 50 species of nonconstant triples. Hence the rows of the array are the six constant rows, then the 618 rows of
A_0 with the columns taken by psi_1, and then the 618 rows of A_0 with the columns taken by psi_2, psi_3 and psi_4.
The array has 2478 = 6 + 4*618 rows and 10816 columns. Its sha256, in the canonical form of the table, is
e8d00d304618199517d077b50e4df8d789e6b7c9f1f6f02e6b24f51f41e07e4b.

Checks: apart from the check of the certificate, a program reads the array, numbers the distinct columns in each
of the four blocks (there are 104 of them in every block), checks that any three distinct columns of a block
contain all 216 triples together with the constant rows, and checks for every set of three columns of the array
(210828013760 sets) that in at least one block the three columns are distinct. A second program counted the
triples exactly for every set of three columns of the array.
