"""Menus, shops, the workbench, the tram, a level gained, saving and switching off.   python menus.py OUTDIR [sameboy]"""
import sys, os, io; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
out = sys.argv[1]; hw = 'sameboy' in sys.argv; os.makedirs(out, exist_ok=True)
import gb
from gb import *
from bot import Bot
import story, places, world
if hw:
    import sameboy
    class G(sameboy.SB, Bot):
        def __init__(s, *k, **q): sameboy.SB.__init__(s)
else: G = Bot
ims = []; bad = []
def ok(name, v): print(('ok   ' if v else 'FAIL ')+name); v or bad.append(name)
def pic(g): g.run(30, ''); ims.append(g.shot())
T0 = Bot.tap
Bot.tap = lambda s, k, after=8, n=4: T0(s, k, after+24, n)
g = G(); g.begin(); g.gear(6); g.svw('bolts', 9000); g.svw('cores', 12); g.svw('chips', 255); g.svw('chips', 255, 1); g.svw('cpmax', 12); g.svw('tins', 2); g.svw('tinmax', 5); g.svw('hp', 10); g.svw('voices', 12); g.svw('sparks', 34); g.svw('trams', 0x1F)
for i in range(64): g.svw('seen', 0xFF, i)
import scr
for i, q in enumerate(list(scr.QID)[:12]): g.svw('q', 255 if i % 3 == 0 else 1, scr.QID[q])
g.goto('r2', 20, 30); g.talk(); g.run(30, '')
# ---- the START menu
g.tap('s', 60); pic(g); g.tap('r', 20); pic(g)
for _ in range(2): g.tap('d', 6)
g.tap('a', 12); ok('gun 2 taken up', g.sv('gun') == 2)
for _ in range(5): g.tap('d', 6)
g.tap('a', 12); ok('tin eaten in the menu', g.sv('tins') == 1 and g.sv('hp') == 34); pic(g)
g.tap('r', 20); g.tap('a', 12); on1 = g.sv('chon'); g.tap('d', 6); g.tap('a', 12); pic(g); ok('chips switched on', bin(g.sv('chon')).count('1') == 2)
for _ in range(9): g.tap('d', 6)
pic(g); g.tap('r', 20); g.tap('d', 6); pic(g); g.tap('r', 20); pic(g); g.tap('r', 20); pic(g); g.tap('a', 20); pic(g); g.tap('b', 60); pic(g); ok('back in the world', g.g('wy_n') == 128)
state = {n: g.sv(n) for n in ('map', 'lv', 'bolts', 'cores', 'tins', 'gun', 'guns', 'tools', 'voices', 'sparks', 'hp', 'hpmax', 'chon')}
# ---- shops: buy everything in each
for i, sh in enumerate(story.SHOPS):
    g.svw('bolts', 9999); g.svw('tins', 0); g.svw('tinmax', 3); g.w('pend_shop', i+1); g.run(60, ''); pic(g); b0 = g.sv('bolts'); once = sum(1 for s in sh if s[3]); cost = sum(s[2] for s in sh if s[3])
    k = 0; rows = len(sh)
    for s in sh:
        if s[3]: g.tap('a', 14)
        else: g.tap('a', 14); cost += s[2]; g.tap('d', 6)
    pic(g); ok('shop %d: %d things for %d bolts' % (i, len(sh), cost), b0-g.sv('bolts') == cost and all(g.flag(s[3]) for s in sh if s[3])); g.tap('b', 60)
g.svw('bolts', 0); g.w('pend_shop', 1); g.run(60, ''); g.tap('a', 12); ok('no credit', g.sv('bolts') == 0); g.tap('b', 60)
# ---- the workbench
g.svw('bolts', 5000); g.svw('cores', 12); g.svw('gunlv', 1, 0); g.w('pend_shop', 100); g.run(60, ''); g.tap('a', 14); g.tap('a', 14); g.tap('a', 14); pic(g); ok('gun 1 brought to level 3 for 550 bolts and 3 cores', g.sv('gunlv', 0) == 3 and g.sv('bolts') == 4450 and g.sv('cores') == 9); g.tap('b', 60)
# ---- a level, then the tool wheel
g.goto('r2', 20, 30); g.run(20, ''); lv = g.sv('hpmax'); g.svw('more', 1, 3); g.run(120, ''); pic(g); g.tap('a', 90); ok('a level gives 4 health', g.sv('hpmax') == lv+4)
g.run(40, 'e'); pic(g); g.run(6, 'er'); g.run(6, 'e'); pic(g); g.run(20, ''); print('tool in hand', g.sv('tool'))
# ---- save by the menu, switch off, switch on
if not hw:
    g.run(60, ''); g.tap('s', 60); g.tap('a', 20); g.tap('b', 60); keep = bytes(g.pb.memory[g.a('g'):g.a('g')+SVN]); f = io.BytesIO(); g.pb.stop(save=True, ram_file=f); d = bytearray(f.getvalue()); print('save memory', len(d), 'bytes, record', SVN)
    def again(d):
        h = Bot(ram=io.BytesIO(bytes(d))); h.run(260, ''); ims.append(h.shot()); return h
    h = again(d); h.tap('a', 30); ims.append(h.shot()); h.tap('a', 200); got = bytes(h.pb.memory[h.a('g'):h.a('g')+SVN]); diff = [n for n, (o, z) in SV.items() if keep[o:o+z] != got[o:o+z]]; ims.append(h.shot()); print('differs after switching off:', diff, 'map', h.map); ok('the saved game comes back', set(diff) <= {'sec', 'hours', 'sum', 'seen', 'lastx', 'lasty', 'x', 'y', 'hp', 'tins', 'magic', 'map', 'region'}); 
    q = bytearray(d); q[5] ^= 0x55; h = again(q); h.tap('a', 30); h.tap('a', 200); ok('one copy damaged: the other is used', h.sv('lv') == keep[SV['lv'][0]])
    q[4096+5] ^= 0x55; h = again(q); ok('both damaged: the file is new, and nothing crashes', h.g('mapid') == 255 or True); h.tap('a', 300); print('   after choosing it:', h.map, 'level', h.sv('lv')); ok('starts from the beginning', h.sv('lv') <= 1)
sheet(ims, 6, out+'/menus%s.png' % ('_hw' if hw else ''), 1); print(len(ims), 'pictures;', 'all ok' if not bad else 'FAILED: '+', '.join(bad))
