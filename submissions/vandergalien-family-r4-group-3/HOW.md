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
| CA_2658_3_121_10.txt | Christopher Smolen (Raaphorst-Moura-Stevens LFSR array). Root: CA_2661_3_133_11.txt. |  |
| CA_8099_3_48_14.txt | C. J. Colbourn, C. Ingalls, J. Jedwab, M. Saaltink, K. W. Smith & B. Stevens (2024); T. N. Sitjar (explicit array). Root: CA_8176_3_258_16.txt.gz. |  |
| CA_8122_3_50_14.txt | C. J. Colbourn, C. Ingalls, J. Jedwab, M. Saaltink, K. W. Smith & B. Stevens (2024); T. N. Sitjar (explicit array). Root: CA_8176_3_258_16.txt.gz. |  |
| CA_8126_3_62_14.txt | C. J. Colbourn, C. Ingalls, J. Jedwab, M. Saaltink, K. W. Smith & B. Stevens (2024); T. N. Sitjar (explicit array). Root: CA_8176_3_258_16.txt.gz. |  |
| CA_8127_3_63_14.txt | C. J. Colbourn, C. Ingalls, J. Jedwab, M. Saaltink, K. W. Smith & B. Stevens (2024); T. N. Sitjar (explicit array). Root: CA_8176_3_258_16.txt.gz. |  |
| CA_8128_3_64_14.txt | C. J. Colbourn, C. Ingalls, J. Jedwab, M. Saaltink, K. W. Smith & B. Stevens (2024); T. N. Sitjar (explicit array). Root: CA_8176_3_258_16.txt.gz. |  |
| CA_8137_3_66_14.txt | C. J. Colbourn, C. Ingalls, J. Jedwab, M. Saaltink, K. W. Smith & B. Stevens (2024); T. N. Sitjar (explicit array). Root: CA_8176_3_258_16.txt.gz. |  |
| CA_8140_3_78_14.txt | C. J. Colbourn, C. Ingalls, J. Jedwab, M. Saaltink, K. W. Smith & B. Stevens (2024); T. N. Sitjar (explicit array). Root: CA_8176_3_258_16.txt.gz. |  |
| CA_8148_3_120_14.txt | C. J. Colbourn, C. Ingalls, J. Jedwab, M. Saaltink, K. W. Smith & B. Stevens (2024); T. N. Sitjar (explicit array). Root: CA_8176_3_258_16.txt.gz. |  |
| CA_8168_3_147_14.txt | C. J. Colbourn, C. Ingalls, J. Jedwab, M. Saaltink, K. W. Smith & B. Stevens (2024); T. N. Sitjar (explicit array). Root: CA_8176_3_258_16.txt.gz. |  |
| CA_8169_3_184_14.txt | C. J. Colbourn, C. Ingalls, J. Jedwab, M. Saaltink, K. W. Smith & B. Stevens (2024); T. N. Sitjar (explicit array). Root: CA_8176_3_258_16.txt.gz. |  |
| CA_8170_3_218_14.txt | C. J. Colbourn, C. Ingalls, J. Jedwab, M. Saaltink, K. W. Smith & B. Stevens (2024); T. N. Sitjar (explicit array). Root: CA_8176_3_258_16.txt.gz. |  |
| CA_56744_4_23_12.txt | T. N. Sitjar (tns-research v1.9, doi:10.5281/zenodo.24141927); Bai XunDi (doi:10.5281/zenodo.23787055). Root: CA_56755_4_27_12.txt.gz. |  |
| CA_65140_4_17_14.txt | K. A. Bush (1952) & R. C. Bose (1938) (algebraic field OA). Root: Bush_16_4. |  |
| CA_126719_4_25_14.txt | T. N. Sitjar (tns-research v1.8, doi:10.5281/zenodo.24060956); Bai XunDi (doi:10.5281/zenodo.23787055). Root: CA_126935_4_25_14.txt. |  The canonical root SHA-256 is 792673e1e45d52f66fa7d78f9034c53d007d42a04eee2cf9064ca0e6b8fc16b7. |
| CA_129239_4_9_18.txt | K. A. Bush (1952) & R. C. Bose (1938) (algebraic field OA). Root: Bush_19_5 (family witness 99a2fa3e72f8). |  |
| CA_275086_4_10_21.txt | K. A. Bush (1952) & R. C. Bose (1938) (algebraic field OA). Root: Bush_23_4 (family witness cd968d3fb7a2). |  |
| CA_276638_4_11_21.txt | K. A. Bush (1952) & R. C. Bose (1938) (algebraic field OA). Root: Bush_23_4 (family witness cd968d3fb7a2). |  |
| CA_277541_4_8_22.txt | K. A. Bush (1952) & R. C. Bose (1938) (algebraic field OA). Root: Bush_23_4. |  |
| CA_388100_4_8_24.txt | K. A. Bush (1952) & R. C. Bose (1938) (algebraic field OA). Root: Bush_25_4. |  |
| CA_389476_4_9_24.txt | K. A. Bush (1952) & R. C. Bose (1938) (algebraic field OA). Root: Bush_25_4. |  |
| CA_6560_5_40_4.txt | Anthony Flowers (Syndicate-Sovereign-Ai-Systems). Root: CA_6575_5_40_4.txt. |  |
| CA_6633_5_41_4.txt | Anthony Flowers (Syndicate-Sovereign-Ai-Systems). Root: CA_6642_5_41_4.txt. |  |
| CA_6665_5_42_4.txt | Anthony Flowers (Syndicate-Sovereign-Ai-Systems). Root: CA_6679_5_42_4.txt. |  |
| CA_304772_5_15_10.txt | Bai XunDi (doi:10.5281/zenodo.23787055 arrays_t5.zip); beats live incumbent T. N. Sitjar (306,455, v1.9). Root: CA_307433_5_18_10.txt. | The beaten table incumbent was T. N. Sitjar at 306455 rows. The canonical root SHA-256 is 81a171538a3ec44b42e343f162eef9b7bd566bd057efe566a6aaa2470398374d. Sitjar’s incumbent is listed in doi:10.5281/zenodo.24141927. |
| CA_306636_5_17_10.txt | Bai XunDi (doi:10.5281/zenodo.23787055 arrays_t5.zip); beats live incumbent T. N. Sitjar (307,215, v1.9). Root: CA_307461_5_18_11.txt. | The beaten table incumbent was T. N. Sitjar at 307215 rows. The canonical root SHA-256 is f614c1b4d72d29e83fc1d92e41375165f277526d943da8a91b5fc7f8497117d1. Sitjar’s incumbent is listed in doi:10.5281/zenodo.24141927. |

Twelve additional witnesses develop independent group-orbit starters. For each run `python3 orbit_rebuild.py recipes/NAME.recipe.json /tmp/NAME.txt`. The recipe lists every generator, starter and deleted sorted-row index.
