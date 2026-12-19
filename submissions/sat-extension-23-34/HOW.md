# A binary strength-three array with 23 rows and 34 columns

Construction: SAT extension of a fixed 22-row, 33-column covering array. Glucose 4 in PySAT 1.9.dev25 chose a new binary column on the old rows and all entries of an extra row. For each ordered value pair on each pair of old columns, both new labels must occur among its witnesses. The old triples remain covered by the original rows.

Built from: Pengfei Lian's public CA(22;3,33,2), which extends Christopher Smolen's orbit construction. The seed SHA-256 is `f9ee7aed0a2046d9b9ce1f61627477fb4684576800eeff4c8e6f17620aa0bfae`. [Seed and recipe](https://github.com/fly-ctrl/ca-tools/tree/08eae8a8cc09d338bfc90685706e99d7e1b95e93/submissions/ca22-3-33-2) · [Smolen's orbit construction](https://github.com/chrispbsmolen/ca-tools/tree/b68996787557cb79153f2d0ca9640aa821c57e52/submissions/smolen-2026-11-t3-orbit-free)

Lian released the 22-row seed and its mathematical recipe under CC BY 4.0. Copyright (c) 2026 Christopher Smolen applies to the upstream data. This adaptation adds one row and one column. [CC BY 4.0 license](https://creativecommons.org/licenses/by/4.0/) · [Upstream data notice](https://github.com/chrispbsmolen/ca-tools/blob/b68996787557cb79153f2d0ca9640aa821c57e52/LICENSE-DATA)

Program: the following complete Python 3 recipe rebuilds the submitted file from the seed, including its line endings.

```python
from pathlib import Path

seed = Path("CA_22_3_33_2.txt").read_text().splitlines()
column = "0000100100100001101111"
extra = "1111110111100011111111011100100011"
rows = [line.split() + [s] for line, s in zip(seed, column, strict=True)]
rows.append(list(extra))
Path("CA_23_3_34_2.txt").write_bytes(
    ("\r\n".join(" ".join(row) for row in rows) + "\r\n").encode("ascii")
)
```

AI tools used: yes
