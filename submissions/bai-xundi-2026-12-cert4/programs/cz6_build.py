"""cz6_build.py - write and check the certificates of cz6_list.txt (t = 6, v = 2, e = 3) with cz_mix.py.

usage: python3 cz6_build.py DIR LIST [jobs]
DIR holds the block files, named KIND_w.txt: F1 (weights 1..6), F0 (0..5), S15 (1..5), S13 and S123 (1..3), S35 and S345
(3..5), S24 (2..4), on w columns.  Every line of LIST is "q widths"; the blocks on q columns are the wide ones,
the blocks on the listed widths may fill the narrow rows.  A line "q +p" asks for p further columns instead
(k = q^3 + p, blocks on q + p columns).
"""
import sys, os, subprocess, concurrent.futures

D, LIST = sys.argv[1], sys.argv[2]
jobs = int(sys.argv[3]) if len(sys.argv) > 3 else 1
RNG = {'F1': (1, 6), 'F0': (0, 5), 'S15': (1, 5), 'S13': (1, 3), 'S123': (1, 3), 'S35': (3, 5), 'S345': (3, 5), 'S24': (2, 4)}
BL = {}
for f in sorted(os.listdir(D)):
    if f.endswith('.txt') and f[:-4].rsplit('_', 1)[0] in RNG:
        kind, w = f[:-4].rsplit('_', 1)
        BL.setdefault(int(w), []).append((f[:-4], f) + RNG[kind])


def run(line):
    q, ws = line.split()
    q = int(q)
    extra = int(ws[1:]) if ws.startswith('+') else 0
    widths = [] if ws == '-' or extra else [int(x) for x in ws.split(',')]
    args = ['python3', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cz_mix.py'), '6', str(q), '3', D]
    if widths:
        args.append('--widths=' + ws)
    if extra:
        args.append('--extra=%d' % extra)
    for w in [q + extra] + sorted(set(widths)):
        for name, f, lo, hi in BL[w]:
            args.append('%s=%s:%d-%d%s' % (name, f, lo, hi, '' if w == q + extra else '@%d' % w))
    r = subprocess.run(args, capture_output=True, text=True)
    return line, (r.stdout + r.stderr).strip()


lines = [l.strip() for l in open(LIST) if l.strip() and not l.startswith('#')]
with concurrent.futures.ThreadPoolExecutor(jobs) as ex:
    for line, out in ex.map(run, lines):
        print('[%s]' % line)
        print(out, flush=True)
