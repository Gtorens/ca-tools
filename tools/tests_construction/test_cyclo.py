#!/usr/bin/env python3
"""cyclo-1: for primes up to 110, v = 2, 3, 4, the plain and shifted forms and t = 3, 4, the certificate's
coverage verdict equals ca_verify on the whole array (both outcomes occur), and the rebuilt array hashes as an
independent build of the first k columns; a g that is not a primitive root, v not dividing p - 1, p not prime
and k above the number of columns are rejected by cyclo_params; with constant rows appended the verdict
still equals ca_verify on the whole array; with "shifts" (a subset of Z_v, stacked; since 2026-12-06) the verdict
equals ca_verify on the whole array, Groemping's 3-level cyclotomy shift arrays in table/arrays are rebuilt row for
row, and shifts with form shifted is rejected."""
import hashlib, json, os, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools"))
import construction_cert as cc


def proot(p):
    m, fac, d = p - 1, set(), 2
    while d * d <= m:
        while m % d == 0:
            fac.add(d); m //= d
        d += 1
    if m > 1:
        fac.add(m)
    return next(g for g in range(2, p) if all(pow(g, (p - 1) // f, p) != 1 for f in fac))


def build(p, v, form, g):
    cls = [0] * p; x = 1
    for e in range(p - 1):
        cls[x] = e % v; x = x * g % p
    X = [[0 if c == r else cls[(c - r) % p] for c in range(p)] for r in range(p)]
    if form == "plain":
        return X
    return [[(x + s) % v for x in row] + [s] for s in range(v) for row in X]



def rebuild_stored_shift_arrays():
    """Groemping's 3-level cyclotomy shift arrays, stored in table/arrays (stored arrays never change),
    rebuilt row for row by cyclo-1 with shifts [0, 1] and the smallest primitive root; returns the failures"""
    import gzip
    bad = 0
    arrays = os.path.join(REPO, "table", "arrays")
    for N, p, const in (("868", 433, [0, 2]), ("974", 487, []), ("1046", 523, [])):
        fn = os.path.join(arrays, "CA_%s_4_%d_3.txt" % (N, p))
        op = open if os.path.exists(fn) else gzip.open
        fn = fn if os.path.exists(fn) else fn + ".gz"
        stored = sorted(tuple(map(int, l.split())) for l in op(fn, "rt") if l.strip())
        c = {"p": p, "g": proot(p), "v": 3, "diag": 0, "form": "plain", "shifts": [0, 1], "cols": p, "const": const}
        ok = sorted(tuple(r) for r in cc.cyclo_rows(c)) == stored
        print("cyclotomy shift CA(%s; 4, %d, 3) of table/arrays rebuilt row for row: %s"
              % (N, p, "PASS" if ok else "FAIL"))
        bad += not ok
    return bad

def main():
    t0 = time.time(); fails = 0; seen = {True: 0, False: 0}; n = 0
    with tempfile.TemporaryDirectory() as d:
        exe = os.path.join(d, "ca_verify")
        subprocess.run(["cc", "-O3", "-pthread", "-o", exe, os.path.join(REPO, "ca_verify.c")], check=True)
        os.environ["CA_VERIFY"] = exe
        full = os.path.join(d, "full.txt"); cert = os.path.join(d, "c.json")
        for p in [q for q in range(11, 110) if cc.is_prime(q)]:
            for v in (2, 3, 4):
                if (p - 1) % v:
                    continue
                g = proot(p)
                for form in ("plain", "shifted"):
                    A = build(p, v, form, g); K = len(A[0])
                    with open(full, "w") as f:
                        f.write("".join(" ".join(map(str, r)) + "\n" for r in A))
                    for t in (3, 4):
                        k = K - 2
                        whole = subprocess.run([exe, full, str(t), str(v), "2"], capture_output=True,
                                               text=True).stdout.strip().splitlines()[-1].startswith("VERIFIED")
                        json.dump({"format": cc.FORMAT, "construction": "cyclo-1", "t": t, "v": v, "p": p, "g": g,
                                   "form": form, "expected": {"N": len(A), "k": k, "array_sha256": "0" * 64}},
                                  open(cert, "w"))
                        r = cc.run(cert, None)
                        cov = not any(f[0] == "cyclo_coverage" for f in r["failures"])
                        sha = hashlib.sha256("".join(" ".join(map(str, row[:k])) + "\n" for row in A).encode()).hexdigest()
                        ok = cov == whole and r["sha256"] == sha and r["N"] == len(A)
                        seen[whole] += 1; n += 1
                        if not ok:
                            fails += 1
                            print("FAIL p %d v %d %s t %d: whole array %s, certificate %s, hash %s"
                                  % (p, v, form, t, whole, cov, r["sha256"] == sha))
        print("%d arrays: the certificate agrees with ca_verify on the whole array (%d covering, %d not), "
              "and every rebuild hashes as an independent build: %s"
              % (n, seen[True], seen[False], "PASS" if fails == 0 else "FAIL"))
        ok = seen[True] > 20 and seen[False] > 20
        print("both outcomes occur often: %s" % ("PASS" if ok else "FAIL")); fails += not ok
        # constant rows appended (Colbourn's arrays with v - 1 or v constant rows): the verdict still equals
        # ca_verify on the whole array, and constant rows change some verdicts from not covering to covering
        cseen = {True: 0, False: 0}; cn = 0; turned = 0
        for p in [q for q in range(11, 80) if cc.is_prime(q)]:
            for v in (2, 3):
                if (p - 1) % v:
                    continue
                g = proot(p)
                for form, const in (("plain", list(range(1, v))), ("plain", list(range(v))), ("shifted", list(range(v)))):
                    A = build(p, v, form, g); K = len(A[0])
                    for t in (3, 4):
                        k = K - 1
                        B = A + [[s] * K for s in const]
                        with open(full, "w") as f:
                            f.write("".join(" ".join(map(str, r)) + "\n" for r in B))
                        whole = subprocess.run([exe, full, str(t), str(v), "2"], capture_output=True,
                                               text=True).stdout.strip().splitlines()[-1].startswith("VERIFIED")
                        json.dump({"format": cc.FORMAT, "construction": "cyclo-1", "t": t, "v": v, "p": p, "g": g,
                                   "form": form, "constant_rows": const,
                                   "expected": {"N": len(B), "k": k, "array_sha256": "0" * 64}}, open(cert, "w"))
                        r = cc.run(cert, None)
                        cov = not any(f[0] == "cyclo_coverage" for f in r["failures"])
                        sha = hashlib.sha256("".join(" ".join(map(str, row[:k])) + "\n" for row in B).encode()).hexdigest()
                        okc = cov == whole and r["sha256"] == sha and r["N"] == len(B)
                        cseen[whole] += 1; cn += 1
                        with open(full, "w") as f:
                            f.write("".join(" ".join(map(str, r)) + "\n" for r in A))
                        turned += whole and not subprocess.run([exe, full, str(t), str(v), "2"], capture_output=True,
                                                               text=True).stdout.strip().splitlines()[-1].startswith("VERIFIED")
                        if not okc:
                            fails += 1
                            print("FAIL constant rows %s, p %d v %d %s t %d: whole %s, certificate %s" % (const, p, v, form, t, whole, cov))
        ok = cseen[True] > 5 and cseen[False] > 5 and turned > 0
        print("%d arrays with constant rows: the certificate agrees with ca_verify (%d covering, %d not; %d covering "
              "only with the constant rows): %s" % (cn, cseen[True], cseen[False], turned, "PASS" if ok and not fails else "FAIL"))
        fails += not ok
        base = {"format": cc.FORMAT, "construction": "cyclo-1", "t": 3, "v": 3, "p": 31, "g": 3, "form": "plain",
                "expected": {"N": 31, "k": 29, "array_sha256": "0" * 64}}
        for name, mod in (("a g that is not a primitive root", {"g": 4}), ("v not dividing p - 1", {"v": 4}),
                          ("p not prime", {"p": 33, "g": 5}),
                          ("k above the number of columns", {"expected": {"N": 31, "k": 40, "array_sha256": "0" * 64}})):
            c = dict(base); c.update(mod); json.dump(c, open(cert, "w"))
            r = cc.run(cert, None)
            ok = not r["ok"] and any(f[0] == "cyclo_params" for f in r["failures"])
            print("%s rejected by cyclo_params: %s" % (name, "PASS" if ok else "FAIL")); fails += not ok
        # shifts (since 2026-12-06): the plain array plus s for a subset of Z_v, stacked; the verdict equals
        # ca_verify on the whole array, and the 3-level cyclotomy shift arrays of Groemping in table/arrays
        # are rebuilt row for row with the smallest primitive root
        import itertools
        sseen = {True: 0, False: 0}; sn = 0
        for p in [q for q in range(13, 80) if cc.is_prime(q)]:
            for v in (3, 4, 6):
                if (p - 1) % v:
                    continue
                g = proot(p); X = build(p, v, "plain", g)
                for size, t in [(z, t) for z in range(1, v) for t in (3, 4)]:
                    for shifts in list(itertools.combinations(range(v), size))[:3]:
                        A = [[(x + s) % v for x in row] for s in shifts for row in X]
                        with open(full, "w") as f:
                            f.write("".join(" ".join(map(str, r)) + "\n" for r in A))
                        whole = subprocess.run([exe, full, str(t), str(v), "2"], capture_output=True,
                                               text=True).stdout.strip().splitlines()[-1].startswith("VERIFIED")
                        json.dump({"format": cc.FORMAT, "construction": "cyclo-1", "t": t, "v": v, "p": p, "g": g,
                                   "form": "plain", "shifts": list(shifts),
                                   "expected": {"N": len(A), "k": p, "array_sha256": "0" * 64}}, open(cert, "w"))
                        r = cc.run(cert, None)
                        cov = not any(f[0] == "cyclo_coverage" for f in r["failures"])
                        sha = hashlib.sha256("".join(" ".join(map(str, row)) + "\n" for row in A).encode()).hexdigest()
                        sseen[whole] += 1; sn += 1
                        if not (cov == whole and r["sha256"] == sha):
                            fails += 1
                            print("FAIL shifts p %d v %d t %d %s: whole %s, certificate %s" % (p, v, t, shifts, whole, cov))
        ok = sseen[True] > 5 and sseen[False] > 5
        print("%d shift-subset arrays agree with ca_verify (%d covering, %d not): %s"
              % (sn, sseen[True], sseen[False], "PASS" if ok else "FAIL")); fails += not ok
        try:
            cc.load_cyclo({"format": cc.FORMAT, "construction": "cyclo-1", "t": 4, "v": 3, "p": 13, "g": 2,
                           "form": "shifted", "shifts": [0, 1], "expected": {"N": 26, "k": 13}}, b"x", "c", None)
            print("shifts with form shifted rejected: FAIL"); fails += 1
        except cc.CertError:
            print("shifts with form shifted rejected: PASS")
    print("%d failure(s), %.0f s" % (fails, time.time() - t0))
    return 1 if fails else 0


if __name__ == "__main__":
    # rebuild_stored_shift_arrays reads table/arrays, so it runs here, outside main (test_no_live_pins.py)
    rc = main()
    bad = rebuild_stored_shift_arrays()
    sys.exit(1 if (rc or bad) else 0)
