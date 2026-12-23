"""Shared wiring for dungeons and boss arenas."""
from build import *
from fieldmap import RG
def dungeon(n, title, mus, w=6, h=8, dk=0): return Rooms('d%d' % n, 'DUNGEON', n, dset(n), w, h, mus=mus, title=title, dng=n-1, lvl=LV[n], dk=dk)
LV = {1: 0, 2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 7: 6, 8: 8, 9: 10}
def finish(D, n, entry, boss):
    """entry: room with the way out; boss: room whose stairs lead to the arena"""
    M = D.done(); x, y = D.st[entry][0]; M.start = (x, y-2); D.way(entry, 'r%d' % n, ('back',), 0, 0)
    if boss: x, y = D.st[boss][0]; D.way(boss, 'b%d' % n, ('start',), 0, 1); M.bback = (x, y+2)
    return M
def arena(n, txt, boss, mus='BOSS', w=2, h=2, title='', **k):
    """one big room. s = where Wren comes in; stairs lead back"""
    B = Rooms('b%d' % n, 'DUNGEON', n, dset(n), w, h, mus=mus, title=title, dng=255, lvl=LV[n]); rows = [r.strip() for r in txt.strip().split('\n')]; st = None
    for y, r in enumerate(rows):
        if '@' in r: st = (r.index('@'), y); rows[y] = r.replace('@', '.')
    B.room(0, 0, '\n'.join(rows), w, h, boss=1, **k); M = B.done(); M.start = st
    if (0, 0) in B.st: q = MAPS['d%d' % n].bback; B.way((0, 0), 'd%d' % n, q[0], q[1], 0)
    return M
def q(D, gx, gy, rows, doors='', **k):
    """one room from its inside only: 5 rows of 8, split by /. doors: 'N. SL ED WW' = what stands in each opening (. = open)"""
    r = rows.split('/'); assert len(r) == 5 and all(len(x) == 8 for x in r), (D.name, gx, gy, [len(x) for x in r]); g = [list('#'*10), list('#'*10)]+[list('#'+x+'#') for x in r]+[list('#'*10)]
    for t in doors.split():
        s, c = t[0], t[1]
        if s == 'N': g[0][4] = g[0][5] = '.'; g[1][4] = g[1][5] = c
        elif s == 'S': g[7][4] = g[7][5] = c
        elif s == 'W': g[3][0] = g[4][0] = c
        elif s == 'E': g[3][9] = g[4][9] = c
    D.dd = getattr(D, 'dd', {}); D.dd[(gx, gy)] = ''.join(t[0] for t in doors.split() if t[1] != 'S'); return D.room(gx, gy, '\n'.join(''.join(x) for x in g), **k)
def doors_ok(D):
    """every opening needs one on the other side"""
    for (x, y), s in D.dd.items():
        for c in s:
            dx, dy, b = {'N': (0, -1, 'S'), 'S': (0, 1, 'N'), 'W': (-1, 0, 'E'), 'E': (1, 0, 'W')}[c]; o = (x+dx, y+dy)
            if o in D.dd and b not in D.dd[o]: raise SystemExit('%s: room %s opens %s but %s does not answer' % (D.name, (x, y), c, o))
            if o not in D.dd and not any(gx <= o[0] < gx+w and gy <= o[1] < gy+h for gx, gy, w, h, _ in D.rl): raise SystemExit('%s: room %s opens %s to nothing' % (D.name, (x, y), c))
_f = finish
def finish(D, n, entry, boss):
    if hasattr(D, 'dd'): doors_ok(D)
    return _f(D, n, entry, boss)
