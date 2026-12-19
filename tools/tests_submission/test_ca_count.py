#!/usr/bin/env python3
"""ca_count, the low-memory exact checker (ca_count.c), and its use for deposit claims whose ca_verify
does not fit a runner.

1. Its verdict and counts equal ca_verify's on covering arrays and on copies broken by a deleted row or
   a changed cell, unsharded, in shards by smallest column and in shards by column pairs, with and
   without don't-care entries.
2. Its shards combine with tools/ca_shard_merge.py into the same verdict, with every t-set once.
3. check_upgrades.py plans ca_count for an array whose ca_verify needs more memory than the runner has,
   and a deposit claim checked by ca_count in shards enters VERIFIED; one with a gap does not."""
import itertools, json, os, random, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(HERE); REPO = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS); sys.path.insert(0, HERE)
import ca_shard_merge as sm
import check_upgrades as cu
import test_deposit_shards as ds


def first_line(exe, path, t, v, extra=()):
    p = subprocess.run([exe, path, str(t), str(v), "2", *extra], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       universal_newlines=True)
    return p.returncode, (p.stdout.splitlines() or [""])[0], p.stdout


def oa_rows(q, t, k):
    """the Bush orthogonal array OA(q^t; t, k, q) over a prime q, k <= q + 1: evaluations of the
    polynomials of degree < t at k points (the point q stands for the leading coefficient)"""
    rows = []
    for coef in itertools.product(range(q), repeat=t):
        row = []
        for x in range(k):
            row.append(coef[-1] if x == q else sum(c * pow(x, i, q) for i, c in enumerate(coef)) % q)
        rows.append(row)
    return rows


def write(path, rows):
    with open(path, "w") as f:
        f.write("".join(" ".join(map(str, r)) + "\n" for r in rows))


def main():
    fails = 0
    def check(name, ok, detail=""):
        nonlocal fails
        print("%s: %s" % (name, "PASS" if ok else "FAIL " + str(detail)[-1500:]))
        fails += not ok
    rng = random.Random(5)
    with tempfile.TemporaryDirectory() as d:
        cv = os.path.join(d, "ca_verify"); cc = os.path.join(d, "ca_count")
        subprocess.run(["cc", "-O3", "-pthread", "-o", cv, os.path.join(REPO, "ca_verify.c")], check=True)
        subprocess.run(["cc", "-O3", "-pthread", "-o", cc, os.path.join(REPO, "ca_count.c")], check=True)

        # 1. the same verdict as ca_verify
        cases = []
        for q, t, k in ((3, 2, 4), (3, 3, 4), (5, 3, 6), (5, 4, 6), (7, 3, 8), (2, 3, 3), (7, 4, 8)):
            rows = oa_rows(q, t, k); rng.shuffle(rows)
            cases.append(("OA(%d;%d,%d,%d)" % (q ** t, t, k, q), rows, t, q))
            cases.append(("row deleted", rows[1:], t, q))
            r2 = [list(x) for x in rows]; r2[len(r2) // 2][rng.randrange(k)] ^= 1
            r2 = [[min(y, q - 1) for y in x] for x in r2]
            cases.append(("cell changed", r2, t, q))
            r3 = [list(x) for x in rows] + [list(x) for x in rows[:q]]
            r3[0][0] = "-"; r3[3][k - 1] = "*"
            cases.append(("don't-cares", r3, t, q))
            cases.append(("one-based symbols", [[y + 1 if y != "-" else y for y in x] for x in rows], t, q))
        n = same = 0
        for name, rows, t, q in cases:
            path = os.path.join(d, "x.txt"); write(path, rows)
            for extra in [(), ("0/3",), ("1/3",), ("2/3",)] + ([("1/4/p",), ("3/4/p",)] if t >= 3 else []):
                a = first_line(cv, path, t, q, extra)[:2]; b = first_line(cc, path, t, q, extra)[:2]
                n += 1; same += a == b
                if a != b:
                    print("  differs: %s %s %s / %s" % (name, extra, a, b))
        check("ca_count and ca_verify agree (%d runs)" % n, same == n)
        check("broken copies are refused", all(first_line(cc, p, t, q)[0] == 1 for p, t, q in
              [(write(os.path.join(d, "b.txt"), oa_rows(5, 3, 6)[1:]) or os.path.join(d, "b.txt"), 3, 5)]))

        # 2. shards combine with ca_shard_merge
        rows = oa_rows(7, 3, 8); path = os.path.join(d, "oa.txt"); write(path, rows)
        for spec, m in (("%d/5", 5), ("%d/6/p", 6)):
            texts = [first_line(cc, path, 3, 7, (spec % i,))[2] for i in range(m)]
            r = sm.merge(texts, 3, 8, len(rows), 7)
            check("ca_count shards %s merge: verified, %d t-sets" % (spec.replace("%d", "i"), r["combos"]),
                  r["verified"] and r["combos"] == 56 and r["shards"] == m)
        write(path, rows[1:])
        texts = [first_line(cc, path, 3, 7, ("%d/4" % i,))[2] for i in range(4)]
        r = sm.merge(texts, 3, 8, len(rows) - 1, 7)
        check("ca_count shards of a broken array merge: not verified", not r["verified"] and r["gaps"] > 0)

        # 3. the planner and a deposit claim checked by ca_count
        class A: pass
        a = A(); a.runner_threads = 4; a.runner_gb = 14; a.max_shards = 20; a.shard_hours = 5
        p = cu.exact_plan(14249976, 5, 24, 27, False, a)
        check("a claim whose ca_verify needs 27 GB is planned for ca_count", p["exact"] and p["method"] == "ca_count", p)
        p = cu.exact_plan(9, 2, 3, 4, False, a)
        check("a small claim stays with ca_verify", p["exact"] and p["method"] == "ca_verify", p)

        root = os.path.join(d, "deposit"); os.makedirs(root)
        td = os.path.join(d, "table"); os.makedirs(td)
        import csv, check_submission as cs, external_array as ea, builds_on as bo
        for fn, hdr, rws in (("ca_table.csv", cs.TABLE_HEADER, []), ("EXTERNAL.csv", ea.EXTERNAL_HEADER, []),
                             ("references.csv", bo.HEADER, [["oa-bush1952", r"\bbush\b", "K. A. Bush, Orthogonal arrays of "
                                                            "index unity, Ann. Math. Statist. 23 (1952) 426-434", ""]])):
            with open(os.path.join(td, fn), "w", newline="") as f:
                w = csv.writer(f, lineterminator="\n"); w.writerow(hdr); w.writerows(rws)
        for slug, rows9, want in (("test-count-good", ds.oa9(rng), 0), ("test-count-broken", None, 1)):
            if rows9 is None:
                rows9 = ds.oa9(rng); rows9[0] = list(rows9[1])
            sub = ds.make_sub(d, slug, [ds.claim(root, slug + ".txt", rows9)])
            out = os.path.join(d, slug); plan = os.path.join(d, slug + ".json")
            up = os.path.join(TOOLS, "check_upgrades.py")
            rc, txt = ds.run([up, sub, "--plan", plan, "--table-budget-minutes", ds.TINY, "--local-root", root, "--table-dir", td])
            doc = json.load(open(plan))
            for e in doc["entries"]:
                e["method"] = "ca_count"; e["shards"] = 3; e["split"] = "column"
            doc["tasks"] = ["u%d-s%d" % (e["index"], j) for e in doc["entries"] for j in range(3)]
            json.dump(doc, open(plan, "w"))
            for task in doc["tasks"]:
                rc, txt = ds.run([up, sub, "--run", plan, "--task", task, "--out", os.path.join(out, "tasks"),
                                  "--threads", "1", "--local-root", root, "--table-dir", td])
            tasktxt = open(os.path.join(out, "tasks", "u0-s0.txt")).read()
            check("%s: the shard ran ca_count" % slug, "# checker: ca_count" in tasktxt and "# command: ca_count" in tasktxt,
                  tasktxt[:400])
            rc, txt = ds.run([up, sub, "--results", plan, "--tasks", os.path.join(out, "tasks"), "--out", os.path.join(out, "res")])
            rc2, txt2 = ds.enter(sub, root, td, cv, os.path.join(out, "res"))
            got = ds.rows_from(td, slug)
            if want == 0:
                check("%s: verified by ca_count in 3 shards and entered VERIFIED" % slug,
                      rc == 0 and "ca_count" in txt and rc2 == 0 and len(got) == 1 and got[0]["tier"] == "VERIFIED", txt + txt2)
            else:
                check("%s: the ca_count shards fail it and nothing is entered" % slug,
                      rc == 1 and "NOT A COVERING ARRAY" in txt and rc2 == 1 and not got, txt + txt2)
    print("ca_count: %s" % ("all passed" if not fails else "%d FAILED" % fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
