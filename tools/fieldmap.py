"""Puts doors, people, machines and treasure on a region plan and makes the map."""
import random
import numpy as np
from build import *
from world import Region, HAND
NEXT = {(1, 'E'): (2, 'W'), (1, 'N'): (4, 'S'), (2, 'E'): (3, 'W'), (2, 'N'): (9, 'S'), (3, 'N'): (8, 'S'), (4, 'N'): (5, 'S'), (5, 'E'): (6, 'W'), (6, 'E'): (7, 'W'), (7, 'S'): (8, 'N'), (8, 'W'): (9, 'E')}
NEXT.update({b: a for a, b in list(NEXT.items())})
RG = {}
NAMES = {1: 'The Orchard', 2: 'Stillwater', 3: 'The Works', 4: 'White Ward', 5: 'High Weather', 6: 'Carousel', 7: 'The Stacks', 8: 'The Court', 9: 'The Crown'}
SONG = {1: 'ORCHARD', 2: 'STILL', 3: 'WORKS', 4: 'WARD', 5: 'HIGH', 6: 'CAROUSEL', 7: 'STACKS', 8: 'COURT', 9: 'CROWN'}
POST = {5: 1, 6: 2, 7: 3, 8: 4}
LVL = {1: 0, 2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 7: 6, 8: 7, 9: 9}
def region(n, at, houses, caves, foes, town, extra=(), bars=(), calm=()):
    """at: letter -> what stands there (text or list). houses: rooms of in{n} by door order (None = shut). caves: conduit ends by order ('3a' = left end of conduit 3, '3b' right end, 'in2 4' = a grotto room)
    foes: [(type, how many, letters rect or None)]; town: rect in letters kept free of machines"""
    r = Region(n); RG[n] = r; f = r.f; M = Map('r%d' % n, 'FIELD', f, r.m, n, SONG[n], NAMES[n], lvl=LVL[n]); r.map = M; R = random.Random(n*77)
    for k in r.at:
        if k not in at: raise SystemExit('region %d: letter %s has nothing' % (n, k))
    for k, v in at.items():
        x, y = r.at[k] if isinstance(k, str) and len(k) == 1 else k
        for i, sp in enumerate([v] if isinstance(v, str) else v):
            if ' +1' in sp: sp = sp.replace(' +1', ''); M.ent(x+1, y, sp)
            else: M.ent(x, y, sp)
    for (x, y), h in zip(r.houses, houses+[None]*9):
        r.m[y, x] = r.warpcell(r.m[y, x])
        if h is not None: M.exits.append([x, y, 1, 1, 'in%d' % n, ('room', h), 0, 1]); r.__dict__.setdefault('hdoor', {})[h] = (x, y+1)
    assert len(caves) == len(r.caves), (n, 'caves', len(r.caves), [(x//2, y//2) for x, y in r.caves]); r.cend = {}
    def outside(x, y):      # where one stands after coming out of a cave: below it, or beside it when that is water or a tree
        for q in ((x, y+1), (x+1, y+1), (x-1, y), (x+2, y)):
            if int(f.kind[int(r.m[q[1], q[0]])]) == 0 and not r.occ[q[1], q[0]]: return q
        raise SystemExit('region %d: no way out of the cave at %d,%d' % (n, x, y))
    for (x, y), c in zip(r.caves, caves):
        if c.startswith('in'): h = int(c.split()[1]); M.exits.append([x, y, 2, 1, 'in%d' % n, ('room', h), 0, 1]); r.__dict__.setdefault('hdoor', {})[h] = outside(x, y)
        else: M.exits.append([x, y, 2, 1, 'c'+c[:-1], ('end', 'ab'.index(c[-1])), 0, 3 if c[-1] == 'a' else 2]); r.cend[c] = outside(x, y)
    if r.door: M.exits.append([r.door[0], r.door[1], 2, 1, 'd%d' % n, ('start',), 0, 1]); r.dback = (r.door[0], r.door[1]+1)
    for f_, x, y, m, m2 in r.patches: M.patch(f_, x, y, m, m2)
    for side, pts in r.outs.items():
        to = NEXT.get((n, side))
        if not to: raise SystemExit('region %d opens %s to nowhere' % (n, side))
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; M.exits.append([min(xs), min(ys), max(xs)-min(xs)+1, max(ys)-min(ys)+1, 'r%d' % to[0], ('side', to[1]), 0, {'N': 1, 'S': 0, 'W': 2, 'E': 3}[side]])
    # nobody stands in a doorway
    solid = {E[k] for k in ('NPC', 'SIGN', 'TRAM', 'REST', 'CHEST', 'SWITCH')}; front = {(x, y+1) for x, y in r.houses} | {(x+i, y+1) for x, y in r.caves for i in (0, 1)}
    for e in M.ents:
        if e[2] in solid and (e[0], e[1]) in front:
            for d in (2, -2, 1, -1):
                q = (e[0]+d, e[1])
                if q not in front and int(f.kind[int(r.m[q[1], q[0]])]) == 0 and all((o[0], o[1]) != q for o in M.ents): e[0] = q[0]; break
            else: raise SystemExit('region %d: %s blocks a door' % (n, e))
    # machines wander where there is room
    used = [(e[0], e[1]) for e in M.ents]+[(x, y+2) for x, y in r.houses]+[(x, y+1) for x, y in r.caves]; free = []
    for y in range(3, 61):
        for x in range(3, 61):
            if any(a <= x < c and b <= y < d for a, b, c, d in calm): continue      # cells where nobody else should turn up
            if town and town[0]*2 <= x < town[2]*2 and town[1]*2 <= y < town[3]*2: continue
            if r.occ[y-1:y+2, x-1:x+2].any() or r.T[y][x] not in '.:': continue
            if any(abs(x-a) < 4 and abs(y-b) < 4 for a, b in used): continue
            free.append((x, y))
    if n in POST and 'l' in r.at:      # the old letterbox that runs the kite mail stands near the tram, out of everybody's way
        a, b = r.at['l']; x, y = min(((x, y) for y in range(3, 61) for x in range(3, 61) if not r.occ[y-1:y+2, x-1:x+2].any() and r.T[y][x] in '.:' and all(abs(x-c) > 2 or abs(y-d) > 2 for c, d in used)), key=lambda q: (abs(q[0]-a)+abs(q[1]-b), q)); M.ent(x, y, 'NPC BOT1 mail%d' % POST[n]); used.append((x, y))
    for ty, k, rect in foes:
        c = [(x, y) for x, y in free if not rect or (rect[0]*2 <= x < rect[2]*2 and rect[1]*2 <= y < rect[3]*2)]; R.shuffle(c); got = 0
        for x, y in c:
            if got >= k: break
            if any(abs(x-a) < 4 and abs(y-b) < 4 for a, b in used): continue
            used.append((x, y)); M.ent(x, y, ty); got += 1
    for e in extra: M.ent(*e)
    for x, y, w, h, fl, k in bars:      # something stands in the way until a flag is set
        for b in range(y, y+h):
            for a in range(x, x+w): v = r.m[b, a]; r.m[b, a] = f.spec(k); M.patch(flag(fl), a, b, v)
    assert len(M.ents) <= 250, (n, len(M.ents)); return M
def link():
    """fills in where every door leads, once all maps exist"""
    for M in MAPS.values():
        lost = [e for e in M.exits if e[4] not in MAPS]
        if lost: print('  not built yet:', M.name, '->', sorted({e[4] for e in lost})); M.exits = [e for e in M.exits if e[4] in MAPS]
        for e in M.exits:
            to = e[5]
            if not isinstance(to, tuple): continue
            T = MAPS[e[4]]
            if to[0] == 'room': H = T.hs; x, y = H.exitat[H.order[to[1]]][0]; e[5], e[6] = x, y-1
            elif to[0] == 'end': x, y = T.ends[to[1]]; e[5], e[6] = (x+1 if to[1] == 0 else x-1), y
            elif to[0] == 'start': e[5], e[6] = T.start
            elif to[0] == 'back': e[5], e[6] = RG[int(e[4][1:])].dback
            elif to[0] == 'side':
                p = RG[int(e[4][1:])].outs[to[1]]; q = p[len(p)//2-1]; d = {'N': (0, 1), 'S': (0, -1), 'W': (1, 0), 'E': (-1, 0)}[to[1]]; e[5], e[6] = q[0]+d[0], q[1]+d[1]
def houses(n, rooms, mus='TOWN', title=''):
    """rooms: list of (text, {letter: thing})"""
    H = House('in%d' % n, 'INSIDE', n, iset(n), w=6, h=-(-len(rooms)//6), mus=mus, title=title); H.order = []
    for i, (t, k) in enumerate(rooms): H.room(i % 6, i//6, t, **k); H.order.append((i % 6, i//6))
    M = H.done(); M.hs = H; r = RG[n]
    for i, o in enumerate(H.order):
        for x, y in H.exitat.get(o, []): bx, by = r.hdoor[i]; M.exits.append([x, y, 1, 1, 'r%d' % n, bx, by, 0])
    return M
def conduit_links(cid, n):
    M = MAPS['c%d' % cid]; r = RG[n]
    for i, e in enumerate('ab'):
        x, y = M.ends[i]; bx, by = r.cend['%d%s' % (cid, e)]; M.exits.append([x, y-1, 1, 2, 'r%d' % n, bx, by, 0])
