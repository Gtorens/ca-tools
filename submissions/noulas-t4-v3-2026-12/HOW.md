# noulas-t4-v3-2026-12: two strength-4 ternary covering arrays below the table

Construction: column extension. One column is added to a fixed base array by simulated annealing on the entries of
the new column (Colext-style; see Torres-Jimenez, Acevedo-Juarez and Avila-George 2021, CA extender). Every uncovered
4-tuple then involves the new column. Two such tuples clash if they require different symbols in a shared column,
so the fewest new rows that can cover them is the chromatic number of this clash graph. That is computed exactly
with OR-Tools CP-SAT (DSATUR gives the first upper bound).
Row-deletion post-optimisation (Nayeri, Colbourn and Konjevod 2013): remove s rows, biased towards rows with few
uniquely covered tuples, and re-pack the uncovered tuples into new rows by randomised DSATUR colouring of the clash
graph. The result is accepted if it uses no more rows.

Built from: table/arrays/CA_297_4_27_3.txt (Craig Vander Galien, "group orbit", entered 2026-12-08) for
CA(303; 4, 28, 3); CA(303; 4, 28, 3) of this submission for CA(312; 4, 29, 3).

Program: programs are not in this folder. Recipe:
1. CA(303; 4, 28, 3): base = CA_297_4_27_3.txt. Add one column, optimised by simulated annealing (2 restarts,
   20,000,000 moves each, seed 13). Uncovered 4-tuples left after the SA: 45. CP-SAT colouring of the clash graph
   gives 6 colours (5 is proven infeasible), so 297 + 6 = 303 rows. The new rows are the 297 base rows with the new
   column, followed by the 6 added rows.
2. CA(312; 4, 29, 3): same column-extension + CP-SAT colouring applied to CA(303; 4, 28, 3), giving 315 rows.
   Then the large-neighbourhood search removes s in 2..10 rows and re-colours; it reached 312 rows.
Verification: each array was checked exhaustively (every 4-set of columns shows all 81 tuples) by two independently
written programs, one in numpy and one in C. SHA-256 (array text, as submitted):
- CA_303_4_28_3.txt 166b8428172dae842d54ee2e36a7db5f23ffb3153ed6e50038322c1860caf325
- CA_312_4_29_3.txt 2c70ef49a8f88a8021670ee84ba7c74368e98b2691101a29a0b734815be9a37e

AI tools used: yes
