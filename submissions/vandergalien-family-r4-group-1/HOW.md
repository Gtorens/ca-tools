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
| CA_19678_3_28_25.txt | K. A. Bush and R. C. Bose. Root: Bush_27_3. |  |
| CA_14384_4_11_10.txt | K. A. Bush and R. C. Bose. Root: Bush_11_4. |  |
| CA_219841_6_16_6.txt | Bai XunDi (doi:10.5281/zenodo.23787055 arrays_t6.zip/CA_232255_6_16_6.txt; beats T. N. Sitjar live 232,101). Root: CA_232255_6_16_6.txt. | The beaten table incumbent was T. N. Sitjar at 232101 rows. The canonical root SHA-256 is 27279147fe9fdd43db7e472f7dbee883590bfb7537530ee613b259931065beff. Sitjar’s incumbent is listed in doi:10.5281/zenodo.24141927. |
| CA_320761_5_20_10.txt | Bai XunDi (Theorem 6.2 two-row Singer CPHF, doi:10.5281/zenodo.24054350). Root: Bai T(rho,tau), GF(11), generator seed 7334. | The two Singer row spaces share a three-dimensional subspace (Bai, Theorem 6.2). The root has 320,771 rows before projection and fusion. The projected and fused pruning floor is 320,769 rows. |
| CA_320758_5_19_10.txt | Bai XunDi (Theorem 6.2 two-row Singer CPHF, doi:10.5281/zenodo.24054350). Root: Bai T(rho,tau), GF(11), generator seed 8992. | The two Singer row spaces share a three-dimensional subspace (Bai, Theorem 6.2). The root has 320,771 rows before projection and fusion. The projected and fused pruning floor is 320,767 rows. |
| CA_307008_5_18_10.txt | Bai XunDi (doi:10.5281/zenodo.23787055 arrays_t5.zip/CA_307461_5_18_11.txt; beats T. N. Sitjar live 307,356). Root: CA_307461_5_18_11.txt. | The beaten table incumbent was T. N. Sitjar at 307356 rows. The canonical root SHA-256 is f614c1b4d72d29e83fc1d92e41375165f277526d943da8a91b5fc7f8497117d1. Sitjar’s incumbent is listed in doi:10.5281/zenodo.24141927. |
| CA_305843_5_16_10.txt | Bai XunDi (doi:10.5281/zenodo.23787055 arrays_t5.zip/CA_307433_5_18_10.txt; beats T. N. Sitjar live 307,024). Root: CA_307433_5_18_10.txt. | The beaten table incumbent was T. N. Sitjar at 307024 rows. The canonical root SHA-256 is 81a171538a3ec44b42e343f162eef9b7bd566bd057efe566a6aaa2470398374d. Sitjar’s incumbent is listed in doi:10.5281/zenodo.24141927. |
| CA_279464_4_22_20.txt | K. A. Bush and R. C. Bose. Root: Bush_23_4. |  |
| CA_369355_5_14_12.txt | K. A. Bush and R. C. Bose. Root: Bush_13_5. |  |
| CA_368605_5_13_12.txt | K. A. Bush and R. C. Bose. Root: Bush_13_5. |  |
| CA_279359_4_21_20.txt | K. A. Bush and R. C. Bose. Root: Bush_23_4. |  |
| CA_6907_5_45_4.txt | Anthony Flowers. Root: CA_6921_5_45_4.txt. |  |
| CA_365726_5_11_12.txt | K. A. Bush and R. C. Bose. Root: Bush_13_5. |  |
| CA_6832_5_44_4.txt | Anthony Flowers. Root: CA_6842_5_44_4.txt. |  |
| CA_65532_4_17_15.txt | K. A. Bush and R. C. Bose. Root: Bush_16_4. |  |
| CA_157880_5_12_10.txt | K. A. Bush and R. C. Bose. Root: Bush_11_5. |  |
| CA_6517_5_39_4.txt | Anthony Flowers. Root: CA_6529_5_39_4.txt. |  |
| CA_64735_4_15_14.txt | K. A. Bush and R. C. Bose. Root: Bush_16_4. |  |
| CA_8173_3_197_15.txt | C. J. Colbourn, C. Ingalls, J. Jedwab, M. Saaltink, K. W. Smith and B. Stevens (2024); T. N. Sitjar (array). Root: CA_8176_3_258_16.txt.gz. |  |
| CA_580_6_47_2.txt | Wagner, Kampel and Simos (2021). Root: CA_586_6_48_2.txt. | Projection and pruning remove 5 rows. Repair removes a further 1 rows. |
| CA_2096_5_57_3.txt | Anthony Flowers. Root: CA_2098_5_57_3.txt. |  |
| CA_2053_5_52_3.txt | Anthony Flowers. Root: CA_2055_5_52_3.txt. |  |
| CA_5628_5_31_4.txt | Anthony Flowers. Root: CA_5655_5_31_4.txt. |  |
| CA_5504_5_30_4.txt | Anthony Flowers. Root: CA_5527_5_30_4.txt. |  |
| CA_1925_5_49_3.txt | Anthony Flowers. Root: CA_1930_5_49_3.txt. |  |
| CA_584_6_48_2.txt | Wagner, Kampel and Simos (2021). Root: CA_599_6_50_2.txt. | Projection and pruning remove 13 rows. Repair removes a further 2 rows. |
| CA_1911_5_47_3.txt | Anthony Flowers. Root: CA_1915_5_47_3.txt. |  |
| CA_572_6_46_2.txt | Wagner, Kampel and Simos (2021). Root: CA_581_6_47_2.txt. | Projection and pruning remove 8 rows. Repair removes a further 1 rows. |
| CA_551_6_43_2.txt | Wagner, Kampel and Simos (2021). Root: CA_566_6_45_2.txt. | Projection and pruning remove 13 rows. Repair removes a further 2 rows. |
| CA_1703_5_38_3.txt | Anthony Flowers. Root: CA_1710_5_38_3.txt. |  |
| CA_526_6_40_2.txt | Wagner, Kampel and Simos (2021). Root: CA_527_6_40_2.txt. | Projection and pruning remove 0 rows. Repair removes a further 1 rows. |
| CA_1667_5_36_3.txt | Anthony Flowers. Root: CA_1677_5_36_3.txt. |  |
| CA_485_6_35_2.txt | Wagner, Kampel and Simos (2021). Root: CA_487_6_35_2.txt. | Projection and pruning remove 0 rows. Repair removes a further 2 rows. |
| CA_1651_5_35_3.txt | Anthony Flowers. Root: CA_1660_5_35_3.txt. |  |
| CA_1454_3_89_8.txt | Christopher Smolen (Raaphorst-Moura-Stevens LFSR). Root: CA_1457_3_91_9.txt. |  |
