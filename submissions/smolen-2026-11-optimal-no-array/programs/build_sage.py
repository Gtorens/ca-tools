#!/usr/bin/env python3
"""Rebuilds the strength-2 orthogonal arrays of this submission from the design database of SageMath
(passagemath 10.8.14: pip install passagemath-graphs passagemath-combinat passagemath-schemes).
python3 programs/build_sage.py OUTDIR"""
import os, sys
from sage.all__sagemath_graphs import *
from sage.combinat.designs.orthogonal_arrays import orthogonal_array
out = sys.argv[1]
for k, n in [(4, 10), (7, 12), (6, 14), (6, 15), (7, 18), (6, 20), (7, 21), (5, 22), (9, 24)]:
    A = orthogonal_array(k, n)
    f = os.path.join(out, "CA_%d_2_%d_%d.txt" % (len(A), k, n))
    with open(f, "w") as fh:
        for r in A:
            fh.write(" ".join(map(str, r)) + "\n")
    print(f)
