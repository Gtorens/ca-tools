# A strength-two covering array for 47 columns on 24 symbols

Construction: One-fixed-symbol cyclic cover starter with reflection symmetry.
Built from: N/A
Program: Save the Python block below as rebuild.py and run python rebuild.py in an empty directory with Python 3.13.
AI tools used: yes

The array uses the construction of J. R. Lobb, C. J. Colbourn, P. Danziger,
B. Stevens and J. Torres-Jimenez, [Cover starters for covering arrays of strength two](https://doi.org/10.1016/j.disc.2011.10.026),
Discrete Mathematics 312 (2012), 943-956. Table 4 also contains small symmetric examples.
The search started from random entries. No existing array supplied any rows.
It is the same method as in our pull request 283, for one more length.

There are v = 24 symbols and g = 23. The starter s has length k = 47, fixed
symbol 23 at index 0 and s[i] = s[-i] modulo 47. Search used simulated
annealing on the free half, minimizing the number of missing finite differences
summed over cyclic distances 1 through 23, in time-limited attempts. The code
below starts from the exact solution. The line gives g followed by the free
half in order.

For a nonzero distance d, the indices -d/2 and d/2 give difference zero
since 2 is invertible modulo 47. Reflecting and reversing a pair gives the
negative difference. In this starter every residue modulo 23 occurs as a
difference at each distance. Cyclic shifts put the corresponding pair in any
two columns at that distance. Translations supply every ordered pair with the
given difference. Shifting the fixed symbol to either column gives all pairs
with one fixed entry. The last row supplies the remaining pair. Deleting the
last column leaves a covering array for 46 columns with the same 1082 rows.

```python
from pathlib import Path

for line in '''23 11 1 19 20 22 11 8 18 8 1 7 20 21 6 12 3 7 4 9 13 14 0 12'''.splitlines():
    g, *a = map(int, line.split())
    s = [g] + a + a[::-1]
    k = len(s)
    rows = []
    for h in range(k):
        for c in range(g):
            row = [g if j == h else (s[(j-h) % k]+c) % g for j in range(k)]
            rows.append(' '.join(map(str, row)))
    rows.append(' '.join([str(g)] * k))
    path = Path(f'CA_{len(rows)}_2_{k}_{g+1}.txt')
    path.write_bytes(('\n'.join(rows)+'\n').encode('ascii'))
```

The submitted array is offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
