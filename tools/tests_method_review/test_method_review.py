#!/usr/bin/env python3
"""Tests of tools/method_review.py: a claim with `new` always waits for review, a claim without it passes, and
the hints name the known methods that common descriptions imply."""
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import builds_on  # noqa: E402
import method_review as M  # noqa: E402

REFS = builds_on.load(os.path.join(ROOT, "table"))
HEAD = "t,v,k,N,file,source_detail,construction,builds_on,credit,notes\n"


def sub(rows, how=""):
    d = tempfile.mkdtemp()
    with open(os.path.join(d, "claims.csv"), "w") as f:
        f.write(HEAD)
        for r in rows:
            f.write(r + "\n")
    with open(os.path.join(d, "HOW.md"), "w") as f:
        f.write(how)
    return d


def hints(d):
    return [h for _, hs in M.review(d, REFS) for h in hs]


class Review(unittest.TestCase):
    def test_no_new_passes(self):
        d = sub(['3,3,20,59,a.txt,x,"cyclic orbit construction",group-ms2005,A B,'])
        self.assertEqual(M.review(d, REFS), [])
        self.assertEqual(M.render([("s", M.review(d, REFS))])[1], 0)

    def test_new_waits(self):
        d = sub(['3,3,20,59,a.txt,x,"a thing nobody has done",new https://example.org/m,A B,'])
        res = M.review(d, REFS)
        self.assertEqual(len(res), 1)
        self.assertEqual(M.render([("s", res)])[1], 1)

    def test_cyclic_orbits_hint_group_construction(self):
        d = sub(['3,3,20,59,a.txt,x,"Cyclic orbit construction (three base words, one fixed column and two '
                 'constant rows), optimized by simulated annealing",new https://example.org/m,Eric W,'])
        h = " ".join(hints(d))
        self.assertIn("group-ms2005", h)
        self.assertIn("search", h)

    def test_post_optimization(self):
        d = sub(['2,3,30,20,a.txt,x,"rows removed one at a time from the table array",new https://example.org/m,A B,'])
        self.assertIn("postop-nck2013", " ".join(hints(d)))

    def test_column_extension(self):
        d = sub(['2,3,30,20,a.txt,x,"the first 20 rows kept fixed and one more column added",'
                 'new https://example.org/m,A B,'])
        self.assertIn("caex-tjaa2021", " ".join(hints(d)))

    def test_already_cited_not_hinted(self):
        d = sub(['2,3,30,20,a.txt,x,"rows removed one at a time",postop-nck2013;new https://example.org/m,A B,'])
        self.assertNotIn("cite `postop-nck2013`", " ".join(hints(d)))

    def test_link_is_a_reference(self):
        doi = next(r["doi"] for r in REFS.values() if r["doi"].startswith("10."))
        d = sub(['2,3,30,20,a.txt,x,"something",new https://doi.org/%s,A B,' % doi])
        self.assertIn("already the reference", " ".join(hints(d)))

    def test_weak_links(self):
        d = sub(['2,3,30,20,a.txt,x,"something",new https://github.com/a/b/blob/main/RUN_LOG.md,A B,',
                 '2,3,31,21,b.txt,x,"something",new https://github.com/a/b,A B,'])
        h = " ".join(hints(d))
        self.assertIn("run logs", h)
        self.assertIn("root of a repository", h)

    def test_no_novelty_in_how(self):
        d = sub(['2,3,30,20,a.txt,x,"something",new https://example.org/m,A B,'], how="No novelty claim is made.")
        self.assertIn("does not fit", " ".join(hints(d)))

    def test_bare_new_and_capital(self):
        rows = ['2,3,30,20,a.txt,x,"something",new,A B,', '2,3,31,21,b.txt,x,"something",New https://e.org/m,A B,']
        self.assertEqual(len(M.review(sub(rows), REFS)), len(rows))

    def test_certificates_and_external(self):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "certificates.csv"), "w") as f:
            f.write("t,v,k,N,file,mode,source_detail,construction,builds_on,credit,notes\n"
                    '3,4,9,64,f.txt,auto,x,"a CPHF",cphf-smc2006;new https://e.org/m,A B,\n')
        self.assertEqual(len(M.review(d, REFS)), 1)
        self.assertNotIn("cphf-smc2006`", " ".join(hints(d)))

    def test_group_cited_no_hint(self):
        d = sub(['3,2,35,23,a.txt,x,"orbits of a row permutation",orbitfree-s2026;new https://e.org/m,A B,',
                 '2,3,30,20,a.txt,x,"Paley 1933 start",paley-p1933;new https://e.org/m,A B,'])
        self.assertFalse([h for h in hints(d) if "describes" in h])

    def test_no_false_no_novelty(self):
        d = sub(['2,3,30,20,a.txt,x,"something",new https://e.org/m,A B,'],
                how="post-optimisation in the sense of Nayeri, Colbourn and Konjevod; arrays of this type")
        self.assertNotIn("does not fit", " ".join(hints(d)))

    def test_programs_link_without_slash(self):
        d = sub(['2,3,30,20,a.txt,x,"something",new https://github.com/a/b/tree/main/submissions/x/programs,A B,'])
        self.assertIn("run logs or a programs folder", " ".join(hints(d)))

    def test_duplicate_rows_removed_is_not_postop(self):
        d = sub(['2,3,30,20,a.txt,x,"duplicate rows removed",new https://e.org/m,A B,'])
        self.assertNotIn("postop-nck2013", " ".join(hints(d)))

    def test_how_line_break(self):
        d = sub(['2,3,30,20,a.txt,x,"something",new https://e.org/m,A B,'],
                how="It does not assert a new\ngeneral construction theorem.")
        self.assertIn("does not fit", " ".join(hints(d)))

    def test_unreadable_is_exit_2(self):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "claims.csv"), "wb") as f:
            f.write(HEAD.encode() + b'2,3,30,20,a.txt,x,"\xff",new https://e.org/m,A B,\n')
        self.assertEqual(M.main([d, "--table-dir", os.path.join(ROOT, "table")]), M.EXIT_USAGE)


if __name__ == "__main__":
    unittest.main()
