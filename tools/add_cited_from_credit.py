#!/usr/bin/env python3
"""add_cited_from_credit.py - for every counted step whose first row to reach it is an array whose own
credit gives the size to a published work ("the size" in its credit), append a CITED S7 row from that
work, so that first reached goes to the work by its publication date (CONVENTIONS section 9) and not to
the array on file. Audit 2026-11-28, finding B3.

The size of each CITED row is the one the array's credit attributes to the work; source_detail names the
row it was read from. Works handled (reference id: snapshot_id):
  binary-ks1973          doi:10.1016/0012-365X(73)90098-8 (with Katona 1973, binary-k1973)
  lfsr-sm2025            doi:10.1002/jcd.21963
  orthogoval-cijsss2024  doi:10.5070/C64163845
  mobius-sms2025         arXiv:2510.13122v1

Usage, from the repository root:
    python3 tools/add_cited_from_credit.py YYYY-MM-DD           # dry run
    python3 tools/add_cited_from_credit.py YYYY-MM-DD --apply   # append
"""
import csv, io, sys, datetime, re

DATE = sys.argv[1]
datetime.datetime.strptime(DATE, "%Y-%m-%d")
APPLY = "--apply" in sys.argv[2:]
SNAP = {"binary-ks1973": "doi:10.1016/0012-365X(73)90098-8", "lfsr-sm2025": "doi:10.1002/jcd.21963",
        "orthogoval-cijsss2024": "doi:10.5070/C64163845", "mobius-sms2025": "arXiv:2510.13122v1"}

raw = open("table/ca_table.csv", "rb").read().decode("utf-8")
lines = raw.split("\r\n"); assert lines[-1] == ""
rows = list(csv.reader(lines[:-1])); H = rows[0]; ix = {h: i for i, h in enumerate(H)}
D = [dict(zip(H, r)) for r in rows[1:]]
ids, cnt = {}, {}
for r in D:
    key = (r["t"], r["v"], r["k"]); cnt[key] = cnt.get(key, 0) + 1
    ids["t%s-v%s-k%s-%d" % (r["t"], r["v"], r["k"], cnt[key])] = r
have = {(r["t"], r["v"], r["k"], r["N"], r["snapshot_id"]) for r in D if r["tier"] == "CITED"}
new = []
for f in csv.DictReader(open("table/ca_frame.csv", newline="", encoding="utf-8")):
    r = ids.get(f["first_reached"])
    if not r or r["tier"] == "CITED" or "the size" not in r["notes"]:
        continue
    refs = [b for b in r["builds_on"].split(";") if b in SNAP]
    if not refs:
        sys.exit("no handled work in builds_on of %s: %s" % (f["first_reached"], r["builds_on"]))
    ref = refs[0]; snap = SNAP[ref]
    if (r["t"], r["v"], r["k"], r["N"], snap) in have:
        continue
    m = re.search(r"credit: (.*?\))", r["notes"])
    credit = m.group(1) if m else ""
    detail = ("CA(%s; %s, %s, %s), the size the credit of %s gives to this work: %s" %
              (r["N"], r["t"], r["k"], r["v"], f["first_reached"], credit))
    notes = "credit: %s; entered from the credit of the array on file %s (audit 2026-11-28)" % (credit.split(" (")[0], f["first_reached"])
    builds = "binary-ks1973;binary-k1973" if ref == "binary-ks1973" else ref
    new.append([r["t"], r["v"], r["k"], r["N"], "CITED", "S7", detail, snap, "", "", DATE, notes, "", "",
                r["construction"], builds, ""])
for r in new:
    print("CA(%s; %s, %s, %s) %s" % (r[3], r[0], r[2], r[1], r[7]))
if APPLY and new:
    b = io.StringIO(); w = csv.writer(b, lineterminator="\r\n")
    for r in new:
        w.writerow(r)
    open("table/ca_table.csv", "wb").write((raw + b.getvalue()).encode("utf-8"))
print("%d rows%s" % (len(new), " added" if APPLY else " (dry run)"))
