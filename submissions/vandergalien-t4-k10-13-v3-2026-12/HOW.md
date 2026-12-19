# Strength-four ternary covering arrays at 11, 12 and 13 columns

Construction: Develop short ternary starter words under column permutations and, at 11 and 13 columns, global symbol maps. Take the union of the distinct rows in each orbit. The three arrays establish upper bounds of 156, 168 and 195 rows, respectively. The 11-column array supplies the 156-row bound at 10 columns by deletion.

Built from: nothing. The search enumerated ternary words and their orbits at each width. It selected whole orbits by weighted set cover, charging an orbit its row count and requiring coverage of every strength-four interaction. The starters and generators below are the complete reconstruction inputs.

### Starters and actions

| Columns | Starter words in column order | Distinct rows per starter |
|---:|---|---|
| 11 | `12221010000`, `22212112111`, `10110111000`, `11111111111` | 110, 22, 22, 2 |
| 12 | `221212110000`, followed by the three constant words | 165, 1, 1, 1 |
| 13 | `1101210110000`, `2202120220000`, `2210201101000`, `1210220010000`, `1012020122000` | 39, 39, 39, 39, 39 |

At 11 columns, label positions by the residues modulo 11. The generators translate by one and multiply by four. Multiplication by four simultaneously negates every ternary symbol. Its fifth power fixes the columns and acts by global negation. The constant starter gives the all-one and all-two rows.

At 12 columns, label positions by the projective line over GF(11), with infinity last. The maps x ↦ x + 1 and x ↦ −1/x generate PSL(2,11). Translation fixes infinity, and inversion interchanges zero and infinity. Acting on columns alone gives 165 rows from the balanced starter. Adjoin the three constant rows. An equivalent affine recipe fixes infinity, acts on finite positions by x ↦ 4ʲx + b (0 ≤ j < 5, b modulo 11), and shifts all symbols by c modulo 3. It gives the same 165 rows from the balanced starter and the three constants from the all-zero starter.

At 13 columns, the column generators are x ↦ x + 1 and x ↦ 3x modulo 13. An independent generator adds one to every symbol modulo three. Each starter develops into 39 distinct rows. The array has no constant row in this labeling.

Program: Save the block as `regenerate.py`. In a fresh directory run the three commands below with Python 3 (tested on 3.15.2). Each writes sorted ASCII rows with one space between symbols and a final LF.

```sh
python3 regenerate.py 11 > CA_156_4_11_3.txt
python3 regenerate.py 12 > CA_168_4_12_3.txt
python3 regenerate.py 13 > CA_195_4_13_3.txt
```

```python
import argparse
import sys


def permute(word, indices):
    return tuple(word[i] for i in indices)


def orbit(starter, generators):
    word = tuple(map(int, starter))
    seen = {word}
    pending = [word]
    while pending:
        row = pending.pop()
        for generate in generators:
            image = generate(row)
            if image not in seen:
                seen.add(image)
                pending.append(image)
    return seen


parser = argparse.ArgumentParser()
parser.add_argument("width", type=int, choices=(11, 12, 13))
k = parser.parse_args().width
if k == 11:
    starters = [("12221010000", 110), ("22212112111", 22),
                ("10110111000", 22), ("11111111111", 2)]
    multiplier = [(4 * i) % 11 for i in range(11)]
    generators = [lambda w: w[1:] + w[:1],
                  lambda w: tuple((-w[i]) % 3 for i in multiplier)]
elif k == 12:
    starters = [("221212110000", 165)] + [(s * 12, 1) for s in "012"]
    translation = [(i + 1) % 11 for i in range(11)] + [11]
    # For nonzero i in GF(11), i^9 is the multiplicative inverse of i.
    inversion = [11] + [(-pow(i, 9, 11)) % 11 for i in range(1, 11)] + [0]
    generators = [lambda w: permute(w, translation),
                  lambda w: permute(w, inversion)]
else:
    starters = [(s, 39) for s in ("1101210110000", "2202120220000",
                                   "2210201101000", "1210220010000",
                                   "1012020122000")]
    multiplier = [(3 * i) % 13 for i in range(13)]
    generators = [lambda w: w[1:] + w[:1],
                  lambda w: permute(w, multiplier),
                  lambda w: tuple((s + 1) % 3 for s in w)]

rows = set()
for starter, size in starters:
    developed = orbit(starter, generators)
    assert len(developed) == size and rows.isdisjoint(developed)
    rows.update(developed)
for row in sorted(rows):
    sys.stdout.buffer.write((" ".join(map(str, row)) + "\n").encode("ascii"))
```

### Verification

Each four-column subset contains all 81 ordered ternary words. In each file every row is the sole witness to at least one interaction. The minimum possible size at each width remains open.

| File | Four-column subsets | Interactions checked | SHA-256 |
|---|---:|---:|---|
| `CA_156_4_11_3.txt` | 330 | 26,730 | `25eff2f8f2900c553940ecc495848ebe361687c147fdf30b3b6e90362c6d0681` |
| `CA_168_4_12_3.txt` | 495 | 40,095 | `02711ba6683275cd99559addc07b1bf015b3a7702bcc18903c365ec1d4c17634` |
| `CA_195_4_13_3.txt` | 715 | 57,915 | `1e0dc9f35b17fa7a70833d562663a92cbcc034b7b8d89882154c11b4a345f5da` |

### Method and prior bounds

The `builds_on` field credits Meagher and Stevens for group development. Smolen’s binary affine-orbit and signed-orbit searches in ca-tools are computational precedents for selecting whole row orbits by set cover. The PSL(2,11) action above specifies which projective orbit gives the twelve-column array. [Meagher and Stevens (2005)](https://doi.org/10.1002/jcd.20035) · [Smolen’s affine orbits](https://github.com/chrispbsmolen/ca-tools/tree/d89d7bcc46729e1b04be2a377ab5494c38dca798/submissions/smolen-2026-12-t6-orbit-cover) · [Smolen’s signed orbits](https://github.com/chrispbsmolen/ca-tools/tree/d89d7bcc46729e1b04be2a377ab5494c38dca798/submissions/smolen-2026-12-t5-signed-orbit)

Prior reported sizes: The November 2024 Colbourn snapshot in ca-tools lists 159 at both ten and eleven columns as “CPHF 3-stage (TJ-IM)” (Torres-Jiménez and Izquierdo-Márquez), and credits Torres-Jiménez for 189 at twelve and 212 at thirteen. These are cited entries without attached arrays. The three steps reduce those sizes by 3, 21 and 17 rows. Colbourn’s live ASU table required a login on 2026-12-05, and Torres-Jiménez’s CINVESTAV hostname did not resolve. [Table at the checked revision](https://github.com/chrispbsmolen/ca-tools/blob/d89d7bcc46729e1b04be2a377ab5494c38dca798/table/ca_table.csv) · [Grömping’s Colbourn mirror](https://www.data2intelligence.de/ColbournTables/t4v3.html) · [Sherwood, Martirosyan and Colbourn on permutation vectors](https://doi.org/10.1002/jcd.20067) · [Torres-Jiménez and Izquierdo-Márquez on CPHFs](https://doi.org/10.1155/2018/1860673) · [Izquierdo-Márquez et al. on three-stage construction](https://doi.org/10.1016/j.ins.2018.05.047)

AI tools used: yes

Credit: Craig Vander Galien

License: The submitted arrays are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
