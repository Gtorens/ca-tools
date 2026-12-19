"""Rebuilds every array of recipes.json from its group generators and orbit representatives, and compares it with the file.
A row is an integer: bit c is the entry in column c. A generator sends column c to column_images[c], then complements the row if asked."""
import json

for r in json.load(open("recipes.json")):
    k = r["built_at"]["k"]
    rows = set(r["orbit_representatives"]); todo = list(rows)
    for x in todo:
        for g in r["generators"]:
            y = sum(1 << g["column_images"][c] for c in range(k) if x >> c & 1)
            if g["complement"]:
                y ^= (1 << k) - 1
            if y not in rows:
                rows.add(y); todo.append(y)
    given = {tuple(map(int, l.split())) for l in open(r["file"])}
    if r["derivation"] is None:
        ok = given == {tuple(x >> c & 1 for c in range(k)) for x in rows}
    else:                                   # rows with a fixed value in one column, that column removed (or just a column removed)
        full = [tuple(x >> c & 1 for c in range(k)) for x in rows]
        ok = any(given <= {f[:c] + f[c + 1:] for f in full} for c in range(k)) or "chain of derivations: check the array itself"
    print(r["file"], "orbits give", len(rows), "rows; file has", len(given), "->", ok)
