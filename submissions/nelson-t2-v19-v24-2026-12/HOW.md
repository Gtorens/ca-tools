# Two cyclic cover starters for strength two

Construction: Cyclic cover starters with one fixed symbol and reflection symmetry, found by simulated annealing.
Built from: N/A
Program: Save the Python block as rebuild.py and run python rebuild.py with Python 3.13 in an empty folder.
AI tools used: yes

We used the construction of J. R. Lobb, C. J. Colbourn, P. Danziger, B. Stevens and
J. Torres-Jimenez, [Cover starters for covering arrays of strength two](https://doi.org/10.1016/j.disc.2011.10.026),
Discrete Mathematics 312 (2012), 943-956.

We fixed symbol g at position zero and chose the other entries from the
residues modulo g. Starting from random entries, each move changed a pair
of positions i and k-i together. We minimized the number of missing
differences summed over distances 1 through (k-1)/2.

| Columns k | Fixed symbol g | Seed | Temperature | Rows |
|---|---|---|---|---|
| 33 | 18 | 9018 | 0.8 | 595 |
| 43 | 23 | 9008 | 1.1 | 990 |

The program uses the successful starters directly. At each nonzero
distance it checks that every residue occurs as a difference. For any
desired pair of residues, rotate a pair with the right difference into
the two columns and translate it to the desired values. Rotating the
fixed symbol into one column gives every pair with just one fixed
symbol as the other entry varies. The last row covers the pair (g,g).

```python
from pathlib import Path

starters = [
    "18 1 10 6 15 15 4 3 0 6 14 14 16 2 15 15 3 3 15 15 2 16 14 14 6 0 3 4 15 15 6 10 1",
    "23 19 1 6 7 21 17 9 18 12 21 0 16 5 13 8 15 12 17 4 20 11 11 20 4 17 12 15 8 13 5 16 0 21 12 18 9 17 21 7 6 1 19",
]
for line in starters:
    s = list(map(int, line.split()))
    k, g = len(s), s[0]
    assert s[1:] == s[:0:-1] and all(0 <= x < g for x in s[1:])
    for d in range(1, k):
        pairs = zip(s, s[d:] + s[:d])
        assert {(y-x) % g for x,y in pairs if x < g and y < g} == set(range(g))
    rows = []
    for h in range(k):
        shifted = s[-h:] + s[:-h]
        for a in range(g):
            rows.append([g if x == g else (x+a) % g for x in shifted])
    rows.append([g]*k)
    data = "".join(" ".join(map(str, row)) + "\n" for row in rows)
    Path(f"CA_{len(rows)}_2_{k}_{g+1}.txt").write_bytes(data.encode("ascii"))
```

Both arrays are offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
