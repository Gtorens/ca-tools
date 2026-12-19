#!/usr/bin/env python3
"""array_lock - the commit status "array size": no array file above 1 MiB reaches main.

The ruleset of main requires this status, so GitHub refuses a merge or a push without it. It is set by
.github/workflows/array-size.yml, which runs from main and reads a pull request only through the API (names and
sizes of its files), so a pull request cannot change it.

  success   every file of the commit above LIMIT is on main already or is written by the table's own workflow
  pending   it has others: these go to Zenodo first (yellow, not a failure; the array is not refused)

Pending, and not failure, because nothing is wrong with the submission. A missing status blocks the merge too, so
whatever stops this script leaves main closed, not open.

Usage: array_lock.py --repo OWNER/NAME --sha COMMIT [--main REF] [--dry-run] [--require-success]. Standard library
and gh. The exit status is 0, or with --require-success (the table workflow's own commit) 3 when the status is
pending. A pull request's large arrays go to Zenodo with tools/zenodo_deposit.py (zenodo-deposit.yml).
"""
import argparse
import json
import re
import subprocess
import sys

CONTEXT = "array size"
LIMIT = 1024 * 1024
# large files that are not arrays: the table's own data and pages, rewritten by table-page.yml
OWN = re.compile(r"^(table/[^/]+\.(csv|gz|rda)|docs/[^/]+\.html)$")


class LockError(Exception):
    pass


def gh(*args):
    p = subprocess.run(["gh", "api"] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    if p.returncode:
        raise LockError(p.stderr.strip()[-300:])
    return json.loads(p.stdout) if p.stdout.strip() else {}


def blobs(tree):
    """[(path, blob sha, size)] of a recursive tree of the API"""
    if tree.get("truncated") or "tree" not in tree:
        raise LockError("the list of files is not complete")
    return [(e["path"], e["sha"], e["size"]) for e in tree["tree"] if e["type"] == "blob"]


def too_large(head, main):
    have = {sha for _, sha, _ in main}
    return sorted((p, size) for p, sha, size in head if size > LIMIT and sha not in have and not OWN.match(p))


def verdict(large):
    if not large:
        return "success", "no new array file above 1 MiB"
    name = large[0][0].rsplit("/", 1)[-1]
    return "pending", ("%d file%s above 1 MiB go%s to Zenodo before the merge (%s%s; Zenodo deposit workflow)" % (
        len(large), "" if len(large) == 1 else "s", "es" if len(large) == 1 else "", name,
        "" if len(large) == 1 else ", ..."))[:140]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", required=True)
    ap.add_argument("--sha", required=True)
    ap.add_argument("--main", default="main")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--require-success", action="store_true", help="exit 3 when the status is pending")
    a = ap.parse_args(argv)
    if not re.match(r"^[0-9a-f]{40}$", a.sha):
        sys.exit("--sha needs a full commit hash")
    tree = "repos/%s/git/trees/%s?recursive=1"
    large = too_large(blobs(gh(tree % (a.repo, a.sha))), blobs(gh(tree % (a.repo, a.main))))
    state, text = verdict(large)
    print(state + ": " + text)
    for p, size in large:
        print("  %8.1f MiB  %s" % (size / LIMIT, p))
    if not a.dry_run:
        gh("-X", "POST", "repos/%s/statuses/%s" % (a.repo, a.sha), "-f", "state=" + state, "-f", "context=" + CONTEXT,
           "-f", "description=" + text)
    return 3 if a.require_success and state != "success" else 0


if __name__ == "__main__":
    sys.exit(main())
