# smolen-2026-11-cas-published-constructions: published constructions at cited best known sizes with no array

45 arrays at sizes the table cites as best known and for which it had no array to give. Each is the published
construction of its authors, built with the R package CAs and checked exactly. None improves a size. Each row's
credit names the authors of its construction and of every ingredient, and builds_on names the papers it rests on.

The arrays:

- 7 binary arrays of strength 5 from the cover starters of Colbourn and Keri (2009), developed cyclically.
- 36 arrays of strength 2 from the cover starters of Lobb, Colbourn, Danziger, Stevens and Torres-Jimenez (2012),
  developed cyclically. The fixed points are covered by one constant row (14 arrays), by the binary array of
  Kleitman and Spencer and of Katona (1), by a recursive product of Bose arrays (15), or by the product of two
  cover starters of Colbourn, Martirosyan, Mullen, Shasha, Sherwood and Yucas (2006) as partitioned arrays (6).
- CA(26; 2, 15, 4), an array of J. Torres-Jimenez found by simulated annealing and printed in Colbourn and
  Torres-Jimenez (2013), Figure 1.
- CA(54; 3, 968, 2) by the power construction of Colbourn and Torres-Jimenez (2010) from the Bush orthogonal array
  on 11 symbols and two binary ingredients with 12 rows, the Paley array on 11 columns and an array on 8 columns
  of CAs (miscCA(3, 8, 2), made by U. Groemping from paleyCA(3, 23) with the post-optimisation of Nayeri, Colbourn
  and Konjevod), the same ingredients as the table's CA(53; 3, 704, 2).

Ingredients: every ingredient was traced through the CAs code. None is an array withdrawn on 2026-10-26
(table/withdrawn_files.csv). Four more arrays of the same run were left out because an ingredient is withdrawn:
CA(61; 3, 1452, 2) and CA(64; 3, 1584, 2) (power construction with CA(15; 3, 12, 2)), CA(155; 2, 20, 10) and
CA(242; 2, 25, 12) (cover starters whose three fixed points are covered by CA(15; 2, 20, 3) and CA(17; 2, 29, 3)).

Built from: CAs 0.25.2, bestCA(t, k, v, seed = 20260829) for every array, the call that first built them on
2026-10-25.

Program: programs/build.R (from this folder: Rscript programs/build.R claims.csv OUTDIR) rebuilds every file and
compares it with the one in this folder. All 45 rebuild identically. Each array was checked exactly with ca_verify.
