# smolen-2026-11-sweep-six: six arrays found on file by the sweep of 2026-11-24, after their provenance reads

These arrays were built here and verified, then sat on file without being submitted. Each was read back to where it came from before this submission: no array of another author is a start or an ingredient, and no Torres-Jimenez array is used (his constructions are cited as methods).

Construction: per row in claims.csv.
- CA(32; 2, 1447, 3): the 32-row line of smolen-2026-11-t2v3-32rows-recipe (profile product of this project's CA(15; 2, 20, 3) and CA(20; 2, 61, 3), then one column at a time), run on from the table's CA(32; 2, 1390, 3). Beats the table's 33.
- CA(34; 2, 2704, 3): direct product of this project's CA(18; 2, 52, 3) with itself, two rows saved. Beats the table's 35.
- CA(49; 2, 343, 4), CA(75; 2, 318, 5), CA(153; 2, 708, 7): PCA products of a Bose orthogonal array and this project's CA(37; 2, 72, 4), CA(55; 2, 55, 5) and CA(111; 2, 91, 7). Each equals a cited size that had no array.
- CA(67; 3, 1936, 2): the Power CT construction of Colbourn and Torres-Jimenez as built by the CAs package (Bush array over GF(11), a Paley CA(12; 3, 11, 2) and a doubled CA(8; 3, 4, 2)). Equals a cited size that had no array.

Built from: the table's own arrays named above, the Bose and Bush orthogonal arrays, and the CAs package's constructions.

Program: programs/recipe_1447.sh (ext2t.c, pprod.py and the two ingredient files of the 32-row recipe); programs/build_tree.R with the nodes_*.csv files for the four products (CAs productCA and productPCA, run by the construction engine on 2026-11-18); programs/build_67.R (CAs 0.25.2). Every array was checked exactly with ca_verify.

A search of the literature since Colbourn's 2024 table found no published array at or below 32 rows for k = 1447 or 34 rows for k = 2704, v = 3.

AI tools used: yes
