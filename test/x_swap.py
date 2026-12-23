"""The thing on the string: every swap in its own town, what it looks like behind Wren, and what the string is good for in the end.   python x_swap.py [sameboy] [OUT.png]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
import build, story, places, story_swap, scr
from npcs import NPCS
if 'sameboy' in sys.argv:
    import sameboy
    class G(sameboy.SB, Bot):
        def __init__(s, *k, **q): sameboy.SB.__init__(s); s.fire_t = 0; s.keys = ''; s.seen = []; s.lag = 3
else: G = Bot
bad = []; ims = []
def ok(n, v, *m): print(('ok   ' if v else 'FAIL ')+n, *m, flush=True); v or bad.append(n)
g = G(); g.begin(); [g.setflag(f) for f in ('met_elder', 'moth', 'percy1', 'no3')]; M8 = g.pb.memory; at = lambda i: 0xC400+32*i; Q = scr.QID['SWAP']
stage = lambda: g.sv('q', Q)
def talk(n):
    """A until nobody has anything more to say"""
    f = 0
    for i in range(n):
        f = 0 if g.g('box_on') or g.g('pend_scr') or g.g('wy_n') < 100 else f+1
        if f > 6: return True
        g.run(3, 'a' if i % 2 else ''); g.run(2, '')
    return False
def spot(who):
    i = scr.ORDER.index(who)+1
    for m, M in build.MAPS.items():
        for e in M.ents:
            if m[0] == 'r' and e[2] == E['NPC'] and e[5] == i: return m, e[0], e[1]
wide = []
for k, (who, met, _) in enumerate(story_swap.S):
    m, x, y = spot(who); n = int(m[1]); g.gear(n)
    if not k: g.goto(m, x, y+2, 0); g.w16('pend_scr', scr.ORDER.index(who)+1); g.run(6, ''); talk(400); ok('not before the story allows it', stage() == 0, stage())
    if met: g.setflag(met)
    if who == 'gale': g.setflag('met_gale')
    if who == 'basc': [g.setflag('cons%d' % c) for c in range(1, 9)]
    g.goto(m, x, y+2, 0); g.run(30, ''); g.w16('pend_scr', scr.ORDER.index(who)+1); g.run(6, ''); s = []
    for i in range(700):
        if stage() == (255 if k == 8 else k+1) and not g.g('box_on'): break
        if i % 4 == 0 and g.g('box_on') and len(s) < 60 and i % 40 == 20: s.append(g.shot())
        g.run(3, 'a' if i % 2 else ''); g.run(2, '')
    talk(300); ok('%d %s, in %s' % (k+1, who, m), stage() == (255 if k == 8 else k+1), stage()); ims.append(s[-1] if s else g.shot())
    if k < 8:
        for q in 'rl':
            g.run(34, q); a = g.shot()
        g.run(20, ''); ims.append(g.shot()); g.run(4, 'd'); ims.append(a)
        g.w16('pend_scr', scr.ORDER.index(who)+1); g.run(6, ''); talk(500); ok('   and not twice', stage() == k+1, stage())
# ---- Moth on the string
def empty():
    for i in range(14):
        if 0 < M8[at(i)] < E['BOMB']: M8[at(i)] = 0; g.w('e_sx', 255, i)
def put(ty, dx, dy, slot, hp=200):
    f = next(q for q in EN.FOES if q[0] == ty); b = [0]*32; b[0] = E[ty]; x = g.g16('p_x')+dx*16; y = g.g16('p_y')+dy*16; b[2:6] = [x & 255, x >> 8, y & 255, y >> 8]; b[14] = hp; b[16] = 200; b[22] = 255; b[27] = 7; b[26] = 3; b[28] = 200; b[20] = 1; b[21] = f[6]
    for k, v in enumerate(b): M8[at(slot)+k] = v
def shot():
    g.w16('s_x', g.g16('p_x')+40*16, 0); g.w16('s_y', g.g16('p_y')-5*16, 0); g.w('s_vx', -32, 0); g.w('s_vy', 0, 0); g.w('s_k', 0, 0); g.w('s_t', 200, 0)
def no():
    """one honest NO. How far did Moth get, and whom did it reach?"""
    g.w('p_inv', 0); g.w('nerve', 0); shot(); n = g.sv('nos'); far = 0; run = []
    for i in range(60):
        if g.g16('s_x', 0)/16-g.g16('p_x')/16 < 18: break
        g.run(1, '')
    g.run(3, 'b')
    for i in range(170):
        g.run(1, ''); y = g.g('yo'); run.append(y)
        if y > 1: far = max(far, abs(g.g16('yo_x')-g.g16('p_x')/16)+abs(g.g16('yo_y')-g.g16('p_y')/16))
        if i in (8, 16, 24, 34, 46, 60): ims.append(g.shot())
    return g.sv('nos')-n, far, sum(v > 1 for v in run), run[-1]
for m, x, y in (('r1', 22, 50), ('c1', None, None)):
    if x is None: continue
    g.goto(m, x, y, 0); g.run(20, ''); empty(); g.run(20, ''); empty(); [put('TENDER', dx, dy, 8+j) for j, (dx, dy) in enumerate(((44, -8), (30, -40), (-38, -30)))]; g.run(4, ''); h = [M8[at(8+j)+14] for j in range(3)]; r = no(); a = [M8[at(8+j)+14] for j in range(3)]
    ok('a NO sends Moth to all three and home again', r[0] == 1 and all(q < p for p, q in zip(h, a)) and r[1] > 25 and not r[3], r, h, a)
empty(); g.run(10, ''); r = no(); ok('with nobody there it stays at home', r[0] == 1 and r[2] < 3, r)
g.svw('q', 3, Q); [put('TENDER', dx, dy, 8+j) for j, (dx, dy) in enumerate(((44, -8), (30, -40)))]; g.run(4, ''); r = no(); ok('before that there is only the NO', r[0] == 1 and r[2] == 0, r)
out = next((a for a in sys.argv[1:] if a.endswith('.png')), None)
if out: sheet(ims, 9, out)
print('all good' if not bad else 'FAIL: '+', '.join(bad)); sys.exit(bool(bad))
