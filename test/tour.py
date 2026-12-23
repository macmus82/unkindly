"""Visits every room of the named maps and takes a picture. python tour.py out.png map [map...]"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bot import *
import build, story, places
g = Bot(); g.begin(); g.w('god', 1); ims = []; bad = []
for m in sys.argv[2:]:
    M = build.MAPS[m]; H = getattr(M, 'hs', None); spots = []
    if m[0] in 'db': 
        for r in M.rooms: spots.append((r[0]+r[2]//2-(0 if r[2] > 10 else 1), r[1]+r[3]//2-(1 if r[3] == 8 else -3)))
    elif m[0] == 'i':
        for k in H.order: x, y = H.exitat[k][0]; spots.append((x, y-1))
    else: spots = [(x, y) for y in range(8, 64, 12) for x in range(8, 64, 12)]
    for x, y in spots:
        g.svw('more', 0, 3); g.svw('xp', 0); g.svw('hp', g.sv('hpmax')); g.goto(m, x, y, 0)
        if g.map != m: g.tap('a', 60); g.goto(m, x, y, 0)      # it was asked something
        if g.map != m: bad.append((m, x, y, g.map)); g.run(60, '')
        g.talk(5); g.run(20, ''); ims.append(g.shot())
print(sys.argv[2:], len(ims), 'pictures', bad)
sheet(ims, 6, sys.argv[1], 1)
