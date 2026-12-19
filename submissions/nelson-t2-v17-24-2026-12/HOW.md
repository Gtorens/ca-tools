# Seven strength-two covering arrays

Construction: One-fixed-symbol cyclic cover starters with reflection symmetry.
Built from: N/A
Program: Save the Python block below as rebuild.py and run python rebuild.py in an empty directory with Python 3.13.
AI tools used: yes

The arrays use the construction of J. R. Lobb, C. J. Colbourn, P. Danziger,
B. Stevens and J. Torres-Jimenez, [Cover starters for covering arrays of strength two](https://doi.org/10.1016/j.disc.2011.10.026),
Discrete Mathematics 312 (2012), 943-956. Table 4 also contains small symmetric examples.
Each search started from random entries. No existing array supplied any rows.

For v symbols let g = v - 1. The starter s has odd length k, fixed symbol g at
index 0 and s[i] = s[-i] modulo the index length k. Search used simulated
annealing on the free half, minimizing the number of missing finite differences
summed over cyclic distances 1 through (k-1)/2. For v = 18 and k = 31 the
search used seed 22 and temperature 0.65. The code below starts from the exact
solutions for all seven arrays, including the time-limited searches.
Each line gives g followed by the free half in order.

For a nonzero distance d, the indices -d/2 and d/2 give difference zero
since 2 is invertible modulo k. Reflecting and reversing a pair gives the
negative difference. In these starters every finite residue modulo g occurs
as a difference at each distance. Cyclic shifts put the corresponding pair
in any two columns at that distance. Translations supply every ordered pair
with the given difference. Shifting the fixed symbol to either column gives
all pairs with one fixed entry. The last row supplies the remaining pair.
In particular, retaining the first 30 columns of the 31-column array covers
all 140,940 required interactions for 18 symbols.

```python
from pathlib import Path

for line in '''17 14 0 7 2 8 11 12 2 3 12 13 5 1 16 4
17 1 3 14 4 6 8 5 7 11 10 16 7 2 9
16 5 14 0 4 10 7 9 13 13 2 5 15 7 6
19 2 13 16 1 16 12 3 8 7 9 9 12 18 11 13 11
21 19 0 3 4 7 13 1 6 20 14 2 15 10 11 9 18 4 8 19
21 9 6 14 19 19 2 1 12 0 8 19 13 15 14 4 11 4 20 11 5
23 7 8 8 16 6 21 0 4 7 4 11 1 0 6 16 4 18 13 5 13 22 17'''.splitlines():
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

The submitted arrays are offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
