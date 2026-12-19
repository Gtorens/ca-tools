# recipe_k16_sat.py (2026-12-01): rebuilds a CA(179;6,16,2) by exact SAT (CaDiCaL via python-sat, deterministic,
# no random numbers) on a fixed orbit shape: G = T x <w^3> on GF(16) (|G| 80), the all-0 or all-1 row, and 8 word orbits
# whose stabilizers are the subgroups listed in shape_S5.txt (data) (taken from the CP-SAT find k16_S5.txt: stabilizer orders
# 8,1,8,5,5,5,8,4 -> orbits 10,80,10,16,16,16,10,20). usage: recipe_k16_sat.py shape_S5.txt out
import sys, os, pickle; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from geager import solve, closure
def mat(cols):
    def ap(x):
        y = 0
        for i in range(4):
            if (x >> i) & 1: y ^= cols[i]
        return y
    return tuple(ap(x) for x in range(16))
T = [tuple(x ^ v for x in range(16)) for v in (1, 2, 4, 8)]
G = T + [mat([8, 3, 6, 12])]
shape = []
for line in open(sys.argv[1]):
    if line.startswith('#') or not line.strip(): continue
    n, H, w = [s.strip() for s in line.split('|')]
    shape.append((int(n), [tuple(int(v) for v in h.split(',')) for h in H.split(';')], tuple(int(c) for c in w)))
const = [w for (n, H, w) in shape if n == 1]; assert len(const) == 1
keep = [0] if const[0][0] == 0 else [1]
words = [sorted(H) for (n, H, w) in shape if n > 1]
words.sort(key=lambda H: (len(H), H))
st, rows = solve(16, 6, G, words, 5000000, out=sys.argv[2], const_keep=keep)
print("STATUS", st, len(rows) if rows else None)
