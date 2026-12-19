# How this array was built

Author: Yiming Tao (陶奕名), independent contributor

Construction: the 32 columns are the elements of GF(32), represented modulo X^5 + X^2 + 1. The seven seed
rows, as column bit masks, are 65535, 1006165, 1009257, 267778805, 20425549, 29258543 and 56554329. Acting on
the columns by x -> a x^(2^j) + b, with a nonzero and j from 0 to 4, gives seven disjoint row orbits of
lengths 62, 496, 496, 496, 992, 992 and 992. Their union has 4,526 rows. Candidate orbits were searched
directly.

Built from: nothing; no table array is an ingredient or start.

Program: the array follows from the field, the seven seed masks and the action above. The submitter checked it
with the ca-tools verifier (all 28,048,800 column sets of size 9, all 512 tuples: VERIFIED). A manuscript is in
preparation: High-strength binary covering arrays from signed projective and affine semilinear actions.

Submitted through the table's submission form on 2026-12-06 and entered by the maintainer in this format.

AI tools used: yes. Yiming Tao initiated the project; OpenAI Codex carried out the computational search and
assisted with verification, code and writing.
