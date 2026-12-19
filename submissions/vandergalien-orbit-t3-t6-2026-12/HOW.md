# Four covering arrays at strengths three through six

Construction: Select whole orbits of starter words by weighted set cover. Each orbit costs its number of distinct rows. Each interaction on a set of t columns must appear in at least one selected orbit. The starters and generators below (and, for 381 rows, the parent array `table/arrays/CA_127_4_8_3.txt`) suffice to recover all four files.

Built from: The 252-, 424- and 1,215-row constructions start from words over their respective alphabets. The 381-row array was found by the same orbit set cover under AGL(1,8) fixing column nine times S_3 on symbols (three orbits of 3, 42 and 336 rows), and equals byte-for-byte the three global symbol translates of Craig Vander Galien’s CC BY 4.0 array `table/arrays/CA_127_4_8_3.txt` with the translate index s in {0,1,2} appended in column nine. For interactions using column nine, each prescribed shift leaves a four-column requirement on the 127-row parent; for interactions on the first eight columns alone, exhaustive verification establishes five-way coverage of the translated union. No other table array, Torres-Jiménez array, or withdrawn array was used as a start or ingredient. Matt Van Horn previously reached 381 rows at eight columns (PR #117); this submission widens the 381-row size to nine columns. [Vander Galien’s parent, PR #166](https://github.com/chrispbsmolen/ca-tools/pull/166) · [Van Horn’s eight-column result, PR #117](https://github.com/chrispbsmolen/ca-tools/pull/117)

| Rows | Column and symbol actions |
|---:|---|
| 252 | The alternating group on four vertices permutes the six edges of a tetrahedron. An independent symbol generator cycles (0 1 2) and (3 4 5) simultaneously. |
| 424 | The affine semilinear group on GF(8) permutes the first eight columns and fixes column nine. Symbols stay fixed. |
| 381 | Three translates of `table/arrays/CA_127_4_8_3.txt` with the translate index as column nine (equivalently three orbits of sizes 3, 42 and 336 under AGL(1,8) fixing column nine and global S_3 symbol permutations). |
| 1,215 | The affine group on GF(9) permutes the nine columns. Global permutations of the three symbols act independently. Six orbits contribute 3, 24, 108, 216, 432 and 432 rows. |

Program: Save the Python block as `regenerate.py` and run these commands from the ca-tools repository root. The only input file is the 127-row parent for the strength-five command. Python 3.15.2 was used to check the recipe.

```sh
python3 regenerate.py 252 > CA_252_3_6_6.txt
python3 regenerate.py 424 > CA_424_4_9_4.txt
python3 regenerate.py 381 > CA_381_5_9_3.txt
python3 regenerate.py 1215 > CA_1215_6_9_3.txt
```

```python
import argparse
import sys
from pathlib import Path


# In each permutation string, digit i's position is the source and its
# value is the destination. Symbol permutations use the same convention.
def develop(starters, columns, symbols):
    rows = set()
    pending = list(starters.split())
    while pending:
        row = pending.pop()
        if row in rows:
            continue
        rows.add(row)
        for destinations in columns.split():
            image = list(row)
            for source, destination in enumerate(destinations):
                image[int(destination)] = row[source]
            pending.append("".join(image))
        for mapping in symbols.split():
            pending.append("".join(mapping[int(value)] for value in row))
    return rows


parser = argparse.ArgumentParser()
parser.add_argument("rows", type=int, choices=(252, 424, 381, 1215))
n = parser.parse_args().rows
if n == 252:
    rows = develop(
        "333333 005500 014410 023320 034430 043340 111000 333000 "
        "342510 351420 435120 440400 453210 544533 155330 552100 554300",
        "304152 043215", "120453")
elif n == 424:
    rows = develop(
        "000000001 111111111 222222221 333333331 121130003 122321100 "
        "232210002 232323103 313320000 332311102 223311001",
        "103254768 230167458 456701238 024631758 014567238", "")
elif n == 381:
    parent = Path("table/arrays/CA_127_4_8_3.txt")
    rows = set()
    for line in parent.read_text().splitlines():
        word = list(map(int, line.split()))
        for shift in range(3):
            shifted = "".join(str((x + shift) % 3) for x in word)
            rows.add(shifted + str(shift))
else:
    rows = develop(
        "000000000 222111000 011110000 120210000 121100000 212010100",
        "120453786 345678012 036714582", "120 021")

assert len(rows) == n
for row in sorted(rows):
    sys.stdout.buffer.write((" ".join(row) + "\n").encode("ascii"))
```

Search provenance: For each group, all words of length k over v symbols were partitioned into orbits and solved as weighted set cover with OR-Tools CP-SAT (`seed=1`, `num_search_workers=2`, 8-second cap). The 381-row (`AGL(1,8)+1 × S_3`, 73 orbits, 99 interaction classes) and 1,215-row (`AGL(1,9) × S_3`, 61 orbits, 153 classes) solutions were proved optimal within their respective orbit families; the 252-row (`A_4` edge action × `C_3`, 1,428 orbits, 140 classes) and 424-row (`A\Gamma L(1,8)+1`, 1,984 orbits, 228 classes) solutions were best feasible within the time limit. General minimum array sizes at all four parameter sets remain open.

### Verification

Exhaustive verification confirms zero missing interactions and 100% row essentiality (deleting any single row breaks coverage) in all four files.

| File | t-column subsets | Interactions checked | Essential rows | SHA-256 |
|---|---:|---:|---:|---|
| `CA_252_3_6_6.txt` | 20 | 4,320 | 252 / 252 | `4be4b8c431ea58f34ae51fdd4842d3a41b7c85435b3355d0654ee06c6c8f9c48` |
| `CA_424_4_9_4.txt` | 126 | 32,256 | 424 / 424 | `9b4e137b06523e24eb07bdd0a3738ac37981e9aed8347a0b118607bf2ae383c3` |
| `CA_381_5_9_3.txt` | 126 | 30,618 | 381 / 381 | `d3d9df6e4810ca401819c1f6bad8f1e521da9c7375b88da83a8cb387958809ac` |
| `CA_1215_6_9_3.txt` | 84 | 61,236 | 1,215 / 1,215 | `fc06900dae167118a395e43ced4aba9a9556e91524bd3ba1652e2dd26f94ed3f` |

### Method and prior bounds

Group development follows Meagher and Stevens (`group-ms2005`). Smolen’s December 2026 set-cover searches over affine and signed affine column orbits (including fixed extra columns) are computational precedents. [Meagher and Stevens](https://doi.org/10.1002/jcd.20035) · [Smolen’s t=6 affine orbits](https://github.com/chrispbsmolen/ca-tools/tree/19d613cb28ef6e25675c24bcb106fb6c1c7ef6e4/submissions/smolen-2026-12-t6-orbit-cover) · [Smolen’s t=5 signed orbits](https://github.com/chrispbsmolen/ca-tools/tree/19d613cb28ef6e25675c24bcb106fb6c1c7ef6e4/submissions/smolen-2026-12-t5-signed-orbit) · [Smolen’s t=7 signed orbits](https://github.com/chrispbsmolen/ca-tools/tree/19d613cb28ef6e25675c24bcb106fb6c1c7ef6e4/submissions/smolen-2026-12-t7-signed-orbit)

Prior reported sizes: At strength three and six columns, Colbourn, Kéri, Rivas Soriano and Schlage-Puchta gave 258 rows by cross-summing. At strength four and nine columns, Colbourn’s table lists 448 rows derived from strength five (no explicit array below 576 rows is currently on file). At strength five, Avila-George, Torres-Jiménez and Hernández reported 405 rows at nine and ten columns (verified in the table by Smolen’s frozen-core extension at ten columns), and Matt Van Horn gave 381 rows at eight columns (PR #117); the submitted 381-row array reaches nine columns while 405 remains the bound at ten. At strength six and nine columns, Colbourn and Lanus (2018), building on Sherwood, Martirosyan and Colbourn (2006), gave 1,377 rows via a 4-restricted Sherwood covering perfect hash family, verified in the table by Smolen’s certificate `table/certificates/CPHF_2_9_3_6.txt`. Expanding that certificate gives 1,377 distinct rows on nine columns (dropping column seven or nine leaves 1,215 distinct rows, but only on eight columns); the submitted array attains 1,215 rows on all nine columns. Colbourn’s live ASU table required a login and Torres-Jiménez’s CINVESTAV hostname did not resolve on 2026-12-05. [Cross-sum](https://doi.org/10.1016/j.dam.2010.03.008) · [Colbourn table mirror](https://www.data2intelligence.de/ColbournTables/t4v4.html) · [Ternary covering arrays](https://doi.org/10.1155/2012/897027) · [Sherwood, Martirosyan and Colbourn](https://doi.org/10.1002/jcd.20067) · [Colbourn and Lanus](https://doi.org/10.26493/2590-9770.1220.3a1) · [1,377-row certificate](https://github.com/chrispbsmolen/ca-tools/blob/19d613cb28ef6e25675c24bcb106fb6c1c7ef6e4/table/certificates/CPHF_2_9_3_6.txt)

AI tools used: yes

Credit: Craig Vander Galien

License: The submitted arrays are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
