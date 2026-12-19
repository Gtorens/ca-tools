#!/usr/bin/env python3
"""zerosum-1: for t = 1..4 and v = 2..7 the certificate is valid, the rebuilt array is an exhaustively checked
OA(v^t; t, t+1, v) and hashes as an independent build; a wrong expected hash is rejected by sha256 alone and
v^t above the limit by zs_params."""
import hashlib, itertools, json, os, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools"))
import construction_cert as cc


def main():
    t0 = time.time(); fails = 0; n = 0
    with tempfile.TemporaryDirectory() as d:
        cert = os.path.join(d, "z.json")
        for t in range(1, 5):
            for v in range(2, 8):
                A = [list(p) + [sum(p) % v] for p in itertools.product(range(v), repeat=t)]
                h = hashlib.sha256("".join(" ".join(map(str, r)) + "\n" for r in A).encode()).hexdigest()
                json.dump({"format": cc.FORMAT, "construction": "zerosum-1", "t": t, "v": v,
                           "expected": {"N": len(A), "k": t + 1, "array_sha256": h}}, open(cert, "w"))
                r = cc.run(cert, None)
                ok = r["ok"] and cc.ca_missing(A, t, v) is None
                if not ok:
                    print("t %d v %d: certificate %s" % (t, v, r["failures"]))
                fails += not ok; n += 1
        print("%d arrays valid, exhaustively covering and hashed as an independent build: %s"
              % (n, "PASS" if fails == 0 else "FAIL"))
        json.dump({"format": cc.FORMAT, "construction": "zerosum-1", "t": 3, "v": 4,
                   "expected": {"N": 64, "k": 4, "array_sha256": "0" * 64}}, open(cert, "w"))
        r = cc.run(cert, None)
        ok = not r["ok"] and [f[0] for f in r["failures"]] == ["sha256"]
        print("a wrong expected hash rejected by sha256 alone: %s" % ("PASS" if ok else "FAIL")); fails += not ok
        json.dump({"format": cc.FORMAT, "construction": "zerosum-1", "t": 12, "v": 10,
                   "expected": {"N": 10 ** 12, "k": 13, "array_sha256": "0" * 64}}, open(cert, "w"))
        r = cc.run(cert, None)
        ok = not r["ok"] and any(f[0] == "zs_params" for f in r["failures"])
        print("v^t above the limit rejected by zs_params: %s" % ("PASS" if ok else "FAIL")); fails += not ok
    print("%d failure(s), %.0f s" % (fails, time.time() - t0))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
