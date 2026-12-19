# bai-xundi-2026-12-cert: 45 strength-2 products below the table

Construction: the product of C. J. Colbourn and J. Torres-Jimenez, Profiles of covering arrays of strength two,
J. Algorithms Comput. 44 (2013) 31-59, Corollary 4.3 (with the direct product of Colbourn, Martirosyan, Mullen,
Shasha, Sherwood and Yucas 2006, doi:10.1002/jcd.20065). From a CA(N1; 2, k1, v) with a set S of rows that differ
pairwise in every column and a CA(N2; 2, k2, v) with such a set T, |S| + |T| <= v, it gives a
CA(N1 + N2 - |S| - |T|; 2, k1 k2, v). Every certificate names the two arrays, the rows S and T and, where an
ingredient is used on its first columns only, the number of columns kept. One certificate
(CA_2031_2_30682_23.cert.json) uses a product as the first ingredient of a second product. Most certificates use one
such row of each ingredient; the others use arrays that have several such rows, some of them only once their last
one or two columns are dropped.

Built from: rows of the table only, 54 VERIFIED arrays of table/arrays/, each named by its array_sha256 in
the certificates and by its file name in constructions.csv. By author, as the table credits them:
- Christopher Smolen: CA(24; 2, 209, 3), CA(18; 2, 52, 3), CA(91; 2, 63, 7), CA(120; 2, 13, 10), CA(171; 2, 17, 11), CA(341; 2, 1705, 11), CA(121; 2, 12, 11), CA(231; 2, 143, 11), CA(168; 2, 15, 12), CA(288; 2, 19, 16), CA(256; 2, 17, 16), CA(360; 2, 21, 18), CA(361; 2, 20, 19), CA(1035; 2, 575, 23), CA(529; 2, 24, 23).
- Oleksii Kukuiev: CA(94; 2, 65, 7), CA(95; 2, 66, 7), CA(125; 2, 82, 8), CA(121; 2, 81, 8), CA(177; 2, 729, 8), CA(176; 2, 727, 8), CA(226; 2, 994, 9), CA(225; 2, 988, 9), CA(234; 2, 1012, 9), CA(233; 2, 1011, 9), CA(156; 2, 100, 9), CA(229; 2, 997, 9), CA(227; 2, 995, 9), CA(346; 2, 1713, 11), CA(343; 2, 1712, 11), CA(342; 2, 1711, 11), CA(361; 2, 1740, 11), CA(246; 2, 146, 11), CA(242; 2, 145, 11), CA(348; 2, 1714, 11), CA(326; 2, 228, 12), CA(320; 2, 227, 12), CA(550; 2, 362, 16), CA(702; 2, 442, 18), CA(630; 2, 57, 18), CA(357; 2, 20, 18), CA(740; 2, 401, 19), CA(1172; 2, 244, 24).
- Bose 1938 (orthogonal arrays, the files of A. Dwyer's CA_Database): CA(49; 2, 8, 7), CA(64; 2, 9, 8), CA(81; 2, 10, 9).
- Matt Van Horn: CA(98; 2, 11, 9), CA(152; 2, 13, 11), CA(186; 2, 16, 12).
- Alexander LaVerdi: CA(225; 2, 170, 10), CA(319; 2, 226, 12).
- Lobb, Colbourn, Danziger, Stevens and Torres-Jimenez 2012: CA(161; 2, 16, 11), CA(1019; 2, 58, 23).
- Abel, Colbourn and Dinitz 2007: CA(576; 2, 9, 24).
No array of J. Torres-Jimenez is an ingredient (Rule 6). The two cover starter arrays are those of the paper of
Lobb, Colbourn, Danziger, Stevens and Torres-Jimenez 2012 as the table built them from the published starters.

Program: `python3 tools/construction_cert.py submissions/bai-xundi-2026-12-cert/<certificate>` rebuilds and checks each
array. The certificates were written by the programs in `programs/` (Python 3 with numpy, run from that folder
with CA_TOOLS set to the root of ca-tools):
1. `python3 t2_ingredients2.py` reads every strength-2 array of table/MANIFEST.csv and finds, for its first k,
   k-1 and k-2 columns, a largest set of rows that differ pairwise in every column (greedy start, then a clique
   search with a limit of 8 seconds per array); the result is `t2_ingredients2.json`, which is included.
2. `python3 t2_engine.py` forms every product of two arrays of the same v (and products of products, to depth
   4), keeps for every k the smallest N, and prints the sizes below table/ca_frame.csv.
3. `python3 t2_certs.py in` writes one certificate for each such size and checks it with
   tools/construction_cert.py. Four of its sizes are not in this folder, because a line of table/derived.csv
   already reaches them (CA(482; 2, 21025, 11), CA(485; 2, 21170, 11), CA(488; 2, 22165, 11) and
   CA(540; 2, 34320, 11)).
No random search is involved; the only seed is numpy's default_rng(1) for the choice of columns compared first.
The sizes were compared with the table at main 648d1b5.

AI tools used: yes
