#!/usr/bin/env python3
"""external_family - covering perfect hash families kept on Zenodo instead of in the repository.

Main takes no new file above 1 MiB (tools/array_lock.py). A family file that large stays in a public deposit
(a Zenodo record, or a release of this repository) and is named instead of added, as arrays are in external.csv.
Everything else about the family is unchanged: the claim in certificates.csv, its credit and its exact check.

In a submission, submissions/<slug>/external_families.csv lists the families of certificates.csv that are not in
the folder:

    file,location,sha256

file is the name in the file column of certificates.csv. location is the https URL of the family file on
zenodo.org or github.com, or of a zip archive followed by "::" and the member name, as in external.csv. sha256 is
the SHA-256 of the family file's bytes exactly as they are downloaded (what sha256sum prints for the file).

In the table, table/certificates/EXTERNAL_FAMILIES.csv lists the families of CERTIFICATES.csv that are kept in a
deposit instead of in table/certificates/:

    file,location,sha256,bytes

with the same sha256 as the family's line in CERTIFICATES.csv. A family is stored or listed here, never both.

Every tool that reads a family (tools/check_certificates.py, tools/check_upgrades.py) calls family_path(), which
gives the stored file or downloads the deposit and refuses it unless its SHA-256 is the listed one. The download
is the one of tools/external_array.py (hosts zenodo.org and github.com only, resumed, a zip member read alone).

Usage:
  external_family.py --fetch LOCATION SHA256 OUT    download a family, check its SHA-256, write it to OUT
  external_family.py --sha256 FILE                  the SHA-256 to put in external_families.csv

Standard library only. The environment variable CA_EXTERNAL_LOCAL_ROOT (tests only) lets locations of the form
local:<path> read files under that folder.
"""
import argparse
import atexit
import csv
import hashlib
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import external_array as ea  # noqa: E402

SUB_NAME = "external_families.csv"
TABLE_NAME = "EXTERNAL_FAMILIES.csv"
SUB_HEADER = ["file", "location", "sha256"]
TABLE_HEADER = ["file", "location", "sha256", "bytes"]
HEX64 = re.compile(r"^[0-9a-f]{64}$")


class FamilyError(Exception):
    pass


def local_root():
    return os.environ.get("CA_EXTERNAL_LOCAL_ROOT") or None


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def read_list(path, header):
    """{file: row} of a list, or {} when there is none; a wrong header or line is an error"""
    if not os.path.isfile(path):
        return {}
    if os.path.islink(path):
        raise FamilyError("%s is a symbolic link" % path)
    out = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        rd = csv.reader(f)
        hdr = [h.strip() for h in next(rd, [])]
        if hdr != header:
            raise FamilyError("%s: the header must be %s" % (os.path.basename(path), ",".join(header)))
        for rec in rd:
            if not any(x.strip() for x in rec):
                continue
            if len(rec) != len(header):
                raise FamilyError("%s: a line has %d fields, expected %d" % (os.path.basename(path), len(rec), len(header)))
            r = {h: x.strip() for h, x in zip(header, rec)}
            if not r["file"] or r["file"] in out:
                raise FamilyError("%s: file %r is empty or named twice" % (os.path.basename(path), r["file"]))
            if not HEX64.match(r["sha256"]):
                raise FamilyError("%s: %s: sha256 is not 64 lowercase hex digits" % (os.path.basename(path), r["file"]))
            try:
                ea.check_location(r["location"], local_root())
            except ea.ExtError as e:
                raise FamilyError("%s: %s: %s" % (os.path.basename(path), r["file"], e))
            out[r["file"]] = r
    return out


def listing(folder):
    """{file: row} of the deposits named in a folder: external_families.csv of a submission, or
    EXTERNAL_FAMILIES.csv of table/certificates"""
    if os.path.isfile(os.path.join(folder, TABLE_NAME)):
        return read_list(os.path.join(folder, TABLE_NAME), TABLE_HEADER)
    return read_list(os.path.join(folder, SUB_NAME), SUB_HEADER)


_CACHE = {}          # (location, sha256) -> downloaded and checked file
_DIR = []


def _cache_dir():
    if not _DIR:
        _DIR.append(tempfile.mkdtemp(prefix="cafam-"))
        atexit.register(shutil.rmtree, _DIR[0], True)
    return _DIR[0]


def fetch(location, sha, out=None):
    """download the family at location, refuse it unless its SHA-256 is sha; returns the path (out, or a file of
    this run's cache, downloaded once per location)"""
    if not HEX64.match(sha or ""):
        raise FamilyError("sha256 %r is not 64 lowercase hex digits" % sha)
    path = _CACHE.get((location, sha))
    if path is None or not os.path.isfile(path):
        work = tempfile.mkdtemp(dir=_cache_dir())
        try:
            raw = ea.download(location, work, local_root())
        except ea.ExtError as e:
            raise FamilyError("%s: %s" % (location, e))
        except OSError as e:
            raise FamilyError("%s: download failed: %s" % (location, e))
        got = sha256_file(raw)
        if got != sha:
            raise FamilyError("%s: the file downloaded has SHA-256 %s, the listing says %s" % (location, got, sha))
        path = os.path.join(work, "family.txt")
        shutil.move(raw, path)
        _CACHE[(location, sha)] = path
    if out:
        shutil.copyfile(path, out)
        return out
    return path


def family_path(folder, name):
    """(path, location) of the family file name of a submission folder or of table/certificates: the stored file
    (location None), else its deposit downloaded and checked. A family both stored and listed is an error."""
    stored = os.path.join(folder, *name.split("/"))
    ext = listing(folder).get(name)
    if ext is not None and os.path.exists(stored):
        raise FamilyError("family %s is in the folder and also listed as kept in a deposit" % name)
    if ext is None:
        return stored, None
    return fetch(ext["location"], ext["sha256"]), ext["location"]


def url_of(location):
    """a link a browser can open: the record's file, without the zip member"""
    return location.partition("::")[0]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--fetch", nargs=3, metavar=("LOCATION", "SHA256", "OUT"))
    ap.add_argument("--sha256", metavar="FILE")
    a = ap.parse_args(argv)
    try:
        if a.fetch:
            fetch(a.fetch[0], a.fetch[1], a.fetch[2])
            print("%s: SHA-256 %s matches" % (a.fetch[2], a.fetch[1]))
        elif a.sha256:
            print(sha256_file(a.sha256))
        else:
            ap.error("give --fetch or --sha256")
    except FamilyError as e:
        print("external_family: %s" % e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
