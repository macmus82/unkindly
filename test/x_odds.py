"""The Odds: finds them the way a player does, with the buttons: chasing, shooting balloons, racing, looking away, saying no in time.   python x_odds.py [sameboy] [OUT.png] [n...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
import build, story, places, heapq
from places import odds
import story_odd
if 'sameboy' in sys.argv:
    import sameboy
    class G(sameboy.SB, Bot):
        def __init__(s, *k, **q): sameboy.SB.__init__(s); s.fire_t = 0; s.keys = ''; s.seen = []; s.lag = 3
else: G = Bot
N = 0; bad = []; ims = []; nums = [int(a)-1 for a in sys.argv[1:] if a.isdigit()]; ONLY = bool(nums); nums = nums or [0, 1, 2, 3, 4, 6, 8]
def ok(n, v, *m): print(('ok   ' if v else 'FAIL ')+n, *m, flush=True); v or bad.append(n)
g = G(); g.begin(); g.gear(3); [g.setflag(f) for f in ('met_elder', 'moth', 'percy1', 'no3', 'oddask')]; g.w('god', 1)
M8 = g.pb.memory; at = lambda i: 0xC400+32*i; r16 = lambda a: M8[a] | M8[a+1] << 8; T = E['ODD']
def me(): return g.g16('p_x')/16, g.g16('p_y')/16
def odd():
    for i in range(14):
        if M8[at(i)] == T and M8[at(i)+24] == N: a = at(i); return dict(i=i, st=M8[a+1], x=r16(a+2)/16, y=r16(a+4)/16, z=r16(a+6), t=M8[a+12], t2=M8[a+13], kn=M8[a+30], a=a)
def quiet():      # nobody else gets in the way of the test
    for i in range(14):
        if 0 < M8[at(i)] < E['BOMB']: M8[at(i)] = 0; g.w('e_sx', 255, i)
W = {}
def path(a, b):      # over the ground, cell by cell
    if a == b: return [b]
    D = {a: 0}; P = {}; Q = [(0, a)]
    while Q:
        d, c = heapq.heappop(Q)
        if c == b: break
        for u, v in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            e = c[0]+u, c[1]+v
            if e in D or not (0 < e[0] < 63 and 0 < e[1] < 63) or g.kind(*e) != 0 or e in BOD: continue
            D[e] = d+1; P[e] = c; heapq.heappush(Q, (D[e]+abs(e[0]-b[0])+abs(e[1]-b[1]) if 0 else D[e], e))
    if b not in P: return None
    r = [b]
    while r[-1] != a: r.append(P[r[-1]])
    return r[::-1]
def keys(tx, ty, near=2):
    x, y = me(); return ('r' if tx > x+near else 'l' if tx < x-near else '')+('d' if ty > y+near else 'u' if ty < y-near else '')
def walk(tx, ty, n=600, r=3, stop=lambda: False, extra=''):
    """to a point on the map, in pixels"""
    for i in range(n):
        if stop() or g.g('box_on'): return True
        x, y = me()
        if abs(tx-x) <= r and abs(ty-y) <= r: return True
        p = path((int(x)//16, int(y)//16), (int(tx)//16, int(ty)//16)); a, b = (tx, ty) if not p or len(p) < 3 else (p[1][0]*16+8, p[1][1]*16+10)
        k = keys(a, b, 1 if p and len(p) < 3 else 2); g.run(1, k+extra)
    return False
def bush():
    for i in range(1500):
        o = odd()
        if not o or o['st'] == 200: return
        walk(o['x'], o['y'], 2, 1); quiet()
def trail():
    for i in range(12):
        o = odd()
        if not o or o['st'] == 200: return
        walk(o['x'], o['y'], 400, 5, lambda: (odd() or {'st': 200})['st'] != o['st']); g.run(12, ''); quiet()
def balloons():
    for i in range(40):      # stand below, and shoot up
        o = odd()
        if not o or o['st'] >= 2: break
        walk(o['x']+(12 if i & 1 else -12), o['y']+12, 300, 4); g.run(3, 'u'); quiet()
        for _ in range(6): g.run(3, 'b'); g.run(3, '')
    for i in range(80):
        o = odd()
        if not o or o['st'] == 200: return
        g.run(2, '')
def race():
    o = odd(); walk(o['x'], o['y'], 300, 18, lambda: (odd() or o)['st'] == 1)
    for i in range(140):
        if (odd() or {'st': 9})['st'] != 1: break
        g.run(1, '')
    w = odds.WAY[N][-1]; walk(w[0]*16+8, w[1]*16+13, 900, 5, lambda: (odd() or {'st': 200})['st'] in (3, 200))
def shy():
    o = odd(); d = [q for q in 'lrud' if all(g.kind(int(o['x'])//16+u*i, int(o['y'])//16+v*i) == 0 for i in (1, 2, 3) for u, v in [dict(l=(-1, 0), r=(1, 0), u=(0, -1), d=(0, 1))[q]])]
    k = d[0]; u, v = dict(l=(-1, 0), r=(1, 0), u=(0, -1), d=(0, 1))[k]; g.w16('p_x', int((o['x']+u*42)*16)); g.w16('p_y', int((o['y']+v*42)*16)); g.run(5, dict(l='r', r='l', u='d', d='u')[k]); g.run(4, '')
    f = odd(); [(g.run(2, ''), quiet()) for _ in range(20)]; ok('  it stands still while she looks', odd()['st'] == 1 and odd()['x'] == f['x']); ims.append(g.shot()); g.run(4, k); g.run(20, ''); ims.append(g.shot())
    for i in range(300):
        o = odd()
        if not o or o['st'] == 200: return
        g.run(1, '')
def ask():
    o = odd(); walk(o['x'], o['y']+22, 300, 6); g.run(4, 'u'); g.run(2, '')
    for i in range(1200):
        o = odd()
        if not o or o['st'] == 200: return
        if o['t'] == 9: g.run(3, 'b'); g.run(3, '')
        else: g.run(1, '')
def peek(): o = odd(); walk(o['x'], o['y'], 500, 3, lambda: (odd() or {'st': 200})['st'] == 200)
PLAY = dict(BUSH=bush, TRAIL=trail, BALLOONS=balloons, RACE=race, SHY=shy, ASK=ask, PEEK=peek)
def near(n, far=6):      # some way off, on ground that leads there
    M = build.MAPS['r%d' % (n//4+1)]; ax, ay = odds.AT[n]; r = places.RG[n//4+1]; ok_ = lambda x, y: int(r.f.kind[int(r.m[y, x])]) == 0; D = {(ax, ay): 0}; Q = [(ax, ay)]
    for c in Q:
        if D[c] == far: return c
        for u, v in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            e = c[0]+u, c[1]+v
            if e not in D and ok_(*e) and not any((q[0], q[1]) == e for q in M.ents): D[e] = D[c]+1; Q.append(e)
    return Q[-1]
SOL = {E[k] for k in ('NPC', 'SIGN', 'TRAM', 'REST', 'CHEST', 'SWITCH', 'LAMP')}; box = []
for N in nums:
    what = story_odd.ODDS[N][0]; m = 'r%d' % (N//4+1); BOD = {(e[0], e[1]) for e in build.MAPS[m].ents if e[2] in SOL}; c = near(N, 9 if what == 'SHY' else 6); g.goto(m, *c, 0); g.run(40, ''); quiet(); o = odd()
    if not o: ok('%d %s is there' % (N+1, what), False, c, odds.AT[N]); continue
    ims.append(g.shot()); f0 = g.n
    try: PLAY[what]()
    except TypeError as e: print('  lost sight of it', e)
    o = odd(); won = not o or o['st'] == 200; ims.append(g.shot()); fr = g.n-f0
    for i in range(160):
        if g.g('box_on'): break
        g.run(1, '')
    g.run(90, ''); ims.append(g.shot()); told = g.g('box_on'); g.talk(); g.run(30, ''); ims.append(g.shot()); ok('%d %s in %s' % (N+1, what, m), won and told and g.flag('odd%d' % (N+1)) and not g.g('box_on'), '%d frames' % fr, me(), o)
if not ONLY:
    # ---- the race can be lost, and run again
    N = 6; g.setflag('odd7', 0); BOD = set(); g.goto('r2', *near(6), 0); g.run(40, ''); quiet(); o = odd(); walk(o['x'], o['y'], 300, 18, lambda: odd()['st'] == 1); s = []
    for i in range(420):
        g.run(2, ''); q = odd(); quiet()
        if q and (not s or s[-1] != q['st']): s.append(q['st'])
    ok('standing still loses the race, and it comes back for another', s[:4] == [1, 2, 3, 0], s); ims.append(g.shot())
    # ---- at home: nobody, one, some, all
    for i in range(36): g.setflag('odd%d' % (i+1), 0)
    [g.setflag('odd_g%d' % i, 0) for i in (1, 2, 3, 4)]; have = []
    for n in (0, 1, 4, 9, 16, 25, 36):
        for i in range(n): g.setflag('odd%d' % (i+1))
        g.goto('in1', 44, 4, 0); g.run(20, ''); ims.append(g.shot()); walk(46*16+8, 5*16+4, 300, 4) if 0 else None
        a = (g.sv('tinmax'), g.sv('cells'), g.sv('cores'), g.sv('bolts'), g.sv('more', 4)); g.w16('p_x', 45*256+60); g.w16('p_y', 6*256+208); g.run(4, 'r'); g.run(3, ''); g.tap('a', 4, 10); said = g.g('box_on'); g.run(60, ''); ims.append(g.shot()); g.talk(120); g.run(20, '')
        b = (g.sv('tinmax'), g.sv('cells'), g.sv('cores'), g.sv('bolts'), g.sv('more', 4)); have.append((n, bool(said), tuple(y-x for x, y in zip(a, b))))
    want = [(0, False, (0, 0, 0, 0, 0)), (1, True, (0, 0, 0, 0, 0)), (4, True, (1, 0, 0, 0, 0)), (9, True, (0, 1, 0, 0, 0)), (16, True, (0, 0, 3, 200, 0)), (25, True, (0, 3, 0, 0, 0)), (36, True, (0, 0, 0, 0, 10))]
    ok('at home they give what they promised', have == want, have); g.goto('r1', 28, 47, 0); g.run(20, ''); quiet(); g.run(10, 'd'); ims.append(g.shot()); ok('the tenth hat is all nine', g.g16('hat_m') == 0x1FF, hex(g.g16('hat_m')))
if not ONLY:
    # ---- the map counts them; Moth hums when one is near, if she has been taught to
    g.goto('r1', *near(1), 0); [g.setflag('odd%d' % (i+1), i > 1) for i in range(36)]; g.setflag('star1'); g.run(20, ''); quiet(); g.tap('s', 4, 40); g.w('page', 0); g.run(10, ''); ims.append(g.shot()); g.tap('b', 4, 60)
    from ents import CHIPS
    k = [c[0] for c in CHIPS].index('SCOUT'); w = []
    if 'sameboy' not in sys.argv:
        cnt = [0]; g.pb.hook_register(0, g.a('fx'), lambda _: cnt.__setitem__(0, cnt[0]+(g.pb.register_file.A == 3)), None)
        for on in (0, 1):
            g.svw('chon', (1 << (k & 7)) if on else 0, k >> 3); g.goto('r1', *near(1), 0); cnt[0] = 0
            for i in range(520):
                c0 = cnt[0]; quiet() if i % 4 == 0 else None; g.run(1, '')
                if on and cnt[0] == c0+3: ims.append(g.shot())
            w.append(cnt[0])
        ok('Moth hums near a hidden one, with the chip', w[1] >= w[0]+9, w)
out = next((a for a in sys.argv[1:] if a.endswith('.png')), None)
if out: sheet(ims, 6, out)
print('all good' if not bad else 'FAIL: '+', '.join(bad)); sys.exit(bool(bad))
