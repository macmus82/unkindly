"""Fishing, played with the buttons: every place, every fish, what goes wrong, and the one nobody has ever caught.   python x_fish.py [sameboy] [OUT.png] [n ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
import build, story, places, story_fish, scr
if 'sameboy' in sys.argv:
    import sameboy
    class G(sameboy.SB, Bot):
        def __init__(s, *k, **q): sameboy.SB.__init__(s); s.fire_t = 0; s.keys = ''; s.seen = []; s.lag = 3
else: G = Bot
bad = []; ims = []
def ok(n, v, *m): print(('ok   ' if v else 'FAIL ')+n, *m, flush=True); v or bad.append(n)
g = G(); g.begin(); [g.setflag(f) for f in ('met_elder', 'moth', 'percy1', 'no3')]; M8 = g.pb.memory; AT = places.fish.AT; want = [int(a) for a in sys.argv[1:] if a.isdigit()]
mask = lambda: g.sv('more', 5) | g.sv('more', 6) << 8
def quiet():
    for i in range(14):
        if 0 < M8[0xC400+32*i] < E['BOMB']: M8[0xC400+32*i] = 0; g.w('e_sx', 255, i)
def tiles():
    """which small pictures are on the screen (tile numbers of the sprites)"""
    return {M8[0xFE02+4*i] for i in range(40) if M8[0xFE00+4*i]}
def talk():
    f = 0
    for i in range(900):
        b = g.g('box_on'); f = 0 if b or g.g('wy_n') < 128 or g.g('p_fr') else f+1
        if f > 8: return
        g.run(3, 'a' if b and i % 2 else ''); g.run(2, '')
def leave():
    for _ in range(20):
        if not g.g('fi_on'): break
        g.run(3, 'b'); g.run(12, '')
    g.run(20, '')
def play(k, how='well'):
    """one throw. how: well; early: A before anything has bitten; deaf: does nothing at all; greedy: hammers A whatever it does"""
    (x, y), d = AT[k]; g.gear(k+1); g.goto('r%d' % (k+1), x, y, 'dulr'.index('dulr'[d])); g.run(30, ''); quiet(); m0 = mask()
    g.w16('p_x', x*256+128); g.w16('p_y', y*256+176); g.run(6, ''); near = g.g('p_near'); ims.append(g.shot()); [g.w('toast_b', 32, j) for j in range(20)]; g.run(4, 'a'); g.run(4, ''); talk() if g.g('box_on') else None; st = 'wait'; seen = set(); last = ''; t0 = g.n; shots = {}; lost = 0
    BANG, SHADOW, BALL, FISH = (g.res(n) for n in ('T_BANG', 'T_SHADOW', 'T_BALLN', 'T_FLOW')); pull = 0
    for i in range(3600):
        t = tiles(); lost = lost+1 if not any(q < 8 for q in t) else lost; tb = bytes(g.g('toast_b', j) for j in range(20)).decode('ascii', 'replace').strip()
        if tb != last: seen.add(tb); last = tb
        if g.g('p_fr') == g.res('HF_HOLD'): shots.setdefault('hold', g.shot()); st = 'got'; break
        if st == 'wait':
            if 'bob' not in shots and BALL in t and i > 40: shots['bob'] = g.shot()
            if BANG in t and BALL not in t:
                shots.setdefault('bite', g.shot())
                if how != 'deaf': g.run(2, 'a'); g.run(1, ''); st = 'fight'; continue
            if how == 'early' and i == 30: g.run(2, 'a')
            if how in ('early', 'deaf') and any(w in s for s in seen for w in ('TOO SOON', 'ATE THE')) and i > 60: break
            g.run(1, '')
        else:
            if any('SNAP' in s for s in seen): st = 'snap'; break
            ph, ten = g.g('fi_ph'), g.g('fi_ten')
            if ph == 2: shots.setdefault('leap', g.shot()) if FISH in t else None
            if ph == 1: shots.setdefault('pull', g.shot())
            if how == 'greedy': g.run(1, 'a'); g.run(1, ''); continue
            if ph == 2: g.run(12, ''); g.run(2, 'b'); g.run(4, ''); shots.setdefault('no', g.shot()); g.run(20, '')
            elif ph == 1 or ten > 80: g.run(2, '')
            else: g.run(3, 'a'); g.run(3, '')
    n = g.n-t0; g.run(30, ''); ims.extend(shots.values()); g.run(60, ''); talk(); g.run(30, '')
    return near, st, n, seen, mask() & ~m0
g.res = lambda n: RES[n]
RES = {m[1]: int(m[2]) for m in re.finditer(r'#define (\w+) (\d+)\b', open(os.path.join(ROOT, 'build', 'gen', 'res.h')).read())}
for k in range(9):
    if want and k+1 not in want: continue
    for go in range(4):
        near, st, n, seen, new = play(k)
        if st == 'got': break
        print('     try again', st, seen)
    ok('%d %s' % (k+1, story_fish.NAMES[k]), near and st == 'got' and new == 1 << k and any(story_fish.NAMES[k] in s for s in seen) and g.g('p_st') == 0 and not g.g('box_on'), '%.1f s' % (n/60), 'try', go+1, seen)
if not want:
    for go in range(5):
        near, st, n, seen, new = play(0)
        if st == 'got': break
    ok('nine, and then Old Nobody', st == 'got' and new == 512, st, seen); near, st, n, seen, new = next((r for r in (play(0) for _ in range(5)) if r[1] == 'got'), (0, '', 0, set(), 0)); ok('after that the pond is only a pond', st == 'got' and not new and any('LOAF' in s for s in seen), st, seen)
    r = play(1, 'early'); ok('too soon is too soon', any('TOO SOON' in s for s in r[3]), r[3]); g.run(200, ''); leave()
    for w in range(14): play(1, 'early'); g.run(60+w*9, ''); g.run(3, 'b'); g.run(3, ''); g.run(3, 'b') if g.g('fi_on') else None; g.run(24, ''); g.g('fi_on') and bad.append('B at %d' % w); leave()
    ok('B puts the rod away at any moment', not any(b[:4] == 'B at' for b in bad), bad)
    r = play(1, 'deaf'); ok('whoever sleeps feeds it', any('ATE THE' in s for s in r[3]), r[3]); leave()
    r = [play(8, 'greedy')[1] for _ in range(5)]; ok('and only hammering snaps the line', r.count('snap') >= 2, r)
    g.run(300, ''); g.run(4, 'b'); g.run(60, ''); p = g.g16('p_y'); g.run(40, 'u'); ok('Wren can walk away', p-g.g16('p_y') > 200, p, g.g16('p_y'))
    g.goto('r1', 16, 50, 0); g.run(30, ''); g.tap('s', 40); ims.append(g.shot()); print(len(ims), 'pictures')
out = next((a for a in sys.argv[1:] if a.endswith('.png')), None)
if out: sheet(ims, 8, out)
print('all good' if not bad else 'FAIL: '+', '.join(bad)); sys.exit(bool(bad))
