# How these arrays were built

Submitter: Michael Kuwahara
Email: michaelkuwahara5@gmail.com
Affiliation: Independent researcher
Licence: CC BY 4.0

Construction: cyclic orbit arrays, built from scratch by gap-guided focused tabu search in C. CA(468; 6, 34, 2), CA(483; 6, 35, 2) and CA(498; 6, 37, 2) are closed exactly with OR-Tools CP-SAT for 5, 5 and 4 free repair rows respectively; the group action and the fixed columns of each array are listed in the table.

Built from: N/A - built from scratch (no starting array, table array or other ingredient was used).

Program: the Python 3 program below reconstructs all twenty files byte for byte from the exact generator words and tail rows above. Save it as `rebuild.py` in this folder and run `python3 rebuild.py`. It uses only the Python standard library and checks the SHA-256 of every output. The search itself is not rerun: its complete output is the fixed data in this file.

Each array has `K` columns. The first `M` columns (0 to M - 1) carry the cyclic action of `Z_M`; the last `D = K - M` columns are fixed columns, indexed M .. K - 1. Every generator triple `(w, fb, per)` is stored as (hex word, integer fixed-column pattern, orbit length). For each triple and each `s = 0, 1, ..., per - 1` one row is emitted:

    column c (0 <= c < M):      (w >> ((c + s) % M)) & 1
    column M + j (0 <= j < D):  (fb >> j) & 1

After the generator rows the recipe appends the listed tail rows, each stored as a hexadecimal mask: bit c of the mask (0-based, c = 0 the least significant) is column c. The tail rows are given in output order.

The search works over one representative of each rotation class of 6-sets of columns and scores uncovered (6-set, pattern) pairs over the 64 binary patterns. At each step the gap-guided focused tabu engine chooses an uncovered gap, enumerates only the single-generator-bit flips that can cover it, and takes the best non-tabu move (with aspiration on the global best). Where a residual gap set remained, an exact CP-SAT model (Google OR-Tools) selected the free repair rows so that every remaining 6-tuple was covered. The arrays below are the output of that pipeline; the search randomness is absorbed into the fixed data recorded here. No row or column is reordered afterwards.

- CA(400; 6, 28, 2): the purely cyclic Z_28 template with d = 0: 14 full orbits, one period-7 orbit and the all-0 row; there are no repair rows.
- CA(415; 6, 29, 2): the Z_28 template with d = 1 and 14 full orbits (7 with fb = 0, 7 with fb = 1), two period-7 orbits (fb = 0 and fb = 1) and two period-4 orbits (fb = 0 and fb = 1), giving 414 cyclic rows, plus the all-1 row; there are no repair rows.
- CA(435; 6, 30, 2): the purely cyclic Z_30 template with d = 0: 14 full orbits, one period-10 orbit and one period-3 orbit, plus 0^30 and 1^30. The period-3 orbit appears in the tail as its three rotations 0x12492492, 0x24924924, 0x09249249; there are no repair rows.
- CA(449; 6, 32, 2): the purely cyclic Z_32 template with d = 0: 14 full orbits plus the all-1 row; there are no short orbits and no repair rows. The all-0 row was removed by unique-obligation pruning.
- CA(464; 6, 33, 2): the purely cyclic Z_33 template with d = 0: 14 full orbits plus 0^33 and 1^33; there are no repair rows.
- CA(468; 6, 34, 2): the cyclic Z_34 template with d = 0: 13 full orbits, one period-17 orbit, one period-2 orbit (two rows in the tail), plus 0^34 and 1^34, and 5 free repair rows from the exact CP-SAT closing.
- CA(483; 6, 35, 2): the purely cyclic Z_35 template with d = 0: 13 full orbits, three period-7 orbits, plus 0^35 and 1^35, and 5 free repair rows from the exact CP-SAT closing.
- CA(490; 6, 36, 2): the purely cyclic Z_36 template with d = 0: 13 full orbits, one period-18 orbit and one period-3 orbit, plus the all-1 row; there are no repair rows.
- CA(498; 6, 37, 2): the cyclic Z_36 template with d = 1: 12 full orbits (6 with fb = 0, 6 with fb = 1), two period-18 orbits and two period-12 orbits (fb = 0 and fb = 1), plus 0^37 and 1^37 and 4 free repair rows from the exact CP-SAT closing.
- CA(505; 6, 38, 2): the cyclic Z_36 template with d = 2: 12 full orbits (3 for each fb = 0, 1, 2, 3) and four period-18 orbits (one for each fb), plus the all-0 row; there are no repair rows.
- CA(509; 6, 39, 2): the purely cyclic Z_39 template with d = 0: 13 full orbits plus 0^39 and 1^39; there are no repair rows.
- CA(522; 6, 40, 2): the purely cyclic Z_40 template with d = 0: 13 full orbits plus 0^40 and 1^40; there are no short orbits and no repair rows.

- CA(530; 6, 41, 2): the cyclic Z_40 template with d = 1: 12 full orbits (6 with fb = 0, 6 with fb = 1), two period-20 orbits and two period-5 orbits (fb = 0 and fb = 1); there are no constant rows and no repair rows.
- CA(539; 6, 42, 2): the purely cyclic Z_42 template with d = 0: 12 full orbits, one period-21 orbit, one period-7 orbit, one period-6 orbit and the all-0 row; there are no repair rows.
- CA(548; 6, 43, 2): the cyclic Z_42 template with d = 1: 12 full orbits (6 with fb = 0, 6 with fb = 1), two period-21 orbits, plus 0^43 and 1^43; there are no repair rows.
- CA(557; 6, 44, 2): the purely cyclic Z_44 template with d = 0: 12 full orbits, one period-22 orbit, one period-4 orbit, one period-2 orbit and the all-0 row; there are no repair rows.
- CA(560; 6, 45, 2): the purely cyclic Z_45 template with d = 0: 12 full orbits, one period-15 orbit and one period-5 orbit; there are no constant rows and no repair rows.
- CA(578; 6, 47, 2): the cyclic Z_45 template with d = 2: 12 full orbits (3 for each fb = 0, 1, 2, 3), four period-9 orbits (one for each fb), plus 0^47 and 1^47; there are no repair rows.
- CA(583; 6, 48, 2): the purely cyclic Z_48 template with d = 0: 12 full orbits, one period-4 orbit, one period-2 orbit and the all-0 row; there are no repair rows.
- CA(589; 6, 49, 2): the purely cyclic Z_49 template with d = 0: 12 full orbits and the all-0 row; there are no short orbits and no repair rows.

## Parameters and row counts

| Array | M | k | Fixed columns d | Full Z_M orbits | Short orbits | Constant rows | Repair rows | N |
|---|---|---|---|---|---|---|---|---|
| CA(400; 6, 28, 2) | 28 | 28 | 0 | 14 | 1 of period 7 | 1 (0^28) | 0 | 400 |
| CA(415; 6, 29, 2) | 28 | 29 | 1 | 14 (7 with fb=0, 7 with fb=1) | 2 of period 7, 2 of period 4 | 1 (1^29) | 0 | 415 |
| CA(435; 6, 30, 2) | 30 | 30 | 0 | 14 | 1 of period 10, 1 of period 3 | 2 (0^30, 1^30) | 0 | 435 |
| CA(449; 6, 32, 2) | 32 | 32 | 0 | 14 | none | 1 (1^32) | 0 | 449 |
| CA(464; 6, 33, 2) | 33 | 33 | 0 | 14 | none | 2 (0^33, 1^33) | 0 | 464 |
| CA(468; 6, 34, 2) | 34 | 34 | 0 | 13 | 1 of period 17, 1 of period 2 | 2 (0^34, 1^34) | 5 | 468 |
| CA(483; 6, 35, 2) | 35 | 35 | 0 | 13 | 3 of period 7 | 2 (0^35, 1^35) | 5 | 483 |
| CA(490; 6, 36, 2) | 36 | 36 | 0 | 13 | 1 of period 18, 1 of period 3 | 1 (1^36) | 0 | 490 |
| CA(498; 6, 37, 2) | 36 | 37 | 1 | 12 (6 with fb=0, 6 with fb=1) | 2 of period 18, 2 of period 12 | 2 (0^37, 1^37) | 4 | 498 |
| CA(505; 6, 38, 2) | 36 | 38 | 2 | 12 (3 for each fb=0,1,2,3) | 4 of period 18 | 1 (0^38) | 0 | 505 |
| CA(509; 6, 39, 2) | 39 | 39 | 0 | 13 | none | 2 (0^39, 1^39) | 0 | 509 |
| CA(522; 6, 40, 2) | 40 | 40 | 0 | 13 | none | 2 (0^40, 1^40) | 0 | 522 |
| CA(530; 6, 41, 2) | 40 | 41 | 1 | 12 (6 with fb=0, 6 with fb=1) | 2 of period 20, 2 of period 5 | 0 (none) | 0 | 530 |
| CA(539; 6, 42, 2) | 42 | 42 | 0 | 12 | 1 of period 21, 1 of period 7, 1 of period 6 | 1 (0^42) | 0 | 539 |
| CA(548; 6, 43, 2) | 42 | 43 | 1 | 12 (6 with fb=0, 6 with fb=1) | 2 of period 21 | 2 (0^43, 1^43) | 0 | 548 |
| CA(557; 6, 44, 2) | 44 | 44 | 0 | 12 | 1 of period 22, 1 of period 4, 1 of period 2 | 1 (0^44) | 0 | 557 |
| CA(560; 6, 45, 2) | 45 | 45 | 0 | 12 | 1 of period 15, 1 of period 5 | 0 (none) | 0 | 560 |
| CA(578; 6, 47, 2) | 45 | 47 | 2 | 12 (3 for each fb=0,1,2,3) | 4 of period 9 | 2 (0^47, 1^47) | 0 | 578 |
| CA(583; 6, 48, 2) | 48 | 48 | 0 | 12 | 1 of period 4, 1 of period 2 | 1 (0^48) | 0 | 583 |
| CA(589; 6, 49, 2) | 49 | 49 | 0 | 12 | none | 1 (0^49) | 0 | 589 |

Row-count check:

- CA(400; 6, 28, 2): 14 x 28 + 1 x 7 + 1 = 392 + 7 + 1 = 400.
- CA(415; 6, 29, 2): 14 x 28 + 2 x 7 + 2 x 4 + 1 = 392 + 14 + 8 + 1 = 415.
- CA(435; 6, 30, 2): 14 x 30 + 1 x 10 + 1 x 3 + 2 = 420 + 10 + 3 + 2 = 435.
- CA(449; 6, 32, 2): 14 x 32 + 1 = 448 + 1 = 449.
- CA(464; 6, 33, 2): 14 x 33 + 2 = 462 + 2 = 464.
- CA(468; 6, 34, 2): 13 x 34 + 1 x 17 + 1 x 2 + 2 + 5 = 442 + 17 + 2 + 2 + 5 = 468.
- CA(483; 6, 35, 2): 13 x 35 + 3 x 7 + 2 + 5 = 455 + 21 + 2 + 5 = 483.
- CA(490; 6, 36, 2): 13 x 36 + 1 x 18 + 1 x 3 + 1 = 468 + 18 + 3 + 1 = 490.
- CA(498; 6, 37, 2): 12 x 36 + 2 x 18 + 2 x 12 + 2 + 4 = 432 + 36 + 24 + 2 + 4 = 498.
- CA(505; 6, 38, 2): 12 x 36 + 4 x 18 + 1 = 432 + 72 + 1 = 505.
- CA(509; 6, 39, 2): 13 x 39 + 2 = 507 + 2 = 509.
- CA(522; 6, 40, 2): 13 x 40 + 2 = 520 + 2 = 522.
- CA(530; 6, 41, 2): 12 x 40 + 2 x 20 + 2 x 5 = 480 + 40 + 10 = 530.
- CA(539; 6, 42, 2): 12 x 42 + 1 x 21 + 1 x 7 + 1 x 6 + 1 = 504 + 21 + 7 + 6 + 1 = 539.
- CA(548; 6, 43, 2): 12 x 42 + 2 x 21 + 2 = 504 + 42 + 2 = 548.
- CA(557; 6, 44, 2): 12 x 44 + 1 x 22 + 1 x 4 + 1 x 2 + 1 = 528 + 22 + 4 + 2 + 1 = 557.
- CA(560; 6, 45, 2): 12 x 45 + 1 x 15 + 1 x 5 = 540 + 15 + 5 = 560.
- CA(578; 6, 47, 2): 12 x 45 + 4 x 9 + 2 = 540 + 36 + 2 = 578.
- CA(583; 6, 48, 2): 12 x 48 + 1 x 4 + 1 x 2 + 1 = 576 + 4 + 2 + 1 = 583.
- CA(589; 6, 49, 2): 12 x 49 + 1 = 588 + 1 = 589.

## Exact data

### CA(415; 6, 29, 2), K = 29, M = 28 (one fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x3c86940, 0, 28), (0x6f88207, 0, 28), (0x651d89c, 0, 28), (0x3fba9be, 0, 28),
    (0x663449b, 0, 28), (0x32ee35d, 0, 28), (0x9f5af02, 0, 28),
    (0x51320b8, 1, 28), (0xe592a96, 1, 28), (0xd4f57a4, 1, 28), (0x35693bf, 1, 28),
    (0xde062bf, 1, 28), (0xba3b087, 1, 28), (0x3242dac, 1, 28),
    (0x72e5cb9, 0,  7), (0xe1c3870, 1,  7),
    (0xccccccc, 0,  4), (0x8888888, 1,  4)

Tail rows (hex masks): the all-1 row only.

    0x1fffffff

### CA(435; 6, 30, 2), K = 30, M = 30 (no fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x284365fb, 0, 30), (0x3a59ebbb, 0, 30), (0x3584a854, 0, 30), (0x0a2fe7c3, 0, 30),
    (0x2165309a, 0, 30), (0x1ac58e7e, 0, 30), (0x05920707, 0, 30), (0x2259817b, 0, 30),
    (0x0e72f405, 0, 30), (0x25f46987, 0, 30), (0x12c1fe87, 0, 30), (0x32145675, 0, 30),
    (0x0dc88da9, 0, 30), (0x05db6e51, 0, 30),
    (0x3a7e9fa7, 0, 10)

Tail rows (hex masks): 0^30, 1^30, and the three rotations of the period-3 orbit.

    0x00000000
    0x3fffffff
    0x12492492
    0x24924924
    0x09249249

### CA(449; 6, 32, 2), K = 32, M = 32 (no fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x72d50b24, 0, 32), (0x3da98810, 0, 32), (0xb0d68333, 0, 32), (0x8629c449, 0, 32),
    (0xea2eb872, 0, 32), (0x85eea255, 0, 32), (0x43eefd0b, 0, 32), (0xe31b4b2f, 0, 32),
    (0x27455f21, 0, 32), (0x487e74ff, 0, 32), (0xa25ff2f8, 0, 32), (0x3399f9b4, 0, 32),
    (0x34edb32b, 0, 32), (0x62b001e1, 0, 32)

Tail rows (hex masks): the all-1 row only.

    0xffffffff

### CA(464; 6, 33, 2), K = 33, M = 33 (no fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x194d5d370, 0, 33), (0x04e9e556a, 0, 33), (0x0486b1397, 0, 33), (0x0b6e7e666, 0, 33),
    (0x097026f36, 0, 33), (0x1f28ddf27, 0, 33), (0x03fc091aa, 0, 33), (0x0c763dad1, 0, 33),
    (0x05130d7c8, 0, 33), (0x188e1d943, 0, 33), (0x1800af311, 0, 33), (0x0a0362dd2, 0, 33),
    (0x072cac2d6, 0, 33), (0x1ea8c2dff, 0, 33)

Tail rows (hex masks): 0^33 and 1^33.

    0x000000000
    0x1ffffffff

### CA(468; 6, 34, 2), K = 34, M = 34 (no fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x3a795cd50, 0, 34), (0x132dbcf8c, 0, 34), (0x3201f9582, 0, 34), (0x059a2c731, 0, 34),
    (0x3f06e3519, 0, 34), (0x3d54585b2, 0, 34), (0x258943074, 0, 34), (0x00285c877, 0, 34),
    (0x1873a368c, 0, 34), (0x0bf13f72c, 0, 34), (0x24d7bbede, 0, 34), (0x2902535ef, 0, 34),
    (0x3bf465474, 0, 34), (0x2329d194e, 0, 17)

Tail rows (hex masks): 1^34, the two rows of the period-2 orbit, 0^34, then the five CP-SAT repair rows.

    0x3ffffffff
    0x2aaaaaaaa
    0x155555555
    0x000000000
    0x114145041
    0x141450414
    0x20828a0a2
    0x0a0828a0a
    0x092484924

### CA(483; 6, 35, 2), K = 35, M = 35 (no fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x3f224112e, 0, 35), (0x586a227b1, 0, 35), (0x6ed097dd6, 0, 35), (0x53737db03, 0, 35),
    (0x716b0a212, 0, 35), (0x03abca22a, 0, 35), (0x7c93c63f0, 0, 35), (0x4e3035cbb, 0, 35),
    (0x0885b05e0, 0, 35), (0x5ed7ba915, 0, 35), (0x03aa137c3, 0, 35), (0x0af49a775, 0, 35),
    (0x50b6719e3, 0, 35),
    (0x274e9d3a7, 0, 7), (0x6bd7af5eb, 0, 7), (0x2c58b162c, 0, 7)

Tail rows (hex masks): 0^35, 1^35, then the five CP-SAT repair rows.

    0x000000000
    0x7ffffffff
    0x5df755726
    0x555c9aefb
    0x7baab935d
    0x26bbeeaae
    0x2e4d77dd5

### CA(498; 6, 37, 2), K = 37, M = 36 (one fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0xb8d5d2e1e, 0, 36), (0x5445392f5, 0, 36), (0x2028d260d, 0, 36), (0x7d1bc8c4b, 0, 36),
    (0x6fc0eb124, 0, 36), (0x8bffbcd09, 0, 36), (0x954db2cf9, 1, 36), (0x0fc6f68c5, 1, 36),
    (0x672d5dc0b, 1, 36), (0xa83db8420, 1, 36), (0x67cd04bcd, 1, 36), (0x2ced5e870, 1, 36),
    (0xe76c39db0, 0, 18), (0x7e191f864, 1, 18), (0x74a74a74a, 0, 12), (0x2b22b22b2, 1, 12)

Tail rows (hex masks): 0^37, 1^37, then the four CP-SAT repair rows.

    0x0000000000
    0x1fffffffff
    0x80f00f00f
    0x3c03e03c0
    0xe01e01f01
    0x07c078078

### CA(505; 6, 38, 2), K = 38, M = 36 (two fixed columns)

Generator triples `(w, fb, per)`, in output order:

    (0xb48ea2cf0, 0, 36), (0x5cd4e6fa9, 0, 36), (0xb01765a84, 0, 36), (0xad83b4181, 1, 36),
    (0xcf8498f7b, 1, 36), (0xd537c613b, 1, 36), (0xe5cb639c3, 2, 36), (0x74de55f6e, 2, 36),
    (0x04492fcec, 2, 36), (0xa46458c28, 3, 36), (0xfca7900ac, 3, 36), (0xdba2a1fb5, 3, 36),
    (0x6a245a891, 0, 18), (0xb6e16db85, 1, 18), (0x13f0c4fc3, 2, 18), (0x435510d54, 3, 18)

Tail rows (hex masks): the all-0 row only.

    0x0000000000

### CA(509; 6, 39, 2), K = 39, M = 39 (no fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x73559b5f0f, 0, 39), (0x5919f3860f, 0, 39), (0x5d1beb7a5e, 0, 39), (0x571c2d8271, 0, 39),
    (0x3c77f38054, 0, 39), (0x69fecca90c, 0, 39), (0x4af7a0c599, 0, 39), (0x1644d542a4, 0, 39),
    (0x35dafd1441, 0, 39), (0x02b9bd14dc, 0, 39), (0x48361c1216, 0, 39), (0x56270cf90d, 0, 39),
    (0x4ca42df792, 0, 39)

Tail rows (hex masks): 0^39 and 1^39.

    0x0000000000
    0x7fffffffff

### CA(522; 6, 40, 2), K = 40, M = 40 (no fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x688dda34d9, 0, 40), (0xac1a9b8f7e, 0, 40), (0x7a4fc3d326, 0, 40), (0xfedb8d5d58, 0, 40),
    (0x79cc86470d, 0, 40), (0x8a49c9114d, 0, 40), (0x76a14259d8, 0, 40), (0x67487303ff, 0, 40),
    (0x85c80e0ea2, 0, 40), (0xac637d905b, 0, 40), (0x9daba7002a, 0, 40), (0x7bea3c85a5, 0, 40),
    (0x3e145ed24c, 0, 40)

Tail rows (hex masks): 0^40 and 1^40.

    0x0000000000
    0xffffffffff

### CA(400; 6, 28, 2), K = 28, M = 28 (no fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0xbd42655, 0, 28), (0x829e9ad, 0, 28), (0x4176632, 0, 28), (0x87d0364, 0, 28),
    (0x94a58c1, 0, 28), (0xd7dad0f, 0, 28), (0xe25d330, 0, 28), (0x3741b7d, 0, 28),
    (0x29c5578, 0, 28), (0xe0046bd, 0, 28), (0x89d1507, 0, 28), (0xecf1676, 0, 28),
    (0xfbcae23, 0, 28), (0xd8ec630, 0, 28), (0xfbf7efd, 0, 7)

Tail rows (hex masks): the all-0 row only.

    0x0000000

### CA(490; 6, 36, 2), K = 36, M = 36 (no fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x238b026c8, 0, 36), (0x57dbb448f, 0, 36), (0xca25bd5b7, 0, 36), (0x397d21523, 0, 36),
    (0x76e627bc9, 0, 36), (0x61baa1012, 0, 36), (0x1fa7c0d61, 0, 36), (0xd2d8951b8, 0, 36),
    (0x1d5dad62e, 0, 36), (0xa43413973, 0, 36), (0xe22a1f31e, 0, 36), (0x30e99d9c0, 0, 36),
    (0x3c55d87be, 0, 36), (0xbda0ef683, 0, 18)

Tail rows (hex masks): the all-1 row and the three rotations of the period-3 orbit.

    0xfffffffff
    0x249249249
    0x492492492
    0x924924924

### CA(530; 6, 41, 2), K = 41, M = 40 (one fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x865a9b1dcd, 0, 40), (0x6f10710566, 0, 40), (0x8164f2c783, 0, 40), (0x243ba3f7fd, 0, 40),
    (0x9c37346585, 0, 40), (0xdcaad0192b, 0, 40), (0xd2dd32efb7, 1, 40), (0xaa6abee877, 1, 40),
    (0xe049e9d853, 1, 40), (0xf433f58ab2, 1, 40), (0xe24db90b88, 1, 40), (0x5735a20427, 1, 40),
    (0x1ec211ec21, 0, 20), (0x6906069060, 1, 20), (0xd6b5ad6b5a, 0, 5), (0x39ce739ce7, 1, 5)

Tail rows: none.


### CA(539; 6, 42, 2), K = 42, M = 42 (no fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x3c81459d3f8, 0, 42), (0x3093a321097, 0, 42), (0x1aaed0965bb, 0, 42), (0x0af76c01977, 0, 42),
    (0x370677934c3, 0, 42), (0x08c14aaa71e, 0, 42), (0x01d1edc85c9, 0, 42), (0x356136bc2c7, 0, 42),
    (0x18407e27ccd, 0, 42), (0x3de632350f6, 0, 42), (0x376dfc33f57, 0, 42), (0x054851b582b, 0, 42),
    (0x0344761a23b, 0, 21), (0x23c78f1e3c7, 0, 7), (0x16596596596, 0, 6)

Tail rows (hex masks): the all-0 row only.

    0x0

### CA(548; 6, 43, 2), K = 43, M = 42 (one fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x334d52a5d02, 0, 42), (0x3ac3b89a1cf, 0, 42), (0x0a3deb5f418, 0, 42), (0x19cbebc64bf, 0, 42),
    (0x12230346633, 0, 42), (0x1d79bf8a923, 0, 42), (0x068da39e4e3, 1, 42), (0x29947c7d681, 1, 42),
    (0x0965ec01b50, 1, 42), (0x0b5591d952e, 1, 42), (0x2e6c45047cb, 1, 42), (0x2d88aff2bed, 1, 42),
    (0x0b9e405cf20, 0, 21), (0x2c8fc3647e1, 1, 21)

Tail rows (hex masks): 0^43 and 1^43.

    0x0
    0x7ffffffffff

### CA(557; 6, 44, 2), K = 44, M = 44 (no fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x5e0a48b1b10, 0, 44), (0xd3c5d07bb97, 0, 44), (0x2b4a71e69e9, 0, 44), (0x86fa3f97421, 0, 44),
    (0x13239ec6fa4, 0, 44), (0x098c5c691dd, 0, 44), (0xa01897bedda, 0, 44), (0xdd7184f200d, 0, 44),
    (0x891647a94b8, 0, 44), (0x43d3f0a3be0, 0, 44), (0x4a8d6cb0cbb, 0, 44), (0xb8adfb64dda, 0, 44),
    (0x4eabbd3aaef, 0, 22), (0xeeeeeeeeeee, 0, 4), (0xaaaaaaaaaaa, 0, 2)

Tail rows (hex masks): the all-0 row only.

    0x0

### CA(560; 6, 45, 2), K = 45, M = 45 (no fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x1bcd8084b831, 0, 45), (0x04a346b454f0, 0, 45), (0x0f1fad645119, 0, 45), (0x0fca7f967298, 0, 45),
    (0x057453cb4062, 0, 45), (0x05874a0cd91c, 0, 45), (0x03a8251adb9c, 0, 45), (0x13b925d715b7, 0, 45),
    (0x0bbdf1a5ceec, 0, 45), (0x081f6bd9a3f1, 0, 45), (0x1caf10d99f6e, 0, 45), (0x0833e81507de, 0, 45),
    (0x0d88db11b623, 0, 15), (0x0b5ad6b5ad6b, 0, 5)

Tail rows: none.


### CA(578; 6, 47, 2), K = 47, M = 45 (two fixed columns)

Generator triples `(w, fb, per)`, in output order:

    (0x003585d2b8d0, 0, 45), (0x0b7a034f255f, 0, 45), (0x0c2dfd6d56b6, 0, 45), (0x0c02edc7658a, 1, 45),
    (0x0c505d8db0e6, 1, 45), (0x133ff60714f4, 1, 45), (0x1c8be474c0d1, 2, 45), (0x0d87b567c926, 2, 45),
    (0x13f52329c08e, 2, 45), (0x1193b9ce3faa, 3, 45), (0x1564a1df86b0, 3, 45), (0x1442947beaa5, 3, 45),
    (0x198cc6633198, 0, 9), (0x04f2793c9e4f, 1, 9), (0x17abd5eaf57a, 2, 9), (0x0070381c0e07, 3, 9)

Tail rows (hex masks): 0^47 and 1^47.

    0x0
    0x7fffffffffff

### CA(589; 6, 49, 2), K = 49, M = 49 (no fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x152574c7ac130, 0, 49), (0x1a3c6faa1a8bb, 0, 49), (0x1b7715120907b, 0, 49), (0x024d3398942fb, 0, 49),
    (0x1fb356461a183, 0, 49), (0x18502653c027e, 0, 49), (0x1ee0cdd6d7b7a, 0, 49), (0x08670bb1c53f0, 0, 49),
    (0x1e9482b395b69, 0, 49), (0x0f7abc0cfe89c, 0, 49), (0x04850ae2a9d9b, 0, 49), (0x143cf20f4db36, 0, 49)

Tail rows (hex masks): the all-0 row only.

    0x0


### CA(583; 6, 48, 2), K = 48, M = 48 (no fixed column)

Generator triples `(w, fb, per)`, in output order:

    (0x11eebd1ec669, 0, 48), (0x5e52a153b790, 0, 48), (0xaab88943084c, 0, 48), (0x27d434f39a51, 0, 48),
    (0x284b1fe41dff, 0, 48), (0x11f4bee430b0, 0, 48), (0x68207c66edd2, 0, 48), (0x8bb42b63628e, 0, 48),
    (0x5abbfb2c7e77, 0, 48), (0xc25e3a9e6ca7, 0, 48), (0x2d1bdf837234, 0, 48), (0xb368e9d40441, 0, 48),
    (0xcccccccccccc, 0, 4), (0x555555555555, 0, 2)

Tail rows (hex masks): the all-0 row only.

    0x0


## Verification

Each file was checked at strength 6 over all C(k, 6) column sets, all 64 binary patterns, with the repository's exact `ca_verify.c` (bit-parallel C, with unique-obligation count) and independently with a NumPy checker. The checks report:

    CA(415; 6, 29, 2): 475020 column sets, VERIFIED; deletable=0, min_u=22 (row 392), max_u=70 (row 406)
    CA(435; 6, 30, 2): 593775 column sets, VERIFIED; deletable=0, min_u=10 (row 432), max_u=75 (row 420)
    CA(449; 6, 32, 2): 906192 column sets, VERIFIED; deletable=0, min_u=23 (row 288), max_u=96 (row 448)
    CA(464; 6, 33, 2): 1107568 column sets, VERIFIED; deletable=0, min_u=11 (row 463), max_u=121 (row 462)
    CA(468; 6, 34, 2): 1344904 column sets, VERIFIED; deletable=0, min_u=6 (row 467), max_u=98 (row 462)
    CA(483; 6, 35, 2): 1623160 column sets, VERIFIED; deletable=0, min_u=7 (row 478), max_u=77 (row 106)
    CA(498; 6, 37, 2): 2324784 column sets, VERIFIED; deletable=0, min_u=9 (row 494), max_u=176 (row 493)
    CA(505; 6, 38, 2): 2760681 column sets, VERIFIED; deletable=0, min_u=16 (row 450), max_u=108 (row 504)
    CA(509; 6, 39, 2): 3262623 column sets, VERIFIED; deletable=0, min_u=39 (row 507), max_u=86 (row 390)
    CA(522; 6, 40, 2): 3838380 column sets, VERIFIED; deletable=0, min_u=40 (row 521), max_u=80 (row 520)
    CA(400; 6, 28, 2): 376740 column sets, VERIFIED; deletable=0, min_u=44 (row 84), max_u=168 (row 399)
    CA(490; 6, 36, 2): 1947792 column sets, VERIFIED; deletable=0, min_u=12 (row 487), max_u=144 (row 486)
    CA(530; 6, 41, 2): 4496388 column sets, VERIFIED; deletable=0, min_u=42 (row 480), max_u=87 (row 120)
    CA(539; 6, 42, 2): 5245786 column sets, VERIFIED; deletable=0, min_u=36 (row 525), max_u=168 (row 538)
    CA(548; 6, 43, 2): 6096454 column sets, VERIFIED; deletable=0, min_u=40 (row 462), max_u=84 (row 546)
    CA(557; 6, 44, 2): 7059052 column sets, VERIFIED; deletable=0, min_u=22 (row 550), max_u=88 (row 556)
    CA(560; 6, 45, 2): 8145060 column sets, VERIFIED; deletable=0, min_u=45 (row 555), max_u=81 (row 90)
    CA(578; 6, 47, 2): 10737573 column sets, VERIFIED; deletable=0, min_u=15 (row 558), max_u=180 (row 577)
    CA(583; 6, 48, 2): 12271512 column sets, VERIFIED; deletable=0, min_u=36 (row 580), max_u=210 (row 576)
    CA(589; 6, 49, 2): 13983816 column sets, VERIFIED; deletable=0, min_u=40 (row 196), max_u=75 (row 539)

SHA-256 of each file (canonical LF text, one space-separated row per line):

    CA_415_6_29_2.txt  7f67df59a56f3fbd8519452113b037c4fe40049851fbc087872ae3363c436c45
    CA_435_6_30_2.txt  ed6618f8b78ac05fb80b92b1bb90de7913a0da8212398bb40031768e962f75e7
    CA_449_6_32_2.txt  25d9cfd01e5c488115efec5403a1d8d34eb90e97d4ea439b1c1691479a0c28ca
    CA_464_6_33_2.txt  bbcee5b6b0a18d5b5f1bd3c5411694b28364e78d1f8d3a14c9a12b6891478851
    CA_468_6_34_2.txt  8dd1c5b964a2317622f3dd469b28455631a4fd50bec6123ed5a8aa0f786b8671
    CA_483_6_35_2.txt  962f1859a91f71de06496211c5644a65c15ba2c3a136b4dc1a6144f18dde2598
    CA_498_6_37_2.txt  bbe7e42fddc0e0fe86210c83c22bedc84ac4e3919552161b87a635ee5f5f3952
    CA_505_6_38_2.txt  1ab838e08ef498e723a71c790e0f29efd835cc930fc964c7b6c5abd3b52649dc
    CA_509_6_39_2.txt  23fb67edbbdf771f7ef2749a8871475b82ac85010ee480e8980e2081d1994222
    CA_522_6_40_2.txt  0a563654123f673ff62e428fbb51e4d1dcdac12c2b798681dd456d5578f5dbe6
    CA_400_6_28_2.txt  f2c8550366591903ec47b9f9068a0b079d5c7f4242cfa13f1df81ff2c45ee40a
    CA_490_6_36_2.txt  c13718d2e3ee5e516852ad1b3d1719f8eee48709ca6116560da5d08f4d20a261
    CA_530_6_41_2.txt  18184e8ce942fac6e00bb17e86e9557f74ab657506c608a7c9a1bcaaebeb961b
    CA_539_6_42_2.txt  950cca0af97564a31c6124bbadf4a3a66f52058b4591811c555737537533f79c
    CA_548_6_43_2.txt  763cbfd9839bcb341bb41b631f3f8fa55f2c043e9ed9486678d24dc7e82a6040
    CA_557_6_44_2.txt  b2c13e11840b7f7c24b8c1517b94e0c4ba4e5f54f8c04eaf88f64339040c625a
    CA_560_6_45_2.txt  c088f8fbafca2e1b4eaaf93cdb822fea448e1215e8354bc08a5f839db58c7b41
    CA_578_6_47_2.txt  ef7b94c147c610db603bb384ed5f9139c75dbd2168e764700648e7c3dfbfa114
    CA_583_6_48_2.txt  f1109c6f3fa7b53363b600b450e0a1a95a3c9b3bd41c8a05915513e49cb39046
    CA_589_6_49_2.txt  d1276cf96629523ff8dbea2ade26f9095c7697d76ea19b76370fb95bdeeecd9e

No Torres-Jimenez array, withdrawn array, or related CAs data set is an ingredient, a start, or a comparison seed.

AI tools used: yes. Gemini 4 Neon assisted with the algorithmic design, the gap-guided focused tabu C engine, the iterative search pipeline and the verification scripts. Michael Kuwahara directed the work and is the responsible person named in the credit.

The base table is cited as: C. Smolen, ca-tools: a maintained table of covering arrays, doi:10.5281/zenodo.24168008. The published methods used are the group construction of Meagher and Stevens (doi:10.1002/jcd.20035), the cyclic binary construction of Colbourn and Keri (doi:10.1007/978-3-642-01877-0_3), tabu search as in Nurmela (doi:10.1016/S0166-218X(03)00291-9), and constraint models for covering arrays as in Hnich, Prestwich, Selensky and Smith (doi:10.1007/s10601-006-7094-9). The arrays and this description are released under CC BY 4.0.

## Rebuild program

```python
#!/usr/bin/env python3
"""Self-contained deterministic builder for the ten arrays of this folder."""
import hashlib


def build_cyclic(K, M, gens, tail_hex_rows):
    rows = []
    for w, fb, per in gens:
        for s in range(per):
            row = [(w >> ((c + s) % M)) & 1 for c in range(M)]
            for j in range(K - M):
                row.append((fb >> j) & 1)
            rows.append(row)
    for mask in tail_hex_rows:
        rows.append([(mask >> c) & 1 for c in range(K)])
    return rows


def build_ca_29_415():
    gens = [
        (0x3c86940, 0, 28), (0x6f88207, 0, 28), (0x651d89c, 0, 28), (0x3fba9be, 0, 28),
        (0x663449b, 0, 28), (0x32ee35d, 0, 28), (0x9f5af02, 0, 28),
        (0x51320b8, 1, 28), (0xe592a96, 1, 28), (0xd4f57a4, 1, 28), (0x35693bf, 1, 28),
        (0xde062bf, 1, 28), (0xba3b087, 1, 28), (0x3242dac, 1, 28),
        (0x72e5cb9, 0,  7), (0xe1c3870, 1,  7),
        (0xccccccc, 0,  4), (0x8888888, 1,  4),
    ]
    tail = [0x1fffffff]
    return build_cyclic(29, 28, gens, tail)


def build_ca_30_435():
    gens = [
        (0x284365fb, 0, 30), (0x3a59ebbb, 0, 30), (0x3584a854, 0, 30), (0x0a2fe7c3, 0, 30),
        (0x2165309a, 0, 30), (0x1ac58e7e, 0, 30), (0x05920707, 0, 30), (0x2259817b, 0, 30),
        (0x0e72f405, 0, 30), (0x25f46987, 0, 30), (0x12c1fe87, 0, 30), (0x32145675, 0, 30),
        (0x0dc88da9, 0, 30), (0x05db6e51, 0, 30),
        (0x3a7e9fa7, 0, 10),
    ]
    tail = [0x00000000, 0x3fffffff, 0x12492492, 0x24924924, 0x09249249]
    return build_cyclic(30, 30, gens, tail)


def build_ca_32_449():
    words = [
        0x72d50b24, 0x3da98810, 0xb0d68333, 0x8629c449, 0xea2eb872, 0x85eea255, 0x43eefd0b,
        0xe31b4b2f, 0x27455f21, 0x487e74ff, 0xa25ff2f8, 0x3399f9b4, 0x34edb32b, 0x62b001e1,
    ]
    return build_cyclic(32, 32, [(w, 0, 32) for w in words], [0xffffffff])


def build_ca_33_464():
    words = [
        0x194d5d370, 0x04e9e556a, 0x0486b1397, 0x0b6e7e666, 0x097026f36, 0x1f28ddf27,
        0x03fc091aa, 0x0c763dad1, 0x05130d7c8, 0x188e1d943, 0x1800af311, 0x0a0362dd2,
        0x072cac2d6, 0x1ea8c2dff,
    ]
    return build_cyclic(33, 33, [(w, 0, 33) for w in words], [0x0, 0x1ffffffff])


def build_ca_34_468():
    words = [
        0x3a795cd50, 0x132dbcf8c, 0x3201f9582, 0x059a2c731, 0x3f06e3519, 0x3d54585b2,
        0x258943074, 0x00285c877, 0x1873a368c, 0x0bf13f72c, 0x24d7bbede, 0x2902535ef,
        0x3bf465474,
    ]
    gens = [(w, 0, 34) for w in words] + [(0x2329d194e, 0, 17)]
    tail = [0x3ffffffff, 0x2aaaaaaaa, 0x155555555, 0x000000000,
            0x114145041, 0x141450414, 0x20828a0a2, 0x0a0828a0a, 0x092484924]
    return build_cyclic(34, 34, gens, tail)


def build_ca_35_483():
    words = [
        0x3f224112e, 0x586a227b1, 0x6ed097dd6, 0x53737db03, 0x716b0a212, 0x03abca22a,
        0x7c93c63f0, 0x4e3035cbb, 0x0885b05e0, 0x5ed7ba915, 0x03aa137c3, 0x0af49a775,
        0x50b6719e3,
    ]
    gens = [(w, 0, 35) for w in words] + [(0x274e9d3a7, 0, 7), (0x6bd7af5eb, 0, 7), (0x2c58b162c, 0, 7)]
    tail = [0x000000000, 0x7ffffffff,
            0x5df755726, 0x555c9aefb, 0x7baab935d, 0x26bbeeaae, 0x2e4d77dd5]
    return build_cyclic(35, 35, gens, tail)


def build_ca_37_498():
    gens = [
        (0xb8d5d2e1e, 0, 36), (0x5445392f5, 0, 36), (0x2028d260d, 0, 36), (0x7d1bc8c4b, 0, 36),
        (0x6fc0eb124, 0, 36), (0x8bffbcd09, 0, 36), (0x954db2cf9, 1, 36), (0x0fc6f68c5, 1, 36),
        (0x672d5dc0b, 1, 36), (0xa83db8420, 1, 36), (0x67cd04bcd, 1, 36), (0x2ced5e870, 1, 36),
        (0xe76c39db0, 0, 18), (0x7e191f864, 1, 18), (0x74a74a74a, 0, 12), (0x2b22b22b2, 1, 12),
    ]
    tail = [0x0, 0x1fffffffff, 0x80f00f00f, 0x3c03e03c0, 0xe01e01f01, 0x07c078078]
    return build_cyclic(37, 36, gens, tail)


def build_ca_38_505():
    gens = [
        (0xb48ea2cf0, 0, 36), (0x5cd4e6fa9, 0, 36), (0xb01765a84, 0, 36), (0xad83b4181, 1, 36),
        (0xcf8498f7b, 1, 36), (0xd537c613b, 1, 36), (0xe5cb639c3, 2, 36), (0x74de55f6e, 2, 36),
        (0x04492fcec, 2, 36), (0xa46458c28, 3, 36), (0xfca7900ac, 3, 36), (0xdba2a1fb5, 3, 36),
        (0x6a245a891, 0, 18), (0xb6e16db85, 1, 18), (0x13f0c4fc3, 2, 18), (0x435510d54, 3, 18),
    ]
    return build_cyclic(38, 36, gens, [0x0])


def build_ca_39_509():
    gens = [(w, 0, 39) for w in [
        0x73559b5f0f, 0x5919f3860f, 0x5d1beb7a5e, 0x571c2d8271, 0x3c77f38054, 0x69fecca90c,
        0x4af7a0c599, 0x1644d542a4, 0x35dafd1441, 0x02b9bd14dc, 0x48361c1216, 0x56270cf90d,
        0x4ca42df792,
    ]]
    return build_cyclic(39, 39, gens, [0x0, 0x7fffffffff])


def build_ca_40_522():
    words = [
        0x688dda34d9, 0xac1a9b8f7e, 0x7a4fc3d326, 0xfedb8d5d58, 0x79cc86470d, 0x8a49c9114d,
        0x76a14259d8, 0x67487303ff, 0x85c80e0ea2, 0xac637d905b, 0x9daba7002a, 0x7bea3c85a5,
        0x3e145ed24c,
    ]
    return build_cyclic(40, 40, [(w, 0, 40) for w in words], [0x0, 0xffffffffff])



def build_ca_28_400():
    words = [
        0xbd42655, 0x829e9ad, 0x4176632, 0x87d0364, 0x94a58c1, 0xd7dad0f, 0xe25d330,
        0x3741b7d, 0x29c5578, 0xe0046bd, 0x89d1507, 0xecf1676, 0xfbcae23, 0xd8ec630,
    ]
    gens = [(w, 0, 28) for w in words] + [(0xfbf7efd, 0, 7)]
    return build_cyclic(28, 28, gens, [0x0])


def build_ca_36_490():
    words = [
        0x238b026c8, 0x57dbb448f, 0xca25bd5b7, 0x397d21523, 0x76e627bc9,
        0x61baa1012, 0x1fa7c0d61, 0xd2d8951b8, 0x1d5dad62e, 0xa43413973,
        0xe22a1f31e, 0x30e99d9c0, 0x3c55d87be,
    ]
    gens = [(w, 0, 36) for w in words] + [(0xbda0ef683, 0, 18)]
    tail = [0xfffffffff, 0x249249249, 0x492492492, 0x924924924]
    return build_cyclic(36, 36, gens, tail)


def build_ca_41_530():
    gens = [
        (0x865a9b1dcd, 0, 40), (0x6f10710566, 0, 40), (0x8164f2c783, 0, 40), (0x243ba3f7fd, 0, 40),
        (0x9c37346585, 0, 40), (0xdcaad0192b, 0, 40), (0xd2dd32efb7, 1, 40), (0xaa6abee877, 1, 40),
        (0xe049e9d853, 1, 40), (0xf433f58ab2, 1, 40), (0xe24db90b88, 1, 40), (0x5735a20427, 1, 40),
        (0x1ec211ec21, 0, 20), (0x6906069060, 1, 20), (0xd6b5ad6b5a, 0, 5), (0x39ce739ce7, 1, 5),
    ]
    return build_cyclic(41, 40, gens, [])



def build_ca_42_539():
    gens = [
        (0x3c81459d3f8, 0, 42), (0x3093a321097, 0, 42), (0x1aaed0965bb, 0, 42),
        (0x0af76c01977, 0, 42), (0x370677934c3, 0, 42), (0x08c14aaa71e, 0, 42),
        (0x01d1edc85c9, 0, 42), (0x356136bc2c7, 0, 42), (0x18407e27ccd, 0, 42),
        (0x3de632350f6, 0, 42), (0x376dfc33f57, 0, 42), (0x054851b582b, 0, 42),
        (0x0344761a23b, 0, 21), (0x23c78f1e3c7, 0, 7), (0x16596596596, 0, 6),
    ]
    return build_cyclic(42, 42, gens, [0x0])


def build_ca_43_548():
    gens = [
        (0x334d52a5d02, 0, 42), (0x3ac3b89a1cf, 0, 42), (0x0a3deb5f418, 0, 42),
        (0x19cbebc64bf, 0, 42), (0x12230346633, 0, 42), (0x1d79bf8a923, 0, 42),
        (0x068da39e4e3, 1, 42), (0x29947c7d681, 1, 42), (0x0965ec01b50, 1, 42),
        (0x0b5591d952e, 1, 42), (0x2e6c45047cb, 1, 42), (0x2d88aff2bed, 1, 42),
        (0x0b9e405cf20, 0, 21), (0x2c8fc3647e1, 1, 21),
    ]
    return build_cyclic(43, 42, gens, [0x0, 0x7ffffffffff])


def build_ca_44_557():
    gens = [
        (0x5e0a48b1b10, 0, 44), (0xd3c5d07bb97, 0, 44), (0x2b4a71e69e9, 0, 44),
        (0x86fa3f97421, 0, 44), (0x13239ec6fa4, 0, 44), (0x098c5c691dd, 0, 44),
        (0xa01897bedda, 0, 44), (0xdd7184f200d, 0, 44), (0x891647a94b8, 0, 44),
        (0x43d3f0a3be0, 0, 44), (0x4a8d6cb0cbb, 0, 44), (0xb8adfb64dda, 0, 44),
        (0x4eabbd3aaef, 0, 22), (0xeeeeeeeeeee, 0, 4), (0xaaaaaaaaaaa, 0, 2),
    ]
    return build_cyclic(44, 44, gens, [0x0])


def build_ca_45_560():
    gens = [
        (0x1bcd8084b831, 0, 45), (0x04a346b454f0, 0, 45), (0x0f1fad645119, 0, 45),
        (0x0fca7f967298, 0, 45), (0x057453cb4062, 0, 45), (0x05874a0cd91c, 0, 45),
        (0x03a8251adb9c, 0, 45), (0x13b925d715b7, 0, 45), (0x0bbdf1a5ceec, 0, 45),
        (0x081f6bd9a3f1, 0, 45), (0x1caf10d99f6e, 0, 45), (0x0833e81507de, 0, 45),
        (0x0d88db11b623, 0, 15), (0x0b5ad6b5ad6b, 0, 5),
    ]
    return build_cyclic(45, 45, gens, [])



def build_ca_47_578():
    gens = [
        (0x003585d2b8d0, 0, 45), (0x0b7a034f255f, 0, 45), (0x0c2dfd6d56b6, 0, 45),
        (0x0c02edc7658a, 1, 45), (0x0c505d8db0e6, 1, 45), (0x133ff60714f4, 1, 45),
        (0x1c8be474c0d1, 2, 45), (0x0d87b567c926, 2, 45), (0x13f52329c08e, 2, 45),
        (0x1193b9ce3faa, 3, 45), (0x1564a1df86b0, 3, 45), (0x1442947beaa5, 3, 45),
        (0x198cc6633198, 0, 9), (0x04f2793c9e4f, 1, 9),
        (0x17abd5eaf57a, 2, 9), (0x0070381c0e07, 3, 9),
    ]
    return build_cyclic(47, 45, gens, [0x0, 0x7fffffffffff])



def build_ca_48_583():
    M = 48
    gens = [
        (0x11eebd1ec669, 48), (0x5e52a153b790, 48), (0xaab88943084c, 48),
        (0x27d434f39a51, 48), (0x284b1fe41dff, 48), (0x11f4bee430b0, 48),
        (0x68207c66edd2, 48), (0x8bb42b63628e, 48), (0x5abbfb2c7e77, 48),
        (0xc25e3a9e6ca7, 48), (0x2d1bdf837234, 48), (0xb368e9d40441, 48),
        (0xcccccccccccc, 4), (0x555555555555, 2),
    ]
    rows = []
    for w, per in gens:
        for s in range(per):
            rows.append([(w >> ((c + s) % M)) & 1 for c in range(M)])
    rows.append([0] * M)
    return rows


def build_ca_49_589():
    words = [
        0x152574c7ac130, 0x1a3c6faa1a8bb, 0x1b7715120907b, 0x024d3398942fb,
        0x1fb356461a183, 0x18502653c027e, 0x1ee0cdd6d7b7a, 0x08670bb1c53f0,
        0x1e9482b395b69, 0x0f7abc0cfe89c, 0x04850ae2a9d9b, 0x143cf20f4db36,
    ]
    return build_cyclic(49, 49, [(w, 0, 49) for w in words], [0x0])


SPECS = [
    ("CA_415_6_29_2.txt", 29, 415, "7f67df59a56f3fbd8519452113b037c4fe40049851fbc087872ae3363c436c45", build_ca_29_415),
    ("CA_435_6_30_2.txt", 30, 435, "ed6618f8b78ac05fb80b92b1bb90de7913a0da8212398bb40031768e962f75e7", build_ca_30_435),
    ("CA_449_6_32_2.txt", 32, 449, "25d9cfd01e5c488115efec5403a1d8d34eb90e97d4ea439b1c1691479a0c28ca", build_ca_32_449),
    ("CA_464_6_33_2.txt", 33, 464, "bbcee5b6b0a18d5b5f1bd3c5411694b28364e78d1f8d3a14c9a12b6891478851", build_ca_33_464),
    ("CA_468_6_34_2.txt", 34, 468, "8dd1c5b964a2317622f3dd469b28455631a4fd50bec6123ed5a8aa0f786b8671", build_ca_34_468),
    ("CA_483_6_35_2.txt", 35, 483, "962f1859a91f71de06496211c5644a65c15ba2c3a136b4dc1a6144f18dde2598", build_ca_35_483),
    ("CA_498_6_37_2.txt", 37, 498, "bbe7e42fddc0e0fe86210c83c22bedc84ac4e3919552161b87a635ee5f5f3952", build_ca_37_498),
    ("CA_505_6_38_2.txt", 38, 505, "1ab838e08ef498e723a71c790e0f29efd835cc930fc964c7b6c5abd3b52649dc", build_ca_38_505),
    ("CA_509_6_39_2.txt", 39, 509, "23fb67edbbdf771f7ef2749a8871475b82ac85010ee480e8980e2081d1994222", build_ca_39_509),
    ("CA_522_6_40_2.txt", 40, 522, "0a563654123f673ff62e428fbb51e4d1dcdac12c2b798681dd456d5578f5dbe6", build_ca_40_522),
    ("CA_400_6_28_2.txt", 28, 400, "f2c8550366591903ec47b9f9068a0b079d5c7f4242cfa13f1df81ff2c45ee40a", build_ca_28_400),
    ("CA_490_6_36_2.txt", 36, 490, "c13718d2e3ee5e516852ad1b3d1719f8eee48709ca6116560da5d08f4d20a261", build_ca_36_490),
    ("CA_530_6_41_2.txt", 41, 530, "18184e8ce942fac6e00bb17e86e9557f74ab657506c608a7c9a1bcaaebeb961b", build_ca_41_530),
    ("CA_539_6_42_2.txt", 42, 539, "950cca0af97564a31c6124bbadf4a3a66f52058b4591811c555737537533f79c", build_ca_42_539),
    ("CA_548_6_43_2.txt", 43, 548, "763cbfd9839bcb341bb41b631f3f8fa55f2c043e9ed9486678d24dc7e82a6040", build_ca_43_548),
    ("CA_557_6_44_2.txt", 44, 557, "b2c13e11840b7f7c24b8c1517b94e0c4ba4e5f54f8c04eaf88f64339040c625a", build_ca_44_557),
    ("CA_560_6_45_2.txt", 45, 560, "c088f8fbafca2e1b4eaaf93cdb822fea448e1215e8354bc08a5f839db58c7b41", build_ca_45_560),
    ("CA_578_6_47_2.txt", 47, 578, "ef7b94c147c610db603bb384ed5f9139c75dbd2168e764700648e7c3dfbfa114", build_ca_47_578),
    ("CA_583_6_48_2.txt", 48, 583, "f1109c6f3fa7b53363b600b450e0a1a95a3c9b3bd41c8a05915513e49cb39046", build_ca_48_583),
    ("CA_589_6_49_2.txt", 49, 589, "d1276cf96629523ff8dbea2ade26f9095c7697d76ea19b76370fb95bdeeecd9e", build_ca_49_589),
]


def main():
    for name, k, N, expected_sha, builder in SPECS:
        rows = builder()
        assert len(rows) == N and all(len(r) == k for r in rows)
        data = ("\n".join(" ".join(str(x) for x in r) for r in rows) + "\n").encode("ascii")
        sha = hashlib.sha256(data).hexdigest()
        assert sha == expected_sha, f"SHA mismatch for {name}: {sha} != {expected_sha}"
        with open(name, "wb") as f:
            f.write(data)
        print(f"Wrote {name} ({N}x{k}, {len(data)} bytes) SHA-256={sha}")


if __name__ == "__main__":
    main()
```
