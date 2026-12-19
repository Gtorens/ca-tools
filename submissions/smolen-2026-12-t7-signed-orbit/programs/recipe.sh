#!/bin/bash
# Rebuilds the three arrays from their orbit representatives and compares them byte for byte. From the submission folder:
# bash programs/recipe.sh
set -e
for spec in "17 390" "18 488" "19 592"; do
  set -- $spec
  python3 programs/recipe_t7.py $1 programs/reps_k$1.txt /tmp/recipe_t7_$1.txt > /dev/null
  if cmp -s /tmp/recipe_t7_$1.txt CA_$2_7_$1_2.txt; then echo "CA_$2_7_$1_2.txt IDENTICAL"; else echo "CA_$2_7_$1_2.txt MISMATCH"; exit 1; fi
done
