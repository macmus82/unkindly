"""Tilesets. A cell is 16x16 = four 8x8 tiles, each with one of six palettes. Tiles and cells are only made when a map asks for them.
Colour 1 of palettes 0,1,2,3,5 is always the plain ground, so any two things can meet inside one tile."""
import re, os, random
import numpy as np
from px import Cv, enc, rgb
HERE = os.path.dirname(os.path.abspath(__file__))
KN = [k.strip() for k in re.search(r'enum \{ (K_FLOOR.*?)N_KINDS', open(HERE+'/../src/game.h').read(), re.S).group(1).replace('\n', ' ').split(',') if k.strip()]
K = {n[2:]: i for i, n in enumerate(KN)}
yy16, xx16 = np.mgrid[0:16, 0:16]

class TS:
    room = 216       # 224-255 belong to the sprites
    def __init__(s, name, pals):
        s.name = name; s.pals = pals; s.t = {}; s.tl = []; s.m = {}; s.ml = []; s.kind = []; s.und = []; s.anim = [np.zeros((4, 8, 8), np.int8) for _ in range(8)]; s.stamps = {}; s.sky = None; s.gold = None
    def tile(s, a):
        a = np.clip(a, 0, 3).astype(np.int8)
        for f, b in ((0, a), (0x20, a[:, ::-1]), (0x40, a[::-1]), (0x60, a[::-1, ::-1])):
            k = b.tobytes()
            if k in s.t: return s.t[k], f
        i = len(s.tl); s.tl.append(a); s.t[a.tobytes()] = i; return i, 0
    def cell(s, a, p, kind='FLOOR', under=None, anim=None):
        """a 16x16 colours, p palette (number or 2x2), anim = {quadrant: animated tile}"""
        q = []
        for i in range(4):
            y, x = i >> 1, i & 1; pal = p if isinstance(p, (int, np.integer)) else int(p[y][x])
            if anim and i in anim: q.append((-1-anim[i], pal))
            else: t, f = s.tile(a[y*8:y*8+8, x*8:x*8+8]); q.append((t, pal | f))
        key = (tuple(q), kind, under)
        if key in s.m: return s.m[key]
        s.m[key] = len(s.ml); s.ml.append(q); s.kind.append(K[kind]); s.und.append(s.m[key] if under is None else under); return s.m[key]
    def use(s):
        """keeps only tiles and cells that were used by a map: called with the set of used cells"""
        return len(s.tl), len(s.ml)
    def pack(s):
        assert len(s.ml) <= 256, (s.name, 'cells', len(s.ml)); assert len(s.tl) <= s.room-(16 if s.sky else 0), (s.name, 'tiles', len(s.tl))
        ix = lambda t: 28-t if t <= -100 else 103-t if t < -8 else 119-t if t < 0 else t if t < 120 else t+8       # -1..-8 -> 120..127, -100..-163 -> 128..191 (what slides behind a side stage), -9..-16 -> 112..119 (a coin, a brick)
        if s.sky: ix = lambda t: -96-t if t <= -200 else 119-t if t < 0 else t if t < 104 else t+24      # 104-119 are the sky far below
        n = max([ix(t) for t in range(len(s.tl))]+[127])+1; n = (n+15)//16*16; b = bytearray(n*16)
        for i, a in enumerate(s.tl): j = ix(i)*16; b[j:j+16] = enc(a)
        for i in range(8): j = (120+i)*16; b[j:j+16] = enc(s.anim[i][0])
        if s.gold: b[112*16:120*16] = b''.join(enc(t[0]) for t in s.gold)
        mt = bytearray(2048)
        for i, q in enumerate(s.ml):
            for j, (t, at) in enumerate(q): mt[j*256+i] = ix(t); mt[(j+4)*256+i] = at | 8
        kinds = bytes(s.kind)+bytes(256-len(s.kind)); und = bytes(s.und)+bytes(256-len(s.und))
        an = b''.join(enc(s.anim[i][f]) for f in range(4) for i in range(8))
        if s.gold: an = b''.join(enc(t[f+(4 if btn and 3 < i < 8 else 0)]) for btn in (0, 1) for f in range(4) for i, t in enumerate(s.gold+s.anim))      # pressing the button turns every brick into a coin: that is the second half
        pal = b''.join(bytes([rgb(h) & 255, rgb(h) >> 8]) for p in s.pals for h in p)
        return bytes(b), n//16, bytes(mt), kinds, und, pal, an

# ------------------------------------------------------------------ shapes
_bl = {}
def blob(nb, ins=2, r=4):
    """nb: 3x3 booleans (same kind of cell). Returns (inside, distance to the edge) for the middle cell, with rounded corners"""
    k = (tuple(map(bool, np.asarray(nb).ravel())), ins, r)
    if k in _bl: return _bl[k]
    same = np.kron(np.asarray(nb, bool), np.ones((16, 16), bool)); same = np.pad(same, 8, mode='edge'); n = same.shape[0]
    def dist(m):      # distance to the nearest True pixel, up to 14
        out = np.full((n, n), 99.); pts = [(dy, dx) for dy in range(-14, 15) for dx in range(-14, 15)]
        for dy, dx in pts:
            sh = np.zeros_like(m); ys = slice(max(0, dy), n+min(0, dy)); yt = slice(max(0, -dy), n+min(0, -dy)); xs = slice(max(0, dx), n+min(0, dx)); xt = slice(max(0, -dx), n+min(0, -dx)); sh[yt, xt] = m[ys, xs]
            out[sh] = np.minimum(out[sh], np.hypot(dy, dx))
        return out
    core = dist(~same) > ins+r; ins_ = dist(core) <= r+.01; d = dist(~ins_)
    res = (ins_[24:40, 24:40], d[24:40, 24:40]); _bl[k] = res; return res
def tex(seed, pts, base=1, n=16, h=16):
    a = np.full((h, n), base, np.int8)
    for x, y, c in pts: a[y % h, x % n] = c
    return a
def rtex(seed, n, cols, base=1, w=16, shapes=((0, 0),)):
    r = random.Random(seed); a = np.full((16, 16), base, np.int8)
    for _ in range(n):
        x, y, c = r.randrange(16), r.randrange(16), r.choice(cols)
        for dx, dy in r.choice(shapes): a[(y+dy) % 16, (x+dx) % 16] = c
    return a
DOT = [((0, 0),)]; TUFT = [((0, 0), (1, 1), (2, 0)), ((0, 0), (0, 1)), ((0, 1), (1, 0), (2, 1))]; DASH = [((0, 0), (1, 0), (2, 0)), ((0, 0), (1, 0))]
LEAF = [((0, 0), (1, 0), (0, 1)), ((0, 0), (1, 1), (0, 1)), ((0, 0), (1, 0), (2, 1))]

# ------------------------------------------------------------------ what a region looks like
def pal6(g, ground, leaf, liquid, path, roof, prop):
    """ground = light, dark, line; leaf = light, mid, line; liquid = light, mid, line; path = light, shade, line; roof = 4; prop = light, mid, line"""
    return [[ground[0], g, ground[1], ground[2]], [leaf[0], g, leaf[1], leaf[2]], [liquid[0], g, liquid[1], liquid[2]], [path[0], g, path[1], path[2]], list(roof), [prop[0], g, prop[1], prop[2]]]
ST = {
 1: dict(name='orchard', pals=pal6('88c048', ('b8e070', '60a038', '285828'), ('a8d850', '308840', '103820'), ('c0f0f8', '3890d0', '184880'), ('f0d898', 'c8a058', '785030'), ('f8b070', 'd05038', '802030', '301820'), ('f8e8c0', 'b07038', '482818')), top='leaf', face='hedge', path='dirt', liq='water', ground='grass', bush='bush', house='gable'),
 2: dict(name='still', pals=pal6('587890', ('80a0a8', '406078', '182848'), ('88a8b0', '386070', '101838'), ('b8d8f8', '3850a0', '182058'), ('c8b0a0', '907080', '382848'), ('b8b0f0', '6868c0', '383078', '100c30'), ('f8f0a0', '786078', '201838')), top='pine', face='bank', path='plank', liq='water', ground='moss', bush='reed', house='round'),
 3: dict(name='works', pals=pal6('b88858', ('d8a870', '906040', '382020'), ('d8b088', '785048', '281820'), ('f8f080', 'f07020', '981818'), ('a8a8a8', '707078', '303038'), ('e8b058', 'b06028', '683020', '201018'), ('f0d8a8', '606878', '201820')), top='metal', face='brick', path='plate', liq='lava', ground='rust', bush='scrap', house='flat'),
 4: dict(name='ward', pals=pal6('d8e8f0', ('f8f8f8', 'a8c0d8', '486888'), ('f8f8f8', '78b0c0', '205068'), ('f0f8f8', '68c0d8', '287098'), ('f8f0e8', 'c8b0b8', '785868'), ('f8f8f8', 'e87888', 'a83850', '381828'), ('f8f8f8', '7898b8', '283858')), top='snow', face='tilewall', path='tile', liq='water', ground='snow', bush='frost', house='clinic'),
 5: dict(name='high', pals=pal6('a8c878', ('d0e8a0', '78a060', '385848'), ('d8c8a8', '988070', '403840'), ('f8f8f8', '98d0f0', '5088c8'), ('e8e0c8', 'b8a088', '605048'), ('f8f8f0', '78a8d8', '4068a0', '182848'), ('f8f8e8', '9878a8', '382848')), top='rock', face='cliff', path='stone', liq='cloud', ground='grass', bush='bush', house='mill'),
 6: dict(name='carousel', pals=pal6('f0c0a8', ('f8e0c8', 'd89090', '883858'), ('f8f0a0', 'e06080', '682050'), ('f8f8f8', '40b8c8', '186080'), ('f8f8f0', 'e8a0c0', '804070'), ('f8f0e8', 'e84860', '982848', '380c30'), ('f8e858', '7858c0', '301858')), top='stripe', face='curtain', path='check', liq='water', ground='confetti', bush='balloon', house='tent'),
 7: dict(name='stacks', pals=pal6('e0c890', ('f8e8b8', 'b89860', '685030'), ('f0d8a0', 'a06838', '482818'), ('f8f8e8', '7090a8', '304058'), ('f8f0d8', 'c0a078', '705038'), ('f0c878', 'a05838', '603028', '201418'), ('f8f8f0', '886048', '382018')), top='paper', face='shelf', path='page', liq='ink', ground='sand', bush='papers', house='book'),
 8: dict(name='court', pals=pal6('b0c0b0', ('d8e8d8', '8098a0', '384860'), ('90c070', '307858', '102838'), ('d0e8f8', '4870b8', '182860'), ('f8f8f0', 'b8b8c8', '585870'), ('f8f0c8', '4858a8', '282860', '100c28'), ('f8e078', 'b88828', '483018')), top='leaf', face='marble', path='marble', liq='water', ground='flag', bush='topiary', house='temple'),
 9: dict(name='crown', pals=pal6('303858', ('485888', '202840', '0c1028'), ('58d0d0', '205878', '081028'), ('f8f8f8', '58a0e0', '181848'), ('c0c8e0', '7078a8', '181838'), ('f8f8d0', 'd0a848', '785020', '181018'), ('90f8e8', '7868c8', '181030')), top='circuit', face='rack', path='glass', liq='void', ground='grid', bush='cable', house='temple'),
}
def ground(style, v):
    """16x16 ground texture; v = 0 plain, 1-3 richer"""
    n = (2, 5, 8, 11)[v]
    if style in ('grass', 'moss'): return rtex(v*7+3, n, (0, 2, 2), shapes=TUFT)
    if style == 'rust':
        a = rtex(v+40, n, (0, 2), shapes=DASH)
        if v == 3: a[4:6, 3:13] = 2; a[10:12, 5:11] = 2
        return a
    if style == 'snow': return rtex(v+50, n//2+1, (0, 0, 2), shapes=DASH)
    if style == 'confetti': return rtex(v+60, n, (0, 2, 0), shapes=DOT+DASH)
    if style == 'sand':
        a = np.full((16, 16), 1, np.int8)
        for i in range(v+1):
            for x in range(9): a[(3+i*5+(1 if 2 < x < 6 else 0)) % 16, (x+i*6) % 16] = 2 if i % 2 else 0
        return a
    if style == 'flag':
        a = np.full((16, 16), 1, np.int8)
        if v: a[7, :] = 2; a[15, :] = 2; a[0:7, 7] = 2; a[8:15, 15] = 2; a[0, 0:7] = 0; a[8, 8:15] = 0
        if v == 3: a[10:13, 3:6] = 2
        return a
    if style == 'grid':
        a = np.full((16, 16), 1, np.int8); a[15, :] = 2; a[:, 15] = 2
        if v == 2: a[7, 3:12] = 0; a[7:12, 11] = 0; a[6:9, 2:4] = 0
        if v == 3: a[4:11, 4:11] = 2; a[5:10, 5:10] = 0; a[6:9, 6:9] = 2
        return a
def topt(style):
    """wall seen from above, uses 0 light 2 mid 3 line"""
    a = np.full((16, 16), 2, np.int8)
    if style in ('leaf', 'pine'):
        for cx, cy in ((4, 4), (12, 12)) if style == 'leaf' else ((4, 5), (12, 13)):
            for y in range(16):
                for x in range(16):
                    dx, dy = min(abs(x-cx), 16-abs(x-cx)), (y-cy+8) % 16-8; d = np.hypot(dx, dy)
                    if d < 5.8: a[y, x] = 0 if (d < 4 and dx+dy*1.2 < 0 and (x+y) % 2 == 0) or (3 < d < 4.4 and dy < -1) else 2
                    if 5.2 < d < 6.4: a[y, x] = 3
    elif style == 'metal': a[0, :] = 0; a[:, 0] = 0; a[15, :] = 3; a[:, 15] = 3; a[3, 3] = a[3, 12] = a[12, 3] = a[12, 12] = 3
    elif style == 'snow': a[:] = 0; a[3, 4:9] = 2; a[11, 9:14] = 2; a[7, 1:3] = 2
    elif style == 'rock': a = rtex(9, 9, (0, 0, 3), 2, shapes=DASH)
    elif style == 'stripe': a[:, 0:8] = 0; a[:, 8:16] = 2
    elif style == 'paper':
        a[:] = 0
        for y in (2, 6, 10, 14): a[y, 1:15] = 2
        a[:, 15] = 3
    elif style == 'circuit':
        a[:] = 3; a[2, 0:16] = 2; a[2:10, 6] = 2; a[9, 6:14] = 2; a[9:16, 13] = 2; a[0:3, 13] = 2; a[1:4, 5:8] = 0; a[8:11, 12:15] = 0
    return a
def facet(style):
    """wall seen from the front, 16x16, colours 0 2 3"""
    a = np.full((16, 16), 2, np.int8); a[0] = 3
    if style == 'hedge':
        a = topt('leaf'); a[9:, :] = np.where(a[9:, :] == 0, 2, a[9:, :]); a[12:, :] = 3; a[11, ::3] = 3; a[13:, 5:7] = 2; a[13:, 13:15] = 2
    elif style == 'bank': a[1:3] = 0; a[5, ::2] = 3; a[8, 1::4] = 3; a[9, 2::4] = 3; a[12:] = 3; a[12, ::3] = 2
    elif style == 'brick':
        for y in range(1, 16, 5): a[y+4 if y+4 < 16 else 15] = 3; a[y:y+4, (3 if (y//5) % 2 else 11)] = 3; a[y, :] = np.where(a[y] == 3, 3, 0)
        a[1:5, 7:8] = a[1:5, 7:8]
    elif style == 'tilewall': a[:] = 0; a[0] = 3; a[7] = 2; a[11] = 2; a[1:, 7] = 2; a[1:, 15] = 2; a[12:] = 2; a[15] = 3
    elif style == 'cliff': a = rtex(4, 10, (0, 3, 3), 2, shapes=[((0, 0), (0, 1), (0, 2)), ((0, 0), (0, 1), (1, 2))]); a[0:2] = 0; a[2] = 3; a[14:] = 3
    elif style == 'curtain':
        for x in range(16): a[:, x] = (0, 0, 2, 2, 2, 3, 2, 0)[x % 8]
        a[0:3] = 0; a[3] = 3; a[2, ::4] = 3; a[15] = 3
    elif style == 'shelf':
        a[:] = 3; r = random.Random(3)
        for y in (1, 8):
            for x in range(1, 15, 2): h = r.randrange(4, 7); a[y+6-h:y+6, x:x+2-(r.random() < .3)] = r.choice((0, 2, 2)); 
            a[y+6] = 2
        a[:, 0] = 2; a[15] = 3
    elif style == 'marble':
        a[:] = 0; a[0] = 3; a[1:3] = 2; a[3] = 3; a[4:14, 3] = 2; a[4:14, 7] = 2; a[4:14, 11] = 2; a[4:14, 15] = 3; a[14] = 2; a[15] = 3
    elif style == 'rack':
        a[:] = 3
        for y in (2, 6, 10): a[y:y+3, 1:15] = 2; a[y+1, 3] = 0; a[y+1, 5] = 0; a[y+1, 9:13] = 3
    return a
def patht(style):
    a = np.zeros((16, 16), np.int8)
    if style == 'dirt': a = rtex(21, 6, (2,), 0, shapes=DASH)
    elif style == 'plank': a[3] = 2; a[7] = 2; a[11] = 2; a[15] = 2; a[0:3, 5] = 2; a[4:7, 12] = 2; a[8:11, 3] = 2; a[12:15, 10] = 2
    elif style == 'plate': a[15] = 2; a[:, 15] = 2; a[2, 2] = a[2, 12] = a[12, 2] = a[12, 12] = 3; a[7, 4:11] = 2
    elif style in ('tile', 'marble'): a[7] = 2; a[15] = 2; a[:, 7] = 2; a[:, 15] = 2
    elif style == 'stone': a[5] = 2; a[11] = 2; a[15] = 2; a[0:5, 6] = 2; a[6:11, 12] = 2; a[12:15, 4] = 2
    elif style == 'check': a[0:8, 0:8] = 2; a[8:, 8:] = 2
    elif style == 'page':
        for y in (3, 6, 9, 12): a[y, 3:13] = 2
        a[:, 15] = 2; a[15] = 2
    elif style == 'glass': a[:] = 2; a[1:15, 1:15] = 2; a[0] = 0; a[:, 0] = 0; a[3:6, 3] = 0; a[3, 3:6] = 0
    return a
def liqf(style, f):
    """animated 16x16 liquid, frame f"""
    a = np.full((16, 16), 2, np.int8)
    if style in ('water', 'ink'):
        for i, (x, y, l) in enumerate(((1, 2, 5), (9, 6, 4), (3, 11, 6), (12, 14, 3))):
            for k in range(l): a[(y+(1 if (k+f) % 4 == 1 else 0)) % 16, (x+k+(f if i % 2 else -f)) % 16] = 0
    elif style == 'lava':
        for i, (x, y, r) in enumerate(((4, 4, 2.6), (12, 11, 3.2), (11, 2, 1.6), (3, 12, 1.8))):
            rr = r+(.8 if (f+i) % 4 < 2 else -.4); d = np.hypot((xx16-x+8) % 16-8, (yy16-y+8) % 16-8); a[d < rr+1] = 0; a[d < rr-.6] = 2; a[(d > rr+.6) & (d < rr+1.4)] = 3
    elif style == 'cloud':
        for i, (x, y, r) in enumerate(((4, 5, 4), (11, 12, 5), (13, 3, 3))): d = np.hypot((xx16-x-f+8) % 16-8, ((yy16-y+8) % 16-8)*1.6); a[d < r] = 0
    elif style == 'void':
        a[:] = 3
        for i, (x, y) in enumerate(((2, 3), (9, 1), (13, 9), (5, 11), (10, 14))): a[y, x] = (0, 2, 3, 2)[(f+i) % 4]
    return a

# what lies far below the last two regions: 32x32, slides at half the speed of the ground. The number is the colour of the empty part
SKY = {'cloud': 2, 'void': 3}
def skypic(style):
    a = np.full((32, 32), SKY[style], np.int8); yy, xx = np.mgrid[0:32, 0:32]; r = random.Random(8)
    def d(x, y, sy=1.0): return np.hypot((xx-x+16) % 32-16, ((yy-y+16) % 32-16)*sy)
    if style == 'cloud':
        for base, puffs in ((13, ((4, 11, 3.2), (9, 8, 4.6), (15, 6, 5.4), (20, 9, 4.2), (24, 12, 2.6))), (27, ((25, 25, 2.6), (29, 23, 3.8), (2, 24, 3.4), (6, 26, 2.2))), (24, ((14, 23, 1.8), (17, 22, 2.4)))):
            m = np.zeros((32, 32), bool)
            for x, y, q in puffs: m |= d(x, y) <= q
            m &= yy <= base; sh = (np.roll(m, 1, 0) | np.roll(m, 2, 0)) & ~m; a[sh] = 3; a[m] = 0      # flat below, round above
            for x, y, q in puffs[:-1]: t = (np.abs(d(x-1, y+1)-q+.6) < .5) & (yy > y) & (xx > x) & m; a[t] = 2
    else:      # a city with the lights on, from very high up
        for y in (3, 12, 21, 27): a[y, ::3] = 2
        for x in (6, 17, 26): a[::3, x] = 2
        for _ in range(20): x, y = r.randrange(32), r.randrange(32); a[y, x] = 0 if r.random() < .5 else 2
        for x, y in ((6, 12), (17, 21), (26, 3)): a[y, x] = 0; a[y, (x+1) % 32] = 0
    return a
def skydata(style):
    """two banks: for every shift of less than a tile four columns of seven tiles, so that four in a row can start anywhere"""
    p = skypic(style); o = [bytearray(), bytearray()]
    for ys in range(8):
        for xs in range(8):
            q = np.roll(np.roll(p, -ys, 0), -xs, 1)
            for c in range(4):
                for t in range(7): o[ys >> 2] += enc(q[(t & 3)*8:(t & 3)*8+8, c*8:c*8+8])
    return bytes(o[0]), bytes(o[1])
DECO = {      # palette, then (which quarter, 8x8). A dot is the bare ground
 1: [(5, (1, '........ ..0..... .020.... ..0..0.. ..3.020. .....0.. .....3.. ........')), (1, (2, '........ .0....0. .2.0..2. .22.0.2. ..2.2.2. ..2222.. ...22... ........'))],
 2: [(5, (0, '........ ..000... .00200.. .33333.. ...0.... ...0.... ..303... ........')), (2, (3, '........ ..2222.. .220022. 22000222 22222222 .222222. ...22... ........'))],
 3: [(0, (1, '........ ..333... .32223.. 3222223. 32222233 .3222223 ..33333. ........')), (5, (2, '........ ..333... .30003.. .30303.. .30003.. ..333... ........ ........'))],
 4: [(0, (0, '........ .22..... .22..... ........ ....22.. ....22.. ........ ........'), (3, '.22..... .22..... ........ ....22.. ....22.. ........ ........ ........')), (0, (1, '........ ........ ...000.. ..00000. .000000. .222222. ........ ........'))],
 5: [(3, (0, '........ ..00.... .0002... .0022.00 ..33.002 .....33. ........ ........')), (1, (3, '........ .....00. ...00... ..0...00 .2..00.. .2.2.... .22..... ........'))],
 6: [(5, (0, '........ ..00000. ..02220. ..00000. ........ ........ ........ ........')), (1, (3, '........ .22..... ...2.... ..2..... .2...... ..22.... ....2... ........'))],
 7: [(5, (1, '........ .000000. .022220. .000000. .022200. .000000. .333333. ........')), (2, (2, '........ ...33... ..3333.. .333333. ..3333.. .....3.. .3...... ........'))],
 8: [(1, (0, '........ ...00... ..0022.. ..022... .022.... .3...... ........ ........')), (0, (3, '3....... .3...... ..33.... ....3... ....33.. ......3. ......3. .......3'))],
 9: [(5, (1, '........ ..3333.. .322223. .320023. .320023. .322223. ..3333.. ........')), (0, (2, '...0.... ...0.... ...0.... ...0000. ......0. ......0. ......0. ........'))],
}
class Field(TS):
    """draws the land of one region"""
    def __init__(s, reg, st=None):
        s.reg = reg; s.st = st or ST[reg]; TS.__init__(s, s.st['name'], s.st['pals'])
        s.g = [ground(s.st['ground'], v) for v in range(4)]; s.top = topt(s.st['top']); s.fac = facet(s.st['face']); s.pt = patht(s.st['path'])
        for f in range(4):
            l = liqf(s.st['liq'], f)
            for i in range(4): s.anim[i][f] = l[(i >> 1)*8:(i >> 1)*8+8, (i & 1)*8:(i & 1)*8+8]
            c = np.zeros((16, 16), np.int8)
            for i in range(4): s.anim[4+i][f] = beltf(f, i)
        s.liq0 = liqf(s.st['liq'], 0); s.plain = s.cell(s.g[0], 0); s.sky = s.st['liq'] if s.st['liq'] in SKY else None
        if s.sky: s.liq0 = np.full((16, 16), SKY[s.sky], np.int8)
    def floor(s, v=0): return s.cell(s.g[v], 0)
    def shade(s, up, left, diag):
        """floor beside something tall: the light comes from the top left"""
        a = s.g[0].copy()
        if up: a[0:4] = 2; a[4, ::2] = 2
        if left: a[:, 0:3] = 2; a[::2, 3] = 2
        if diag and not up and not left: a[0:4, 0:3] = 2; a[4, 0:3:2] = 2; a[0:4:2, 3] = 2
        return s.cell(a, 0)
    def deco(s, i):
        """something small on the ground, for looking at"""
        p, *pts = DECO.get(s.reg, DECO[1])[i]; a = s.g[0].copy(); pal = [[0, 0], [0, 0]]
        for q, t in pts:
            y, x = q >> 1, q & 1; b = np.array([[1 if c == '.' else int(c) for c in r] for r in t.split()], np.int8); assert b.shape == (8, 8), (s.reg, i, b.shape); a[y*8:y*8+8, x*8:x*8+8] = b; pal[y][x] = p
        return s.cell(a, pal)
    def land(s, nb, what, x, y, rnd=0):
        """what: '#' wall, '~' liquid, ':' path, '_' hole. nb: 3x3 same-kind"""
        base = s.g[0]
        if what == ':':
            m, d = blob(nb, 1, 5); a = np.where(m, s.pt, 1); a[m & (d < 1.6)] = 2; return s.cell(a, 3)
        if what == '~':
            m, d = blob(nb, 1, 5); up = np.roll(~m, 1, 0) | np.roll(~m, 2, 0) | np.roll(~m, 3, 0); up[:3] = up[:3] & (not nb[0][1] or ~m[:3].all()); a = np.where(m, s.liq0, 1); a[m & (d < 1.5)] = 3
            if not nb[0][1]: a[m & (d >= 1.5) & (yy16 < 5)] = 3
            else: pass
            a[m & (d >= 1.5) & (d < 2.6) & ~(yy16 < 5)] = 0
            an = {i: i for i in range(4) if m[(i >> 1)*8:(i >> 1)*8+8, (i & 1)*8:(i & 1)*8+8].all() and (d[(i >> 1)*8:(i >> 1)*8+8, (i & 1)*8:(i & 1)*8+8] >= 2.6).all() and not (not nb[0][1] and i < 2)}
            haz = s.st['liq'] == 'lava'
            if haz: return s.cell(a, 2, 'HAZ', None, an)
            if s.sky:
                if not nb[0][1]:      # the underside of the land, hanging
                    for xx in range(16): h = (9, 10, 12, 11, 8, 7, 9, 12, 13, 11, 9, 8, 10, 12, 10, 9)[xx]; a[:h, xx] = np.where(m[:h, xx], 3, a[:h, xx])
                    for xx, yy in ((2, 3), (3, 3), (6, 5), (9, 2), (10, 3), (13, 6), (8, 8), (12, 3), (1, 6)): a[yy, xx] = np.where(m[yy, xx], 2 if s.sky == 'cloud' else 0 if xx & 1 else 2, a[yy, xx])
                an = {i: 199+((x*2+(i & 1)) & 3)*4+((y*2+(i >> 1)) & 3) for i in range(4) if m[(i >> 1)*8:(i >> 1)*8+8, (i & 1)*8:(i & 1)*8+8].all() and (d[(i >> 1)*8:(i >> 1)*8+8, (i & 1)*8:(i & 1)*8+8] >= 2.6).all() and (nb[0][1] or i > 1) and not (i > 1 and not nb[0][1])}
                return s.cell(a, 2, 'PIT', None, an)
            return s.cell(a, 2, 'WATER', s.frozen(), an)
        if what == '#':      # nb here: wall above/below matter; the cell just above open ground shows its front
            if not nb[2][1]:
                sd = [[True]*3, [nb[1][0], True, nb[1][2]], [nb[1][0], True, nb[1][2]]]; m, d = blob(sd, 1, 3); a = np.where(m, s.fac, 1); a[m & (d < 1.5)] = 3; return s.cell(a, 1, 'WALL')
            n2 = [list(r) for r in nb]; m, d = blob(n2, 1, 5); a = np.where(m, s.top, 1); a[m & (d < 1.5)] = 3
            if not s.st['name'].startswith('inside'): a[m & (d >= 1.5) & (d < 2.5) & (yy16 < 8)] = 0      # light on the top edge; indoors it would be a row of dashes
            return s.cell(a, 1, 'WALL')
        if what == '_':
            m, d = blob(nb, 1, 3); a = np.where(m, 3, 1).astype(np.int8); a[m & (d < 1.5)] = 2
            if not nb[0][1]: a[m & (yy16 >= 2) & (yy16 < 7) & (xx16 % 4 != 0)] = 2
            return s.cell(a, 0, 'PIT', s.filled())
    def frozen(s): a = np.full((16, 16), 0, np.int8); a[0] = a[15] = 2; a[:, 0] = a[:, 15] = 2; a[[3, 4, 5], [5, 4, 3]] = 2; a[[9, 10, 11, 12], [12, 11, 10, 9]] = 2; a[[4, 5], [6, 5]] = 2; return s.cell(a, 2, 'FROZEN')
    def filled(s): a = np.full((16, 16), 2, np.int8); a[0] = 0; a[:, 0] = 0; a[15] = 3; a[:, 15] = 3; a[4:12, 4:12] = 0; a[5:12, 5:12] = 2; return s.cell(a, 0)
    # -------------------------------------------------------------- single cells that do something
    def spec(s, k, under=None):
        u = s.plain if under is None else under; c = Cv(16, 16, 5, 1); a = c.a
        if k == 'bush': return s.cell(*s.bush(), 'GRASS', u)
        if k == 'post': c.disc(7.5, 13, 5, 2, 3); c.rect(5, 3, 6, 11, 3); c.rect(6, 4, 4, 9, 2); c.rect(6, 4, 2, 9, 0); c.disc(7.5, 3, 4, 2.6, 0, 3); return s.cell(a, 5, 'POST')
        if k == 'ledge': c.rect(0, 5, 16, 8, 2); c.rect(0, 5, 16, 2, 0); c.rect(0, 12, 16, 1, 3); c.rect(0, 4, 16, 1, 3); c.dots([(3, 9), (4, 9), (10, 10), (11, 10)], 3); return s.cell(a, 5, 'LEDGE')
        if k == 'crack':
            f = s.fac.copy(); pts = [(8, 1), (7, 2), (7, 3), (8, 4), (9, 5), (8, 6), (6, 7), (5, 8), (6, 9), (8, 9), (9, 10), (10, 11), (9, 12), (8, 13), (10, 8), (11, 7), (4, 10), (3, 11)]
            for x, y in pts: f[y, x] = 3; f[y, min(15, x+1)] = 0
            return s.cell(f, 1, 'CRACK', u)
        if k == 'web':
            for i in range(16): c.dots([(i, i), (15-i, i)], 0); c.dots([(i, 7), (7, i)], 0)
            for r in (3, 6): c.box(8-r, 8-r, 2*r, 2*r, 0)
            return s.cell(a, 5, 'WEB', u)
        if k == 'glass': c.rect(0, 0, 16, 16, 0); c.box(0, 0, 16, 16, 3); c.line(3, 9, 9, 3, 1); c.line(4, 12, 12, 4, 1); c.line(8, 13, 13, 8, 1); return s.cell(a, 5, 'GLASS')
        if k == 'scan': c.box(0, 0, 16, 16, 3, 2); c.disc(7.5, 7.5, 5, 5, 0, 3); c.disc(7.5, 7.5, 2, 2, 3); c.rect(2, 7, 12, 1, 3); return s.cell(a, 5, 'SCAN', u)
        if k == 'crate': c.box(1, 1, 14, 14, 3, 2); c.rect(2, 2, 12, 2, 0); c.line(3, 5, 12, 13, 0); c.line(12, 5, 3, 13, 0); c.rect(2, 13, 12, 1, 3); return s.cell(a, 5, 'CRATE', u)
        if k == 'gate': 
            c.rect(0, 0, 16, 16, 3)
            for x in (1, 5, 9, 13): c.rect(x, 0, 2, 16, 2); c.rect(x, 0, 1, 16, 0)
            c.rect(0, 5, 16, 2, 2); c.rect(0, 11, 16, 2, 2); return s.cell(a, 5, 'SHUT', u)
        if k in ('lock', 'biglock'):
            c.box(0, 0, 16, 16, 3, 2); c.rect(1, 1, 14, 1, 0); c.rect(7, 1, 1, 14, 3)
            if k == 'lock': c.box(4, 5, 8, 7, 3, 0); c.rect(7, 7, 2, 3, 3); c.box(5, 2, 6, 4, 3)
            else: c.disc(7.5, 7.5, 6, 6, 0, 3); c.disc(7.5, 6.5, 2, 2, 3); c.rect(7, 7, 2, 4, 3)
            return s.cell(a, 5, 'LOCK' if k == 'lock' else 'BIGLOCK', u)
        if k == 'spike':
            for x in (1, 9):
                for y in (1, 9): c.dots([(x+2, y), (x+3, y)], 3); c.rect(x+1, y+1, 4, 2, 0); c.rect(x+3, y+1, 1, 5, 2); c.rect(x, y+3, 6, 3, 2); c.rect(x+1, y+2, 1, 4, 0); c.rect(x, y+6, 6, 1, 3)
            return s.cell(a, 5, 'SPIKE')
        if k == 'stair': 
            for i in range(4): c.rect(0, i*4, 16, 1, 0); c.rect(0, i*4+1, 16, 2, 2); c.rect(0, i*4+3, 16, 1, 3)
            return s.cell(a, 5, 'STAIR')
        if k == 'block': c.box(0, 0, 16, 16, 3, 2); c.rect(1, 1, 14, 2, 0); c.rect(1, 1, 2, 13, 0); c.box(4, 5, 8, 7, 3); c.rect(5, 6, 6, 5, 0); return s.cell(a, 5, 'BLOCK', u)
        if k in ('beltl', 'beltr', 'beltu', 'beltd'):
            v = k in ('beltu', 'beltd'); fl = {'beltr': 0, 'beltl': 0x20, 'beltd': 0, 'beltu': 0x40}[k]; q = [(-1-(4+(0 if not v else 2)+(0)), 5 | fl)]*4
            key = (tuple(q), k); 
            if key not in s.m: s.m[key] = len(s.ml); s.ml.append(q); s.kind.append(K[{'beltl': 'CONVL', 'beltr': 'CONVR', 'beltu': 'CONVU', 'beltd': 'CONVD'}[k]]); s.und.append(s.m[key])
            return s.m[key]
        if k == 'ice': a[:] = 0; a[[2, 3, 4], [6, 5, 4]] = 2; a[[9, 10, 11], [12, 11, 10]] = 2; a[15] = 2; a[:, 15] = 2; return s.cell(a, 2, 'ICE')
        if k == 'fence': c.rect(0, 6, 16, 2, 0); c.rect(0, 8, 16, 1, 3); c.rect(0, 11, 16, 1, 2); c.rect(2, 3, 3, 12, 0); c.rect(4, 3, 1, 12, 3); c.rect(10, 3, 3, 12, 0); c.rect(12, 3, 1, 12, 3); return s.cell(a, 5, 'LEDGE')
        if k == 'flower':
            c.p[:] = 5
            for x, y in ((3, 3), (11, 5), (5, 11), (12, 12)): c.dots([(x-1, y), (x+1, y), (x, y-1), (x, y+1)], 0); c.dot(x, y, 2); c.dot(x, y+2, 3)
            return s.cell(a, 5)
        if k == 'mbox': c.rect(7, 10, 2, 5, 3); c.rect(5, 14, 6, 1, 3); c.box(2, 3, 12, 8, 3, 2); c.dots([(2, 3), (13, 3)], 1); c.rect(3, 4, 10, 1, 0); c.rect(4, 6, 8, 2, 3); c.rect(5, 7, 5, 1, 0); return s.cell(a, 5, 'WALL')
        if k == 'rug': c.box(0, 0, 16, 16, 3, 2); c.box(2, 2, 12, 12, 0); return s.cell(a, 5)
        if k == 'pillar': c.disc(7.5, 13.5, 7, 2, 3); c.rect(3, 2, 10, 11, 0); c.rect(3, 2, 1, 12, 3); c.rect(12, 2, 1, 12, 3); c.rect(6, 3, 1, 10, 2); c.rect(9, 3, 1, 10, 2); c.box(1, 0, 14, 3, 3, 0); c.box(1, 12, 14, 3, 3, 0); return s.cell(a, 5, 'WALL')
        if k == 'barrel': c.disc(7.5, 12.5, 6, 2.4, 3); c.rect(2, 3, 12, 10, 2); c.rect(2, 3, 1, 10, 3); c.rect(13, 3, 1, 10, 3); c.rect(4, 4, 2, 9, 0); c.rect(2, 6, 12, 1, 3); c.rect(2, 10, 12, 1, 3); c.disc(7.5, 3, 6, 2.4, 0, 3); return s.cell(a, 5, 'WALL')
        if k == 'lampp': c.rect(7, 5, 2, 10, 3); c.rect(5, 14, 6, 2, 3); c.disc(7.5, 4, 4, 4, 0, 3); c.dot(6, 3, 1); return s.cell(a, 5, 'WALL')
        if k == 'stone': c.disc(7.5, 9, 7, 6, 2, 3); c.disc(6, 7, 3, 2, 0); c.dots([(10, 11), (11, 10), (4, 12)], 3); return s.cell(a, 5, 'WALL')
        if k == 'dish': c.rect(7, 8, 2, 7, 3); c.rect(4, 14, 8, 2, 3); c.disc(7.5, 5, 7, 5, 2, 3); c.disc(7.5, 4, 4, 2.6, 0); c.line(7, 4, 11, 0, 3); return s.cell(a, 5, 'WALL')
        if k == 'grave': c.disc(7.5, 6, 5, 5, 0, 3); c.rect(3, 6, 10, 8, 0); c.rect(2, 6, 1, 8, 3); c.rect(13, 6, 1, 8, 3); c.rect(2, 14, 12, 1, 3); c.rect(5, 6, 6, 1, 2); c.rect(5, 9, 6, 1, 2); return s.cell(a, 5, 'WALL')
        raise KeyError(k)
    def bush(s):
        c = Cv(16, 16, 1, 1); b = s.st['bush']; p = 1
        if b in ('bush', 'frost', 'topiary'):
            c.disc(7.5, 8.5, 6.6, 6, 2, 3); c.disc(5.5, 6, 2.6, 2, 0); c.dots([(10, 5), (11, 7), (9, 9), (5, 11), (8, 12)], 0)
            if b == 'topiary': c.rect(6, 14, 4, 2, 3)
        elif b == 'reed':
            for x, h in ((2, 10), (5, 13), (8, 9), (11, 14), (13, 10)): c.rect(x, 16-h, 1, h, 2); c.rect(x+1, 17-h, 1, h, 3); c.rect(x, 16-h, 2, 3, 0)
        elif b == 'scrap': c.box(2, 6, 8, 8, 3, 2); c.rect(3, 7, 6, 1, 0); c.box(7, 3, 7, 6, 3, 0); c.disc(11, 12, 3.4, 3, 2, 3); c.dot(11, 12, 0)
        elif b == 'balloon':
            for x, y in ((4, 5), (11, 4), (8, 9)): c.disc(x, y, 3.4, 4, 2, 3); c.dot(x-1, y-1, 0); c.dot(x, y-2, 0)
            c.line(4, 9, 7, 15, 3); c.line(11, 8, 8, 15, 3)
        elif b == 'papers': c.box(2, 8, 11, 6, 3, 0); c.rect(4, 10, 7, 1, 2); c.rect(4, 12, 5, 1, 2); c.box(4, 3, 9, 6, 3, 0); c.rect(6, 5, 5, 1, 2)
        elif b == 'cable': [c.line(1, y, 14, y2, k) for y, y2, k in ((3, 9, 2), (12, 4, 0), (7, 13, 2), (14, 11, 3))]; c.box(5, 5, 6, 6, 3, 2); c.dot(7, 7, 0)
        return c.a, p
    # -------------------------------------------------------------- bigger things: list of rows of cell numbers
    def stamp(s, name, cv, kinds, free=' '):
        """kinds: text rows, one letter per cell. X solid, . floor, D door (warp), o leave the ground alone"""
        if name in s.stamps: return s.stamps[name]
        o = []; km = {'X': 'WALL', '.': 'FLOOR', 'D': 'WARP', 'S': 'STAIR'}
        for y, r in enumerate(kinds.split()):
            o.append([None if k == 'o' else s.cell(cv.a[y*16:y*16+16, x*16:x*16+16], cv.p[y*2:y*2+2, x*2:x*2+2], km[k]) for x, k in enumerate(r)])
        s.stamps[name] = o; return o
    def tree(s):
        c = Cv(32, 32, 1, 1)
        if s.st['top'] in ('leaf', 'pine', 'rock'):
            c.disc(15.5, 28, 9, 3, 3); c.rect(13, 20, 6, 9, 3); c.rect(14, 20, 2, 8, 2); c.disc(15.5, 13, 14.5, 12.5, 2, 3); r = random.Random(s.reg)
            c.disc(11, 8, 7, 4.5, 0); c.disc(12, 10, 7, 4, 2)
            for _ in range(16): x, y = r.randrange(5, 27), r.randrange(5, 22); c.dots([(x, y), (x+1, y)], r.choice((0, 3, 3)))
            for x, y in ((7, 14), (15, 6), (22, 11), (12, 18), (20, 19)): c.rect(x, y, 3, 3, 3); c.rect(x, y, 2, 2, 0)
        elif s.st['top'] == 'snow':
            for i, (y, w) in enumerate(((2, 6), (8, 10), (15, 14))):
                for k in range(9): c.rect(16-int(w*(k+1)/9), y+k, 2*int(w*(k+1)/9), 1, 0 if k < 3 else 2); 
                c.rect(16-w, y+9, 2*w, 1, 3)
            c.rect(13, 25, 6, 5, 3)
        else: return s.spire()
        return s.stamp('tree', c, 'XX XX')
    def spire(s):
        c = Cv(32, 32, 1, 1); t = s.st['top']
        if t == 'metal': c.box(2, 8, 28, 22, 3, 2); c.rect(3, 9, 26, 2, 0); c.disc(9, 8, 5, 6, 2, 3); c.disc(22, 6, 6, 5, 0, 3); c.rect(6, 16, 20, 1, 3); c.rect(6, 22, 20, 1, 3); c.rect(8, 13, 3, 14, 3); c.rect(9, 13, 1, 14, 0)
        elif t == 'stripe':
            c.disc(15.5, 14, 15, 13, 2, 3)
            for i in range(-2, 3): c.line(16, 2, 16+i*7, 26, 0); c.line(17, 2, 17+i*7, 26, 0)
            c.rect(14, 26, 4, 5, 3); c.rect(1, 25, 30, 2, 3); c.disc(15.5, 2, 2, 2, 0, 3)
        elif t == 'paper':
            for i, (x, y, w) in enumerate(((2, 24, 28), (4, 18, 25), (1, 12, 27), (5, 6, 22), (8, 1, 17))): c.box(x, y, w, 7, 3, (2, 0)[i % 2]); c.rect(x+2, y+2, w-4, 1, 0 if i % 2 == 0 else 2); c.rect(x+w-6, y+1, 2, 5, 3)
        else: c.box(4, 2, 24, 28, 3, 3); [c.rect(6, y, 20, 3, 2) for y in range(4, 28, 5)]; [c.rect(8+(y*3) % 9, y+1, 6, 1, 0) for y in range(4, 28, 5)]
        return s.stamp('tree', c, 'XX XX')
    def house(s, w=4, v=0):
        """w cells wide, 3 high, door in the middle of the bottom row"""
        W = w*16; c = Cv(W, 48, 4, 0); h = s.st['house']; dx = (w//2)*16; c.p[4:6] = 5; wall0, wall1 = 0, 2
        c.rect(0, 0, W, 48, 1)
        c.rect(2, 26, W-4, 22, wall0); c.rect(2, 26, 1, 22, 3); c.rect(W-3, 26, 1, 22, 3); c.rect(2, 45, W-4, 2, wall1); c.rect(2, 47, W-4, 1, 3)
        c.rect(3, 32, W-6, 2, wall1)
        for x in range(w):
            if x == w//2 or (w > 4 and x in (0, w-1) and v): continue
            c.box(x*16+4, 35, 9, 8, 3, 2); c.rect(x*16+5, 36, 3, 6, 0); c.rect(x*16+8, 36, 1, 6, 3)
        c.p[0:4] = 4; r = np.zeros_like(c.a, bool); y, x = np.mgrid[0:48, 0:W]
        if h in ('gable', 'mill', 'book'): r = (y < 31) & (x >= np.maximum(0, 8-y)) & (x < W-np.maximum(0, 8-y))
        elif h in ('round', 'clinic'): r = (y < 31) & (((x-W/2+.5)/(W/2))**2+((y-26)/26)**2 <= 1.0+(y > 20)*1.0)
        elif h == 'tent': r = (y < 31) & (np.abs(x-W/2+.5) <= 6+y*(W/2-6)/24+1)
        else: r = (y < 31) & (y >= 4)
        c.a[:32] = np.where(r[:32], 1, -1)[:32]; ro = c.a
        if h == 'gable':
            for yy in range(5, 29, 6): ro[yy][r[yy]] = 2; [ro.__setitem__((slice(yy-5, yy), xx), np.where(r[yy-5:yy, xx], 2, -1)) for xx in range((yy//6 % 2)*4+3, W, 8)]
            ro[0:3][r[0:3]] = 0
        elif h in ('round', 'clinic'):
            for i in range(1, w*2): xx = i*8; ro[:31, xx][r[:31, xx]] = 2
            ro[8:10][r[8:10]] = 0
        elif h == 'tent': 
            for xx in range(W):
                for yy in range(31):
                    if r[yy, xx] and int((xx-W/2)/(6+yy*(W/2-6)/24)*3+9) % 2: ro[yy, xx] = 0
        elif h == 'mill': 
            for yy in range(2, 30, 4): ro[yy][r[yy]] = 2
            ro[0:2][r[0:2]] = 0
        elif h == 'book': ro[4:8][r[4:8]] = 0; ro[20:22][r[20:22]] = 2; ro[24:26][r[24:26]] = 0; ro[10:18, W//2-12:W//2+12] = 2; ro[12:16, W//2-9:W//2+9] = 0
        elif h == 'flat': ro[4:7][r[4:7]] = 0; ro[7:31, ::8] = np.where(r[7:31, ::8], 2, -1); ro[22:24][r[22:24]] = 2; c.rect(W-15, 0, 7, 6, 2); c.rect(W-14, 0, 2, 6, 0)
        elif h == 'temple':
            tri = (y < 18) & (np.abs(x-W/2+.5) < 4+y*(W/2)/17); ro[:18] = np.where(tri[:18], 0, -1); ro[18:31] = np.where(r[18:31], 0, -1); ro[18:20] = 2; ro[26:28] = 2; t2 = (y > 5) & (y < 16) & (np.abs(x-W/2+.5) < 0+(y-3)*(W/2)/17); ro[t2] = 1
        e = np.zeros_like(r); e[:31] = r[:31]; ed = e & ~(np.roll(e, 1, 1) & np.roll(e, -1, 1) & np.roll(e, 1, 0) & np.roll(e, -1, 0)); ed[:, 0] = e[:, 0]; ed[:, W-1] = e[:, W-1]; ed[0] = e[0]
        ro[(ed) & (y < 31) & (ro >= 0)] = 3; ro[30][r[30]] = 3
        if h == 'clinic': c.rect(W//2-2, 10, 4, 12, 3); c.rect(W//2-6, 14, 12, 4, 3); c.rect(W//2-1, 11, 2, 10, 0); c.rect(W//2-5, 15, 10, 2, 0)
        c.box(dx+2, 32, 12, 16, 3, 3); c.rect(dx+3, 33, 10, 15, 2); c.rect(dx+4, 34, 8, 14, 3); c.rect(dx+4, 34, 8, 1, 0)
        # corners left over show the ground: they need a palette with ground in it
        for ty in range(4):
            for tx in range(w*2):
                q = c.a[ty*8:ty*8+8, tx*8:tx*8+8]
                if (q < 0).any():
                    if (q < 0).all(): c.p[ty, tx] = 0
                    else: c.p[ty, tx] = 5; q[q == 1] = 2
                    q[q < 0] = 1
        return s.stamp('house%d%d' % (w, v), c, 'X'*w+' '+'X'*w+' '+'X'*(w//2)+'D'+'X'*(w-w//2-1))
    def gatehouse(s, emblem):
        """the way into a dungeon: 6 wide, 4 high, the Hand's face over the door"""
        c = Cv(96, 64, 4, 3); y, x = np.mgrid[0:64, 0:96]
        c.a[:] = 1; c.p[:] = 4; r = (y >= 10) | ((x > 24) & (x < 72)); c.a[~r] = -1; c.rect(0, 10, 96, 54, 1); c.rect(0, 10, 96, 3, 0); c.rect(24, 0, 48, 3, 0)
        for xx in range(4, 96, 12): c.rect(xx, 16, 2, 46, 2)
        for yy in (26, 44): c.rect(0, yy, 96, 2, 2)
        c.rect(0, 61, 96, 3, 3); c.rect(0, 10, 1, 54, 3); c.rect(95, 10, 1, 54, 3); c.rect(0, 9, 25, 1, 3); c.rect(71, 9, 25, 1, 3); c.rect(24, 0, 1, 10, 3); c.rect(71, 0, 1, 10, 3); c.rect(24, 0, 48, 1, 3)
        c.a[4:36, 32:64] = np.clip(emblem, 0, 3)[:, :]; c.box(31, 3, 34, 34, 3)
        for xx in (8, 76): c.box(xx, 30, 12, 18, 3, 3); c.rect(xx+2, 32, 8, 14, 0); c.rect(xx+2, 38, 8, 2, 3)
        c.box(38, 40, 20, 24, 3, 3); c.rect(39, 41, 18, 2, 0); c.rect(41, 44, 14, 20, 3)
        q = c.a[:8]; c.p[0:2, 0:3] = 0; c.p[0:2, 9:12] = 0; c.a[c.a < 0] = 1
        for ty in range(2):
            for tx in list(range(3))+list(range(9, 12)):
                b = c.a[ty*8:ty*8+8, tx*8:tx*8+8]
                if ty == 1: b[b == 1] = 1
        return s.stamp('gatehouse', c, 'XXXXXX XXXXXX XXXXXX XXDDXX')
    def cave(s):
        """a conduit mouth, 2 wide 2 high, both lower cells lead in"""
        c = Cv(32, 32, 5, 1); c.disc(15.5, 16, 15.5, 15.5, 2, 3); c.rect(0, 16, 32, 16, 2); c.rect(0, 16, 1, 16, 3); c.rect(31, 16, 1, 16, 3); c.disc(15.5, 18, 11, 12, 3); c.rect(5, 18, 22, 14, 3)
        for i in range(7): t = np.pi+i*np.pi/6; c.disc(15.5+13*np.cos(t), 16+13*np.sin(t), 1.2, 1.2, 0)
        c.rect(1, 20, 3, 2, 0); c.rect(28, 20, 3, 2, 0); c.dots([(11, 15), (20, 15), (12, 15), (21, 15)], 0); return s.stamp('cave', c, 'XX DD')
    def big(s):
        """one landmark per region, 4x4 cells"""
        c = Cv(64, 64, 5, 1); n = s.reg
        if n in (1, 5):       # windmill
            c.disc(31, 60, 16, 3, 3)
            for y in range(24, 60): w = 8+(y-24)//5; c.rect(31-w, y, 2*w, 1, 0); c.rect(31-w, y, 1, 1, 3); c.rect(31+w, y, 1, 1, 3); c.rect(31+w-4, y, 4, 1, 2)
            c.disc(31, 24, 10, 8, 2, 3); c.box(26, 46, 10, 14, 3, 3)
            for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                for k in range(3, 23): c.rect(31+dx*k-(0 if dx > 0 else 4), 22+dy*k, 5, 1, 0); c.dot(31+dx*k, 22+dy*k, 3); c.dot(31+dx*(k+4), 22+dy*k, 3)
            c.disc(31, 22, 3, 3, 3)
        elif n == 2:          # sleeping moon
            c.disc(31, 58, 20, 4, 3); c.disc(31, 30, 26, 26, 0, 3); c.disc(41, 24, 19, 19, 1); c.disc(41, 24, 19, 19, 1); c.rect(28, 50, 8, 9, 3); c.line(10, 32, 17, 34, 3); c.line(10, 33, 17, 35, 3); c.line(12, 44, 18, 43, 3)
        elif n == 3:          # great gear and chimneys
            for i in range(12): t = i*np.pi/6; c.disc(28+22*np.cos(t), 36+22*np.sin(t), 4.5, 4.5, 2, 3)
            c.disc(28, 36, 21, 21, 2, 3); c.disc(28, 36, 15, 15, 0, 3); c.disc(28, 36, 6, 6, 3); c.box(48, 4, 12, 58, 3, 2); c.rect(50, 5, 3, 56, 0); c.rect(48, 12, 12, 3, 3)
        elif n == 4:          # a tall cross and pump
            c.disc(31, 59, 18, 4, 3); c.box(24, 2, 16, 56, 3, 0); c.box(6, 14, 52, 16, 3, 0); c.rect(25, 13, 14, 18, 0); c.rect(28, 6, 8, 48, 2); c.rect(10, 18, 44, 8, 2)
        elif n == 6:          # wheel
            c.disc(31, 28, 27, 27, 1, 3); c.disc(31, 28, 25.5, 25.5, 1)
            for i in range(8): t = i*np.pi/4; c.line(31, 28, 31+25*np.cos(t), 28+25*np.sin(t), 2); c.disc(31+25*np.cos(t), 28+25*np.sin(t), 4, 4, 0 if i % 2 else 2, 3)
            c.disc(31, 28, 4, 4, 0, 3); c.line(31, 30, 16, 62, 3); c.line(31, 30, 46, 62, 3); c.line(32, 30, 17, 62, 3); c.line(32, 30, 47, 62, 3); c.rect(12, 61, 40, 3, 3)
        elif n == 7:          # open book
            c.disc(31, 58, 28, 4, 3); c.box(2, 14, 30, 42, 3, 0); c.box(31, 14, 30, 42, 3, 0); [c.rect(6, y, 21, 2, 2) for y in range(20, 50, 5)]; [c.rect(36, y, 21, 2, 2) for y in range(20, 50, 5)]; c.rect(30, 12, 3, 46, 3); c.rect(1, 55, 61, 4, 2)
        elif n == 8:          # scales
            c.disc(31, 59, 16, 4, 3); c.rect(29, 6, 5, 52, 3); c.rect(30, 6, 2, 52, 0); c.rect(6, 12, 51, 3, 3); c.rect(7, 12, 49, 1, 0)
            for x in (10, 52): c.line(x, 14, x-8, 38, 3); c.line(x, 14, x+8, 38, 3); c.disc(x, 40, 10, 5, 0, 3); c.rect(x-10, 36, 21, 3, 1); c.rect(x-10, 38, 21, 2, 3)
            c.disc(31, 6, 4, 4, 0, 3)
        else:                 # the eye
            c.disc(31, 32, 30, 22, 2, 3); c.disc(31, 32, 20, 18, 0, 3); c.disc(31, 32, 10, 12, 3); c.disc(28, 27, 3, 3, 0); c.rect(28, 54, 8, 9, 3)
        return s.stamp('big', c, 'XXXX XXXX XXXX XXXX' if n in (3,) else 'oooo XXXX XXXX XXXX' if 0 else 'XXXX XXXX XXXX XXXX')
def beltf(f, i):
    """moving belt: i 0,1 across, 2,3 down"""
    a = np.full((8, 8), 2, np.int8); 
    for y in range(8):
        for x in range(8):
            u, v = (x, y) if i < 2 else (y, x); k = (u-2*f-(v if v < 4 else 7-v)) % 8
            if k < 2: a[y, x] = 0
            elif k == 2: a[y, x] = 3
    return a
