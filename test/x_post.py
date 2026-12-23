"""The letterbox by Wren's door, and what people say about hats.   python x_post.py [OUT.png]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
import build, story, places, story_post, story_hats, scr
from scr import SCR
bad = []; ims = []
def ok(n, v, *m): print(('ok   ' if v else 'FAIL ')+n, *m, flush=True); v or bad.append(n)
g = Bot(); g.begin(); g.gear(3); [g.setflag(f, 0) for f in NM['flags'] if f.startswith('ltr')]; g.w('god', 1); L = story_post.LETTERS; CONDS = list(dict.fromkeys(c for c, _ in L))
[g.setflag(c, 0) for c in CONDS]
HATN = ['paper', 'nightcap', 'lamp', 'nurse', 'frog', 'party', 'tophat', 'wig', 'bunny', 'odd']
def box(cb=None):      # walks up to it and presses A
    g.goto('r1', 17, 48, 1); g.run(10, 'u'); g.run(2, ''); g.tap('a', 4, 12); o = bool(g.g('box_on')); g.run(50, ''); return o
done = 0
def read():
    """reads everything there is. How many letters?"""
    global done; n = done
    for i in range(900):
        if not g.g('box_on') and g.g('wy_n') > 100: break
        g.tap('a', 5, 3)
    g.run(30, ''); done = sum(g.flag('ltr%d' % (i+1)) for i in range(len(L))); return done-n
said = box(); ims.append(g.shot()); n = read(); ok('an empty box says so', said and n == 0)
t0 = None; tot = 0; seen = []
for c in CONDS:
    if c in ('cons4', 'cons6', 'hat5', 'night_met', 'cons7'): continue
    g.setflag(c); k = sum(x == c for x, _ in L); g.goto('r1', 16, 49, 0); g.run(4, ''); im = g.shot(); ims.append(im) if c == 'met_elder' else None; b = (g.sv('bolts'), g.sv('tins'), g.sv('cells'), g.sv('cores')); box(); ims.append(g.shot()); n = read(); a = (g.sv('bolts'), g.sv('tins'), g.sv('cells'), g.sv('cores')); seen.append((c, k, n, tuple(y-x for x, y in zip(b, a))))
ok('every letter comes when its time has come, once', all(k == n for _, k, n, _ in seen), seen)
[g.setflag(c) for c in CONDS]; g.goto('r2', 40, 27, 0); g.goto('r1', 16, 49, 0); g.run(4, ''); ims.append(g.shot()); box(); g.run(60, ''); n = read(); ok('several at once', n == sum(c in ('cons4', 'cons6', 'hat5', 'night_met', 'cons7') for c, _ in L), n); said = box(); ok('and then it is empty', read() == 0 and said)
ok('all of them are read', all(g.flag('ltr%d' % (i+1)) for i in range(len(L)))); 
# ---- hats
ids = {n: i+1 for i, n in enumerate(scr.ORDER)}; lost = []; again = []
g.goto('r1', 16, 50, 0)
for who, hat, _ in story_hats.R+[('dot3', 'odd', '')]:
    f = 'hr_dot' if who.startswith('dot') else 'hr_%s_%s' % (who, hat); st = bytes(g.pb.memory[g.a('g'):g.a('g')+400]); g.svw('more', HATN.index(hat)+1, 4); g.w16('pend_scr', ids[who]); g.run(8, '')
    pic = who in ('elder', 'even1', 'kin1', 'gale') and hat in ('frog', 'wig', 'odd')
    for i in range(500):
        if g.flag(f): break
        g.run(2, '')
    if pic: g.run(110, ''); ims.append(g.shot())
    if not g.flag(f): lost.append((who, hat))
    free = 0
    for i in range(900):      # whatever they go on to say or to sell: it ends, and Wren can walk
        free = 0 if g.g('box_on') or g.g('wy_n') < 100 or g.g('p_st') or g.g('go_map') != 255 else free+1
        if free > (12 if 'shop' in SCR[who] else 1): break
        g.run(3, '' if free else 'b' if g.g('wy_n') == 0 else 'a'); g.run(3, '')
    else: again.append((who, hat))
    if g.map != 'r1' or g.g('p_hide'): g.w('p_hide', 0); g.goto('r1', 16, 50, 0)
    keep = {q: g.flag(q) for q in NM['flags'] if q.startswith('hr_')}
    for i, v in enumerate(st): g.pb.memory[g.a('g')+i] = v
    [g.setflag(q, v) for q, v in keep.items()]
ok('%d remarks about hats' % (len(story_hats.R)+1), not lost and not again, lost, again)
out = next((a for a in sys.argv[1:] if a.endswith('.png')), None)
if out: sheet(ims, 6, out)
print('all good' if not bad else 'FAIL: '+', '.join(bad)); sys.exit(bool(bad))
