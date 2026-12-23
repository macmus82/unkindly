"""The same places on both emulators, side by side: SameBoy loses what is written to video memory at the wrong moment, as the console does.
python hw.py out.png [every]   (needs SAMEBOY_LIB and SAMEBOY_BOOT)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gb, sameboy, numpy as np
from gb import *
from bot import Bot
from PIL import Image
import build, story, places
def spots():
    o = []
    for m, M in build.MAPS.items():
        if m[0] in 'db':
            for r in M.rooms: o.append((m, r[0]+r[2]//2-(0 if r[2] > 10 else 1), r[1]+r[3]//2-(1 if r[3] == 8 else -3)))
        elif m[0] == 'i': o += [(m, M.hs.exitat[k][0][0], M.hs.exitat[k][0][1]-1) for k in M.hs.order]
        elif m[0] == 'r': o += [(m, x, y) for y in range(8, 64, 12) for x in range(8, 64, 12)]
        else: w = M.m.shape[1]; o += [(m, x, 6) for x in range(6, w-4, 24)]
    return o
def walk(cls, S):
    g = cls(); g.begin(); g.w('god', 1); out = []
    for m, x, y in S:
        g.goto(m, x, y, 0); g.run(40, '')
        for ch in 'rdlu': g.run(16, ch)      # walking makes new columns and rows appear
        g.run(30, ''); out.append(g.shot())
    return out
if __name__ == '__main__':
    S = spots()[int(sys.argv[3]) if len(sys.argv) > 3 else 0::int(sys.argv[2]) if len(sys.argv) > 2 else 9]; a = walk(Bot, S)
    class B2(sameboy.SB, Bot):
        def __init__(s, *k, **q): sameboy.SB.__init__(s)
    b = walk(B2, S); r = []
    for i, (p, q) in enumerate(zip(a, b)):
        A, Q = (np.asarray(v).astype(int)[:128].reshape(16, 8, 20, 8, 3).transpose(0, 2, 1, 3, 4).reshape(320, -1) for v in (p, q)); r.append((int((abs(A-Q).max(1) > 60).sum()), i))
    r.sort(reverse=True); print(len(S), 'places; blocks of 320 that differ, worst first:', [(n, S[i]) for n, i in r[:12]], 'median', r[len(r)//2][0])
    sheet([v for n, i in r[:12] for v in (a[i], b[i])], 6, sys.argv[1], 1)
