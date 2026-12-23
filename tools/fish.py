"""Where there is something to catch, and what it looks like: nine places, one a region. In some of them it is not water."""
from collections import deque
import numpy as np
from px import enc
from things import low
from build import MAPS
from fieldmap import RG
from ents import NAMES, FOES
import story_fish
DEEP = {4, 3, 5}      # water, sky, slag
FOE = {f[0] for f in FOES}; BODY = ('NPC', 'SIGN', 'TRAM', 'REST', 'CHEST', 'SWITCH', 'LAMP'); D4 = ((0, 1), (0, -1), (-1, 0), (1, 0))      # the way Wren looks: down, up, left, right
AT = []
def region(n):
    r = RG[n]; M = MAPS['r%d' % n]; h, w = r.m.shape; kd = lambda x, y: int(r.f.kind[int(r.m[y, x])]) if 0 <= x < w and 0 <= y < h else 99; body = {(e[0], e[1]) for e in M.ents if NAMES[e[2]] in BODY}
    l = r.at.get('l') or r.at.get('e') or r.at['o']; ok = lambda c: 1 < c[0] < 62 and 1 < c[1] < 62 and kd(*c) == 0 and c not in body
    s = next(c for j in (1, 0, -1) for i in (0, 1, -1) for c in [(l[0]+i, l[1]+j)] if ok(c)); d = {s: 0}; Q = deque([s])
    while Q:
        c = Q.popleft()
        for a, b in D4:
            e = c[0]+a, c[1]+b
            if e not in d and ok(e): d[e] = d[c]+1; Q.append(e)
    door = [(x+i, y+j) for e in M.exits for x, y, w_, h_ in [e[:4]] for i in range(w_) for j in range(h_)]; odd = [(e[0], e[1]) for e in M.ents if NAMES[e[2]] == 'ODD']; ents = [(e[0], e[1]) for e in M.ents if NAMES[e[2]] not in FOE]; foes = [(e[0], e[1]) for e in M.ents if NAMES[e[2]] in FOE]
    far = lambda c, q: min([max(abs(c[0]-a), abs(c[1]-b)) for a, b in q] or [99]); best = None
    for c, k in d.items():
        if far(c, door) < 3 or far(c, ents) < 3 or far(c, odd) < 7 or far(c, foes) < 4: continue
        for q, (u, v) in enumerate(D4):
            t = {kd(c[0]+u*i+a*v, c[1]+v*i+a*u) for i in (1, 2, 3) for a in (-1, 0, 1)}
            if len(t) != 1 or not t <= DEEP: continue
            z = min(far(c, foes), 8)*3-abs(k-16)*.5+(2, 0, 3, 3)[q]+min(far(c, odd), 12)*.3
            if best is None or z > best[0]: best = z, c, q
    assert best, n; AT.append((best[1], best[2])); M.ent(*best[1], 'ODD 9 %d' % (n-1 | best[2] << 4))
for n in range(1, 10): region(n)
P = [      # palette, picture: head up
 (6, '..1111.. .122221. 12333321 12222221 13122131 12222221 12322321 12222221 12322321 12222221 12222221 .122221. ..1221.. .122221. 12311321 .11..11.'),      # the loaf
 (5, '...11... ..1221.. .122221. 12222221 11122111 12222221 12333321 12333321 12333321 12222221 .122221. ..1221.. ...11... ..1221.. .122221. .11..11.'),      # nap carp
 (2, '.3..3.3. ...11... .312213. .122221. 13222231 11222211 12222221 12333321 12333321 12333321 .123321. ..1221.. ...11... ..1221.. .122221. .11..11.'),      # hot cod
 (3, '...11... ..1221.. .122221. 12222221 12222221 11122111 13122131 13122131 12222221 .122221. .121121. 12112112 12112112 21.12.12 2..2..2. ...2..2.'),      # sick squid
 (4, '...11... ..1221.. ..1221.. .131131. .131131. 11122111 13322331 13322331 13322331 13122131 11.22.11 ...22... ..1221.. .122221. 12211221 .11..11.'),      # flying fish, with goggles
 (6, '..1..1.. ...11... ..1331.. .133331. 13333331 13311331 13122131 13132131 13122131 13122131 13311331 13122131 13311331 .133331. ..1111..'),      # in its bag
 (4, '...3.... .3.3.3.. ..333... ..333... .3.3.3.. ...3.... ........ ..11.... .1221... .1321... .1221... ..11.... .1221... .1..1...'),      # the footnote
 (1, '..1111.. .122221. 12222221 13123121 12222221 12222221 12322321 12222221 12222221 12322321 12222221 .122221. ..1221.. ...11... .122221. .111111.'),      # sole: both eyes on the same side
 (3, '..111... .12221.. .13231.. .12221.. ..1221.. ...1221. ...1221. ..1221.. .1221... .1221... ..1221.. ...1221. ...1221. ..1221.. .1221... .111....'),      # small print
 (4, '1..11..1 13133131 13333331 11111111 12222221 13122131 12222221 13333331 33122133 12222221 12232221 12222221 .122221. ..1221.. .122221. .11..11.'),      # Old Nobody
]
def data():
    from things import T4
    a = [low(t, 8) for _, t in P]+[T4['T_BOB'][0]]; return b''.join(enc(q[y:y+8]) for q in a for y in (0, 8))
def header():
    N = story_fish.NAMES; assert all(len(n) < 13 for n in N)
    return 'static const char fish_n[][13] = {%s};\nstatic const u8 fish_p[] = {%s}, fish_cm[] = {%s};\n' % (','.join('"%s"' % n.ljust(12) for n in N), ','.join(str(p[0]) for p in P), ','.join(map(str, story_fish.SIZE)))
def look(out):
    from PIL import Image
    C = {0: (96, 150, 190), 1: (20, 20, 40), 2: (190, 120, 60), 3: (250, 240, 220)}; W = np.zeros((16, 12*len(P), 3), np.uint8); W[:] = C[0]
    for i, (_, t) in enumerate(P):
        a = low(t, 8)
        for y in range(16):
            for x in range(8): W[y, i*12+2+x] = C[int(a[y, x])]
    Image.fromarray(W).resize((12*len(P)*8, 128), 0).save(out)
if __name__ == '__main__': import sys, places; look(sys.argv[1]); print(AT)
