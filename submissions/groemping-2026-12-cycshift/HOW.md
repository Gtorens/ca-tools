# How these arrays were built

built from: prime $q$ inferred from Colbourn table

Construction: Cyclotomy shift. The arrays are listed in the table as
“Cyclotomy shift (AG+TJ+H)” or “Cyclotomy shift (Colbourn)”

AI tools used: no

Program: was built with an early prototype of the future function
`cycshiftCA` of R package CAs; one will obtain these arrays via
`cycshiftCA(t, k, v)`; the arrays are temporarily available at
`https://www.data2intelligence.de/ColbournTables/CYCSHIFT/<fn>`, where
`<fn>` is the file name, e.g., `ca24172.4.6043.6.txt`. They will be
removed as soon as the function `cycshiftCA` becomes available in the R
package CAs. The six 3-level arrays are in this submission. The seven
6-level arrays will follow once `cycshiftCA` is available. The files on the server
start with a column of R row numbers; in the files here it is removed.

The arrays have not been found in publications by the authors stated in
the Colbourn tables. Based on personal communication with Charles
Colbourn about the principle applied, they were found by human trial and
error.

- The construction starts from a cyclotomic base array `A <- cyc(q, v)`
  (in R package CAs notation; needs latest GitHub version (as of 5
  Dec 2026) for some of the primes to have a suitable primitive from
  `CAs:::primedat`).
- It consists in binding together two or more, but not all, arrays
  obtained as $(A + s) \mod v, s=0,...,v-1$.
- Sometimes, a few constant rows have to be added.

Here are the instances:

- CA(868;4,433,3); $s=0,1$, added constant row(s) for 0,2
- CA(974;4,487,3); $s=0,1$
- CA(1046;4,523,3); $s=0,1$
- CA(5318;5,2659,3); $s=0,1$
- CA(5345;5,2671,3); $s=0,1$, added constant row(s) for 0,1,2
- CA(5369;5,2683,3); $s=0,1$, added constant row(s) for 0,1,2
- CA(24172;4,6043,6); $s=1,2,3,4$
- CA(26428;4,6607,6); $s=1,2,3,4$
- CA(27849;4,9283,6); $s=1,2,3$
- CA(29217;4,9739,6); $s=1,2,3$
- CA(29649;4,9883,6); $s=1,2,3$
- CA(29793;4,9931,6); $s=1,2,3$
- CA(30297;4,10099,6); $s=1,2,3$

Run sizes are like in the Colbourn tables, except for $t=4, k=523, v=3$,
where the stated run size is 1026, while the achieved run size is 1046;
if not a typo, 1026 must have been achieved by some form of
(unmentioned) post-processing.

Arrays up to $k=523$ were fully verified by the R function
`caverify::ca_verify` (version 0.3.0), larger arrays were screened only:
3-level with 100 random columns, 6-level with 30 random columns
(repeatedly).
