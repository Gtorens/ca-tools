# bai-xundi-2026-12-cert4: 36 binary arrays of strength 6 for k from 3375 to 10051 (Power CZ with blocks for ranges of weights)

Construction: Power CZ, C. J. Colbourn and J. Zhou, Improving two recursive constructions for covering arrays,
J. Stat. Theory Pract. 6 (2012) 30-47, doi:10.1080/15598608.2012.647489, Theorem 2.2 with Lemma 2.3, on the
Reed-Solomon hash family of the polynomials of degree below 3 over GF(19) or GF(23), with 19 rows (evaluation
points). For v = 2 a 6-tuple of weight w (w ones) has w (6 - w) unequal pairs, so it has to be covered in the
blocks of more than 2 w (6 - w) rows: weight 3 in all 19 rows, weights 2 and 4 in 17, weights 1 and 5 in 11,
weights 0 and 6 in one. A block therefore need not be a covering array; it only has to cover the 6-tuples of some
weights on every 6 columns (the quilting arrays of the paper). The kinds of blocks (files KIND_w.txt on w columns):
F1 (weights 1..6) and F0 (0..5) are a covering array of the table less one row, F0 complemented; S15 (1..5) is
the same array less two complementary rows; S13 (1..3), S35 (3..5, the complement of S13) and S24 (2..4) were
found here. The mix of every array (how many blocks of each kind) is in its construction column: 34 arrays use 9 blocks made from covering arrays (F0, F1, S15), 6 blocks S24 and 2 each of S13 and S35; 2 arrays use 15 blocks made from covering arrays (F0, F1, S15) and 2 each of S13 and S35.
Narrow rows: at up to three evaluation points only the polynomials with a small value are kept (the certificate
lists the forbidden values), so that these rows have 15 to 21 symbols and take a smaller block; with widths
w1, w2, w3 at three points k = w1 w2 w3, with fewer narrow rows the missing factors are q.
Further columns: at k = 6860 and 6861 one or two columns that take a symbol of their own in every row are added to
the 19^3 columns over GF(19); the blocks then have 20 or 21 columns.
The sizes (table = the smallest N of table/ca_frame.csv at this k, main at 052f2d5):

    CA(4455; 6, 3375, 2)   GF(19), narrow rows 15,15,15;   table: 4893
    CA(4505; 6, 3600, 2)   GF(19), narrow rows 15,15,16;   table: 4943
    CA(4555; 6, 3840, 2)   GF(19), narrow rows 15,16,16;   table: 4993
    CA(4574; 6, 4050, 2)   GF(19), narrow rows 15,15,18;   table: 5041
    CA(4600; 6, 4275, 2)   GF(19), narrow rows 15,15;   table: 5065
    CA(4624; 6, 4320, 2)   GF(19), narrow rows 15,16,18;   table: 5091
    CA(4642; 6, 4352, 2)   GF(19), narrow rows 16,16,17;   table: 5100
    CA(4650; 6, 4560, 2)   GF(19), narrow rows 15,16;   table: 5115
    CA(4674; 6, 4608, 2)   GF(19), narrow rows 16,16,18;   table: 5141
    CA(4680; 6, 4624, 2)   GF(19), narrow rows 16,17,17;   table: 5157
    CA(4700; 6, 4864, 2)   GF(19), narrow rows 16,16;   table: 5165
    CA(4712; 6, 4896, 2)   GF(19), narrow rows 16,17,18;   table: 5198
    CA(4720; 6, 5130, 2)   GF(19), narrow rows 15,18;   table: 5213
    CA(4738; 6, 5168, 2)   GF(19), narrow rows 16,17;   table: 5222
    CA(4746; 6, 5415, 2)   GF(19), narrow rows 15;   table: 5237
    CA(4770; 6, 5472, 2)   GF(19), narrow rows 16,18;   table: 5263
    CA(4776; 6, 5491, 2)   GF(19), narrow rows 17,17;   table: 5279
    CA(4796; 6, 5776, 2)   GF(19), narrow rows 16;   table: 5287
    CA(4808; 6, 5814, 2)   GF(19), narrow rows 17,18;   table: 5320
    CA(4814; 6, 5832, 2)   GF(19), narrow rows 18,18,18;   table: 5321
    CA(4834; 6, 6137, 2)   GF(19), narrow rows 17;   table: 5344
    CA(4840; 6, 6156, 2)   GF(19), narrow rows 18,18;   table: 5346
    CA(4866; 6, 6498, 2)   GF(19), narrow rows 18;   table: 5371
    CA(4892; 6, 6859, 2)   GF(19);   table: 5396
    CA(5042; 6, 6860, 2)   GF(19), 1 further column;   table: 5681
    CA(5360; 6, 6861, 2)   GF(19), 2 further columns;   table: 5975
    CA(5815; 6, 7056, 2)   GF(23), narrow rows 16,21,21;   table: 6258
    CA(5820; 6, 7245, 2)   GF(23), narrow rows 15,21;   table: 6258
    CA(5852; 6, 7497, 2)   GF(23), narrow rows 17,21,21;   table: 6278
    CA(5870; 6, 7728, 2)   GF(23), narrow rows 16,21;   table: 6291
    CA(5874; 6, 8000, 2)   GF(23), narrow rows 20,20,20;   table: 6328
    CA(5892; 6, 8400, 2)   GF(23), narrow rows 20,20,21;   table: 6341
    CA(5910; 6, 8820, 2)   GF(23), narrow rows 20,21,21;   table: 6398
    CA(5928; 6, 9261, 2)   GF(23), narrow rows 21,21,21;   table: 6421
    CA(5965; 6, 9660, 2)   GF(23), narrow rows 20,21;   table: 6441
    CA(6020; 6, 10051, 2)   GF(23), narrow rows 19;   table: 6580

Built from: the table's arrays CA(128; 6, 15, 2) and CA(346; 6, 23, 2) of Christopher Smolen; CA(178; 6, 16, 2), CA(216; 6, 17, 2), CA(274; 6, 20, 2) (also on its first 20 columns) and CA(292; 6, 21, 2) of Craig Vander Galien; CA(248; 6, 18, 2) of Scott Swingle (reduced from the CA(255; 6, 18, 2) of Christopher Smolen) (VERIFIED rows, named with their array_sha256 in
constructions.csv). `python3 programs/mkfull.py table/arrays/<file> w <folder>` takes the first w columns of
the array, exchanges the two symbols within the columns where the first row that has its complement in the
array (row 0 when there is none) has a 1, so that this row becomes all 0 and its complement all 1, and writes
F1_w.txt (the rows that are not all 0), F0_w.txt (the complement of F1_w.txt) and, when there is such a pair,
S15_w.txt (the rows that are neither all 0 nor all 1). The blocks found here: S13_19.txt (228 rows: 12 cyclic orbits; weights 1..3); S13_20.txt (240 rows: 12 cyclic orbits; weights 1..3); S13_21.txt (252 rows: 12 cyclic orbits; weights 1..3); S13_23.txt (276 rows: 12 cyclic orbits; weights 1..3); S24_19.txt (255 rows: 13 cyclic orbits and 8 further rows; weights 2..4); S24_23.txt (314 rows: 13 cyclic orbits and 15 further rows; weights 2..4); S35_19.txt (the complement of S13_19.txt; weights 3..5); S35_20.txt (the complement of S13_20.txt; weights 3..5); S35_21.txt (the complement of S13_21.txt; weights 3..5); S35_23.txt (the complement of S13_23.txt; weights 3..5).
No array of J. Torres-Jimenez is an ingredient or a start (Rule 6).

Program: `python3 tools/construction_cert.py submissions/bai-xundi-2026-12-cert4/<certificate>` rebuilds and checks each
array; the checker tests every block file on all 6-sets of its columns for the weights it is said to cover.
The new blocks: `programs/cycw.c` (cc -O3 -o cycw cycw.c -lm; arguments t k m wlo whi seed seconds T prefix,
and -i FILE to start from the words of FILE)
takes m words of length k with all their cyclic shifts as rows and anneals on one 6-set of every rotation class
(the orbit idea of Meagher and Stevens 2005; random start; a move flips one bit of one word, half of the moves
aimed at an uncovered pattern). It reached 0 uncovered patterns for: S13_19.txt from `cycw 6 19 12 1 3 1 60 0.5 a` continued by `cycw 6 19 12 1 3 2 2400 0.5 b -i a_gen.txt` (stopped after about 9 minutes) and `cycw 6 19 12 1 3 71 1000 0.5 c -i b_gen.txt` (reached 0 after 429 seconds); S13_20.txt from `cycw 6 20 12 1 3 1 900 0.5 a` (stopped after about 5 minutes) continued by `cycw 6 20 12 1 3 81 1200 0.5 b -i a_gen.txt` (reached 0 after 224 seconds); S13_21.txt from `cycw 6 21 12 1 3 91 960 0.5 a`; S13_23.txt from `cycw 6 23 12 1 3 1 3000 0.5 a` continued by `cycw 6 23 12 1 3 21 3000 0.5 b -i a_gen.txt`, `cycw 6 23 12 1 3 31 2700 0.5 c -i b_gen.txt` and `cycw 6 23 12 1 3 43 1800 0.5 d -i c_gen.txt` (the first two stopped after about 10 and 6 minutes, the last reached 0 after 504 seconds); the words are in
programs/starts/ and the block is their cyclic shifts. For two blocks, with fewer orbits,
it did not reach 0: `cycw 6 19 13 2 4 1 60 0.5 a` continued by `cycw 6 19 13 2 4 2 2400 0.5 b -i a_gen.txt` (stopped after about 12 minutes) stopped at two uncovered patterns and `python3 programs/fill.py 6 19 2 4 programs/starts/S24_19_gen.txt S24_19.txt 10` added 8 rows (the fewest that cover what is left, by its exact search); `cycw 6 23 13 2 4 21 3000 0.5 a` (stopped after about 6 minutes) continued by `cycw 6 23 13 2 4 32 2700 0.5 b -i a_gen.txt` stopped at four uncovered patterns and `python3 programs/fill.py 6 23 2 4 programs/starts/S24_23_gen.txt S24_23.txt 40` added 15 rows (a greedy cover, the best of 40 tries; the exact search is not run above 62 holes). fill.py lists the pairs of a 6-set and a pattern that no row shows and
adds rows that cover them; it checks its result on all 6-sets. The annealing depends on the seed and on timing, so the word files are its record; fill.py is
deterministic.
`programs/cz_mix.py` chooses the cheapest numbers of blocks of each kind for the given widths and writes the
certificate; `python3 programs/cz6_build.py <folder with the block files> programs/cz6_list.txt` runs it for
the 36 lines of programs/cz6_list.txt (CA_TOOLS set to the root of ca-tools). `programs/plan6.py <folder>` lists
the width choices (and further columns) that are below table/ca_frame.csv, and `programs/sel6.py` keeps, for every
row of the table, the smallest of these arrays with at least as many columns (and no more columns than the widest
row, k = 10051): that is programs/cz6_list.txt.

AI tools used: yes
