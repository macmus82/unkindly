"""Does Moth know the way? For every goal of the story: Wren stands still, in the region of the goal and in another one, and the game has to point at the right cell. Then the mark on the map
and the FILES page.   python x_way.py [sameboy] [1|2] [OUT.png]"""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
import story, places, way
from files import FILES
from build import MAPS
hw = 'sameboy' in sys.argv
if hw:
    import sameboy
    class G(sameboy.SB, Bot):
        def __init__(s, *k, **q): sameboy.SB.__init__(s); s.fire_t = 0; s.keys = ''; s.seen = []; s.lag = 3
else: G = Bot
bad = []; ims = []; R = random.Random(7)
def ok(n, v, *m): print(('ok   ' if v else 'FAIL ')+n, *m, flush=True); v or bad.append(n)
g = G(); g.begin(); g.gear(9); g.w('god', 1); goals = way.goals(places.RG); hop = way.hops(); wrong = []; cur = None; LEDGE = {n: [q[6:] for q in goals if q[1] == n-1 and q[4] < 255] for n in range(1, 10)}
def calm(n, box=None):      # a place in region n with nothing on it and nobody near
    M = MAPS['r%d' % n]; k = M.ts.kind; free = box is None; box = box or (4, 4, 59, 59); busy = [(e[0], e[1]) for e in M.ents]
    for d in (6, 5, 4, 3, 2, 1, 0):
        for _ in range(400):
            x, y = R.randint(box[0], box[2]), R.randint(box[1], box[3])
            if all(int(k[int(M.m[y+j, x+i])]) == 0 for i in ((-1, 0, 1) if d > 2 else (0,)) for j in ((-1, 0, 1) if d > 2 else (0,))) and not (free and any(q[0]-3 < x < q[2]+3 and q[1]-3 < y < q[3]+3 for q in LEDGE[n])) and all(abs(a-x) > d or abs(b-y) > d for a, b in busy): return x, y
def still(n, want, name, box=None):
    global cur
    for t in range(4):
        x, y = calm(n, box); g.goto('r%d' % n, x, y); g.talk(20) if g.g('box_on') else None
        for _ in range(60):
            g.run(4, '')
            if g.g('way_on'): break
        cx, cy = g.g('p_x', 1), g.g('p_y', 1)
        if g.g('way_on'): break
    got = (g.g('way_x'), g.g('way_y')) if g.g('way_on') else None; vx, vy = [(g.g(v)+128) % 256-128 for v in ('way_cx', 'way_cy')]; dx, dy = want[0]-cx, want[1]-cy; d = math.hypot(dx, dy)
    if got != tuple(want) or d > 1 and (vx*dx+vy*dy)/64/d < .97: wrong.append((name, 'r%d' % n, (cx, cy), got, want, (vx, vy)))
step = 4 if hw else 1; half = next((int(a) for a in sys.argv[1:] if a in '12'), 0)      # 1: the first half of the goals, 2: the second half and the menu
for i, (f, r, x, y, x2, y2, *box) in enumerate(goals):
    if i % step == 0 and half in (0, 1+(i > 19)):
        still(r+1, (x, y), story.GOALS[i][0])
        if x2 < 255: still(r+1, (x2, y2), story.GOALS[i][0]+' from the ledge', box)
        if i in (2, 12, 24): g.run(40, ''); ims.append(g.shot())
        o = (r+1+i % 7) % 9+1
        if o != r+1: s = 'NSWE'[hop[o-1][r]]; p = places.RG[o].outs[s]; still(o, p[len(p)//2-1], story.GOALS[i][0]+' from r%d' % o)
        if i in (8, 20): g.run(40, ''); ims.append(g.shot())
    g.setflag(story.GOALS[i][0])
ok('%d goals, near and far' % len(goals[::step]), not wrong, wrong[:6]); 
if half == 1: print('Moth knows the way' if not bad else 'FAILED %s' % bad); sys.exit(bool(bad))
x, y = calm(1); g.goto('r1', x, y); g.run(200, ''); ok('nothing left to do: nobody points', not g.g('way_on'))
# ---- the mark on the map
for f, *_ in story.GOALS[3:]: g.setflag(f, 0)
g.goto('r1', 24, 40); g.run(160, ''); ims.append(g.shot()); [g.svw('seen', 255, i) for i in range(72)]
g.w('page', 0); g.tap('s', 60); ims.append(g.shot()); o = [g.pb.memory[0xFE00+i*4:0xFE04+i*4] if not hw else None for i in range(4)]
if not hw: gx, gy = goals[3][2:4]; ok('the mark stands on the goal', any(a[2] == 254 and abs(a[1]-(16+gx-4)) < 2 and abs(a[0]-(48+gy-9)) < 3 for a in o), o)
g.tap('b', 60); g.goto('n1', *MAPS['n1'].start) if 0 else None
# ---- files
for i in range(4): g.svw('met', 0, i)
for i in range(12): g.svw('more', 0, i) if i == 2 else None
g.w('page', 4); g.tap('s', 60); ims.append(g.shot())
for i in range(5): g.svw('met', 255, i) if i < 4 else g.svw('more', 0x7F, 2)
g.tap('b', 60); g.tap('s', 60); g.run(20, ''); ims.append(g.shot()); names = 0
for i in range(1, len(FILES)):
    g.tap('d', 10); g.run(8, '')
    if i in (1, 3, 9, 11, 13, 17, 20, 23, 26, 27, 28, 30, 38): ims.append(g.shot())
ok('the last file is KINDLY', g.g('sel') == len(FILES)-1); g.tap('d', 10); ok('and round again', g.g('sel') == 0); g.tap('b', 60); g.run(60, ''); ims.append(g.shot())
o = [a for a in sys.argv if a.endswith('.png')]
if o: sheet(ims, 8, o[0], 1)
print('Moth knows the way' if not bad else 'FAILED %s' % bad); sys.exit(bool(bad))
