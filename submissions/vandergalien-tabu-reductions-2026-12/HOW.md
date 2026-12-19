# Covering arrays from post-optimization, column extensions and restricted hash families

Construction: The submission contains 99 explicit matrices, including five independent group-orbit developments, and three restricted two-row CPHF certificates. The file types and source arrays for individual records are listed below.

Built from: The table identifies the contributors and public starting files at ca-tools commit 3e46b7d381002a440bbdce9f4b1edf0e6263cdd9. Entries that use another submitted array name that sibling. Constructors of the public ingredients retain credit. Row repair follows Nayeri, Colbourn and Konjevod (2013) and Nurmela (2004). Column extension follows Torres-Jiménez, Acevedo-Juárez and Avila-George (2021).

The three certificate files and three fusion seeds come from independent searches. Starting with a cubic moment curve and random companion coordinates, the search grew the pair of affine blocks one column at a time and traded columns while checking the restricted CPHF conditions. The restricted construction follows Sherwood, Martirosyan and Colbourn (2006), Colbourn, Lanus and Sarkar (2018), Colbourn and Lanus (2018), Wagner, Colbourn and Simos (2022), and Torres-Jiménez and Izquierdo-Márquez (2024). For strength four the shared subspace gives 2q⁴ − qᵈ rows. The family codes in certificates.csv determine the three native arrays.

For the translated fusions the search restricted column coordinates so three selected rows use at most two symbols in each column. Each column map merges those symbols. Affected 4-tuples have at least 16 preimages in the parent, so deleting the selected three rows preserves coverage. The fusion script records the choice of translated triples and produces the submitted matrix. Colbourn (2008, proj-c2008) and CKRS (2010, fuse-ckrs2010) give precedents for fusion and row removal.

Program: Run the following block at the ca-tools root using Python 3 with NumPy, gzip and a C compiler with OpenMP. The row recipes check the parent digest, apply the recorded column selection and symbol maps, then copy runs of rows, append columns to preserved prefixes, or insert edited rows. Each recipe checks its output digest. The block also verifies the native families and expands the three smaller fusion seeds.

```sh
set -eu
pkg=submissions/vandergalien-tabu-reductions-2026-12
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
cc -O3 -fopenmp tools/cphf/cphfcheck.c -o "$out/cphfcheck"
gunzip -c table/arrays/CA_28755_4_21_10.txt.gz > "$out/CA_28755_4_21_10.txt"
gunzip -c table/arrays/CA_28824_4_22_10.txt.gz > "$out/CA_28824_4_22_10.txt"
gunzip -c table/arrays/CA_28877_4_23_10.txt.gz > "$out/CA_28877_4_23_10.txt"
gunzip -c table/arrays/CA_28914_4_24_10.txt.gz > "$out/CA_28914_4_24_10.txt"
gunzip -c table/arrays/CA_28935_4_25_10.txt.gz > "$out/CA_28935_4_25_10.txt"
gunzip -c table/arrays/CA_29210_4_26_10.txt.gz > "$out/CA_29210_4_26_10.txt"
gunzip -c table/arrays/CA_35188_4_27_10.txt.gz > "$out/CA_35188_4_27_10.txt"
gunzip -c table/arrays/CA_35963_4_28_10.txt.gz > "$out/CA_35963_4_28_10.txt"
gunzip -c table/arrays/CA_36435_4_29_10.txt.gz > "$out/CA_36435_4_29_10.txt"
gunzip -c table/arrays/CA_42436_5_21_6.txt.gz > "$out/CA_42436_5_21_6.txt"
gunzip -c table/arrays/CA_23805_3_48_23.txt.gz > "$out/CA_23805_3_48_23.txt"
gunzip -c table/arrays/CA_17250_3_27_21.txt.gz > "$out/CA_17250_3_27_21.txt"
gunzip -c table/arrays/CA_65534_4_17_15.txt.gz > "$out/CA_65534_4_17_15.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_1613_4_6_6.json" table/arrays/CA_1615_4_6_6.txt "$out/CA_1613_4_6_6.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_11700_4_6_10.json" table/arrays/CA_11710_4_6_10.txt "$out/CA_11700_4_6_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_28734_4_21_10.json" "$out/CA_28755_4_21_10.txt" "$out/CA_28734_4_21_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_28820_4_22_10.json" "$out/CA_28824_4_22_10.txt" "$out/CA_28820_4_22_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_28873_4_23_10.json" "$out/CA_28877_4_23_10.txt" "$out/CA_28873_4_23_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_28910_4_24_10.json" "$out/CA_28914_4_24_10.txt" "$out/CA_28910_4_24_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_28931_4_25_10.json" "$out/CA_28935_4_25_10.txt" "$out/CA_28931_4_25_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_29206_4_26_10.json" "$out/CA_29210_4_26_10.txt" "$out/CA_29206_4_26_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_35084_4_27_10.json" "$out/CA_35188_4_27_10.txt" "$out/CA_35084_4_27_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_35863_4_28_10.json" "$out/CA_35963_4_28_10.txt" "$out/CA_35863_4_28_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_36339_4_29_10.json" "$out/CA_36435_4_29_10.txt" "$out/CA_36339_4_29_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_27096_5_13_6.json" table/arrays/CA_27222_5_13_6.txt "$out/CA_27096_5_13_6.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_27988_5_14_6.json" table/arrays/CA_28082_5_14_6.txt "$out/CA_27988_5_14_6.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_30195_5_16_6.json" table/arrays/CA_30264_5_16_6.txt "$out/CA_30195_5_16_6.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_42428_5_21_6.json" "$out/CA_42436_5_21_6.txt" "$out/CA_42428_5_21_6.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_580_7_19_2.json" table/arrays/CA_592_7_19_2.txt "$out/CA_580_7_19_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_462_7_18_2.json" "$out/CA_580_7_19_2.txt" "$out/CA_462_7_18_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_1235_8_17_2.json" table/arrays/CA_1245_8_17_2.txt "$out/CA_1235_8_17_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_1447_8_19_2.json" table/arrays/CA_1462_8_19_2.txt "$out/CA_1447_8_19_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_2539_9_17_2.json" table/arrays/CA_2558_9_17_2.txt "$out/CA_2539_9_17_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_3517_9_20_2.json" table/arrays/CA_3284_9_19_2.txt "$out/CA_3517_9_20_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_3793_9_21_2.json" table/arrays/CA_3284_9_19_2.txt "$out/CA_3793_9_21_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_6232_10_19_2.json" table/arrays/CA_6235_10_19_2.txt "$out/CA_6232_10_19_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_7050_10_20_2.json" "$out/CA_6232_10_19_2.txt" "$out/CA_7050_10_20_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_7680_10_21_2.json" "$out/CA_7050_10_20_2.txt" "$out/CA_7680_10_21_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_341_2_20_16.json" table/arrays/CA_357_2_20_18.txt "$out/CA_341_2_20_16.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_343_2_21_16.json" table/arrays/CA_360_2_21_18.txt "$out/CA_343_2_21_16.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_1005_2_46_23.json" "$out/CA_23805_3_48_23.txt" "$out/CA_1005_2_46_23.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_1010_2_47_23.json" "$out/CA_23805_3_48_23.txt" "$out/CA_1010_2_47_23.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_53_2_53_5.json" table/arrays/CA_54_2_54_5.txt "$out/CA_53_2_53_5.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_55_2_57_5.json" table/arrays/CA_56_2_60_5.txt "$out/CA_55_2_57_5.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_4081_3_17_15.json" table/arrays/CA_4096_3_18_16.txt "$out/CA_4081_3_17_15.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_4083_3_18_15.json" table/arrays/CA_4096_3_18_16.txt "$out/CA_4083_3_18_15.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_17112_3_27_20.json" "$out/CA_17250_3_27_21.txt" "$out/CA_17112_3_27_20.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_14539_4_12_10.json" table/arrays/CA_14641_4_12_11.txt "$out/CA_14539_4_12_10.txt"
python3 "$pkg/fused_witness.py" "$PWD" "$out/cphfcheck" "$pkg/families/FUSE3_11_3_18_95ce2dc4c3.txt" 11 3 "$out/CA_27948_4_18_10.txt" --gap 1
python3 "$pkg/fused_witness.py" "$PWD" "$out/cphfcheck" "$pkg/families/FUSE3_13_3_20_91391ba065.txt" 13 3 "$out/CA_54922_4_20_12.txt" --gap 1
"$out/cphfcheck" "$pkg/families/CPHF_2_22_13_4_d3_a23b5fa59.txt" 4 13 full 2
"$out/cphfcheck" "$pkg/families/CPHF_2_29_19_4_d3_b28b2e13b.txt" 4 19 full 2
"$out/cphfcheck" "$pkg/families/CPHF_2_33_17_4_d2_a4c977ef8.txt" 4 17 full 2
python3 "$pkg/fused_witness.py" "$PWD" "$out/cphfcheck" "$pkg/families/FUSE3_19_2_33_6bc8e4c15a.txt" 19 2 "$out/CA_260278_4_33_18.txt" --gap 1
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_1131_2_82_24.json" table/arrays/CA_1133_2_83_24.txt "$out/CA_1131_2_82_24.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_8816_3_21_17.json" table/arrays/CA_8854_3_21_17.txt "$out/CA_8816_3_21_17.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_9440_3_21_18.json" table/arrays/CA_9443_3_21_18.txt "$out/CA_9440_3_21_18.txt"
gunzip -c table/arrays/CA_17250_3_27_21.txt.gz > "$out/CA_17250_3_27_21.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_17218_3_27_21.json" "$out/CA_17250_3_27_21.txt" "$out/CA_17218_3_27_21.txt"
gunzip -c table/arrays/CA_17700_3_27_22.txt.gz > "$out/CA_17700_3_27_22.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_17695_3_27_22.json" "$out/CA_17700_3_27_22.txt" "$out/CA_17695_3_27_22.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_498_3_156_5.json" table/arrays/CA_485_3_155_5.txt "$out/CA_498_3_156_5.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_516_3_157_5.json" table/arrays/CA_485_3_155_5.txt "$out/CA_516_3_157_5.txt"
gunzip -c table/arrays/CA_65534_4_17_15.txt.gz > "$out/CA_65534_4_17_15.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_28313_4_11_12.json" table/arrays/CA_28423_4_14_12.txt "$out/CA_28313_4_11_12.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_18914_4_13_10.json" table/arrays/CA_18997_4_13_10.txt "$out/CA_18914_4_13_10.txt"
gunzip -c table/arrays/CA_37856_4_15_12.txt.gz > "$out/CA_37856_4_15_12.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_37838_4_15_12.json" "$out/CA_37856_4_15_12.txt" "$out/CA_37838_4_15_12.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_65530_4_16_15.json" "$out/CA_65534_4_17_15.txt" "$out/CA_65530_4_16_15.txt"
curl -fsSL 'https://zenodo.org/records/24271941/files/arrays_t4.zip' -o "$out/CA_130317_4_20_17_edda977ffe6b.txt.gz.zip"
unzip -p "$out/CA_130317_4_20_17_edda977ffe6b.txt.gz.zip" 'CA_130317_4_20_17.txt' > "$out/CA_130317_4_20_17_edda977ffe6b.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_130303_4_20_17.json" "$out/CA_130317_4_20_17_edda977ffe6b.txt" "$out/CA_130303_4_20_17.txt"
curl -fsSL 'https://zenodo.org/records/24787123/files/CA_126726_4_24_14.zip' -o "$out/CA_126726_4_24_14_e0ad698b39db.txt.gz.zip"
unzip -p "$out/CA_126726_4_24_14_e0ad698b39db.txt.gz.zip" 'CA_126726_4_24_14.txt' > "$out/CA_126726_4_24_14_e0ad698b39db.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_126226_4_21_14.json" "$out/CA_126726_4_24_14_e0ad698b39db.txt" "$out/CA_126226_4_21_14.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_126326_4_22_14.json" "$out/CA_126726_4_24_14_e0ad698b39db.txt" "$out/CA_126326_4_22_14.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_126426_4_23_14.json" "$out/CA_126726_4_24_14_e0ad698b39db.txt" "$out/CA_126426_4_23_14.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_126526_4_24_14.json" "$out/CA_126726_4_24_14_e0ad698b39db.txt" "$out/CA_126526_4_24_14.txt"
curl -fsSL 'https://zenodo.org/records/23787055/files/arrays_t4.zip' -o "$out/CA_43919_4_61_10.txt.zip"
unzip -p "$out/CA_43919_4_61_10.txt.zip" 'arrays/CA_43919_4_61_10.txt' > "$out/CA_43919_4_61_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_43787_4_47_10.json" "$out/CA_43919_4_61_10.txt" "$out/CA_43787_4_47_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_43853_4_48_10.json" "$out/CA_43919_4_61_10.txt" "$out/CA_43853_4_48_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_43854_4_49_10.json" "$out/CA_43919_4_61_10.txt" "$out/CA_43854_4_49_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_43891_4_53_10.json" "$out/CA_43919_4_61_10.txt" "$out/CA_43891_4_53_10.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_705_7_20_2.json" table/arrays/CA_592_7_19_2.txt "$out/CA_705_7_20_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_780_7_21_2.json" table/arrays/CA_592_7_19_2.txt "$out/CA_780_7_21_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_834_7_22_2.json" table/arrays/CA_592_7_19_2.txt "$out/CA_834_7_22_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_932_7_24_2.json" table/arrays/CA_906_7_23_2.txt "$out/CA_932_7_24_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_979_7_25_2.json" table/arrays/CA_906_7_23_2.txt "$out/CA_979_7_25_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_1027_7_26_2.json" table/arrays/CA_906_7_23_2.txt "$out/CA_1027_7_26_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_1072_7_27_2.json" table/arrays/CA_906_7_23_2.txt "$out/CA_1072_7_27_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_1178_7_28_2.json" table/arrays/CA_906_7_23_2.txt "$out/CA_1178_7_28_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_1222_7_29_2.json" table/arrays/CA_906_7_23_2.txt "$out/CA_1222_7_29_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_1398_8_18_2.json" table/arrays/CA_1462_8_19_2.txt "$out/CA_1398_8_18_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_1580_8_20_2.json" table/arrays/CA_1462_8_19_2.txt "$out/CA_1580_8_20_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_1705_8_21_2.json" table/arrays/CA_1462_8_19_2.txt "$out/CA_1705_8_21_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_1906_8_22_2.json" table/arrays/CA_1462_8_19_2.txt "$out/CA_1906_8_22_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_1982_8_23_2.json" table/arrays/CA_2003_8_23_2.txt "$out/CA_1982_8_23_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_2160_8_24_2.json" table/arrays/CA_2003_8_23_2.txt "$out/CA_2160_8_24_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_2288_8_25_2.json" table/arrays/CA_2003_8_23_2.txt "$out/CA_2288_8_25_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_2413_8_26_2.json" table/arrays/CA_2003_8_23_2.txt "$out/CA_2413_8_26_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_2523_8_27_2.json" table/arrays/CA_2003_8_23_2.txt "$out/CA_2523_8_27_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_2624_8_28_2.json" table/arrays/CA_2003_8_23_2.txt "$out/CA_2624_8_28_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_2725_8_29_2.json" table/arrays/CA_2003_8_23_2.txt "$out/CA_2725_8_29_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_2822_8_30_2.json" table/arrays/CA_2003_8_23_2.txt "$out/CA_2822_8_30_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_2918_8_31_2.json" table/arrays/CA_2003_8_23_2.txt "$out/CA_2918_8_31_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_2868_9_18_2.json" table/arrays/CA_2558_9_17_2.txt "$out/CA_2868_9_18_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_3231_9_19_2.json" table/arrays/CA_3284_9_19_2.txt "$out/CA_3231_9_19_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_4117_9_22_2.json" table/arrays/CA_3284_9_19_2.txt "$out/CA_4117_9_22_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_4191_9_23_2.json" table/arrays/CA_4192_9_23_2.txt "$out/CA_4191_9_23_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_4542_9_24_2.json" table/arrays/CA_4192_9_23_2.txt "$out/CA_4542_9_24_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_4873_9_25_2.json" table/arrays/CA_4192_9_23_2.txt "$out/CA_4873_9_25_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_5136_9_26_2.json" table/arrays/CA_4192_9_23_2.txt "$out/CA_5136_9_26_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_5399_9_27_2.json" table/arrays/CA_4192_9_23_2.txt "$out/CA_5399_9_27_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_5645_9_28_2.json" table/arrays/CA_4192_9_23_2.txt "$out/CA_5645_9_28_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_4897_10_17_2.json" table/arrays/CA_4937_10_17_2.txt "$out/CA_4897_10_17_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_5664_10_18_2.json" table/arrays/CA_4937_10_17_2.txt "$out/CA_5664_10_18_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_8497_10_22_2.json" table/arrays/CA_6235_10_19_2.txt "$out/CA_8497_10_22_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_9222_10_23_2.json" table/arrays/CA_6235_10_19_2.txt "$out/CA_9222_10_23_2.txt"
python3 "$pkg/regenerate.py" "$pkg/recipes/CA_9868_10_24_2.json" table/arrays/CA_6235_10_19_2.txt "$out/CA_9868_10_24_2.txt"
python3 "$pkg/orbit_rebuild.py" "$pkg/recipes/CA_21810_5_11_6.recipe.json" "$out/CA_21810_5_11_6.txt"
python3 "$pkg/orbit_rebuild.py" "$pkg/recipes/CA_25278_5_12_6.recipe.json" "$out/CA_25278_5_12_6.txt"
python3 "$pkg/orbit_rebuild.py" "$pkg/recipes/CA_34336_5_17_6.recipe.json" "$out/CA_34336_5_17_6.txt"
python3 "$pkg/orbit_rebuild.py" "$pkg/recipes/CA_124920_6_10_6.recipe.json" "$out/CA_124920_6_10_6.txt"
python3 "$pkg/orbit_rebuild.py" "$pkg/recipes/CA_161370_6_12_6.recipe.json" "$out/CA_161370_6_12_6.txt"
for witness in "$pkg"/CA_*.txt; do
    cmp "$witness" "$out/$(basename "$witness")"
done
echo "All 104 submitted matrices rebuilt byte-for-byte."
```

| (t, k, v) | Live rows | Submitted rows | Source and construction |
|---|---:|---:|---|
| 4, 6, 6 | 1,615 | 1,613 | Scott Swingle, table/arrays/CA_1615_4_6_6.txt. Scott Swingle’s PR #169 reduced the 1,620-row array of Ferruh Özbudak and Vladimir N. Potapov (PR #102) to 1,615 rows. This two-row reduction replaces 53 rows with 51. Row deletion and one-cell tabu repair. Scott Swingle’s PR #169 reduced the 1,620-row array of Ferruh Özbudak and Vladimir N. Potapov (PR #102) to 1,615 rows. This two-row reduction replaces 53 rows with 51. [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/169) [Source 2](https://github.com/chrispbsmolen/ca-tools/pull/102) [Source 3](https://github.com/chrispbsmolen/ca-tools/blob/main/submissions/ozbudak-potapov-2026-11/HOW.md) [Source 4](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_1615_4_6_6.txt) |
| 4, 6, 10 | 11,710 | 11,700 | T. N. Sitjar, table/arrays/CA_11710_4_6_10.txt. Row deletion and one-cell tabu repair.  [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/20) [Source 2](https://doi.org/10.5281/zenodo.23842218) [Source 3](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_11710_4_6_10.txt) |
| 4, 21, 10 | 28,754 | 28,734 | T. N. Sitjar, table/arrays/CA_28755_4_21_10.txt.gz. Row deletion and one-cell tabu repair. Sitjar started with 28,755 rows in PR #52. The 28,754-row incumbent was his later PR #59 array. Sitjar’s reduction builds on Bai XunDi’s array. [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/52) [Source 2](https://github.com/chrispbsmolen/ca-tools/pull/59) [Source 3](https://doi.org/10.5281/zenodo.23787055) [Source 4](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_28755_4_21_10.txt.gz) |
| 4, 22, 10 | 28,824 | 28,820 | T. N. Sitjar, table/arrays/CA_28824_4_22_10.txt.gz. Row deletion and one-cell tabu repair. Sitjar’s reduction builds on Bai XunDi’s array. [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/59) [Source 2](https://doi.org/10.5281/zenodo.23787055) [Source 3](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_28824_4_22_10.txt.gz) |
| 4, 23, 10 | 28,877 | 28,873 | T. N. Sitjar, table/arrays/CA_28877_4_23_10.txt.gz. Row deletion and one-cell tabu repair. Sitjar’s reduction builds on Bai XunDi’s array. [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/59) [Source 2](https://doi.org/10.5281/zenodo.23787055) [Source 3](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_28877_4_23_10.txt.gz) |
| 4, 24, 10 | 28,914 | 28,910 | T. N. Sitjar, table/arrays/CA_28914_4_24_10.txt.gz. Row deletion and one-cell tabu repair. Sitjar’s reduction builds on Bai XunDi’s array. [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/59) [Source 2](https://doi.org/10.5281/zenodo.23787055) [Source 3](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_28914_4_24_10.txt.gz) |
| 4, 25, 10 | 28,935 | 28,931 | T. N. Sitjar, table/arrays/CA_28935_4_25_10.txt.gz. Row deletion and one-cell tabu repair. Sitjar’s reduction builds on Bai XunDi’s array. [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/75) [Source 2](https://doi.org/10.5281/zenodo.23787055) [Source 3](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_28935_4_25_10.txt.gz) |
| 4, 26, 10 | 29,210 | 29,206 | T. N. Sitjar, table/arrays/CA_29210_4_26_10.txt.gz. Row deletion and one-cell tabu repair. Sitjar’s reduction builds on Bai XunDi’s array. [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/52) [Source 2](https://doi.org/10.5281/zenodo.23787055) [Source 3](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_29210_4_26_10.txt.gz) |
| 4, 27, 10 | 35,188 | 35,084 | T. N. Sitjar, table/arrays/CA_35188_4_27_10.txt.gz. Row deletion and one-cell tabu repair. Sitjar’s reduction builds on Bai XunDi’s array. [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/75) [Source 2](https://doi.org/10.5281/zenodo.23787055) [Source 3](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_35188_4_27_10.txt.gz) |
| 4, 28, 10 | 35,963 | 35,863 | T. N. Sitjar, table/arrays/CA_35963_4_28_10.txt.gz. Row deletion and one-cell tabu repair. Sitjar’s reduction builds on Bai XunDi’s array. [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/75) [Source 2](https://doi.org/10.5281/zenodo.23787055) [Source 3](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_35963_4_28_10.txt.gz) |
| 4, 29, 10 | 36,435 | 36,339 | T. N. Sitjar, table/arrays/CA_36435_4_29_10.txt.gz. Row deletion and one-cell tabu repair. Sitjar’s reduction builds on Bai XunDi’s array. [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/76) [Source 2](https://doi.org/10.5281/zenodo.23787055) [Source 3](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_36435_4_29_10.txt.gz) |
| 5, 13, 6 | 27,222 | 27,096 | T. N. Sitjar, table/arrays/CA_27222_5_13_6.txt. Row deletion and one-cell tabu repair. Sitjar’s reduction builds on Bai XunDi’s array. [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/75) [Source 2](https://doi.org/10.5281/zenodo.23787055) [Source 3](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_27222_5_13_6.txt) |
| 5, 14, 6 | 28,082 | 27,988 | T. N. Sitjar, table/arrays/CA_28082_5_14_6.txt. Row deletion and one-cell tabu repair. Sitjar’s reduction builds on Bai XunDi’s array. [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/75) [Source 2](https://doi.org/10.5281/zenodo.23787055) [Source 3](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_28082_5_14_6.txt) |
| 5, 16, 6 | 30,264 | 30,195 | T. N. Sitjar, table/arrays/CA_30264_5_16_6.txt. Project out column 16 (zero-based), prune and repair. Sitjar’s reduction builds on Bai XunDi’s array. [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/76) [Source 2](https://doi.org/10.5281/zenodo.23787055) [Source 3](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_30264_5_16_6.txt) |
| 5, 21, 6 | 42,436 | 42,428 | T. N. Sitjar, table/arrays/CA_42436_5_21_6.txt.gz. Row deletion and one-cell tabu repair. Sitjar’s reduction builds on Bai XunDi’s array. [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/76) [Source 2](https://doi.org/10.5281/zenodo.23787055) [Source 3](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_42436_5_21_6.txt.gz) |
| 7, 18, 2 | 488 | 462 | Christopher Smolen, table/arrays/CA_592_7_19_2.txt. Replay via the sibling CA_580_7_19_2.txt. Project out column 18 (zero-based), prune and repair. The best projection and pruning of the public 592-row array gave 526 rows. [Source 1](https://github.com/chrispbsmolen/ca-tools/tree/main/submissions/smolen-2026-12-t7-signed-orbit/programs) [Source 2](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_592_7_19_2.txt) |
| 7, 19, 2 | 592 | 580 | Christopher Smolen, table/arrays/CA_592_7_19_2.txt. Row deletion and one-cell tabu repair. Eight non-essential rows pruned and four additional rows removed by tabu repair from Christopher Smolen’s 592-row signed-orbit array. [Source 1](https://github.com/chrispbsmolen/ca-tools/tree/main/submissions/smolen-2026-12-t7-signed-orbit/programs) [Source 2](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_592_7_19_2.txt) |
| 8, 17, 2 | 1,245 | 1,235 | Willy Nilsson, table/arrays/CA_1245_8_17_2.txt. Row deletion and one-cell tabu repair.  [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/143) [Source 2](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_1245_8_17_2.txt) |
| 8, 19, 2 | 1,462 | 1,447 | Willy Nilsson, table/arrays/CA_1462_8_19_2.txt. Row deletion and one-cell tabu repair.  [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/143) [Source 2](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_1462_8_19_2.txt) |
| 9, 17, 2 | 2,558 | 2,539 | Willy Nilsson, table/arrays/CA_2558_9_17_2.txt. Row deletion and one-cell tabu repair.  [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/143) [Source 2](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_2558_9_17_2.txt) |
| 9, 20, 2 | 4,192 | 3,517 | Willy Nilsson, table/arrays/CA_3284_9_19_2.txt. Extend 19 columns to 20 and repair missing interactions.  [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/143) [Source 2](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_3284_9_19_2.txt) |
| 9, 21, 2 | 4,192 | 3,793 | Willy Nilsson, table/arrays/CA_3284_9_19_2.txt. Extend 19 columns to 21 and repair missing interactions. Two-column extension through an intermediate of 3,535 rows. Replay starts at Nilsson’s 3,284-row public array. [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/143) [Source 2](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_3284_9_19_2.txt) |
| 10, 19, 2 | 6,235 | 6,232 | Willy Nilsson, table/arrays/CA_6235_10_19_2.txt. Row deletion and one-cell tabu repair. One non-essential row pruned and two more removed by repair. [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/143) [Source 2](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_6235_10_19_2.txt) |
| 10, 20, 2 | 20,349 | 7,050 | Willy Nilsson, table/arrays/CA_6235_10_19_2.txt. Replay via the sibling CA_6232_10_19_2.txt. Extend 19 columns to 20 and repair missing interactions.  [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/143) [Source 2](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_6235_10_19_2.txt) |
| 10, 21, 2 | 26,334 | 7,680 | Willy Nilsson, table/arrays/CA_6235_10_19_2.txt. Replay via the sibling CA_7050_10_20_2.txt. Extend 20 columns to 21 and repair missing interactions.  [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/143) [Source 2](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_6235_10_19_2.txt) |
| 2, 20, 16 | 342 | 341 | Oleksii Kukuiev, table/arrays/CA_357_2_20_18.txt. symbol fusion + row repair  [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/122) [Source 2](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_357_2_20_18.txt) |
| 2, 21, 16 | 344 | 343 | Christopher Smolen, table/arrays/CA_360_2_21_18.txt. symbol fusion + row repair  [Source 1](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_360_2_21_18.txt) |
| 2, 46, 23 | 1,019 | 1,005 | Christopher Smolen, table/arrays/CA_23805_3_48_23.txt.gz. conditioned fibre + row repair  [Source 1](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_23805_3_48_23.txt.gz) |
| 2, 47, 23 | 1,019 | 1,010 | Christopher Smolen, table/arrays/CA_23805_3_48_23.txt.gz. conditioned fibre + row repair  [Source 1](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_23805_3_48_23.txt.gz) |
| 2, 53, 5 | 54 | 53 | Christopher Smolen, table/arrays/CA_54_2_54_5.txt. column projection + row repair  [Source 1](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_54_2_54_5.txt) |
| 2, 57, 5 | 56 | 55 | Oleksii Kukuiev, table/arrays/CA_56_2_60_5.txt. Oleksii Kukuiev extended Christopher Smolen’s CA_55_2_55_5.txt in PR #105. column projection + row repair Oleksii Kukuiev extended Christopher Smolen’s CA_55_2_55_5.txt in PR #105. [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/105) [Source 2](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_56_2_60_5.txt) |
| 3, 17, 15 | 4,087 | 4,081 | Christopher Smolen, table/arrays/CA_4096_3_18_16.txt. symbol fusion + row repair  [Source 1](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_4096_3_18_16.txt) |
| 3, 18, 15 | 4,087 | 4,083 | Christopher Smolen, table/arrays/CA_4096_3_18_16.txt. symbol fusion + row repair  [Source 1](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_4096_3_18_16.txt) |
| 3, 27, 20 | 17,125 | 17,112 | Justus Jeserigk, table/arrays/CA_17250_3_27_21.txt.gz. symbol fusion + redundant-row removal Reduce the alphabet from 21 to 20 symbols column by column and remove 138 rows. There were zero post-fusion cell edits. Fused pairs in column order (zero-based): 1/15, 0/11, 7/17, 3/10, 0/8, 0/18, 11/18, 9/14, 2/5, 1/20, 4/5, 3/20, 0/16, 12/19, 8/12, 0/6, 2/15, 0/13, 6/19, 4/10, 13/14, 7/9, 0/9, 0/18, 16/17, 15/18, 15/18. In each column the higher symbol becomes the lower one and symbols above the higher decrease by one. [Source 1](https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/phase8/SPRINT_BAER3_PRIME_LOG.md) [Source 2](https://github.com/chrispbsmolen/ca-tools/pull/113) [Source 3](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_17250_3_27_21.txt.gz) |
| 4, 11, 15 | 65,470 | 65,419 | Christopher Smolen, table/arrays/CA_65534_4_17_15.txt.gz. Christopher Smolen's public deposit: https://doi.org/10.5281/zenodo.24271941. compatible row pairs with a protected witness for each tuple. |
| 4, 12, 10 | 14,562 | 14,539 | Christopher Smolen, table/arrays/CA_14641_4_12_11.txt. symbol fusion + row repair  [Source 1](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_14641_4_12_11.txt) |
| 4, 12, 12 | 28,423 | 28,387 | Tianqi Tang, table/arrays/CA_28423_4_14_12.txt. column projection + row repair  [Source 1](https://github.com/chrispbsmolen/ca-tools/pull/124) [Source 2](https://raw.githubusercontent.com/chrispbsmolen/ca-tools/3e46b7d381002a440bbdce9f4b1edf0e6263cdd9/table/arrays/CA_28423_4_14_12.txt) |
| 4, 18, 10 | 27,949 | 27,948 | Independent two-row restricted family over GF(11), shared dimension 3. Codes and regeneration instructions in HOW.md. Translated three-row symbol fusion on an independently constructed two-row CPHF. Remove 3 runs across 1 fusion(s).   |
| 4, 20, 12 | 54,923 | 54,922 | Independent two-row restricted family over GF(13), shared dimension 3. Codes and regeneration instructions in HOW.md. Translated three-row symbol fusion on an independently constructed two-row CPHF. Remove 3 runs across 1 fusion(s).   |
| 4, 22, 13 | 56,953 | 54,925 | Independent two-row restricted family over GF(13), shared dimension 3. Codes and regeneration instructions in HOW.md. Two affine blocks with a shared 3-dimensional subspace; N = 2*13^4 - 13^3.   |
| 4, 29, 19 | 260,281 | 253,783 | Independent two-row restricted family over GF(19), shared dimension 3. Codes and regeneration instructions in HOW.md. Two affine blocks with a shared 3-dimensional subspace; N = 2*19^4 - 19^3.   |
| 4, 33, 17 | 167,025 | 166,753 | Independent two-row restricted family over GF(17), shared dimension 2. Codes and regeneration instructions in HOW.md. Two affine blocks with a shared 2-dimensional subspace; N = 2*17^4 - 17^2.   |
| 4, 33, 18 | 260,279 | 260,278 | Independent two-row restricted family over GF(19), shared dimension 2. Codes and regeneration instructions in HOW.md. Translated three-row symbol fusion on an independently constructed two-row CPHF. Remove 3 runs across 1 fusion(s).   |

| 2, 82, 24 | 1,133 | 1,131 | Oleksii Kukuiev. Parent table/arrays/CA_1133_2_83_24.txt. column deletion + pruning + tabu repair. |
| 3, 21, 17 | 8,854 | 8,816 | Justus Jeserigk. Parent table/arrays/CA_8854_3_21_17.txt. https://github.com/Justus42/Math_Gemini_Antigravity/blob/da59460e9b5c1d1ac235a5f484454352bca77cbe/docs/PHASE7_T2_REDUCTION.md tabu repair. |
| 3, 21, 18 | 9,443 | 9,440 | Justus Jeserigk. Parent table/arrays/CA_9443_3_21_18.txt. Pruning removes two rows to 9,441. Repair saves one more. https://github.com/Justus42/Math_Gemini_Antigravity/blob/da59460e9b5c1d1ac235a5f484454352bca77cbe/docs/PHASE7_T2_REDUCTION.md tabu repair. |
| 3, 27, 21 | 17,250 | 17,218 | Justus Jeserigk. Parent table/arrays/CA_17250_3_27_21.txt.gz. https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/phase8/SPRINT_BAER3_PRIME_LOG.md tabu repair. |
| 3, 27, 22 | 17,700 | 17,695 | Justus Jeserigk. Parent table/arrays/CA_17700_3_27_22.txt.gz. Pruning removes three rows to 17,697. Repair saves two more. https://github.com/Justus42/covering-arrays-theory/blob/4e11c365fc1175bac1eb59bedbcb6dd953d4640b/docs/phase8/SPRINT_BAER3_PRIME_LOG.md tabu repair. |
| 3, 156, 5 | 511 | 498 | Kianoosh Shokri and Lucia Moura (construction), Bai XunDi (array). Parent table/arrays/CA_485_3_155_5.txt. tabu repair. |
| 3, 157, 5 | 565 | 516 | Kianoosh Shokri and Lucia Moura (construction), Bai XunDi (array). Parent table/arrays/CA_485_3_155_5.txt. tabu repair. |
| 4, 10, 15 | 65,388 | 65,283 | Christopher Smolen. Parent table/arrays/CA_65534_4_17_15.txt.gz. Christopher Smolen's public deposit: https://doi.org/10.5281/zenodo.24271941. compatible row pairs with a protected witness for each tuple. |
| 4, 11, 12 | 28,341 | 28,313 | Tianqi Tang. Parent table/arrays/CA_28423_4_14_12.txt. tabu repair. |
| 4, 12, 15 | 65,474 | 65,470 | Christopher Smolen. Parent table/arrays/CA_65534_4_17_15.txt.gz. column deletion + pruning + tabu repair. |
| 4, 13, 10 | 18,997 | 18,914 | Justus Jeserigk. Parent table/arrays/CA_18997_4_13_10.txt. https://github.com/Justus42/Math_Gemini_Antigravity/blob/da59460e9b5c1d1ac235a5f484454352bca77cbe/docs/PHASE7_T2_REDUCTION.md tabu repair. |
| 4, 15, 12 | 37,856 | 37,838 | Justus Jeserigk. Parent table/arrays/CA_37856_4_15_12.txt.gz. https://github.com/Justus42/Math_Gemini_Antigravity/blob/da59460e9b5c1d1ac235a5f484454352bca77cbe/docs/PHASE7_T2_REDUCTION.md tabu repair. |
| 4, 16, 15 | 65,534 | 65,530 | Christopher Smolen. Parent table/arrays/CA_65534_4_17_15.txt.gz. column deletion + pruning + tabu repair. |
| 4, 20, 17 | 130,317 | 130,303 | Christopher Smolen. Parent https://zenodo.org/records/24271941/files/arrays_t4.zip::CA_130317_4_20_17.txt. tabu repair. |
| 4, 21, 14 | 126,726 | 126,226 | T. N. Sitjar and Bai XunDi. Parent https://zenodo.org/records/24787123/files/CA_126726_4_24_14.zip::CA_126726_4_24_14.txt. Replay starts at Sitjar’s 126,726-row public array, built on Bai’s construction (CC BY 4.0). https://doi.org/10.5281/zenodo.24060956 https://doi.org/10.5281/zenodo.23787055 column deletion + pruning + tabu repair. |
| 4, 22, 14 | 126,726 | 126,326 | T. N. Sitjar and Bai XunDi. Parent https://zenodo.org/records/24787123/files/CA_126726_4_24_14.zip::CA_126726_4_24_14.txt. Replay starts at Sitjar’s 126,726-row public array, built on Bai’s construction (CC BY 4.0). https://doi.org/10.5281/zenodo.24060956 https://doi.org/10.5281/zenodo.23787055 column deletion + pruning + tabu repair. |
| 4, 23, 14 | 126,726 | 126,426 | T. N. Sitjar and Bai XunDi. Parent https://zenodo.org/records/24787123/files/CA_126726_4_24_14.zip::CA_126726_4_24_14.txt. Replay starts at Sitjar’s 126,726-row public array, built on Bai’s construction (CC BY 4.0). https://doi.org/10.5281/zenodo.24060956 https://doi.org/10.5281/zenodo.23787055 column deletion + pruning + tabu repair. |
| 4, 24, 14 | 126,726 | 126,526 | T. N. Sitjar and Bai XunDi. Parent https://zenodo.org/records/24787123/files/CA_126726_4_24_14.zip::CA_126726_4_24_14.txt. Replay starts at Sitjar’s 126,726-row public array, built on Bai’s construction (CC BY 4.0). https://doi.org/10.5281/zenodo.24060956 https://doi.org/10.5281/zenodo.23787055 tabu repair. |
| 4, 47, 10 | 43,789 | 43,787 | Kianoosh Shokri, Lucia Moura and Brett Stevens 2025 (the ingredient CA(43921; 4, 61, 11), arXiv:2510.13122v2 and v3 Theorem 5.1), Bai XunDi (the derivation). Parent https://zenodo.org/records/23787055/files/arrays_t4.zip::arrays/CA_43919_4_61_10.txt. column deletion + pruning + tabu repair. |
| 4, 48, 10 | 43,899 | 43,853 | Kianoosh Shokri, Lucia Moura and Brett Stevens 2025 (the ingredient CA(43921; 4, 61, 11), arXiv:2510.13122v2 and v3 Theorem 5.1), Bai XunDi (the derivation). Parent https://zenodo.org/records/23787055/files/arrays_t4.zip::arrays/CA_43919_4_61_10.txt. column deletion + pruning + tabu repair. |
| 4, 49, 10 | 43,899 | 43,854 | Kianoosh Shokri, Lucia Moura and Brett Stevens 2025 (the ingredient CA(43921; 4, 61, 11), arXiv:2510.13122v2 and v3 Theorem 5.1), Bai XunDi (the derivation). Parent https://zenodo.org/records/23787055/files/arrays_t4.zip::arrays/CA_43919_4_61_10.txt. column deletion + pruning + tabu repair. |
| 4, 53, 10 | 43,919 | 43,891 | Kianoosh Shokri, Lucia Moura and Brett Stevens 2025 (the ingredient CA(43921; 4, 61, 11), arXiv:2510.13122v2 and v3 Theorem 5.1), Bai XunDi (the derivation). Parent https://zenodo.org/records/23787055/files/arrays_t4.zip::arrays/CA_43919_4_61_10.txt. column deletion + pruning + tabu repair. |
| 5, 11, 6 | 24,579 | 21,810 | Craig Vander Galien, independent AGL9+2-PGL25 starter-orbit development. |
| 5, 12, 6 | 27,063 | 25,278 | Craig Vander Galien, independent PSL11-C3wrC2 starter-orbit development. |
| 5, 17, 6 | 37,184 | 34,336 | Craig Vander Galien, independent AGL17-PGL25 starter-orbit development. |
| 6, 10, 6 | 130,491 | 124,920 | Craig Vander Galien, independent PSL8+1-PSL25 starter-orbit development. |
| 6, 12, 6 | 178,227 | 161,370 | Craig Vander Galien, independent PGL11-PSL25 starter-orbit development. |
| 7, 20, 2 | 906 | 705 | Christopher Smolen. Parent table/arrays/CA_592_7_19_2.txt. https://github.com/chrispbsmolen/ca-tools/tree/main/submissions/smolen-2026-12-t7-signed-orbit/programs tabu repair. |
| 7, 21, 2 | 906 | 780 | Christopher Smolen. Parent table/arrays/CA_592_7_19_2.txt. https://github.com/chrispbsmolen/ca-tools/tree/main/submissions/smolen-2026-12-t7-signed-orbit/programs compatible row pairs with a protected witness for each tuple. |
| 7, 22, 2 | 906 | 834 | Christopher Smolen. Parent table/arrays/CA_592_7_19_2.txt. https://github.com/chrispbsmolen/ca-tools/tree/main/submissions/smolen-2026-12-t7-signed-orbit/programs tabu repair. |
| 7, 24, 2 | 4,048 | 932 | Willy Nilsson. Parent table/arrays/CA_906_7_23_2.txt. Extend Nilsson’s 23-column array, repair, and project to 24 columns. |
| 7, 25, 2 | 4,600 | 979 | Willy Nilsson. Parent table/arrays/CA_906_7_23_2.txt. column deletion + pruning + tabu repair. |
| 7, 26, 2 | 5,200 | 1,027 | Willy Nilsson. Parent table/arrays/CA_906_7_23_2.txt. column deletion + pruning + tabu repair. |
| 7, 27, 2 | 5,850 | 1,072 | Willy Nilsson. Parent table/arrays/CA_906_7_23_2.txt. column deletion + pruning + tabu repair. |
| 7, 28, 2 | 6,552 | 1,178 | Willy Nilsson. Parent table/arrays/CA_906_7_23_2.txt. column extension + hole repair. |
| 7, 29, 2 | 7,308 | 1,222 | Willy Nilsson. Parent table/arrays/CA_906_7_23_2.txt. column extension + hole repair. |
| 8, 18, 2 | 1,462 | 1,398 | Willy Nilsson. Parent table/arrays/CA_1462_8_19_2.txt. The search projected a 1,447-row intermediate; replay uses Nilsson’s 1,462-row original directly. The best one-column projection and pruning gave 1,449 rows. column deletion + pruning + tabu repair. |
| 8, 20, 2 | 2,003 | 1,580 | Willy Nilsson. Parent table/arrays/CA_1462_8_19_2.txt. tabu repair. |
| 8, 21, 2 | 2,003 | 1,705 | Willy Nilsson. Parent table/arrays/CA_1462_8_19_2.txt. tabu repair. |
| 8, 22, 2 | 2,003 | 1,906 | Willy Nilsson. Parent table/arrays/CA_1462_8_19_2.txt. column extension + hole repair. |
| 8, 23, 2 | 2,003 | 1,982 | Willy Nilsson. Parent table/arrays/CA_2003_8_23_2.txt. tabu repair. |
| 8, 24, 2 | 12,650 | 2,160 | Willy Nilsson. Parent table/arrays/CA_2003_8_23_2.txt. column extension + hole repair. |
| 8, 25, 2 | 14,950 | 2,288 | Willy Nilsson. Parent table/arrays/CA_2003_8_23_2.txt. column extension + hole repair. |
| 8, 26, 2 | 17,550 | 2,413 | Willy Nilsson. Parent table/arrays/CA_2003_8_23_2.txt. column extension + hole repair. |
| 8, 27, 2 | 20,475 | 2,523 | Willy Nilsson. Parent table/arrays/CA_2003_8_23_2.txt. column extension + hole repair. |
| 8, 28, 2 | 23,751 | 2,624 | Willy Nilsson. Parent table/arrays/CA_2003_8_23_2.txt. column extension + hole repair. |
| 8, 29, 2 | 27,405 | 2,725 | Willy Nilsson. Parent table/arrays/CA_2003_8_23_2.txt. column extension + hole repair. |
| 8, 30, 2 | 31,465 | 2,822 | Willy Nilsson. Parent table/arrays/CA_2003_8_23_2.txt. column extension + hole repair. |
| 8, 31, 2 | 35,960 | 2,918 | Willy Nilsson. Parent table/arrays/CA_2003_8_23_2.txt. column extension + hole repair. |
| 9, 18, 2 | 3,284 | 2,868 | Willy Nilsson. Parent table/arrays/CA_2558_9_17_2.txt. compatible row pairs with a protected witness for each tuple. |
| 9, 19, 2 | 3,284 | 3,231 | Willy Nilsson. Parent table/arrays/CA_3284_9_19_2.txt. compatible row pairs with a protected witness for each tuple. |
| 9, 22, 2 | 4,192 | 4,117 | Willy Nilsson. Parent table/arrays/CA_3284_9_19_2.txt. column extension + hole repair. |
| 9, 23, 2 | 4,192 | 4,191 | Willy Nilsson. Parent table/arrays/CA_4192_9_23_2.txt. Parent pruning floor 4,192. A one-cell edit and row deletion replace two rows with one. tabu repair. |
| 9, 24, 2 | 21,252 | 4,542 | Willy Nilsson. Parent table/arrays/CA_4192_9_23_2.txt. column extension + hole repair. |
| 9, 25, 2 | 25,300 | 4,873 | Willy Nilsson. Parent table/arrays/CA_4192_9_23_2.txt. column extension + hole repair. |
| 9, 26, 2 | 29,900 | 5,136 | Willy Nilsson. Parent table/arrays/CA_4192_9_23_2.txt. column extension + hole repair. |
| 9, 27, 2 | 35,100 | 5,399 | Willy Nilsson. Parent table/arrays/CA_4192_9_23_2.txt. column extension + hole repair. |
| 9, 28, 2 | 40,950 | 5,645 | Willy Nilsson. Parent table/arrays/CA_4192_9_23_2.txt. column extension + hole repair. |
| 10, 17, 2 | 4,937 | 4,897 | Willy Nilsson. Parent table/arrays/CA_4937_10_17_2.txt. compatible row pairs with a protected witness for each tuple. |
| 10, 18, 2 | 6,235 | 5,664 | Willy Nilsson. Parent table/arrays/CA_4937_10_17_2.txt. compatible row pairs with a protected witness for each tuple. |
| 10, 22, 2 | 33,649 | 8,497 | Willy Nilsson. Parent table/arrays/CA_6235_10_19_2.txt. column extension + hole repair. |
| 10, 23, 2 | 42,504 | 9,222 | Willy Nilsson. Parent table/arrays/CA_6235_10_19_2.txt. column extension + hole repair. |
| 10, 24, 2 | 53,130 | 9,868 | Willy Nilsson. Parent table/arrays/CA_6235_10_19_2.txt. column extension + hole repair. |

AI tools used: yes

Credit: Craig Vander Galien

License: CC BY 4.0 for the submitted arrays and families.
