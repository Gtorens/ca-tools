#!/usr/bin/env python3
"""add_ck_cited.py - appends to table/ca_table.csv, as CITED S7 rows, the strength 4 binary sizes of
Colbourn and Keri 2009 that the table did not credit to them, CA(24; 4, 12, 2), CA(46; 4, 24, 2)
and CA(56; 4, 29, 2).

Source: C. J. Colbourn and G. Keri, Binary covering arrays and existentially closed graphs, in:
Coding and Cryptology (IWCC 2009), LNCS 5557 (2009) 22-33, doi:10.1007/978-3-642-01877-0_3.

Colbourn's table credits k = 21, 22 and 25 to "Cyclic (Colbourn-Keri)" and gives k = 12 and 24 to
the later cyclotomy paper (cyclotomy-c2010), so the same sizes in the 2009 paper were not credited.
The paper's starter vectors are transcribed in the R package CAs (U. Groemping) as
ColbournKeriStarters and ColbournKeriCombis. CAs::CS_CK(k, t = 4) rebuilds each array from them,
and ca_verify checked all three exactly (CAs 0.25.2, 2026-11-30).

Usage, from the repository root:
    python3 tools/add_ck_cited.py YYYY-MM-DD           # dry run
    python3 tools/add_ck_cited.py YYYY-MM-DD --apply   # append
"""
import csv, io, sys, datetime

DATE = sys.argv[1]
datetime.datetime.strptime(DATE, "%Y-%m-%d")
APPLY = "--apply" in sys.argv[2:]
DOI = "doi:10.1007/978-3-642-01877-0_3"
SIZES = ((12, 24), (24, 46), (29, 56))

raw = open("table/ca_table.csv", "rb").read().decode("utf-8")
lines = raw.split("\r\n"); assert lines[-1] == ""
rows = list(csv.reader(lines[:-1]))
assert rows[0][:5] == ["t", "v", "k", "N", "tier"] and len(rows[0]) == 17
if any(r[7] == DOI and r[4] == "CITED" for r in rows[1:]):
    sys.exit("the rows of add_ck_cited.py are already in the table")
new = []
for k, N in SIZES:
    detail = ("Colbourn and Keri, Binary covering arrays and existentially closed graphs, IWCC 2009, LNCS 5557 "
              "(2009) 22-33, cyclic construction from a starter vector: CA(%d; 4, %d, 2)" % (N, k))
    notes = ("credit: C. J. Colbourn and G. Keri 2009 (the size, %s); the paper's starters are transcribed in the "
             "R package CAs as ColbournKeriStarters, and CAs::CS_CK(%d, t = 4) in CAs 0.25.2 rebuilds an array of "
             "this size, checked exactly with ca_verify on 2026-11-30" % (DOI, k))
    new.append([4, 2, k, N, "CITED", "S7", detail, DOI, "", "", DATE, notes, "", "",
                "Cyclic (Colbourn-Keri)", "cyclic-ck2009", ""])
for r in new:
    print("CA(%d; 4, %d, 2)" % (r[3], r[2]))
if APPLY:
    b = io.StringIO(); w = csv.writer(b, lineterminator="\r\n")
    for r in new:
        w.writerow(r)
    open("table/ca_table.csv", "wb").write((raw + b.getvalue()).encode("utf-8"))
    print("%d CITED S7 rows added; date %s" % (len(new), DATE))
else:
    print("dry run: %d rows" % len(new))
