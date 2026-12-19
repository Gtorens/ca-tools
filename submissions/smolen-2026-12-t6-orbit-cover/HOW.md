# How these arrays were built

Construction: arrays invariant under a group acting on the columns, whose rows are unions of word orbits chosen by an
exact set cover over every short word orbit, with the words then fixed by exact SAT.

CA(179; 6, 16, 2), CA(222; 6, 17, 2) and CA(255; 6, 18, 2).

1. The group. G acts on the columns. CA(179; 6, 16, 2): columns = GF(16) (modulus x^4+x+1), G = the 16 translations and
   multiplication by w^3 (order 5), |G| = 80. CA(222; 6, 17, 2): columns = residues mod 17, G = <x -> x+1, x -> 9x>,
   |G| = 136. CA(255; 6, 18, 2): the same group on columns 0 to 16 with column 17 fixed (the group of the table's
   CA(259; 6, 18, 2)).

2. The universe. Every binary word of length k (all 2^k of them) is sorted into its G-orbit. An array made of whole
   G-orbits covers a set S of six columns exactly when it covers every image of S, so it is enough to ask the covering
   condition for one representative of each G-orbit of 6-sets, with all 64 patterns.

3. The set cover. Every orbit of at most a given number of rows is a candidate (constant words are orbits of size 1 and
   may or may not be used). programs/gcover.py asks CP-SAT (OR-Tools 9.15) for orbits that cover every
   (representative 6-set, pattern) pair with at most the target number of rows. Earlier models fixed the orbit sizes and
   all constant rows in advance; letting the solver choose them is what found these arrays.

4. Reproducibility. For CA(222; 6, 17, 2) the set cover itself is deterministic (one worker, random seed 1) and proves
   222 optimal within its universe. For the other two, the set cover was found with two workers, which is not
   reproducible run to run, so the orbit shape it found (orbit sizes and stabilizer subgroups, programs/shape_S5.txt and
   programs/shape_k18.txt) is kept as data and the words are found from it by exact SAT (CaDiCaL 1.5.3, no random
   numbers). programs/recipe.sh rebuilds all three files and compares them byte for byte; programs/recipe_log.txt
   records two complete runs.

Each array was checked exactly with ca_verify on all sets of six columns, and with a separate brute-force check.
None has the fingerprint of a Torres-Jimenez array or of a withdrawn file.

Built from: nothing; no input array. No array of Torres-Jimenez is an ingredient or start.

Program: programs/recipe.sh (programs/gcover.py, programs/geager.py, programs/recipe_k17.py, programs/recipe_k16_sat.py,
programs/recipe_k18_sat.py, programs/shape_S5.txt, programs/shape_k18.txt). Needs python 3 with numpy, ortools and
python-sat. From this folder: bash programs/recipe.sh

AI tools used: yes
