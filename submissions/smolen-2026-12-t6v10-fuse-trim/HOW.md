# How this array was built

Construction: the Bush orthogonal array over GF(11), with one symbol fused, and then every row that no 6-tuple needs deleted.

CA(1767610; 6, 12, 10).

1. The start is the table's own CA(1771559; 6, 12, 10), file table/arrays/CA_1771559_6_12_10.txt.gz. It is the Bush orthogonal array OA(11^6; 6, 12, 11) (K. A. Bush, 1952) with the symbol 10 fused into the others by Lemma 3.1 of Colbourn, Keri, Rivas Soriano and Schlage-Puchta (2010), which removes two rows. Its construction certificate is in submissions/smolen-2026-11-bush-fuse-1.
2. Fusing leaves many 6-tuples covered more than once. For every set of 6 columns the program counts how often each 6-tuple of symbols appears, and marks a row as needed when it is the only row showing some tuple. 3949 rows are never needed.
3. Those 3949 rows are deleted together, and every 6-set is counted again to confirm that each of the 10^6 tuples still appears. After the deletion no further row can go, so the program stops.

Built from: table/arrays/CA_1771559_6_12_10.txt.gz (the table's own array, see above).

Program: programs/greedy.c with programs/recipe.sh in this folder (`sh submissions/smolen-2026-12-t6v10-fuse-trim/programs/recipe.sh` from the repository root). Deterministic: no search and no random choices. The rows kept are rows of the starting array, unchanged and in the same order.

AI tools used: yes
