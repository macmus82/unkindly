"""Turns the letter plans of regions.py into maps: cells, doors, gates and where everything stands."""
import random, sys
import numpy as np
from tiles import Field, K, ST, skypic
import regions, faces
FBASE = 16
def v1():
    o = {}; k = None
    for l in open(__file__.rsplit('/', 1)[0]+'/v1.txt') if '/' in __file__ else open('v1.txt'):
        l = l.strip()
        if l in ('flags', 'maps', 'quests'): k = o[l] = []
        elif l and l[0] != '#': k.extend(l.split())
    return o
V1 = v1(); FL = {n: FBASE+i for i, n in enumerate(V1['flags'])}
for _n, _k in (('star', 36), ('chalk', 9), ('hat', 10), ('odd', 36), ('ltr', 40)):      # these are counted through by the engine
    for _i in range(1, _k+1): FL.setdefault('%s%d' % (_n, _i), FBASE+len(FL))
def flag(name):
    """every permanent fact in the game gets a number"""
    if name not in FL: FL[name] = FBASE+len(FL)
    assert FL[name] < 1984; return FL[name]
SPECIAL = set('WXYZgkQENULCGHMTPOISVDF')
HAND = {1: 'BOUNTY', 2: 'LULL', 3: 'NINETY', 4: 'MERCY', 5: 'BAROM', 6: 'JOLLY', 7: 'CURATOR', 8: 'EVEN', 9: 'KIND'}
class Region:
    def __init__(s, n):
        s.n = n; g = regions.grid(n); s.f = f = Field(n); s.W = s.H = 64; R = random.Random(n*101)
        s.at = {}; s.caves = []; s.houses = []; s.gates = {}; s.posts = []; s.door = None; s.patches = []; s.warps = []; s.solid_free = None; s.lm = None
        C = [[g[y >> 1][x >> 1] for x in range(64)] for y in range(64)]
        T = [['.']*64 for _ in range(64)]; s.obj = obj = [[None]*64 for _ in range(64)]; near = np.zeros((64, 64), bool)
        def base(x, y):      # what lies under a letter
            c = [g[yy][xx] for xx, yy in ((x-1, y), (x+1, y), (x, y+1), (x, y-1)) if 0 <= xx < 32 and 0 <= yy < 32]
            if c.count(':') >= 2: return ':'
            return '.'
        for y in range(32):
            for x in range(32):
                c = g[y][x]; t = c if c in '#~_:=' else '.'
                if c not in '#~_:=.,"': t = base(x, y) if c not in 'TMHGCXPOSDI' else '.'
                if c in 'CX': t = '#' if c == 'C' else '.'
                if c == '=': t = '='
                for j in (0, 1):
                    for i in (0, 1): T[y*2+j][x*2+i] = t
                if c not in '#~_:=.,"': near[max(0, y*2-2):y*2+4, max(0, x*2-2):x*2+4] = True
        # soften the corners
        ch = []
        for y in range(1, 63):
            for x in range(1, 63):
                if near[y][x] or T[y][x] not in '.': continue
                u, d, l, r = T[y-1][x], T[y+1][x], T[y][x-1], T[y][x+1]
                for a in ('#', '~'):
                    if (u == a) + (d == a) == 1 and (l == a) + (r == a) == 1 and R.random() < .75: ch.append((x, y, a)); break
                else:
                    if (u, d, l, r).count('#') == 1:
                        w = [T[yy][xx] for yy in range(max(0, y-2), min(64, y+3)) for xx in range(max(0, x-2), min(64, x+3))]
                        if w.count('.') >= 14 and ':' not in w and '~' not in w and R.random() < .3: ch.append((x, y, '#'))
        for x, y, a in ch: T[y][x] = a
        s.T = T; same = lambda y, x, c: 0 <= y < 64 and 0 <= x < 64 and T[y][x] in c or not (0 <= y < 64 and 0 <= x < 64)
        nb = lambda x, y, c: [[same(y+j, x+i, c) for i in (-1, 0, 1)] for j in (-1, 0, 1)]
        s.m = m = np.zeros((64, 64), int)
        for y in range(64):
            for x in range(64):
                c = T[y][x]; rich = C[y][x] == ','
                if c == '.': m[y, x] = f.floor((1 if R.random() < .5 else 0) if not rich else R.choice((1, 2, 2, 3)))
                elif c == '#': m[y, x] = f.land(nb(x, y, '#'), '#', x, y)
                elif c == '~': m[y, x] = f.land(nb(x, y, '~='), '~', x, y)
                elif c == ':': m[y, x] = f.land(nb(x, y, ':='), ':', x, y)
                elif c == '=': m[y, x] = s.bridge(C, x, y)
        s.occ = np.array([[T[y][x] in '#~' for x in range(64)] for y in range(64)])
        def put(st, x, y):
            for j, row in enumerate(st):
                for i, v in enumerate(row):
                    if v is not None: m[y+j, x+i] = v; s.occ[y+j, x+i] = True
        done = set()
        for y in range(32):
            for x in range(32):
                c = g[y][x]; X, Y = x*2, y*2; G4 = [(X, Y), (X+1, Y), (X, Y+1), (X+1, Y+1)]
                if c in '#~_:=.,': continue
                if c == '"':
                    for a, b in G4: m[b, a] = f.spec('bush'); s.occ[b, a] = True
                elif c == 'T': put(f.tree(), X, Y)
                elif c == 'M' and (x, y) not in done: put(f.big(), X, Y); s.lm = (X, Y)
                elif c == 'H': put(f.house(4), X, Y); s.houses.append((X+2, Y+2))
                elif c == 'G': put(f.gatehouse(dict(faces.ALL)[HAND[n]][0]), X, Y); s.door = (X+2, Y+3)
                elif c == 'C': put(f.cave(), X, Y); s.caves.append((X, Y+1))
                elif c in 'WXYZgk':
                    k = {'W': 'web', 'X': 'crack', 'Y': 'glass', 'Z': 'scan', 'g': 'gate', 'k': 'gate'}[c]; q = s.gates.setdefault(c, [])
                    grp = next((i for i in q if any(abs(a-X) <= 2 and abs(b-Y) <= 2 for a, b in i)), None)
                    if grp is None: grp = []; q.append(grp)
                    for a, b in G4: m[b, a] = f.spec(k); s.occ[b, a] = True; grp.append((a, b))
                elif c in 'QENU':
                    a, b = {'Q': (X+1, Y+1), 'E': (X, Y), 'N': (X, Y+1), 'U': (X+1, Y)}[c]; m[b, a] = f.spec('post'); s.posts.append((a, b)); s.occ[b, a] = True
                elif c == 'L':
                    for a, b in G4: m[b, a] = f.spec('ledge') if b == Y else f.floor(0)
                elif c == 'F':
                    for a in (X, X+1): m[Y, a] = f.spec('fence'); s.occ[Y, a] = True
                elif c == 'V':
                    for a, b in G4: m[b, a] = f.spec('flower')
                elif c in 'POSID':
                    k = {'P': 'pillar', 'O': 'barrel', 'S': 'stone', 'I': 'lampp', 'D': 'grave'}[c]
                    pts = [(X+R.randrange(2), Y+R.randrange(2))] if c in 'SID' else [(X, Y)] if c == 'P' else [(X, Y), (X+1, Y+1)] if R.random() < .5 else [(X+1, Y), (X, Y+1)]
                    if c == 'S' and R.random() < .4: pts.append((X+R.randrange(2), Y+R.randrange(2)))
                    for a, b in pts: m[b, a] = f.spec(k); s.occ[b, a] = True
                elif c.islower(): s.at[c] = (X, Y+1)
        for c, q in s.gates.items():
            for i, grp in enumerate(q):
                if c == 'Y': continue
                fl = flag('r%d_%s%d' % (n, c, i))
                for a, b in grp: s.patches.append((fl, a, b, f.plain, 0)); 
        # ways out: openings in the border
        s.outs = {}
        for side, pts in (('N', [(x, 0) for x in range(64)]), ('S', [(x, 63) for x in range(64)]), ('W', [(0, y) for y in range(64)]), ('E', [(63, y) for y in range(64)])):
            o = [p for p in pts if T[p[1]][p[0]] == ':']
            if o:
                s.outs[side] = o
                for a, b in o: m[b, a] = s.warpcell(m[b, a])
        for (a, b) in s.houses: s.occ[b+1, a] = True
        # shadows of walls and houses, and small things nobody needs. Pictures only: a floor stays a floor
        fl = {f.floor(v) for v in range(4)}; tall = np.array([[T[y][x] == '#' for x in range(64)] for y in range(64)]); D = random.Random(n*13)
        for y in range(32):
            for x in range(32):
                if g[y][x] == 'H': tall[y*2:y*2+3, x*2:x*2+4] = True
                elif g[y][x] == 'G': tall[y*2:y*2+4, x*2:x*2+6] = True
        for y in range(1, 64):
            for x in range(1, 64):
                if m[y, x] not in fl: continue
                u, l, dg = tall[y-1, x], tall[y, x-1], tall[y-1, x-1]
                if u or l or dg: m[y, x] = f.shade(u, l, dg)
                elif D.random() < (.16 if C[y][x] == ',' else .07): m[y, x] = f.deco(D.random() < .45)
    def warpcell(s, v):
        f = s.f; q = f.ml[v]; key = (tuple(q), 'WARP', None)
        if key not in f.m: f.m[key] = len(f.ml); f.ml.append(q); f.kind.append(K['WARP']); f.und.append(f.m[key])
        return f.m[key]
    def bridge(s, C, x, y):
        f = s.f; from px import Cv
        def liq(a, b): return not (0 <= a < 64 and 0 <= b < 64) or s.T[b][a] in '~'
        h = (liq(x, y-1) or liq(x, y+1)) and not (liq(x-1, y) or liq(x+1, y)); c = Cv(16, 16, 3, 0); a = c.a
        if s.T[y-1][x] == '=' and s.T[y+1][x] == '=' and (s.T[y][x-1] == '=') and (s.T[y][x+1] == '='): pass
        if h or (s.T[y][x-1] in '=:' and s.T[y][x+1] in '=:' and not (s.T[y-1][x] in '=:' and s.T[y+1][x] in '=:')):
            a[:, 3::4] = 2
            if liq(x, y-1): c.rect(0, 0, 16, 2, 3); c.rect(0, 2, 16, 1, 0)
            if liq(x, y+1): c.rect(0, 12, 16, 1, 0); c.rect(0, 13, 16, 3, 3); a[14, ::4] = 2
        else:
            a[3::4] = 2
            if liq(x-1, y): c.rect(0, 0, 2, 16, 3)
            if liq(x+1, y): c.rect(14, 0, 2, 16, 3)
        return f.cell(a, 3)
def picture(ts, m, fn=None, z=1):
    from PIL import Image
    pal = [[tuple((int(h[i:i+2], 16) >> 3 << 3) for i in (0, 2, 4)) for h in p] for p in ts.pals]; h, w = m.shape; im = np.zeros((h*16, w*16, 3), np.uint8); cache = {}
    for y in range(h):
        for x in range(w):
            v = m[y, x]
            if v not in cache:
                b = np.zeros((16, 16, 3), np.uint8)
                for i, (t, at) in enumerate(ts.ml[v]):
                    a = skypic(ts.sky)[(-200-t & 3)*8:(-200-t & 3)*8+8, (-200-t >> 2)*8:(-200-t >> 2)*8+8] if t <= -200 else ts.anim[-1-t][0] if t < 0 else ts.tl[t]
                    if at & 0x20: a = a[:, ::-1]
                    if at & 0x40: a = a[::-1]
                    b[(i >> 1)*8:(i >> 1)*8+8, (i & 1)*8:(i & 1)*8+8] = np.array(pal[at & 7], np.uint8)[a]
                cache[v] = b
            im[y*16:y*16+16, x*16:x*16+16] = cache[v]
    r = Image.fromarray(im)
    if z != 1: r = r.resize((int(w*16*z), int(h*16*z)), 0 if z > 1 else 1)
    if fn: r.save(fn)
    return r
if __name__ == '__main__':
    out = sys.argv[1]
    for n in map(int, sys.argv[2:]) if len(sys.argv) > 2 else range(1, 10):
        r = Region(n); print(n, 'cells', len(r.f.ml), 'tiles', len(r.f.tl), 'caves', len(r.caves), 'houses', len(r.houses), 'gates', {k: len(v) for k, v in r.gates.items()}, 'outs', {k: v[0] for k, v in r.outs.items()}, 'door', r.door, ''.join(sorted(r.at))); picture(r.f, r.m, '%s/reg%d.png' % (out, n), 1)
