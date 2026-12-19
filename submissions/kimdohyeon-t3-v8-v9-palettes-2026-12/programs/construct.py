"""Construct partial Roux arrays and basic published constructions."""
import argparse
import gzip
from itertools import combinations, product
from pathlib import Path


def read(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt") as stream:
        return [tuple(map(int, line.split())) for line in stream if line.strip()]


def write(path, rows):
    with path.open("w") as stream:
        stream.writelines(" ".join(map(str, row)) + "\n" for row in rows)


def witness(rows, strength, alphabet):
    if not rows:
        raise ValueError("empty array")
    width = len(rows[0])
    if width < strength or any(len(row) != width or not all(0 <= a < alphabet for a in row)
                               for row in rows):
        raise ValueError("array dimensions or alphabet are invalid")
    return width


def project(rows, cols):
    return [tuple(row[col] for col in cols) for row in rows]


def fuse(rows, alphabet, output):
    """Surjective symbol map, followed by exact duplicate removal."""
    if not 2 <= output <= alphabet:
        raise ValueError("invalid output alphabet")
    witness(rows, 1, alphabet)
    return deduplicate(tuple(min(x, output - 1) for x in row) for row in rows)


def derive(rows, t, v, col):
    """Restrict to a smallest symbol class and delete its fixed column."""
    witness(rows, t, v)
    if t < 2:
        raise ValueError("strength must exceed one")
    groups = [[row for row in rows if row[col] == symbol] for symbol in range(v)]
    return [row[:col] + row[col+1:] for row in min(groups, key=len)]


def deduplicate(rows):
    return list(dict.fromkeys(rows))


def cartesian_alphabet(left, right, v2):
    if len(left[0]) != len(right[0]):
        raise ValueError("alphabet product requires equal widths")
    return [tuple(a*v2+b for a,b in zip(x,y)) for x,y in product(left,right)]


def ksk126():
    """Choose 126 five-subsets containing a common point in a 10-set."""
    cols = [set(subset) | {0} for subset in combinations(range(1, 10), 4)]
    return [tuple(int(i in col) for col in cols) for i in range(10)]


def base_field(q):
    """Return GF(q) operations for the prime and small prime-power orders used here."""
    fields = {4:(2,(1,1,1)), 8:(2,(1,1,0,1)), 9:(3,(1,0,1)),
              16:(2,(1,1,0,0,1)), 25:(5,(2,0,1))}
    if q not in fields:
        if q < 2 or any(q % p == 0 for p in range(2, int(q**0.5)+1)):
            raise ValueError(f"unsupported field order {q}")
        return lambda a,b:(a+b)%q, lambda a,b:(a*b)%q
    p, f = fields[q]
    degree = len(f)-1

    def digits(a):
        return [(a // p**i) % p for i in range(degree)]

    def add(a,b):
        return sum(((x+y)%p)*p**i for i,(x,y) in enumerate(zip(digits(a),digits(b))))

    def mul(a,b):
        coeffs = [0]*(2*degree-1)
        for i,x in enumerate(digits(a)):
            for j,y in enumerate(digits(b)):
                coeffs[i+j] += x*y
        for i in range(len(coeffs)-1,degree-1,-1):
            for j,z in enumerate(f[:-1]):
                coeffs[i-degree+j] -= coeffs[i]*z
        return sum((coeffs[i]%p)*p**i for i in range(degree))
    return add,mul


def bush(t,k,q):
    """Extended Reed-Solomon OA: evaluations and leading coefficient."""
    if not 2 <= t <= k <= q+1:
        raise ValueError("Bush evaluation requires 2 <= t <= k <= q+1")
    add,mul = base_field(q)
    rows = []
    for coeff in product(range(q),repeat=t):
        row = []
        for x in range(min(k,q)):
            y = 0
            for a in reversed(coeff):
                y = add(mul(x,y),a)
            row.append(y)
        if k == q+1:
            row.append(coeff[-1])
        rows.append(tuple(row))
    return rows


def pca_product(a, b, q, left_a, left_b):
    """Colbourn et al. (2006), Theorem 3.2, for standardized PCAs."""
    ka, kb = witness(a, 2, q), witness(b, 2, q)
    if not (1 <= left_a <= ka and 1 <= left_b <= kb):
        raise ValueError("invalid PCA widths")
    for arr, left, width in ((a,left_a,ka),(b,left_b,kb)):
        if arr[:q] != [(u,)*left+(0,)*(width-left) for u in range(q)]:
            raise ValueError("normalize the leading PCA rows first")
    coords = [(i,j) for i in range(ka) for j in range(kb) if i<left_a or j<left_b]
    return ([tuple(u if i<left_a and j<left_b else 0 for i,j in coords) for u in range(q)] +
            [tuple(row[i] for i,j in coords) for row in a[q:]] +
            [tuple(row[j] for i,j in coords) for row in b[q:]])

def partial(a,b,c,q,d,h=2):
    """Duplicate d of m columns into h copies, using pairwise differences."""
    m = witness(a,3,q)
    if not 1 <= d <= m or h < 2:
        raise ValueError("invalid partial replication parameters")
    need = d + (d < m)
    if witness(b,1,q) < need:
        raise ValueError("second ingredient is too narrow")
    if h == 2:
        shifts = [(0,x) for x in range(1,q)]
        add = lambda x,y:(x+y)%q
    else:
        if witness(c,3,q) < h:
            raise ValueError("third ingredient is too narrow")
        add,mul = base_field(q)
        dim = 1
        while q**dim < h:
            dim += 1
        shifts = [tuple(mul(z,i//q**j%q) for i in range(h))
                  for j in range(dim) for z in range(1,q)]
    rows = [row + row[:d]*(h-1) for row in a]
    for s in shifts:
        for row in b:
            tail = (add(row[d],s[0]),)*(m-d) if d < m else ()
            rows.append(tuple(add(x,s[0]) for x in row[:d]) + tail +
                        tuple(add(x,z) for z in s[1:] for x in row[:d]))
    for row in c:
        rows.append((row[0],)*m + tuple(x for x in row[1:h] for _ in range(d)))
    return deduplicate(rows)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("a",type=Path)
    parser.add_argument("b",type=Path)
    parser.add_argument("q",type=int)
    parser.add_argument("duplicates",type=int)
    parser.add_argument("out",type=Path)
    parser.add_argument("--copies",type=int,default=2)
    parser.add_argument("--c",type=Path)
    args=parser.parse_args()
    rows = partial(read(args.a),read(args.b),read(args.c) if args.c else [],
                   args.q,args.duplicates,args.copies)
    write(args.out,rows)
    print(f"N={len(rows)} k={len(rows[0])} v={args.q}")


if __name__ == "__main__":
    main()
