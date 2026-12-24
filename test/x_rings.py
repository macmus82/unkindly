"""Every ring of the side stages, over a gap (both ways) or below a ledge, played the way a person plays: a run up, a jump, SELECT at some moment, and then nothing but the
direction and A held down. tools/prove.py plays perfectly, so it calls things possible that nobody would ever manage.
python x_rings.py [sameboy] [part of parts, such as 0/4] [cNN ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
import build, story, places
if 'sameboy' in sys.argv:
    import sameboy
    class G(sameboy.SB, Bot):
        def __init__(s, *k, **q): sameboy.SB.__init__(s); s.fire_t = 0; s.keys = ''; s.seen = []; s.lag = 3
else: G = Bot
NEED = 66      # percent that must work inside the best window of moments: 9 frames for the first throw, 12 for the second
g = G(); g.begin(); [g.setflag(f) for f in ('met_elder', 'moth', 'percy1', 'no3')]; M8 = g.pb.memory; at = lambda i: 0xC400+32*i
def gaps():
    for c, (rows, t, dk, ends) in sorted(build.CONDS.items()):
        q = [(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch == 'Q']; r = rows[10]+'#'; x = 0
        while x < len(r):
            a = x
            while r[x] != '#': x += 1
            z = [p for p in q if a <= p[0] < x]
            if x > a and z: yield c, t, a-1, x, len(z)
            x += 1
def empty():
    for i in range(14):
        if 0 < M8[at(i)] < E['BOMB']: M8[at(i)] = 0; g.w('e_sx', 255, i)
def cross(c, t, L, R, sd, early, first, again, u1='', u2=''):
    """early: cells before the edge; first: frames from the jump to SELECT; again: frames from one ring's hop to the next SELECT; u: aimed up as well"""
    d = 'r' if sd > 0 else 'l'; rows = build.CONDS[c][0]; e = L if sd > 0 else R; free = lambda x: 0 <= x < len(rows[0]) and rows[10][x] == '#' and rows[9][x] in '.123NEVT*' and rows[8][x] in '.123*'
    m = next(k for k in range(6) if k == 5 or not free(e-(k+1)*sd))
    x0, xj = (L-m, (L+1-min(early, m+.5))*256) if sd > 0 else (R+m, (R+min(early, m+.5))*256)      # the run-up is as long as the ground is free
    g.goto('c%d' % c, x0, 9, 3 if sd > 0 else 2); g.run(2, ''); empty(); g.w('p_inv', 0); g.svw('hp', 60); g.svw('hpmax', 60); g.svw('tools', t); g.svw('tool', 0); g.w('god', 1)
    for _ in range(150):
        if (g.g16('p_x')-xj)*sd >= 0: break
        g.run(1, d)
    def leg(first, again, u1, u2):
        g.run(first, d+'a'); g.run(2, d+u1+'ae'); g.run(1, d+u1+'a'); wait = None; was = 0
        for k in range(260):
            st = g.g('p_st')
            if was and st != 3: wait = again
            was = st == 3
            if wait is not None: wait -= 1
            near = wait is not None and again < 99; g.run(1, d+('' if was else 'a')+('e' if near and -2 <= wait < 0 else '')+(u2 if near and -3 <= wait < 0 else ''))
            if g.g('p_gnd') and k > 8: break
        x = g.g16('p_x')/256; return x > R-.35 if sd > 0 else x < L+1.35
    if leg(first, again, u1, u2): return True
    x = g.g16('p_x')/256
    if not L+1.4 < x < R-.4 or not g.g('p_gnd') or g.sv('hp') < 60 or again == 99: return False
    g.run(10, ''); return leg(again, 99, u2, '')      # on a ledge in the middle: a breath, and on from there
def walls():
    """the rings over solid ground: they pull Wren up a wall or to a ledge.  stage, tools, ring, side, column and row of what is up there"""
    for c, (rows, t, dk, ends) in sorted(build.CONDS.items()):
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                if ch != 'Q' or rows[10][x] != '#': continue
                for sd in (1, -1):
                    for k in range(1, 5):
                        z = x+k*sd; top = next((q for q in range(2, 8) if rows[q][z] in '#=' and rows[q-1][z] not in '#='), None)
                        if top is not None: yield c, t, x, y, sd, z, top; break
def climb(c, t, x, y, sd, z, top, off, first):
    """from under the ring (off: cells beside it): a jump, UP and SELECT, then only the direction and A"""
    d = 'r' if sd > 0 else 'l'; g.goto('c%d' % c, x, 9, 3 if sd > 0 else 2); g.run(2, ''); empty(); g.w('p_inv', 0); g.svw('hp', 60); g.svw('hpmax', 60); g.svw('tools', t); g.svw('tool', 0); g.w('god', 1)
    g.w16('p_x', int((x+.5+off)*256)); g.run(3, ''); g.run(first, 'a'); g.run(2, 'uae'); g.run(1, 'ua')
    for k in range(200):
        g.run(1, d+'a'); fy = g.g16('p_y')/256; fx = g.g16('p_x')/256
        if fy <= top+.01 and (fx-z-.5)*sd > -.5: return True       # over it: she only has to let go of A
        if g.g('p_gnd') and k > 8: return False
    return False
bad = []; J = list(gaps()); part = next((a for a in sys.argv[1:] if '/' in a), None); only = [a for a in sys.argv[1:] if a[0] == 'c']
if part: k, m = map(int, part.split('/')); J = J[k::m]
for c, t, L, R, n in J:
    if only and 'c%d' % c not in only or not only and n > 1 and 'sameboy' in sys.argv: continue      # (that one is slow)
    for sd in (1, -1):
        best = (0, 99, '', '', 0)
        for u, v in [('', ''), ('u', '')] if n == 1 else [('u', ''), ('u', 'u'), ('', 'u'), ('', '')]:
            A = (99,) if n == 1 else range(2, 50, 4); w = {(e, f, a): cross(c, t, L, R, sd, e, f, a, u, v) for e in (.25, .75) for f in range(5, 29, 3) for a in A}
            for f in range(5, 23, 3):           # the best window: 9 frames for the first throw, 12 for the second
                for a in (99,) if n == 1 else range(2, 42, 4):
                    q = [w[e, f+i, a+k] for e in (.25, .75) for i in (0, 3, 6) for k in ((0,) if n == 1 else (0, 4, 8))]; best = max(best, (100*sum(q)//len(q), a, 'up' if u else 'ahead', 'up' if v else 'ahead', f))
            if best[0] >= 90: break
        ok = best[0] >= NEED; ok or bad.append('c%d %d %s' % (c, L, '>' if sd > 0 else '<'))
        how = ('  SELECT %d-%d frames after the jump, %s' % (best[4], best[4]+8, best[2])+('' if best[1] == 99 else '; the next %d-%d after the hop, %s' % (best[1], best[1]+11, best[3]))) if best[0] else ''
        print('%s c%-2d gap %3d-%3d, %d ring%s, to the %-5s  %3d%%%s' % ('ok  ' if ok else 'FAIL', c, L+1, R-1, n, 's' if n > 1 else ' ', 'right' if sd > 0 else 'left', best[0], how), flush=True)
K = list(walls()); K = K[k::m] if part else K
for c, t, x, y, sd, z, top in K:
    if only and 'c%d' % c not in only: continue
    w = {(o, f): climb(c, t, x, y, sd, z, top, o, f) for o in (-1, -.5, 0, .5, 1) for f in range(4, 30, 3)}; best = max((100*sum(w[o, f+i] for o in (-1, -.5, 0, .5, 1) for i in (0, 3, 6))//15, f) for f in range(4, 24, 3))
    ok = best[0] >= NEED; ok or bad.append('c%d ring %d %s' % (c, x, '>' if sd > 0 else '<')); print('%s c%-2d ring %3d,%d up to %3d,%d  %3d%%  SELECT and UP %d-%d frames after the jump' % ('ok  ' if ok else 'FAIL', c, x, y, z, top, best[0], best[1], best[1]+8), flush=True)
print('FAIL: '+', '.join(bad) if bad else 'all good'); sys.exit(bool(bad))
