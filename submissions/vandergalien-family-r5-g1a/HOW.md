# Family round five

Construction: Per-witness methods, including punctured finite-field orbits and symbol reassignment, appear below.
Built from: Each entry names its field construction, array or certificate and credits the authors.
Program: The replay directory contains the construction routines and the recorded generator matrices, random seeds and parameters. From this submission directory run the following with Python 3, NumPy and a C++17 compiler on Linux. Replace MATRIX.txt with a filename listed below.

    sh replay/build.sh
    python3 replay/rebuild.py MATRIX.txt /tmp/MATRIX.txt

The program finds table ingredients in this ca-tools checkout and checks the rebuilt SHA-256. For the conditioned Bai XunDi archive parent, extract arrays/CA_307461_5_18_11.txt from arrays_t5.zip in doi:10.5281/zenodo.23787055 and set CA_ARCHIVE_PARENT to its extracted path.

AI tools used: yes

The files contain one row per line with space-separated symbols. Run the upstream submission checker from the repository root. Compare the SHA-256 of each matrix with the digest below.

## CA_24138_3_54_20.txt

rank-partitioned CPHF with punctured orbit completion.

S. Raaphorst, L. Moura and B. Stevens (GF(23) reciprocal planes). Parent: Reciprocal projective planes over GF(23). S. Raaphorst, L. Moura and B. Stevens. Reciprocal projective planes over GF(23). Each column subset is assigned to a full-rank block before symbol erasure and repair. Cyclic group order 2, finite field order 23.

SHA-256: 5e496ddefcc7adc98da2bc58ca96cc887cdbfedb3b2f793eed247a44a4816d8a

## CA_24116_3_52_20.txt

rank-partitioned CPHF with punctured orbit completion.

S. Raaphorst, L. Moura and B. Stevens (GF(23) reciprocal planes). Parent: Reciprocal projective planes over GF(23). S. Raaphorst, L. Moura and B. Stevens. Reciprocal projective planes over GF(23). Each column subset is assigned to a full-rank block before symbol erasure and repair. Cyclic group order 2, finite field order 23.

SHA-256: 87e2d048d3eb3484a5ac73f9d05ccdcd92013869bca30991f0292cc7304af93f

## CA_29441_3_35_24.txt

projective column extension and residual completion of heterogeneous field blocks.

K. A. Bush and R. C. Bose; G. B. Sherwood, S. S. Martirosyan and C. J. Colbourn. Parent: Heterogeneous blocks (GF(25) + GF(8)xGF(3)). K. A. Bush and R. C. Bose; Sherwood, Martirosyan and Colbourn, covering perfect hash families. Round-five heterogeneous generator 7bc717a25a23209e5888275beb195c0e57b6e101b9a99ccf60d6bb69b9b65cce.

SHA-256: 68dce8428fd630feb72e9c006489773be3a10e7aadec2e3b750e62d898d022a8

## CA_21419_3_32_21.txt

projective column extension and residual completion of heterogeneous field blocks.

K. A. Bush and R. C. Bose; G. B. Sherwood, S. S. Martirosyan and C. J. Colbourn. Parent: Heterogeneous blocks (GF(23) + GF(3)xGF(7)). K. A. Bush and R. C. Bose; Sherwood, Martirosyan and Colbourn, covering perfect hash families. Round-five heterogeneous generator e42ef531ff4d91d125f5ab6d9ba570e3f9374f97814ca83bc7eda3950b7bc2c8.

SHA-256: 372f44d8c2135b8348f6e08931a704c33af06d688aaf1832774e419932414aa2

## CA_15584_3_26_23.txt

nonuniform symbol erasure and tuple reassignment on an ingredient.

K. A. Bush and R. C. Bose (Bush/Bose OA over GF(25); matrix file CA_15625_3_26_25.txt.gz supplied by Christopher Smolen). Parent: CA_15625_3_26_25.txt.gz. Ingredient SHA-256 c8b9c07aa822dd40d39ead67492473f27d268d5a1c29afdd2e0893abf348f287. The uniform column map retained 15625 essential rows. The repaired array has 13476 rows absent from that image.

SHA-256: f2bcedebc8dbce67e8bc5bbd4d6650ecfd2d856dfe98c2f580154c2d72f56246

Read the compressed table parent with gunzip -c table/arrays/CA_15625_3_26_25.txt.gz.

## CA_15614_3_24_24.txt

nonuniform symbol erasure and tuple reassignment on an ingredient.

K. A. Bush and R. C. Bose (Bush/Bose OA over GF(25); matrix file CA_15625_3_26_25.txt.gz supplied by Christopher Smolen). Parent: CA_15625_3_26_25.txt.gz. Ingredient SHA-256 c8b9c07aa822dd40d39ead67492473f27d268d5a1c29afdd2e0893abf348f287. The uniform column map retained 15625 essential rows. The repaired array has 9466 rows absent from that image.

SHA-256: c002f3941c1cc630ebc6e9b64ed8888e6e1af566bf1ee58fcb8b61c3bed062ef

Read the compressed table parent with gunzip -c table/arrays/CA_15625_3_26_25.txt.gz.

## CA_12122_3_13_22.txt

nonuniform symbol erasure and tuple reassignment on an ingredient.

K. A. Bush and R. C. Bose (Bush/Bose OA over GF(23); matrix file CA_12167_3_24_23.txt supplied by Christopher Smolen). Parent: CA_12167_3_24_23.txt. Ingredient SHA-256 f704b3788d64c43bd61b1e2751afba41d478c0914c519abf4e049c6b5f66b65f. The uniform column map retained 12167 essential rows. The repaired array has 5082 rows absent from that image.

SHA-256: 73000bc27ea6f1bbb626ba35b9b237e5d3dc359f4150c4ebd9c1fa21a22c12e2

## CA_28327_4_13_12.txt

nonuniform symbol erasure and tuple reassignment on an ingredient.

K. A. Bush and R. C. Bose (Bush/Bose OA over GF(13); matrix file CA_28561_4_14_13.txt supplied by Christopher Smolen). Parent: CA_28561_4_14_13.txt. Ingredient SHA-256 c53d51e5b7128cd4b6929bf7916d6fe5013328a7ad3ebbe921e8ebffc9674c8c. The uniform column map retained 28561 essential rows. The repaired array has 17365 rows absent from that image.

SHA-256: 34d331a7c2a9c82c4079e79f2076f5e896a4984323ec929431da10230864763a

## CA_15584_3_14_24.txt

nonuniform symbol erasure and tuple reassignment on an ingredient.

K. A. Bush and R. C. Bose (Bush/Bose OA over GF(25); matrix file CA_15625_3_26_25.txt.gz supplied by Christopher Smolen). Parent: CA_15625_3_26_25.txt.gz. Ingredient SHA-256 c8b9c07aa822dd40d39ead67492473f27d268d5a1c29afdd2e0893abf348f287. The uniform column map retained 15625 essential rows. The repaired array has 6478 rows absent from that image.

SHA-256: cffd54ba18ab7738a4c0767619ae2cc642f450fd54f7eac4725dda41514655b2

Read the compressed table parent with gunzip -c table/arrays/CA_15625_3_26_25.txt.gz.

## CA_12151_3_20_22.txt

nonuniform symbol erasure and tuple reassignment on an ingredient.

K. A. Bush and R. C. Bose (Bush/Bose OA over GF(23); matrix file CA_12167_3_24_23.txt supplied by Christopher Smolen). Parent: CA_12167_3_24_23.txt. Ingredient SHA-256 f704b3788d64c43bd61b1e2751afba41d478c0914c519abf4e049c6b5f66b65f. The uniform column map retained 12167 essential rows. The repaired array has 6885 rows absent from that image.

SHA-256: ae38e255c258a46a57205d185671b390c2e5671324274f6ac351758885d858c4

## CA_6822_3_13_18.txt

nonuniform symbol erasure and tuple reassignment on an ingredient.

K. A. Bush and R. C. Bose (Bush/Bose OA over GF(19); matrix file CA_6859_3_20_19.txt supplied by Christopher Smolen). Parent: CA_6859_3_20_19.txt. Ingredient SHA-256 f8dc003409e1b542528f70d2979634b13fdf6bfa3b26494ab2d0cf88e8d2e0ec. The uniform column map retained 6859 essential rows. The repaired array has 3289 rows absent from that image.

SHA-256: dbafec93ac0346e952323cc9f0b4721944fdf11dd673a9d580327613c8aa3b97

## CA_7465_3_26_15.txt

projective column extension and residual completion of heterogeneous field blocks.

K. A. Bush and R. C. Bose; G. B. Sherwood, S. S. Martirosyan and C. J. Colbourn. Parent: Heterogeneous blocks (GF(16) + GF(3)xGF(5)). K. A. Bush and R. C. Bose; Sherwood, Martirosyan and Colbourn, covering perfect hash families. Round-five heterogeneous generator 6fe06c15e749ef9adc27b94d5c4d7498cf3e376503eb60a399d08d3d3b33bde4.

SHA-256: b9e892ff9d930bd98d4e6abf3d00c66b8b02b1637b016ae91b787834c39e32bf

## CA_12046_3_9_22.txt

nonuniform symbol erasure and tuple reassignment on an ingredient.

K. A. Bush and R. C. Bose (Bush/Bose OA over GF(23); matrix file CA_12167_3_24_23.txt supplied by Christopher Smolen). Parent: CA_12167_3_24_23.txt. Ingredient SHA-256 f704b3788d64c43bd61b1e2751afba41d478c0914c519abf4e049c6b5f66b65f. The uniform column map retained 12167 essential rows. The repaired array has 3746 rows absent from that image.

SHA-256: 9a316ade8a10dbafc4c8c574f6e955e37efa0a2ce39eae13ddfc148e82a1e84e

## CA_24222_3_59_22.txt

targeted completion of punctured finite-field orbits.

S. Raaphorst, L. Moura and B. Stevens. Parent: RMS_inv_GF(23) (t=3). S. Raaphorst, L. Moura and B. Stevens. inverse field generators over GF(23). Cyclic group order 22, finite field order 23.

SHA-256: 28609b08739b3dec9e1180dcf65b1e8be6d3dc9f7a4fbd6da625161764978044

## CA_390528_4_21_24.txt

targeted completion of punctured finite-field orbits.

K. A. Bush and R. C. Bose. Parent: Bush_25_4 (GF(25) poly). K. A. Bush and R. C. Bose. poly field generators over GF(25). Cyclic group order 24, finite field order 25.

SHA-256: b3264f2963175974dd1a8ef33cba85133fe55a34fccc00ecf70550a75143e718

## CA_279796_4_24_22.txt

targeted completion of punctured finite-field orbits.

K. A. Bush and R. C. Bose. Parent: Bush_23_4 (GF(23) poly). K. A. Bush and R. C. Bose. poly field generators over GF(23). Cyclic group order 22, finite field order 23.

SHA-256: 24411391fe009f46328893072e0510fb4c7cb4941d2d1f738bc369a8ac50f1ae

## CA_390480_4_19_24.txt

targeted completion of punctured finite-field orbits.

K. A. Bush and R. C. Bose. Parent: Bush_25_4 (GF(25) poly). K. A. Bush and R. C. Bose. poly field generators over GF(25). Cyclic group order 24, finite field order 25.

SHA-256: f01e0e61da2c34278503eab5acfa3b3099504b0d098dc5bc1b81913e3cbc5105

## CA_3919_3_24_12.txt

projective column extension and residual completion of heterogeneous field blocks.

K. A. Bush and R. C. Bose; G. B. Sherwood, S. S. Martirosyan and C. J. Colbourn. Parent: Heterogeneous blocks (GF(13) + GF(4)xGF(3)). K. A. Bush and R. C. Bose; Sherwood, Martirosyan and Colbourn, covering perfect hash families. Round-five heterogeneous generator 275afdfbf67b2705f202af326d951876bde4cdd5f21347b6ada4237a38e8c0b5.

SHA-256: c75e107c54e7f679aefedb40fadde86e720a47bb1ed2bae352d8339b9b8e80b1

## CA_279774_4_22_22.txt

targeted completion of punctured finite-field orbits.

K. A. Bush and R. C. Bose. Parent: Bush_23_4 (GF(23) poly). K. A. Bush and R. C. Bose. poly field generators over GF(23). Cyclic group order 22, finite field order 23.

SHA-256: 34aa7eaa2a24e5769af92c5fd4edc93ed39e8df55ef25bfa6915386b2e32616b

## CA_24266_3_84_22.txt

targeted completion of punctured finite-field orbits.

S. Raaphorst, L. Moura and B. Stevens. Parent: RMS_inv_GF(23) (t=3). S. Raaphorst, L. Moura and B. Stevens. inverse field generators over GF(23). Cyclic group order 22, finite field order 23.

SHA-256: 0479f70a8e27e30fdec704eaf9b1682e92df72776eab66b3446433d12c1d9ebe

## CA_29485_3_32_25.txt

targeted completion of punctured finite-field orbits.

K. A. Bush and R. C. Bose. Parent: Bush_31_3 (GF(31) poly). K. A. Bush and R. C. Bose. poly field generators over GF(31). Cyclic group order 5, finite field order 31.

SHA-256: 2777c343555a314e493630af0261cf6c9483bcc8045338b5cb7376d65b753b99
