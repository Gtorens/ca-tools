"""Rebuild the five 4-symbol strength-3 arrays from the ca-tools table arrays.

Usage (from the ca-tools repository root):
    python3 submissions/kimdohyeon-t3-v4-k110-2026-12/programs/rebuild.py table/arrays OUTDIR
Deterministic; the outputs are identical to the submitted files.
"""
import sys
from pathlib import Path
from construct import read, write
from algebra import triangle_replication

# (strength-2 helper, d = number of helper columns used); base is CA_152_3_38_4.txt in every case
CONFIGS = [("CA_24_2_12_4.txt", 12), ("CA_25_2_13_4.txt", 13), ("CA_26_2_15_4.txt", 15),
           ("CA_28_2_24_4.txt", 24), ("CA_29_2_27_4.txt", 27)]

def main(src, out):
    src, out = Path(src), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    base = read(src / "CA_152_3_38_4.txt")
    for helper, d in CONFIGS:
        pair = read(src / helper)
        rows = triangle_replication(base, pair, 4, d)
        name = f"CA_{len(rows)}_3_{len(rows[0])}_4.txt"
        write(out / name, rows)
        print(name)

if __name__ == "__main__":
    main(*sys.argv[1:3])
