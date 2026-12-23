"""Checks every side stage with build/sim: both ends from both sides, every spark, chest and voice."""
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); SIM = os.path.join(ROOT, 'build', 'sim')
PRIZE = '*$k'; PL = {'m': (0, 64), 'M': (0, 96), 'v': (1, 56), 'f': (2, 0)}
def compile():
    src = os.path.join(ROOT, 'tools', 'sim.c')
    if not os.path.exists(SIM) or os.path.getmtime(SIM) < max(os.path.getmtime(src), os.path.getmtime(os.path.join(ROOT, 'src', 'phys.h'))): subprocess.check_call(['cc', '-O2', '-Wno-unused-result', '-o', SIM, src])
def ask(rows, tools, dk, start, targets, path=None, win='0'):
    W, H = len(rows[0]), len(rows); keep = '#=^wB?SiCYXWQL<>H~'; g = [''.join(c if c in keep else '.' for c in r) for r in rows]; g = [r.replace('B', '#' if 0 else 'B') for r in g]
    p = [(x, y)+PL[c] for y, r in enumerate(rows) for x, c in enumerate(r) if c in PL]
    t = '%d %d %d %d\n%s\n%d\n%s\n%d\n%s\n%d %d %d\n' % (W, H, tools, dk, '\n'.join(g), len(p), '\n'.join('%d %d %d %d' % q for q in p), len(targets), '\n'.join('%d %d' % q for q in targets), *start)
    r = subprocess.run([SIM]+(['-p', str(path)] if path is not None else []), env={**os.environ, 'WIN': win}, input=t, capture_output=True, text=True); L = r.stdout.split('\n'); res = [tuple(map(int, l.split())) for l in L if l and l[0] in '01']
    return res, next((list(map(int, l[1:].split())) for l in L if l.startswith('P')), None), r.stderr.strip()
def look(*a):
    """a narrow window first (fast), then wider ones. Whatever is found is a real way"""
    for w in ('22', '40', '0'):
        r = ask(*a, win=w)
        if all(x[0] for x in r[0]): break
    return r
def check(cid, rows, tools, dk, ends):
    a, b = ends; pr = [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c in PRIZE]
    clear = [''.join('.' if (c == 'X' and tools & 4) or (c == 'W' and tools & 2) or c in 'LC' else ('i' if tools & 8 else '~') if c == '%' else c for c in r) for r in rows]
    f, _, e1 = look(clear, tools, dk, (a[0]+1, a[1], 1), [b]+pr); k, _, e2 = look(clear, tools, dk, (b[0]-1, b[1], -1), [a]); out = []
    if not f[0][0]: out.append('no way across: '+e1)
    if not k[0][0]: out.append('no way back: '+e2)
    miss = [p for p, r in zip(pr, f[1:]) if not r[0]]
    if miss: out.append('out of reach: %s' % miss)
    return cid, f[0][1], out
def main(ids=None):
    compile(); import build, story, places; jobs = [(c, M) for c, M in build.CONDS.items() if not ids or c in ids]
    with ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda j: check(j[0], *j[1]), jobs))
    bad = 0
    for c, t, o in res: print('conduit %-3s %5.1fs  %s' % (c, t/60, '; '.join(o) or 'ok')); bad += bool(o)
    return bad
NEED = {'a': 0, 'q': 1, 'w': 2, 'x': 4, 'c': 8, 'g': 16, 'd': 64}
def pieces():
    """every piece of tools/chunks.py by itself, plain and mirrored"""
    compile(); import chunks; jobs = []
    for n in chunks.C:
        for v in (n, n+'~'):
            r = chunks.stage([v], sparks=sum(x.count('*') for x in chunks.C[n])); jobs.append((v, r, NEED[n[0]] | (1 if n[0] in 'gd' and 0 else 0)))
    def one(j):
        n, r, t = j; W = len(r[0]); return check(n, r, t, 0, ((0, 9), (W-1, 9)))
    with ThreadPoolExecutor(8) as ex: res = list(ex.map(one, jobs))
    bad = [(c, o) for c, t, o in res if o]
    for c, o in bad: print(c, '; '.join(o))
    print(len(res)-len(bad), 'of', len(res), 'pieces pass'); return len(bad)
if __name__ == '__main__': sys.exit(pieces() if sys.argv[1:] == ['pieces'] else main([int(x) for x in sys.argv[1:]]))
