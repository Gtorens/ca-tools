"""Exact seven-way verification, using only the Python standard library.

Split each ordered seven-column choice into its first three and last four
columns. For every local bit pattern, encode the matching row indices as a
Python integer. Two partial assignments have a joint witness exactly when
their row sets intersect. No symmetry or construction assumptions are used.
"""
import argparse
import itertools
import math
from pathlib import Path


def read_columns(path):
    rows = [line.split() for line in path.read_text().splitlines() if line.strip()]
    if not rows or any(len(row) != 32 for row in rows):
        raise ValueError("Expected a nonempty array with 32 columns")
    if any(x not in ("0", "1") for row in rows for x in row):
        raise ValueError("Every entry must be 0 or 1")
    full = (1 << len(rows)) - 1
    columns = []
    for j in range(32):
        ones = sum(1 << i for i, row in enumerate(rows) if row[j] == "1")
        columns.append((full ^ ones, ones))
    return len(rows), full, columns


def pattern_masks(indices, columns, full):
    masks = [full]
    for j in indices:
        masks = [mask & value for mask in masks for value in columns[j]]
    return masks


def verify(path):
    n, full, columns = read_columns(path)
    # Each right side is visited once per valid left side. Bucket by first
    # column, so the right and left tuples always form one sorted seven-set.
    right_by_first = [[] for _ in columns]
    for right in itertools.combinations(range(3, 32), 4):
        right_by_first[right[0]].append((right, pattern_masks(right, columns, full)))
    checked = 0
    for left in itertools.combinations(range(28), 3):
        left_masks = pattern_masks(left, columns, full)
        for bucket in right_by_first[left[-1]+1:]:
            for right, right_masks in bucket:
                for u in left_masks:
                    for v in right_masks:
                        if not u & v:
                            raise ValueError(f"Missing pattern on columns {left + right}")
                checked += 1
    if checked != math.comb(32, 7):
        raise RuntimeError(f"Verifier checked an unexpected number of column sets: {checked}")
    print(f"PASS: {n} rows, {checked} seven-column sets, {128 * checked} patterns, 0 gaps")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("array", type=Path)
    verify(parser.parse_args().array)
