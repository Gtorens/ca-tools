#!/usr/bin/env python3
"""weightclass-1: for k up to 9, every t up to k and every set of weights W of size 1 to 3, the certificate's
coverage verdict equals an exhaustive check of the whole array (both outcomes occur), and the rebuilt array
hashes as an independent build; the Johnson-Entringer arrays (the smallest class of weights mod 3 at k = t + 2) and the array
CA(142506; 10, 29, 2) (weights 5 and 25) are accepted; a repeated weight, a weight above k and t above k are
rejected by wc_params; a cert with the wrong expected hash is rejected by sha256."""
import hashlib, itertools, json, os, random, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools"))
import construction_cert as cc


def build(k, W):
    return [[1 if i in S else 0 for i in range(k)] for w in W for S in itertools.combinations(range(k), w)]


def sha(A):
    return hashlib.sha256("".join(" ".join(map(str, r)) + "\n" for r in A).encode()).hexdigest()


def cert_for(path, t, k, W, N, h):
    json.dump({"format": cc.FORMAT, "construction": "weightclass-1", "t": t, "v": 2, "k": k, "weights": W,
               "expected": {"N": N, "k": k, "array_sha256": h}}, open(path, "w"))


def main():
    t0 = time.time(); fails = 0; seen = {True: 0, False: 0}; n = 0
    rnd = random.Random(20261128)
    with tempfile.TemporaryDirectory() as d:
        cert = os.path.join(d, "c.json")
        for k in range(2, 10):
            sets = [list(W) for r in (1, 2, 3) for W in itertools.combinations(range(k + 1), r)]
            rnd.shuffle(sets)
            for W in sets[:40]:
                if rnd.random() < 0.5:
                    W = W[::-1]                       # the order of W is the order of the rows
                A = build(k, W)
                for t in range(1, k + 1):
                    whole = cc.ca_missing(A, t, 2) is None
                    cert_for(cert, t, k, W, len(A), sha(A))
                    r = cc.run(cert, None)
                    ok = r["ok"] == whole and r["sha256"] == sha(A) and r["N"] == len(A)
                    if not ok:
                        print("k %d t %d W %s: certificate %s, exhaustive %s" % (k, t, W, r["ok"], whole))
                    fails += not ok; seen[whole] += 1; n += 1
        print("%d arrays: the certificate agrees with the exhaustive check (%d covering, %d not), and every "
              "rebuild hashes as an independent build: %s" % (n, seen[True], seen[False], "PASS" if fails == 0 else "FAIL"))
        ok = seen[True] > 100 and seen[False] > 100
        print("both outcomes occur often: %s" % ("PASS" if ok else "FAIL")); fails += not ok
        for t in range(2, 9):
            k = t + 2; W = min(([w for w in range(k + 1) if w % 3 == r] for r in range(3)), key=lambda W: len(build(k, W)))
            A = build(k, W)
            cert_for(cert, t, k, W, len(A), sha(A))
            r = cc.run(cert, None)
            ok = r["ok"] and len(A) == 2 ** (t + 2) // 3
            print("Johnson-Entringer t = %d, N = %d = floor(2^(t+2)/3): %s" % (t, len(A), "PASS" if ok else "FAIL"))
            fails += not ok
        cert_for(cert, 10, 29, [5, 25], 142506, "3bb10eaccc1fa7d3b67f5d6447d840bcdef413060dccdef528274e5674dc3a92")
        r = cc.run(cert, None)
        print("CA(142506; 10, 29, 2), weights 5 and 25: %s" % ("PASS" if r["ok"] else "FAIL")); fails += not r["ok"]
        for name, (t, k, W), check in (("a repeated weight", (2, 5, [1, 1, 3]), "wc_params"),
                                       ("a weight above k", (2, 5, [1, 6]), "wc_params"),
                                       ("t above k", (6, 5, [1, 3]), "wc_params")):
            cert_for(cert, t, k, W, 1, "0" * 64)
            r = cc.run(cert, None)
            ok = not r["ok"] and any(f[0] == check for f in r["failures"])
            print("%s rejected by %s: %s" % (name, check, "PASS" if ok else "FAIL")); fails += not ok
        A = build(5, [1, 4]); cert_for(cert, 2, 5, [1, 4], len(A), "0" * 64)
        r = cc.run(cert, None)
        ok = not r["ok"] and [f[0] for f in r["failures"]] == ["sha256"]
        print("a wrong expected hash rejected by sha256 alone: %s" % ("PASS" if ok else "FAIL")); fails += not ok
    print("%d failure(s), %.0f s" % (fails, time.time() - t0))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
