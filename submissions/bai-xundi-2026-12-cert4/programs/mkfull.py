"""mkfull2.py - blocks for Power CZ (t = 6, v = 2) from a covering array CA(N; 6, k, 2) of the table.

usage: python3 mkfull2.py CA_FILE w OUTDIR
Uses the first w columns of the array (w <= k).  Every row is exchanged with the first row r that has its
complement in the array, symbol by symbol (x -> x XOR r), so that r becomes the all-0 row and its complement the
all-1 row; when no row has its complement in the array, r is row 0.  The result is still a CA(N; 6, w, 2).
Writes F1_w.txt (the rows that are not all 0: weights 1..6), F0_w.txt (the complement of F1_w.txt: weights 0..5)
and, when r has its complement in the array, S15_w.txt (the rows that are neither all 0 nor all 1: weights 1..5).
"""
import sys, os
f, w, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
rows = [list(map(int, l.split())) for l in open(f) if l.strip()]
assert all(len(r) >= w for r in rows)
rows = [r[:w] for r in rows]
S = {tuple(r) for r in rows}
pair = next((i for i, r in enumerate(rows) if tuple(1 - x for x in r) in S), None)
p = rows[pair if pair is not None else 0]
x = [[a ^ b for a, b in zip(r, p)] for r in rows]


def write(name, rs):
    open(os.path.join(out, name), 'w').write(''.join(' '.join(map(str, r)) + '\n' for r in rs))


f1 = [r for r in x if any(r)]
write('F1_%d.txt' % w, f1)
write('F0_%d.txt' % w, [[1 - a for a in r] for r in f1])
msg = 'F %d (row %d)' % (len(f1), pair if pair is not None else 0)
if pair is not None:
    s15 = [r for r in x if any(r) and not all(r)]
    write('S15_%d.txt' % w, s15)
    msg += ' S15 %d' % len(s15)
print(w, msg)
