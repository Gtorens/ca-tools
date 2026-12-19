# A 1,088-run covering array of strength 8 on 16 binary columns

Construction: Union of 34 cosets of the five-dimensional binary code of
affine functions evaluated on all 16 points of F2^4. A greedy coverage search
followed by local search produced the displayed coset representatives.

Built from: nothing. No previous covering array is used. The underlying
linear code is the classical first-order binary Reed–Muller code RM(1,4).

Program: Python 3.10 or later; the following exactly regenerates the data.
Columns are ordered as points 0 through 15, using their binary labels.

    seed = [44712,51944,41504,26240,55904,13312,64136,24584,64584,53832,
            34016,41096,5320,34880,16576,38400,21152,32296,47840,56512,
            46792,3808,49152,43104,8712,50688,61952,37928,52256,20032,
            7400,6656,59552,14440]
    affine = [sum((((a&i).bit_count()%2)^b)<<i for i in range(16))
              for a in range(16) for b in range(2)]
    rows = sorted({x ^ z for x in seed for z in affine})
    assert len(rows) == 1088
    for row in rows:
        print(" ".join(str((row >> i) & 1) for i in range(16)))

AI tools used: yes

Every choice of eight columns contains all 256 binary patterns, as confirmed
by a direct exhaustive verifier. This is a new upper bound, not an optimality claim.
