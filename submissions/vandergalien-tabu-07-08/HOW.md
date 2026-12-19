# Six covering arrays from tabu repair

Construction: Column deletion, redundant-row removal and one-cell tabu repair.

Built from: Justus Jeserigk supplied table/arrays/CA_2912_3_15_12.txt. The live Jeserigk bound is 2,912. M. Drake Stapleton deposited 2,898 rows at doi:10.5281/zenodo.24771241.

Kianoosh Shokri, Lucia Moura and Brett Stevens (arXiv:2510.13122, Theorem 5.1) supplied the 43,921-row ingredient. Bai XunDi derived CA_43919_4_61_10.txt (doi:10.5281/zenodo.23787055). Colbourn and Lanus give the 43,789-row table bound.

Kianoosh Shokri, Lucia Moura and Brett Stevens (arXiv:2510.13122, Theorem 5.1) supplied the 43,921-row ingredient. Bai XunDi derived CA_43919_4_61_10.txt (doi:10.5281/zenodo.23787055). Hashimoto’s 43,901-row array fuses to 43,899 rows.

Program: Run at the repository root. Each recipe checks the parent and output SHA-256.

```sh
set -eu
pkg=submissions/vandergalien-tabu-07-08
out=$(mktemp -d)
curl -fsSL https://zenodo.org/records/23787055/files/arrays_t4.zip -o "$out/bai.zip"
unzip -p "$out/bai.zip" arrays/CA_43919_4_61_10.txt > "$out/CA_43919_4_61_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_2897_3_15_12.json" table/arrays/CA_2912_3_15_12.txt "$out/CA_2897_3_15_12.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_43770_4_44_10.json" "$out/CA_43919_4_61_10.txt" "$out/CA_43770_4_44_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_43776_4_45_10.json" "$out/CA_43919_4_61_10.txt" "$out/CA_43776_4_45_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_43786_4_46_10.json" "$out/CA_43919_4_61_10.txt" "$out/CA_43786_4_46_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_43859_4_50_10.json" "$out/CA_43919_4_61_10.txt" "$out/CA_43859_4_50_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_43881_4_52_10.json" "$out/CA_43919_4_61_10.txt" "$out/CA_43881_4_52_10.txt"
```
