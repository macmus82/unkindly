"""Saying NO, UPDATED machines, and a game begun in version 1.   python no.py [sameboy] [OUT.png]"""
import sys, os, io; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
import build, story, places
if 'sameboy' in sys.argv:
    import sameboy
    class G(sameboy.SB, Bot):
        def __init__(s, *k, **q): sameboy.SB.__init__(s)
else: G = Bot
bad = []; ims = []
def ok(name, v, *more): print(('ok   ' if v else 'FAIL ')+name, *more); v or bad.append(name)
def empty(g):
    for i in range(14): g.pb.memory[0xC400+32*i] = 0; g.w('e_sx', 255, i); g.w('s_t', 0, i)
def me(g): return g.g16('p_x')/16, g.g16('p_y')/16
def put_shot(g, i, dx, dy, vx, vy, k=0): g.w16('s_x', g.g16('p_x')+dx*16, i); g.w16('s_y', g.g16('p_y')+dy*16, i); g.w('s_vx', vx, i); g.w('s_vy', vy, i); g.w('s_k', k, i); g.w('s_t', 200, i)
def arena(g, m='r1', x=20, y=33): g.goto(m, x, y, 0); g.run(20, ''); g.svw('hp', g.sv('hpmax')); g.w('p_inv', 0); g.w('nerve', 0)
g = G(); g.begin(); g.gear(1); g.setflag('met_elder'); g.setflag('moth'); g.setflag('percy1')
# ---- Percy by the gate, played honestly: wait, tap at the last moment
arena(g, 'r1', 22, 32); hp = g.sv('hp'); got = 0; per = lambda: next((e for e in g.ents() if e['type'] == E['SENTRY']), None); ok('Percy is there', per() is not None)
for i in range(1500):
    sh = [s for s in g.shots()]; x, y = me(g)
    if sh and min(math.hypot(s[0]-x, s[1]-(y-6)) for s in sh) < 18: g.run(3, 'b'); g.run(5, ''); ims.append(g.shot()); got += 1; g.run(20, '')
    else: g.run(1, '')
    if g.sv('nos') >= 3: break
ok('three thrown back, not a scratch', g.sv('nos') >= 3 and g.sv('hp') >= hp, 'taps', got, 'health', hp, g.sv('hp')); ok('the boy has noticed', g.flag('no3'))
e = per(); ok('Percy got them back and still stands', e is not None and g.g('no_b') >= 0)
# ---- what does not count
def trial(keys, frames=60, dx=60, vx=-32):
    arena(g, 'r1', 22, 50); empty(g); g.run(30, keys(0)); empty(g); g.w('p_heat', 0); g.w('p_over', 0); n = g.sv('nos'); h = g.sv('hp'); put_shot(g, 0, dx, -5, vx, 0)
    for i in range(frames): g.run(1, keys(i+30))
    g.run(10, ''); return g.sv('nos')-n, h-g.sv('hp')
r = trial(lambda i: 'b'); ok('holding B is not a no', r[0] == 0 and r[1] > 0, r)
r = [trial(lambda i: 'b' if i % 6 < 3 else '', dx=60+7*k) for k in range(4)]; ok('neither is hammering it', all(a[0] == 0 and a[1] > 0 for a in r), r)
r = trial(lambda i: ''); ok('silence hurts', r[0] == 0 and r[1] > 0, r)
# ---- a machine walking into Wren
arena(g, 'r1', 22, 50); empty(g); g.goto('r1', 20, 25, 0); g.run(10, ''); t = [e for e in g.ents() if e['type'] == E['TENDER']]
if t:
    a = 0xC400+32*t[0]['i']; h = g.sv('hp'); n = g.sv('nos'); g.w('p_inv', 0); g.run(25, ''); g.w('nerve', 0); g.w('p_inv', 0); g.run(2, 'b')
    for q, v in ((2, g.g16('p_x')+60 & 255), (3, g.g16('p_x')+60 >> 8), (4, g.g16('p_y') & 255), (5, g.g16('p_y') >> 8)): g.pb.memory[a+q] = v
    g.run(6, ''); ok('a machine is stopped in its tracks', g.sv('nos') == n+1 and g.sv('hp') == h and g.pb.memory[a+16] > 40, 'stunned', g.pb.memory[a+16])
else: ok('a tender to try it on', False)
R1 = [('r1', x, y) for y in (12, 16, 20, 24, 28) for x in (5, 9, 20, 36, 40)]
spots = [(m, x, y) for m in ('r2', 'r3') for y in range(6, 60, 9) for x in range(6, 60, 9)]
def find(kinds, spots=spots):
    for m, x, y in spots:
        if g.kind(x, y) is None: continue
        g.goto(m, x, y, 0); g.run(12, '')
        for e in g.ents():
            if e['type'] in kinds and 20 < g.g('e_sx', e['i']) < 140 and g.g('e_sy', e['i']) < 116: g.svw('hp', 200); return e['i'], 0xC400+32*e['i'], (m, x, y)
# ---- the big one
i_, a_, _ = find([E['TENDER']], R1); [g.pb.memory.__setitem__(a_+k, v) for k, v in ((2, g.g16('p_x')+700 & 255), (3, g.g16('p_x')+700 >> 8), (4, g.g16('p_y')+320 & 255), (5, g.g16('p_y')+320 >> 8), (16, 90))]; g.gear(1); g.w('nerve', 24); g.w('p_inv', 0); [put_shot(g, i, 30+6*i, -5, -30, 0) for i in range(6)]; n = g.sv('nos'); b = {e['src']: e['hp'] for e in g.ents() if e['type'] < E['GLOVE'] and g.g('e_sx', e['i']) != 255}
g.run(8, ''); ims.append(g.shot())
for i in range(40):
    b = {e['src']: e['hp'] for e in g.ents() if e['type'] < E['GLOVE'] and 8 < g.g('e_sx', e['i']) < 150 and 8 < g.g('e_sy', e['i']) < 120}
    if any(abs(s[0]-me(g)[0]) < 18 for s in g.shots()): g.run(2, 'b'); break
    g.run(1, '')
for i in range(4): g.run(5, ''); ims.append(g.shot())
a = {e['src']: e['hp'] for e in g.ents() if e['type'] < E['GLOVE']}; ok('the big NO', g.sv('nos') > n and g.g('nerve') < 14 and not g.shots(), 'nerve', g.g('nerve'), 'shots left', len(g.shots())); ok('everybody heard it', b and all(i not in a or a[i] < b[i] for i in b), b, a)
# ---- UPDATED machines
def elite(tr, m='r2', x=30, y=22):
    arena(g, m, x, y); g.run(20, ''); es = [e for e in g.ents() if e['type'] in (E['TENDER'], E['USHER'], E['LULLER'], E['BUZZER'], E['SPITTER'], E['HOPPER']) and g.g('e_sx', e['i']) != 255]; e = es[0]; g.w('e_tr', tr, e['i']); return e['i'], 0xC400+32*e['i']
g.gear(3); K = [E[k] for k in ('TENDER', 'BUZZER', 'HOPPER', 'LULLER', 'SPITTER')]
i, a, at = find(K); g.w('god', 1); g.w('e_tr', 4, i); g.pb.memory[a+14] = 30; g.pb.memory[a+16] = 0; [(g.w16('b_x', g.pb.memory[a+2] | g.pb.memory[a+3] << 8, 0), g.w16('b_y', (g.pb.memory[a+4] | g.pb.memory[a+5] << 8)-60, 0), g.w('b_k', 1, 0), g.w('b_t', 9, 0), g.w('b_dmg', 5, 0), g.w('b_hit', 255, 0), g.run(1, '')) for _ in range(3)]
ims.append(g.shot()); ok('WARDED: shots do nothing', g.pb.memory[a+14] == 30, g.pb.memory[a+14])
def nail(a, dmg=5): g.w16('b_x', g.pb.memory[a+2] | g.pb.memory[a+3] << 8, 0); g.w16('b_y', (g.pb.memory[a+4] | g.pb.memory[a+5] << 8)-60, 0); g.w('b_vx', 0, 0); g.w('b_vy', 0, 0); g.w('b_k', 1, 0); g.w('b_dmg', dmg, 0); g.w('b_hit', 255, 0); g.w('b_t', 9, 0)
i, a, at = find([E['TENDER']], R1); g.w('e_tr', 2, i); [g.w('s_t', 0, q) for q in range(14)]; g.w16('p_x', g.g16('p_x')-768); g.pb.memory[a+14] = 1; g.pb.memory[a+16] = 0; k0 = g.sv('kills'); m = 0
for _ in range(60):
    if g.sv('kills') == k0: nail(a)
    g.run(1, ''); m = max(m, len(g.shots())); _ % 4 == 3 and len(ims) < 24 and ims.append(g.shot())
ok('LAST WORD: eight of them', m >= 8 and g.sv('kills') == k0+1, m, 'killed', g.sv('kills')-k0, at)
def way(tr):      # how long until it has come 40 pixels nearer
    i, a, at = find([E['TENDER']], R1); g.w('e_tr', tr, i); x = (g.pb.memory[a+2] | g.pb.memory[a+3] << 8)//16; y = (g.pb.memory[a+4] | g.pb.memory[a+5] << 8)//16
    px, py = me(g); q = int(px)+44
    for k, v in ((2, q*16 & 255), (3, q*16 >> 8), (4, int(py)*16 & 255), (5, int(py)*16 >> 8)): g.pb.memory[a+k] = v
    for t in range(400):
        g.run(1, ''); x = (g.pb.memory[a+2] | g.pb.memory[a+3] << 8)/16; y = (g.pb.memory[a+4] | g.pb.memory[a+5] << 8)/16
        if math.hypot(x-px, y-py) < 12: return t
    return t
s0, s1 = 0, 0
for _ in range(4): s0 += way(0); s1 += way(1)      # four of each: a machine that has just been thinking starts late
ok('SWIFT gets there sooner', s1 < s0*.85, s0, s1, 'frames')
seen = {}
for sd in range(40):
    g.w('tr_seed', 0); g.goto('r2', *[(20, 24), (34, 22), (12, 40), (44, 40)][sd % 4], 0)
    for e in g.ents():
        if e['type'] < E['GLOVE']: seen[g.g('e_tr', e['i'])] = seen.get(g.g('e_tr', e['i']), 0)+1
    if sd > 15: break
print('machines met, by trait', seen); ok('some are updated, most are not', sum(seen.values())*.3 > sum(v for k, v in seen.items() if k) or sum(seen.values()) < 8)
# ---- a game begun in version 1 goes on
if G is Bot:
    h = Bot(); h.begin(); h.gear(3); h.svw('bolts', 777); h.setflag('intro'); h.goto('r1', 30, 34, 0); h.talk(); h.run(120, ''); f = io.BytesIO(); h.pb.stop(save=True, ram_file=f); d = bytearray(f.getvalue()); n1 = SV['nos'][0]
    for o in range(0, len(d)-SVN, 1024):
        if d[o] != 0x5D: continue
        d[o] = 0x5C; c = 0x5A
        for q in d[o:o+n1]: c = ((c << 1 | c >> 7) & 255) ^ q
        d[o+n1] = c; d[o+n1+1:o+SVN] = bytes([0xA5]*(SVN-n1-1))
    h = Bot(ram=io.BytesIO(bytes(d))); h.run(260, ''); h.tap('a', 30); h.tap('a', 200); ok('a version 1 game goes on', h.sv('lv') == 10 and h.sv('bolts') == 777 and h.sv('nos') == 0 and h.sv('ngp') == 0 and h.map == 'r1', h.sv('lv'), h.sv('bolts'), h.sv('nos'), h.map)
outs = [a for a in sys.argv[1:] if a.endswith('.png')]
if outs: sheet(ims, 6, outs[0], 2)
print('ALL WELL' if not bad else 'FAILED: '+', '.join(bad)); sys.exit(bool(bad))
