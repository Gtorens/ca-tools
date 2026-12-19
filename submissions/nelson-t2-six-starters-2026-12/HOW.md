# Six cyclic cover starters for strength two

Construction: Cyclic cover starters with one fixed symbol, found by local search.
Built from: N/A
Program: Save the Python block below as rebuild.py and run python rebuild.py with Python 3.13 in an empty directory.
AI tools used: yes

The arrays use the construction of J. R. Lobb, C. J. Colbourn, P. Danziger,
B. Stevens and J. Torres-Jimenez, [Cover starters for covering arrays of
strength two](https://doi.org/10.1016/j.disc.2011.10.026), Discrete
Mathematics 312 (2012), 943-956.

The first entry of each starter is the fixed symbol g. The remaining
entries are residues modulo g. We started with random residues and
minimized the number of missing differences over cyclic distances from
1 through floor(k/2), where k is the length of the starter.

For 37 columns we used simulated annealing, changing mirror positions
i and k-i together. For the other five lengths we used a focused
probabilistic local search inspired by ProbSAT. We picked a missing
difference at a given distance, considered single-entry changes that
supply it and accepted a solution immediately. Otherwise we sampled
those changes with weights proportional to exp(-change_in_cost/T).

| Columns | Symbols | Search | Seed | T |
|---|---|---|---|---|
| 26 | 16 | Focused | 22512 | 0.65 |
| 34 | 19 | Focused | 22401 | 0.66 |
| 39 | 21 | Focused | 7 | 0.82 |
| 37 | 22 | Annealing | 9008 | 1.10 |
| 42 | 22 | Focused | 22510 | 0.59 |
| 48 | 24 | Focused | 22506 | 0.71 |

The following program starts from the exact vectors, so reproduction
requires no random search. At every nonzero distance each difference
between residues occurs. Rotate the corresponding pair to the desired
columns and add a common offset to obtain the desired values. Putting g
in either column and varying the offset covers all pairs with a single
g. The final constant row covers (g,g).

```python
from pathlib import Path

vectors = [
    "15 9 14 7 5 8 9 5 9 9 4 14 12 2 6 13 1 10 10 9 0 2 1 0 12 7",
    "18 13 3 7 8 4 4 14 10 12 5 0 5 7 10 7 14 5 7 5 4 11 17 15 15 11 5 1 14 11 17 10 16 11",
    "20 7 15 11 9 7 17 17 3 7 5 6 2 18 7 18 12 9 1 16 9 12 17 10 12 8 4 11 5 9 9 14 2 13 10 9 18 9 11",
    "21 7 20 1 18 14 0 15 16 17 17 8 5 18 9 3 13 1 6 6 1 13 3 9 18 5 8 17 17 16 15 0 14 18 1 20 7",
    "21 14 9 6 3 1 3 15 1 6 7 13 12 1 4 20 3 1 20 14 2 3 13 9 1 11 5 5 18 10 0 6 6 14 3 15 15 17 10 2 20 0",
    "23 1 6 5 21 10 18 12 19 11 14 20 21 6 19 17 8 14 2 20 12 3 13 6 21 15 11 0 4 14 0 16 7 14 13 6 3 6 9 11 11 16 11 13 2 17 13 21",
]
for vector in vectors:
    s = list(map(int, vector.split()))
    g, k = s[0], len(s)
    assert all(0 <= x < g for x in s[1:])
    for d in range(1, k):
        pairs = zip(s, s[d:] + s[:d])
        assert {(b-a) % g for a,b in pairs if g not in (a,b)} == set(range(g))
    rows = []
    for h in range(k):
        rotated = s[-h:] + s[:-h]
        for shift in range(g):
            row = [g if x == g else (x+shift) % g for x in rotated]
            rows.append(row)
    rows.append([g]*k)
    text = "".join(" ".join(map(str, row)) + "\n" for row in rows)
    Path(f"CA_{len(rows)}_2_{k}_{g+1}.txt").write_bytes(text.encode("ascii"))
```

The six arrays are offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
