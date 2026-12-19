#!/usr/bin/env python3
"""add_bb_eq1_cited.py - appends the CITED S7 row CA(142506; 10, 29, 2) of Torres-Jimenez,
Izquierdo-Marquez, Gonzalez-Gomez and Avila-George 2015 (MICAI, LNAI 9413), Table 2 (s=19).

The table prints 142,596. The paper gives every array of Table 2 by its Eq. 1, the union of the
weight classes (k-t+1)j + (floor(t/2) mod (k-t+1)), and says Eq. 1 "is the CA itself". For t = 10,
k = 29 these are the weights 5 and 25: C(29,5) + C(29,25) = 118,755 + 23,751 = 142,506. The printed
value is a misprint (item141_curve/step2_cited NOTES, step 3). add_bin_t7_cited.py left the cell out;
CONVENTIONS section 9 (2026-11-28) now enters the value the construction gives.

Usage: python3 tools/add_bb_eq1_cited.py YYYY-MM-DD [--apply]
"""
import csv, io, sys, datetime, math

DATE = sys.argv[1]; datetime.datetime.strptime(DATE, "%Y-%m-%d")
APPLY = "--apply" in sys.argv[2:]
DOI = "doi:10.1007/978-3-319-27060-9_13"
t, k = 10, 29
m = k - t + 1; c = (t // 2) % m
N = sum(math.comb(k, m * j + c) for j in range(k // m + 1) if m * j + c <= k)
assert N == 142506
raw = open("table/ca_table.csv", "rb").read().decode("utf-8")
lines = raw.split("\r\n"); assert lines[-1] == ""
rows = list(csv.reader(lines[:-1]))
if any(r[0] == "10" and r[2] == "29" and r[3] == str(N) and r[7] == DOI for r in rows[1:]):
    sys.exit("already in the table")
row = [t, 2, k, N, "CITED", "S7",
       "Torres-Jimenez, Izquierdo-Marquez, Gonzalez-Gomez and Avila-George, MICAI 2015, LNAI 9413, pp. 1-20, "
       "Table 2 p.14 (s=19), printed 142596; Eq. 1 (weights 5 and 25) gives CA(142506; 10, 29, 2), the value entered",
       DOI, "", "", DATE,
       "credit: J. Torres-Jimenez, I. Izquierdo-Marquez, A. Gonzalez-Gomez and H. Avila-George 2015 (the construction "
       "and the size, %s, Eq. 1 and Table 2 p.14 (s=19); the table prints 142596, a misprint of the Eq. 1 value); "
       "no array file checked here" % DOI,
       "", "", "direct construction from binomial coefficients: a union of weight classes chosen by branch and bound "
       "(Torres-Jimenez, Izquierdo-Marquez, Gonzalez-Gomez and Avila-George 2015)", "direct-tiga2015", ""]
print("CA(%d; %d, %d, 2)" % (N, t, k))
if APPLY:
    b = io.StringIO(); csv.writer(b, lineterminator="\r\n").writerow(row)
    open("table/ca_table.csv", "wb").write((raw + b.getvalue()).encode("utf-8")); print("added")
