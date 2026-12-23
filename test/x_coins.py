"""Coins, the bell, the star and the button of the side stages.   python x_coins.py [sameboy] [OUT.png]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
import build, story, places, coins
if 'sameboy' in sys.argv:
    import sameboy
    class G(sameboy.SB, Bot):
        def __init__(s, *k, **q): sameboy.SB.__init__(s); s.fire_t = 0; s.keys = ''; s.seen = []; s.lag = 3
else: G = Bot
bad = []; ims = []
def ok(n, v, *m): print(('ok   ' if v else 'FAIL ')+n, *m, flush=True); v or bad.append(n)
g = G(); g.begin(); g.gear(3); [g.setflag(f) for f in ('met_elder', 'moth', 'percy1', 'no3')]
M8 = g.pb.memory; at = lambda i: 0xC400+32*i; r16 = lambda a: M8[a] | M8[a+1] << 8
cell = lambda x, y: M8[0xD000+256*y+x]; kind = lambda x, y: M8[0xC300+cell(x, y)]
def empty():      # machines only: the bell, the button and the star stay
    for i in range(14):
        if 0 < M8[at(i)] < E['BOMB']: M8[at(i)] = 0; g.w('e_sx', 255, i)
def side_at(m, x0, y=9): g.goto(m, x0, y, 3); g.run(2, ''); empty(); g.w('p_inv', 0); g.svw('hp', 60); g.svw('hpmax', 60)
def ent(t): return next((i for i in range(14) if M8[at(i)] == E[t]), None)
C = coins.load()
# ---- the count, and picking them up by walking
side_at('c1', 1); n = len(C['1']['coins']); ok('the stage knows how many coins it has', g.g('coin_all') == n and g.g('coin_n') == 0, g.g('coin_all'), n); ims.append(g.shot())
b0 = g.sv('bolts'); g.run(80, 'r'); ims.append(g.shot()); g.run(24, 'r'); got = g.g('coin_n'); ok('walking through them picks them up', got >= 1 and g.sv('bolts') == b0+got, got, g.sv('bolts')-b0); ok('and they are gone from the map', all(cell(x, 9) != 16 for x in range(2, g.g16('p_x')//256)))
g.goto('n8', 10, 9, 0); side_at('c1', 1); ok('they are back the next time', g.g('coin_all') == n and g.g('coin_n') == 0 and cell(8, 9) == 16)
# ---- every coin of every stage is where a coin can be
for c, (rows, t, dk, ends) in build.CONDS.items():
    M = build.MAPS['c%d' % c]; want = {tuple(q) for q in C[str(c)]['coins']}; have = {(x, y) for y in range(len(rows)) for x in range(len(rows[0])) if M.m[y, x] == 16}
    if len(want-have) > 1 or have-want or any(rows[y][x] != '.' for x, y in have): ok('coins of c%d' % c, False, want ^ have)
# ---- the bell: the near one is only a toy, the far one says that Wren is through
W = len(build.CONDS[1][0][0])
def under(x, how=''): side_at('c1', x); return None
side_at('c1', 1); x = 4; g.w16('p_x', x*256+128); g.run(20, ''); i = ent('BELL'); ok('a bell hangs by the way in', i is not None); c0 = g.sv('cleared'); g.run(26, 'a'); ims.append(g.shot()); ok('it rings but means nothing', g.sv('cleared') == c0)
def far_bell(all_):
    side_at('c1', W-8); g.w('in_x', 1); g.run(12, ''); g.w('coin_n', n if all_ else 40); b = g.sv('bolts'); g.w16('p_x', (W-5)*256+128); g.run(2, ''); g.run(24, 'a'); ims.append(g.shot()); g.run(20, ''); ims.append(g.shot()); return g.sv('bolts')-b, bytes(M8[g.a('toast_b')+k] for k in range(20)).decode().strip()
b, t = far_bell(False); ok('the far bell: all clear', t.startswith('ALL CLEAR!') and str(n) in t and g.sv('cleared') & 2, b, repr(t)); ok('no star for some of them', not g.flag('star1'))
b, t = far_bell(True); ok('every coin: a gold star', g.flag('star1') and b >= 50, b, repr(t)); b, t = far_bell(True); ok('the star is given once', b < 30, b, repr(t))
# ---- the star
jx, jy = C['1']['joy']; side_at('c1', jx-3); g.w('god', 0); g.run(30, ''); i = ent('JOY'); ok('the star is there', i is not None); ims.append(g.shot())
def put(ty, dx, slot=5):
    f = next(q for q in EN.FOES if q[0] == ty); b = [0]*32; b[0] = E[ty]; x = g.g16('p_x')+dx*16; y = g.g16('p_y'); b[2:6] = [x & 255, x >> 8, y & 255, y >> 8]; b[14] = 60; b[22] = 255; b[27] = 7; b[26] = 3; b[28] = 200; b[20] = 1; b[21] = f[6]
    for k, v in enumerate(b): M8[at(slot)+k] = v
g.w16('p_x', jx*256+128); g.w16('p_y', jy*256+255); g.run(3, ''); ok('touching it: overjoyed', g.g16('joy_t') > 500, g.g16('joy_t')); ims.append(g.shot()); side_at('c1', 22); g.w16('joy_t', 500); g.w('joy_n', 0) if '_joy_n' in g.sym else None; g.run(20, ''); empty(); h = g.sv('hp'); k0 = g.sv('kills')
for q in range(3): put('GAVEL', 34+q*20, 8+q)
[g.run(8, 'r') or ims.append(g.shot()) for _ in range(5)]; g.run(20, 'r'); ok('everything Wren runs into goes flying', g.sv('kills')-k0 == 3 and g.sv('hp') == h, g.sv('kills')-k0, h-g.sv('hp'))
g.w16('joy_t', 20); g.run(24, ''); ok('and then it is over', g.g16('joy_t') == 0 and g.g('p_inv') > 0)
# ---- the button
import conds; bx, by = conds.button(2); side_at('c2', bx-3); g.run(30, ''); i = ent('PSW'); ok('the button is there', i is not None, bx, by); ims.append(g.shot()); br = [(x, y) for y, r in enumerate(build.CONDS[2][0]) for x, c in enumerate(r) if c == 'B' and abs(x-bx) < 16]; ok('bricks are bricks', all(cell(*q) == 17 for q in br) and M8[0xC300+17] == 27)
g.w16('p_x', bx*256+128); g.w16('p_y', (by-2)*256+255); g.w('p_gnd', 0); g.run(26, ''); ok('stomping on it turns them into coins', 0 < g.g16('psw_t') <= 600 and M8[0xC300+17] == 33, g.g16('psw_t')); g.run(16, ''); ims.append(g.shot())
x, y = br[0]; b0 = g.sv('bolts'); g.w16('p_x', x*256+128); g.w16('p_y', y*256+255); g.run(3, ''); ok('and they can be taken', g.sv('bolts') > b0 and cell(x, y) < 16, g.sv('bolts')-b0); ims.append(g.shot())
g.w16('psw_t', 30); g.w16('p_x', (bx-3)*256); g.w16('p_y', by*256+255); g.run(40, ''); ok('until the time is up', M8[0xC300+17] == 27 and g.g16('psw_t') == 0); ims.append(g.shot())
o = [a for a in sys.argv[1:] if a.endswith('.png')]
if o:
    from PIL import Image
    w = 5; im = Image.new('RGB', (w*162, -(-len(ims)//w)*146)); [im.paste(q, (i % w*162, i//w*146)) for i, q in enumerate(ims)]; im.save(o[0])
print('FAIL: '+', '.join(bad) if bad else 'all good'); sys.exit(bool(bad))
