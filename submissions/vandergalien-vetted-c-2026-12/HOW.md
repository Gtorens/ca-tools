# Covering array constructions

AI tools used: yes

Construction: The per-array entries below describe the original construction and row reductions.

Built from: The entries name each starting array and its contributors.

Program: From this submission directory, run these commands with Python 3, NumPy, and a C++ compiler. The row edit recipes replay the final changes deterministically.

```sh
set -eu
repo=$(git rev-parse --show-toplevel)
out=$(mktemp -d)
gunzip -c "$repo/table/arrays/CA_8176_3_258_16.txt.gz" > "$out/CA_8176_3_258_16.txt"
c++ -O2 format.cpp -o format
python3 family_replay.py R3_531197_4_28_22.json "$repo" "$out/CA_531197_4_28_22.txt"
python3 family_replay.py R3_1048532_5_12_15.json "$repo" "$out/CA_1048532_5_12_15.txt"
python3 family_replay.py R3_320768_5_21_10.json "$repo" "$out/CA_320768_5_21_10.txt"
```



## CA_531197_4_28_22.txt

K. A. Bush; R. C. Bose (field orthogonal array). Parent Bush_27_4. balanced symbol fusion with exact row deletion. Parent floor algebraic/product. Parent row difference n/a.

## CA_1048532_5_12_15.txt

K. A. Bush; R. C. Bose (field orthogonal array). Parent Bush_16_5. balanced symbol fusion with exact row deletion. Parent floor algebraic/product. Parent row difference n/a.

## CA_320768_5_21_10.txt

Bai XunDi, two-block covering arrays from genus-two curves, supplement C. Parent supplement_C/genus2/certificates/cert_g2_t5_q11_n23.json. two-block fusion with row deletion certified on singular column sets. Parent floor algebraic/product. Parent row difference n/a.

The column projections follow the precedent indexed as proj-c2008. The 8,171-row witness starts from the 8,176-row table array supplied by T. N. Sitjar. Its parent construction is due to Colbourn, Ingalls, Jedwab, Saaltink, Smith and Stevens. The genus-two ingredient for the 320,768-row witness is in [Bai’s supplement C](https://doi.org/10.5281/zenodo.24055371).
