# bai-xundi-2026-12-postopt2big: 3 covering arrays of strength 2 and 3 below the table by post-optimisation of table arrays

Construction: post-optimisation of covering arrays of the table, the same method as bai-xundi-2026-12-postopt. A row
of a table array (the table's CA(1046; 2, 626, 22), CA(18023; 3, 27, 24) and CA(19536; 3, 28, 23)) is deleted and the
t-tuples it alone covered are covered again by tabu search on single entries (the randomized post-optimisation of
P. Nayeri, C. J. Colbourn and G. Konjevod, Eur. J. Combin. 34 (2013) 91-103, doi:10.1016/j.ejc.2012.07.017, with the
tabu search of K. J. Nurmela, Discrete Appl. Math. 138 (2004) 143-152, doi:10.1016/S0166-218X(03)00291-9), repeated
while it succeeds, from 1046 to 1044, from 18023 to 18008 and from 19536 to 19369 rows. The array files are 1.6, 1.2
and 1.3 MiB as text, so they are kept apart from bai-xundi-2026-12-postopt2.

Built from: arrays of the table (table/arrays/, named with their array_sha256 in claims.csv). The starting arrays and
their authors (named first in credit), with the arrays of this folder that come from each, are:

- CA(1046; 2, 626, 22) (Oleksii Kukuiev): CA(1044; 2, 626, 22)
- CA(18023; 3, 27, 24) (Craig Vander Galien): CA(18008; 3, 27, 24)
- CA(19536; 3, 28, 23) (Craig Vander Galien): CA(19369; 3, 28, 23)

Program: programs/cas_core.h (the search: coverage counts for every t-set of columns, moves that set one cell, chosen
from a random uncovered tuple, with a tabu list on cells) and its driver programs/cas_cpu.c (OpenMP, one search chain per
thread); programs/cas_gpu.cu runs the same chains on a GPU, one chain per GPU thread. Build:
`gcc -O3 -march=native -fopenmp -DT=t cas_cpu.c -o cas<t> -lm` for strength t, and with `-DCNT16` added for N > 255.
Usage: `cas<t> -k K -v V -N N -s START -c 4 -t SECONDS -o OUT --tabu 2 --noise 0 [--descend] --stopat N_TARGET`. START is an
array with at most K columns (a table array is first cut to its first K columns); missing columns and rows are filled
with random symbols, and rows beyond N are removed greedily first (the row that alone covers the fewest tuples). With --descend, after each complete array the next row is
removed. Row deletion uses START = the table array and --descend. The search is stochastic and took seconds to minutes per step, so the array files are their own record;
every array of this folder was checked exhaustively.

AI tools used: yes
