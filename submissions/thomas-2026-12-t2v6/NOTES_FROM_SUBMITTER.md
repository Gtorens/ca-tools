# Candidate improvement: CA(62; 2, 22, 6)

## Result
On 2026-12-18 (Mountain Time), the SoupLabs Discovery experimental search produced a 62-row, 22-column array over symbols 0 through 5. All 8,316 pairwise requirements were satisfied. This establishes CAN(2,22,6) <= 62. The coveringarraytools.org strength-2, alphabet-6 table consulted that day listed 63 (cited to Lobb et al. 2012); the lower bound was 41. No claim of optimality or confirmed priority is made.

## Provenance
The published seed was CA(62;2,21,6), created by Lkhagvajargal Batzorig and listed in Christopher Smolen's Covering Array Tools table on 2026-12-18 (CC BY 4.0). Source: https://coveringarraytools.org/ca/62/2/21/6/ . The seed in this package is reformatted as whitespace-delimited rows and was independently checked.

A column was appended to the seed, after random column permutation. An initial C++ focused tabu search (master seed 2201, final best attempt 132, seed 5075631077377630603) reached two missing interactions. That intermediate array is included as parent_two_gaps.txt. A second campaign (master seed 223311) used the intermediate array with randomized cell perturbations (start.txt) and weighted focused tabu repair. The winning independent attempt used seed 788929513202111181 with a limit of 800,000 moves, all columns unlocked, reaching zero missing combinations after 99 moves. AI tools were used to design, implement and test this search.

The proposed result was checked exhaustively with a separate Python set-based verifier and a separate Counter-based frequency check: each of 231 column pairs exhibits all 36 symbol pairs, totaling 8,316 required interactions. The minimum observed multiplicity is 1 and the maximum is 7.

Replay from included start matrix:
    g++ -std=c++17 -O3 -DNDEBUG engine.cpp -o engine
    ./engine 62 22 6 800000 788929513202111181 0 < discoveries/CA_62_2_22_6/start.txt

First line of output is missing-count and executed moves; subsequent lines form the array.

Verification:
    python verify.py discoveries/CA_62_2_22_6/CA_62_2_22_6.txt 6

SHA-256 of the LF-terminated array: f7c92e752eaeb3e409f44a29ceae538410f04d6d8ef9aa363249bcad36193cec.

## References
- C. Smolen, Covering Array Tools, https://github.com/chrispbsmolen/ca-tools , DOI 10.5281/zenodo.24168008, table snapshot consulted December 18, 2026: https://coveringarraytools.org/t2/v6/
- L. Batzorig, CA(62;2,21,6), https://coveringarraytools.org/ca/62/2/21/6/
- J. R. Lobb, C. J. Colbourn, P. Danziger, B. Stevens and J. Torres-Jimenez, Cover starters for covering arrays of strength two, Discrete Mathematics 312 (2012), 943–956. DOI 10.1016/j.disc.2011.10.026.
- K. J. Nurmela, Upper bounds for covering arrays by tabu search, Discrete Applied Mathematics 138 (2004), 143–152.

## Status
Mathematically verified candidate. External review and priority check pending. No submission has been sent. Human submitter should select their desired public credit name and disclose AI assistance.
