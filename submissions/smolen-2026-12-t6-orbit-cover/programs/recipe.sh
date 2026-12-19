#!/bin/bash
# recipe.sh - rebuilds CA_179_6_16_2.txt, CA_222_6_17_2.txt and CA_255_6_18_2.txt from nothing and compares them with the
# submitted files. Run from the submission folder: bash programs/recipe.sh
# Needs python 3 with numpy, ortools (CP-SAT) and python-sat (CaDiCaL 1.5.3). Deterministic: no random numbers in the SAT
# runs; CP-SAT runs with 1 worker and random_seed 1. About one minute.
set -e
cd "$(dirname "$0")/.."
mkdir -p rebuilt
python3 programs/recipe_k17.py rebuilt/CA_222_6_17_2.txt
python3 programs/recipe_k16_sat.py programs/shape_S5.txt rebuilt/CA_179_6_16_2.txt
python3 programs/recipe_k18_sat.py programs/shape_k18.txt rebuilt/CA_255_6_18_2.txt
for f in CA_179_6_16_2.txt CA_222_6_17_2.txt CA_255_6_18_2.txt; do
  if cmp -s rebuilt/$f $f; then echo "IDENTICAL $f"; else echo "MISMATCH $f"; exit 1; fi
done
