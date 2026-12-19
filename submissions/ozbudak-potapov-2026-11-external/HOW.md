# Four covering arrays from surjections over finite abelian groups, kept in a public record

Four covering arrays of Ferruh Ozbudak and Vladimir N. Potapov which are larger than 50 MiB as text. They are
constructed in the paper
F. Ozbudak and V. N. Potapov, Covering arrays from surjections over finite abelian groups (manuscript, 2026),
by the construction (a) of the folder ozbudak-potapov-2026-11. The four files are kept in the public record
F. Ozbudak and V. N. Potapov, Covering arrays from surjections over finite abelian groups: Supplementary file and arrays, Zenodo, 2026,
doi:10.5281/zenodo.24653969 (https://doi.org/10.5281/zenodo.24653969), and external.csv names them there.

Construction: Syndrome construction (union of cosets of the kernel of a parity check matrix). Let G be a finite
abelian group of order v, let B be an r x s integer matrix, k = r + s and H = [-B^T I_s]. For a list
X = (x_1, ..., x_m) of elements of G^s (the syndromes) the array A(H, X) has the rows

    (y, B^T y + x_z),   y in G^r,   z = 1, ..., m.

It is the union of m cosets of the kernel of H in G^k and has v^r m rows. For the lists X below it is a covering
array of strength t = r + 1.

Built from: nothing. All arrays are built from scratch. No array of the table and no array of another author was
used as a start or as an ingredient. The table contains other arrays which are unions of cosets of linear codes;
none of them was used here.

AI tools used: yes

Program: The arrays are rebuilt exactly from the following description.

Order of the rows: z = 1, ..., m (outer loop); for each z the vectors y in lexicographic order, the first entry of
y being the most significant one, and the elements in the order of their symbols 0, 1, 2, .... For the cyclic
group Z_v the symbols are the residues 0, ..., v-1. Each row is written in one line, the symbols are separated by
single spaces and every line ends with a line feed.

Array 1: CA_5622144_5_7_22.txt, CA(5622144; 5, 7, 22), 100176384 bytes as text.
  Group G = Z_22 (the symbols are the residues).
  r = 4, s = 3, the rows of B: 0 1 1; 1 0 1; 1 1 0; 1 1 1.
  m = 24 syndromes x_z, z = 1, ..., 24, each written as its 3 entries:
    10 21 21; 18 20 13; 4 19 16; 1 18 8; 20 6 11; 6 5 14; 3 15 17; 11 3 9; 8 2 1; 5 12 4; 13 11 7; 16 4 12; 19 1 2; 0 9 3; 14 17 15; 17 14 5; 9 11 6; 12 8 18; 15 16 19; 7 13 20; 21 10 10; 2 7 11; 0 0 0; 13 4 15.
  sha256 of the file: a0daf6fb2501e79e0d74bfd799a31dd19a62d0930f0b1243fee3cd26360ca34c

Array 2: CA_6324912_5_8_22.txt, CA(6324912; 5, 8, 22), 128798208 bytes as text.
  Group G = Z_22 (the symbols are the residues).
  r = 4, s = 4, the rows of B: 1 -1 0 1; 1 -1 -1 0; 0 1 -1 -1; 1 0 -1 -1.
  m = 27 syndromes x_z, z = 1, ..., 27, each written as its 4 entries:
    21 1 11 14; 0 13 3 9; 1 14 6 4; 13 4 20 10; 3 5 1 16; 4 6 4 11; 16 18 18 17; 17 19 21 12; 18 9 13 7; 19 10 16 2; 9 0 8 8; 20 21 8 2; 12 11 2 14; 15 12 7 15; 7 13 12 5; 10 14 17 6; 2 15 0 18; 5 16 5 19; 8 17 10 20; 11 7 4 21; 14 19 20 0; 6 20 3 12; 6 8 14 15; 4 2 19 2; 3 4 15 3; 15 1 4 1; 12 3 9 13.
  sha256 of the file: 7ec47fd925ef1629ce29c3bb827233eb92e53c1eeedb7f9c3f6adf7b55915105

Array 3: CA_14428125_6_8_15.txt, CA(14428125; 6, 8, 15), 269325000 bytes as text.
  Group G = Z_15 (the symbols are the residues).
  r = 5, s = 3, the rows of B: 0 1 1; 1 0 1; 1 1 0; 1 1 1; 0 -1 1.
  m = 19 syndromes x_z, z = 1, ..., 19, each written as its 3 entries:
    11 2 14; 3 1 1; 13 10 3; 1 14 13; 3 11 8; 10 5 5; 5 7 11; 7 3 12; 12 10 6; 0 0 7; 4 13 8; 6 9 0; 3 13 14; 9 8 10; 0 12 2; 8 0 4; 14 4 7; 2 6 2; 10 11 9.
  sha256 of the file: d3b4c5da21064a152f8d0ec2b726610830855f8e715a2431cb3d09da3b1d2bd2

Array 4: CA_102102525_6_8_21.txt, CA(102102525; 6, 8, 21), 2061498600 bytes as text.
  Group G = Z_21 (the symbols are the residues).
  r = 5, s = 3, the rows of B: 0 1 1; 1 0 1; 1 1 0; 1 1 1; 0 -1 1.
  m = 25 syndromes x_z, z = 1, ..., 25, each written as its 3 entries:
    15 8 16; 3 2 13; 12 17 17; 7 11 0; 2 5 11; 18 20 15; 6 14 19; 8 15 7; 11 12 19; 14 9 10; 17 6 8; 20 3 20; 2 0 18; 5 18 9; 4 19 2; 16 7 1; 7 16 14; 19 4 13; 10 13 12; 1 1 4; 13 10 3; 9 14 6; 12 8 14; 18 8 18; 0 2 5.
  sha256 of the file: a114b32d3365b26f340df8768a04e5c9d1403dd18a243faa05d2e25234171818

The syndromes were found by a computer search. They are part of the description above, so that no search is needed
in order to rebuild the arrays. The four lists are also the Systems 14, 18, 16 and 17 in Part 1 of the file
supplementary_systems.txt of the record.

In the record each array is the only member of a zip archive with the same name: CA_5622144_5_7_22.zip,
CA_6324912_5_8_22.zip, CA_14428125_6_8_15.zip and CA_102102525_6_8_21.zip.

Checks: for the four arrays all rows were generated and for every set of t columns the t-tuples were counted.

The other arrays of the same paper are submitted in the folders ozbudak-potapov-2026-11 (fourteen arrays) and
ozbudak-potapov-phf-2026-11 (a construction certificate).
