"""Begins the story a second time from the title screen, after an ending, and looks at what came along.   python x_again.py [sameboy] [OUT.png]"""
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
g = G(); g.begin(); g.gear(9); g.goto('r2', 30, 22); g.run(20, '')
for n, v in (('chips', 0x15), ('bolts', 777), ('cores', 9), ('night', 12), ('cells', 9), ('voices', 30), ('consents', 8), ('sparks', 70), ('nos', 200), ('tinmax', 6)): g.svw(n, v)
for f in ('met_elder', 'moth', 'cons1', 'dead_BOUNTY', 'no3'): g.setflag(f)
g.svw('more', 3, 1); g.svw('medal', 2); keep = {k: g.sv(k) for k in ('lv', 'hpmax', 'heatmax', 'cpmax', 'bolts', 'guns', 'cores', 'night', 'tinmax')}; keep['chips'] = g.sv('chips')
turned = []
def to_title():      # the menu opens on the page it was left on
    g.tap('s', 40); turned or g.tap('l', 30); turned.append(1); ims.append(g.shot()); [g.tap('d', 6) for _ in range(3)]; g.tap('a', 200)
def menu(): g.tap('a', 30); im = g.shot(); ims.append(im); return im
g.svw('opt', g.sv('opt') & ~0x70); to_title(); ims.append(g.shot()); menu()
g.tap('d', 6); g.tap('d', 6); g.tap('a', 40); ims.append(g.shot()); g.tap('a', 20); g.tap('a', 150)      # no ending yet: the third line is BACK; then carry on
for _ in range(30): g.tap('a', 6) if g.g('box_on') else g.run(5, '')
ok('without an ending there is no second time', g.sv('lv') == keep['lv'] and g.sv('ngp') == 0 and g.map == 'r2', g.map)
g.svw('opt', g.sv('opt') | 0x40); to_title(); menu(); g.tap('d', 6); ims.append(g.shot()); g.tap('a', 30); ims.append(g.shot()); g.tap('a', 40); ok('it asks first', g.g('wy_n') == 104, g.g('wy_n')); [g.tap('u', 6) for _ in range(g.g('slot'))]; menu(); g.tap('d', 6); g.tap('a', 30); g.tap('d', 6); ims.append(g.shot()); g.tap('a', 200); ims.append(g.shot())
for i in range(500):
    if g.map == 'in1' and not g.g('box_on') and g.flag('intro') and i > 60: break
    if i in (6, 12): ims.append(g.shot())
    g.tap('a', 6)
now = {k: g.sv(k) for k in keep}; ok('what Wren learnt is still there', all(now[k] == keep[k] for k in keep), now)
ok('what Wren did is not', g.sv('tools') == 0 and not any(g.flag(f) for f in ('met_elder', 'moth', 'cons1', 'dead_BOUNTY', 'no3')) and not any(g.sv(k) for k in ('cells', 'voices', 'consents', 'sparks', 'nos')) and g.sv('ngp') == 1 and g.map == 'in1', g.sv('ngp'), g.map)
ok('the medals and the lift remember', g.sv('medal') == 2 and g.sv('more', 1) == 3)
g.goto('r1', 20, 25, 0); g.run(20, ''); t = [e for e in g.ents() if TY[e['type']] == 'TENDER']; ok('the machines have been thinking, too', t and min(e['hp'] for e in t) == 10+(10*6 >> 2), [e['hp'] for e in t])      # an UPDATED one has half as much again
# and it is really saved: off and on again
to_title(); g.tap('a', 30); ims.append(g.shot()); g.tap('a', 150); ok('and saved', g.sv('ngp') == 1 and g.sv('lv') == keep['lv'], g.map)
outs = [a for a in sys.argv if a.endswith('.png')]
if outs: sheet(ims, 6, outs[0], 1)
print('begun again' if not bad else 'FAILED %s' % bad); sys.exit(bool(bad))
