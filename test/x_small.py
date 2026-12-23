"""Small rules that are easy to break and hard to see: one check for each.   python x_small.py [sameboy] [OUT.png]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
import build, story, places
if 'sameboy' in sys.argv:
    import sameboy
    class G(sameboy.SB, Bot):
        def __init__(s, *k, **q): sameboy.SB.__init__(s); s.fire_t = 0; s.keys = ''; s.seen = []; s.lag = 3
else: G = Bot
bad = []; ims = []; HN = 'BOUNTY LULL FOREMAN MERCY WARDEN JOLLY CURATOR EVEN'.split(); NK = 'HOT FAST BACK BURST BOOT RING COAT SUPPER LOUD COLD FRIEND SPITE SLOW LAST'.split()
def ok(n, v, *m): print(('ok   ' if v else 'FAIL ')+n, *m, flush=True); v or bad.append(n)
g = G(); g.begin(); g.gear(4); [g.setflag(f) for f in ('met_elder', 'moth', 'percy1', 'no3')]
M8 = g.pb.memory; at = lambda i: 0xC400+32*i; r16 = lambda a: M8[a] | M8[a+1] << 8
def w16(a, v): M8[a] = v & 255; M8[a+1] = v >> 8 & 255
def empty():
    for i in range(14): M8[at(i)] = 0; g.w('e_sx', 255, i); g.w('s_t', 0, i)
def chips(*n):
    for i in range(5): g.svw('chon', 0, i)
    for i in n: g.svw('chon', g.sv('chon', i >> 3) | 1 << (i & 7), i >> 3)
# ---- a Hand is told once, however long Wren stands in it
g.goto('b1', *build.MAPS['b1'].start, 1); g.run(30, 'u')
for _ in range(200):
    if g.g('box_on'): g.tap('a', 5)
    elif g.g16('boss_max'): break
    else: g.run(8, 'u')
b = next(e for e in g.ents() if TY[e['type']].startswith('B_')); a = at(b['i'])
for go in range(4):      # in the middle of some of its moves nothing can touch it: then once more, a little later
    g.run(60+go*37, ''); hp0 = g.g16('boss_hp'); n0 = g.sv('nos'); h0 = g.sv('hp'); g.w('p_inv', 3); g.w('no_cd', 0)      # the button counts from the next frame on
    for i in range(40):
        M8[a+16] = 0; M8[a+31] = 0; w16(a+6, 0); g.w16('p_x', r16(a+2)+32); g.w16('p_y', r16(a+4)+32); [g.w('s_t', 0, q) for q in range(14)]; g.run(1, 'b' if i < 2 else '')
    if g.sv('nos') != n0: break
    g.svw('hp', 60); g.w('p_st', 0); g.run(80, '')
d = 5+(g.sv('lv') >> 1); ok('a Hand is told once', g.sv('nos') == n0+1 and hp0-g.g16('boss_hp') in (0, d), 'said', g.sv('nos')-n0, 'harm', hp0-g.g16('boss_hp'), 'of', d); ok('and does not hurt meanwhile', g.sv('hp') == h0, h0, g.sv('hp'))
# ---- the rings of the night
def night(**k):
    g.goto('n8', 10, 9, 0); g.w('nw', 28); chips()
    for i in range(14): g.w('nk', k.get(NK[i], 0), i)
    empty(); g.w('p_inv', 0); g.svw('hp', 60); g.svw('hpmax', 90); g.w('nerve', 0); g.w('p_heat', 0); g.w('p_over', 0); g.w('p_cold', 0); g.svw('gun', 0)
def put(ty, dx, dy, hp=60, slot=5, stun=200):
    b = [0]*32; b[0] = E[ty]; x = g.g16('p_x')+dx*16; y = g.g16('p_y')+dy*16; b[2:6] = [x & 255, x >> 8, y & 255, y >> 8]; b[14] = hp; b[22] = 255; b[27] = 7; b[26] = 3; b[28] = 200; b[16] = stun
    for i, v in enumerate(b): M8[at(slot)+i] = v
    g.w('e_sx', 80, slot); g.run(1, '')
def shot(dx, vx): g.w16('s_x', g.g16('p_x')+dx*16, 0); g.w16('s_y', g.g16('p_y')-80, 0); g.w('s_vx', vx, 0); g.w('s_vy', 0, 0); g.w('s_k', 0, 0); g.w('s_t', 100, 0)
life = lambda s=5: M8[at(s)+14] if M8[at(s)] else 0
want = 4+(g.sv('lv') >> 1)
night(SPITE=1); put('TENDER', -40, 0); put('USHER', 0, -50, slot=6); shot(10, -16); g.run(6, ''); ims.append(g.shot()); g.run(40, ''); ok('SPITE: whoever is near is hurt, once', 60-life(5) == want == 60-life(6), 60-life(5), 60-life(6), 'of', want)
night(); put('TENDER', -40, 0); shot(10, -16); g.run(46, ''); ok('and nobody without it', life() == 60, life())
night(RING=1); put('TENDER', 30, 0); put('USHER', -40, 0, slot=6); shot(25, -28); g.run(6, ''); g.run(3, 'b'); g.run(6, ''); ims.append(g.shot()); g.run(40, ''); ok('LOUD NO: the far one hears it too', 60-life(6) == want and life(5) < 60-want, 60-life(5), 60-life(6))
# ---- one more go, at the bottom of a pit
def pit(**k): night(**k); g.svw('hp', 1); g.w('p_t', 24); g.w('p_st', 2); g.run(12, '')
pit(LAST=1); ok('ONE MORE GO counts in a pit', g.sv('hp') == 45 and g.g('p_st') != 6 and g.g('nk', NK.index('LAST')) == 0, g.sv('hp'), g.g('p_st')); pit(); ok('and without it a pit is a pit', g.sv('hp') == 0, g.sv('hp'))
if g.g('p_st') == 6: g.w('p_st', 0); g.svw('hp', 60)
# ---- the strongest gun there can be
night(HOT=3); g.svw('lv', 30); chips(9); g.w('nerve', 0); g.w('p_cold', 3); g.w('d_pow', 23); g.svw('gun', 3); g.svw('guns', 63); g.svw('gunlv', 3, 3); g.run(1, 'r'); g.run(3, 'rb'); s = [g.g('b_dmg', i) for i in range(8) if g.g('b_t', i)]; ok('a very strong gun is very strong', s and max(s) == 240, s)
g.gear(4); chips()
# ---- pressed while time stands still
g.goto('r1', 22, 50, 0); g.run(30, ''); empty(); g.run(30, ''); empty(); g.w('hitstop', 6); g.run(2, 'b'); g.run(2, ''); z = g.g('p_no'); g.run(4, ''); ok('a NO said in the moment after a hit counts', z == 0 and g.g('p_no') > 0, z, g.g('p_no'))
# ---- Percy can take it
g.goto('r1', 22, 32, 0); g.run(20, ''); p = next(e for e in g.ents() if e['type'] == E['SENTRY'])
for i in range(12):
    g.w16('b_x', r16(at(p['i'])+2), 0); g.w16('b_y', r16(at(p['i'])+4)-60, 0); g.w('b_vx', 0, 0); g.w('b_vy', 0, 0); g.w('b_k', 1, 0); g.w('b_dmg', 45, 0); g.w('b_hit', 255, 0); g.w('b_t', 9, 0); g.run(2, '')
ok('Percy can take it', any(e['type'] == E['SENTRY'] for e in g.ents()))
# ---- UPDATED in the air: the mark is there
g.goto('f1', 3, 6, 3); g.w('god', 1); got = None
for i in range(900):
    e = next((e for e in g.ents() if e['type'] in (E['GULL'], E['DART']) and 20 < g.g('e_sx', e['i']) < 140), None)
    if e: g.w('e_tr', 4, e['i']); g.run(3, ''); im0 = g.shot(); x, y = g.g('e_sx', e['i']), g.g('e_sy', e['i']); got = [q for q in range(40) if M8[0xFE02+4*q] == 252 and 0 < M8[0xFE00+4*q] < 160]; ims.append(im0); break
    g.run(2, '')
ok('UPDATED ones can be told in the air', bool(got), got); g.w('god', 0)
# ---- nothing of one game leaks into the next
g.goto('r2', 30, 22); g.run(30, ''); g.w('nerve', 20); lv = g.sv('lv'); hm = g.sv('hpmax'); g.w('p_st', 1); g.w('p_t', 200); g.svw('more', 1, 3)
def to_title(page): g.tap('s', 40); [g.tap('l', 30) for _ in range(page)]; ims.append(g.shot()); [g.tap('d', 6) for _ in range(3)]; g.tap('a', 200)
to_title(1)      # one pick is still to be made, and the nerve nearly full
g.tap('d', 8); g.tap('a', 200)
for i in range(400):
    if g.map == 'p0' and not g.g('box_on') and g.flag('t_first') and g.g('go_map') == 255: break
    g.tap('a', 6)
g.run(60, ''); ims.append(g.shot()); ok('another game starts with nothing half said', g.map == 'p0' and g.g('nerve') == 0 and g.sv('more', 3) == 0 and g.sv('lv') == 1 and g.sv('hpmax') == 24, g.map, g.g('nerve'), g.sv('more', 3), g.sv('lv'), g.sv('hpmax'))
to_title(0); g.tap('a', 30); g.tap('a', 200); g.run(80, ''); ims.append(g.shot()); g.tap('a', 120); ok('and what was still to be chosen is still to be chosen', g.sv('lv') == lv and g.sv('more', 3) == 0 and g.sv('hpmax') == hm+4 and g.g('nerve') == 0, g.sv('lv'), g.sv('more', 3), hm, g.sv('hpmax'))
print('small things right' if not bad else 'FAILED %s' % bad)
outs = [a for a in sys.argv if a.endswith('.png')]
if outs: sheet(ims, 6, outs[0], 1)
sys.exit(bool(bad))
