"""Fights the great fights with exactly what the bot had on it in a whole playthrough: its level, health, gun and chips. Nothing is given, nothing is topped up.
  python realfight.py PLAYDIR 1 [2 ... 9] [again1|again2|again3]     PLAYDIR is what play.py filled from start to end.
  again: the second, third, fourth time round, with what Wren had at the very end of the first"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from play import *
ev = events(); src = sys.argv[1]; ng = max([int(a[5:]) for a in sys.argv if a.startswith('again')], default=0)
def grown(g):
    b = pickle.load(open('%s/%d.pkl' % (src, len(ev)), 'rb'))[0]
    for k in ('lv', 'hpmax', 'heatmax', 'cpmax', 'gun', 'guns', 'gunlv', 'chips', 'chon'):
        o, z = SV[k]
        for i in range({'gunlv': 6, 'chips': 5, 'chon': 5}.get(k, z)): g.pb.memory[g.a('g')+o+i] = b[o+i]
    g.svw('ngp', ng)
for n in [int(a) for a in sys.argv[2:] if a.isdigit()]:
    i = next(i for i, e in enumerate(ev) if e[0] and e[0][0] == 'b%d' % n and any(x[0] == 'flag' and x[1].startswith('dead_') for x in e[1])); won = 0
    for k in range(3):
        g = Play(); load(g, src, i//20*20); ng and grown(g); g.settle(); g.run(1+17*k, ''); g.svw('hp', g.sv('hpmax')); g.w('god', 0); g.goto('b%d' % n, *MAPS['b%d' % n].start, 1); g.run(30, 'u')
        for _ in range(200):
            if g.g('box_on'): g.adv(2, 'a'); g.adv(3, '')
            elif g.g16('boss_max'): break
            else: g.run(8, 'u')
        f0 = g.n; d0 = g.sv('deaths'); low = hp0 = g.sv('hp'); bm = g.g16('boss_max'); left = bm; name = TY[MAPS['b%d' % n].ents[ev[i][0][2]][2]][2:]
        while g.n-f0 < 240*60 and g.g('p_st') != 6 and not g.done(ev[i][1]):
            es = g.ents(); b = next((e for e in es if TY[e['type']] == 'B_'+name), None)
            if g.g('box_on'): g.settle(); continue
            if b is None: g.adv(4, ''); continue
            left = g.g16('boss_hp'); low = min(low, g.sv('hp')); g.fight_step(name, es, b)
        ok = g.done(ev[i][1]); won += ok
        print('  %-8s level %2d gun %d: %s in %3d s, health %d of %d at the lowest, its own %d of %d left' % (name, g.sv('lv'), g.sv('gun'), 'WON ' if ok else 'LOST', (g.n-f0)/60, low if ok else 0, hp0, 0 if ok else left, bm), flush=True)
    print('b%d: %d of 3' % (n, won), flush=True)
