"""Wren falls down: GET UP and REST, from above, in a side view, in a dungeon and against a Hand. python death.py OUT.png [sameboy]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
import build, story, places
if 'sameboy' in sys.argv:
    import sameboy
    class G(sameboy.SB, Bot):
        def __init__(s, *k, **q): sameboy.SB.__init__(s)
else: G = Bot
M = build.MAPS; ims = []; bad = 0
def door(m): return next((e[5], e[6]) for a in M.values() for e in a.exits if e[4] == m)
def check(what, ok):
    global bad; bad += not ok; print('ok ' if ok else 'BAD', what, flush=True)
def hush(g):                                    # let every talk end
    for i in range(400):
        if not g.g('box_on') and i > 6: return
        g.tap('a', 3); g.run(3, '')
def die(m, rest, via=None):
    g = G(); g.begin(); g.gear(4); g.w('god', 0)
    if via: g.goto(via, *door(via) if via != 'r1' else places.START[1:3], 1); g.run(30, ''); hush(g)
    x, y = places.START[1:3] if m == 'r1' else M[m].start if m[0] == 'b' else door(m); g.goto(m, x, y, 1); g.run(60, ''); hush(g)
    home = (g.sv('map'), g.sv('x'), g.sv('y')); d0 = g.sv('deaths'); bolts = g.sv('bolts'); g.w('p_inv', 0); g.svw('hp', 0); g.w('p_st', 6); g.w('p_t', 0)
    g.run(40, ''); ims.append(g.shot()); g.run(150, ''); ims.append(g.shot()); check(m+': the question is asked', g.g('wy_n') == 0 and g.sv('deaths') == d0+1)
    if rest: g.tap('d', 4); g.run(6, '')
    g.tap('a', 4); g.run(160 if rest else 40, ''); ims.append(g.shot())      # not longer: whoever stands about gets bumped into the next door
    if rest:
        check(m+': back at the title', g.g('p_hide') == 1); g.tap('a', 4); g.run(40, ''); ims.append(g.shot()); g.tap('a', 4); g.run(240, '')
    hush(g); p = (g.g('mapid'), int(g.pos[0]), int(g.pos[1])); ims.append(g.shot())
    check('%s: stands again at %s (left from %s) with %d of %d, bolts %d of %d' % (m, p, home, g.sv('hp'), g.sv('hpmax'), g.sv('bolts'), bolts), g.g('p_st') == 0 and g.sv('hp') > g.sv('hpmax')*3//4 and p[0] == home[0] and abs(p[1]-home[1]) < 3 and abs(p[2]-home[2]) < 3)
    s = {g.pos}
    for k in 'lrud': g.run(16, k); s.add(g.pos)
    check(m+': can walk', len(s) > 2)
    while len(ims) % 5: ims.append(ims[-1])
for a in (('r1', 0), ('c5', 0, 'r2'), ('d2', 0), ('b2', 0), ('r1', 1), ('d2', 1)): die(*a)
sheet(ims, 5, sys.argv[1], 1); print('all ok' if not bad else '%d BAD' % bad)
