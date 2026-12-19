# A 1,107-row ternary strength-six array on eight columns

Construction: Delete zero-based column 8 of Craig Vander Galien’s CA_1215_6_9_3.txt (PR #172), deduplicate the 1,215 projections to 1,161 rows, then remove 54 redundant rows. The surviving rows cover all 20,412 interactions on the 28 sets of six columns. Each row is the only witness to at least ten interactions.

Built from: `table/arrays/CA_1215_6_9_3.txt`, Craig Vander Galien’s nine-column group construction in [PR #172](https://github.com/chrispbsmolen/ca-tools/pull/172). The method references credit the original group development and the row pruning.

Program: Run this Python 3 recipe from the ca-tools repository root. It checks both file digests. The removal indices start at zero in lexicographic order after deduplication.

```sh
python3 - <<'PYTHON'
from hashlib import sha256
from pathlib import Path

parent = Path("table/arrays/CA_1215_6_9_3.txt").read_bytes()
assert sha256(parent).hexdigest() == "fc06900dae167118a395e43ced4aba9a9556e91524bd3ba1652e2dd26f94ed3f"
rows = sorted({tuple(map(int, line.split()))[:8] for line in parent.splitlines()})
assert len(rows) == 1161
drop = {40, 59, 70, 92, 100, 122, 144, 147, 166, 181, 199, 222, 266, 285, 294, 342, 365, 380, 391, 411, 429, 441, 466, 469, 525, 536, 558, 602, 624, 635, 691, 694, 719, 731, 749, 769, 780, 795, 818, 866, 875, 894, 938, 961, 979, 994, 1013, 1016, 1038, 1060, 1068, 1090, 1101, 1120}
kept = [row for i, row in enumerate(rows) if i not in drop]
data = "".join(" ".join(map(str, row)) + "\n" for row in kept).encode("ascii")
assert len(kept) == 1107 and sha256(data).hexdigest() == "f4c959971c8cd91d62050d7fad10c24402ca7693e19ec06e97228a514e90be01"
Path("CA_1107_6_8_3.txt").write_bytes(data)
PYTHON
```

AI tools used: yes

Credit: Craig Vander Galien

License: CC BY 4.0 for the submitted arrays.
