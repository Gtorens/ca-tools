# CA(22; 3, 33, 2)

Construction: retain the first 27 columns of Christopher Smolen's
CA(21; 3, 32, 2), prepend one specified row, and append six specified
columns. The resulting binary array has 22 rows and 33 columns.
Exhaustive checking of all 5,456 triples of columns establishes
CAN(3, 33, 2) <= 22. This is an upper bound, not an optimality claim
or a claim of worldwide priority.

Built from: `table/arrays/CA_21_3_32_2.txt` in
[C. Smolen, ca-tools](https://github.com/chrispbsmolen/ca-tools/tree/b68996787557cb79153f2d0ca9640aa821c57e52), commit
`b68996787557cb79153f2d0ca9640aa821c57e52`.
The seed file's SHA256 is
`be92010d934e66f07e9e7d54b79627c3881c22292cd31fface47b80eebb5f68e`.
Its source is
[Smolen's orbit construction](https://github.com/chrispbsmolen/ca-tools/tree/b68996787557cb79153f2d0ca9640aa821c57e52/submissions/smolen-2026-11-t3-orbit-free).
The table credits Christopher Smolen. The seed was built without an
input array, using a row permutation with cycles of lengths 9, 9, 3;
its first 27 columns are three complete column orbits.
Its recorded methodological references are `group-ms2005` and the
original program linked in that submission. These references credit
the seed construction; the present extension does not assert a new
general construction theorem.

The seed and table are available under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), as stated in
the repository's
[LICENSE-DATA](https://github.com/chrispbsmolen/ca-tools/blob/b68996787557cb79153f2d0ca9640aa821c57e52/LICENSE-DATA)
and [submission rules](https://github.com/chrispbsmolen/ca-tools/blob/b68996787557cb79153f2d0ca9640aa821c57e52/submissions/README.md). Copyright (c) 2026 Christopher Smolen applies
to the upstream data. This submission adapts the seed by deleting its
last five columns and adding one row and six different columns; it
does not imply endorsement by the seed's author. The submitted array
and this mathematical recipe are offered under CC BY 4.0.

Program: the deterministic Python 3 recipe below rebuilds the full
matrix from the public seed. It reads only the seed, never the submitted
22-row matrix. No search, random seed, third-party package, or private
file is required. Run it from a clean directory containing the pinned
seed under the name `CA_21_3_32_2.txt`. Obtain that file from the
[pinned public source](https://github.com/chrispbsmolen/ca-tools/blob/b68996787557cb79153f2d0ca9640aa821c57e52/table/arrays/CA_21_3_32_2.txt).

```python
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path

seed_bytes = Path("CA_21_3_32_2.txt").read_bytes()
assert sha256(seed_bytes).hexdigest() == (
    "be92010d934e66f07e9e7d54b79627c3881c22292cd31fface47b80eebb5f68e"
)
tokens = [line.split() for line in seed_bytes.decode("ascii").splitlines()]
assert len(tokens) == 21 and all(len(row) == 32 for row in tokens)
assert all(x in ("0", "1") for row in tokens for x in row)
seed = [[int(x) for x in row] for row in tokens]
padding = "111000000100001010010001100"
columns = [
    "0010010010111110010111",
    "0011011011001001001010",
    "0110110110101100101000",
    "0100100100011011011100",
    "0101101101001100100111",
    "0001001001111111110000",
]
core = [[int(x) for x in padding]] + [row[:27] for row in seed]
array = [row + [int(col[i]) for col in columns]
         for i, row in enumerate(core)]
assert len(array) == 22 and all(len(row) == 33 for row in array)
patterns = set(product((0, 1), repeat=3))
for triple in combinations(range(33), 3):
    assert {tuple(row[j] for j in triple) for row in array} == patterns
data = "".join(" ".join(map(str, row)) + "\n" for row in array).encode("ascii")
Path("CA_22_3_33_2.txt").write_bytes(data)
print(sha256(data).hexdigest())
```

The six strings are columns read from top to bottom; the first bit
belongs to the prepended row. Seed row and column order is preserved.
The output uses single spaces, LF line endings, and a final newline.
Its SHA256 is
`f9ee7aed0a2046d9b9ce1f61627477fb4684576800eeff4c8e6f17620aa0bfae`.

The original mathematical search fixed the 27-column core and treated
the added row as unknown. Complementing new columns permits their
entries in that row to be zero. Candidate columns on the original
21 rows were enumerated subject to their coverage with every pair of
core columns, retaining any requirements on the added row. Backtracking
joined compatible candidates, accumulated the row requirements, and
checked triples of new columns. The explicit choices above replace
that search for reproducibility. This recipe regenerates the final
object; it does not replay or certify the discovery search.

AI tools used: yes.

AI systems developed the extension and wrote the construction and
checking code used in the work. Human input was task direction;
release review and authorization are the responsibility of the human
submitter. No human invention of the
mathematical extension or search implementation is claimed. The
responsible human submitter will be identified in the PR. Upstream
ca-tools verifiers, separate from the construction recipe, verify the
explicit array. No AI output alone is used as a mathematical certificate.

From a ca-tools checkout, the maintainer's full checks are:

```sh
cc -O3 -pthread -o ca_verify ca_verify.c
./ca_verify submissions/ca22-3-33-2/CA_22_3_33_2.txt 3 2 1
python3 -B ca_verify.py submissions/ca22-3-33-2/CA_22_3_33_2.txt 3 2
python3 -B tools/check_submission.py submissions/ca22-3-33-2 --threads 1 --budget-minutes 1 --credit-offline
```

`--credit-offline` avoids DOI metadata requests; it does not skip the
exhaustive covering-array check. Credit and identity still require
maintainer review. In `builds_on`, `new` introduces a recipe reference
under the submission schema, not a claim of a new general method or
global priority. The recipe reference names this HOW.md at a fixed commit on the
independent submission branch. It is created in an earlier commit than
the claim, so the citation does not depend on the hash of its own file.
