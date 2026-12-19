"""Write and check product-ctj-1 certificates for the wins of t2_engine.py (t2_wins2.pkl).
Usage: t2_certs.py [in|out] [v_k ...]   -> certs_t2/*.cert.json and certs_t2/summary_<mode>.csv"""
import sys, json, pickle, re, os, csv, time
sys.path.insert(0, '.')
import t2_engine as E

OUT = 'certs_t2'


def one(v, k, N, x):
    name = 'CA_%d_2_%d_%d.cert.json' % (N, k, v)
    path = os.path.join(OUT, name)
    c = E.cert_top(x, v)
    json.dump(c, open(path, 'w'), separators=(',', ':'))
    t0 = time.time()
    rc, out = E.run_cert(path)
    fails = [l for l in out.splitlines() if l.startswith('FAIL')]
    m = re.search(r'^N = (\d+)\s+k = (\d+).*sha256 = ([0-9a-f]{64})', out, re.M)
    status = 'REJECTED'
    sha = ''
    if m and len(fails) == 1 and fails[0].startswith('FAIL [sha256]') and int(m.group(1)) == N and int(m.group(2)) == k:
        sha = m.group(3)
        c['expected']['array_sha256'] = sha
        json.dump(c, open(path, 'w'), separators=(',', ':'))
        rc, out = E.run_cert(path)
        if rc == 0 and 'CERTIFICATE VALID' in out:
            status = 'ACCEPTED'
    return name, status, sha, time.time() - t0, out, os.path.getsize(path)


if __name__ == '__main__':
    res = pickle.load(open('t2_wins2.pkl', 'rb'))
    mode = sys.argv[1] if len(sys.argv) > 1 else 'in'
    only = sys.argv[2:]
    rows = []
    for v in sorted(res):
        for k, N, cur, x in res[v]:
            if (cur is None) != (mode == 'out'):
                continue
            if only and ('%d_%d' % (v, k)) not in only:
                continue
            name, status, sha, dt, out, size = one(v, k, N, x)
            print(name, status, '%.1fs' % dt, size, flush=True)
            if status != 'ACCEPTED':
                print(out[-1500:], flush=True)
            rows.append(dict(t=2, v=v, k=k, N=N, table_N=cur if cur is not None else '', cert=name, status=status, array_sha256=sha,
                             recipe=E.describe(x), leaves=';'.join(sorted(E.leaves(x)))))
            w = csv.DictWriter(open(os.path.join(OUT, 'summary_%s.csv' % mode), 'w', newline=''), fieldnames=list(rows[0]))
            w.writeheader(); w.writerows(rows)
    print('DONE', len(rows), sum(1 for r in rows if r['status'] == 'ACCEPTED'))
