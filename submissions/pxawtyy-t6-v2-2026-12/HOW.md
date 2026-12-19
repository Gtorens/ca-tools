# How these arrays were built

Submitter: Michael Kuwahara
Email: michaelkuwahara5@gmail.com
Affiliation: Independent researcher
Licence: CC BY 4.0

Construction: cyclic orbit arrays with one fixed column, built from scratch by bit-parallel simulated annealing and tabu search in C and closed exactly with Google OR-Tools CP-SAT.

Each array has `k = M + 1` columns. Columns `0` to `M - 1` carry the cyclic action of `Z_M`; column `M` is a fixed column. Every generator word `w` is a binary word of length `M`, stored as a hexadecimal integer. For each triple `(w, fb, per)` and each `s = 0, 1, ..., per - 1`, one row is emitted:

    column c (0 <= c < M):  (w >> ((c + s) % M)) & 1
    column M:               fb

After the generator orbits the recipe appends the all-zero row, the all-one row, and the listed free repair rows. The free rows are the rows that the exact CP-SAT closing added after the cyclic template left a residual set of uncovered 6-tuples. No row or column is reordered afterwards.

The search had two stages. First, a bit-parallel C program represented each 6-set of columns by its rotation class and ran simulated annealing with tabu repair on the generator words, scoring uncovered 6-tuples over the 64 binary patterns. Second, when the search reached a small residual gap set, an exact CP-SAT model (Google OR-Tools) chose the free repair rows so that every remaining 6-tuple was covered. The arrays below are the output of that pipeline; the search randomness is absorbed into the fixed generator words and repair rows recorded here.

## Parameters and row counts

| Array | M | k | Full Z_M orbits | Short orbits | Constant rows | Repair rows | N |
|---|---|---|---|---|---|---|---|
| CA(372; 6, 25, 2) | 24 | 25 | 15 (7 with fb=0, 8 with fb=1) | 1 of period 6 (fb=0) | 2 | 4 | 372 |
| CA(400; 6, 27, 2) | 26 | 27 | 15 (7 with fb=0, 8 with fb=1) | none | 2 | 8 | 400 |
| CA(405; 6, 28, 2) | 27 | 28 | 14 (7 with fb=0, 7 with fb=1) | 2 of period 9 (1 with fb=0, 1 with fb=1) | 2 | 7 | 405 |

Row-count check:

- CA(372; 6, 25, 2): 15 x 24 + 1 x 6 + 2 + 4 = 360 + 6 + 6 = 372.
- CA(400; 6, 27, 2): 15 x 26 + 2 + 8 = 390 + 10 = 400.
- CA(405; 6, 28, 2): 14 x 27 + 2 x 9 + 2 + 7 = 378 + 18 + 9 = 405.

## Exact data

### CA(372; 6, 25, 2), M = 24

Generator triples `(w, fb, per)`, in output order:

    (0x153b01, 0, 24), (0xba0264, 0, 24), (0x3ab9c9, 0, 24), (0xd632d8, 0, 24),
    (0x7beeb1, 0, 24), (0x4abc49, 0, 24), (0xc379e1, 0, 24),
    (0x05d37e, 1, 24), (0x69ce56, 1, 24), (0x7b91a1, 1, 24), (0x20c458, 1, 24),
    (0x54c6f6, 1, 24), (0xfd3c87, 1, 24), (0x397471, 1, 24), (0x21f5a2, 1, 24),
    (0x451451, 0, 6)

Free repair rows, in output order after the all-zero and all-one rows:

    0101101101101101101101100
    1100010011000100110001000
    0110110110110110010110110
    1011011001011011011011010

### CA(400; 6, 27, 2), M = 26

Generator triples `(w, fb, per)`, in output order:

    (0x1c20e6e, 0, 26), (0x013417e, 0, 26), (0x162a47b, 0, 26), (0x1c5c02b, 0, 26),
    (0x2de643b, 0, 26), (0x396df15, 0, 26), (0x10f5f42, 0, 26),
    (0x299194f, 1, 26), (0x3b16ea3, 1, 26), (0x119a505, 1, 26), (0x382c861, 1, 26),
    (0x3c4174c, 1, 26), (0x2ecbd7b, 1, 26), (0x29cf1b1, 1, 26), (0x0041bd6, 1, 26)

Free repair rows, in output order after the all-zero and all-one rows:

    000011000110011110011100110
    110000110011100111000110000
    011001101001100011001110000
    100110001110001100111010010
    010101010101010101010101010
    001110011100011001110001110
    010001110100110011010011000
    101010101010101010101010100

### CA(405; 6, 28, 2), M = 27

Generator triples `(w, fb, per)`, in output order:

    (0x5bc3cb5, 0, 27), (0x42b7f96, 0, 27), (0x0941f71, 0, 27), (0x2cc3134, 0, 27),
    (0x74ae80a, 0, 27), (0x04c7287, 0, 27), (0x77dd938, 0, 27),
    (0x467d7cf, 1, 27), (0x79a8116, 1, 27), (0x24e5c11, 1, 27), (0x053b80b, 1, 27),
    (0x59de929, 1, 27), (0x443917e, 1, 27), (0x2947d13, 1, 27),
    (0x53a9d4e, 0, 9), (0x0e47239, 1, 9)

Free repair rows, in output order after the all-zero and all-one rows:

    0001111000001111000001100001
    1110000011110000011110000011
    0010010111001000000100101111
    0101001010010100001000011101
    0100101101011000110001010011
    1011100100100010010000111001
    1001010010100101100011000111

## Verification

Each file was checked at strength 6 over all C(k, 6) column sets, all 64 binary patterns, with the repository's exact `ca_verify.c` and independently with `ca_verify.py`. The checks report:

    CA(372; 6, 25, 2): 177100 column sets, VERIFIED
    CA(400; 6, 27, 2): 296010 column sets, VERIFIED
    CA(405; 6, 28, 2): 376740 column sets, VERIFIED

Built from: nothing. These arrays were generated from scratch, not from any table array, deposit, or withdrawn file. No Torres-Jimenez array, withdrawn array, or related CAs data set is an ingredient, a start, or a comparison seed.

Program: the Python 3 program below reconstructs all three files byte for byte from the exact generator words and repair rows above. Save it as `rebuild.py` in this folder and run `python3 rebuild.py`. It uses only the Python standard library and checks the SHA-256 of every output. The search itself is not rerun: its complete output is the fixed data in this file.

AI tools used: yes. Gemini assisted with the algorithmic design, the bit-parallel C search implementation, and the OR-Tools CP-SAT repair scripts. Michael Kuwahara directed the work and is the responsible person named in the credit.

The base table is cited as: C. Smolen, ca-tools: a maintained table of covering arrays, doi:10.5281/zenodo.24168008. The published methods used are the group construction of Meagher and Stevens (doi:10.1002/jcd.20035), the cyclic binary construction of Colbourn and Keri (doi:10.1007/978-3-642-01877-0_3), simulated annealing as in Cohen, Gibbons, Mugridge and Colbourn (doi:10.1109/ICSE.2003.1201186), tabu search as in Nurmela (doi:10.1016/S0166-218X(03)00291-9), and constraint models for covering arrays as in Hnich, Prestwich, Selensky and Smith (doi:10.1007/s10601-006-7094-9). The arrays and this description are released under CC BY 4.0.

## Rebuild program

```python
from hashlib import sha256
from pathlib import Path

SPECS = [
    dict(name="CA_372_6_25_2.txt", N=372, k=25, M=24, gens=[
        (0x153b01, 0, 24), (0xba0264, 0, 24), (0x3ab9c9, 0, 24), (0xd632d8, 0, 24),
        (0x7beeb1, 0, 24), (0x4abc49, 0, 24), (0xc379e1, 0, 24),
        (0x05d37e, 1, 24), (0x69ce56, 1, 24), (0x7b91a1, 1, 24), (0x20c458, 1, 24),
        (0x54c6f6, 1, 24), (0xfd3c87, 1, 24), (0x397471, 1, 24), (0x21f5a2, 1, 24),
        (0x451451, 0, 6),
    ], extra=[
        "0101101101101101101101100",
        "1100010011000100110001000",
        "0110110110110110010110110",
        "1011011001011011011011010",
    ], digest="2c4f9e566f84900b85921d5f73cc805931cae3fcf21be4f040c765208bae6909"),
    dict(name="CA_400_6_27_2.txt", N=400, k=27, M=26, gens=[
        (0x1c20e6e, 0, 26), (0x013417e, 0, 26), (0x162a47b, 0, 26), (0x1c5c02b, 0, 26),
        (0x2de643b, 0, 26), (0x396df15, 0, 26), (0x10f5f42, 0, 26),
        (0x299194f, 1, 26), (0x3b16ea3, 1, 26), (0x119a505, 1, 26), (0x382c861, 1, 26),
        (0x3c4174c, 1, 26), (0x2ecbd7b, 1, 26), (0x29cf1b1, 1, 26), (0x0041bd6, 1, 26),
    ], extra=[
        "000011000110011110011100110",
        "110000110011100111000110000",
        "011001101001100011001110000",
        "100110001110001100111010010",
        "010101010101010101010101010",
        "001110011100011001110001110",
        "010001110100110011010011000",
        "101010101010101010101010100",
    ], digest="f9543091bbac939752635d98cdb051a6beeaddca94dec1112445c9098d8cc0f2"),
    dict(name="CA_405_6_28_2.txt", N=405, k=28, M=27, gens=[
        (0x5bc3cb5, 0, 27), (0x42b7f96, 0, 27), (0x0941f71, 0, 27), (0x2cc3134, 0, 27),
        (0x74ae80a, 0, 27), (0x04c7287, 0, 27), (0x77dd938, 0, 27),
        (0x467d7cf, 1, 27), (0x79a8116, 1, 27), (0x24e5c11, 1, 27), (0x053b80b, 1, 27),
        (0x59de929, 1, 27), (0x443917e, 1, 27), (0x2947d13, 1, 27),
        (0x53a9d4e, 0, 9), (0x0e47239, 1, 9),
    ], extra=[
        "0001111000001111000001100001",
        "1110000011110000011110000011",
        "0010010111001000000100101111",
        "0101001010010100001000011101",
        "0100101101011000110001010011",
        "1011100100100010010000111001",
        "1001010010100101100011000111",
    ], digest="2099f9ee026aff96b7d3efd53a83720ec524206e95596d958905794d5da8e4ff"),
]

for sp in SPECS:
    M, K = sp["M"], sp["M"] + 1
    rows = []
    for w, fb, per in sp["gens"]:
        for s in range(per):
            rows.append([(w >> ((c + s) % M)) & 1 for c in range(M)] + [fb])
    rows.append([0] * K)
    rows.append([1] * K)
    for line in sp["extra"]:
        assert len(line) == K
        rows.append([int(ch) for ch in line])
    assert len(rows) == sp["N"] and all(len(r) == sp["k"] for r in rows)
    text = "".join(" ".join(map(str, r)) + "\n" for r in rows)
    data = text.encode("ascii")
    assert sha256(data).hexdigest() == sp["digest"], sp["name"]
    Path(sp["name"]).write_bytes(data)
    print(sp["name"], len(rows), "rows,", sp["k"], "columns,", sha256(data).hexdigest())
```
