"""Everything that is not open country: dungeons, houses, conduits. Also the shared list of maps."""
import random
import numpy as np
from px import Cv
from tiles import TS, Field, K, ST, pal6, blob, rtex, DASH, TUFT, liqf, beltf
from ents import E, I, FOES, BOSSES, OBJS, STAYS, FIRST_STAY, TOOLS, GUNS, CHIPS
from npcs import NPCS, NID
from world import flag, Region
import scr, back
MODE = dict(FIELD=0, SIDE=1, DUNGEON=2, INSIDE=3); NOFLAG = 0xFFFF
MAPS = {}; SHEETS = []      # sheet names in order of first use
FOE = {f[0]: f for f in FOES}; BOS = {b[0]: b for b in BOSSES}
SEEN = dict(chests={}, count={})
class Map:
    def __init__(s, name, mode, ts, m, region, mus, title='', dng=255, cond=255, lvl=0, dk=0, script=None):
        assert name not in MAPS, name; assert len(title) <= 17, title
        s.name, s.mode, s.ts, s.m, s.region, s.mus, s.title, s.dng, s.cond, s.lvl, s.dk, s.script = name, MODE[mode], ts, m, region, mus, title.upper(), dng, cond, lvl, dk, script
        s.ents = []; s.rooms = []; s.exits = []; s.patches = []; s.sheets = []; MAPS[name] = s
    @property
    def id(s): return list(MAPS).index(s.name)
    def need(s, sh):
        if sh and sh not in s.sheets: s.sheets.append(sh)
    def ent(s, x, y, spec, room=''):
        """spec: 'TYPE arg arg ?condition @flag'. A leading + means: only once the room is solved"""
        cond = 0; fl = None; t = []; rf = flag(room+'_done') if spec[0] == '+' else 0
        if rf: cond = rf
        for w in spec.lstrip('+').split():
            if w[0] == '?': c = w[1:]; cond = flag(c.lstrip('!')) | (0x8000 if c[0] == '!' else 0)
            elif w[0] == '@': fl = flag(w[1:])
            else: t.append(w)
        ty, *r = t; a = 0; arg = 0; here = '%s_%d_%d' % (s.name, x, y)
        if ty in FOE: s.need(FOE[ty][1]); a = int(r[0]) if r else 0; tt = E[ty]
        elif ty in BOS or ty.startswith('B_'): n = ty.replace('B_', ''); s.need(BOS[n][1]); n != 'WARDEN' and s.need('glove'); [s.need(q) for q in MINIONS.get(n, ())]; tt = E['B_'+n]; a = int(r[0]) if r else 0; fl = flag('dead_'+n+(r[0] if r and n == 'WARDEN' else '')) if fl is None else fl
        elif ty == 'NPC': s.need(NPCS[r[0]][0]); a = NID[r[0]] | (64 if len(r) > 2 else 0); arg = s.scr(r[1]); tt = E['NPC']
        elif ty in ('SIGN',): arg = s.scr(r[0]); tt = E[ty]
        elif ty == 'TRIG': arg = s.scr(r[0]); a = int(r[1]) if len(r) > 1 else 1; tt = E[ty]; fl = flag('t_'+r[0]) if fl is None else fl
        elif ty == 'CHEST': 
            k = r[0]; v = scr.val(k, r[1] if len(r) > 1 else 0); arg = I[k] | v << 8; tt = E[ty]; fl = flag('c_'+here) if fl is None else fl; SEEN['chests'][here] = (k, v)
        elif ty in ('KEY', 'SPARK', 'CELL', 'VOICE', 'CHIPI', 'CORE', 'CONSENT', 'RELIC', 'TIN', 'HEART', 'COIN'):
            tt = E[ty]; arg = scr.val('CHIP', r[0]) if ty == 'CHIPI' else int(r[0]) if r else 0; fl = flag('i_'+here) if fl is None and ty not in ('HEART', 'TIN', 'COIN') else fl; SEEN['chests'][here] = (dict(CHIPI='CHIP').get(ty, ty), arg)
        elif ty == 'SWITCH': tt = E[ty]; a = 1 if 'toggle' in r else 0
        elif ty == 'LAMP': tt = E[ty]
        elif ty == 'PLATE': tt = E[ty]; a = 1 if 'stay' in r else 0
        elif ty in ('BLADE', 'JET'): tt = E[ty]; a = int(r[0]); arg = int(r[1]) if len(r) > 1 else 0
        elif ty == 'PLAT': tt = E[ty]; a = int(r[0]); arg = int(r[1]) if len(r) > 1 else 0
        elif ty in ('REST', 'GOAL', 'MARK'): tt = E[ty]; a = int(r[0]) if r else 0
        elif ty == 'TRAM': tt = E[ty]; a = int(r[0])
        elif ty == 'LETTER': tt = E[ty]; s.need('letter')
        elif ty in ('JOY', 'PSW', 'BELL'): tt = E[ty]
        elif ty == 'ODD': tt = E[ty]; a = int(r[0]); arg = int(r[1]) if len(r) > 1 else 0
        else: raise SystemExit('%s: what is %s' % (s.name, spec))
        s.ents.append([x, y, tt, a, NOFLAG if fl is None else fl, arg, cond]); SEEN['count'][ty] = SEEN['count'].get(ty, 0)+1
    def scr(s, n):
        if n not in scr.SCR: raise SystemExit('%s: no script %s' % (s.name, n))
        return scr.ORDER.index(n)+1
    def exit(s, x, y, w, h, to, tx, ty, d): s.exits.append([x, y, w, h, to, tx, ty, d])
    def patch(s, f, x, y, m, m2=0): s.patches.append((f, x, y, m, m2))

# ================================================================ dungeons
DST = {
 1: dict(name='larder', pals=pal6('c8a070', ('e0c090', 'a07848', '583818'), ('e8d090', '68a040', '284818'), ('d8f0c8', '88a838', '405818'), ('f0e0b0', 'c09858', '684018'), ('f8b070', 'd05038', '802030', '301820'), ('f8e0a8', 'a86838', '402010')), top='leaf', face='brick', path='plank', liq='water', ground='flag', bush='bush', house='gable'),
 2: dict(name='dorm', pals=pal6('485080', ('6870a8', '303860', '181838'), ('8888c8', '404070', '141430'), ('a8c8f8', '3048a0', '101848'), ('c8b8d8', '7868a0', '302850'), ('b8b0f0', '6868c0', '383078', '100c30'), ('f0e8b0', '6860a0', '181438')), top='metal', face='tilewall', path='plank', liq='water', ground='flag', bush='reed', house='round'),
 3: dict(name='foundry', pals=pal6('806050', ('a88068', '604038', '281818'), ('c09078', '583830', '201010'), ('f8f080', 'f07020', '981818'), ('b0b0b0', '606068', '282830'), ('e8b058', 'b06028', '683020', '201018'), ('f0c878', '606878', '181820')), top='metal', face='brick', path='plate', liq='lava', ground='rust', bush='scrap', house='flat'),
 4: dict(name='clinic', pals=pal6('b8d8d8', ('e0f0f0', '88b0b8', '386070'), ('f8f8f8', '78a8b8', '285868'), ('f0f8f8', '58b8d0', '205890'), ('f8f0e8', 'c8b0b8', '785868'), ('f8f8f8', 'e87888', 'a83850', '381828'), ('f8f8f8', '7898b8', '283858')), top='snow', face='tilewall', path='tile', liq='water', ground='flag', bush='frost', house='clinic'),
 5: dict(name='almanac', pals=pal6('8090b0', ('a8b8d0', '586890', '283050'), ('d8d0c8', '807890', '303048'), ('f8f8f8', '88b8e0', '4070b0'), ('e8e0c8', 'a898a0', '504858'), ('f8f8f0', '78a8d8', '4068a0', '182848'), ('f8f0c0', '9878a8', '302040')), top='rock', face='marble', path='stone', liq='cloud', ground='flag', bush='bush', house='mill'),
 6: dict(name='funhouse', pals=pal6('704880', ('9868a8', '503060', '281038'), ('f8d060', 'c84070', '401040'), ('f8f8f8', '40b0c0', '105060'), ('f8f0f0', 'c878a8', '582858'), ('f8f0e8', 'e84860', '982848', '380c30'), ('f8e858', '5890c8', '201850')), top='stripe', face='curtain', path='check', liq='water', ground='confetti', bush='balloon', house='tent'),
 7: dict(name='archive', pals=pal6('a88858', ('c8a878', '806038', '402810'), ('f0d8a0', '905830', '381c10'), ('e8e8d8', '586888', '202840'), ('f8f0d8', 'b89870', '604028'), ('f0c878', 'a05838', '603028', '201418'), ('f8f8f0', '785038', '301810')), top='paper', face='shelf', path='page', liq='ink', ground='flag', bush='papers', house='book'),
 8: dict(name='assize', pals=pal6('8890a8', ('a8b0c8', '606880', '282c48'), ('f0f0f8', '7078a0', '181c40'), ('d0e8f8', '4060a8', '101848'), ('f8f8f0', 'a8a8c0', '484868'), ('f8f0c8', '4858a8', '282860', '100c28'), ('f8e078', 'b88828', '403010')), top='snow', face='marble', path='marble', liq='water', ground='flag', bush='topiary', house='temple'),
 9: dict(name='source', pals=pal6('202848', ('384870', '141c38', '080c20'), ('50d8d0', '184868', '040818'), ('f8f8f8', '5088d8', '101040'), ('b0b8e0', '606898', '141430'), ('f8f8d0', 'd0a848', '785020', '181018'), ('90f8e8', '7060c8', '101028')), top='circuit', face='rack', path='glass', liq='void', ground='grid', bush='cable', house='temple'),
}
DSETS = {}
def dset(n):
    if n not in DSETS: DSETS[n] = Field(n, DST[n])
    return DSETS[n]
SPECK = {'^': 'spike', 'o': 'block', 'B': 'crate', '"': 'bush', 'L': 'lock', 'K': 'biglock', 'D': 'gate', 'X': 'crack', 'W': 'web', 'Y': 'glass', 'Z': 'scan', 'Q': 'post', '<': 'beltl', '>': 'beltr', '{': 'beltu', '}': 'beltd', 'i': 'ice', '-': 'ledge', 'P': 'pillar', 'O': 'barrel', 'I': 'lampp', 'V': 'flower', '=': 'rug'}
MINIONS = {'BOUNTY': ('tender',), 'LULL': ('luller',), 'MERCY': ('dose',), 'JOLLY': ('jack',), 'CURATOR': ('indexer',), 'BAROM': ('dose',)}      # who the Hands call in
class Rooms:
    """a map made of 10x8 rooms: call room() for each, then done()"""
    def __init__(s, name, mode, n, ts, w=6, h=8, **k):
        s.name = name; s.n = n; s.ts = ts; s.w, s.h = w*10, h*8; s.T = [['#']*s.w for _ in range(s.h)]; s.C = [['#']*s.w for _ in range(s.h)]; s.rl = []; s.k = k; s.mode = mode; s.over = {}; s.st = {}; s.R = random.Random(name)
    def room(self, gx, gy, txt, wide=1, high=1, **k):
        s = self; w, h = wide, high; rows = txt.strip('\n').split('\n'); rows = [r.strip() for r in rows if r.strip()]; assert len(rows) == 8*h and all(len(r) == 10*w for r in rows), (s.name, gx, gy, [len(r) for r in rows])
        for c in k:
            if len(c) == 1 and (c in SPECK or c in 'SlpqR#.~_:') and s.mode == 'DUNGEON': raise SystemExit('%s %d,%d: the letter %s already means something' % (s.name, gx, gy, c))
        flat = ''.join(rows)
        for c in k:
            if len(c) == 1 and c not in flat: raise SystemExit('%s %d,%d: %s is not on the plan' % (s.name, gx, gy, c))
        for y, r in enumerate(rows):
            for x, c in enumerate(r): s.C[gy*8+y][gx*10+x] = c
        s.rl.append((gx, gy, w, h, k)); return s
    def done(s):
        f = s.ts; W, H = s.w, s.h; C = s.C
        def t(c): return c if c in '#~_:' else ('#' if c in 'X' and 0 else '.')
        T = [[t(C[y][x]) for x in range(W)] for y in range(H)]; same = lambda y, x, c: not (0 <= y < H and 0 <= x < W) or T[y][x] in c or (c == '#' and C[y][x] in 'XLKDZ' and 0)
        nb = lambda x, y, c: [[same(y+j, x+i, c) for i in (-1, 0, 1)] for j in (-1, 0, 1)]; m = np.zeros((H, W), int)
        for y in range(H):
            for x in range(W):
                c = T[y][x]; v = s.R.choice((1, 1, 1, 2, 3)); w = [y > 0 and T[y-1][x] == '#', x > 0 and T[y][x-1] == '#', y > 0 and x > 0 and T[y-1][x-1] == '#']
                m[y, x] = (f.shade(*w) if any(w) else f.floor(v)) if c == '.' else f.land(nb(x, y, c), c, x, y)
        M = Map(s.name, s.mode, f, m, s.n, **s.k); s.map = M
        for gx, gy, w, h, k in s.rl:
            key = '%s_%d%d' % (s.name, gx, gy); X, Y = gx*10, gy*8
            cond = 1 if k.get('kill') else 2 if k.get('allon') else 3 if k.get('on') else 0; fl = NOFLAG
            if cond in (1, 2): fl = flag(key+'_done')
            if cond == 3: fl = flag(k['on'])
            M.rooms.append([X, Y, w*10, h*8, cond, (1 if k.get('lock') else 0) | (2 if k.get('dark') else 0) | (4 if k.get('boss') else 0), fl]); rn = len(M.rooms)-1
            for y in range(Y, Y+h*8):
                for x in range(X, X+w*10):
                    c = C[y][x]
                    if c in '#~_:.': continue
                    if c in SPECK:
                        m[y, x] = f.spec(SPECK[c])
                        if c == 'D':
                            if k.get('gate'): M.patch(flag(k['gate']), x, y, f.plain)
                            else: m[y, x] = f.plain; M.patch(0x4000 | rn, x, y, f.spec('gate'), f.plain)
                        elif c in 'LKXWZ':      # neighbours of the same kind open together, across the room border too
                            a = (x, y)
                            for q in ((x-1, y), (x, y-1), (x-1, y-1), (x+1, y), (x, y+1)):
                                if q in s.over: a = s.over[q]; break
                            s.over[(x, y)] = a; M.patch(flag('%s_%s_%d_%d' % (s.name, c, *a)), x, y, f.plain)
                        continue
                    if c == 'S': m[y, x] = f.spec('stair'); s.st.setdefault((gx, gy), []).append((x, y)); continue
                    if c == 'l': M.ent(x, y, 'LAMP'); continue
                    if c == 'p': M.ent(x, y, 'PLATE'); continue
                    if c == 'q': M.ent(x, y, 'PLATE stay'); continue
                    if c == 'R': M.ent(x, y, 'REST'); continue
                    if c not in k: raise SystemExit('%s: %s means nothing' % (key, c))
                    for sp in ([k[c]] if isinstance(k[c], str) else k[c]): M.ent(x, y, sp, key)
        return M
    def way(s, room, to, x, y, d):
        """the stairs of one room lead somewhere"""
        q = s.st[room]; xs = [a for a, _ in q]; ys = [b for _, b in q]; s.map.exits.append([min(xs), min(ys), max(xs)-min(xs)+1, max(ys)-min(ys)+1, to, x, y, d])

# ================================================================ inside houses
IST = dict(name='inside', pals=pal6('d8a868', ('e8c088', 'b88848', '684020'), ('f8f0d8', 'c8a078', '583020'), ('d8f0f8', '58a0d8', '284878'), ('f0d0b0', 'a86850', '502828'), ('f8d0a0', 'c04838', '782030', '301018'), ('f8f0e0', '98683c', '402418')), top='metal', face='tilewall', path='plank', liq='water', ground='flag', bush='bush', house='gable')
IPAL = {1: None, 2: ('687098', ('8088b0', '505880', '202848'), ('b8b8d8', '606898', '181c40')), 3: ('a08070', ('b89888', '806050', '382420'), ('d0b0a0', '786058', '281818')), 4: ('c8dce0', ('e8f4f8', 'a0b8c8', '405870'), ('f8f8f8', '98b8c8', '305060')), 5: ('b8b098', ('d0c8b0', '908868', '484030'), ('f0ece0', 'a098a8', '383048')), 6: ('e0a8b0', ('f0c8d0', 'c08090', '703050'), ('f8f0c0', 'd87898', '582048')), 7: ('d0b080', ('e0c8a0', 'a88850', '583818'), ('f0e0b8', 'a07040', '401c10')), 8: ('b0b8c8', ('d0d8e0', '8890a8', '383c60'), ('f8f8f8', '9098b8', '20244c')), 9: ('404870', ('5868a0', '283058', '0c1030'), ('80e8e0', '386080', '081028'))}
ISETS = {}
class Inside(Field):
    def __init__(s, n):
        st = dict(IST); p = [list(x) for x in st['pals']]
        if IPAL[n]:
            g, a, b = IPAL[n]
            for i in (0, 1, 2, 3, 5): p[i][1] = g
            p[0][0], p[0][2], p[0][3] = a; p[1][0], p[1][2], p[1][3] = b
        st['pals'] = p; st['name'] = 'inside%d' % n; Field.__init__(s, n, st)
        w = np.zeros((16, 16), np.int8); w[0] = 3; w[1:3] = 2; w[10] = 2; w[11:15] = 2; w[15] = 3; w[11:15, ::4] = 3; s.fac = w; t = np.full((16, 16), 3, np.int8); s.top = t; s.g = [s.board(v) for v in range(4)]; s.plain = s.cell(s.g[0], 0)
    def board(s, v): a = np.full((16, 16), 1, np.int8); a[3::4] = 2; a[0:3, (v*5+3) % 16] = 2; a[4:7, (v*7+9) % 16] = 2; a[8:11, (v*3+1) % 16] = 2; a[12:15, (v*9+6) % 16] = 2; return a
    def furn(s, k):
        """returns rows of cells"""
        c = None
        if k == 'bed': c = Cv(16, 32, 4, 1); c.p[:] = 4; c.box(1, 2, 14, 29, 3, 1); c.rect(2, 3, 12, 8, 0); c.box(3, 4, 10, 6, 2); c.rect(2, 12, 12, 2, 0); c.rect(2, 26, 12, 4, 2); q = 'X X'
        elif k == 'table': c = Cv(32, 16, 5, 1); c.box(1, 2, 30, 9, 3, 2); c.rect(2, 3, 28, 2, 0); c.rect(3, 11, 3, 5, 3); c.rect(26, 11, 3, 5, 3); c.box(12, 1, 8, 5, 3, 0); q = 'XX'
        elif k == 'shelf': 
            c = Cv(32, 16, 5, 2); c.box(0, 0, 32, 16, 3, 3); r = random.Random(5)
            for y in (1, 8):
                for x in range(1, 30, 3): h = r.randrange(4, 7); c.rect(x, y+6-h, 2, h, r.choice((0, 2, 1)))
                c.rect(1, y+6, 30, 1, 2)
            q = 'XX'
        elif k == 'stove': c = Cv(16, 16, 5, 1); c.box(0, 0, 16, 16, 3, 2); c.rect(1, 1, 14, 3, 0); c.disc(4.5, 2, 2, 1.4, 3); c.disc(11, 2, 2, 1.4, 3); c.box(3, 7, 10, 6, 3, 0); q = 'X'
        elif k == 'plant': c = Cv(16, 16, 5, 1); c.disc(7.5, 5, 6, 5, 2, 3); c.disc(5, 4, 2, 2, 0); c.box(4, 9, 8, 7, 3, 0); q = 'X'
        elif k == 'chair': c = Cv(16, 16, 5, 1); c.box(3, 1, 10, 7, 3, 0); c.box(3, 8, 10, 4, 3, 2); c.rect(3, 12, 2, 4, 3); c.rect(11, 12, 2, 4, 3); q = '.'
        elif k == 'rug': c = Cv(48, 32, 4, 1); c.p[:] = 4; c.box(0, 0, 48, 32, 3, 1); c.box(3, 3, 42, 26, 0); c.box(6, 6, 36, 20, 2, 2); c.box(18, 10, 12, 12, 0); q = '... ...'
        elif k == 'counter': c = Cv(16, 16, 5, 1); c.rect(0, 2, 16, 14, 2); c.rect(0, 2, 16, 4, 0); c.rect(0, 1, 16, 1, 3); c.rect(0, 6, 16, 1, 3); c.rect(0, 15, 16, 1, 3); c.rect(7, 8, 1, 7, 3); q = 'X'
        elif k == 'window': c = Cv(16, 16, 1, 0); c.a[:] = s.fac; c.p[:] = 1; c.box(3, 1, 10, 9, 3, 0); c.rect(7, 1, 2, 9, 3); c.rect(4, 5, 8, 1, 2); q = 'X'
        elif k == 'pod': c = Cv(16, 32, 5, 1); c.disc(7.5, 16, 7.5, 15, 2, 3); c.disc(7.5, 13, 5, 9, 0, 3); c.disc(7.5, 10, 2.5, 3, 3); c.rect(5, 14, 5, 6, 3); c.rect(4, 26, 8, 2, 3); q = 'X X'
        elif k == 'rack': c = Cv(16, 16, 5, 3); c.rect(1, 1, 14, 3, 2); c.rect(1, 6, 14, 3, 2); c.rect(1, 11, 14, 3, 2); c.dots([(3, 2), (5, 2), (3, 7), (9, 7), (3, 12), (12, 12)], 0); q = 'X'
        return s.stamp('f_'+k, c, q)
def iset(n):
    if n not in ISETS: ISETS[n] = Inside(n)
    return ISETS[n]
FURN = {'b': 'bed', 't': 'table', 'h': 'shelf', 'v': 'stove', 'y': 'plant', 'u': 'chair', 'r': 'rug', 'n': 'counter', 'w': 'window', 'z': 'pod', 'k': 'rack'}
class House(Rooms):
    """rooms with furniture. Small letters bthvyurnwzk are furniture (top left corner); capitals A-J are people and things; S is the way out"""
    def done(s):
        f = s.ts; W, H = s.w, s.h; C = s.C; T = [['#' if C[y][x] in '#w' else '~' if C[y][x] == '~' else '.' for x in range(W)] for y in range(H)]
        same = lambda y, x, c: not (0 <= y < H and 0 <= x < W) or T[y][x] == c; nb = lambda x, y, c: [[same(y+j, x+i, c) for i in (-1, 0, 1)] for j in (-1, 0, 1)]; m = np.zeros((H, W), int)
        for y in range(H):
            for x in range(W): m[y, x] = f.floor((x*3+y) % 4) if T[y][x] == '.' else f.land(nb(x, y, T[y][x]), T[y][x], x, y)
        M = Map(s.name, 'INSIDE', f, m, s.n, **s.k); s.map = M; s.exitat = {}
        for gx, gy, w, h, k in s.rl:
            X, Y = gx*10, gy*8; M.rooms.append([X, Y, w*10, h*8, 0, 2 if k.get('dark') else 0, NOFLAG])
            for y in range(Y, Y+h*8):
                for x in range(X, X+w*10):
                    c = C[y][x]
                    if c in '#.~': continue
                    if c in FURN:
                        q = f.furn(FURN[c])
                        if len(q[0]) == 2 and x+1 == X+w*10-1:      # it would stick through the wall
                            if C[y][x-1] == '.' and (C[y][x-2] not in FURN or len(f.furn(FURN[C[y][x-2]])[0]) == 1): x -= 1
                            else: q = f.furn('rack' if c == 'h' else 'stove')
                        for j, row in enumerate(q):
                            for i, v in enumerate(row): m[y+j, x+i] = v
                    elif c == 'S': m[y, x] = f.spec('stair'); s.exitat.setdefault((gx, gy), []).append((x, y))
                    elif c in 'XWZLY': m[y, x] = f.spec(SPECK[c]); c != 'Y' and M.patch(flag('%s_%s_%d_%d' % (s.name, c, gx, gy)), x, y, f.plain)
                    elif c in k:
                        for sp in ([k[c]] if isinstance(k[c], str) else k[c]): M.ent(x, y, sp, '%s_%d%d' % (s.name, gx, gy))
                    elif c in '^oQi~': m[y, x] = f.spec(SPECK[c])
                    else: raise SystemExit('%s %d,%d: %s means nothing' % (s.name, gx, gy, c))
        return M

# ================================================================ conduits
def coin(f):
    """a coin turning round: 0 from the front, 1 and 3 half turned, 2 from the side"""
    c = Cv(16, 16, 4, 1); r = (5.6, 4.2, 1.6, 4.2)[f]; c.disc(7.5, 7.5, r, 6.4, 2, 3)
    if f == 2: c.rect(7, 3, 1, 9, 0)
    else: c.rect(7 if f == 0 else 6 if f == 1 else 8, 4, 2, 8, 3); c.rect((4, 5, 0, 5)[f], 4, 1, 6, 0); f == 0 and c.dots([(5, 3), (6, 3)], 0)
    return c.a.astype(np.int8)
def brick():
    c = Cv(16, 16, 4, 2); c.rect(0, 0, 16, 1, 0); c.rect(0, 8, 16, 1, 0); c.rect(0, 7, 16, 1, 3); c.rect(0, 15, 16, 1, 3); c.rect(7, 0, 1, 8, 3); c.rect(3, 8, 1, 8, 3); c.rect(11, 8, 1, 8, 3); return c.a.astype(np.int8)
class Side(TS):
    room = 112
    def __init__(s, n):
        a = ST[n if n < 10 else 1]; hx = lambda h, k: ''.join('%02x' % max(0, min(255, int(int(h[i:i+2], 16)*k))) for i in (0, 2, 4)); g = a['pals']; air = {1: '183848', 2: '181838', 3: '381c20', 4: '386078', 5: '5888c0', 6: '482058', 7: '483020', 8: '283058', 9: '0c1028', 10: '203830'}[n]; s.n = n; s.air = air
        body = {1: ('a0d850', '806038', '302018'), 2: ('98a8d8', '485890', '10143c'), 3: ('e8a860', '885038', '200c10'), 4: ('f8f8f8', '88b0c8', '204058'), 5: ('c0e890', '907860', '302838'), 6: ('f8d858', 'c84878', '300c38'), 7: ('f0d8a0', '906038', '201008'), 8: ('f8f0d0', '7880b0', '14183c'), 9: ('70f0e0', '384880', '04081c'), 10: ('88b0a0', '2c4c40', 'f0f0e0')}[n]
        TS.__init__(s, 'side%d' % n, [list(back.PALS[n]), [body[0], air, body[1], body[2]], [g[2][0], air, g[2][2], g[2][3]], ['f8e8b8', air, 'b87840', '381c10'], ['f8f0a0', air, 'e8a830', '602808'], ['f8f8f8', air, '98a0b8', '202038']])
        if n == 10: s.pals[2] = ['b0d8f8', air, '5088b8', 'e8f8f8']; s.pals[3] = ['f8e8a0', air, 'e09050', 'f8d8b0']; s.pals[5] = ['f8f8f8', air, 'f08098', 'f8f8f8']
        for f in range(4):
            l = liqf(a['liq'] if a['liq'] in ('lava', 'water', 'ink') else 'water', f)
            for i in range(4): s.anim[i][f] = l[(i >> 1)*8:(i >> 1)*8+8, (i & 1)*8:(i & 1)*8+8]; s.anim[4+i][f] = beltf(f, i)
        for i in range(16): s.raw([s.far(i & 3, i >> 2, q) for q in range(4)], 'FLOOR')      # cells 0-15: the picture behind, by place. A hole in the map is filled the same way (set_cell)
        co = [coin(f) for f in range(4)]; br = brick(); cut = lambda a, i: a[(i >> 1)*8:(i >> 1)*8+8, (i & 1)*8:(i & 1)*8+8]
        s.gold = [[cut(co[f], i) for f in range(4)] for i in range(4)]+[[cut(br, i)]*4+[cut(co[f], i) for f in range(4)] for i in range(4)]
        s.far_bank = 48+n if n < 10 else 80; s.plain = 0; s.lava = a['liq'] == 'lava'; assert s.raw([(-9-i, 4) for i in range(4)], 'COIN', 0) == 16 and s.raw([(-13-i, 4) for i in range(4)], 'BRICK', 0) == 17      # the engine knows these two by number
        s.body = {1: 'dirt', 2: 'tile', 3: 'brick', 4: 'tile', 5: 'rock', 6: 'check', 7: 'book', 8: 'tile', 9: 'wire', 10: 'chalk'}[n]
    @staticmethod
    def far(cx, cy, q): return -100-((cx*2+(q & 1))*8+cy*2+(q >> 1)), 0
    def bg(s, x, y, h): return (y & 3) << 2 | (x & 3)
    def place(s, m, x, y):
        """the same cell with every empty corner turned into a piece of the picture behind it"""
        air = s.t.get(np.ones((8, 8), np.int8).tobytes()); q = s.ml[m]
        if air is None or not any(t == air and (p & 7) != 4 for t, p in q): return m
        n = [s.far(x & 3, y & 3, i) if t == air and (p & 7) != 4 else (t, p) for i, (t, p) in enumerate(q)]; key = (tuple(n), s.kind[m], s.und[m])
        if key not in s.m: s.m[key] = len(s.ml); s.ml.append(n); s.kind.append(s.kind[m]); s.und.append(s.und[m])
        return s.m[key]
    def ground(s, nb):
        m, d = blob(nb, 0, 3); b = np.full((16, 16), 2, np.int8)
        if s.body == 'dirt': b = rtex(5, 7, (3, 3), 2, shapes=TUFT)
        elif s.body == 'brick': b[7] = 3; b[15] = 3; b[0:7, 7] = 3; b[8:15, 15] = 3
        elif s.body == 'tile': b[15] = 3; b[:, 15] = 3; b[2, 2:6] = 0; b[2:6, 2] = 0
        elif s.body == 'rock': b = rtex(8, 8, (3, 3), 2, shapes=DASH)
        elif s.body == 'check': b[0:8, 0:8] = 3; b[8:, 8:] = 3
        elif s.body == 'book': b[3::4] = 3; b[:, 7] = 3; b[1, 1:6] = 0; b[9, 9:14] = 0
        elif s.body == 'wire': b[:] = 3; b[4, :] = 2; b[4:12, 6] = 2; b[11, 6:] = 2; b[3:6, 5:8] = 0
        elif s.body == 'chalk': yy, xx = np.mgrid[0:16, 0:16]; b = np.where((xx+yy) % 8 == 0, 0, 2); b[(yy*7+xx*3) % 11 == 0] = 2; a = np.where(m, b, 1); a[m & (d < 1.5)] = 3; return s.cell(a, 1, 'WALL')      # a white line round it, and scribbled full
        a = np.where(m, b, 1); a[m & (d < 1.5)] = 3
        if not nb[0][1]: yy = np.mgrid[0:16, 0:16][0]; a[m & (yy >= 1) & (yy < 4) & (d >= 1.5)] = 0; a[4][m[4]] = 3
        return s.cell(a, 1, 'WALL')
    def spec(s, k):
        c = Cv(16, 16, 5, 1); a = c.a; u = s.plain
        if k == 'thru': c.rect(0, 0, 16, 6, 2); c.rect(0, 0, 16, 2, 0); c.rect(0, 5, 16, 1, 3); c.dots([(2, 3), (13, 3), (2, 7), (13, 7), (3, 8), (12, 8)], 3); return s.cell(a, 3, 'THRU')
        if k == 'ladder': c.rect(2, 0, 2, 16, 0); c.rect(12, 0, 2, 16, 0); c.rect(4, 0, 1, 16, 3); c.rect(14, 0, 1, 16, 3); [c.rect(4, y, 8, 2, 2) for y in (2, 7, 12)]; return s.cell(a, 3, 'LADDER')
        if k == 'laddert': c.rect(0, 0, 16, 3, 0); c.rect(0, 3, 16, 1, 3); c.rect(2, 4, 2, 12, 0); c.rect(12, 4, 2, 12, 0); [c.rect(4, y, 8, 2, 2) for y in (7, 12)]; return s.cell(a, 3, 'LADDER')
        if k == 'spike':
            for x in (0, 8):
                for j in range(9): w = 1+j*3//8; c.rect(x+4-w, 7+j, 2*w, 1, 2); c.dot(x+4-w, 7+j, 0); c.dot(x+3+w, 7+j, 3)
            return s.cell(a, 5, 'SPIKE')
        if k == 'spiked': b = s.ml[s.spec('spike')]; q = [(b[2][0], b[2][1] ^ 0x40), (b[3][0], b[3][1] ^ 0x40), (b[0][0], b[0][1] ^ 0x40), (b[1][0], b[1][1] ^ 0x40)]; return s.raw(q, 'SPIKE')
        if k == 'brick': return 17
        if k == 'pole': c.rect(7, 0, 3, 16, 2); c.rect(7, 0, 1, 16, 0); c.rect(9, 0, 1, 16, 3); return s.cell(a, 5)
        if k == 'polet': c.rect(7, 5, 3, 11, 2); c.rect(7, 5, 1, 11, 0); c.rect(9, 5, 1, 11, 3); c.disc(8, 3, 2.6, 2.6, 0, 3); c.rect(0, 8, 7, 2, 2); c.rect(0, 10, 7, 1, 3); return s.cell(a, 5)
        if k in ('poletr', 'armr'): b = s.ml[s.spec('polet' if k == 'poletr' else 'arml')]; return s.raw([(b[i][0], b[i][1] ^ 0x20) for i in (1, 0, 3, 2)], 'FLOOR')
        if k == 'arml': c.rect(6, 8, 10, 2, 2); c.rect(6, 10, 10, 1, 3); c.rect(7, 11, 2, 5, 3); return s.cell(a, 5)
        if k == 'used': c.box(0, 0, 16, 16, 3, 2); c.dots([(2, 2), (13, 2), (2, 13), (13, 13)], 3); return s.cell(a, 5, 'WALL')
        if k == 'qblock': c.box(0, 0, 16, 16, 3, 2); c.rect(1, 1, 14, 1, 0); c.rect(1, 1, 1, 14, 0); c.art(4, 3, '.3333.. 33..33. 33..33. ...33.. ..33... ....... ..33... ..33...'); return s.cell(a, 4, 'QBLOCK', s.spec('used'))
        if k == 'spring': c.rect(1, 3, 14, 3, 0); c.rect(1, 6, 14, 1, 3); [c.line(3, y, 12, y+2, 2) for y in (7, 10)]; [c.line(12, y, 3, y+2, 3) for y in (8, 11)]; c.rect(0, 14, 16, 2, 3); return s.cell(a, 5, 'SPRING')
        if k == 'ice': c.rect(0, 0, 16, 16, 2); c.rect(0, 0, 16, 3, 0); c.line(3, 12, 9, 6, 0); c.line(8, 13, 12, 9, 0); c.rect(0, 15, 16, 1, 3); return s.cell(a, 2, 'ICE')
        if k == 'crate': c.box(0, 0, 16, 16, 3, 2); c.rect(1, 1, 14, 2, 0); c.line(3, 4, 12, 12, 0); c.line(12, 4, 3, 12, 0); return s.cell(a, 3, 'CRATE', u)
        if k == 'glass': c.rect(0, 0, 16, 16, 0); c.box(0, 0, 16, 16, 3); c.line(3, 9, 9, 3, 2); c.line(4, 12, 12, 4, 2); return s.cell(a, 5, 'GLASS')
        if k == 'crack': c.box(0, 0, 16, 16, 3, 2); c.line(8, 0, 6, 6, 3); c.line(6, 6, 10, 10, 3); c.line(10, 10, 7, 15, 3); c.line(10, 10, 14, 8, 3); c.line(6, 6, 2, 8, 3); return s.cell(a, 1, 'CRACK', u)
        if k == 'web':
            for i in range(16): c.dots([(i, i), (15-i, i), (i, 7), (7, i)], 0)
            c.box(2, 2, 12, 12, 0); c.box(5, 5, 6, 6, 0); return s.cell(a, 5, 'WEB', u)
        if k == 'post': c.disc(7.5, 7.5, 6, 6, 2, 3); c.disc(7.5, 7.5, 3, 3, 0, 3); c.rect(7, 0, 2, 3, 3); return s.cell(a, 5, 'POST')
        if k == 'lock': c.box(0, 0, 16, 16, 3, 2); c.rect(1, 1, 14, 1, 0); c.box(4, 6, 8, 7, 3, 0); c.rect(7, 8, 2, 3, 3); c.box(5, 3, 6, 4, 3); return s.cell(a, 4, 'LOCK', u)
        if k in ('beltl', 'beltr'): fl = 0x20 if k == 'beltl' else 0; return s.raw([(-5, 5 | fl), (-5, 5 | fl), s.tq(np.full((8, 8), 3, np.int8), 5), s.tq(np.full((8, 8), 3, np.int8), 5)], 'CONVL' if fl else 'CONVR')
        if k == 'door': c.rect(0, 0, 16, 16, 3); c.rect(3, 0, 1, 16, 2); c.rect(12, 0, 1, 16, 2); return s.cell(a, 5, 'WARP')
        if k == 'arrow': c.rect(2, 6, 7, 4, 0); [c.rect(9+i, 3+i, 1, 10-2*i, 0) for i in range(5)]; return s.cell(a, 5)
        raise KeyError(k)
    def tq(s, a, p): t, f = s.tile(a); return (t, p | f)
    def raw(s, q, kind, under=None):
        key = (tuple(q), kind, under)
        if key not in s.m: s.m[key] = len(s.ml); s.ml.append(q); s.kind.append(K[kind]); s.und.append(s.m[key] if under is None else under)
        return s.m[key]
    def water(s, top):
        a = liqf('water', 0)
        if top: a[0:2] = 1; a[2] = 0; a[3] = 2
        return s.cell(a, 2, 'HAZ' if s.lava else 'WATER', s.spec('ice'), {2: 2, 3: 3} if top else {0: 0, 1: 1, 2: 2, 3: 3})
SSETS = {}
def sset(n):
    if n not in SSETS: SSETS[n] = Side(n)
    return SSETS[n]
SK = {'=': 'thru', '^': 'spike', 'w': 'spiked', 'B': 'brick', '?': 'qblock', 'S': 'spring', 'i': 'ice', 'C': 'crate', 'Y': 'glass', 'X': 'crack', 'W': 'web', 'Q': 'post', 'L': 'lock', '<': 'beltl', '>': 'beltr', 'A': 'arrow'}
SE = {'*': 'SPARK', 'm': 'PLAT 0 64', 'M': 'PLAT 0 96', 'v': 'PLAT 1 56', 'f': 'PLAT 2', 'b': 'BLADE 0 6', 'd': 'BLADE 1 6', 'j': 'JET 0 0', 'J': 'JET 1 4', 'o': 'COIN', 'h': 'HEART', 'k': 'KEY',
      't': 'TENDER', 'z': 'BUZZER', 's': 'SENTRY', 'u': 'USHER', 'r': 'ROLLER', 'p': 'SPITTER', 'x': 'TICK', 'l': 'LULLER', 'e': 'WELDER', 'n': 'NURSE', 'g': 'DOSE', 'c': 'BOLTER', 'y': 'JACK', 'q': 'INDEXER', 'G': 'GAVEL', 'a': 'BAILIFF', 'E': 'GAZE', 'H': None, 'N': 'HOPPER', 'P': 'PRICKLE', '(': 'CANNON 0', ')': 'CANNON 1', 'T': 'PISTON', 'F': 'LEAPER'}
def toys(cid, joy=False, button=(), extra=(), stars=()):
    """coins along the proved way through (tools/coins.py), a bell at both ends, maybe the star, maybe the button that turns bricks into coins"""
    import coins
    rows, tools, dk, ends = CONDS[cid]; M = MAPS['c%d' % cid]; r = coins.of(cid, rows, tools, dk, ends, joy, tuple(extra))
    for x, y in r['coins']: assert rows[y][x] == '.'; M.m[y, x] = 16
    for (x, y), d in zip(ends, (1, -1)):
        for i in range(5): M.m[y-i, x+3*d] = M.ts.place(M.ts.spec('pole' if i < 4 else 'polet' if d < 0 else 'poletr'), x+3*d, y-i)
        M.m[y-4, x+4*d] = M.ts.place(M.ts.spec('arml' if d < 0 else 'armr'), x+4*d, y-4); M.ent(x+4*d, y-3, 'BELL')
    if r['joy']: M.ent(*r['joy'], 'JOY')
    for x, y in stars: M.m[y, x] = M.ts.bg(x, y, 0); M.ent(x, y, 'JOY')
    for x, y in button: assert rows[y][x] == '.' and rows[y+1][x] in '#=', (cid, x, y); M.m[y, x] = M.ts.bg(x, y, 0); M.ent(x, y, 'PSW')
CONDS = {}      # id -> (rows, tools Wren has by then, wind and dark bits, ends), for tools/prove.py
TOOLS_AT = {1: 0, 2: 1, 3: 3, 4: 7, 5: 15, 6: 31, 7: 63, 8: 127, 9: 255}
def conduit(cid, n, rows, dk=0, lvl=0, tools=None, mus='CONDUIT', title='', chest=None, region=None):
    """rows: text, all the same length. H ladder, # ground, ~ water; the left and right edge open where the row above the ground is free"""
    ts = sset(n); H = len(rows); W = len(rows[0]); assert W <= 256 and H <= 16 and all(len(r) == W for r in rows), (cid, W, H, set(map(len, rows))); m = np.zeros((H, W), int)
    solid = lambda y, x: not (0 <= x < W) or y >= H or (y >= 0 and rows[y][x] == '#')
    M = Map('c%d' % cid, 'SIDE', ts, m, region or n, mus, title, cond=cid, lvl=lvl, dk=dk)
    for y in range(H):
        for x in range(W):
            c = rows[y][x]; m[y, x] = ts.bg(x, y, H)
            if c == '#': m[y, x] = ts.ground([[solid(y+j, x+i) for i in (-1, 0, 1)] for j in (-1, 0, 1)])
            elif c in '~%': m[y, x] = ts.water(rows[y-1][x] not in '~%')      # % : meant to be frozen
            elif c == 'H': m[y, x] = ts.spec('ladder' if rows[y-1][x] == 'H' else 'laddert')
            elif c in SK:
                m[y, x] = ts.spec(SK[c])
                if c in 'L': M.patch(flag('c%d_L%d' % (cid, x)), x, y, ts.bg(1, 1, H))
            elif c == '$': M.ent(x, y, 'CHEST '+chest)
            elif c in '. ': pass
            elif c in SE: M.ent(x, y, SE[c])
            else: raise SystemExit('c%d: %s at %d,%d' % (cid, c, x, y))
    for x in (0, W-1):
        for y in range(H-1):
            if rows[y][x] != '#' and rows[y+1][x] == '#': m[y, x] = ts.spec('door'); m[y-1, x] = ts.spec('door'); M.ends = getattr(M, 'ends', [])+[(x, y)]; break
    for y in range(H):
        for x in range(W): m[y, x] = ts.place(m[y, x], x, y)
    assert len(M.ends) == 2, cid; CONDS[cid] = (rows, TOOLS_AT[n] if tools is None else tools, dk, M.ends); return M
