"""Dot's nine hats: how they look, what each of them does, and putting them on.   python x_hats.py [sameboy] [OUT.png]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
import build, story, places
if 'sameboy' in sys.argv:
    import sameboy
    class G(sameboy.SB, Bot):
        def __init__(s, *k, **q): sameboy.SB.__init__(s); s.fire_t = 0; s.keys = ''; s.seen = []; s.lag = 3
else: G = Bot
bad = []; ims = []
def ok(n, v, *m): print(('ok   ' if v else 'FAIL ')+n, *m, flush=True); v or bad.append(n)
g = G(); g.begin(); g.gear(3); [g.setflag(f) for f in ('met_elder', 'moth', 'percy1', 'no3')]
M8 = g.pb.memory; at = lambda i: 0xC400+32*i; PAPER, NIGHT, LAMP, NURSE, FROG, PARTY, TOP, WIG, BUNNY = range(9)
def wear(h): g.svw('more', 0 if h is None else h+1, 4)
def put(ty, dx, dy=0, slot=5):
    f = next(q for q in EN.FOES if q[0] == ty); b = [0]*32; b[0] = E[ty]; x = g.g16('p_x')+dx*16; y = g.g16('p_y')+dy*16; b[2:6] = [x & 255, x >> 8, y & 255, y >> 8]; b[14] = 60; b[22] = 255; b[27] = 7; b[26] = 3; b[28] = 200; b[20] = 1; b[21] = f[6]
    for k, v in enumerate(b): M8[at(slot)+k] = v
def empty():
    for i in range(14):
        if 0 < M8[at(i)] < E['BOMB']: M8[at(i)] = 0; g.w('e_sx', 255, i)
def life(v=40): g.svw('hpmax', 60); g.svw('hp', v)
# ---- the pictures: each from four sides, and then the air
g.goto('r1', 28, 47, 0)
for h in range(9):
    wear(h); g.goto('r1', 28, 47, 0) if h in (0, 5) else None; ks = 'drul'; g.run(6, ks[h % 4]); empty(); g.run(12, ks[h % 4]); ims.append(g.shot())
o = [g.g('hat_now')]; ok('every hat has a picture', o[0] == 8*3+0, o)
# ---- the menu
[g.setflag('hat%d' % (i+1), i in (1, 4)) for i in range(9)]; wear(None); g.run(4, ''); g.tap('s', 4, 30); g.w('page', 0); g.run(10, ''); g.tap('r', 3, 12); [g.tap('d', 3, 6) for _ in range(6)]; ims.append(g.shot()); seq = []
for _ in range(4): g.tap('a', 3, 30); seq.append(g.sv('more', 4)); ims.append(g.shot()) if _ == 0 else None
ok('A goes through the hats she owns, and none', seq == [2, 5, 0, 2], seq); g.tap('b', 3, 40); ok('and it is on', g.sv('more', 4) == 2); [g.setflag('hat%d' % (i+1)) for i in range(9)]
# ---- 1 paper: a stomp goes higher
def stomp(h):      # with A held
    wear(h); g.goto('c1', 40, 9, 3); g.run(4, ''); empty(); life(); put('TICK', 0); g.w16('p_y', g.g16('p_y')-32*16); g.w('p_gnd', 0); g.w('p_vy', 20); y0 = 1e9; hit = 0
    for i in range(50): g.run(1, 'a'); v = g.g('p_vy'); v -= 256*(v > 127); hit |= v < -20; y0 = min(y0, g.g16('p_y')) if hit else y0
    return (9*256+255-y0)/16
a, b = stomp(None), stomp(PAPER); ok('paper hat: a stomp throws her higher', b > a+12, a, b)
# ---- 2 nightcap: machines lose interest
def walks(h):
    wear(h); g.goto('r1', 28, 47, 0); g.run(4, ''); empty(); life(60); g.w('god', 0); g.run(70, ''); empty(); put('TENDER', 60); g.w('p_inv', 0)
    for i in range(300): g.run(1, ''); M8[at(5)] or 0
    x = (M8[at(5)+2] | M8[at(5)+3] << 8)/16-g.g16('p_x')/16; return abs(x), 60-g.sv('hp')
a, b = walks(None), walks(NIGHT); ok('nightcap: standing still, nobody comes', b[1] == 0 and (a[1] > 0 or a[0] < b[0]-10), a, b); g.run(8, 'r'); ok('moving wakes them', g.g('p_still') == 0)
# ---- 3 lamp
wear(None); dk = next((m for m, M in build.MAPS.items() if any(int(r[4]) & 0 for r in M.rooms)), None)
def light(h): wear(h); g.goto('r1', 28, 47, 0); g.w('dark', 1); g.w('lit', 0); g.run(12, ''); r = g.g('lit') > 0 and g.g('bg_lv') == 8; g.w('dark', 0); return r
ok("lamp: the dark is not dark", light(LAMP) and not light(None))
# ---- 4 nurse
def tin(h): wear(h); g.goto('r1', 28, 47, 0); life(4); g.svw('tins', 3); g.w('page', 0); g.tap('s', 4, 40); g.tap('r', 3, 30); g.tap('u', 3, 12); g.tap('a', 3, 30); r = g.sv('hp')-4; g.tap('b', 3, 50); return r
a, b = tin(None), tin(NURSE); ok('nurse: a tin heals twice as much', a > 0 and b == 2*a, a, b)
# ---- 5 Gerald
def fall(h, m):
    wear(h); g.w('god', 0)
    if m == 'side': g.goto('c1', 10, 9, 3); g.run(6, ''); life(); g.w16('p_y', 14*256); g.w('p_gnd', 0); g.w('p_vy', 40); g.run(20, '')
    else: g.goto('r2', *pit); g.run(4, ''); life(); g.w16('p_x', wet[0]*256+128); g.w16('p_y', wet[1]*256+192); g.run(60, '')
    return 40-g.sv('hp')
M = build.MAPS['r2']; K = RGk = None
from fieldmap import RG
r = RG[2]; kd = lambda x, y: int(r.f.kind[int(r.m[y, x])]); wet = next((x, y) for y in range(6, 58) for x in range(6, 58) if all(kd(x+i, y+j) == 4 for i in (-1, 0, 1) for j in (-1, 0, 1))); pit = r.at['l'][0], r.at['l'][1]+2, 0
for m in ('side', 'top'): a, b = fall(None, m), fall(FROG, m); ok('Gerald: falling into things does not hurt, '+m, a > 0 and b == 0, a, b)
# ---- 6 party
def combo(h):
    wear(h); g.goto('c1', 40, 9, 3); g.run(4, ''); empty(); life(); b0 = g.sv('bolts'); g.w('hop_n', 3); put('TICK', 0); g.w16('p_y', g.g16('p_y')-24*16); g.w('p_gnd', 0); g.w('p_vy', 20); g.run(14, ''); ims.append(g.shot()); return g.sv('bolts')-b0
a, b = combo(None), combo(PARTY); ok('party hat: double pay', b-1 == 2*(a-1) > 0, a, b)      # one bolt is for the machine itself
# ---- 7 top hat
def price(h):
    wear(h); g.goto('in1', 44, 4); g.svw('bolts', 500); g.svw('tins', 0); g.w('pend_shop', 1); g.run(50, ''); ims.append(g.shot()); g.tap('a', 3, 10); r = 500-g.sv('bolts'); g.tap('b', 3, 60); return r
a, b = price(None), price(TOP); ok('top hat: a quarter off', a > 0 and b == a-a//4, a, b)
# ---- 8 wig
def nerve(h): g.w('nerve', 0); combo(h); return g.g('nerve')
a, b = nerve(None), nerve(WIG); ok('wig: every no counts for two', b == 2*a > 0, a, b)
# ---- 9 bunny
def speed(h, m, x, y): wear(h); g.goto(m, x, y, 3); k, v = ('r', 'p_x') if m[0] == 'c' else ('d', 'p_y'); g.run(4, ''); empty(); g.run(40 if m[0] == 'c' else 6, k); a = g.g16(v); g.run(24 if m[0] == 'c' else 10, k); return g.g16(v)-a
for m, x, y in (('c1', 1, 9), ('r1', 28, 47)): a, b = speed(None, m, x, y), speed(BUNNY, m, x, y); ok('bunny ears: faster, '+m, b > a, a, b)
# ---- on the ground without her, and as she falls
wear(FROG); g.goto('r1', 28, 47, 0); g.w('p_st', E and 5); g.w('p_t', 40); g.run(3, ''); ims.append(g.shot()); g.goto('c1', 40, 9, 3); empty(); g.run(16, 'a'); g.run(16, ''); ims.append(g.shot())
o = [a for a in sys.argv[1:] if a.endswith('.png')]
if o:
    from PIL import Image
    w = 6; im = Image.new('RGB', (w*162, -(-len(ims)//w)*146)); [im.paste(q, (i % w*162, i//w*146)) for i, q in enumerate(ims)]; im.save(o[0])
print('FAIL: '+', '.join(bad) if bad else 'all good'); sys.exit(bool(bad))
