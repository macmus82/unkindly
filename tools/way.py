"""Where the next thing in the story happens, for Moth and for the map in the menu. Worked out from the maps themselves: whoever sets the flag of a goal is the place to go."""
import re
from collections import deque
import story, scr
from build import MAPS
from ents import E
from fieldmap import NEXT
from tiles import KN
from world import flag
def shelf(M, at):
    """the ledge a pipe comes out on: everything one can walk to from there"""
    free = lambda x, y: KN[int(M.ts.kind[int(M.m[y, x])])][2:] in ('FLOOR', 'GRASS'); S = {at}; Q = deque(S)
    while Q:
        a, b = Q.popleft()
        for c in ((a+1, b), (a-1, b), (a, b+1), (a, b-1)):
            if c not in S and 0 <= c[0] < 64 and 0 <= c[1] < 64 and free(*c): S.add(c); Q.append(c)
    xs, ys = zip(*S); assert len(S) < 90, (M.name, at, len(S)); return min(xs), min(ys), max(xs), max(ys)
def goals(RG):
    """for every goal: flag, region, cell, and for a lever at the far end of a conduit also the cell of the lever and the ledge it stands on"""
    by = {}
    for n, t in scr.SCR.items():
        for f in re.findall(r'^\s*on (\S+)', t, re.M): by.setdefault(f, set()).add(scr.ORDER.index(n)+1)
    o = []
    for f, _ in story.GOALS:
        c = [(M, e) for M in MAPS.values() for e in M.ents if e[4] == flag(f) or (e[2] in (E['NPC'], E['TRIG'], E['SIGN']) and e[5] in by.get(f, ()))]
        assert c, 'nobody knows where %s is' % f
        M, e = c[0]; n = int(re.search(r'\d+', M.name)[0]); r = RG[n]; x, y = e[0], e[1]; x2 = y2 = 255; box = (0, 0, 0, 0)
        if M.name[0] in 'bd': x, y = r.dback
        elif M.name[:2] == 'in': x, y = r.hdoor[M.hs.order.index((x//10, y//8))]
        else:
            assert M.name[0] == 'r', (f, M.name); near = [(max(abs(a-x), abs(b-y)), k) for k, (a, b) in r.cend.items()]; d, k = min(near) if near else (99, '')
            if e[2] == E['SWITCH'] and d <= 8: x2, y2 = x, y; box = shelf(M, r.cend[k]); x, y = r.cend[k[:-1]+'ab'['ba'.index(k[-1])]]
        o.append((flag(f), n-1, x, y, x2, y2)+box)
    return o
SIDES = 'NSWE'
def hops():
    """the way out of one region that leads to another"""
    h = [[255]*9 for _ in range(9)]
    for a in range(1, 10):
        seen = {a: None}; Q = deque([a])
        while Q:
            n = Q.popleft()
            if n == 9 != a: continue      # the Crown is where it ends, not a short cut
            for s in SIDES:
                t = NEXT.get((n, s))
                if (n, s) in ((7, 'S'), (8, 'N')): continue      # opens from the far side, late
                if t and t[0] not in seen: seen[t[0]] = s if n == a else seen[n]; Q.append(t[0])
        for b, s in seen.items():
            if s: h[a-1][b-1] = SIDES.index(s)
    return h
def header(RG):
    g = goals(RG); out = lambda n, s: (lambda p: p[len(p)//2-1] if p else (255, 255))(RG[n].outs.get(s, []))
    return ('typedef struct { uint16_t f; uint8_t r, x, y, x2, y2, bx, by, cx, cy; } goal_t;\nstatic const goal_t goal[] = {%s};\n#define N_WAY %d\n' % (','.join('{%s}' % ','.join(map(str, q)) for q in g), len(g))
        +'static const uint8_t hop[9][9] = {%s};\n' % ','.join('{%s}' % ','.join(map(str, r)) for r in hops())
        +'static const uint8_t gate[9][4][2] = {%s};\n' % ','.join('{%s}' % ','.join('{%d,%d}' % tuple(out(n, s)) for s in SIDES) for n in range(1, 10)))
if __name__ == '__main__':
    import places; [print(a[0], b) for a, b in zip(story.GOALS, goals(places.RG))]; [print(r) for r in hops()]
