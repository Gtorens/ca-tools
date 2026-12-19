"""sel6.py - choose the certificates worth writing from the output of plan6.py (t = 6, v = 2, e = 3).

usage: python3 sel6.py PLAN.txt > LIST
PLAN.txt is the output of plan6.py DIR.  For every row of table/ca_frame.csv (t = 6, v = 2) the array of the plan
with at least as many columns and the fewest rows is taken when it is below the row; only arrays with no more
columns than the widest row of the table are considered.  The distinct arrays are printed as lines "q widths"
(or "q -" for k = q^3, "q +p" for p further columns) for cz6_build.py.
"""
import sys, os, re, csv

ROOT = os.environ.get('CA_TOOLS', '.')      # the root of ca-tools
plan = []
for l in open(sys.argv[1]):
    m = re.match(r'# k=(\d+) N=(\d+) table=(\S+) q=(\d+) (widths|extra)=(\S+)', l)
    if m:
        w = m.group(6) if m.group(5) == 'widths' else '+' + m.group(6)
        plan.append((int(m.group(1)), int(m.group(2)), int(m.group(4)), w))
fr = sorted((int(r['k']), int(r['N'])) for r in csv.DictReader(open(ROOT + '/table/ca_frame.csv')) if r['t'] == '6' and r['v'] == '2')
kmax = fr[-1][0]
pick = {}
for k0, N0 in fr:
    c = [p for p in plan if k0 <= p[0] <= kmax]
    if not c:
        continue
    b = min(c, key=lambda p: (p[1], -p[0]))
    if b[1] < N0:
        pick[b] = pick.get(b, 0) + 1
for k, N, q, w in sorted(pick):
    print('%d %s' % (q, w))
sys.stderr.write('%d arrays of the plan cover %d rows of the table\n' % (len(pick), sum(pick.values())))
