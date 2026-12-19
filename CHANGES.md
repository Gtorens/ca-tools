# Changes to the table's files

This file announces changes to the files that programs read (`table/ca_table.csv` and the files
named in `table/CONVENTIONS.md`, section 5): new columns and new values of a closed list, each at
least 30 days before its first use.

## 2026-12-18: hash family files above 1 MiB kept on Zenodo

- A covering perfect hash family file above 1 MiB can now enter the table like a large array. It stays in
  a Zenodo record, the submitter's own (`submissions/<slug>/external_families.csv`: file, location,
  sha256) or one the table's deposit workflow makes with the submitter as creator. Every check reads it
  from the record and refuses it unless its SHA-256 is the listed one. After entry it is listed in the new
  file `table/certificates/EXTERNAL_FAMILIES.csv` (file, location, sha256, bytes) instead of being stored
  in `table/certificates/`. `table/certificates/CERTIFICATES.csv` and `table/ca_frame.csv` keep their
  columns. For such a family the frame's rebuild_from holds the record's location and its get_ref
  starts with the download command (`tools/external_family.py --fetch`).

## 2026-12-18: column status at the end of table/lower_bounds.csv and table/lower_bound_seeds.csv

- `table/lower_bounds.csv` and `table/lower_bound_seeds.csv` gain a last column, status, with the
  value published or preprint. A bound is published when every paper behind it is published in a
  journal or book, and preprint when it rests on a public preprint whose data has a DOI. A bound
  derived from a preprint bound (rule R2, fixing a symbol) is preprint too. At an equal value a
  published bound is shown before a preprint one. When a preprint is published its bound becomes
  published, and if an error is found it comes out. The table does not referee proofs. Neither file
  is under the promise of CONVENTIONS.md section 5, and `table/ca_frame.csv` keeps its columns, so
  the column is filled from this date. The first preprint bounds are CAN(3, 28, 2) >= 20 and
  CAN(7, 32, 2) >= 335 (Y. Tao, doi:10.5281/zenodo.25047109) and CAN(2, 9, 7) >= 55 (C. Nelson,
  doi:10.5281/zenodo.25343103).

## 2026-12-01: column arrays at the end of table/priority.csv

- `table/priority.csv` gains a fifth column, arrays. It is empty when a line covers every array of its
  submission, as every line before this date does, or lists the SHA-256 values (`array_sha256` of
  `table/ca_table.csv`), separated by ";", of the only arrays the line dates. Readers that take the
  earliest line of a submission as its date should skip lines with arrays filled in, or apply them to
  the named arrays only (`tools/priority.py`, CONVENTIONS.md section 9). `priority.csv` is not one of
  the files under the promise of CONVENTIONS.md section 5, so the column is filled from this date; it is
  announced here so readers know of it.

## 2026-11-30: report ids in table/references.csv and in snapshot_id of table/ca_table.csv

- A source with neither a DOI nor an arXiv id, a technical report, is named `report:<number>` in the
  doi column of `table/references.csv` and in `snapshot_id` of the CITED rows taken from it, so the row
  is dated by the report's line in `table/priority.csv`. The first is `report:ISCAS-LCS-07-04`
  (J. Yan 2007). Readers that build a doi.org link from these columns should skip `report:` values.

## 2026-11-30: table/lower_bounds.csv covers every k; lb in table/ca_frame.csv is the bound at the line's k only

- `table/lower_bounds.csv` keeps its columns. Its ranges now run without gaps over every k, from
  t + 1 to the largest k of the table or the frame (derived lines included) for each t and v, one
  range per run of equal bound, rule and reference. Before,
  the ranges were built only from the k that have a row in `table/ca_table.csv`, so a k with no row
  (t = 3, v = 5, k = 9, for one) had no line. Use this file for the lower bound at any k up to that largest k.
- `lb`, `lb_rule` and `lb_reference` in `table/ca_frame.csv` keep their values: the bound at the
  line's own k, the largest k of its step. A step covers smaller k too, and the bound there can be
  lower (t = 3, v = 5: the line at k = 8 says 145, while k = 7 has 135), so these columns are not a
  bound for the whole step.

## 2026-11-28: new column earliest_known_source in table/ca_frame.csv, and table/source_changes.csv

- `table/ca_frame.csv` gains `earliest_known_source` at the end: the earliest known source of the step
  (CONVENTIONS section 9), as row ids separated by `;` when two sources cannot be put in order (a
  source known only by its year or month beside a dated source of that year or month). Its first id
  is always the id in `first_reached`, which keeps its name and meaning; added at once because it
  repeats that column except where sources tie. Empty on a derived line.
- `table/source_changes.csv` (date, t, v, k, N, old, new, cause) is appended by
  `tools/build_frame.py` whenever a rebuild changes the earliest known source of a step at the same
  N, so no change of credit is silent. Seeded with the changes of 2026-11-28.

## 2026-11-28: new columns lb, lb_rule and lb_reference in table/ca_frame.csv

- `table/ca_frame.csv` gains three columns, added at the end: `lb` (an integer, the proven lower
  bound on N at the step's t, k and v), `lb_rule` (the rule that proves it, a value of the closed
  list R0, R2, R3, R5 to R17 of `tools/lower_bounds.py`) and `lb_reference` (the ids of
  `table/references.csv` behind the bound, separated by `;`). The values are those of
  `table/lower_bounds.csv`. N = lb means the step is optimal.
- Added at once, without the 30 days' notice, at the request of the maintainer of the CAs package,
  the file's main reader, for its lower bound function. The existing columns keep their names,
  order and meaning.

## 2026-11-24: new column ai_tools, first used no earlier than 2026-12-25

- `table/ca_table.csv` gains one column, `ai_tools`, added at the end of the file. The existing
  columns keep their names, order and meaning.
- Values: `yes`, or empty. `yes` means the person responsible for the submission says that AI
  tools were used to find or build the array. Empty means that nothing has been stated.
- Where it comes from: the line `AI tools used: yes` or `AI tools used: no` in the submission's
  `HOW.md` (`submissions/README.md`, "How it was built"). For a row entered before the column
  exists, it is filled only when the person responsible for that submission says so.
- The column says only whether AI tools were used. Which tools, and any run records, are not
  recorded in the table.
