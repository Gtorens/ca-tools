# smolen-2026-11-cas-constructions-2: published constructions at cited best known sizes with no array (part 2 of 3)

55 arrays and 1 covering perfect hash family at sizes the table cites as best known and for which it had no array to give. Each is a published
construction built with the R package CAs and checked exactly. None improves a size. Each row names in its credit and
builds_on the construction and every ingredient it was built with.

- 23 cyclotomy of Colbourn (2010), derived to one strength less.
- 18 cyclotomy of Colbourn (2010).
- 11 cover starters of Colbourn and Keri (2009), developed cyclically.
- 2 power construction of Colbourn and Torres-Jimenez (2010), ingredients named in each row.
- 2 covering perfect hash families of Wagner, Colbourn and Simos (2022): one expanded to its array, and CPHF(6; 95, 8, 5)
  for CA(196603; 5, 95, 8) given as the family in certificates.csv (families/), since the array is too large for the
  screen within its time budget. cphfcheck checks the family exactly, and its expansion has the same rows as
  cphfCA(5, 95, 8).

Ingredients: every ingredient was traced through the CAs code, and none is an array withdrawn on 2026-10-26
(table/withdrawn_files.csv). Arrays of the same list that were left out, with the reason: CA(61; 3, 1452, 2),
CA(64; 3, 1584, 2), CA(74; 3, 6655, 2) and the four power arrays at strength 6, k = 5832 to 6859 (each has a withdrawn
array as an ingredient); CA(155; 2, 20, 10) and CA(242; 2, 25, 12) (a withdrawn ternary array covers their fixed
points); the six withdrawn binary strength 5 sizes at k = 20 to 25 (the array would be a withdrawn one);
CA(2571; 4, 7013, 3) (its added column comes from an array whose origin CAs does not record); CA(1394; 5, 9898, 2)
(CAs 0.25.2 stops with an error). Fourteen arrays over the 50 MiB file limit wait for a deposit, and fourteen with
billions of entries for a construction certificate.

Built from: CAs 0.25.2, bestCA(t, k, v, seed = 20260829) for every array.

Program: programs/build.R (from this folder: Rscript programs/build.R claims.csv OUTDIR) rebuilds every file and
compares it with the one in this folder. Each array was checked exactly with ca_verify.
