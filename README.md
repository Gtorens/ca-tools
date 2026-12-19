# Covering Array Tools

A maintained table of the best known covering arrays, at
https://coveringarraytools.org, with the arrays themselves wherever they
exist and the tools that check them. Built and maintained by Christopher
Smolen, independent researcher (ORCID 0009-0002-9537-7961).

The maintained version of this repository is at
https://github.com/chrispbsmolen/ca-tools. Forks and other copies may be out
of date.

A covering array CA(N; t, k, v) is a grid of N rows and k columns, each entry
one of v symbols, in which every choice of t columns contains every
combination of symbols at least once. Used as a test suite, it tries every
t-way combination of settings in N tests. The table records the smallest N
known for each strength t, number of columns k and number of symbols v.

Every size in the table is either VERIFIED, with an array that was checked
exactly and the file, deposit or certificate that gives it, or CITED, a
published bound credited to its authors with no array here yet. The table
covers strengths 2 to 6 with up to 25 symbols, binary arrays at strengths 7 to
10, and up to 100,000 columns. It has more than 2,700 verified sizes and keeps
proven lower bounds beside the upper bounds. New records come from open
submissions, and published bounds are added as CITED rows from a search of the
literature each month.

Anyone can submit an array that ties or beats the table. Every submission is
checked automatically before it enters, exactly or, when the array is too
large to check exactly within the public check's time limit, on random column
windows. A screened array is listed as SCREENED and does not count as best
known until its exact check passes. Every row credits the people who built the
array and the published methods it builds on.

## Using the table

- **Browse it** at https://coveringarraytools.org. It has a page for each
  strength and alphabet, a size lookup, a page for each array with its
  download and how to check it, and pages for the methods, the library of
  papers and the contributors behind the table.
- **Read it by machine.** `table/ca_table.csv` is the whole table (its raw URL
  and columns are in `table/README.md`). A row means that with N rows, up to
  k columns are possible, so the best known size for k is the smallest N
  whose row has at least k columns (`table/CONVENTIONS.md`). Proven lower
  bounds are in `table/lower_bounds.csv`. The site also has one JSON and one CSV file per
  strength and alphabet, and `docs/llms.txt` describes all of it for AI
  assistants.
- **Report a problem.** If a published result is missing or a size is wrong,
  open an issue or email the maintainer. It will be added or corrected with
  credit to its authors.
  Rows are never deleted. A wrong row is superseded or disputed by an added
  row beside it, and every credit correction is logged in
  `table/CREDIT_CORRECTIONS.csv`.

## Contributing

The simplest way to submit is the submission form linked from the site's
Submit page (it needs a Google sign-in), or an email of the array files to
contact@coveringarraytools.org with the name to credit and where you work, how
you built them, and whether you used AI tools (just yes or no). They are
checked and entered under your name, the same as a pull request.

On GitHub, a submission is a pull request that adds one folder, `submissions/<slug>/`,
with the array files, a `claims.csv` and a `HOW.md` saying how they were
built. Every submission names a person responsible for it, and its HOW.md says
whether AI tools were used. The check posts its report on the pull request
within minutes, and the table workflow enters the arrays after the merge.
`submissions/README.md` has the format, the rules and a short checklist,
including the routes for very large arrays (a covering perfect hash family, a
construction certificate, or a public deposit). `tools/check_submission.py` is
the same check, runnable locally.

## How to cite

- Cite the table as C. Smolen, ca-tools: a maintained table of covering
  arrays, with checked arrays and the tools that verify them, Zenodo,
  doi:10.5281/zenodo.24168008 (all versions; each release has its own DOI,
  the first, table-2026.11, is doi:10.5281/zenodo.24168009), or the
  repository, https://github.com/chrispbsmolen/ca-tools, with the commit you
  used. `CITATION.cff` lists every release.
- For the arrays from cyclic covering perfect hash families, cite the report
  C. Smolen, Cyclic covering perfect hash families: new covering arrays of
  strength five and six with exact certificates, Zenodo,
  doi:10.5281/zenodo.23751687 (all versions; the latest version also lists
  arrays added after it was first published).

Each row of the table names its own source, and results of other authors
should be cited to them.

A new release, with its own DOI, is made every month. If you need a citable
release that includes your entry before the next monthly one, for example for a
paper, ask the maintainer at contact@coveringarraytools.org.

## The tools

ca_verify.c
:   Fast strength-t coverage checker in portable C (pthreads). It reads a
    plain text array (whitespace or comma separated, symbols 0..v-1 or 1..v,
    don't-care entries `-`, `*`, `x`, `NA` or -1, which contribute nothing to
    a projection that contains them), checks that every t-way interaction is
    covered, and reports VERIFIED or the missing tuples. Exit code 0/1/2 =
    verified / gaps / error. Build with `cc -O3 -pthread -o ca_verify
    ca_verify.c`. Usage: `ca_verify FILE t v [threads] [SHARD/NSHARDS]
    [--fail-fast]`. The optional shard argument splits the work across
    machines, and `tools/ca_shard_merge.py` combines the parts into one
    verdict. `tools/BENCH_ca_verify.md` has timings.

ca_verify.py
:   The same checker in pure Python, no compiler needed. Slower, with the
    same input format, output and exit codes, and arguments `FILE t v`.

r/caverify/
:   The verifier as an R package, on CRAN (`install.packages("caverify")`).

r/countkernel/
:   The development sources of cafast's counting kernel and of its
    Nayeri-Colbourn-Konjevod post-optimizer.

r/cafast/
:   Fast C versions of routines of the CAs package (maxconstant_c,
    flexpos_c, markflex_c, postopNCK_c, count_core, and the power
    construction), each tested against the CAs original. On CRAN; the
    development version here adds the changes in its NEWS.md.

tools/
:   The submission check, the table workflow, the site builder
    (`tools/build_site.py`) and the other scripts that keep the table. All are
    standard library Python.

## Acknowledgments

The table began from Charles J. Colbourn's covering array tables, which he
maintained for many years, in their November 2024 status as preserved in
Ulrike Grömping's CAs package for R (github.com/ugroempi/CAs). Every size from
his tables is credited to the authors he credits, with his tables named as the
source.

## Historical files

colbourn_catalogue.csv and ca_query.py
:   The November 2024 Colbourn catalogue as a flat CSV (t, v, k, N, Source;
    13,641 records, from colbournBigFrame in CAs), with a small lookup tool
    over it (subcommands best, steps, sources, params). They predate the
    table and are kept for reference.

r/livingtable/
:   A dependency-propagation engine over the CAs catalogues, with the ledgers
    of the early reproduction and verification campaign. It is run by hand and
    the table holds no values derived by it. Details in
    `r/livingtable/README.md`.

## Contact and license

Questions, suggestions and corrections are welcome, as a GitHub issue or by
email to the maintainer, Christopher Smolen, contact@coveringarraytools.org.

The code is under the MIT license (LICENSE), except r/cafast and
r/countkernel, which follow code of the CAs package (GPL-3, by Ulrike
Grömping) closely and are under GPL (>= 3), with her agreement to the "or
later" terms. The table data built or compiled by this project is under the
Creative Commons Attribution 4.0 International license (CC BY 4.0), as set out
in LICENSE-DATA: the arrays, certificates and constructions built by this
project, and the files the project compiles and computes (ca_table.csv as compiled
here, the frame file, the derived sizes, the priority dates and the table
pages). Reuse it freely, crediting the table (CITATION.cff) and the source
named in each row you use. Data from other sources stays under its own terms:
each row names its source, the sources are listed under Attribution in
table/README.md, and arrays submitted through submissions/ are licensed by
their submitters under CC BY 4.0.
