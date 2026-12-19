# Binary covering arrays of strength 7 to 10 from permutation groups

Construction: group construction (Meagher and Stevens 2005). Each array is a union of orbits of binary rows under a permutation group on the
columns, most of them combined with complementation. The groups are subgroups of classical groups (affine, projective, Mathieu, symmetric groups
acting on pairs...) and direct products of two such groups. For each group, orbits are chosen by a local search with element weights on the
weighted set cover problem (one representative per orbit of t-sets of columns).
Groups were first drawn at random; then a small neural network, trained from scratch only on the results of the previous searches, chose most of
the groups to try, and subgroups of the best groups were searched starting from their arrays.
Built from: N/A (no array of the table was used)
Program: recipes.json gives, for every array, the generators of the group and one row per orbit; rebuild.py rebuilds the arrays from it.
AI tools used: yes

Every array was checked exhaustively by two separate programs (all t-sets of columns, all 2^t patterns), without using the symmetry.
