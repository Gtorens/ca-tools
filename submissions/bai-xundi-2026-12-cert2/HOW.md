# bai-xundi-2026-12-cert2: CA(142190; 5, 2908, 5) by a Roux-type doubling and CA(2886; 3, 14642, 6) by Power CZ

Construction:
(a) CA(142190; 5, 2908, 5): Corollary 2.2 of S. S. Martirosyan and C. J. Colbourn, Recursive constructions of
covering arrays, Bayreuth. Math. Schr. 74 (2005) 266-275, CAN(t, 2h, v) <= CAN(t, h, v) + (v-1) CAN(t-1, h, v) +
CAN(t-2, h, v^2), at t = 5, v = 5, h = 1454: 49985 + 4 x 7445 + 62425 = 142190.
(b) CA(2886; 3, 14642, 6): Power CZ, C. J. Colbourn and J. Zhou, Improving two recursive constructions for covering
arrays, J. Stat. Theory Pract. 6 (2012) 30-47, doi:10.1080/15598608.2012.647489, Theorem 2.2 with Lemma 2.3, on
the Reed-Solomon hash family of the 121^2 polynomials of degree below 2 over GF(121) at 4 evaluation points, with
one further column that takes a symbol of its own in every row, so k = 121^2 + 1 = 14642 and every block has 122
columns. The block is the table's CA(726; 3, 122, 6). In it 6 rows differ in every column; after an exchange of
symbols within columns they are constant, and by Lemma 2.3 a constant 3-tuple is needed in one block only, so one
block is the whole array and the other 3 leave these 6 rows out: N = 726 + 3 x 720 = 2886.

Built from: rows of the table only (VERIFIED arrays of table/arrays/ and, for (a), of table/certificates/);
constructions.csv names the array of each certificate and its author. The file Q_3_6_121_2_1_cut.txt is
CA(726; 3, 122, 6) after the exchange of symbols and the removal of the 6 constant rows. No array of J.
Torres-Jimenez is an ingredient (Rule 6).

Program: `python3 tools/construction_cert.py submissions/bai-xundi-2026-12-cert2/<certificate>` rebuilds and checks each array.
The Power CZ certificate was written by `programs/pct_cert.py` (Python 3 with numpy, run from that folder with
CA_TOOLS set to the root of ca-tools; the call is the line of `programs/pct_list.txt`), after
`programs/pct_scan.py` listed the parameters whose size is below table/ca_frame.csv. The rows that differ in
every column are found by a clique search (t2_ingredients2.py). The Roux certificate was written by hand, after
comparing N1 + 4 N2 + N3 with the frame for every h at which the table holds the three arrays. The sizes were
compared with the table at main 648d1b5.

AI tools used: yes
