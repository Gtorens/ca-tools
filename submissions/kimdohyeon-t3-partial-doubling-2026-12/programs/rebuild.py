"""Rebuild the twelve submitted arrays from the ca-tools table arrays.

Usage (from the ca-tools repository root):
    python3 submissions/kimdohyeon-t3-partial-doubling-2026-12/programs/rebuild.py table/arrays OUTDIR
No random numbers are used; the output files are identical to the submitted ones.
"""
import sys
from pathlib import Path
from construct import read, write, partial, pca_product

CONFIGS = [  # (v, d = number of doubled columns, strength-3 base, strength-2 helper)
    (2, 125, "CA_37_3_140_2.txt", "CA_10_2_126_2.txt"),
    (6, 63, "CA_624_3_104_6.txt", "PCA(42x42)"),
    (6, 71, "CA_624_3_104_6.txt", "PCA(42x46)"),
    (6, 79, "CA_624_3_104_6.txt", "PCA(46x46)"),
    (10, 3, "CA_2659_3_133_10.txt", "CA_100_2_4_10.txt"),
    (12, 6, "CA_4391_3_183_12.txt.gz", "CA_144_2_7_12.txt"),
    (12, 12, "CA_4391_3_183_12.txt.gz", "CA_164_2_13_12.txt"),
    (12, 13, "CA_4391_3_183_12.txt.gz", "CA_165_2_14_12.txt"),
    (12, 14, "CA_4391_3_183_12.txt.gz", "CA_168_2_15_12.txt"),
    (12, 15, "CA_4391_3_183_12.txt.gz", "CA_186_2_16_12.txt"),
    (18, 6, "CA_6845_3_20_18.txt", "CA_324_2_7_18.txt"),
    (24, 8, "CA_15623_3_26_24.txt", "CA_576_2_9_24.txt"),
]

def main(src, out):
    src, out = Path(src), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    a, b = read(src / "CA_42_2_8_6.txt"), read(src / "CA_46_2_9_6.txt")
    pcas = {"PCA(42x42)": pca_product(a, a, 6, 8, 8),
            "PCA(42x46)": pca_product(a, b, 6, 8, 8),
            "PCA(46x46)": pca_product(b, b, 6, 8, 8)}
    for v, d, base_name, pair_name in CONFIGS:
        base = read(src / base_name)
        pair = pcas[pair_name] if pair_name in pcas else read(src / pair_name)
        pair = [r[:d + (d < len(base[0]))] for r in pair]
        rows = partial(base, pair, [], v, d)
        name = f"CA_{len(rows)}_3_{len(rows[0])}_{v}.txt"
        write(out / name, rows)
        print(name, flush=True)

if __name__ == "__main__":
    main(*sys.argv[1:3])
