#!/usr/bin/env python3
"""tools/array_lock.py: which files keep the status "array size" from success. No network."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import array_lock as al  # noqa: E402

BIG, SMALL = al.LIMIT + 1, al.LIMIT
MAIN = [("submissions/old/CA_1.txt", "a" * 40, BIG)]
bad = 0


def check(ok, name):
    global bad
    bad += not ok
    print("%s %s" % ("PASS" if ok else "FAIL", name))


def state(*files):
    return al.verdict(al.too_large(MAIN + list(files), MAIN))[0]


check(state() == "success", "a commit with nothing new")
check(state(("submissions/new/CA_2.txt", "b" * 40, SMALL)) == "success", "a file of exactly 1 MiB")
check(state(("submissions/new/CA_2.txt", "b" * 40, BIG)) == "pending", "a file above 1 MiB waits, it does not fail")
check(state(("table/arrays/CA_2.txt.gz", "b" * 40, BIG)) == "pending", "a stored array above 1 MiB")
check(state(("submissions/new/data.bin", "b" * 40, BIG)) == "pending", "a file of any name")
check(state(("submissions/copy/CA_1.txt", "a" * 40, BIG)) == "success", "a file whose content is on main already")
check(state(("table/ca_table.rda", "c" * 40, BIG), ("docs/page.html", "d" * 40, BIG)) == "success",
      "the table's own data and pages")
check(state(("table/sub/x.rda", "c" * 40, BIG)) == "pending", "a csv file below a folder of table/")
check(len(al.verdict([("a/" + "b" * 300, BIG)])[1]) <= 140, "the text fits a GitHub status")
for tree in ({"tree": [], "truncated": True}, {}):
    try:
        al.blobs(tree)
        check(False, "an incomplete list of files gives no status")
    except al.LockError:
        check(True, "an incomplete list of files gives no status")
print("%d failed" % bad)
sys.exit(1 if bad else 0)
