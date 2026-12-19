# A binary strength-three covering array with 23 rows and 35 columns

Construction: full-matrix simulated annealing with single-cell flips and
same-column swaps of two differing entries, from CA(23;3,34,2) with a seeded
random column appended. The swap walk continues between most cooling
cycles, occasionally restarts at its incumbent, and occasionally replaces
an incumbent by an equal-score state. The objective is the number of missing
binary patterns on triples of columns. This is a computational upper bound,
not a general construction theorem or an optimality claim.

Built from: Tianqi Tang's public CA(23;3,34,2), file
`submissions/sat-extension-23-34/CA_23_3_34_2.txt`, at
[commit cca9cafa7779ff699160a2e62505330b5734d78e](https://github.com/tianqitang1/ca-tools/tree/cca9cafa7779ff699160a2e62505330b5734d78e/submissions/sat-extension-23-34).
Its canonical SHA-256 is
baf98fbc35c09474161e4d6f765270fb2fffb0a186dc60b269743a6fd2a11212.
That array adds a row and a column to Pengfei Lian's CA(22;3,33,2),
[pinned seed and recipe](https://github.com/fly-ctrl/ca-tools/tree/08eae8a8cc09d338bfc90685706e99d7e1b95e93/submissions/ca22-3-33-2).
Lian's array builds on Christopher Smolen's
[orbit construction](https://github.com/chrispbsmolen/ca-tools/tree/b68996787557cb79153f2d0ca9640aa821c57e52/submissions/smolen-2026-11-t3-orbit-free).
Lian's seed SHA-256 is
f9ee7aed0a2046d9b9ce1f61627477fb4684576800eeff4c8e6f17620aa0bfae.

The source arrays and recipes are CC BY 4.0. Copyright (c) 2026 Christopher
Smolen applies to upstream data. This adaptation changes old entries and adds
one column to the 23-row array; it is offered under CC BY 4.0 with those
attributions preserved. It does not imply endorsement by the earlier authors.
[Licence](https://creativecommons.org/licenses/by/4.0/) /
[upstream data notice](https://github.com/chrispbsmolen/ca-tools/blob/b68996787557cb79153f2d0ca9640aa821c57e52/LICENSE-DATA).
No withdrawn or Torres-Jimenez repository array was an ingredient.

Program: the self-contained Python 3 recipe below recreates the complete
submitted matrix, with LF line endings and a final newline. It is a
reconstruction recipe, distinct from the discovery search. The complete C++
search sources and their exact-proposal-count replay are retained in the
separate local research package, outside this submission directory.

Discovery record: Python 3.12 random.Random(10703) supplied one appended
binary entry per row. Ordinary simulated annealing, seed 10703, reached a
one-pattern-gap state after 4,138,732 proposals. The swap walk, seed 107951,
then reached coverage after 17,902,538 proposals. A clean rebuild replayed
both stages from the public input and reproduced the submitted hash.
The final swap-walk source SHA-256 is
ae3d251008b4ee2176f5a00a126f2469e9a9f3da22dab8d611e0b26d78c331d3.

```python
from hashlib import sha256
from pathlib import Path

N, k = 23, 35
packed = "13bc7faa692492496be778ef5e1e778ef5dce7f8af5cae7f8af70ee5f8af4cee1faaf34ee1feaf84ef1feaa640c54312bc0856300fc085230d00e54311a1c28423801c28622681ca8620ac1ca8624173bc77a599249249bee7f8af6f4924924efb810a462b"
bits = format(int(packed, 16), f"0{N*k}b")
assert len(bits) == N*k
data = ("".join(" ".join(bits[r*k:(r+1)*k]) + "\n"
                for r in range(N))).encode("ascii")
assert sha256(data).hexdigest() == (
    "57cb06604defd7f1afa76e18e54bfd3a6b865e7e403ff7a6fc732b35090e846b"
)
Path("CA_23_3_35_2.txt").write_bytes(data)
```

The exported raw matrix passed an independent bitset check and upstream
ca_verify.py, each checking all 6,545 triples and all 52,360 binary patterns.
Credit: Tianqi Tang (UCSF).

AI tools used: yes.
