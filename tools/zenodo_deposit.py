#!/usr/bin/env python3
"""zenodo_deposit - move the array files above 1 MiB of a pull request to a Zenodo record.

No array is refused for its size, and the submitter does nothing extra. The ruleset of main requires the status
"array size" (tools/array_lock.py), which stays pending while a pull request brings a file above 1 MiB. The
workflow .github/workflows/zenodo-deposit.yml then starts by itself when a check of the pull request finishes, and
goes ahead only once every check is green and the pull request has files above 1 MiB. It runs the steps below. The array itself is moved, never changed: its canonical form (the form whose SHA-256 the table keeps)
goes into the record, and tools/external_array.py checks it from there after the merge, as for any deposit.

  gate   --repo OWNER/NAME --pr N
        The commit at the head of the pull request, printed, if every check run of that commit has finished green.
        A Zenodo record is public and permanent, so nothing goes there that a check has not passed.
  plan   --head SHA --main REF --out DIR
        Picks the files of the head above 1 MiB that main does not hold (the rule of array_lock.py). Each must be an
        array named in the file column of its submission's claims.csv, with the N and k of its claim. Writes one zip
        per array (CA_N_t_k_v.zip holding the canonical CA_N_t_k_v.txt) and DIR/plan.json. Changes nothing.
  upload --out DIR --pr N --repo OWNER/NAME [--base URL] | --record ID
        Creates the record (token in the environment variable ZENODO_TOKEN), uploads the zips, publishes, and then
        downloads every array again from its public location and compares the hash. With --record, an existing
        published record is only checked (a run that stopped after publishing is finished without a second record).
        Writes DIR/record.json.
  branch --out DIR
        One commit whose tree is the head of the pull request without the large files, their claims moved from
        claims.csv to external.csv (location https://zenodo.org/records/ID/files/CA_x.zip::CA_x.txt). Its parent is
        the merge base of the head and main, so no commit holding the large files reaches this repository.
        Prints the commit and writes DIR/comment.md for the pull request.

  selftest [--base URL]
        Checks the token and the Zenodo API without publishing anything: creates a draft, uploads a 1.5 MiB test
        file, downloads it again from the draft and compares the hash, then deletes the draft. A draft that is never
        published leaves no public record.

Standard library and git (gate uses gh).
"""
import argparse
import csv
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import array_lock as al  # noqa: E402
import check_submission as cs  # noqa: E402
import external_array as ea  # noqa: E402
import external_family as ef  # noqa: E402

EXT_HEADER = ea.EXT_CLAIMS_HEADER   # the header of submissions/<slug>/external.csv
SUB_FILE = re.compile(r"^submissions/([A-Za-z0-9][A-Za-z0-9._-]*)/([^/]+)$")
DEFAULT_BASE = "https://zenodo.org"
FINE = ("success", "skipped", "neutral")
ZIP_DATE = (2026, 1, 1, 0, 0, 0)


class DepositError(Exception):
    pass


def git(*args, data=None, env=None, text=True):
    p = subprocess.run(["git"] + list(args), input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       universal_newlines=text, env=env)
    if p.returncode:
        err = p.stderr if text else p.stderr.decode("utf-8", "replace")
        raise DepositError("git %s: %s" % (" ".join(args[:2]), err.strip()[-300:]))
    return p.stdout


def tree_of(ref):
    """[(path, blob sha, size)] of a commit, as array_lock.blobs gives them from the API"""
    out = []
    for line in git("ls-tree", "-r", "-l", "-z", ref).split("\0"):
        if not line:
            continue
        meta, path = line.split("\t", 1)
        mode, kind, sha, size = meta.split()
        if kind == "blob":
            out.append((path, sha, int(size)))
    return out


def read_csv_at(ref, path):
    """(header, rows as dicts) of a csv file in a commit, or (None, []) when it is absent"""
    try:
        text = git("show", "%s:%s" % (ref, path))
    except DepositError:
        return None, []
    rd = csv.reader(io.StringIO(text.lstrip("﻿")))
    rows = [r for r in rd if any(x.strip() for x in r)]
    if not rows:
        return None, []
    hdr = [h.strip() for h in rows[0]]
    return hdr, [dict(zip(hdr, r)) for r in rows[1:]]


# ---------------------------------------------------------------- gate

def gh_json(*args):
    p = subprocess.run(["gh", "api"] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       universal_newlines=True)
    if p.returncode:
        raise DepositError("gh api %s: %s" % (args[0], p.stderr.strip()[-300:]))
    return json.loads(p.stdout)


def gate_problems(runs):
    """the check runs of the head that are not finished green (names), from the API's check_runs"""
    return sorted("%s (%s)" % (r["name"], r.get("conclusion") or r["status"]) for r in runs
                  if r["status"] != "completed" or r.get("conclusion") not in FINE)


LABEL = "deposit"   # put on a pull request by the maintainer; without it nothing is published by itself


def label_problem(pr):
    """why an automatic run may not publish for this pull request (None when the maintainer's label is on it)"""
    names = {l.get("name") for l in pr.get("labels") or []}
    return None if LABEL in names else "the maintainer has not put the label %r on the pull request" % LABEL


def cmd_gate(a):
    pr = gh_json("repos/%s/pulls/%d" % (a.repo, a.pr))
    if pr["state"] != "open":
        raise DepositError("pull request #%d is %s" % (a.pr, pr["state"]))
    if a.need_label and label_problem(pr):
        raise DepositError(label_problem(pr))
    head = pr["head"]["sha"]
    runs = gh_json("repos/%s/commits/%s/check-runs?per_page=100" % (a.repo, head))
    if runs.get("total_count", 0) > len(runs.get("check_runs", [])):
        raise DepositError("more check runs than one page; look at the pull request by hand")
    bad = gate_problems(runs.get("check_runs", []))
    if not runs.get("check_runs"):
        bad = ["no check has run on %s" % head[:12]]
    if bad:
        raise DepositError("not every check of the pull request is green: " + ", ".join(bad))
    print(head)


# ---------------------------------------------------------------- plan

def zip_canonical(canon, member, path):
    info = zipfile.ZipInfo(member, ZIP_DATE)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z, open(canon, "rb") as src, \
            z.open(info, "w", force_zip64=True) as dst:
        shutil.copyfileobj(src, dst, 1 << 20)


def plan(head, main, out):
    large = al.too_large(tree_of(head), tree_of(main))
    if not large:
        raise DepositError("the head brings no file above 1 MiB that main does not hold; nothing to move")
    # an array of claims.csv, or a family of certificates.csv
    entries, problems, taken = [], [], set()
    tmp = tempfile.mkdtemp(prefix="zdep-")
    try:
        for path, size in large:
            m = SUB_FILE.match(path)
            if not m:
                problems.append("%s is not a file of a submission folder" % path)
                continue
            slug, name = m.groups()
            hdr, rows = read_csv_at(head, "submissions/%s/claims.csv" % slug)
            claim = [r for r in rows if (r.get("file") or "").strip() == name]
            chdr, crows = read_csv_at(head, "submissions/%s/certificates.csv" % slug)
            fam = [r for r in crows if (r.get("file") or "").strip() == name]
            if not claim and len(fam) == 1:
                # a covering perfect hash family of certificates.csv: its file goes to the record byte for byte
                # (tools/external_family.py checks the SHA-256 of those bytes), and its claim stays as it is
                cl = fam[0]
                try:
                    t, v, k, N = (int(cl[f]) for f in ("t", "v", "k", "N"))
                except (KeyError, ValueError):
                    problems.append("%s: its claim has no whole t, v, k and N" % path)
                    continue
                raw = os.path.join(tmp, "raw")
                with open(raw, "wb") as f:
                    f.write(git("cat-file", "blob", "%s:%s" % (head, path), text=False))
                sha = ef.sha256_file(raw)
                base = os.path.splitext(name)[0]
                if base in taken:
                    base += "_" + sha[:8]
                taken.add(base)
                zip_canonical(raw, name, os.path.join(out, base + ".zip"))
                entries.append(dict(kind="family", slug=slug, file=name, path=path, bytes=size, sha256=sha,
                                    zip=base + ".zip", member=name, claim=cl, header=chdr))
                continue
            if len(claim) != 1:
                problems.append("%s is named by %d claims of submissions/%s/claims.csv, not one"
                                % (path, len(claim), slug))
                continue
            cl = claim[0]
            try:
                t, v, k, N = (int(cl[f]) for f in ("t", "v", "k", "N"))
            except (KeyError, ValueError):
                problems.append("%s: its claim has no whole t, v, k and N" % path)
                continue
            raw, canon = os.path.join(tmp, "raw"), os.path.join(tmp, "canon")
            with open(raw, "wb") as f:
                f.write(git("cat-file", "blob", "%s:%s" % (head, path), text=False))
            try:
                rows_n, width, sha, _ = ea.canonicalize_stream(raw, v, canon)
            except (ea.ExtError, UnicodeDecodeError) as e:
                problems.append("%s: %s" % (path, e))
                continue
            if (rows_n, width) != (N, k):
                problems.append("%s has %d rows of %d entries, its claim says N=%d, k=%d" % (path, rows_n, width, N, k))
                continue
            base = "CA_%d_%d_%d_%d" % (N, t, k, v)
            if base in taken:
                base += "_" + sha[:8]
            taken.add(base)
            zip_canonical(canon, base + ".txt", os.path.join(out, base + ".zip"))
            entries.append(dict(slug=slug, file=name, path=path, bytes=size, sha256=sha, zip=base + ".zip",
                                member=base + ".txt", claim=cl, header=hdr))
    finally:
        shutil.rmtree(tmp, True)
    if problems:
        raise DepositError("nothing goes to Zenodo:\n  " + "\n  ".join(problems))
    mbase = git("merge-base", head, main).strip()
    with open(os.path.join(out, "plan.json"), "w") as f:
        json.dump(dict(head=head, main=git("rev-parse", main).strip(), merge_base=mbase, entries=entries), f,
                  indent=1)
    return entries


def cmd_plan(a):
    os.makedirs(a.out, exist_ok=True)
    for e in plan(a.head, a.main, a.out):
        print("%s  %s  %.1f MiB  sha256 %s" % (e["path"], e["zip"], e["bytes"] / al.LIMIT, e["sha256"][:16]))


# ---------------------------------------------------------------- upload

def http(method, url, token, body=None, ctype="application/json", tries=4):
    for i in range(tries):
        req = urllib.request.Request(url, data=body, method=method,
                                     headers={"Authorization": "Bearer " + token, "Content-Type": ctype})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                data = r.read()
                return json.loads(data) if data.strip() else {}
        except urllib.error.HTTPError as e:
            if e.code < 500 or i == tries - 1:
                raise DepositError("%s %s: HTTP %d %s" % (method, url, e.code, e.read()[:300].decode("utf-8", "replace")))
        except urllib.error.URLError as e:
            if i == tries - 1:
                raise DepositError("%s %s: %s" % (method, url, e.reason))
        time.sleep(5 * (i + 1))


def metadata(p, pr, repo):
    names = []
    for e in p["entries"]:
        c = (e["claim"].get("credit") or "").strip()
        if c and c not in names:
            names.append(c)
    lines = "".join(("<li>covering perfect hash family %s, which gives CA(%s;%s,%s,%s)</li>" if e.get("kind") == "family"
                     else "<li>CA(%s;%s,%s,%s), %s</li>") % (
                        (e["member"], e["claim"]["N"], e["claim"]["t"], e["claim"]["k"], e["claim"]["v"])
                        if e.get("kind") == "family" else
                        (e["claim"]["N"], e["claim"]["t"], e["claim"]["k"], e["claim"]["v"], e["member"]))
                    for e in p["entries"])
    fams = any(e.get("kind") == "family" for e in p["entries"])
    arrs = any(e.get("kind") != "family" for e in p["entries"])
    return {"metadata": {
        "upload_type": "dataset",
        "title": ("Covering arrays of pull request #%d of %s" if arrs else
                  "Covering perfect hash families of pull request #%d of %s") % (pr, repo),
        "creators": [{"name": n} for n in names] or [{"name": repo.split("/")[0]}],
        "description": ("<p>Covering arrays submitted to the covering array table %s in "
                        "<a href=\"https://github.com/%s/pull/%d\">pull request #%d</a>, kept here because each file "
                        "is above 1 MiB. %s%sCredit for each is as given in the table.</p><ul>%s</ul>")
                       % (repo, repo, pr, pr,
                          "Each zip of an array holds one array in canonical form (0-based symbols, single spaces, "
                          "NA for a don't-care entry, a line feed after every row); the table lists its SHA-256 in "
                          "table/EXTERNAL.csv. " if arrs else "",
                          "Each zip of a covering perfect hash family holds the family file as submitted; the table "
                          "lists the SHA-256 of that file in table/certificates/EXTERNAL_FAMILIES.csv and checks the "
                          "family exactly. " if fams else "", lines),
        "access_right": "open",
        "license": "cc-by-4.0",
        "related_identifiers": [{"identifier": "https://github.com/%s/pull/%d" % (repo, pr),
                                 "relation": "isSupplementTo", "scheme": "url"}],
    }}


def location(base, record, e):
    return "%s/records/%s/files/%s::%s" % (base.rstrip("/"), record, e["zip"], e["member"])


def verify(p, base, record, tries=6, wait=20):
    """download every array from its public location and compare the hash; [] when all match"""
    bad = []
    for e in p["entries"]:
        loc, err = location(base, record, e), None
        for i in range(tries):
            tmp = tempfile.mkdtemp(prefix="zver-")
            try:
                raw = ea.download(loc, tmp)
                if e.get("kind") == "family":
                    sha = ef.sha256_file(raw)
                else:
                    sha = ea.canonicalize_stream(raw, int(e["claim"]["v"]), os.path.join(tmp, "c"))[2]
                err = None if sha == e["sha256"] else "sha256 %s, expected %s" % (sha, e["sha256"])
            except Exception as x:  # a record just published can take a moment to serve its files
                err = str(x)[:200]
            finally:
                shutil.rmtree(tmp, True)
            ea._ZIP_CACHE.clear()
            if err is None or "expected" in err:
                break
            time.sleep(wait)
        if err:
            bad.append("%s: %s" % (loc, err))
    return bad


def cmd_upload(a):
    p = json.load(open(os.path.join(a.out, "plan.json")))
    base = (a.base or DEFAULT_BASE).rstrip("/")
    record = a.record
    if not record:
        token = os.environ.get("ZENODO_TOKEN", "")
        if not token:
            raise DepositError("no ZENODO_TOKEN (the repository secret)")
        dep = http("POST", base + "/api/deposit/depositions", token, b"{}")
        for e in p["entries"]:
            with open(os.path.join(a.out, e["zip"]), "rb") as f:
                http("PUT", "%s/%s" % (dep["links"]["bucket"], e["zip"]), token, f.read(), "application/octet-stream")
        http("PUT", "%s/api/deposit/depositions/%s" % (base, dep["id"]), token,
             json.dumps(metadata(p, a.pr, a.repo)).encode())
        pub = http("POST", "%s/api/deposit/depositions/%s/actions/publish" % (base, dep["id"]), token)
        record = str(pub.get("record_id") or pub["id"])
        print("published %s/records/%s" % (base, record))
        with open(os.path.join(a.out, "record.json"), "w") as f:  # written before the check, so a rerun can reuse it
            json.dump(dict(base=base, record=record, verified=False), f)
    bad = verify(p, base, record)
    with open(os.path.join(a.out, "record.json"), "w") as f:
        json.dump(dict(base=base, record=str(record), verified=not bad), f)
    if bad:
        raise DepositError("record %s does not give back every array:\n  %s" % (record, "\n  ".join(bad)))
    print("every array checked from %s/records/%s" % (base, record))


def http_raw(method, url, token, tries=4):
    """the bytes of a GET or the status of a DELETE, with the same retries as http()"""
    for i in range(tries):
        req = urllib.request.Request(url, method=method, headers={"Authorization": "Bearer " + token})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code < 500 or i == tries - 1:
                raise DepositError("%s %s: HTTP %d %s" % (method, url, e.code, e.read()[:300].decode("utf-8", "replace")))
        except urllib.error.URLError as e:
            if i == tries - 1:
                raise DepositError("%s %s: %s" % (method, url, e.reason))
        time.sleep(5 * (i + 1))


SELFTEST_NAME = "ca-tools-selftest.txt"


def selftest_bytes(size=3 * 2 ** 19):
    """1.5 MiB of rows of a binary array, the same every time"""
    x, out = 12345, bytearray()
    while len(out) < size:
        x = (1103515245 * x + 12345) % 2 ** 31
        out += (" ".join(str((x >> b) & 1) for b in range(16)) + "\n").encode()
    return bytes(out[:size])


def cmd_selftest(a):
    import hashlib
    base = (a.base or DEFAULT_BASE).rstrip("/")
    token = os.environ.get("ZENODO_TOKEN", "")
    if not token:
        raise DepositError("no ZENODO_TOKEN (the repository secret)")
    data = selftest_bytes()
    want = hashlib.sha256(data).hexdigest()
    dep = http("POST", base + "/api/deposit/depositions", token, b"{}")
    dep_url = "%s/api/deposit/depositions/%s" % (base, dep["id"])
    problem = None
    try:
        http("PUT", "%s/%s" % (dep["links"]["bucket"], SELFTEST_NAME), token, data, "application/octet-stream")
        got = http_raw("GET", "%s/%s" % (dep["links"]["bucket"], SELFTEST_NAME), token)
        if hashlib.sha256(got).hexdigest() != want:
            problem = "the draft gave back %d bytes that differ from the %d uploaded" % (len(got), len(data))
    finally:
        try:
            http_raw("DELETE", dep_url, token)
        except DepositError as e:
            problem = (problem + "; " if problem else "") + "draft %s not deleted: %s" % (dep["id"], e)
    if problem:
        raise DepositError(problem)
    print("Zenodo at %s: token works, a 1.5 MiB file went up and came back identical, draft %s deleted"
          % (base, dep["id"]))


# ---------------------------------------------------------------- branch

def csv_text(header, rows):
    s = io.StringIO()
    w = csv.writer(s, lineterminator="\n")
    w.writerow(header)
    for r in rows:
        w.writerow([r.get(h, "") for h in header])
    return s.getvalue()


def external_row(e, loc):
    c = e["claim"]
    r = {h: (c.get(h) or "").strip() for h in EXT_HEADER}
    r.update(location=loc, sha256=e["sha256"])
    return r


def new_files(p, rec):
    """{path: text or None (removed)} of the commit"""
    files = {e["path"]: None for e in p["entries"]}
    for slug in sorted({e["slug"] for e in p["entries"] if e.get("kind") == "family"}):
        mine = [e for e in p["entries"] if e["slug"] == slug and e.get("kind") == "family"]
        fhdr, frows = read_csv_at(p["head"], "submissions/%s/%s" % (slug, ef.SUB_NAME))
        if fhdr is not None and fhdr != ef.SUB_HEADER:
            raise DepositError("submissions/%s/%s has another header" % (slug, ef.SUB_NAME))
        frows += [dict(file=e["file"], location=location(rec["base"], rec["record"], e), sha256=e["sha256"]) for e in mine]
        files["submissions/%s/%s" % (slug, ef.SUB_NAME)] = csv_text(ef.SUB_HEADER, frows)
    for slug in sorted({e["slug"] for e in p["entries"] if e.get("kind") != "family"}):
        mine = [e for e in p["entries"] if e["slug"] == slug and e.get("kind") != "family"]
        gone = {e["file"] for e in mine}
        hdr, rows = read_csv_at(p["head"], "submissions/%s/claims.csv" % slug)
        left = [r for r in rows if (r.get("file") or "").strip() not in gone]
        files["submissions/%s/claims.csv" % slug] = csv_text(hdr, left) if left else None
        ehdr, erows = read_csv_at(p["head"], "submissions/%s/external.csv" % slug)
        if ehdr is not None and ehdr != EXT_HEADER:
            raise DepositError("submissions/%s/external.csv has another header" % slug)
        erows += [external_row(e, location(rec["base"], rec["record"], e)) for e in mine]
        files["submissions/%s/external.csv" % slug] = csv_text(EXT_HEADER, erows)
    return files


def build_commit(p, rec, message):
    fd, index = tempfile.mkstemp(prefix="zdep-index-")
    os.close(fd)
    os.remove(index)
    env = dict(os.environ, GIT_INDEX_FILE=index)
    try:
        git("read-tree", p["head"], env=env)
        for path, text in sorted(new_files(p, rec).items()):
            if text is None:
                git("update-index", "--force-remove", path, env=env)
            else:
                blob = git("hash-object", "-w", "--stdin", data=text).strip()
                git("update-index", "--add", "--cacheinfo", "100644,%s,%s" % (blob, path), env=env)
        tree = git("write-tree", env=env).strip()
    finally:
        if os.path.exists(index):
            os.remove(index)
    # The commit is authored by the author of the pull request's last commit (the bot stays the committer), so a
    # squash merge of the deposit pull request names only the people of the submission, never the bot, as authors.
    name, email, date = git("log", "-1", "--format=%an%x00%ae%x00%aD", p["head"]).rstrip("\n").split("\x00")
    env = dict(os.environ, GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=email, GIT_AUTHOR_DATE=date)
    return git("commit-tree", tree, "-p", p["merge_base"], "-m", message, env=env).strip()


def comment(p, rec, pr, branch, author):
    url = "%s/records/%s" % (rec["base"], rec["record"])
    lines = ["The files of this pull request above 1 MiB are now in the Zenodo record %s. Each was downloaded again "
             "from there and its SHA-256 matches the file submitted here." % url, ""]
    lines += ["- `%s` -> `%s` (%.1f MiB)" % (e["path"], e["member"], e["bytes"] / al.LIMIT) for e in p["entries"]]
    lines += ["", "The branch `%s` holds this pull request with those files named in `external.csv` (arrays) or "
              "`external_families.csv` (hash families) instead, so the repository keeps no copy; the claims and their "
              "credit are unchanged. The table checks them from the record, as for any deposit." % branch, "",
              "For the maintainer:", "", "```",
              "gh pr create --repo REPO --base main --head %s --title \"$(gh pr view %d --repo REPO --json title -q .title)\" "
              "--body \"Continues #%d by @%s, with its arrays above 1 MiB in %s.\"" % (branch, pr, pr, author, url),
              "gh pr close %d --repo REPO --comment \"Continued in the pull request from %s.\"" % (pr, branch), "```"]
    return "\n".join(lines) + "\n"


def cmd_branch(a):
    p = json.load(open(os.path.join(a.out, "plan.json")))
    rec = json.load(open(os.path.join(a.out, "record.json")))
    if not rec.get("verified"):
        raise DepositError("record %s is not checked; run upload --record %s first" % (rec["record"], rec["record"]))
    what = "arrays" if all(e.get("kind") != "family" for e in p["entries"]) else (
        "hash families" if all(e.get("kind") == "family" for e in p["entries"]) else "arrays and hash families")
    msg = "Move the %s above 1 MiB of pull request #%d to Zenodo record %s\n\n%s/records/%s\n" % (
        what, a.pr, rec["record"], rec["base"], rec["record"])
    sha = build_commit(p, rec, msg)
    with open(os.path.join(a.out, "comment.md"), "w") as f:
        f.write(comment(p, rec, a.pr, a.branch, a.author).replace("REPO", a.repo))
    print(sha)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gate")
    g.add_argument("--repo", required=True)
    g.add_argument("--pr", type=int, required=True)
    g.add_argument("--need-label", action="store_true", help="automatic runs: publish only with the maintainer's label")
    p = sub.add_parser("plan")
    p.add_argument("--head", required=True)
    p.add_argument("--main", default="origin/main")
    p.add_argument("--out", required=True)
    u = sub.add_parser("upload")
    u.add_argument("--out", required=True)
    u.add_argument("--pr", type=int, required=True)
    u.add_argument("--repo", required=True)
    u.add_argument("--base")
    u.add_argument("--record", help="check this published record instead of making one")
    b = sub.add_parser("branch")
    b.add_argument("--out", required=True)
    b.add_argument("--pr", type=int, required=True)
    b.add_argument("--repo", required=True)
    b.add_argument("--branch", required=True)
    b.add_argument("--author", required=True)
    t = sub.add_parser("selftest")
    t.add_argument("--base")
    a = ap.parse_args(argv)
    try:
        dict(gate=cmd_gate, plan=cmd_plan, upload=cmd_upload, branch=cmd_branch, selftest=cmd_selftest)[a.cmd](a)
    except DepositError as e:
        print("zenodo_deposit: %s" % e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
