# bai-xundi-2026-12-cert5: three strength-3 arrays with 6 symbols (Power CZ with narrow rows) and three strength-2 arrays with 23 symbols (products)

Six construction certificates. The sizes, with the smallest N of table/ca_frame.csv at this k or wider (main at 81ed105):

    CA(2012; 2, 27600, 23)   product, 1035 + 989 - 1 - 11                     table: 2027
    CA(2021; 2, 28175, 23)   product, 1035 + 996 - 1 - 9                      table: 2027
    CA(2026; 2, 28750, 23)   product, 1035 + 1000 - 1 - 8                     table: 2031
    CA(2799; 3, 12464, 6)    Power CZ, GF(121), narrow row 103, 1 further column   table: 2886
    CA(2885; 3, 12688, 6)    Power CZ, GF(128), narrow rows 104 and 122           table: 2886
    CA(2986; 3, 14884, 6)    Power CZ, GF(128), narrow rows 122 and 122           table: 3029

None is above table/derived.csv.

Construction, strength 3: Power CZ, C. J. Colbourn and J. Zhou, Improving two recursive constructions for covering
arrays, J. Stat. Theory Pract. 6 (2012) 30-47, doi:10.1080/15598608.2012.647489, Theorem 2.2 with Lemma 2.3, on the
Reed-Solomon hash family of the polynomials of degree below 2 over GF(q) at M = 4 points. Every row of the hash family
takes a block CA(N_q; 3, q, 6) of the table. Narrow rows: at the point infinity (the leading coefficient) and at the
point 0 (the constant term) only the polynomials whose value there has one of the field codes 0..w-1 are kept, so
these rows have w symbols and take the smaller block CA(N_w; 3, w, 6); then k = w1 w2 with two narrow rows and
k = w1 q with one, and N = (4 - r) N_q + N_w1 (+ N_w2). The array with k = 12464 also has one further column that
takes a symbol of its own in every row (blocks on q + 1 columns). Field, narrow widths and blocks of every array are
in its certificate and in the column construction of constructions.csv.

Construction, strength 2: the product of C. J. Colbourn and J. Torres-Jimenez, Profiles of covering arrays of
strength two, J. Algorithms Comput. 44 (2013) 31-59, Corollary 4.3 (with the direct product of Colbourn, Martirosyan,
Mullen, Shasha, Sherwood and Yucas 2006, doi:10.1002/jcd.20065). From a CA(N1; 2, k1, v) with a set S of rows that
differ pairwise in every column and a CA(N2; 2, k2, v) with such a set T, |S| + |T| <= v, it gives a
CA(N1 + N2 - |S| - |T|; 2, k1 k2, v). Here the first ingredient is CA(1035; 2, 575, 23) with one such row, the
second CA(989; 2, 48, 23), CA(996; 2, 49, 23) or CA(1000; 2, 50, 23) with 11, 9 or 8 such rows.

Built from: rows of the table only (VERIFIED arrays of table/arrays/, named with their array_sha256 in the
certificates and constructions.csv): for t = 3, CA(624; 3, 104, 6) of Christopher Smolen, CA(725; 3, 122, 6)
(post-optimised from the CA(726; 3, 122, 6) of Christopher Smolen) and CA(768; 3, 128, 6) (cyclotomy of
C. J. Colbourn, from the CAs package); for t = 2, CA(1035; 2, 575, 23) of Christopher Smolen and CA(989; 2, 48, 23),
CA(996; 2, 49, 23), CA(1000; 2, 50, 23) of Li Haoqian. No array of J. Torres-Jimenez is an ingredient or a start
(Rule 6).

Program: `python3 tools/construction_cert.py submissions/bai-xundi-2026-12-cert5/<certificate>` rebuilds and checks
each array. The Power CZ parameters were found by `programs/pcz_engine.py` (Python 3; run from programs/ with CA_TOOLS
set to the root of ca-tools; it lists for every field size, e, number of narrow rows and further columns the sizes
below table/ca_frame.csv, from the VERIFIED arrays of the table that are not of the withdrawn repository), and the
certificates were written by `programs/pcz_cert.py OUTDIR` from its list (programs/pcz_points.json). The products
were found by the programs of submission bai-xundi-2026-12-cert (submissions/bai-xundi-2026-12-cert/programs/,
described in its HOW.md), run again on main 81ed105 for the strength-2 arrays added since. No random search is
involved.

AI tools used: yes
