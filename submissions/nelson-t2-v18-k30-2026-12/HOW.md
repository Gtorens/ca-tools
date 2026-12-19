# A strength-two covering array for 30 columns on 18 symbols

Construction: Cyclic cover starter with one fixed symbol.
Built from: N/A
Program: Save the block below as rebuild.py and run python rebuild.py with Python 3.13 in an empty folder.
AI tools used: yes

We used the method of J. R. Lobb, C. J. Colbourn, P. Danziger, B. Stevens and
J. Torres-Jimenez, [Cover starters for covering arrays of strength two](https://doi.org/10.1016/j.disc.2011.10.026),
Discrete Mathematics 312 (2012), 943-956. The search started with random
entries, with 17 fixed at position zero and no reflection constraint.
Simulated annealing changed one of the other 29 entries at a time to minimize
the number of missing differences modulo 17 over distances 1 through 15.
The successful search used seed 2010 and temperature 0.460. The code uses
the resulting starter directly, so regeneration needs no random search.

For any two columns at distance d, take any desired pair (a,b) below 17.
The difference check below finds b-a modulo 17 among starter entries at
distance d. Shift their positions into the two columns, then add the same
residue to both entries to obtain (a,b). Putting 17 in either column gives
all pairs with exactly one 17 as the other entry runs through the residues.
The final row gives (17,17) in every pair of columns.

```python
from pathlib import Path

s = list(map(int, "17 12 4 3 4 1 3 7 5 13 6 10 9 16 3 3 4 10 5 10 1 8 1 1 10 13 9 1 11 5".split()))
assert len(s) == 30 and s[0] == 17 and all(0 <= x < 17 for x in s[1:])
for d in range(1, 30):
    diffs = {(y - x) % 17 for x, y in zip(s, s[d:] + s[:d]) if max(x, y) < 17}
    assert diffs == set(range(17)), d

rows = []
for h in range(30):
    shifted = s[-h:] + s[:-h]
    for c in range(17):
        rows.append([17 if x == 17 else (x + c) % 17 for x in shifted])
rows.append([17] * 30)
text = "".join(" ".join(map(str, row)) + "\n" for row in rows)
Path("CA_511_2_30_18.txt").write_bytes(text.encode("ascii"))
```

The array is offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
