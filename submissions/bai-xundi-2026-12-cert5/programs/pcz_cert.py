"""Build and check powercz-1 certificates for the points of pcz_front.json (narrow rows at points inf and 0,
p extra columns). usage: pcz_cert.py OUTDIR [index ...]"""
import sys, os, json, re, subprocess, hashlib, csv, math
sys.path.insert(0, '.')
from pct_cert import field, family_rows, turan
from calib import load_array
ROOT = os.environ.get('CA_TOOLS', '../ca-tools')
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
man = {m['file']: m for m in csv.DictReader(open(ROOT + '/table/MANIFEST.csv'))}

def ing_entry(t, v, w, kind, f, sh, cache):
    if kind == 'table':
        return 'T%d' % w, {"table": sh, "covers": {"all": True}}
    name = 'C%d' % w
    A = load_array(os.path.join(ROOT, 'table/arrays', f))[:, :w]
    txt = ''.join(' '.join(map(str, r)) + '\n' for r in A.tolist())
    fn = 'cut_%d_%d_%d_from_%s' % (t, v, w, f.replace('.gz', ''))
    open(os.path.join(OUT, fn), 'w').write(txt)
    return name, {"file": fn, "sha256": hashlib.sha256(txt.encode()).hexdigest(), "covers": {"all": True}}

def build(o):
    t, v, q, e, M, p, nw = o['t'], o['v'], o['q'], o['e'], o['M'], o['p'], o['nw']
    ings = {}
    fname, fing = ing_entry(t, v, q + p, o['full'][0], o['full'][1], man[o['full'][1]]['sha256'], None)
    ings[fname] = fing
    nnames = []
    for w, (kind, f) in zip(nw, o['narrow']):
        nm, ent = ing_entry(t, v, w + p, kind, f, man[f]['sha256'], None)
        ings[nm] = ent; nnames.append(nm)
    cert = {"format": "construction-cert-1", "construction": "powercz-1", "t": t, "v": v, "e": e}
    # points: narrow rows first at inf (q) and 0, then 1,2,...
    pts = []
    if len(nw) >= 1: pts.append(q)
    if len(nw) >= 2: pts.append(0)
    rest = [x for x in ([0] if len(nw) < 2 else []) + list(range(1, q)) + ([q] if len(nw) < 1 else [])]
    while len(pts) < M: pts.append(rest.pop(0))
    if p == 0:
        pp, m, mod, _ = field(q)
        f = {"q": q, "p": pp, "m": m}
        if m > 1: f["modulus"] = mod
        cert["field"] = f
        rows = []
        for i, x in enumerate(pts):
            if i < len(nw):
                rows.append({"point": ("inf" if x == q else x), "forbidden": list(range(nw[i], q)), "ingredient": nnames[i]})
            else:
                rows.append({"point": ("inf" if x == q else x), "forbidden": [], "ingredient": fname})
        cert["family"] = {"type": "reed-solomon", "rows": rows}
    else:
        allrows, _ = family_rows(q, e, q + 1)
        vals = [allrows[x] for x in pts]
        keep = [c for c in range(q ** e) if all(vals[i][c] < nw[i] for i in range(len(nw)))]
        rows = []
        for i in range(M):
            wd = (nw[i] if i < len(nw) else q)
            rows.append({"width": wd + p, "values": [vals[i][c] for c in keep] + list(range(wd, wd + p)),
                         "ingredient": (nnames[i] if i < len(nw) else fname)})
        cert["family"] = {"type": "explicit", "rows": rows}
    cert["ingredients"] = ings
    cert["expected"] = {"N": o['N'], "k": o['k'], "array_sha256": "0" * 64}
    return cert

def check(path):
    r = subprocess.run(['python3', ROOT + '/tools/construction_cert.py', path], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr

pts = [o for o in json.load(open('pcz_front.json'))]
idx = [int(x) for x in sys.argv[2:]] or range(len(pts))
for i in idx:
    o = pts[i]
    cert = build(o)
    name = 'CA_%d_%d_%d_%d.cert.json' % (o['N'], o['t'], o['k'], o['v'])
    path = os.path.join(OUT, name)
    json.dump(cert, open(path, 'w'), separators=(',', ':'))
    rc, out = check(path)
    fails = [l for l in out.splitlines() if l.startswith('FAIL')]
    mm = re.search(r'^N = (\d+)\s+k = (\d+).*sha256 = ([0-9a-f]{64})', out, re.M)
    if mm and len(fails) == 1 and fails[0].startswith('FAIL [sha256]'):
        cert["expected"]["array_sha256"] = mm.group(3)
        json.dump(cert, open(path, 'w'), separators=(',', ':'))
        rc, out = check(path)
    print(i, name, 'rc', rc, 'size', os.path.getsize(path), out.strip().splitlines()[-1][:150] if out.strip() else '', flush=True)
