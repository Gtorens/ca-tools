Construction: Extend two 256-row strength-three blocks over GF(4) whose union covers strength four on 17 columns. Assign labels 0 and 1 to the first block and labels 2 and 3 to the second. For each block, color its message points with two colors and duplicate selected points with the other color. Every four-point message line defined by fixing a triple of old columns sees both colors. Thus all triples of old columns together with the new column are covered. Keeping every original message preserves coverage of every four old columns.

Built from: Both blocks were generated from finite-field formulas. Tzanakis, Moura, Panario and Stevens give the LFSR method (Discrete Mathematics 339, 2016, 1158–1171, DOI 10.1016/j.disc.2015.10.040). See also Tzanakis' slide 34, which specifies a stride of five for the 17-column example. The use of line colors and overlapping blocking sets to add a column is related to Bai, DOI 10.5281/zenodo.23787051, especially Sections 3 and 5. Brown's “Monochromatic affine lines in finite vector spaces”, Fact 3, gives a bichromatic AG(2,4) example. Our explicit labeling below uses the triple directions of the two LFSR blocks. All array entries were computed from these mathematical ingredients.

Program: The following certificate fixes every field, coordinate, ordering and row. Rebuilding from it requires only polynomial arithmetic over GF(2). Form GF(256) with primitive element a satisfying a^8 + a^4 + a^3 + a^2 + 1 = 0. Embed GF(4) by identifying its symbols 0, 1, 2, 3 with 0, 1, a^85, a^170. Express each element of GF(256) uniquely on the ordered GF(4) basis (1,a,a^2,a^3), writing the coefficients in that order. In GF(4), addition is bitwise XOR on the symbol labels, and 2 times 2 equals 3.

Use blocks in order e=1,7. In block e, for old column j=0,...,16 use the four coordinates of a^(5*j*e), exponent reduced modulo 255, as generator column g_j. Enumerate the 256 messages m=(m0,m1,m2,m3) lexicographically with m0 changing slowest. The old entries are dot(m,g_j) in GF(4). Let u=64*m0+16*m1+4*m2+m3. For the current block read bit u of its label string from left to right starting at zero. Append that bit in block one, or that bit plus two in block two. If u appears in the duplicate list, immediately after this row write its old entries again and complement the bit before adding the block offset.

Search: A bounded SAT neighborhood search used the four-translation symmetry of the 584-row certificate to work on 64 message classes. Seed 108, zero-based attempt 1, fixed six single-color classes. Glucose 4 found a feasible assignment with eight double-color classes under a totalizer bound of eight. Expanding the same solution in each block gives 32 duplicate messages per block.

Both blocks, binary labels in message order

```text
0010110111100010111000010001110110111000100001110100011110110100101110100000000001010111000000000000000011101010000000000101110110010011101100000011011000000111111000000110110000001101110010011011100010110001010001110010011111100100111000101000110100011101
```

Both blocks, duplicate message indices

```text
1 13 20 24 39 43 50 62 73 76 89 92 99 102 115 118 141 143 152 154 165 167 176 178 197 206 208 219 228 239 241 250
```

The resulting 576-by-18 array uses ASCII spaces, LF line endings and a final LF. Its SHA-256 is `5b1724c83f1d8dba0989caf4187195b28809c5593ffdc2665e970553e46cce8a`. Run `python ca_verify.py array.txt 4 4` in a ca-tools checkout with the array at the indicated path. The check covers all 3,060 four-column subsets.

AI tools used: yes
