# CA(127; 4, 8, 3)

Construction: Develop three ternary starter words under the affine column group AGL(1,8) and simultaneous negation of all symbols modulo 3. The starters `00000000`, `00011121`, and `11112222` give disjoint orbits of 1, 112, and 14 distinct rows, respectively. The first orbit supplies the all-zero row.

Built from: nothing. The search selected the three orbits from all ternary words of length eight. The starter words above are the complete input to the reconstruction.

The columns, from left to right, have labels 0 through 7 in GF(8) = GF(2)[x]/(x³ + x + 1). Label `4*b2 + 2*b1 + b0` represents `b2*x² + b1*x + b0`. The least significant bit is the constant coefficient. Addition is XOR. For each starter `w`, each nonzero field element `a`, each field element `b`, and each sign `e` in {+1, −1}, take the row whose entry at column `i` is `e * w[a*i + b] mod 3`. The index uses GF(8) arithmetic. The symbol uses ordinary arithmetic modulo 3.

The group-development precedent is K. Meagher and B. Stevens, *Group construction of covering arrays*, Journal of Combinatorial Designs 13 (2005), 70–77, table reference `group-ms2005`. Here the affine action permutes eight columns and the symbol action fixes zero. Christopher Smolen also used set cover over affine column orbits in this repository, for binary strength-six arrays and with signed affine column orbits for strength five. [Meagher and Stevens](https://doi.org/10.1002/jcd.20035) · [Smolen’s orbit search](https://github.com/chrispbsmolen/ca-tools/tree/d89d7bcc46729e1b04be2a377ab5494c38dca798/submissions/smolen-2026-12-t6-orbit-cover) · [Smolen’s signed orbits](https://github.com/chrispbsmolen/ca-tools/tree/d89d7bcc46729e1b04be2a377ab5494c38dca798/submissions/smolen-2026-12-t5-signed-orbit)

Program: Save the following block as `regenerate.py` and run `python3 regenerate.py > CA_127_4_8_3.txt` in a fresh directory. The program needs only Python 3's standard library and writes canonical ASCII text with a line feed after every row.

```python
import sys


def multiply(a, b):
    """Multiply two GF(8) labels modulo x^3 + x + 1."""
    result = 0
    while b:
        if b & 1:
            result ^= a
        b >>= 1
        a <<= 1
        if a & 0b1000:
            a ^= 0b1011
    return result


rows = set()
for starter, size in [("00000000", 1), ("00011121", 112), ("11112222", 14)]:
    word = tuple(map(int, starter))
    orbit = set()
    for a in range(1, 8):
        for b in range(8):
            indices = [multiply(a, i) ^ b for i in range(8)]
            for sign in (1, -1):
                orbit.add(tuple((sign * word[j]) % 3 for j in indices))
    assert len(orbit) == size and rows.isdisjoint(orbit)
    rows.update(orbit)

for row in sorted(rows):
    sys.stdout.buffer.write((" ".join(map(str, row)) + "\n").encode("ascii"))
```

Search provenance: The search partitioned the 3⁸ possible rows into 73 orbits under the specified action. One Boolean variable per orbit selected all its rows at a cost equal to its size. For each four-column interaction, at least one selected orbit had to cover it. Grouping interactions with identical lists of eligible orbits gave 55 distinct coverage constraints. OR-Tools CP-SAT 9.14.6206 ran with one solver worker, its default random seed and a 12-second limit. The model asked for a feasible union of at most 134 rows. It returned the three orbits above. The minimum size at these parameters remains open.

AI tools used: yes

Verification: For each of the 70 choices of four columns, exhaustive projection gives all 81 ordered ternary words, covering all 5,670 interactions. The canonical file contains 127 distinct rows, eight columns, and 2,032 bytes. Its SHA-256 is `dfac76000c804fd144f27ab01a7003fa287b638ded8370d386fee378ce622c8c`.

Prior reported sizes: The table records 135 rows at nine columns from the November 2024 Colbourn snapshot. Christopher Smolen supplied its explicit witness by deriving a strength-four array from strength five. Deleting a column gives the 135-row bound at eight columns. Chris Dzoba publicly released a 129-row array for exactly these parameters on 2026-10-21. This witness lowers the table value by eight rows and Dzoba’s public upper bound by two. [Table entry](https://coveringarraytools.org/ca/135/4/9/3/) · [Chris Dzoba’s arrays](https://github.com/dzoba/covering-arrays-2026)

Credit: Craig Vander Galien

License: The submitted array is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
