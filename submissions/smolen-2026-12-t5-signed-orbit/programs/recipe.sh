#!/bin/bash
# Rebuilds CA_84_5_16_2.txt and compares it byte for byte. Run from the submission folder: bash programs/recipe.sh
set -e
python3 programs/recipe_k16.py /tmp/recipe_CA_84_5_16_2.txt
if cmp -s /tmp/recipe_CA_84_5_16_2.txt CA_84_5_16_2.txt; then echo "CA_84_5_16_2.txt IDENTICAL"; else echo "CA_84_5_16_2.txt MISMATCH"; exit 1; fi
