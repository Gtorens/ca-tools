# Family round five

Construction: Per-witness methods, including punctured finite-field orbits and symbol reassignment, appear below.
Built from: Each entry names its field construction, array or certificate and credits the authors.
Program: The replay directory contains the construction routines and the recorded generator matrices, random seeds and parameters. From this submission directory run the following with Python 3, NumPy and a C++17 compiler on Linux. Replace MATRIX.txt with a filename listed below.

    sh replay/build.sh
    python3 replay/rebuild.py MATRIX.txt /tmp/MATRIX.txt

The program finds table ingredients in this ca-tools checkout and checks the rebuilt SHA-256. For the conditioned Bai XunDi archive parent, extract arrays/CA_307461_5_18_11.txt from arrays_t5.zip in doi:10.5281/zenodo.23787055 and set CA_ARCHIVE_PARENT to its extracted path.

AI tools used: yes

The files contain one row per line with space-separated symbols. Run the upstream submission checker from the repository root. Compare the SHA-256 of each matrix with the digest below.

## CA_24128_3_53_20.txt

rank-partitioned CPHF with punctured orbit completion.

S. Raaphorst, L. Moura and B. Stevens (GF(23) reciprocal planes). Parent: Reciprocal projective planes over GF(23). S. Raaphorst, L. Moura and B. Stevens. Reciprocal projective planes over GF(23). Each column subset is assigned to a full-rank block before symbol erasure and repair. Cyclic group order 2, finite field order 23.

SHA-256: ff745364da303010f1d52b0339978870f4f8f61297a277a6b2095fe553ca858f

## CA_29442_3_37_24.txt

projective column extension and residual completion of heterogeneous field blocks.

K. A. Bush and R. C. Bose; G. B. Sherwood, S. S. Martirosyan and C. J. Colbourn. Parent: Heterogeneous blocks (GF(25) + GF(8)xGF(3)). K. A. Bush and R. C. Bose; Sherwood, Martirosyan and Colbourn, covering perfect hash families. Round-five heterogeneous generator 7bc717a25a23209e5888275beb195c0e57b6e101b9a99ccf60d6bb69b9b65cce.

SHA-256: b16cf6d57f3956fd9208bbdc8992865b84607c66020701b04ec1cac5b6530e92

## CA_22808_3_30_22.txt

projective column extension and residual completion of heterogeneous field blocks.

K. A. Bush and R. C. Bose; G. B. Sherwood, S. S. Martirosyan and C. J. Colbourn. Parent: Heterogeneous blocks (GF(23) + GF(2)xGF(11)). K. A. Bush and R. C. Bose; Sherwood, Martirosyan and Colbourn, covering perfect hash families. Round-five heterogeneous generator 6d4883a352d90fcf6e2f1c5c1ea1fdeb089e37ae22c41ed856ce2dbff7d59dbc.

SHA-256: e26480578ace067c1933ff85da7d339e951d260b23b1f06a6eb6d126e86185b0

## CA_28357_4_14_12.txt

nonuniform symbol erasure and tuple reassignment on an ingredient.

K. A. Bush and R. C. Bose (Bush/Bose OA over GF(13); matrix file CA_28561_4_14_13.txt supplied by Christopher Smolen). Parent: CA_28561_4_14_13.txt. Ingredient SHA-256 c53d51e5b7128cd4b6929bf7916d6fe5013328a7ad3ebbe921e8ebffc9674c8c. The uniform column map retained 28561 essential rows. The repaired array has 18045 rows absent from that image.

SHA-256: 96a21349000a35a0cf38a4e121a1b3062efeb84601126f3d2469ab2a21e9dbe6

## CA_15581_3_25_23.txt

nonuniform symbol erasure and tuple reassignment on an ingredient.

K. A. Bush and R. C. Bose (Bush/Bose OA over GF(25); matrix file CA_15625_3_26_25.txt.gz supplied by Christopher Smolen). Parent: CA_15625_3_26_25.txt.gz. Ingredient SHA-256 c8b9c07aa822dd40d39ead67492473f27d268d5a1c29afdd2e0893abf348f287. The uniform column map retained 15625 essential rows. The repaired array has 13345 rows absent from that image.

SHA-256: 05a65e01b6f7d7ff1c2a9f05134c779cd5c9e67f2f17a04dc39f6e3e58c68091

Read the compressed table parent with gunzip -c table/arrays/CA_15625_3_26_25.txt.gz.

## CA_19536_3_28_23.txt

targeted completion of punctured finite-field orbits.

K. A. Bush and R. C. Bose. Parent: Bush_27_3 (GF(27) poly). K. A. Bush and R. C. Bose. poly field generators over GF(27). Cyclic group order 1, finite field order 27.

SHA-256: 97ef417b42258b08ab2a612079ec15d35a68cf8425bcea30193ab42cca4a7581

## CA_12156_3_24_22.txt

nonuniform symbol erasure and tuple reassignment on an ingredient.

K. A. Bush and R. C. Bose (Bush/Bose OA over GF(23); matrix file CA_12167_3_24_23.txt supplied by Christopher Smolen). Parent: CA_12167_3_24_23.txt. Ingredient SHA-256 f704b3788d64c43bd61b1e2751afba41d478c0914c519abf4e049c6b5f66b65f. The uniform column map retained 12167 essential rows. The repaired array has 7710 rows absent from that image.

SHA-256: 17bf6be9a2ac2cd5931b4c9dd58b68ba796a594efbf7a621dda9a983a3debcfe

## CA_12150_3_19_22.txt

nonuniform symbol erasure and tuple reassignment on an ingredient.

K. A. Bush and R. C. Bose (Bush/Bose OA over GF(23); matrix file CA_12167_3_24_23.txt supplied by Christopher Smolen). Parent: CA_12167_3_24_23.txt. Ingredient SHA-256 f704b3788d64c43bd61b1e2751afba41d478c0914c519abf4e049c6b5f66b65f. The uniform column map retained 12167 essential rows. The repaired array has 6716 rows absent from that image.

SHA-256: 8468a584893c70bcd820cd7691b8efdd1c1ec62f7621f3a375d3f8941c43c9f3

## CA_15562_3_12_24.txt

nonuniform symbol erasure and tuple reassignment on an ingredient.

K. A. Bush and R. C. Bose (Bush/Bose OA over GF(25); matrix file CA_15625_3_26_25.txt.gz supplied by Christopher Smolen). Parent: CA_15625_3_26_25.txt.gz. Ingredient SHA-256 c8b9c07aa822dd40d39ead67492473f27d268d5a1c29afdd2e0893abf348f287. The uniform column map retained 15625 essential rows. The repaired array has 5796 rows absent from that image.

SHA-256: f50ab207e0445ea8913cff6a24df6b0ce9a01d7da915be49c569d8bbbc7f2dc5

Read the compressed table parent with gunzip -c table/arrays/CA_15625_3_26_25.txt.gz.

## CA_12128_3_14_22.txt

nonuniform symbol erasure and tuple reassignment on an ingredient.

K. A. Bush and R. C. Bose (Bush/Bose OA over GF(23); matrix file CA_12167_3_24_23.txt supplied by Christopher Smolen). Parent: CA_12167_3_24_23.txt. Ingredient SHA-256 f704b3788d64c43bd61b1e2751afba41d478c0914c519abf4e049c6b5f66b65f. The uniform column map retained 12167 essential rows. The repaired array has 5415 rows absent from that image.

SHA-256: 869c0a37c072c09229ca7770335a74c8b1f9e0bcd634b035ad1fb34df706f4ff

## CA_12073_3_10_22.txt

nonuniform symbol erasure and tuple reassignment on an ingredient.

K. A. Bush and R. C. Bose (Bush/Bose OA over GF(23); matrix file CA_12167_3_24_23.txt supplied by Christopher Smolen). Parent: CA_12167_3_24_23.txt. Ingredient SHA-256 f704b3788d64c43bd61b1e2751afba41d478c0914c519abf4e049c6b5f66b65f. The uniform column map retained 12167 essential rows. The repaired array has 4074 rows absent from that image.

SHA-256: 9313f9c422755c499c6ec5124c3d7db19fa14bcfc1b76200bb957edeae209a19

## CA_12006_3_8_22.txt

nonuniform symbol erasure and tuple reassignment on an ingredient.

K. A. Bush and R. C. Bose (Bush/Bose OA over GF(23); matrix file CA_12167_3_24_23.txt supplied by Christopher Smolen). Parent: CA_12167_3_24_23.txt. Ingredient SHA-256 f704b3788d64c43bd61b1e2751afba41d478c0914c519abf4e049c6b5f66b65f. The uniform column map retained 12166 essential rows. The repaired array has 3335 rows absent from that image.

SHA-256: 01da3c0afaabd2a9adcc1f0faed75ed26be4064d7a02678e4033ec418a5d0347

## CA_24178_3_52_22.txt

targeted completion of punctured finite-field orbits.

S. Raaphorst, L. Moura and B. Stevens. Parent: RMS_inv_GF(23) (t=3). S. Raaphorst, L. Moura and B. Stevens. inverse field generators over GF(23). Cyclic group order 22, finite field order 23.

SHA-256: 0604c981eb55ad1400ee070cad732827a4bab2b62531f1af110cd62a1b71d60d

## CA_390552_4_22_24.txt

targeted completion of punctured finite-field orbits.

K. A. Bush and R. C. Bose. Parent: Bush_25_4 (GF(25) poly). K. A. Bush and R. C. Bose. poly field generators over GF(25). Cyclic group order 24, finite field order 25.

SHA-256: d03f85b9f19ec4ea9b9104da6153b2032121adaa84878c9fac4a3499b5e7aa79

## CA_390504_4_20_24.txt

targeted completion of punctured finite-field orbits.

K. A. Bush and R. C. Bose. Parent: Bush_25_4 (GF(25) poly). K. A. Bush and R. C. Bose. poly field generators over GF(25). Cyclic group order 24, finite field order 25.

SHA-256: d28e5e67631e13a83f285bb9d984be4686b91a46b1ecb1c8b9d6d8f4a05ed0c4

## CA_390432_4_18_24.txt

targeted completion of punctured finite-field orbits.

K. A. Bush and R. C. Bose. Parent: Bush_25_4 (GF(25) poly). K. A. Bush and R. C. Bose. poly field generators over GF(25). Cyclic group order 24, finite field order 25.

SHA-256: 728f209e4de1d2c9340d84ae0dfefb6d8f9c88c9a6b7628a23a291eaefde6e90

## CA_279708_4_19_22.txt

targeted completion of punctured finite-field orbits.

K. A. Bush and R. C. Bose. Parent: Bush_23_4 (GF(23) poly). K. A. Bush and R. C. Bose. poly field generators over GF(23). Cyclic group order 22, finite field order 23.

SHA-256: f012aa6fc54c1ff7b75557080dc07b00a3e8b3d74e3c07a81891997f4954cf3f

## CA_130695_4_26_15.txt

rank-partitioned CPHF with punctured orbit completion.

Bai XunDi (Theorem 6.2 two-row Singer CPHF over GF(16), doi:10.5281/zenodo.24054350). Parent: Two Singer orbits over GF(16).

SHA-256: e105102e99674478a0b6751169dbbed704eb928ca949c42fe48313232e7ff782

## CA_27558_4_9_12.txt

targeted completion of punctured finite-field orbits.

K. A. Bush and R. C. Bose. Parent: Bush_13_4 (GF(13) poly). K. A. Bush and R. C. Bose. poly field generators over GF(13). Cyclic group order 6, finite field order 13.

SHA-256: 5b21dbc1ec760b0b4a3bef3c2fea251bbf1a4f867451475bbc5b1aaa24763262

## CA_7170_4_50_6.txt

rank-partitioned CPHF with punctured orbit completion.

Katsutoshi Hashimoto (2026, doi:10.5281/zenodo.24707785). Parent: CPHF_3_50_7_4.txt (Hashimoto 2026).

SHA-256: b905dc26ad8e9b2d39ce489effbddfaf704811864582947cb04727bbd872c1d0

## CA_4356_3_54_12.txt

targeted completion of punctured finite-field orbits.

S. Raaphorst, L. Moura and B. Stevens. Parent: RMS_inv_GF(13) (t=3). S. Raaphorst, L. Moura and B. Stevens. inverse field generators over GF(13). Cyclic group order 12, finite field order 13.

SHA-256: eed015f2df47a2afaa9211ba1050ec88fc2227e8640b2ac331fc2e7b12908d8b
