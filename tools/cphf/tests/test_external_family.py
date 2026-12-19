#!/usr/bin/env python3
"""Covering perfect hash families kept on Zenodo instead of in the repository (tools/external_family.py), end to end.

Usage: python3 tools/cphf/tests/test_external_family.py

Works on a temporary copy of table/ and a git repository in a temporary folder; a small HTTP server on 127.0.0.1
stands for Zenodo (its deposit API and its public file links). No network. Tests:
  own deposit    a submission names its family in external_families.csv (a file, and a zip member): the light
                 check and the exact check download it and pass; --apply lists it in EXTERNAL_FAMILIES.csv,
                 copies nothing into table/certificates, and the consistency checks pass; a later tool reads it
                 through family_path
  refused        a deposit whose bytes differ from the listed SHA-256, a family both in the folder and listed, a
                 family neither in the folder nor listed, a host other than zenodo.org or github.com, a bad header
  consistency    a listing whose SHA-256 differs from CERTIFICATES.csv, or a family both stored and listed
  table deposit  a pull request with a family file above 1 MiB: zenodo_deposit.py plans it, uploads the file byte
                 for byte, checks it from the record, and builds the commit that drops the file and names it in
                 external_families.csv (certificates.csv unchanged); that commit gets the status "array size", and
                 the submission it holds passes the exact check and enters, reading the family from the record
Prints PASS/FAIL per test; exit status 0 only if everything passed.
"""
import csv
import hashlib
import http.server
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, HERE)
import test_certificates as tc  # noqa: E402  (fresh, claim, write_claims, write_how, cert, consistency_problems)
import external_array as ea  # noqa: E402
import external_family as ef  # noqa: E402
import array_lock as al  # noqa: E402
import zenodo_deposit as zd  # noqa: E402

record = tc.record


def family_text(pad=0):
    """CPHF_11_121_3_5 with its columns reversed (a CPHF; tests/test_certificates.py make_subs), with pad bytes of
    comment lines in front"""
    head = "".join("# padding %06d %s\n" % (i, "x" * 80) for i in range(pad // 96 + 1)) if pad else "# reversed\n"
    return head + "".join(" ".join(r[::-1]) + "\n" for r in tc.stored_family("CPHF_11_121_3_5.txt"))


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def write_list(sub, rows, header=None):
    with open(os.path.join(sub, ef.SUB_NAME), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header or ef.SUB_HEADER)
        w.writerows(rows)


def new_sub(root, name, files, listing=None):
    sub = os.path.join(root, "submissions", name)
    os.makedirs(sub)
    for n, text in files.items():
        open(os.path.join(sub, n), "w").write(text)
    tc.write_claims(sub, [tc.claim(5, 3, 121, 2663, "rev.txt")])
    tc.write_how(sub)
    if listing is not None:
        write_list(sub, listing)
    return sub


def light(root, sub):
    return tc.cert([sub, "--table-dir", os.path.join(root, "table"), "--light", "--out", os.path.join(root, "out-" + os.path.basename(sub))])


def own_deposit(tmp):
    root = tc.fresh(tmp)
    os.environ["CA_EXTERNAL_LOCAL_ROOT"] = root
    dep = os.path.join(root, "deposit")
    os.makedirs(dep)
    text = family_text()
    open(os.path.join(dep, "rev.txt"), "w").write(text)
    with zipfile.ZipFile(os.path.join(dep, "fam.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("inner/rev.txt", text)

    sub = new_sub(root, "ext-file", {}, [["rev.txt", "local:deposit/rev.txt", sha(text)]])
    code, out = light(root, sub)
    record("own deposit: the light check downloads the family and passes", code == 0, out)
    sub2 = new_sub(root, "ext-zip", {}, [["rev.txt", "local:deposit/fam.zip::inner/rev.txt", sha(text)]])
    code, out = light(root, sub2)
    record("own deposit: a zip member works the same", code == 0, out)

    tdir = os.path.join(root, "table")
    before = set(os.listdir(os.path.join(tdir, "certificates")))
    code, out = tc.cert([sub, "--table-dir", tdir, "--threads", "2", "--apply"])
    after = set(os.listdir(os.path.join(tdir, "certificates")))
    record("own deposit: the exact check passes and enters the row", code == 0 and "Applied 1 certificate rows" in out, out[-600:])
    record("own deposit: nothing is copied into table/certificates, only EXTERNAL_FAMILIES.csv is added",
           after - before == {ef.TABLE_NAME}, sorted(after - before))
    kept = ef.read_list(os.path.join(tdir, "certificates", ef.TABLE_NAME), ef.TABLE_HEADER)
    listed = list(csv.DictReader(open(os.path.join(tdir, "certificates", "CERTIFICATES.csv"))))
    name = [c["file"] for c in listed if c["file"] in kept]
    record("own deposit: the family is listed with its location and the SHA-256 of CERTIFICATES.csv",
           len(name) == 1 and kept[name[0]]["location"] == "local:deposit/rev.txt"
           and kept[name[0]]["sha256"] == sha(text) == [c for c in listed if c["file"] == name[0]][0]["sha256"],
           (name, kept))
    row = tc.table_rows(root)[-1]
    record("own deposit: the row is VERIFIED and its notes name the deposit",
           row["tier"] == "VERIFIED" and "kept in a deposit at local:deposit/rev.txt" in row["notes"], row["notes"][:300])
    probs = tc.consistency_problems(root)
    record("own deposit: the consistency checks pass", probs == [], probs[:5])
    path, loc = ef.family_path(os.path.join(tdir, "certificates"), name[0])
    record("own deposit: a later tool reads the family from its deposit, checked",
           loc == "local:deposit/rev.txt" and open(path).read() == text, loc)
    code, out = light(root, sub2)
    record("own deposit: the same family again is a duplicate", code != 0 and "already in the table" in out, out[-300:])

    # consistency on a listing that disagrees
    ep = os.path.join(tdir, "certificates", ef.TABLE_NAME)
    good = open(ep).read()
    open(ep, "w").write(good.replace(sha(text), "0" * 64))
    probs = tc.consistency_problems(root)
    record("consistency: a listing whose SHA-256 differs from CERTIFICATES.csv is a problem",
           any("sha256 differs" in p for p in probs), probs[:3])
    open(ep, "w").write(good)
    open(os.path.join(tdir, "certificates", name[0]), "w").write(text)
    probs = tc.consistency_problems(root)
    record("consistency: a family both stored and listed is a problem", any("stored and also listed" in p for p in probs),
           probs[:3])
    os.remove(os.path.join(tdir, "certificates", name[0]))

    # refused
    open(os.path.join(dep, "bad.txt"), "w").write(text.replace("# reversed", "# reversed!"))
    s = new_sub(root, "ext-bad", {}, [["rev.txt", "local:deposit/bad.txt", sha(text)]])
    code, out = light(root, s)
    record("refused: a deposit whose bytes are not the listed SHA-256", code != 0 and "the listing says" in out, out[-300:])
    s = new_sub(root, "ext-both", {"rev.txt": text}, [["rev.txt", "local:deposit/rev.txt", sha(text)]])
    code, out = light(root, s)
    record("refused: a family both in the folder and listed", code != 0 and "also listed" in out, out[-300:])
    s = new_sub(root, "ext-none", {}, None)
    code, out = light(root, s)
    record("refused: a family neither in the folder nor listed", code != 0 and "is missing" in out, out[-300:])
    s = new_sub(root, "ext-host", {}, [["rev.txt", "https://example.com/rev.txt", sha(text)]])
    code, out = light(root, s)
    record("refused: a host other than zenodo.org or github.com", code != 0 and "not one of" in out, out[-300:])
    s = new_sub(root, "ext-hdr", {}, None)
    write_list(s, [["rev.txt", "local:deposit/rev.txt"]], header=["file", "location"])
    code, out = light(root, s)
    record("refused: a list with another header", code != 0 and "header must be" in out, out[-300:])
    os.environ.pop("CA_EXTERNAL_LOCAL_ROOT", None)


# ---------------------------------------------------------------- the table's deposit

class Zenodo:
    """the deposit API and the public file links of Zenodo, as tools/tests_array_lock/test_zenodo_deposit.py"""
    def __init__(self):
        self.files, self.meta, self.published = {}, None, False
        z = self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def reply(self, code, obj=None, raw=None):
                data = raw if raw is not None else json.dumps(obj or {}).encode()
                self.send_response(code)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def body(self):
                return self.rfile.read(int(self.headers.get("Content-Length") or 0))

            def do_POST(self):
                self.body()
                if self.path == "/api/deposit/depositions":
                    return self.reply(201, {"id": 77, "links": {"bucket": z.url + "/bucket/77"}})
                if self.path == "/api/deposit/depositions/77/actions/publish":
                    z.published = True
                    return self.reply(202, {"id": 77, "record_id": 77})
                self.reply(404)

            def do_PUT(self):
                data = self.body()
                if self.path.startswith("/bucket/77/"):
                    z.files[self.path.rsplit("/", 1)[1]] = data
                    return self.reply(201, {})
                if self.path == "/api/deposit/depositions/77":
                    z.meta = json.loads(data)
                    return self.reply(200, {})
                self.reply(404)

            def do_GET(self):
                name = self.path.rsplit("/", 1)[1]
                if not (z.published and self.path.startswith("/records/77/files/") and name in z.files):
                    return self.reply(404)
                self.reply(200, raw=z.files[name])

        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.srv.handle_error = lambda *a: None
        self.url = "http://127.0.0.1:%d" % self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()


def sh(*args, cwd):
    return subprocess.run(args, cwd=cwd, check=True, stdout=subprocess.PIPE, universal_newlines=True).stdout.strip()


def commit_files(repo, files, msg):
    for path, text in files.items():
        full = os.path.join(repo, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "w", newline="").write(text)
        sh("git", "add", path, cwd=repo)
    sh("git", "commit", "-q", "-m", msg, cwd=repo)
    return sh("git", "rev-parse", "HEAD", cwd=repo)


def table_deposit(tmp):
    real_check = ea.check_location

    def local_location(loc, local_root=None):   # the test server is http on 127.0.0.1, not https on zenodo.org
        base, _, member = loc.partition("::")
        if not base.startswith("http://127.0.0.1:"):
            raise ea.ExtError("not the test server: %s" % base)
        return base, member

    ea.check_location = local_location
    env_keep = {k: os.environ.get(k) for k in ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME", "GIT_AUTHOR_EMAIL",
                                               "GIT_COMMITTER_EMAIL", "ZENODO_TOKEN")}
    os.environ["GIT_AUTHOR_NAME"] = os.environ["GIT_COMMITTER_NAME"] = "test"
    os.environ["GIT_AUTHOR_EMAIL"] = os.environ["GIT_COMMITTER_EMAIL"] = "test@example.org"
    old_cwd = os.getcwd()
    repo = os.path.join(tmp, "git")
    os.makedirs(repo)
    try:
        sh("git", "init", "-q", "-b", "main", cwd=repo)
        main0 = commit_files(repo, {"README.md": "table\n"}, "main")
        big = family_text(pad=1100000)            # a family file above 1 MiB (comment lines make it large)
        small = family_text()
        cert_csv = io.StringIO()
        w = csv.writer(cert_csv, lineterminator="\n")
        w.writerow(tc.ck.HEADER)
        for f in ("big.txt", "small.txt"):
            c = tc.claim(5, 3, 121, 2663, f)
            c["credit"] = "Ana Lima, Ben Okafor"
            w.writerow([c.get(x, "") for x in tc.ck.HEADER])
        sh("git", "checkout", "-q", "-b", "pr", cwd=repo)
        head = commit_files(repo, {"submissions/lima-2/certificates.csv": cert_csv.getvalue(),
                                   "submissions/lima-2/big.txt": big, "submissions/lima-2/small.txt": small,
                                   "submissions/lima-2/HOW.md": "Construction: test family\nBuilt from: nothing\n"
                                                                "Program: this test\n"}, "submission")
        sh("git", "checkout", "-q", "main", cwd=repo)
        os.chdir(repo)
        out = os.path.join(tmp, "zout")
        os.makedirs(out)
        entries = zd.plan(head, "main", out)
        record("table deposit: only the family file above 1 MiB goes, as a family",
               [(e["file"], e.get("kind")) for e in entries] == [("big.txt", "family")], entries)
        with zipfile.ZipFile(os.path.join(out, entries[0]["zip"])) as z:
            got = z.read("big.txt").decode()
        record("table deposit: the zip holds the family file byte for byte, and the plan its SHA-256",
               got == big and entries[0]["sha256"] == sha(big))
        zen = Zenodo()
        os.environ["ZENODO_TOKEN"] = "tok"
        zd.verify.__defaults__ = (2, 0)
        rc = zd.main(["upload", "--out", out, "--pr", "9", "--repo", "o/ca-tools", "--base", zen.url])
        rec = json.load(open(os.path.join(out, "record.json")))
        record("table deposit: published, downloaded again and checked", rc == 0 and rec["verified"] is True, rec)
        md = zen.meta["metadata"]
        record("table deposit: the record's creators are the credited authors and its title says hash families",
               [c["name"] for c in md["creators"]] == ["Ana Lima, Ben Okafor"] and "hash families" in md["title"], md)
        buf = io.StringIO()
        old = sys.stdout
        sys.stdout = buf
        rc = zd.main(["branch", "--out", out, "--pr", "9", "--repo", "o/ca-tools", "--branch", "deposit/pr-9",
                      "--author", "lima"])
        sys.stdout = old
        c = buf.getvalue().strip()
        names = sh("git", "ls-tree", "-r", "--name-only", c, cwd=repo).split("\n")
        record("table deposit: the commit drops the large file and keeps the rest",
               rc == 0 and "submissions/lima-2/big.txt" not in names and "submissions/lima-2/small.txt" in names
               and "submissions/lima-2/" + ef.SUB_NAME in names, names)
        record("table deposit: certificates.csv is unchanged",
               sh("git", "show", c + ":submissions/lima-2/certificates.csv", cwd=repo) + "\n" == cert_csv.getvalue())
        lst = list(csv.DictReader(io.StringIO(sh("git", "show", c + ":submissions/lima-2/" + ef.SUB_NAME, cwd=repo) + "\n")))
        record("table deposit: external_families.csv names the record and the SHA-256",
               lst == [dict(file="big.txt", location=zen.url + "/records/77/files/big.zip::big.txt", sha256=sha(big))], lst)
        record("table deposit: the commit gets the status array size",
               al.verdict(al.too_large(zd.tree_of(c), zd.tree_of("main")))[0] == "success")
        record("table deposit: the commit message says hash families",
               sh("git", "log", "-1", "--format=%s", c, cwd=repo).startswith("Move the hash families above 1 MiB"))
        record("table deposit: the commit sits on the merge base", sh("git", "rev-parse", c + "^", cwd=repo) == main0)

        # the submission as the deposit branch holds it: checked and entered, reading big.txt from the record
        root = tc.fresh(tmp)
        sub = os.path.join(root, "submissions", "lima-2")
        os.makedirs(sub)
        for n in names:
            if n.startswith("submissions/lima-2/"):
                open(os.path.join(sub, n.rsplit("/", 1)[1]), "w").write(
                    sh("git", "show", "%s:%s" % (c, n), cwd=repo) + "\n")
        # both claims name the same family (big.txt only has comments in front), so enter big.txt alone
        tc.write_claims(sub, [dict(tc.claim(5, 3, 121, 2663, "big.txt"), credit="Ana Lima, Ben Okafor")])
        os.chdir(old_cwd)
        code, out2 = tc.cert([sub, "--table-dir", os.path.join(root, "table"), "--threads", "2", "--apply"])
        row = tc.table_rows(root)[-1]
        record("table deposit: the submission enters VERIFIED, its family read from the record",
               code == 0 and row["tier"] == "VERIFIED" and "kept in a deposit at " + zen.url in row["notes"], out2[-500:])
        probs = tc.consistency_problems(root)
        record("table deposit: the consistency checks pass", probs == [], probs[:5])
    finally:
        os.chdir(old_cwd)
        ea.check_location = real_check
        for k, v in env_keep.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def main():
    tmp = tempfile.mkdtemp(prefix="extfam-")
    try:
        own_deposit(tmp)
        table_deposit(tmp)
    finally:
        shutil.rmtree(tmp, True)
    bad = [n for n, ok in tc.RESULTS if not ok]
    print("\n%d passed, %d failed" % (len(tc.RESULTS) - len(bad), len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
