#!/usr/bin/env python3
"""move_to_deposit - move large stored arrays out of the repository into a Zenodo record.

The repository keeps the arrays of table/MANIFEST.csv in table/arrays (limit: consistency.py MAX_STORE_BYTES).
An array kept in a public deposit is listed in table/EXTERNAL.csv instead, with the same sha256, and is read
from there by tools/external_array.py. An array is in one of the two lists, never both. This tool moves the
large ones from the first to the second in two steps, with the upload to Zenodo done by hand in between.

  move_to_deposit.py pack [--above BYTES] [--out DIR]
        Pick every stored array file larger than BYTES on disk (default 1 MiB), at most 98 (the largest first), and
        write one zip per array to DIR (CA_N_t_k_v.zip holding CA_N_t_k_v.txt), DIR/LIST.csv (member, sha256,
        bytes, t, v, k, N, source_id) and DIR/README.txt (what the record is). Changes nothing in the table.
        Upload every file of DIR to one new Zenodo record (or a new version of the previous one)
        and publish it.

  move_to_deposit.py apply --record ID [--out DIR] [--seconds S]
        For every member of DIR/LIST.csv: download it from https://zenodo.org/records/ID/files/CA_N_t_k_v.zip and check
        its sha256 (stops at the first mismatch, before any change), then add its line to table/EXTERNAL.csv,
        remove its MANIFEST line and its file, and, if the MANIFEST line carried a constant-row count, record
        the count in table/constant_rows.csv with tools/constant_rows_table.py. Table rows do not change.
        Then run tools/build_frame.py, tools/consistency.py --write (the generated counts in table/README.md)
        and tools/consistency.py --check. An array that a construction certificate names as stored
        (table/constructions/CONSTRUCTIONS.csv) stays in the repository.

Standard library only (the download uses tools/external_array.py).
"""
import argparse
import csv
import datetime
import gzip
import hashlib
import io
import os
import subprocess
import sys
import tempfile
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "tools"))
ARRAYS = os.path.join(REPO, "table", "arrays")
MANIFEST = os.path.join(REPO, "table", "MANIFEST.csv")
EXTERNAL = os.path.join(REPO, "table", "EXTERNAL.csv")
CONSTANT_ROWS = os.path.join(REPO, "table", "constant_rows.csv")
MAX_ARRAYS = 98      # Zenodo takes 100 files per record: the zips, LIST.csv and README.txt
LIST_HEADER = ["member", "sha256", "bytes", "t", "v", "k", "N", "source_id"]


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def plain_bytes(path):
    with open(path, "rb") as f:
        data = f.read()
    return gzip.decompress(data) if path.endswith(".gz") else data


def pack(a):
    _, man = read_csv(MANIFEST)
    os.makedirs(a.out, exist_ok=True)
    # a construction certificate names its stored array (CONSTRUCTIONS.csv "stored"): that array stays
    _, cons = read_csv(os.path.join(REPO, "table", "constructions", "CONSTRUCTIONS.csv"))
    pinned = {c["stored"] for c in cons if c.get("stored")}
    chosen = [m for m in man if os.path.getsize(os.path.join(ARRAYS, m["file"])) > a.above and m["file"] not in pinned]
    if not chosen:
        print("no stored array is larger than %d bytes" % a.above)
        return 0
    chosen = sorted(chosen, key=lambda m: os.path.getsize(os.path.join(ARRAYS, m["file"])), reverse=True)
    if len(chosen) > MAX_ARRAYS:
        print("%d arrays qualify; this record takes the %d largest (Zenodo: 100 files per record), run again "
              "after apply for the rest" % (len(chosen), MAX_ARRAYS))
        chosen = chosen[:MAX_ARRAYS]
    rows = []
    for m in sorted(chosen, key=lambda m: m["file"]):
        data = plain_bytes(os.path.join(ARRAYS, m["file"]))
        sha = hashlib.sha256(data).hexdigest()
        if sha != m["sha256"]:
            sys.exit("%s: sha256 %s is not the MANIFEST value %s" % (m["file"], sha, m["sha256"]))
        member = m["file"][:-3] if m["file"].endswith(".gz") else m["file"]
        zname = member[:-4] + ".zip"
        with zipfile.ZipFile(os.path.join(a.out, zname), "w", zipfile.ZIP_DEFLATED, compresslevel=9,
                             allowZip64=True) as z:
            z.writestr(member, data)
        rows.append(dict(member=zname + "::" + member, sha256=sha, bytes=len(data), t=m["t"], v=m["v"], k=m["k"],
                         N=m["N"], source_id=m["source_id"]))
    write_csv(os.path.join(a.out, "LIST.csv"), LIST_HEADER, rows)
    with open(os.path.join(a.out, "README.txt"), "w") as f:
        f.write("Covering arrays of the ca-tools table (https://github.com/chrispbsmolen/ca-tools), kept here\n"
                "instead of in the repository because of their size. %d arrays, each in its own zip holding one\n"
                "plain-text file (one row per line, symbols 0 to v-1 separated by spaces, NA for a free entry). LIST.csv\n"
                "gives each file's sha256, which is the array_sha256 of its row in table/ca_table.csv. Credit,\n"
                "source and construction of every array are on its table row. Arrays that came from another\n"
                "source keep that source's terms (ca-tools LICENSE-DATA).\n" % len(rows))
    size = sum(os.path.getsize(os.path.join(a.out, r["member"].split("::")[0])) for r in rows)
    print("%d arrays, %.1f MB on disk in the repository, %.1f MB of zips in %s" % (
        len(rows), sum(os.path.getsize(os.path.join(ARRAYS, m["file"])) for m in chosen) / 1e6, size / 1e6, a.out))
    print("Upload every file in %s (%d zips, LIST.csv, README.txt) to one Zenodo record and publish it."
          % (a.out, len(rows)))
    return 0


def apply(a):
    import external_array
    _, lst = read_csv(os.path.join(a.out, "LIST.csv"))
    mhdr, man = read_csv(MANIFEST)
    ehdr, ext = read_csv(EXTERNAL)
    by_sha = {m["sha256"]: m for m in man}
    base = "https://zenodo.org/records/%s/files" % a.record
    today = datetime.date.today().isoformat()
    # 1. every member is on Zenodo and hashes to its MANIFEST value, before anything changes
    with tempfile.TemporaryDirectory() as tmp:
        for i, r in enumerate(lst, 1):
            if r["sha256"] not in by_sha:
                sys.exit("%s is not in table/MANIFEST.csv (moved already?)" % r["member"])
            if a.local:   # tests: read the zip from DIR instead of Zenodo
                path = external_array.download("local:" + r["member"], tmp, local_root=a.out)
            else:
                path = external_array.download("%s/%s" % (base, r["member"]), tmp)
            data = plain_bytes(path) if path.endswith(".gz") else open(path, "rb").read()
            if hashlib.sha256(data).hexdigest() != r["sha256"]:
                sys.exit("%s: the copy on Zenodo does not hash to %s; nothing changed" % (r["member"], r["sha256"]))
            os.remove(path)
            print("checked %d/%d %s" % (i, len(lst), r["member"]), flush=True)
    # 2. the lists and the files
    moved = {r["sha256"] for r in lst}
    counts = []
    for r in lst:
        m = by_sha[r["sha256"]]
        status = "screened" if m["status"] == "screened" else "verified"
        ext.append(dict(sha256=r["sha256"], t=m["t"], v=m["v"], k=m["k"], N=m["N"], bytes=r["bytes"],
                        location="%s/%s" % (base, r["member"]), status=status,
                        source_detail="%s; kept in Zenodo record %s since %s (was table/arrays/%s)"
                                      % (m["source_detail"], a.record, today, m["file"]),
                        verify_stamp=m["verify_stamp"]))
        if (m.get("constant_rows") or "").isdigit() and status == "verified":
            counts.append((m, r))
    write_csv(EXTERNAL, ehdr, ext)
    # MANIFEST keeps its own quoting: drop the moved lines from the file as it is
    gone = {by_sha[s]["file"] for s in moved}
    with open(MANIFEST, encoding="utf-8", newline="") as f:
        lines = f.read().split("\n")
    keep = [lines[0]] + [ln for ln in lines[1:] if ln and next(csv.reader([ln]))[0] not in gone]
    with open(MANIFEST, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(keep) + "\n")
    # 3. constant-row counts move from MANIFEST to table/constant_rows.csv (recomputed, with witness rows)
    if counts:
        chdr, crs = read_csv(CONSTANT_ROWS)
        have = {c["array_sha256"] for c in crs}
        for m, r in counts:
            if r["sha256"] in have:
                continue
            line = subprocess.run([sys.executable, os.path.join(REPO, "tools", "constant_rows_table.py"), "count",
                                   os.path.join(ARRAYS, m["file"]), m["v"], r["sha256"], "--seconds", str(a.seconds)],
                                  check=True, capture_output=True, text=True).stdout.strip().splitlines()[-1]
            crs.append(dict(zip(chdr, next(csv.reader([line])))))
            if not crs[-1]["constant_rows"].isdigit():
                sys.exit("constant_rows_table.py gave %r for %s" % (line, m["file"]))
            print("constant rows %s: MANIFEST %s, recorded %s" % (m["file"], m["constant_rows"], crs[-1]["constant_rows"]))
        crs.sort(key=lambda c: c["array_sha256"])
        write_csv(CONSTANT_ROWS, chdr, crs)
    for r in lst:
        os.remove(os.path.join(ARRAYS, by_sha[r["sha256"]]["file"]))
    print("moved %d arrays to %s" % (len(lst), base))
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("pack", "apply"):
        s = sub.add_parser(name)
        s.add_argument("--out", default=os.path.join(REPO, "..", "deposit_out"))
    sub.choices["pack"].add_argument("--above", type=int, default=1024 * 1024)
    sub.choices["apply"].add_argument("--record", required=True)
    sub.choices["apply"].add_argument("--seconds", type=int, default=60)
    sub.choices["apply"].add_argument("--local", action="store_true", help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    return pack(a) if a.cmd == "pack" else apply(a)


if __name__ == "__main__":
    sys.exit(main())
