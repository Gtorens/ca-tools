# recipe_k18_sat.py (2026-12-01): CA(255;6,18,2) by deterministic SAT (CaDiCaL) on the orbit shape shape_k18.txt
# under G = Z17 x <9> on columns 0..16 with column 17 fixed (the group of smolen-2026-11-t6-259at18), NO constant rows.
# The shape came from a CP-SAT set cover (src/ctl_gc259b.py, 2 workers, not deterministic). usage: recipe_k18_sat.py shape out
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from geager import solve
P = 17; k = 18
def aff(a, b): return tuple(((a * x + b) % P) if x < P else x for x in range(k))
shape = []
for line in open(sys.argv[1]):
    if line.startswith('#') or not line.strip(): continue
    n, H, w = [s.strip() for s in line.split('|')]
    shape.append((int(n), sorted(tuple(int(v) for v in h.split(',')) for h in H.split(';'))))
assert all(n > 1 for n, H in shape)
words = sorted([H for n, H in shape], key=lambda H: (len(H), H))
st, rows = solve(k, 6, [aff(1, 1), aff(9, 0)], words, 5000000, out=sys.argv[2], const_keep=[])
print("STATUS", st, len(rows) if rows else None)
