# recipe_k16.py - rebuilds CA(84;5,16,2) deterministically.
# Columns: the elements of GF(16), modulus x^4+x+1, column index = the element's integer value (bit i = coefficient of x^i).
# Group G (|G| = 96): the 16 translations x -> x+a, multiplication by w^5 (w = x, w^5 of order 3), and the global
# complement (every entry flipped). G acts on words by permuting columns and, for the complement, flipping all bits.
# The universe is every G-orbit of 16-bit words (784 orbits, all kept). CP-SAT (OR-Tools) with ONE worker and random seed 1
# minimises the number of rows of a union of orbits that covers every pattern on one representative of each G-class of
# 5-sets; the optimum is 84 (proved: lower bound 84). Rows are written sorted by the word's integer value, entry in column c
# = bit c of the word.  usage: python3 recipe_k16.py OUT
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sgcover import sgcover
def mul(a, b):
    r = 0
    for i in range(4):
        if (b >> i) & 1: r ^= a << i
    for d in (7, 6, 5, 4):
        if (r >> d) & 1: r ^= 0b10011 << (d - 4)
    return r
w5 = 1
for _ in range(5): w5 = mul(w5, 2)
gens = [(tuple(x ^ a for x in range(16)), 0) for a in (1, 2, 4, 8)]
gens.append((tuple(mul(w5, x) for x in range(16)), 0))
gens.append((tuple(range(16)), 0xFFFF))
st, n, lb, rows = sgcover(16, 5, gens, 96, 3600, workers=1, seed=1, hint=None, out=sys.argv[1], log=lambda s: print(s, flush=True))
print("status", st, "N", n, "lower bound", lb)
assert st == "OPTIMAL" and n == 84 and lb == 84
