"""Chateauneuf-Kreher doubling (Chateauneuf and Kreher 2002; Cohen, Colbourn and Ling 2008, Theorem 2):
from A = CA(N3; 3, h, v) and B = CA(N2; 2, h, v) the array with the rows (a, a) for the rows a of A and
(b, b + d) for the rows b of B and d = 1..v-1 (symbols mod v) is a CA(N3 + (v-1) N2; 3, 2h, v).

usage: ck_double.py A.txt B.txt v OUT.txt      (A may have more than h columns; its first h are used, h = columns of B
                                               or of A, whichever is smaller)
"""
import sys, gzip


def load(path):
    op = gzip.open if path.endswith('.gz') else open
    with op(path, 'rt') as f:
        return [[int(x) for x in line.split()] for line in f if line.strip()]


def double(A, B, v):
    h = min(len(A[0]), len(B[0]))
    rows = [a[:h] + a[:h] for a in A]
    for d in range(1, v):
        for b in B:
            rows.append(b[:h] + [(x + d) % v for x in b[:h]])
    return rows


if __name__ == '__main__':
    A, B, v, out = load(sys.argv[1]), load(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    R = double(A, B, v)
    with open(out, 'w') as f:
        for r in R:
            f.write(' '.join(map(str, r)) + '\n')
    print('CA(%d; 3, %d, %d) written to %s' % (len(R), len(R[0]), v, out))
