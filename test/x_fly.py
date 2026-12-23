"""Flies the mail runs like a careful player: after the letters, away from everything else, a NO when it is too late for that.   python x_fly.py [1 2 3 4] [god] [sameboy] [OUT.png]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
import story, places, sky, ents as EN
hw = 'sameboy' in sys.argv; god = 'god' in sys.argv; runs = [int(a) for a in sys.argv[1:] if a.isdigit()] or [1, 2, 3, 4]; outs = [a for a in sys.argv if a.endswith('.png')]
if hw:
    import sameboy
    class G(sameboy.SB, Bot):
        def __init__(s, *k, **q): sameboy.SB.__init__(s)
else: G = Bot
bad = []; ims = []
MV = {'r': (22, 0), 'rd': (16, 16), 'd': (0, 22), 'ld': (-16, 16), 'l': (-22, 0), 'lu': (-16, -16), 'u': (0, -22), 'ru': (16, -16), '': (0, 0)}
FO = {E[k] for k in ('GULL', 'DART', 'MINE', 'SENTRY')}
def fly(k):
    g = G(); g.begin(); g.gear(k+4); g.setflag('met_elder'); g.w('god', int(god)); g.svw('map', NM['maps'].index('r%d' % (k+4))); g.svw('x', 20); g.svw('y', 20); core0 = g.sv('cores'); rows = sky.ROWS[k-1]; g.goto('f%d' % k, 3, 6, 3); f0 = g.n; keys = ''; hits = 0; hp = g.sv('hp'); last = (0, 0); seen = {}; nos = g.sv('nos'); boss = n = 0; hmax = hp; slow = [0, 0]; t0 = g.g('tick'); sp = 2 if k == 4 else 1; tins = 3
    def rock(x, y):
        cx, cy = int(x)//16, int(y)//16; return cy < 0 or cy >= 12 or (cx < 256 and rows[cy][cx] == '#')
    while g.n-f0 < 60*170 and g.map == 'f%d' % k and g.g('p_st') != 6:
        if g.g('box_on'): g.tap('a', 5); continue
        px, py = g.g16('p_x')/16, g.g16('p_y')/16-7; cam = g.g16('camx'); es = [e for e in g.ents() if g.g('e_sx', e['i']) != 255]; sh = g.shots(); h = g.sv('hp')
        if h < hp: hits += 1
        hp = h
        if h < g.sv('hpmax')*.35 and tins: tins -= 1; hp = min(g.sv('hpmax'), h+24); g.svw('hp', hp)      # eats a tin, as anybody would
        b = g.g16('boss_max'); sc = 0 if cam >= 4096-162 else (1.5 if k == 4 else 1)
        thr = []
        for e in es:
            if e['type'] in FO or (e['type'] == E['B_DAEMON'] and b):
                q = seen.get(e['i']); v = ((e['x']-q[0])/4, (e['y']-q[1])/4) if q and q[2] == e['src'] else (0, 0); v = tuple(max(-5, min(5, a)) for a in v); thr.append((e['x'], e['y']-6, v[0], v[1], 15 if e['type'] in FO else 32)); seen[e['i']] = (e['x'], e['y'], e['src'])
        for s in sh: thr.append((s[0], s[1], s[2]/16, s[3]/16, 11))
        let = [(e['x'], e['y']-6) for e in es if e['type'] == E['LETTER'] and e['x'] > cam+14]; near = min((math.hypot(a+vx*3-px, c+vy*3-py)-r for a, c, vx, vy, r in thr), default=99)
        best = None
        for m, (vx, vy) in MV.items():
            c = 0
            for t in (4, 8, 14, 22, 32):
                x = min(cam+sc*t+146, max(cam+sc*t+14, px+vx*t/16+sc*t)); y = py+vy*min(t, 16)/16
                for a, d, ex, ey, r in thr:
                    q = math.hypot(a+ex*t-x, d+ey*t-y)
                    if q < r+5: c += (r+5-q)*(40-t)*.25
                if rock(x+6, y-6) or rock(x+6, y+6): c += 60/(t/4)
                if y < 14 or y > 184: c += 20
            x, y = min(cam+146, px+vx*12/16+sc*12), py+vy*12/16
            if b: bo = next((e for e in es if e['type'] == E['B_DAEMON']), None); c += abs(cam+36-x)*.15+(abs(bo['y']-y)*.25 if bo else 0)
            else:
                if let: a, d = min(let, key=lambda q: math.hypot(q[0]-px, (q[1]-py)*1.6)); c += math.hypot(a-x, (d-y)*1.6)*.22
                c += abs(cam+58-x)*.06; col = [r[min(255, int(cam+90)//16)] for r in rows]; fr = [i for i in range(12) if col[i] == '.']; c += abs(sum(fr)/len(fr)*16+8-y)*.05
            if m != keys: c += .6
            if best is None or c < best[0]: best = (c, m)
        keys = best[1]
        if near < 3 and g.g('p_inv') < 2 and not g.g('no_cd'): g.run(1, keys); g.run(3, keys+'b')
        else: g.run(4, keys+('b' if not g.g('p_over') and (g.n//4) % 12 else ''))
        t1 = g.g('tick'); slow[0] += (t1-t0) & 255; slow[1] += g.n-last[1] if last[1] else 4; t0 = t1; last = (0, g.n)
        if b: boss = boss or g.n
        if outs and (g.n-f0) % 420 < 4 and len(ims) < 48: ims.append(g.shot())
        n = g.g('fl_n')
    dead = g.g('p_st') == 6
    for _ in range(80):
        if g.map[0] == 'r' and not g.g('box_on'): break
        g.tap('a', 8)
        if outs and _ % 6 == 0: ims.append(g.shot())
    g.run(60, ''); print('   medals', [g.sv('medal', q) for q in range(4)], 'chips', [hex(g.sv('chips', q)) for q in range(5)], 'bolts', g.sv('bolts')); med = g.sv('medal', k-1); M = sky.MAPS['f%d' % k]; need = sky.NEED[k-1]
    print('f%d %-18s %s  %3.0f s (its guardian %2.0f s)  letters %d of %d (silver %d, gold %d)  medal %d  hit %d times, health %d of %d  NOs %d  speed %.0f%%  back in %s, cores +%d' % (k, sky.RUNS[k-1][1], 'DEAD' if dead else 'home', (g.n-f0)/60, (g.n-boss)/60 if boss else 0, n, M.letters, *need, med, hits, h, hmax, g.sv('nos')-nos, 100*slow[0]/slow[1], g.map, g.sv('cores')-core0), flush=True)
    if dead or med < 1 or g.map != 'r%d' % (k+4): bad.append(k)
for k in runs: fly(k)
if outs: sheet(ims, 8, outs[0], 1)
print('all delivered' if not bad else 'FAILED %s' % bad); sys.exit(bool(bad))
