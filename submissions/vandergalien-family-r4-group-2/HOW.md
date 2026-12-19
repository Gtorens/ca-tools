# Rebuilding the covering arrays

AI tools used: yes

Construction: See the construction column of claims.csv for each row replacement, projection, or fusion.

Built from: The table below identifies the original source of each matrix. Craig Vander Galien carried out the reported reductions.

Program: From this submission directory run the following command for any family recipe. Supply the ca-tools checkout and a directory containing any named external parent from the Bai or Sitjar deposit. The script constructs the algebraic root or opens the contributor's matrix, projects it, copies indexed root rows and inserts edited rows. It verifies the final text SHA-256. Python 3 and NumPy are required.

```sh
python3 replay.py recipes/NAME.json /path/to/ca-tools /path/to/external-parents /tmp/NAME.txt
```

For a compressed parent, use `gunzip -c NAME.txt.gz > NAME.txt` to inspect its canonical text. The replay script reads the compressed table parent directly. For external archives, extract the named plain-text matrix into the external-parents directory.

| Witness | Published or algebraic root | Reduction details |
|---|---|---|
| CA_18023_3_27_24.txt | Justus Jeserigk. Root: CA_18625_3_27_25.txt.gz. |  |
| CA_8118_3_49_14.txt | Colbourn, Ingalls, Jedwab, Saaltink, Smith & Stevens 2024 (construction); T. N. Sitjar (array). Root: CA_8176_3_258_16.txt.gz. |  |
| CA_8125_3_55_14.txt | Colbourn, Ingalls, Jedwab, Saaltink, Smith & Stevens 2024 (construction); T. N. Sitjar (array). Root: CA_8176_3_258_16.txt.gz. |  |
| CA_237_3_85_4.txt | Christophe Duvillard (extending Shokri & Moura 2025 / Bai XunDi CA_232_3_84_4.txt). Root: CA_245_3_86_4.txt. |  |
| CA_8171_3_245_14.txt | Colbourn, Ingalls, Jedwab, Saaltink, Smith & Stevens 2024 (construction); T. N. Sitjar (array). Root: CA_8176_3_258_16.txt.gz. |  |
| CA_14239_4_10_10.txt | K. A. Bush; R. C. Bose (field orthogonal array). Root: Bush_11_4. |  |
| CA_390100_4_10_24.txt | K. A. Bush; R. C. Bose (field orthogonal array). Root: Bush_25_4. |  |
| CA_64899_4_16_14.txt | K. A. Bush; R. C. Bose (field orthogonal array). Root: Bush_16_4. |  |
| CA_130318_4_20_18.txt | K. A. Bush; R. C. Bose (field orthogonal array). Root: Bush_19_4. |  |
| CA_390622_4_24_24.txt | K. A. Bush; R. C. Bose (field orthogonal array). Root: Bush_25_4. |  |
| CA_390599_4_25_23.txt | K. A. Bush; R. C. Bose (field orthogonal array). Root: Bush_25_4. |  |
| CA_362615_5_10_12.txt | K. A. Bush; R. C. Bose (field orthogonal array). Root: Bush_13_5. |  |
| CA_156793_5_11_10.txt | K. A. Bush; R. C. Bose (field orthogonal array). Root: Bush_11_5. |  |
| CA_367303_5_12_12.txt | K. A. Bush; R. C. Bose (field orthogonal array). Root: Bush_13_5. |  |
| CA_5706_5_32_4.txt | Anthony Flowers. Root: CA_5731_5_32_4.txt. |  |
| CA_5838_5_33_4.txt | Anthony Flowers. Root: CA_5855_5_33_4.txt. |  |
| CA_5947_5_34_4.txt | Anthony Flowers. Root: CA_5970_5_34_4.txt. |  |
| CA_6791_5_43_4.txt | Anthony Flowers. Root: CA_6805_5_43_4.txt. | One row of the Flowers array prunes directly. Repair removes another 13 rows below the 6,804-row pruning floor. |
| CA_1892_5_46_3.txt | Anthony Flowers. Root: CA_1896_5_46_3.txt. |  |
| CA_1914_5_48_3.txt | Anthony Flowers. Root: CA_1917_5_48_3.txt. |  |
| CA_1943_5_50_3.txt | Anthony Flowers. Root: CA_1949_5_50_3.txt. |  |
| CA_2040_5_51_3.txt | Anthony Flowers. Root: CA_2044_5_51_3.txt. |  |
| CA_2061_5_53_3.txt | Anthony Flowers. Root: CA_2064_5_53_3.txt. |  |
| CA_2070_5_54_3.txt | Anthony Flowers. Root: CA_2072_5_54_3.txt. |  |
| CA_2080_5_55_3.txt | Anthony Flowers. Root: CA_2083_5_55_3.txt. |  |
| CA_2088_5_56_3.txt | Anthony Flowers. Root: CA_2090_5_56_3.txt. |  |
| CA_371_6_25_2.txt | Michael Kuwahara. Root: CA_372_6_25_2.txt. |  |
| CA_457_6_32_2.txt | Christophe Duvillard (extending C. Smolen CA_436_6_31_2.txt). Root: CA_458_6_32_2.txt. |  |
| CA_468_6_33_2.txt | Wagner, Kampel and Simos 2021. Root: CA_470_6_33_2.txt. | Projection and pruning remove 0 rows. Repair removes a further 2 rows. |
| CA_477_6_34_2.txt | Wagner, Kampel and Simos 2021. Root: CA_487_6_35_2.txt. | Projection and pruning remove 8 rows. Repair removes a further 2 rows. |
| CA_493_6_36_2.txt | Wagner, Kampel and Simos 2021. Root: CA_495_6_36_2.txt. | Projection and pruning remove 0 rows. Repair removes a further 2 rows. |
| CA_502_6_37_2.txt | Wagner, Kampel and Simos 2021. Root: CA_518_6_39_2.txt. | Projection and pruning remove 12 rows. Repair removes a further 4 rows. |
| CA_510_6_38_2.txt | Wagner, Kampel and Simos 2021. Root: CA_527_6_40_2.txt. | Projection and pruning remove 15 rows. Repair removes a further 2 rows. |
| CA_559_6_44_2.txt | Wagner, Kampel and Simos 2021. Root: CA_573_6_46_2.txt. | Projection and pruning remove 12 rows. Repair removes a further 2 rows. |
