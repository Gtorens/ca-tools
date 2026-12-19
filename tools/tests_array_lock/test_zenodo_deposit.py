#!/usr/bin/env python3
"""tools/zenodo_deposit.py: which files go to Zenodo, the record, and the commit that names them instead.

A git repository in a temporary folder stands for ca-tools, and a small HTTP server on 127.0.0.1 for Zenodo (its
deposit API and its public file links). No network."""
import csv
import http.server
import io
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import array_lock as al  # noqa: E402
import external_array as ea  # noqa: E402
import zenodo_deposit as zd  # noqa: E402

bad = 0


def check(ok, name):
    global bad
    bad += not ok
    print("%s %s" % ("PASS" if ok else "FAIL", name))


HDR = "t,v,k,N,file,source_detail,construction,builds_on,credit,notes\n"


def array_text(N, k, one_based=False, crlf=False, seed=1):
    rnd = random.Random(seed)
    nl = "\r\n" if crlf else "\n"
    return "".join(" ".join(str(rnd.randint(0, 1) + one_based) for _ in range(k)) + nl for _ in range(N))


def canon_sha(text, v=2):
    d = tempfile.mkdtemp()
    try:
        p = os.path.join(d, "a")
        open(p, "w", newline="").write(text)
        return ea.canonicalize_stream(p, v, os.path.join(d, "c"))[2]
    finally:
        shutil.rmtree(d)


def sh(*args, cwd):
    return subprocess.run(args, cwd=cwd, check=True, stdout=subprocess.PIPE, universal_newlines=True).stdout.strip()


def commit_files(repo, files, msg):
    for path, text in files.items():
        full = os.path.join(repo, path)
        if text is None:
            sh("git", "rm", "-q", path, cwd=repo)
            continue
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "w", newline="").write(text)
        sh("git", "add", path, cwd=repo)
    sh("git", "commit", "-q", "-m", msg, cwd=repo)
    return sh("git", "rev-parse", "HEAD", cwd=repo)


# ---------------------------------------------------------------- fake Zenodo

class Zenodo:
    def __init__(self):
        self.files, self.meta, self.published, self.calls, self.spoil = {}, None, False, [], False
        self.deleted, self.spoil_draft = False, False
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
                z.calls.append(("POST", self.path, self.headers.get("Authorization")))
                self.body()
                if self.path == "/api/deposit/depositions":
                    return self.reply(201, {"id": 77, "links": {"bucket": z.url + "/bucket/77"}})
                if self.path == "/api/deposit/depositions/77/actions/publish":
                    z.published = True
                    return self.reply(202, {"id": 77, "record_id": 77})
                self.reply(404)

            def do_PUT(self):
                z.calls.append(("PUT", self.path, self.headers.get("Authorization")))
                data = self.body()
                if self.path.startswith("/bucket/77/"):
                    z.files[self.path.rsplit("/", 1)[1]] = data
                    return self.reply(201, {})
                if self.path == "/api/deposit/depositions/77":
                    z.meta = json.loads(data)
                    return self.reply(200, {})
                self.reply(404)

            def do_DELETE(self):
                z.calls.append(("DELETE", self.path, self.headers.get("Authorization")))
                if self.path == "/api/deposit/depositions/77" and not z.published:
                    z.deleted = True
                    return self.reply(204, raw=b"")
                self.reply(404)

            def do_GET(self):
                name = self.path.rsplit("/", 1)[1]
                if self.path.startswith("/bucket/77/") and name in z.files and not z.deleted:
                    data = z.files[name]
                    return self.reply(200, raw=data[:-1] + b"x" if z.spoil_draft else data)
                if not (z.published and self.path.startswith("/records/77/files/") and name in z.files):
                    return self.reply(404)
                data = z.files[name]
                if z.spoil:
                    zf = zipfile.ZipFile(io.BytesIO(data))
                    member = zf.namelist()[0]
                    text = zf.read(member).replace(b"0", b"1", 1)
                    out = io.BytesIO()
                    with zipfile.ZipFile(out, "w") as w:
                        w.writestr(member, text)
                    data = out.getvalue()
                self.reply(200, raw=data)

        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.srv.handle_error = lambda *a: None  # the sparse fetch of external_array closes connections early
        self.url = "http://127.0.0.1:%d" % self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()


def local_location(loc, local_root=None):  # the test server is http on 127.0.0.1, not https on zenodo.org
    base, _, member = loc.partition("::")
    if not base.startswith("http://127.0.0.1:"):
        raise ea.ExtError("not the test server: %s" % base)
    return base, member


ea.check_location = local_location
os.environ["GIT_AUTHOR_NAME"] = os.environ["GIT_COMMITTER_NAME"] = "test"
os.environ["GIT_AUTHOR_EMAIL"] = os.environ["GIT_COMMITTER_EMAIL"] = "test@example.org"

work = tempfile.mkdtemp(prefix="zdep-test-")
repo = os.path.join(work, "repo")
os.makedirs(repo)
old_cwd = os.getcwd()
try:
    sh("git", "init", "-q", "-b", "main", cwd=repo)
    main0 = commit_files(repo, {"README.md": "table\n", "table/arrays/CA_1.txt": "0 1\n1 0\n"}, "main")
    big = array_text(3000, 200, one_based=True, crlf=True)       # 1.2 MB, 1-based, CRLF: canonical form differs
    big2 = array_text(2700, 220, seed=2)
    small = array_text(20, 10, seed=3)
    claims = (HDR + "2,2,200,3000,big.txt,search,,,Ana Lima,\n"
              "2,2,10,20,small.txt,search,,,Ana Lima,\n"
              "2,2,220,2700,big2.txt,search,,,Ben Okafor,second\n")
    sh("git", "checkout", "-q", "-b", "pr", cwd=repo)
    os.environ["GIT_AUTHOR_NAME"], os.environ["GIT_AUTHOR_EMAIL"] = "Ana Lima", "ana@example.org"   # the submitter
    head = commit_files(repo, {"submissions/lima-1/claims.csv": claims, "submissions/lima-1/big.txt": big,
                               "submissions/lima-1/big2.txt": big2, "submissions/lima-1/small.txt": small,
                               "submissions/lima-1/HOW.md": "how\n"}, "submission")
    os.environ["GIT_AUTHOR_NAME"], os.environ["GIT_AUTHOR_EMAIL"] = "test", "test@example.org"
    sh("git", "checkout", "-q", "main", cwd=repo)
    main1 = commit_files(repo, {"README.md": "table, later\n"}, "main moves on")
    os.chdir(repo)

    # ---- plan
    out = os.path.join(work, "out")
    os.makedirs(out)
    entries = zd.plan(head, "main", out)
    check(sorted(e["file"] for e in entries) == ["big.txt", "big2.txt"], "only the files above 1 MiB go")
    e1 = [e for e in entries if e["file"] == "big.txt"][0]
    check(e1["sha256"] == canon_sha(big), "the hash is that of the canonical form")
    with zipfile.ZipFile(os.path.join(out, e1["zip"])) as z:
        check(z.namelist() == ["CA_3000_2_200_2.txt"], "one zip per array, named as move_to_deposit names them")
        member = z.read("CA_3000_2_200_2.txt").decode()
    check(member.startswith(" ".join(str(int(x) - 1) for x in big.split("\r\n")[0].split())) and "\r" not in member,
          "the zip holds the canonical form (0-based, LF)")
    p = json.load(open(os.path.join(out, "plan.json")))
    check(p["merge_base"] == main0 and p["head"] == head and p["main"] == main1, "the plan names head, main and base")

    def refused(files, needle, name):
        sh("git", "checkout", "-q", "pr", cwd=repo)
        h = commit_files(repo, files, "bad")
        sh("git", "reset", "-q", "--hard", "HEAD~1", cwd=repo)
        sh("git", "checkout", "-q", "main", cwd=repo)
        o = tempfile.mkdtemp(dir=work)
        try:
            zd.plan(h, "main", o)
            check(False, name)
        except zd.DepositError as x:
            check(needle in str(x) and not os.path.exists(os.path.join(o, "plan.json")), name)

    refused({"submissions/lima-1/extra.txt": big}, "extra.txt is named by 0 claims", "a large file no claim names")
    refused({"submissions/lima-1/claims.csv": claims.replace("200,3000,big", "200,2999,big")},
            "claim says N=2999", "a claim whose N is not the file's")
    refused({"data/big.txt": big}, "is not a file of a submission folder", "a large file outside submissions/")
    try:
        zd.plan(main1, "main", tempfile.mkdtemp(dir=work))
        check(False, "a head with nothing large")
    except zd.DepositError as x:
        check("nothing to move" in str(x), "a head with nothing large")

    # ---- upload
    zen = Zenodo()
    os.environ.pop("ZENODO_TOKEN", None)
    rc = zd.main(["upload", "--out", out, "--pr", "5", "--repo", "o/ca-tools", "--base", zen.url])
    check(rc == 1 and not zen.calls, "no token, no call")
    os.environ["ZENODO_TOKEN"] = "tok"
    zd.verify.__defaults__ = (2, 0)
    rc = zd.main(["upload", "--out", out, "--pr", "5", "--repo", "o/ca-tools", "--base", zen.url])
    rec = json.load(open(os.path.join(out, "record.json")))
    check(rc == 0 and rec == {"base": zen.url, "record": "77", "verified": True}, "published and checked")
    check(sorted(zen.files) == sorted(e["zip"] for e in entries) and zen.published, "every zip uploaded, then published")
    check(all(c[2] == "Bearer tok" for c in zen.calls), "every call carries the token")
    md = zen.meta["metadata"]
    check([c["name"] for c in md["creators"]] == ["Ana Lima", "Ben Okafor"], "the creators are the credited builders")
    check("pull/5" in md["description"] and md["access_right"] == "open", "the record names the pull request")

    os.environ.pop("ZENODO_TOKEN")
    zen.calls.clear()
    rc = zd.main(["upload", "--out", out, "--pr", "5", "--repo", "o/ca-tools", "--base", zen.url, "--record", "77"])
    check(rc == 0 and not [c for c in zen.calls if c[0] != "GET"], "--record checks a published record, makes none")

    zen.spoil = True
    rc = zd.main(["upload", "--out", out, "--pr", "5", "--repo", "o/ca-tools", "--base", zen.url, "--record", "77"])
    check(rc == 1 and json.load(open(os.path.join(out, "record.json")))["verified"] is False,
          "a record that gives back another array is not checked")
    rc = zd.main(["branch", "--out", out, "--pr", "5", "--repo", "o/ca-tools", "--branch", "deposit/pr-5",
                  "--author", "lima"])
    check(rc == 1, "no commit from a record that is not checked")
    zen.spoil = False
    zd.main(["upload", "--out", out, "--pr", "5", "--repo", "o/ca-tools", "--base", zen.url, "--record", "77"])

    # ---- branch
    buf = io.StringIO()
    old = sys.stdout
    sys.stdout = buf
    rc = zd.main(["branch", "--out", out, "--pr", "5", "--repo", "o/ca-tools", "--branch", "deposit/pr-5",
                  "--author", "lima"])
    sys.stdout = old
    c = buf.getvalue().strip()
    check(rc == 0 and sh("git", "rev-parse", c + "^", cwd=repo) == main0, "one commit on the merge base")
    check(sh("git", "log", "-1", "--format=%an <%ae>|%cn", c, cwd=repo) == "Ana Lima <ana@example.org>|test",
          "the commit is authored by the submitter, the bot only commits it, so a squash merge names no bot")
    names = sh("git", "ls-tree", "-r", "--name-only", c, cwd=repo).split("\n")
    check("submissions/lima-1/big.txt" not in names and "submissions/lima-1/big2.txt" not in names
          and "submissions/lima-1/small.txt" in names and "submissions/lima-1/HOW.md" in names,
          "the large files are gone, the rest of the pull request stays")
    check(al.verdict(al.too_large(zd.tree_of(c), zd.tree_of("main")))[0] == "success", "the commit gets array size")
    left = list(csv.DictReader(io.StringIO(sh("git", "show", c + ":submissions/lima-1/claims.csv", cwd=repo) + "\n")))
    check([r["file"] for r in left] == ["small.txt"], "claims.csv keeps the claims whose files stay")
    ext = list(csv.DictReader(io.StringIO(sh("git", "show", c + ":submissions/lima-1/external.csv", cwd=repo) + "\n")))
    check(list(ext[0]) == zd.EXT_HEADER, "external.csv has the header external_array.py reads")
    r1 = [r for r in ext if r["N"] == "3000"][0]
    check(r1["location"] == zen.url + "/records/77/files/CA_3000_2_200_2.zip::CA_3000_2_200_2.txt"
          and r1["sha256"] == e1["sha256"] and r1["credit"] == "Ana Lima", "the claim moves with its location and hash")
    r2 = [r for r in ext if r["N"] == "2700"][0]
    check(r2["credit"] == "Ben Okafor" and r2["notes"] == "second", "credit and notes move unchanged")
    reach = sh("git", "rev-list", "--objects", c, cwd=repo)
    blob = sh("git", "rev-parse", head + ":submissions/lima-1/big.txt", cwd=repo)
    check(blob not in reach, "no object of the commit's history is a large file")
    cm = open(os.path.join(out, "comment.md")).read()
    check("records/77" in cm and "--head deposit/pr-5" in cm and "@lima" in cm and "o/ca-tools" in cm
          and "REPO" not in cm, "the comment gives the record and the maintainer's two commands")
    msg = sh("git", "log", "-1", "--format=%B", c, cwd=repo)
    check(msg.startswith("Move the arrays above 1 MiB of pull request #5 to Zenodo record 77")
          and not re.search(r"^[A-Za-z-]+-By:", msg, re.M), "the commit message names the record and has no trailer")

    # every claim moved: claims.csv goes, external.csv is enough
    p2 = dict(p, entries=[dict(e, claim=dict(e["claim"])) for e in p["entries"]])
    sh("git", "checkout", "-q", "pr", cwd=repo)
    h2 = commit_files(repo, {"submissions/lima-1/small.txt": None,
                             "submissions/lima-1/claims.csv": HDR + claims.split("\n", 1)[1].replace(
                                 "2,2,10,20,small.txt,search,,,Ana Lima,\n", "")}, "only large")
    sh("git", "checkout", "-q", "main", cwd=repo)
    o2 = tempfile.mkdtemp(dir=work)
    zd.plan(h2, "main", o2)
    json.dump(rec, open(os.path.join(o2, "record.json"), "w"))
    c2 = zd.build_commit(json.load(open(os.path.join(o2, "plan.json"))), rec, "m")
    names2 = sh("git", "ls-tree", "-r", "--name-only", c2, cwd=repo).split("\n")
    check("submissions/lima-1/claims.csv" not in names2 and "submissions/lima-1/external.csv" in names2,
          "a submission left with no file claims has external.csv only")

    # ---- selftest: the real API path on a draft, nothing published, the draft deleted
    zt = Zenodo()
    os.environ["ZENODO_TOKEN"] = "tok"
    rc = zd.main(["selftest", "--base", zt.url])
    check(rc == 0 and zt.deleted and not zt.published and zd.SELFTEST_NAME in zt.files
          and len(zt.files[zd.SELFTEST_NAME]) == 3 * 2 ** 19, "selftest uploads 1.5 MiB to a draft, reads it back, deletes it")
    check(all(c[2] == "Bearer tok" for c in zt.calls) and not any("publish" in c[1] for c in zt.calls),
          "selftest sends the token on every call and never publishes")
    zt2 = Zenodo()
    zt2.spoil_draft = True
    rc = zd.main(["selftest", "--base", zt2.url])
    check(rc == 1 and zt2.deleted, "a draft that gives back other bytes fails, and the draft is still deleted")
    del os.environ["ZENODO_TOKEN"]
    check(zd.main(["selftest", "--base", zt.url]) == 1, "selftest without a token fails")
    check(zd.selftest_bytes() == zd.selftest_bytes() and len(zd.selftest_bytes()) == 3 * 2 ** 19,
          "the test file is the same every time")

    # ---- gate
    runs = [{"name": "Submission check", "status": "completed", "conclusion": "success"},
            {"name": "Array size", "status": "completed", "conclusion": "skipped"}]
    check(zd.gate_problems(runs) == [], "green and skipped checks pass the gate")
    check(zd.label_problem({"labels": []}) is not None, "without the maintainer's label nothing is published by itself")
    check(zd.label_problem({"labels": [{"name": "other"}]}) is not None, "another label does not count")
    check(zd.label_problem({"labels": [{"name": "deposit"}]}) is None, "the label deposit lets it go ahead")
    check(zd.gate_problems(runs + [{"name": "Tests", "status": "in_progress", "conclusion": None}])
          == ["Tests (in_progress)"], "a running check stops it")
    check(zd.gate_problems(runs + [{"name": "Consistency", "status": "completed", "conclusion": "failure"}])
          == ["Consistency (failure)"], "a red check stops it")
finally:
    os.chdir(old_cwd)
    shutil.rmtree(work, True)
print("%d failed" % bad)
sys.exit(1 if bad else 0)
