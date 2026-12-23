"""Where the coins lie in the side stages. They follow the way tools/sim.c found through a stage, so a row of coins is always a jump that works:
along the ground, over every gap, and up to whatever is hidden. Finding the ways takes a while, so the result is kept in coins.json
and only worked out again when a stage changes.   python3 tools/coins.py [show] [n ...]"""
import hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, 'coins.json'); RULES = 5
FOES = 'tzsurpxlengcyqGaENPF'
def load(): return json.load(open(FILE)) if os.path.exists(FILE) else {}
def key(rows, tools, dk, joy, extra=()): return hashlib.sha1(repr((RULES, rows, tools, dk, joy)+((extra,) if extra else ())).encode()).hexdigest()[:16]
def body(x, y): return x >> 8, (y-110) >> 8
def ways(rows, tools, dk, start, targets):
    """the way to every target: [(x, y, 1 ground / 0 air / 2 ladder or line)] each five frames"""
    import prove, subprocess
    os.environ['TRACE'] = '1'; best = {}
    for w in ('22', '40', '0'):
        W, H = len(rows[0]), len(rows); keep = '#=^wB?SiCYXWQL<>H~'; g = [''.join(c if c in keep else '.' for c in r) for r in rows]
        p = [(x, y)+prove.PL[c] for y, r in enumerate(rows) for x, c in enumerate(r) if c in prove.PL]
        t = '%d %d %d %d\n%s\n%d\n%s\n%d\n%s\n%d %d %d\n' % (W, H, tools, dk, '\n'.join(g), len(p), '\n'.join('%d %d %d %d' % q for q in p), len(targets), '\n'.join('%d %d' % q for q in targets), *start)
        r = subprocess.run([prove.SIM], env={**os.environ, 'WIN': w}, input=t, capture_output=True, text=True)
        for l in r.stdout.split('\n'):
            if l.startswith('T'): v = list(map(int, l[1:].split())); best.setdefault(v[0], [tuple(v[i:i+3]) for i in range(1, len(v), 3)])
        if len(best) == len(targets): break
    return best
def fine(tr):
    """every frame, straight lines between the known places"""
    o = []
    for (x0, y0, g0), (x1, y1, g1) in zip(tr, tr[1:]):
        for i in range(5): o.append((x0+(x1-x0)*i//5, y0+(y1-y0)*i//5, g0 if g0 == g1 else 0))
    return o+[tr[-1]]
def jumps(tr):
    """the stretches in the air: lists of cells, one per column"""
    out = []; cur = None
    for x, y, g in fine(tr)+[(0, 0, 1)]:
        if g == 0: cur = cur or []; cur.append((x, y))
        elif cur: out.append(cur); cur = None
    r = []
    for j in out:
        cols = {}
        for x, y in j: c, w = body(x, y); mid = abs((x & 255)-128); (c not in cols or mid < cols[c][0]) and cols.__setitem__(c, (mid, w))
        r.append([(c, cols[c][1]) for c in sorted(cols, reverse=j[0][0] > j[-1][0])])
    return r
def clear(rows, tools):
    """what is in the way but will be opened by the time somebody runs through"""
    return [''.join('.' if (c == 'X' and tools & 4) or (c == 'W' and tools & 2) or c in 'LC' else ('i' if tools & 8 else '~') if c == '%' else c for c in r) for r in rows]
def lay(rows, tools, dk, ends, joy=False, extra=()):
    """-> dict: coins [(x, y)], joy (x, y) or None. extra: coins somebody has thought about already"""
    a, b = ends; W, H = len(rows[0]), len(rows); cl = clear(rows, tools); pr = [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c in '*$']
    w = ways(cl, tools, dk, (a[0]+1, a[1], 1), [b]+pr); assert 0 in w; main = w[0]; got = {}
    free = lambda x, y: 1 < x < W-2 and 0 < y < H-1 and rows[y][x] == '.' and cl[y][x] == '.'
    def put(x, y, why): free(x, y) and got.setdefault((x, y), why)
    near = lambda x, y, r: any((x+i, y+j) in got for i in range(-r, r+1) for j in range(-2, 3))
    for x, y in extra: put(x, y, 'own')
    def idle(j):
        """a hop on flat ground, over nothing: only the search's way of killing time"""
        (x0, y0), (x1, y1) = j[0], j[-1]; y0 = max(y0, y1); return all(y0+1 < H and rows[y0+1][x] in '#=B?iS' and rows[y0][x] in '.o*'+FOES for x in range(max(0, min(x0, x1)), min(W, max(x0, x1)+1)))
    arcs = []
    for j in jumps(main):
        if len(j) < 2: continue
        rise = max(y for x, y in j)-min(y for x, y in j)
        if len(j) == 2 and not rise or idle(j): continue
        arcs.append(j)
        for x, y in j: put(x, y, 'jump')
    # up to every spark and chest: the last jump before it, and what is on the way there
    for i, (tx, ty) in enumerate(pr):
        if i+1 in w:
            js = [j for j in jumps(w[i+1]) if abs(j[-1][0]-tx) < 14]
            for x, y in [q for j in js[-2:] for q in j]:
                if (x, y) != (tx, ty) and not near(x, y, 0): put(x, y, 'way')
    # along the ground: four in a row wherever it is flat and nothing is close
    foe = {x+i for r in rows for x, c in enumerate(r) if c not in '.#=~%^wBiCH<>*' for i in (-1, 0, 1)}; x = 12; gap = 11 if len(got) < 60 else 17 if len(got) < 75 else 29
    while x < W-14:
        run = 0
        for y in range(1, H-1):
            if all(free(x+i, y) and rows[y+1][x+i] in '#=<>i' for i in range(-1, 5)) and not any(x+i in foe for i in range(4)) and not any(near(x+i, y, 1) for i in range(4)): run = y
        if run: [put(x+i, run, 'flat') for i in range(4)]; x += gap
        else: x += 1
    # the welcome and the last few steps to the bell
    for e, d in ((a, 1), (b, -1)):
        for i, h in enumerate((0, 1, 1, 0)): put(e[0]+d*(8+i), e[1]-h, 'ends')
    star = None
    if joy:
        for j in arcs:
            top = [q for q in j if q in got and q[1] == min(y for x, y in j)]
            if len(j) > 3 and top and W//6 < j[0][0] < W*2//3: star = top[len(top)//2]; break
        assert star; got.pop(star)
    # everything has to be touchable: ask again, coin by coin
    pts = sorted(got); ok = set()
    for i in range(0, len(pts), 190):
        r = ways(cl, tools, dk, (a[0]+1, a[1], 1), pts[i:i+190]); ok |= {pts[i+k] for k in r}
    return dict(coins=[list(q) for q in pts if q in ok], joy=list(star) if star else None, lost=len(pts)-len(ok))
_all = None
def of(cid, rows, tools, dk, ends, joy=False, extra=()):
    global _all
    if _all is None: _all = load()
    k = key(rows, tools, dk, joy, extra); r = _all.get(str(cid))
    if not r or r['key'] != k:
        import prove
        prove.compile(); r = dict(lay(rows, tools, dk, ends, joy, extra), key=k); _all[str(cid)] = r; json.dump(_all, open(FILE, 'w'), separators=(',', ':'), sort_keys=True); print('coins for', cid, len(r['coins']), 'out of reach', r['lost'], flush=True)
    return r
def warm(jobs):
    """several stages at once. jobs: (cid, rows, tools, dk, ends, joy, extra)"""
    global _all
    from concurrent.futures import ThreadPoolExecutor; import prove
    if _all is None: _all = load()
    todo = [j for j in jobs if _all.get(str(j[0]), {}).get('key') != key(*j[1:4], j[5], j[6])]
    if not todo: return
    prove.compile()
    with ThreadPoolExecutor(8) as ex:
        for j, r in zip(todo, ex.map(lambda j: lay(*j[1:]), todo)): _all[str(j[0])] = dict(r, key=key(*j[1:4], j[5], j[6])); print('coins for', j[0], len(r['coins']), 'out of reach', r['lost'], flush=True)
    json.dump(_all, open(FILE, 'w'), separators=(',', ':'), sort_keys=True)
if __name__ == '__main__':
    sys.path.insert(0, HERE); import build, story, places
    for cid, (rows, tools, dk, ends) in build.CONDS.items():
        if sys.argv[2:] and str(cid) not in sys.argv[2:]: continue
        r = load()[str(cid)]; g = [list(q) for q in rows]
        for x, y in r['coins']: g[y][x] = '$' if g[y][x] != '.' else 'O'
        if r['joy']: g[r['joy'][1]][r['joy'][0]] = '!'
        print(cid, len(r['coins']), r['joy']); print('\n'.join(''.join(q) for q in g))
