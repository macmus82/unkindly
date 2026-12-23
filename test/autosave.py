"""Switch off without saving; start again on a used file; the clock. python autosave.py OUT.png [sameboy]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
import build, story, places
if 'sameboy' in sys.argv:
    import sameboy
    class G(sameboy.SB, Bot):
        def __init__(s, *k, **q): sameboy.SB.__init__(s)
else: G = Bot
bad = 0; ims = []
def check(what, ok):
    global bad; bad += not ok; print('ok ' if ok else 'BAD', what, flush=True)
def hush(g):
    for i in range(400):
        if not g.g('box_on') and i > 6: return
        g.tap('a', 3); g.run(3, '')
def off(g):                                     # pull the power: back to the title with nothing but the battery
    g.w('p_t', 0); g.w('quit', 1); g.run(200, '')
g = G(); g.begin(); g.gear(4); g.w('god', 1); m0, t0 = g.sv('hours'), g.sv('sec')
g.run(60*61, ''); check('the clock: a minute is a minute (%d:%02d -> %d:%02d)' % (m0, t0, g.sv('hours'), g.sv('sec')), g.sv('hours') == m0+1)
g.svw('bolts', 77); g.goto('d2', *next((e[5], e[6]) for a in build.MAPS.values() for e in a.exits if e[4] == 'd2'), 1); hush(g); g.run(60*62, ''); g.svw('bolts', 5)      # five bolts were never saved
off(g); ims.append(g.shot()); g.tap('a', 4); g.run(30, ''); ims.append(g.shot()); g.tap('a', 4); g.run(240, ''); hush(g); ims.append(g.shot())
check('carry on: %s with %d bolts' % (g.map, g.sv('bolts')), g.map == 'd2' and g.sv('bolts') == 77 and g.sv('lv') == 13)
off(g); g.tap('a', 4); g.run(20, ''); g.tap('d', 4); g.run(6, ''); g.tap('a', 4); g.run(20, ''); ims.append(g.shot()); g.tap('a', 4); g.run(20, ''); ims.append(g.shot())
check('start again, NO: still at the title', g.g('p_hide') == 1); g.tap('a', 4); g.run(20, ''); g.tap('a', 4); g.run(240, ''); hush(g); check('and the file is still there', g.sv('lv') == 13 and g.map == 'd2')
off(g); g.tap('a', 4); g.run(20, ''); g.tap('d', 4); g.run(6, ''); g.tap('a', 4); g.run(20, ''); g.tap('d', 4); g.run(6, ''); g.tap('a', 4); g.run(300, ''); ims.append(g.shot())
check('start again, YES: a new game', g.sv('lv') == 1 and g.sv('bolts') == 0)
sheet(ims, 3, sys.argv[1], 1); print('all ok' if not bad else '%d BAD' % bad)
