# How these arrays were built

Submitter: Michael Kuwahara
Email: michaelkuwahara5@gmail.com
Affiliation: Independent researcher
Licence: CC BY 4.0

Construction: orbit arrays of abelian groups, built from scratch by gap-guided focused tabu search in C. CA(366; 6, 25, 2) uses the non-cyclic group F_5^2 = Z_5 x Z_5 (K = 25, d = 0); CA(388; 6, 27, 2) uses the cyclic group Z_27 (d = 0); CA(403; 6, 28, 2) uses Z_27 on 27 columns plus one fixed column (d = 1) and is a warm start from the generator words of CA(405; 6, 28, 2).

Built from: CA(405; 6, 28, 2), the table array of submission pxawtyy-t6-v2-2026-12 (credit Michael Kuwahara), whose 16 generator words are the warm start of CA(403; 6, 28, 2). CA(366; 6, 25, 2) and CA(388; 6, 27, 2) were built from scratch. No other starting array, table array, deposit or withdrawn array was used.

Program: the Python 3 program below reconstructs all three files byte for byte from the exact generator words and constant rows above. Save it as `rebuild.py` in this folder and run `python3 rebuild.py`. It uses only the Python standard library and checks the SHA-256 of every output. The search itself is not rerun: its complete output is the fixed data in this file.

Two group actions are used.

Cyclic arrays, CA(388) and CA(403): each array has `K` columns; the first `M` columns (0 to M - 1) carry the cyclic action of `Z_M` and the last `D = K - M` columns are fixed columns, indexed M .. K - 1. Every generator triple `(w, fb, per)` is stored as (hex word, integer fixed-column pattern, orbit length). For each triple and each `s = 0, 1, ..., per - 1` one row is emitted:

    column c (0 <= c < M):      (w >> ((c + s) % M)) & 1
    column M + j (0 <= j < D):  (fb >> j) & 1

Non-cyclic array, CA(366): the `K = 25` columns are indexed by `(i, j)` in `Z_5 x Z_5` via `c = 5*i + j`, with the additive action of `F_5^2 = Z_5 x Z_5`. For a shift `s` (0 <= s < 25) the shifted column is

    add_f5(c, s) = (((c // 5) + (s // 5)) % 5) * 5 + (((c % 5) + (s % 5)) % 5).

Each full-orbit generator word `w` emits 25 rows (`s = 0..24`), with row `c` equal to `(w >> add_f5(c, s)) & 1`. Each short-orbit entry `(w, sreps)` emits one row for each `s` in `sreps` (listed below).

After the orbit rows the recipe appends the listed constant rows (0-based bits, space separated, in output order). There are no free repair rows in any of the three arrays.

The search works over one representative of each orbit of 6-sets of columns and scores uncovered (6-set, pattern) pairs over the 64 binary patterns. At each step the gap-guided focused tabu engine chooses an uncovered gap, enumerates only the single-generator-bit flips that can cover it, and takes the best non-tabu move (with aspiration on the global best). The arrays below are the output of that engine; the search randomness is absorbed into the fixed data recorded here. No row or column is reordered afterwards.

- CA(366; 6, 25, 2): the F_5^2 action with 14 full orbits of size 25 and three size-5 orbits invariant under the subgroups <(1,0)>, <(0,1)> and <(1,1)>, plus the all-1 row. The general-group engine grp_v1 (seed 64001) closed the 367-row template in 31.5 s (Restart #3, step 960) with an exact mate-in-2 finish. The unique-obligation audit then showed that the all-zero row had 0 unique obligations; deleting it left the 366-row array.
- CA(388; 6, 27, 2): the purely cyclic Z_27 template with d = 0: 14 full orbits, one period-9 orbit and the all-0 row (no all-1 row). The V8 engine (multi-restart, fragile-tuple tie-break, mate2 lookahead, seed 53001) closed the template in 9.32 s (Restart #1, step 668). The unique-obligation audit then showed that the all-1 row had 0 unique obligations; deleting it left the 388-row array.
- CA(403; 6, 28, 2): the warm start keeps the 16 generator words of CA(405; 6, 28, 2) (14 full Z_27 orbits, 7 with fb = 0 and 7 with fb = 1, and two period-9 orbits) and adds two balanced period-3 orbits (fb = 0 and fb = 1), giving 404 rows. With seed 20400 the engine closed all gaps in 0.27 s (19 moves, 855 evaluations). The row `1^28` then had 0 unique obligations; deleting it left the 403-row array.

## Parameters and row counts

| Array | Group | k | d | Full orbits | Short orbits | Constant rows | Repair rows | N |
|---|---|---|---|---|---|---|---|---|
| CA(366; 6, 25, 2) | F_5^2 = Z_5 x Z_5 (order 25) | 25 | 0 | 14 of size 25 | 3 of size 5: <(1,0)>, <(0,1)>, <(1,1)> | 1 (1^25) | 0 | 366 |
| CA(388; 6, 27, 2) | Z_27 (order 27) | 27 | 0 | 14 | 1 of size 9 | 1 (0^27) | 0 | 388 |
| CA(403; 6, 28, 2) | Z_27 on columns 0..26, one fixed column | 28 | 1 | 14 (7 with fb=0, 7 with fb=1) | 2 of size 9, 2 of size 3 | 1 (0^28) | 0 | 403 |

Row-count check:

- CA(366; 6, 25, 2): 14 x 25 + 3 x 5 + 1 = 350 + 15 + 1 = 366.
- CA(388; 6, 27, 2): 14 x 27 + 1 x 9 + 1 = 378 + 9 + 1 = 388.
- CA(403; 6, 28, 2): 14 x 27 + 2 x 9 + 2 x 3 + 1 = 378 + 18 + 6 + 1 = 403.

## Exact data

### CA(366; 6, 25, 2), K = 25, group F_5^2, columns c = 5*i + j

Full-orbit generator words (each used with all 25 shifts s = 0..24), in output order:

    (0x007e767, 0x0c5d083, 0x12b2a75, 0x0199a6b, 0x0f173fa, 0x008c22c, 0x1619299,
     0x1c2bd76, 0x0a11343, 0x1e8ae9e, 0x0935ff0, 0x0e8c773, 0x1de214a, 0x01e3c4b)

Short-orbit generator words with their list of shift representatives, in output order:

    (0x1ad6b5a, [0, 1, 2, 3, 4])       # H_1 = <(1,0)>
    (0x00f83e0, [0, 5, 10, 15, 20])    # H_2 = <(0,1)>
    (0x09a28b2, [0, 1, 2, 3, 4])       # H_3 = <(1,1)>

Constant rows, in output order:

    1111111111111111111111111

### CA(388; 6, 27, 2), K = 27, M = 27 (no fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x7e4ac19, 0, 27), (0x4b6cd87, 0, 27), (0x1bee795, 0, 27), (0x5ccb605, 0, 27),
    (0x32a41c4, 0, 27), (0x6144ced, 0, 27), (0x6b2bfc2, 0, 27), (0x7599e3f, 0, 27),
    (0x3e30178, 0, 27), (0x2a484d3, 0, 27), (0x7190059, 0, 27), (0x546990e, 0, 27),
    (0x3b11eb5, 0, 27), (0x456afa1, 0, 27),
    (0x26d369b, 0,  9)

Constant rows, in output order:

    000000000000000000000000000

### CA(403; 6, 28, 2), K = 28, M = 27 (one fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x5bc30b5, 0, 27), (0x42b7f96, 0, 27), (0x0901f31, 0, 27), (0x2cc3134, 0, 27),
    (0x74afc0a, 0, 27), (0x04c7287, 0, 27), (0x77dd938, 0, 27),
    (0x467d7df, 1, 27), (0x79ad116, 1, 27), (0x24e5c11, 1, 27), (0x053b80b, 1, 27),
    (0x59d4b29, 1, 27), (0x543917e, 1, 27), (0x2b47d13, 1, 27),
    (0x53a9d4e, 0,  9), (0x0e47239, 1,  9),
    (0x36db6db, 0,  3), (0x2492492, 1,  3)

Constant rows, in output order:

    0000000000000000000000000000

## Verification

Each file was checked at strength 6 over all C(k, 6) column sets, all 64 binary patterns, with the repository's exact `ca_verify.c` (bit-parallel C, with unique-obligation count) and independently with a NumPy checker. The checks report:

    CA(366; 6, 25, 2): 177100 column sets, VERIFIED; deletable=0, min_u=16 (row 25), max_u=125 (row 365)
    CA(388; 6, 27, 2): 296010 column sets, VERIFIED; deletable=0, min_u=21 (row 378), max_u=135 (row 387)
    CA(403; 6, 28, 2): 376740 column sets, VERIFIED; deletable=0, min_u=9 (row 396), max_u=66

SHA-256 of each file (canonical LF text, one space-separated row per line):

    CA_366_6_25_2.txt  c8406b5c99f8ce85999c39bbdf36b44de620445d19dee26757d07502f90c4d0f
    CA_388_6_27_2.txt  af014f2b293dbf1fa3b8669e08ff46d0e21a3256001b9c40512b79ff18c3b22a
    CA_403_6_28_2.txt  2b27bb459ed4181e467544e981d831ed0c44040aa55d84a27ee18c034c04319d

No Torres-Jimenez array, withdrawn array, or related CAs data set is an ingredient, a start, or a comparison seed.

AI tools used: yes. Gemini 4 Neon assisted with the algorithmic design, the gap-guided focused tabu C engine, the iterative search pipeline and the verification scripts. Michael Kuwahara directed the work and is the responsible person named in the credit.

The base table is cited as: C. Smolen, ca-tools: a maintained table of covering arrays, doi:10.5281/zenodo.24168008. The published methods used are the group construction of Meagher and Stevens (doi:10.1002/jcd.20035), the cyclic binary construction of Colbourn and Keri (doi:10.1007/978-3-642-01877-0_3), simulated annealing as in Cohen, Gibbons, Mugridge and Colbourn (doi:10.1109/ICSE.2003.1201186), tabu search as in Nurmela (doi:10.1016/S0166-218X(03)00291-9), and constraint models for covering arrays as in Hnich, Prestwich, Selensky and Smith (doi:10.1007/s10601-006-7094-9). The arrays and this description are released under CC BY 4.0.

## Rebuild program

```python
#!/usr/bin/env python3
"""Self-contained deterministic builder for CA(366;6,25,2), CA(388;6,27,2), CA(403;6,28,2)."""
import hashlib

K25 = 25

def add_f5(c, s):
    return (((c // 5) + (s // 5)) % 5) * 5 + (((c % 5) + (s % 5)) % 5)

FULL_GENS_25 = [
    0x007e767, 0x0c5d083, 0x12b2a75, 0x0199a6b, 0x0f173fa, 0x008c22c, 0x1619299,
    0x1c2bd76, 0x0a11343, 0x1e8ae9e, 0x0935ff0, 0x0e8c773, 0x1de214a, 0x01e3c4b,
]
SUB_GENS_25 = [
    (0x1ad6b5a, [0, 1, 2, 3, 4]),
    (0x00f83e0, [0, 5, 10, 15, 20]),
    (0x09a28b2, [0, 1, 2, 3, 4]),
]
CONST_ROWS_25 = [(1 << 25) - 1]

CYCLIC = [
    {
        "name": "CA_388_6_27_2.txt",
        "K": 27, "M": 27,
        "gens": [
            (0x7e4ac19, 0, 27), (0x4b6cd87, 0, 27), (0x1bee795, 0, 27), (0x5ccb605, 0, 27),
            (0x32a41c4, 0, 27), (0x6144ced, 0, 27), (0x6b2bfc2, 0, 27), (0x7599e3f, 0, 27),
            (0x3e30178, 0, 27), (0x2a484d3, 0, 27), (0x7190059, 0, 27), (0x546990e, 0, 27),
            (0x3b11eb5, 0, 27), (0x456afa1, 0, 27),
            (0x26d369b, 0,  9),
        ],
        "const_rows": [0],
        "digest": "af014f2b293dbf1fa3b8669e08ff46d0e21a3256001b9c40512b79ff18c3b22a",
    },
    {
        "name": "CA_403_6_28_2.txt",
        "K": 28, "M": 27,
        "gens": [
            (0x5bc30b5, 0, 27), (0x42b7f96, 0, 27), (0x0901f31, 0, 27), (0x2cc3134, 0, 27),
            (0x74afc0a, 0, 27), (0x04c7287, 0, 27), (0x77dd938, 0, 27),
            (0x467d7df, 1, 27), (0x79ad116, 1, 27), (0x24e5c11, 1, 27), (0x053b80b, 1, 27),
            (0x59d4b29, 1, 27), (0x543917e, 1, 27), (0x2b47d13, 1, 27),
            (0x53a9d4e, 0,  9), (0x0e47239, 1,  9),
            (0x36db6db, 0,  3), (0x2492492, 1,  3),
        ],
        "const_rows": [0],
        "digest": "2b27bb459ed4181e467544e981d831ed0c44040aa55d84a27ee18c034c04319d",
    },
]

def write_file(name, rows, digest):
    data = ("\n".join(" ".join(map(str, r)) for r in rows) + "\n").encode("ascii")
    sha = hashlib.sha256(data).hexdigest()
    assert sha == digest, (name, sha)
    open(name, "wb").write(data)
    print(f"Wrote {name}: N={len(rows)} bytes={len(data)} sha256={sha}")

rows = []
for w in FULL_GENS_25:
    for s in range(25):
        rows.append([(w >> add_f5(c, s)) & 1 for c in range(K25)])
for w, reps in SUB_GENS_25:
    for s in reps:
        rows.append([(w >> add_f5(c, s)) & 1 for c in range(K25)])
for cr in CONST_ROWS_25:
    rows.append([(cr >> c) & 1 for c in range(K25)])
write_file("CA_366_6_25_2.txt", rows, "c8406b5c99f8ce85999c39bbdf36b44de620445d19dee26757d07502f90c4d0f")

for rec in CYCLIC:
    K, M = rec["K"], rec["M"]; D = K - M
    rows = []
    for w, fb, per in rec["gens"]:
        for s in range(per):
            bits = [(w >> ((c + s) % M)) & 1 for c in range(M)]
            bits += [(fb >> j) & 1 for j in range(D)]
            rows.append(bits)
    for cr in rec["const_rows"]:
        rows.append([(cr >> c) & 1 for c in range(K)])
    write_file(rec["name"], rows, rec["digest"])
```
