# Round 5C covering arrays

AI tools used: yes (Gemini-assisted search and Codex review).

Construction: The aligned blocks expand finite-field permutation vectors. For patched recipes, the explicit patch rows cover the tuples missing after development. The recipe records any row deletions.

Built from: The source_detail and builds_on columns credit the construction used for each array. Quasi-CPHF completion follows Torres-Jimenez and Izquierdo-Marquez (2018), DOI 10.1155/2018/1860673. The contribution is the numerical bound and its explicit witness.

Program: From this directory, run `python3 recipes/regenerate.py --out-dir replay` and then `for f in CA_*.txt; do cmp "$f" "replay/$f" || exit 1; done`. Python 3 uses only the standard library.
