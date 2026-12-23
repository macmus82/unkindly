"""Dot's chalk worlds, played with the buttons: talk to her, go in, run to the far bell, come out, get the hat.   python x_chalk.py [OUT.png] n ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from play import *
import chalk
bad = []; ims = []
def pic(): g.pb.tick(1, True); g.n += 1; ims.append(g.shot())
def ok(n, v, *m): print(('ok   ' if v else 'FAIL ')+n, *m, flush=True); v or bad.append(n)
want = [int(a) for a in sys.argv[1:] if a.isdigit()] or list(range(1, 10)); g = Play(); g.begin(); g.w('god', 1)
for n in want:
    g.gear(n); [g.setflag(f) for f in ('met_elder', 'moth', 'percy1', 'no3')]; c = 27+n; x, y = chalk.AT[n]; name = 'dot %d: ' % n; T = chalk.WORLDS[n-1][1]
    for j in range(n-1): g.setflag('hat%d' % (j+1))
    g.goto('r%d' % n, x, y+1, 1); g.w('god', 1); g.settle(); g.frames(20); pic(); g.plan_ans = [0]
    def talk(ans):
        """A, and then whatever it takes until she has finished"""
        g.goto('r%d' % n, x, y+1, 1) if g.map[0] != 'r' or abs(g.g16('p_y')/256-y-1.7) > .8 else None; g.hold('u'); g.frames(2); g.hold('a'); g.frames(3); g.hold(''); g.frames(6)
        for t in range(900):
            if g.g('go_map') != 255 or g.map[0] == 'c': break
            if not g.g('box_on') and g.g('wy_n') >= 128 and not g.g('p_hide') and t > 8: break
            if t in (30, 60): pic()
            g.adv(3, 'a'); g.adv(3, '')
        g.settle()
    talk(0); ok(name+'she lets Wren in', g.map == 'c%d' % c and g.flag('dot%d_met' % n), g.map)
    if g.map != 'c%d' % c: continue
    W = g.M.m.shape[1]; f0 = g.n; g.frames(30); pic(); r = None; k0 = g.sv('bolts')
    for t in range(9):
        r = g.side_go(W-5, 9, near=lambda: g.flag('chalk%d' % n)); pic() if t < 3 else None
        if g.map[0] != 'c' or g.flag('chalk%d' % n): break
        if g.g16('p_x')/256 > W-8: g.hold('a'); g.frames(24); g.hold('r'); g.frames(8); g.hold('l'); g.frames(6); g.hold('')
    ok(name+T+' can be run', g.flag('chalk%d' % n), 'in %.0f s' % ((g.n-f0)/60), 'coins %d of %d' % (g.g('coin_n'), g.g('coin_all')), g.cell); pic()
    for t in range(6):
        if g.map[0] != 'c': break
        g.hold('r'); [g.frames(1) for _ in range(40) if g.g('go_map') == 255 and g.map[0] == 'c']; g.hold(''); g.settle()
    ok(name+'the far door leads back to her', g.map == 'r%d' % n, g.map, g.cell); g.settle(); [g.flag('hat%d' % n) or (talk(0), os.environ.get('V') and print(g.state(), g.sv('lv'), g.sv('more', 3))) for _ in range(3)]; ok(name+'and she gives the hat', g.flag('hat%d' % n) and g.sv('more', 4) == n, g.sv('more', 4)); g.goto('r%d' % n, x, y+2, 0); g.frames(30); pic()
o = [a for a in sys.argv[1:] if a.endswith('.png')]
if o:
    from PIL import Image
    w = 9; im = Image.new('RGB', (w*162, -(-len(ims)//w)*146)); [im.paste(q, (i % w*162, i//w*146)) for i, q in enumerate(ims)]; im.save(o[0])
print('FAIL: '+', '.join(bad) if bad else 'all good'); sys.exit(bool(bad))
