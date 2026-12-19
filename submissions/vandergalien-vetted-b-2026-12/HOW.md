# Covering array constructions

AI tools used: yes

Construction: The per-array entries below describe the original construction and row reductions.

Built from: The entries name each starting array and its contributors.

Program: From this submission directory, run these commands with Python 3, NumPy, and a C++ compiler. The row edit recipes replay the final changes deterministically.

```sh
set -eu
repo=$(git rev-parse --show-toplevel)
out=$(mktemp -d)
c++ -O2 format.cpp -o format
gunzip -c "$repo/table/arrays/CA_23805_3_48_23.txt.gz" > "$out/CA_23805_3_48_23.txt"
python3 replay_rows.py edits/CA_1004_2_43_23.json.gz "$out/CA_23805_3_48_23.txt" "$out/CA_1004_2_43_23.txt"
python3 replay_rows.py edits/CA_139_2_512_7.json.gz "$repo/table/arrays/CA_94_2_64_7.txt" "$out/CA_139_2_512_7.txt"
curl -fsSL https://zenodo.org/records/24271941/files/arrays_t4.zip -o "$out/input.zip"
unzip -p "$out/input.zip" CA_279839_4_24_22.txt > "$out/CA_279839_4_24_22_6b2c5c3535de.txt"
python3 replay_rows.py edits/CA_279221_4_9_22.json.gz "$out/CA_279839_4_24_22_6b2c5c3535de.txt" "$out/CA_279221_4_9_22.txt"
curl -fsSL https://zenodo.org/records/24271941/files/arrays_t4.zip -o "$out/input.zip"
unzip -p "$out/input.zip" CA_279839_4_24_22.txt > "$out/CA_279839_4_24_22_6b2c5c3535de.txt"
python3 replay_rows.py edits/CA_279614_4_10_22.json.gz "$out/CA_279839_4_24_22_6b2c5c3535de.txt" "$out/CA_279614_4_10_22.txt"
curl -fsSL https://zenodo.org/records/24271941/files/arrays_t4.zip -o "$out/input.zip"
unzip -p "$out/input.zip" CA_130319_4_20_18.txt > "$out/CA_130319_4_20_18_b616809a11be.txt"
curl -fsSL https://zenodo.org/records/24271941/files/arrays_t4.zip -o "$out/input.zip"
unzip -p "$out/input.zip" CA_279839_4_24_22.txt > "$out/CA_279839_4_24_22_6b2c5c3535de.txt"
curl -fsSL https://zenodo.org/records/24271941/files/arrays_t4.zip -o "$out/input.zip"
unzip -p "$out/input.zip" CA_390623_4_26_24.txt > "$out/CA_390623_4_26_24_7f149488354f.txt"
curl -fsSL https://zenodo.org/records/24271941/files/arrays_t4.zip -o "$out/input.zip"
unzip -p "$out/input.zip" CA_279837_4_24_21.txt > "$out/CA_279837_4_24_21_4b907d41770f.txt"
python3 replay_rows.py edits/CA_278748_4_12_21.json.gz "$out/CA_279837_4_24_21_4b907d41770f.txt" "$out/CA_278748_4_12_21.txt"
curl -fsSL https://zenodo.org/records/24271941/files/arrays_t4.zip -o "$out/input.zip"
unzip -p "$out/input.zip" CA_279839_4_24_22.txt > "$out/CA_279839_4_24_22_6b2c5c3535de.txt"
curl -fsSL https://zenodo.org/records/24271941/files/arrays_t4.zip -o "$out/input.zip"
unzip -p "$out/input.zip" CA_279837_4_24_21.txt > "$out/CA_279837_4_24_21_4b907d41770f.txt"
python3 replay_rows.py edits/CA_279288_4_13_21.json.gz "$out/CA_279837_4_24_21_4b907d41770f.txt" "$out/CA_279288_4_13_21.txt"
curl -fsSL https://zenodo.org/records/24271941/files/arrays_t4.zip -o "$out/input.zip"
unzip -p "$out/input.zip" CA_279837_4_24_21.txt > "$out/CA_279837_4_24_21_4b907d41770f.txt"
python3 replay_rows.py edits/CA_279559_4_14_21.json.gz "$out/CA_279837_4_24_21_4b907d41770f.txt" "$out/CA_279559_4_14_21.txt"
curl -fsSL https://zenodo.org/records/24271941/files/arrays_t4.zip -o "$out/input.zip"
unzip -p "$out/input.zip" CA_279837_4_24_21.txt > "$out/CA_279837_4_24_21_4b907d41770f.txt"
gunzip -c "$repo/table/arrays/CA_99416_4_19_14.txt.gz" > "$out/CA_99416_4_19_14.txt"
python3 replay_rows.py edits/CA_99187_4_19_14.json.gz "$out/CA_99416_4_19_14.txt" "$out/CA_99187_4_19_14.txt"
python3 family_replay.py R3_253780_4_27_18.json "$repo" "$out/CA_253780_4_27_18.txt"
python3 family_replay.py R3_1037142_5_8_15.json "$repo" "$out/CA_1037142_5_8_15.txt"
python3 family_replay.py R3_1045955_5_9_15.json "$repo" "$out/CA_1045955_5_9_15.txt"
python3 family_replay.py R3_1048029_5_10_15.json "$repo" "$out/CA_1048029_5_10_15.txt"
python3 family_replay.py R3_1048459_5_11_15.json "$repo" "$out/CA_1048459_5_11_15.txt"
python3 replay_rows.py edits/CA_4775_5_24_4.json.gz "$repo/table/arrays/CA_4784_5_24_4.txt" "$out/CA_4775_5_24_4.txt"
python3 replay_rows.py edits/CA_4947_5_25_4.json.gz "$repo/table/arrays/CA_4960_5_25_4.txt" "$out/CA_4947_5_25_4.txt"
```

The 512-column array combines Van Horn’s array, extending Smolen, with the eight columns of the field OA over GF(7), evaluated at finite points and infinity.

Parent CA_279839_4_24_22_6b2c5c3535de.txt.gz: https://zenodo.org/records/24271941/files/arrays_t4.zip (member CA_279839_4_24_22.txt).

Parent CA_130319_4_20_18_b616809a11be.txt.gz: https://zenodo.org/records/24271941/files/arrays_t4.zip (member CA_130319_4_20_18.txt).

Parent CA_390623_4_26_24_7f149488354f.txt.gz: https://zenodo.org/records/24271941/files/arrays_t4.zip (member CA_390623_4_26_24.txt).

Parent CA_279837_4_24_21_4b907d41770f.txt.gz: https://zenodo.org/records/24271941/files/arrays_t4.zip (member CA_279837_4_24_21.txt).

## CA_1004_2_43_23.txt

Christopher Smolen. Parent CA_23805_3_48_23.txt.gz. sparse conditioned fibre, column projection and tabu repair. Parent floor fibre=1035. Parent row difference -726/+695.

## CA_139_2_512_7.txt

Matt Van Horn, extending Christopher Smolen, and the classical Bose orthogonal array (1938). Parent CA_94_2_64_7.txt / Bose OA(49;2,8,7). Cartesian product with separately optimized missing diagonal pairs. Parent floor algebraic/product. Parent row difference n/a.

## CA_279221_4_9_22.txt

Craig Vander Galien, refining the batch_06 projection of Christopher Smolen’s original (Zenodo 24271941, CC BY 4.0). Parent CA_279839_4_24_22_6b2c5c3535de.txt.gz. compatible row pairs with a protected witness for each tuple. Parent floor 279739. Parent row difference -1036/+518.

## CA_279614_4_10_22.txt

Craig Vander Galien, refining the batch_06 projection of Christopher Smolen’s original (Zenodo 24271941, CC BY 4.0). Parent CA_279839_4_24_22_6b2c5c3535de.txt.gz. compatible row pairs with a protected witness for each tuple. Parent floor 279739. Parent row difference -250/+125.

## CA_278748_4_12_21.txt

Craig Vander Galien, refining the batch_06 projection of Christopher Smolen’s original (Zenodo 24271941, CC BY 4.0). Parent CA_279837_4_24_21_4b907d41770f.txt.gz. compatible row pairs with a protected witness for each tuple. Parent floor 279737. Parent row difference -1978/+989.

## CA_279288_4_13_21.txt

Craig Vander Galien, refining the batch_06 projection of Christopher Smolen’s original (Zenodo 24271941, CC BY 4.0). Parent CA_279837_4_24_21_4b907d41770f.txt.gz. compatible row pairs with a protected witness for each tuple. Parent floor 279737. Parent row difference -898/+449.

## CA_279559_4_14_21.txt

Craig Vander Galien, refining the batch_06 projection of Christopher Smolen’s original (Zenodo 24271941, CC BY 4.0). Parent CA_279837_4_24_21_4b907d41770f.txt.gz. compatible row pairs with a protected witness for each tuple. Parent floor 279637. Parent row difference -156/+78.

## CA_99187_4_19_14.txt

Justus Jeserigk. Parent CA_99416_4_19_14.txt.gz. compatible row pairs with a protected witness for each tuple. Parent floor 99412. Parent row difference -454/+225.

## CA_253780_4_27_18.txt

Craig Vander Galien; independently searched restricted Sherwood CPHF; Colbourn and Lanus. Parent family round 1 19-3-60.txt. two-block fusion with row deletion certified on singular column sets. Parent floor algebraic/product. Parent row difference n/a.

## CA_1037142_5_8_15.txt

K. A. Bush; R. C. Bose (field orthogonal array). Parent Bush_16_5. balanced symbol fusion with exact row deletion. Parent floor algebraic/product. Parent row difference n/a.

## CA_1045955_5_9_15.txt

K. A. Bush; R. C. Bose (field orthogonal array). Parent Bush_16_5. balanced symbol fusion with exact row deletion. Parent floor algebraic/product. Parent row difference n/a.

## CA_1048029_5_10_15.txt

K. A. Bush; R. C. Bose (field orthogonal array). Parent Bush_16_5. balanced symbol fusion with exact row deletion. Parent floor algebraic/product. Parent row difference n/a.

## CA_1048459_5_11_15.txt

K. A. Bush; R. C. Bose (field orthogonal array). Parent Bush_16_5. balanced symbol fusion with exact row deletion. Parent floor algebraic/product. Parent row difference n/a.

## CA_4775_5_24_4.txt

Anthony Flowers. Parent CA_4784_5_24_4.txt. compatible row pairs with a protected witness for each tuple. Parent floor 4784. Parent row difference -17/+8.

## CA_4947_5_25_4.txt

Anthony Flowers. Parent CA_4960_5_25_4.txt. compatible row pairs with a protected witness for each tuple. Parent floor 4960. Parent row difference -23/+10.
