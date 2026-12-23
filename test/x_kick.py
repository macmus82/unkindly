"""The kick, the ladder of notes and what comes of it.   python x_kick.py [sameboy] [OUT.png]"""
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
M8 = g.pb.memory; at = lambda i: 0xC400+32*i; r16 = lambda a: M8[a] | M8[a+1] << 8
def s16(v): return v-65536 if v > 32767 else v
def empty():
    for i in range(14): M8[at(i)] = 0; g.w('e_sx', 255, i); g.w('s_t', 0, i)
def put(ty, dx, dy, hp=60, slot=5, stun=200, fl=None):
    f = next((q for q in EN.FOES if q[0] == ty), None); b = [0]*32; b[0] = E[ty]; x = g.g16('p_x')+dx*16; y = g.g16('p_y')+dy*16; b[2:6] = [x & 255, x >> 8, y & 255, y >> 8]; b[14] = hp; b[22] = 255; b[27] = 7; b[26] = 3; b[28] = 200; b[16] = stun; b[20] = 1; b[21] = f[6] if fl is None and f else fl or 0
    for i, v in enumerate(b): M8[at(slot)+i] = v
    g.w('e_sx', 80, slot)
life = lambda s=5: M8[at(s)+14] if M8[at(s)] else 0
kn = lambda s=5: M8[at(s)+30]
where = lambda s=5: (r16(at(s)+2)/16, r16(at(s)+4)/16)
def open_field():      # somewhere flat, seen from above
    g.goto('n8', 10, 9, 0); g.w('nw', 0); [g.w('nk', 0, i) for i in range(14)]; empty(); g.run(4, ''); empty(); g.w('p_inv', 0); g.svw('hp', 60); g.svw('hpmax', 60); g.svw('bolts', 100); g.svw('tins', 0); g.svw('tinmax', 3); g.w('nerve', 0)
# ---- walking into a stunned one sends it off; walking away from it does not
open_field(); put('TENDER', 16, 0); g.run(2, 'l'); ok('walking away kicks nobody', kn() != 88, kn()); g.run(10, 'r'); ok('walking into a stunned one kicks it', kn() == 88, kn()); x0 = where()[0]; g.run(10, ''); ok('and it goes fast', where()[0]-x0 > 25 or kn() == 88, where()[0]-x0); ims.append(g.shot())
open_field(); put('TENDER', 16, 0, stun=0); g.w('god', 1); g.run(6, 'r'); ok('one that is awake is not kicked', kn() != 88); g.w('god', 0)
for ty in ('SENTRY', 'GAZE', 'CANNON'): open_field(); put(ty, 14, 0); g.run(14, 'r'); ok(ty+' stands where it stands', kn() != 88)
# ---- bowling: three in a row
open_field(); put('TENDER', -30, 0, hp=90); [put('TENDER', dx, 0, hp=4, slot=6+i) for i, dx in enumerate((-58, -76, -94))] if False else None
open_field(); put('USHER', 14, 0, hp=90); [put('TENDER', 34+i*15, 0, hp=4, slot=6+i, stun=250) for i in range(3)]; b0 = g.sv('bolts'); k0 = g.sv('kills'); g.run(6, 'r'); [g.run(4, '') or ims.append(g.shot()) for _ in range(6)]; g.run(20, ''); ok('one kick, three down', g.sv('kills')-k0 == 3, g.sv('kills')-k0); ok('and each is worth more', g.sv('bolts')-b0 >= 2+5, g.sv('bolts')-b0)
# ---- it comes back
def rally(keys, frames=90):
    open_field(); put('USHER', 14, 0, hp=250); h0 = g.sv('hp'); g.run(6, 'r'); g.run(4, ''); n = 0; was = None
    for i in range(frames):
        d = where()[0]-g.g16('p_x')/16; vx = (M8[at(5)+8]+128) % 256-128
        if vx > 0 and was is not None and was < 0: n += 1
        was = vx; g.run(1, keys(d, vx))
        if kn() != 88: break
    return n, h0-g.sv('hp')
n, h = rally(lambda d, v: ''); ok('standing still, it knocks Wren over', h > 0, n, h)
n, h = rally(lambda d, v: 'r' if v < 0 and d < 40 else ''); ok('walking to meet it sends it back', n >= 1 and h == 0, n, h)
n, h = rally(lambda d, v: 'b' if v < 0 and 0 < d < 26 else ''); ok('so does a NO', n >= 1 and h == 0, n, h)
# ---- armour, shields, wards; closed boxes; frozen ones
open_field(); put('TENDER', 14, 0, hp=90); put('GAVEL', 40, 0, hp=90, slot=6, stun=0); g.run(6, 'r'); g.run(12, ''); ok('armour cracks', not M8[at(6)+21] & 1 and life(6) < 90, life(6))
open_field(); put('TENDER', 14, 0, hp=90); M8[at(5)+30] = 77; put('TENDER', 40, 0, hp=90, slot=6); g.run(6, 'r'); g.run(12, ''); ice = 90-life(6); open_field(); put('TENDER', 14, 0, hp=90); put('TENDER', 40, 0, hp=90, slot=6); g.run(6, 'r'); g.run(12, ''); ok('a frozen one hits harder', ice > 90-life(6) > 0, ice, 90-life(6))
open_field(); put('TICK', 14, 0, hp=30); put('TENDER', 44, 0, hp=90, slot=6); put('TENDER', 46, 9, hp=90, slot=7); g.run(6, 'r'); g.run(20, ''); ok('a TICK goes off where it lands', not M8[at(5)] and life(7) < 90, life(6), life(7))
# ---- the ladder for stomps, up to a tin
open_field(); t = []; b0 = g.sv('bolts')
for i in range(8):
    put('USHER', 0, 0, hp=250, stun=200); g.w16('p_z', 240); g.w16('p_vz', 65536-6); g.w('p_inv', 0); g.run(1, ''); g.run(6, ''); t.append(g.g('hop_n')); g.w16('p_z', 300)
ims.append(g.shot()); ok('eight stomps without landing', t == [1, 2, 3, 4, 5, 6, 7, 8] and g.sv('tins') == 1, t, g.sv('tins'), g.sv('bolts')-b0); g.w16('p_z', 1); g.w16('p_vz', 65535); empty(); g.run(6, ''); ok('landing ends it', g.g('hop_n') == 0)
# ---- down on one that already sees stars: with a direction held it goes there, without one it is only another stomp
def drop_on(keys, stun=200, ty='USHER'):
    open_field(); put(ty, 0, 0, hp=90, stun=stun); g.w16('p_z', 300); g.w16('p_vz', 65536-6); k = 0
    for i in range(18): g.run(1, keys if i < 10 else ''); k = max(k, kn()); 
    return k == 88, where()[0]-g.g16('p_x')/16, where()[1]-g.g16('p_y')/16, life(), g.g('hop_n')
r = drop_on('r'); ok('a second stomp to the right sends it right', r[0] and r[1] > 6, r); r = drop_on('u'); ok('and up', r[0] and r[2] < -6, r); r = drop_on(''); ok('no direction: only a stomp', not r[0] and r[3] < 90, r)
r = drop_on('r', stun=0); ok('the first stomp only makes it see stars', not r[0] and r[3] < 90, r)
# ---- into a hole
g.goto('r1', 22, 50, 0); g.run(30, ''); hole = None; W = [[g.kind(x, y) for x in range(64)] for y in range(64)]
for y in range(4, 60):
    for x in range(6, 58):
        if W[y][x] == 4 and all(W[y][x-i] == 0 for i in range(1, 6)): hole = (x, y); break
    if hole: break
g.goto('r1', hole[0]-4, hole[1], 3); g.run(10, ''); empty(); b0 = g.sv('bolts'); k0 = g.sv('kills'); put('TENDER', 14, 0, hp=90); g.run(6, 'r'); [g.run(5, '') or ims.append(g.shot()) for _ in range(5)]; g.run(20, ''); ok('into the water it goes, and it counts', not M8[at(5)] and g.sv('kills') == k0+1 and g.sv('bolts') >= b0+5, g.sv('kills')-k0, g.sv('bolts')-b0)
# ---- seen from the side
def side_at(m, x0=6):      # stand on the first flat bit of a conduit
    g.goto(m, x0, 5); K = lambda x, y: M8[0xC300+M8[0xD000+256*(y & 15)+x]]
    x, y = next((x, y) for x in range(x0, 60) for y in range(3, 15) if all(K(x+i, y) == 1 and K(x+i, y-1) == K(x+i, y-2) == 0 for i in range(5)))
    g.goto(m, x+1, y-1); g.run(20, '')
side_at('c1'); empty(); g.run(2, ''); empty(); g.w('p_inv', 0); put('TENDER', 14, 0, hp=90); g.run(6, 'r'); ims.append(g.shot()); a = kn(); x0 = where()[0]; g.run(8, ''); ok('from the side too', a == 88 and where()[0] != x0, g.map, a, where()[0]-x0); ims.append(g.shot())
print('kicking works' if not bad else 'FAILED %s' % bad)
outs = [a for a in sys.argv if a.endswith('.png')]
if outs: sheet(ims, 5, outs[0], 1)
sys.exit(bool(bad))
