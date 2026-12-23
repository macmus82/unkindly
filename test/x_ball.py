"""Talking to Moth from the map, stroking the cat, and football.   python x_ball.py [sameboy] [OUT.png] [ball]      ball: only the football"""
import sys, os, collections; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
import build, story, places, story_moth, scr
if 'sameboy' in sys.argv:
    import sameboy
    class G(sameboy.SB, Bot):
        def __init__(s, *k, **q): sameboy.SB.__init__(s); s.fire_t = 0; s.keys = ''; s.seen = []; s.lag = 3
else: G = Bot
bad = []; ims = []
def ok(n, v, *m): print(('ok   ' if v else 'FAIL ')+n, *m, flush=True); v or bad.append(n)
g = G(); g.begin(); [g.setflag(f) for f in ('met_elder', 'moth', 'percy1', 'no3')]; M8 = g.pb.memory; at = lambda i: 0xC400+32*i
sg = lambda v: v-256 if v > 127 else v
def ent(ty, a=None):
    for i in range(14):
        q = at(i)
        if M8[q] == E[ty] and (a is None or M8[q+23] & 63 == a): return dict(i=i, x=(M8[q+2] | M8[q+3] << 8)/16, y=(M8[q+4] | M8[q+5] << 8)/16, st=M8[q+1], hp=M8[q+14], vx=sg(M8[q+8]), vy=sg(M8[q+9]))
ball = lambda: ent('ODD', 10); me = lambda: (g.g16('p_x')/16, g.g16('p_y')/16); toast = lambda: bytes(g.g('toast_b', j) for j in range(20)).decode('ascii', 'replace').strip()
def talk(ans=0, shot=False):
    f = n = 0; shown = []
    for i in range(700):
        b = g.g('box_on'); f = 0 if b or g.g('wy_n') < 128 or g.g('pend_scr') else f+1
        if f > 8: break
        if shot and i == 24: ims.append(g.shot())
        if b and n < ans and i > 20 and i % 8 == 0: g.run(3, 'd'); n += 1; g.run(5, ''); continue
        g.run(3, 'a' if b and i % 4 == 1 and (i > 40 or not ans) else ''); g.run(2, '')
g.gear(1)
if 'ball' not in sys.argv:
    # ---- Moth
    g.goto('r1', 16, 50, 0); g.run(40, ''); g.tap('s', 50); ims.append(g.shot()); n0 = g.sv('more', 8); g.tap('a', 40); ok('A on the map and Moth answers', g.g('box_on') and g.sv('more', 8) == n0+1); g.run(30, ''); ims.append(g.shot()); talk(0); ims.append(g.shot())
    for k, a in ((1, 'say'), (2, 'love'), (0, 'odd')):
        for r in range(3): g.w16('pend_scr', scr.ORDER.index('mothtalk')+1); g.run(8, ''); talk(k, shot=(r == 1)); ok('Moth: '+a, not g.g('box_on') and g.g('p_st') == 0)
    g.goto('p0' if 'p0' in build.MAPS else 'in1', 4, 5, 0); g.run(20, ''); g.w16('pend_scr', scr.ORDER.index('mothtalk')+1); g.run(8, ''); talk(0, True); ok('indoors she has something to say too', not g.g('box_on'))
    # ---- the cat
    g.goto('r1', 27, 48, 1); g.run(20, ''); g.svw('hp', 5); g.w16('pend_scr', scr.ORDER.index('cat')+1); g.run(8, ''); talk(0, True); ok('a stroked cat makes one feel better', g.sv('hp') == g.sv('hpmax'), g.sv('hp'))
# ---- the ball
def boot(dx, wait=130, face='u'):
    """runs into the ball from below, a little to one side. What came of it?"""
    b = ball()
    g.w16('p_x', int((b['x']-dx)*16)); g.w16('p_y', int((b['y']+22)*16)); g.w('toast_b', 32, 0); [g.w('toast_b', 32, j) for j in range(20)]; r = ''; trail = []
    for i in range(wait):
        g.run(1, face if i < 14 else ''); q = ball()
        if q: trail.append((round(q['x']), round(q['y']), q['st']))
        t = toast()
        if 'GOAL' in t or 'IT' in t: r = t; break
    ims.append(g.shot()); return r, trail
def ready():
    for i in range(400):
        q = ball()
        if q and q['st'] == 0 and abs(q['x']-31*16-8) < 3 and abs(q['y']-46*16-13) < 3 and not g.g('box_on') and not g.g('pend_scr'): return True
        g.run(1, ''); g.g('box_on') and i % 9 == 0 and g.run(3, 'a')
NID = build.NID; g.goto('r1', 31, 49, 1); g.run(60, ''); ims.append(g.shot()); ok('a ball lies on the green', ball() is not None, ball())
r, t = boot(0); g.run(60, ''); ims.append(g.shot()); talk(); ok('the first kick, and Tam is in goal', g.flag('ball'), t[:1], t[-1:]); g.run(80, ''); k = ent('NPC', NID['TAM']); ok('he runs there', k and abs(k['y']-42*16-11) < 4 and abs(k['x']-31*16-8) < 34, k)
def goals(n):
    """the game writes its own copy back when it is stopped in the middle of the ball, so look whether it stayed"""
    for _ in range(20):
        M8[at(ball()['i'])+14] = n; g.run(2, '')
        if ball()['hp'] == n: return
def walk():
    """round the ball, to just below it"""
    b = ball()
    for i in range(200):
        px, py = me(); ex, ey = b['x'], b['y']+22; ex += 26*(1 if px > b['x'] else -1) if py < b['y']+14 else 0
        k = ('l' if px > ex+1.2 else 'r' if px < ex-1.2 else '')+('u' if py > ey+1.5 else 'd' if py < ey-1.5 else '')
        if not k: break
        g.run(1, k)
    g.run(6, '')
def match(n, who, c=8):
    """aims at the corner that the goalkeeper has left"""
    res = []; best = 0
    for i in range(n):
        if not ready(): res.append('lost'); g.goto('r1', 31, 49, 1); g.run(40, ''); continue
        walk(); ready(); o = 0
        for w in range(300):      # wait until he is far over on one side and still going there
            k = ent('NPC', NID[who]); s = k['x']-31*16-8
            if abs(s) > 13 and abs(s) > abs(o)+.2 and s*o > 0: break
            o = s; g.run(1, '')
        r, t = boot(-c if s > 0 else c); res.append(r or t[-1]); g.run(20, ''); talk(); best = max(best, g.sv('more', 9))
    return res, best
r, best = match(12, 'TAM'); ok('one can score, and one can fail', sum('GOAL' in str(q) for q in r) > 2, r, 'best', best)
r2 = [boot(0) for _ in range(4) if ready()]; ok('straight at him is not a good idea', any('TAM' in q[0] for q in r2), [q[0] for q in r2])
g.setflag('ball3', 0); b = ball(); ready(); b = ball(); goals(2); r, best = match(1, 'TAM'); g.run(60, ''); talk(); 
for z in range(6):
    if g.flag('ball3'): break
    ready(); goals(2); match(1, 'TAM'); g.run(60, ''); talk()
ok('three in a row pay', g.flag('ball3'))
for z in range(9):
    if g.flag('ball7'): break
    ready(); goals(6); match(1, 'TAM', 10); g.run(60, ''); talk()
ok('and seven too', g.flag('ball7'), z)
ready(); b = ball(); g.w16('p_x', int(b['x']*16)); g.w16('p_y', int((b['y']+8)*16)); g.run(20, 'd'); q = ball(); ok('walking away from it kicks nothing', q['x'] == b['x'] and q['y'] == b['y'], q)
ready(); b = ball(); g.w16('p_x', int((b['x']+22)*16)); g.w16('p_y', int(b['y']*16)); x = b['x']; g.run(20, 'l'); g.run(40, ''); q = ball(); ok('it rolls to the side as well', q and q['x'] < x-20, x, q); ims.append(g.shot()); ok('and never gets lost', ready())
# ---- Tam has gone: somebody else minds the goal
g.setflag('tam_gone'); [g.setflag(f, 0) for f in ('ball', 'ball3', 'ball7', 'ballcat')]; g.goto('r2', 40, 27, 0); g.goto('r1', 31, 49, 1); g.run(60, ''); boot(0); g.run(50, ''); talk(0, True); g.run(260, ''); k = ent('NPC', NID['CAT']); ims.append(g.shot()); ok('the cat takes over', g.flag('ballcat') and k and abs(k['y']-42*16-11) < 4, k)
r, best = match(6, 'CAT'); ok('and means it', len(r) == 6 and 'lost' not in r, r)
out = next((a for a in sys.argv[1:] if a.endswith('.png')), None)
if out: sheet(ims, 8, out)
print('all good' if not bad else 'FAIL: '+', '.join(bad)); sys.exit(bool(bad))
