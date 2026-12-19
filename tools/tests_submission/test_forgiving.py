#!/usr/bin/env python3
"""Tests of what tools/check_submission.py and tools/provenance.py accept from people who write files their
own way (R, Excel, a text editor), and what they still refuse.

Cases, array files: R's write.table output (a quoted header line, a first column of row numbers) reads the same
as the clean file; a byte-order mark; semicolons; a header line alone; row numbers
alone. Still refused: a first column of 1..N in a file with N <= v rows (it could be symbols), a header line
that is not all names, a stray word inside the array, a gzip-compressed file.

Cases, claims.csv: R's empty first column of row numbers is dropped; NA in notes reads as empty; NA in
source_detail is empty and fails; columns in another order are put back in order; a missing file column
is filled when each claim matches one array file by name (CA_N_t_k_v.txt or caN.t.k.v.txt); when a claim has no
matching file the claim says so. Refused: semicolons as
the separator, a file that is not UTF-8, a column given twice.

Cases, provenance: HOW.md in any capitalisation is found; two of them is a problem; the surname Na is a real
name; a credit of NA is empty.

Usage: test_forgiving.py   (prints PASS/FAIL lines and a summary; exit 1 on a failure)
"""
import gzip
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, os.path.join(REPO, "table"))
import check_submission as cs  # noqa: E402
import provenance  # noqa: E402

FAILS = []


def check(name, cond, detail=""):
    print(("PASS  " if cond else "FAIL  ") + name + ("" if cond else "  " + str(detail)))
    if not cond:
        FAILS.append(name)


def oa9():
    return [[a, b, (a + b) % 3, (a + 2 * b) % 3] for a in range(3) for b in range(3)]


def write(d, name, text, mode="w", encoding="utf-8"):
    p = os.path.join(d, name)
    if mode == "wb":
        with open(p, "wb") as f:
            f.write(text)
    else:
        with open(p, "w", encoding=encoding, newline="") as f:
            f.write(text)
    return p


def parse(p, v=3):
    adj = []
    try:
        rows, _ = cs.parse_array(p, v, adj)
        return rows, adj, None
    except Exception as e:  # noqa: BLE001  (the error is the result under test)
        return None, adj, str(e)


def arrays(d):
    rows = oa9()
    clean = "\n".join(" ".join(map(str, r)) for r in rows) + "\n"
    r_style = ('"V1" "V2" "V3" "V4"\n' +
               "\n".join('"%d" %s' % (i, " ".join(map(str, r))) for i, r in enumerate(rows, 1)) + "\n")
    ref, _, _ = parse(write(d, "clean.txt", clean))
    check("clean file reads", ref == rows, ref)

    got, adj, err = parse(write(d, "r.txt", r_style))
    check("R write.table output reads as the clean file", got == rows, err or got)
    check("R output: both changes are reported", len(adj) == 2, adj)

    gz = os.path.join(d, "r.txt.gz")
    with gzip.open(gz, "wt") as f:
        f.write(r_style)
    got, _, err = parse(gz)
    check("a gzip-compressed file is refused (the 50 MiB limit is on plain text)",
          got is None and "gzip" in (err or ""), err)

    got, _, err = parse(write(d, "bom.txt", "﻿" + clean))
    check("a byte-order mark is ignored", got == rows, err)

    got, _, err = parse(write(d, "semi.txt", clean.replace(" ", ";")))
    check("semicolons separate entries", got == rows, err)

    got, adj, err = parse(write(d, "head.txt", "a b c d\n" + clean))
    check("a header line of names alone is skipped", got == rows and len(adj) == 1, err or adj)

    numbered = "\n".join("%d %s" % (i, " ".join(map(str, r))) for i, r in enumerate(rows, 1)) + "\n"
    got, adj, err = parse(write(d, "num.txt", numbered))
    check("a first column of row numbers alone is dropped", got == rows and len(adj) == 1, err or adj)

    # three rows, v = 3: a first column 1, 2, 3 could be symbols, so it stays
    short = "1 0 0\n2 1 1\n3 2 2\n"
    got, adj, err = parse(write(d, "short.txt", short), v=4)
    check("1..N with N <= v is kept as a column", got is not None and len(got[0]) == 3 and not adj, err or got)

    got, _, err = parse(write(d, "mixed.txt", "V1 2 V3 V4\n" + clean))
    check("a first line that is not all names is refused", got is None, got)

    got, _, err = parse(write(d, "word.txt", clean + "end\n"))
    check("a stray word in the array is refused", got is None, got)

    got, _, err = parse(write(d, "emptyq.txt", "\n".join('%s ""' % " ".join(map(str, r)) for r in rows) + "\n"))
    check("an empty quoted entry is refused, not dropped", got is None and "empty" in (err or ""), got)


def claims(d):
    rows = oa9()
    sub = os.path.join(d, "sub")
    os.mkdir(sub)
    write(sub, "CA_9_2_4_3.txt", "\n".join(" ".join(map(str, r)) for r in rows) + "\n")
    std = ",".join(cs.CLAIMS_HEADER)

    def read(text, encoding="utf-8"):
        p = write(sub, "claims.csv", text, encoding=encoding)
        return cs.read_claims_file(p, sub)

    line = "2,3,4,9,CA_9_2_4_3.txt,s,orthogonal array,oa-bush1952,Ana Na,"
    h, body, adj = read(std + "\n" + line + "\n")
    check("standard claims.csv reads unchanged", h == cs.CLAIMS_HEADER and not adj, adj)

    h, body, adj = read('"",' + std + '\n"1",' + line + "\n")
    check("R's row-number column is dropped", h == cs.CLAIMS_HEADER and any("row numbers" in a for a in adj), adj)

    def refused(text, encoding="utf-8"):
        try:
            read(text, encoding)
            return None
        except cs.ClaimError as e:
            return str(e)

    e = refused((std + "\n" + line + "\n").replace(",", ";"))
    check("a semicolon claims.csv is refused (other tools read it with commas)", e and "semicolon" in e, e)
    e = refused(std + "\n" + line.replace("Ana Na", "Zoë Na") + "\n", encoding="cp1252")
    check("a claims.csv that is not UTF-8 is refused", e and "UTF-8" in e, e)
    e = refused(std + ",N\n" + line + "10\n")
    check("a column given twice is refused", e and "more than once" in e, e)
    e = refused(std.replace(",credit", ", credit") + "\n" + line + "\n")
    check("spaces around a column name are refused", e and "spaces" in e, e)
    e = refused(std + "\n" + line + '"' + "x" * 140000 + '"\n')
    check("an overlong field is a clear error, not a crash", e and "CSV" in e, e)

    h, body, adj = read(std + "\n" + line.replace(",s,", ",NA,") + "\n")
    check("NA in source_detail reads as empty", body and body[0][5] == "", body)

    h, body, adj = read(std + "\n" + line + "NA\n")
    check("NA in notes reads as empty", body and body[0][-1] == "", body)

    hdr = ["file"] + [c for c in cs.CLAIMS_HEADER if c != "file"]
    vals = dict(zip(cs.CLAIMS_HEADER, line.split(",")))
    h, body, adj = read(",".join(hdr) + "\n" + ",".join(vals[c] for c in hdr) + "\n")
    check("columns in another order are put in order", h == cs.CLAIMS_HEADER and body[0][4] == "CA_9_2_4_3.txt",
          (h, body))

    nofile = [c for c in cs.CLAIMS_HEADER if c != "file"]
    h, body, adj = read(",".join(nofile) + "\n" + ",".join(vals[c] for c in nofile) + "\n")
    check("the file column is filled from the array name", body and body[0][4] == "CA_9_2_4_3.txt", (h, body, adj))

    os.rename(os.path.join(sub, "CA_9_2_4_3.txt"), os.path.join(sub, "ca9.2.4.3.txt"))
    h, body, adj = read(",".join(nofile) + "\n" + ",".join(vals[c] for c in nofile) + "\n")
    check("the file column is filled from an R-style name", body and body[0][4] == "ca9.2.4.3.txt", (h, body))

    os.remove(os.path.join(sub, "ca9.2.4.3.txt"))
    h, body, adj = read(",".join(nofile) + "\n" + ",".join(vals[c] for c in nofile) + "\n")
    check("a claim with no array file is not given one", not body or not body[0][4].endswith(".txt"), body)


def how_and_credit(d):
    sub = os.path.join(d, "howsub")
    os.mkdir(sub)
    write(sub, "How.md", "x")
    check("How.md is found", provenance.how_path(sub) == os.path.join(sub, "How.md"), provenance.how_path(sub))
    write(sub, "how.md", "x")
    found = sorted(os.listdir(sub))
    if len(found) == 2:   # a case-insensitive file system would make these one file
        write(sub, "claims.csv", "t\n")
        probs = provenance.how_problems(sub, "howsub")
        check("two HOW files are a problem", probs and "keep one" in probs[0], probs)
    sub2 = os.path.join(d, "howsub2")
    os.mkdir(sub2)
    write(sub2, "claims.csv", "t\n")
    base = "Construction: Singer-cycle CPHF\n\nProgram: https://example.org/code, seed 7\n\nAI tools used: no\n"
    for ans in ("N/A", "n/a", "NA", "none", "Nothing", "nothing (written down from the formula)", "N/A, built from scratch"):
        write(sub2, "HOW.md", base + "\nBuilt from: %s\n" % ans)
        probs = provenance.how_problems(sub2, "howsub2")
        check("Built from: %s is accepted" % ans, probs == [], probs)
    for ans in ("unknown", "?", "TBD", ""):
        write(sub2, "HOW.md", base + "\nBuilt from: %s\n" % ans)
        probs = provenance.how_problems(sub2, "howsub2")
        check("Built from: %r is still empty" % ans, any("Built from" in p and "empty" in p for p in probs), probs)
    write(sub2, "HOW.md", "AI tools used: no\nConstruction: N/A\nBuilt from: N/A\nProgram: none\n")
    probs = provenance.how_problems(sub2, "howsub2")
    check("N/A is still refused for Construction and Program",
          any("Construction" in p for p in probs) and any("Program" in p for p in probs)
          and not any("Built from" in p for p in probs), probs)
    write(sub2, "HOW.md", "Construction: x search\nProgram: run.py\n")
    probs = provenance.how_problems(sub2, "howsub2")
    check("a missing Built from says what to write", any('Built from: N/A' in p for p in probs), probs)
    check("the surname Na is a real name", provenance.credit_problem("Ana Na") is None,
          provenance.credit_problem("Ana Na"))
    check("credit NA is empty", "empty" in (provenance.credit_problem("NA") or ""))
    check("credit with NA beside a name is refused", provenance.credit_problem("Jo Smith; NA") is not None)
    check("credit n/a is still refused", provenance.credit_problem("n/a") is not None)
    for c in ("na", "Na", "nan", "N.A."):
        check("credit %r alone is refused" % c, provenance.credit_problem(c) is not None)


def builds_on_kinds():
    import builds_on
    refs = {"oa-bush1952": {}}
    _, _, errs = builds_on.parse("the affine plane trick", refs)
    check("builds_on in words is a note for the maintainer", errs and all(isinstance(e, builds_on.Unknown) for e in errs), errs)
    _, _, errs = builds_on.parse("new is not an id in", refs)
    check("a malformed new stays a failure, whatever it says", errs and not any(isinstance(e, builds_on.Unknown) for e in errs), errs)
    _, _, errs = builds_on.parse("", refs)
    check("an empty builds_on stays a failure", errs and not any(isinstance(e, builds_on.Unknown) for e in errs), errs)


def main():
    with tempfile.TemporaryDirectory() as d:
        arrays(d)
        claims(d)
        how_and_credit(d)
        builds_on_kinds()
    print("%d failure%s" % (len(FAILS), "" if len(FAILS) == 1 else "s"))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
