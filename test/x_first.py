"""Plays the first night with the buttons, from the title screen to Wren's own bed: shoots the bushes, stomps, jumps the ditch, says NO to the Sentry.   python x_first.py [sameboy] [OUT.png]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
if 'sameboy' in sys.argv:
    import sameboy
    class G(sameboy.SB, Bot):
        def __init__(s, *k, **q): sameboy.SB.__init__(s); s.fire_t = 0; s.keys = ''; s.seen = []; s.lag = 3
else: G = Bot
bad = []; ims = []
def ok(n, v, *m): print(('ok   ' if v else 'FAIL ')+n, *m, flush=True); v or bad.append(n)
def read(lim=90):      # a page at a time, like somebody who reads
    for i in range(lim):
        if not g.g('box_on'): g.run(6, '');
        if not g.g('box_on') and g.g('p_st') == 0: return
        if i % 5 == 0 and g.g('box_on'): g.run(50, ''); ims.append(g.shot())
        g.tap('a', 8)
def foes(): return [e for e in g.ents() if 1 <= e['type'] <= 27]
def to(x, y, lim=240, how=''):
    for _ in range(lim):
        if g.g('box_on'): read()
        px, py = g.pos; k = ('l' if px > x+.62 else 'r' if px < x+.38 else '')+('u' if py > y+.9 else 'd' if py < y+.5 else '')
        if not k: return True
        g.run(3, k+how)
    return False
def fight(lim=900, stomp=False, no=False):
    for i in range(lim):
        if g.g('box_on'): read()
        f = foes()
        if not f: return True
        px, py = g.g16('p_x')/16, g.g16('p_y')/16; t = min(f, key=lambda e: math.hypot(e['x']-px, e['y']-py))
        if no and any(math.hypot(a+vx*3/16-px, b+vy*3/16-(py-6)) < 15 for a, b, vx, vy, k, _ in g.shots()): g.run(1, ''); g.run(2, 'b'); g.run(1, ''); continue
        if no and i < 260: g.run(1, ''); continue      # lets it shoot
        g.step((t['x'], t['y']-6), stomp=stomp and i % 60 < 40)
    return False
g = G(); g.new(); n0 = g.n
for i in range(400):
    if g.map == 'p0' and g.flag('t_first'): break
    g.tap('a', 8)
ok('the story begins at night', g.map == 'p0', '%d s' % ((g.n-n0)/60)); read(); g.run(30, ''); ims.append(g.shot()); hp = g.sv('hp')
to(4, 27); g.run(3, ''); g.run(4, 'u'); g.run(120, 'ub'); ok('the bushes can be shot', to(4, 22), g.pos); g.run(40, ''); ims.append(g.shot())
to(4, 20); ims.append(g.shot()); ok('two Tenders', fight(stomp=True), len(foes())); g.run(30, ''); ok('the gate opens', to(5, 15), g.pos); g.run(40, 'r'); read(); g.run(4, ''); read(); g.run(4, ''); ok('how to say NO comes before the first shot', g.flag('t_first3') and g.flag('t_first4') and foes(), g.pos)
to(4, 14); ims.append(g.shot()); g.run(20, 'ua'); g.run(26, 'u'); ok('over the ditch', g.pos[1] < 13, g.pos); read(); n1 = g.sv('nos'); ok('the Sentry', fight(no=True), '%d times NO' % (g.sv('nos')-n1)); ims.append(g.shot()); ok('somebody said no', g.sv('nos') > n1)
g.run(30, ''); ok('up to the hole in the hedge', to(4, 6), g.pos); read(); ims.append(g.shot()); ok('everybody else', fight(), len(foes()))
d = g.sv('deaths')
for i in range(500):
    if g.map == 'in1' and g.flag('t_wake') and not g.g('box_on'): break
    if g.g('box_on') and i % 9 == 0: g.run(50, ''); ims.append(g.shot())
    g.tap('a', 8)
ok('KINDLY puts Wren to bed', g.map == 'in1' and g.flag('intro') and g.sv('hp') == g.sv('hpmax'), g.map, g.pos); ok('nobody fell', g.sv('deaths') == 0, g.sv('deaths')); g.run(30, ''); ims.append(g.shot())
o = [a for a in sys.argv if a.endswith('.png')]
if o: sheet(ims, 8, o[0], 1)
print('the first night, %d seconds' % ((g.n-n0)/60) if not bad else 'FAILED %s' % bad); sys.exit(bool(bad))
