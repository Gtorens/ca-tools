Construction: Bush index-one orthogonal array with column-dependent erasures and a bipartite matching between missing interactions and cells.

Built from: N/A

Program: Compile direct.cpp with `c++ -std=c++17 -O3 direct.cpp -o direct`. Run `./direct t-k-v` for each triple in claims.csv. The recipe below specifies the arrays independently of that program.

AI tools used: yes

## Starting rows

Use q = k − 1, d = q − v. Compute in GF(q). For extension fields encode
elements by base-p digits with the constant coefficient least significant.
The moduli at q = 16, 25, 27 are X⁴ + X + 1, X² + 2 and X³ + 2X + 1,
respectively. Other fields use residues modulo q.

Enumerate row numbers 0 through q^t − 1, with their base-q digits giving
the polynomial coefficients, constant first. The columns are evaluations
at 0 through q − 1, then the coefficient of X^(t−1) at infinity.
Subtract a shift from each column in the field. Starting at the seed in
claims.csv, perform these three updates once per column, including infinity,
in unsigned 32-bit arithmetic. The shift is the resulting state modulo q.

```
state ^= state << 13
state ^= state >> 17
state ^= state << 5
```

Erase labels 0 through d − 1. Sort rows by decreasing count of erasures,
breaking ties by increasing original row number. Delete the first q^t − N
rows in this order.

## Restoring all missing interactions

For each deleted row in sorted order and each lexicographically increasing
t-subset of its nonerased columns, require its tuple of labels. For each
such demand, try its columns in ascending order as the repair position y.
For each y try every erased label in increasing order. Replacing the
demand's value at y by that label specifies a unique original row W by
interpolation. If W survives, the erased cell (W,y) is an option.

Match each demand to a different option by breadth-first augmenting paths.
Start at the new demand. For an occupied option enqueue its owner the
first time that option is visited during the search. On the first unused
option take the alternating path back to the start and flip it. The final
assignment fills each matched cell with the corresponding demand's value
at y. Fill unmatched erasures with d. Output the kept rows in increasing
original row number, subtracting d from every label.

Before deletion each tuple has one witness by polynomial interpolation.
Either a tuple of nonerased labels retains its witness or its matched
row reproduces it exactly. No assignment changes a nonerased cell.
The program checks every matched witness against the other t−1 positions.

## Attribution

The starting construction follows K. A. Bush's orthogonal arrays of index
unity. Related methods include symbol fusion by Colbourn, Kéri, Rivas
Soriano and Schlage-Puchta and the nonuniform erasure and reassignment
work in the ca-tools table, including Craig Vander Galien's
`vandergalien-family-r5-g2a`. No existing array file was used.
