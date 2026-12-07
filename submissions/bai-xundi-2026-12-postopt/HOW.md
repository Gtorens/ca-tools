# bai-xundi-2026-12-postopt: 76 covering arrays of strength 2, 3 and 4 below the table by post-optimisation of table arrays

Construction: post-optimisation of covering arrays of the table. A row is deleted and the t-tuples it alone covered are
covered again by tabu search on single entries (the randomized post-optimisation of P. Nayeri, C. J. Colbourn and
G. Konjevod, Eur. J. Combin. 34 (2013) 91-103, doi:10.1016/j.ejc.2012.07.017, with the tabu search of K. J. Nurmela,
Discrete Appl. Math. 138 (2004) 143-152, doi:10.1016/S0166-218X(03)00291-9), repeated while it succeeds. Some arrays
first get new columns at fixed N: a column is added and all entries are repaired by the same tabu search (column
extension); some are a column extension followed by row deletion. Every row of claims.csv says which of these was done
and from which array.

Built from: arrays of the table (table/arrays/, named with their array_sha256 in claims.csv), on their first k columns.
The starting arrays and their authors (named first in credit) are:

- CA(49; 2, 343, 4) (Christopher Smolen): CA(48; 2, 343, 4)
- CA(54; 2, 54, 5) (Christopher Smolen): CA(53; 2, 54, 5)
- CA(55; 2, 55, 5) (Christopher Smolen): CA(54; 2, 55, 5), CA(55; 2, 60, 5)
- CA(74; 2, 312, 5) (Christopher Smolen): CA(73; 2, 312, 5)
- CA(115; 2, 101, 7) (Christopher Smolen): CA(115; 2, 109, 7)
- CA(120; 2, 111, 7) (Christopher Smolen): CA(117; 2, 111, 7)
- CA(124; 2, 128, 7) (Christopher Smolen): CA(121; 2, 128, 7)
- CA(133; 2, 497, 7) (Christopher Smolen): CA(133; 2, 502, 7), CA(136; 2, 524, 7), CA(139; 2, 535, 7), CA(142; 2, 542, 7)
- CA(136; 2, 504, 7) (Oleksii Kukuiev): CA(134; 2, 504, 7)
- CA(143; 2, 560, 7) (Christopher Smolen): CA(143; 2, 568, 7)
- CA(153; 2, 708, 7) (Christopher Smolen): CA(152; 2, 708, 7)
- CA(181; 2, 734, 8) (Oleksii Kukuiev): CA(180; 2, 734, 8)
- CA(187; 2, 748, 8) (Oleksii Kukuiev): CA(186; 2, 748, 8)
- CA(229; 2, 997, 9) (Oleksii Kukuiev): CA(229; 2, 1004, 9)
- CA(236; 2, 1014, 9) (Oleksii Kukuiev): CA(235; 2, 1014, 9)
- CA(240; 2, 1024, 9) (Oleksii Kukuiev): CA(238; 2, 1024, 9)
- CA(251; 2, 1305, 9) (Oleksii Kukuiev): CA(250; 2, 1305, 9)
- CA(252; 2, 1307, 9) (Oleksii Kukuiev): CA(251; 2, 1307, 9)
- CA(254; 2, 1311, 9) (Oleksii Kukuiev): CA(252; 2, 1311, 9)
- CA(255; 2, 1313, 9) (Oleksii Kukuiev): CA(254; 2, 1313, 9)
- CA(225; 2, 170, 10) (Alexander LaVerdi and Christopher Smolen): CA(220; 2, 170, 10)
- CA(234; 2, 172, 10) (Matt Van Horn): CA(228; 2, 174, 10), CA(230; 2, 175, 10)
- CA(277; 2, 57, 12) (Oleksii Kukuiev): CA(276; 2, 57, 12)
- CA(281; 2, 58, 12) (Oleksii Kukuiev): CA(280; 2, 58, 12)
- CA(285; 2, 59, 12) (Oleksii Kukuiev): CA(283; 2, 59, 12)
- CA(299; 2, 110, 12) (Oleksii Kukuiev): CA(298; 2, 110, 12)
- CA(319; 2, 226, 12) (Alexander LaVerdi and Christopher Smolen): CA(312; 2, 226, 12)
- CA(385; 2, 48, 14) (Oleksii Kukuiev): CA(384; 2, 48, 14)
- CA(534; 2, 440, 14) (Christopher Smolen): CA(534; 2, 445, 14)
- CA(537; 2, 449, 14) (Oleksii Kukuiev): CA(535; 2, 449, 14)
- CA(439; 2, 39, 15) (Lobb, Colbourn, Danziger, Stevens and Torres-Jimenez 2012 (the construction), built in ca-tools by Christopher Smolen): CA(438; 2, 39, 15)
- CA(449; 2, 40, 15) (Lobb, Colbourn, Danziger, Stevens and Torres-Jimenez 2012 (the construction), built in ca-tools by Christopher Smolen): CA(447; 2, 40, 15)
- CA(71; 3, 27, 3) (Oleksii Kukuiev): CA(70; 3, 27, 3)
- CA(77; 3, 29, 3) (Anders Houlberg and Oleksii Kukuiev): CA(76; 3, 29, 3)
- CA(110; 3, 11, 4) (Oleksii Kukuiev): CA(108; 3, 11, 4)
- CA(237; 3, 85, 4) (Craig Vander Galien): CA(234; 3, 86, 4)
- CA(364; 3, 336, 4) (K. Shokri and L. Moura 2025 (the construction) and T. N. Sitjar): CA(364; 3, 338, 4)
- CA(371; 3, 339, 4) (Christophe Duvillard): CA(368; 3, 339, 4)
- CA(385; 3, 343, 4) (Christophe Duvillard): CA(382; 3, 343, 4)
- CA(397; 3, 350, 4) (Christophe Duvillard): CA(394; 3, 350, 4)
- CA(323; 3, 33, 5) (Alexander LaVerdi and Mickael Bergeron): CA(320; 3, 33, 5)
- CA(511; 3, 156, 5) (Christophe Duvillard): CA(489; 3, 156, 5)
- CA(341; 3, 9, 6) (Alexander LaVerdi and Christopher Smolen): CA(340; 3, 9, 6)
- CA(597; 3, 19, 6) (Scott Swingle): CA(596; 3, 19, 6)
- CA(726; 3, 122, 6) (Christopher Smolen): CA(725; 3, 122, 6)
- CA(1183; 3, 170, 7) (Christopher Smolen): CA(1182; 3, 170, 7)
- CA(1408; 3, 75, 8) (Mickael Bergeron): CA(1406; 3, 75, 8)
- CA(1455; 3, 91, 8) (Christopher Smolen): CA(1449; 3, 91, 8)
- CA(2025; 3, 93, 9) (Mickael Bergeron): CA(2023; 3, 93, 9)
- CA(1868; 3, 14, 10) (Scott Swingle): CA(1864; 3, 14, 10)
- CA(2557; 3, 25, 10) (Sherwood, Martirosyan and Colbourn 2006, Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010, and Nayeri, Colbourn and Konjevod 2013, from the CA_Database of Aaron Dwyer): CA(2529; 3, 25, 10)
- CA(2558; 3, 26, 10) (Sherwood, Martirosyan and Colbourn 2006, Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010, and Nayeri, Colbourn and Konjevod 2013, from the CA_Database of Aaron Dwyer): CA(2541; 3, 26, 10)
- CA(2564; 3, 27, 10) (Sherwood, Martirosyan and Colbourn 2006, Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010, and Nayeri, Colbourn and Konjevod 2013, from the CA_Database of Aaron Dwyer): CA(2549; 3, 27, 10)
- CA(2579; 3, 28, 10) (Sherwood, Martirosyan and Colbourn 2006, Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010, and Nayeri, Colbourn and Konjevod 2013, from the CA_Database of Aaron Dwyer): CA(2556; 3, 28, 10)
- CA(2584; 3, 30, 10) (Sherwood, Martirosyan and Colbourn 2006, Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010, and Nayeri, Colbourn and Konjevod 2013, from the CA_Database of Aaron Dwyer): CA(2565; 3, 30, 10)
- CA(2589; 3, 32, 10) (Sherwood, Martirosyan and Colbourn 2006, Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010, and Nayeri, Colbourn and Konjevod 2013, from the CA_Database of Aaron Dwyer): CA(2577; 3, 32, 10)
- CA(2599; 3, 35, 10) (Sherwood, Martirosyan and Colbourn 2006, Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010, and Nayeri, Colbourn and Konjevod 2013, from the CA_Database of Aaron Dwyer): CA(2590; 3, 35, 10)
- CA(2607; 3, 37, 10) (Sherwood, Martirosyan and Colbourn 2006, Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010, and Nayeri, Colbourn and Konjevod 2013, from the CA_Database of Aaron Dwyer): CA(2596; 3, 37, 10)
- CA(2615; 3, 41, 10) (Sherwood, Martirosyan and Colbourn 2006, Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010, and Nayeri, Colbourn and Konjevod 2013, from the CA_Database of Aaron Dwyer): CA(2607; 3, 41, 10)
- CA(2621; 3, 47, 10) (Sherwood, Martirosyan and Colbourn 2006, Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010, and Nayeri, Colbourn and Konjevod 2013, from the CA_Database of Aaron Dwyer): CA(2616; 3, 47, 10)
- CA(2628; 3, 50, 10) (Sherwood, Martirosyan and Colbourn 2006, Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010, and Nayeri, Colbourn and Konjevod 2013, from the CA_Database of Aaron Dwyer): CA(2621; 3, 50, 10)
- CA(2659; 3, 133, 10) (Christopher Smolen): CA(2658; 3, 133, 10)
- CA(3549; 3, 14, 14) (Christopher Smolen): CA(3541; 3, 14, 14)
- CA(5255; 3, 19, 14) (T. N. Sitjar (tns-research)): CA(5225; 3, 19, 14)
- CA(200; 4, 14, 3) (Craig Vander Galien): CA(198; 4, 14, 3)
- CA(1240; 4, 42, 4) (Christopher Smolen): CA(1218; 4, 42, 4)
- CA(1832; 4, 7, 6) (T. N. Sitjar (tns-research)): CA(1828; 4, 7, 6)
- CA(4148; 4, 17, 6) (Walker and Colbourn with Nayeri, Colbourn and Konjevod, and Bai XunDi): CA(4144; 4, 17, 6)
- CA(4213; 4, 18, 6) (Walker and Colbourn with Nayeri, Colbourn and Konjevod, and Bai XunDi): CA(4211; 4, 18, 6)
- CA(4293; 4, 19, 6) (Bai XunDi): CA(4292; 4, 19, 6)
- CA(4414; 4, 20, 6) (Bai XunDi): CA(4411; 4, 20, 6)

CA(136; 2, 524, 7) and CA(139; 2, 535, 7) are row deletions of CA(142; 2, 542, 7) of this folder, which keeps the rows of
CA(133; 2, 497, 7) on its first 497 columns (128 of its 142 rows agree with rows of it there) and adds 9 rows and 45 columns
completed by the tabu search. CA(228; 2, 174, 10) is a row deletion of CA(230; 2, 175, 10) of this folder.

Program: programs/ca_po.c (row deletion with tabu repair; cc -O3 -march=native -o ca_po ca_po.c; usage
`ca_po START.txt t v seconds seed OUT_PREFIX [k]`, which uses the first k columns of START and writes every array that
covers everything as OUT_PREFIX_<N>.txt) and programs/ext.c (column extension at fixed N; usage
`ext START.txt t v k addcols seconds seed OUT_PREFIX [tenure] [init]`). Both are stochastic searches run for minutes to
hours per array, so the array files are their own record; every array of this folder was checked exhaustively.

AI tools used: yes
