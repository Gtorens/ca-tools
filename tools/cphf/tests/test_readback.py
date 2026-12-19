#!/usr/bin/env python3
"""tests for tools/cphf/readback.py (2026-12-03).

1. Families of table/certificates, expanded by the repository's own rule, rows shuffled: read gives a
   family that verify accepts, and the independent expansion of verify equals the expansion of
   tools/cphf/cphfcheck (when the binary is built; otherwise that comparison is skipped and said so).
2. verify rejects an array with one row removed, one row changed, or the wrong rule.
3. read refuses an array that is not a plain expansion (a random array of the same shape).
4. Another coding of GF(9) (x^2 + 1): read with --poly and --to-conway gives a Conway family whose
   expansion equals the array after the printed renaming of symbols.
Run: python3 tools/cphf/tests/test_readback.py
"""
import os
import random
import subprocess
import sys
import tempfile
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(os.path.dirname(HERE))
REPO = os.path.dirname(TOOLS)
sys.path.insert(0, os.path.dirname(HERE))
import readback as rb  # noqa: E402

failed = 0


def check(cond, what):
    global failed
    print(("ok   " if cond else "FAIL ") + what)
    if not cond:
        failed += 1


def write_rows(path, rows):
    with open(path, "w") as f:
        for r in rows:
            f.write(" ".join(map(str, r)) + "\n")


def run(*args):
    return rb.main([str(a) for a in args])


def main():
    certs = [("CPHF_5_247_5_3.txt", 3, 5, True), ("CPHF_11_121_3_5.txt", 5, 3, False),
             ("CPHF_4_313_8_3.txt", 3, 8, True)]
    binary = os.path.join(TOOLS, "cphf", "cphfcheck")
    with tempfile.TemporaryDirectory() as d:
        for name, t, q, aff in certs:
            fam = os.path.join(REPO, "table", "certificates", name)
            exp = rb.expand(rb.cphf_cert.read_family(fam, q, t), q, t, aff)
            rows = list(exp.elements())
            random.Random(7).shuffle(rows)
            arr = os.path.join(d, "a.txt")
            write_rows(arr, rows)
            out = os.path.join(d, "f.txt")
            flag = ["--affine"] if aff else []
            check(run("read", arr, t, q, out, *flag) == 0, "%s: read" % name)
            check(run("verify", out, arr, t, q, *flag) == 0, "%s: verify accepts the read family" % name)
            if os.path.exists(binary):
                ref = os.path.join(d, "ref.txt")
                subprocess.run([binary, fam, str(t), str(q), "expand", ref] + (["affine"] if aff else []),
                               check=True, capture_output=True)
                same = Counter(map(tuple, rb.read_array(ref))) == exp
                check(same, "%s: verify's expansion equals cphfcheck expand" % name)
            else:
                print("skip %s: tools/cphf/cphfcheck not built" % name)
            write_rows(arr, rows[1:])
            check(run("verify", out, arr, t, q, *flag) == 1, "%s: verify rejects a missing row" % name)
            bad = [list(r) for r in rows]
            bad[3][0] = (bad[3][0] + 1) % q
            write_rows(arr, bad)
            check(run("verify", out, arr, t, q, *flag) == 1, "%s: verify rejects a changed entry" % name)
            write_rows(arr, rows)
            other = [] if aff else ["--affine"]
            check(run("verify", out, arr, t, q, *other) != 0, "%s: verify rejects the other rule" % name)
            rnd = [[random.Random(i).randrange(q) for _ in rows[0]] for i in range(len(rows))]
            write_rows(arr, rnd)
            check(run("read", arr, t, q, out, *flag) == 1, "%s: read refuses a random array" % name)
        # another coding of GF(9): build a family in the x^2+1 coding, expand it in that coding
        q, t, k = 9, 3, 12
        ADDf, MULf = rb.field(q, [1, 0])
        g = random.Random(11)
        fam_rows = [[q ** (t - 1) + g.randrange(q ** (t - 1)) for _ in range(k)] for _ in range(3)]
        rows = [tuple([0] * k)]
        import itertools
        import numpy as np
        for r in fam_rows:
            coords = [np.array([(c // q ** (t - 1 - j)) % q for c in r]) for j in range(t)]
            for beta in itertools.product(range(q), repeat=t):
                if not any(beta[1:]):
                    continue
                s = np.zeros(k, dtype=np.int64)
                for j in range(t):
                    s = ADDf[s, MULf[beta[j], coords[j]]]
                rows.append(tuple(int(z) for z in s))
        rows += [tuple([b] * k) for b in range(1, q)]
        arr, out = os.path.join(d, "g9.txt"), os.path.join(d, "g9f.txt")
        write_rows(arr, rows)
        check(run("read", arr, t, q, out, "--affine") == 1, "GF(9) x^2+1: the Conway coding does not read it")
        check(run("read", arr, t, q, out, "--affine", "--poly", "1,0", "--to-conway") == 0,
              "GF(9) x^2+1: read with --poly 1,0 --to-conway")
        phi = rb.to_conway(q, [1, 0])
        sym = ",".join("%d>%d" % (i, x) for i, x in enumerate(phi))
        check(run("verify", out, arr, t, q, "--affine", "--symbols", sym) == 0,
              "GF(9) x^2+1: the Conway family verifies after the renaming")
        check(run("verify", out, arr, t, q, "--affine") == 1, "GF(9) x^2+1: and not without it")
    print("%d failed" % failed)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
