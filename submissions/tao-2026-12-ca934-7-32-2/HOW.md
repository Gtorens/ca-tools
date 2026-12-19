# How this array was built

Author: Yiming Tao (陶奕名), independent contributor

Construction: the 32 columns are labelled by the elements of GF(32). The rows are 25 translation
orbits of inverse-trace rows (the row for a slope a has entry Tr(a * x^-1) in column x), 800 rows,
and 33 shorter translation orbits, 134 rows, for 934 rows in all. `programs/recipe.json` lists the
retained slopes and the orbit representatives.

Built from: nothing; a direct construction over GF(32), with no table array as an ingredient or start.

Program: `programs/rebuild_inverse_trace.py` rebuilds the array from `programs/recipe.json`
(`python rebuild_inverse_trace.py rebuilt.txt`), and `programs/verify_independent.py` is a
separate coverage checker (`python verify_independent.py CA_934_7_32_2.txt`). The rebuilt array
has SHA-256 24719b5e965656073866a3fdda31d895e794edd67a9d0a372c78110630d641b4, the same as
`CA_934_7_32_2.txt`.

Submitted by email to contact@coveringarraytools.org on 2026-12-06 and entered by the maintainer
in this format.

AI tools used: yes. Yiming Tao initiated the project and set the optimization goal; OpenAI Codex
performed the construction search and wrote the programs.
