"""Expand the generator orbits in a JSON recipe and apply its sorted-row deletions."""
import hashlib
import json
import sys
from pathlib import Path

recipe = json.loads(Path(sys.argv[1]).read_text())
generators = [sorted(enumerate(g), key=lambda item: item[1][0]) for g in recipe["generators"]]
rows = set(map(bytes, recipe["starters"]))
pending = list(rows)
while pending:
    row = pending.pop()
    for generator in generators:
        image = bytes(symbols[row[i]] for i, (_, symbols) in generator)
        if image not in rows:
            pending.append(image)
            rows.add(image)
assert len(rows) == recipe["raw_orbit_n"]
deleted = set(recipe["deleted_sorted_indices"])
with Path(sys.argv[2]).open("wb") as output:
    for index, row in enumerate(sorted(rows)):
        if index not in deleted:
            output.write(b" ".join(str(symbol).encode() for symbol in row) + b"\n")
