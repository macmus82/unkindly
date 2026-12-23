"""The mail runs: four flights on the kite. Each is a list of pieces of sky; the way through is worked out first, then rock grows around it, then letters are strung along it.
NEED = how many letters make silver and gold on each run. test/x_fly.py flies them all."""
import random, sys
import numpy as np
from build import Map, sset, MAPS
H, W = 12, 256
RUNS = [      # region, title, fast, song, pieces: (what, length)
 (5, 'Over the weather', 0, [('open', 34), ('isles', 40), ('open', 24), ('gates', 36), ('isles', 40), ('storm', 36), ('open', 22)]),
 (6, 'Over the fair', 0, [('open', 24), ('hills', 40), ('gates', 34), ('tunnel', 34), ('hills', 36), ('storm', 34), ('gates', 30)]),
 (7, 'Among the shelves', 0, [('open', 20), ('canyon', 44), ('gates', 34), ('tunnel', 40), ('canyon', 40), ('storm', 26), ('gates', 28)]),
 (8, 'Express', 1, [('open', 18), ('canyon', 38), ('storm', 34), ('tunnel', 36), ('gates', 40), ('isles', 30), ('storm', 36)]),
]
NEED = []; ROWS = {}; PATHS = {}
def sky(k, n, title, fast, pieces):
    R = random.Random(900+k); g = [['.']*W for _ in range(H)]; path = [5.0]*W; at = 14; ents = []; busy = []
    def rock(x, y): 
        if 0 <= x < W-22 and 0 <= y < H: g[y][x] = '#'
    # the way through
    y = 5.0; aim = 5.0; plan = ['open']*14
    for p, l in pieces: plan += [p]*l
    plan = (plan+['open']*W)[:W]
    for x in range(W):
        p = plan[x]
        if x % {'open': 14, 'isles': 10, 'gates': 9, 'hills': 12, 'tunnel': 8, 'canyon': 9, 'storm': 12}[p] == 0: aim = R.uniform(2.6, 8.4) if p != 'open' else R.uniform(3.5, 7.5)
        y += max(-.45, min(.45, (aim-y)*.3)); path[x] = 5.0+(y-5.0)*min(1, max(0, (W-24-x)/8)) if x > W-32 else y
    # rock
    def column(x, half, top=True, bot=True):
        a, b = int(path[x]-half+.5), int(path[x]+half+.5)
        if top: [rock(x, q) for q in range(0, max(0, a))]
        if bot: [rock(x, q) for q in range(min(H, b+1), H)]
    x = 14
    while x < W-24:
        p = plan[x]
        if p == 'hills': column(x, 3.4+1.2*np.sin(x*.5), top=False)
        elif p == 'canyon': column(x, 3.1+.7*np.sin(x*.7))
        elif p == 'tunnel': column(x, 2.6)
        elif p == 'gates' and x % 9 in (4, 5): column(x, 2.3)
        elif p == 'isles' and x % 10 == 3:
            up = path[x] > 5.5; q = max(0, int(path[x]-4)) if up else min(H-2, int(path[x]+4)); w = R.randint(3, 5)
            for i in range(w): rock(x+i, q); (0 < i < w-1) and rock(x+i, q+1)
        x += 1
    free = lambda x, y: 0 <= y < H and 0 <= x < W and all(g[b][a] == '.' for a in (x-1, x, x+1) for b in (y-1, y, y+1) if 0 <= a < W and 0 <= b < H)
    def put(x, y, t):
        y = max(1, min(H-1, int(round(y))))
        if x < W-20 and free(x, y) and (x, y) not in busy: busy.append((x, y)); ents.append((x, y, t)); return True
    # letters: short lines along the way through, now and then a tempting curl away from it
    x = 16; letters = 0
    while x < W-28:
        c = R.random(); L = 4
        for i in range(L):
            q = path[x+i]+(0 if c < .5 else (1.5 if c < .75 else -1.5))*np.sin((i+.5)*np.pi/L)
            letters += bool(put(x+i, q+.4, 'LETTER'))
        x += L+R.randint(4, 6)
    # and who is in the way
    x = 26; last = None
    while x < W-30:
        p = plan[x]; c = R.random(); py = path[x]
        if p in ('open', 'isles', 'hills') and c < .45 or p == 'open': [put(x+2*i, py+(-2 if c < .22 else 2)*(1 if p != 'open' else R.choice((1, .4))), 'GULL %d' % (2 if i == 1 and k else 0)) for i in range(3)]; x += 9
        elif p == 'storm': [put(x+i, py+d, 'MINE' if i % 2 else 'GULL 1') for i, d in ((0, -2.5), (2, 1.2), (4, 3), (5, -1))]; put(x+7, py, 'DART'); x += 8 if k == 3 else 10
        elif p in ('canyon', 'tunnel'):
            s = [q for q in range(H-1, 0, -1) if q+1 < H and g[q][x] == '.' and g[q+1][x] == '#' and g[q+1][x-1] == '#' and g[q+1][x+1] == '#']
            if s and c < .5: ents.append((x, s[0], 'SENTRY')); busy.append((x, s[0]))
            else: put(x, py-1, 'DART' if c < .75 else 'MINE')
            x += 8 if k == 3 else 10
        else: put(x, py-2, 'DART' if c > .6 else 'GULL 1'); put(x+2, py+2, 'MINE'); x += 9
    put(W-60, path[W-60], 'HEART'); put(W//2, path[W//2]+1, 'HEART')
    rows = [''.join(r) for r in g]; ROWS[k] = rows; PATHS[k] = path; NEED.append((letters*55//100, letters*85//100))
    ts = sset(n); m = np.zeros((H, W), int); solid = lambda y, x: not (0 <= y < H) or not (0 <= x < W) or rows[y][x] == '#'
    for y in range(H):
        for x in range(W): m[y, x] = ts.bg(x, y, H) if rows[y][x] != '#' else ts.ground([[solid(y+j, x+i) for i in (-1, 0, 1)] for j in (-1, 0, 1)])
    for y in range(H):
        for x in range(W): m[y, x] = ts.place(m[y, x], x, y)
    from fieldmap import LVL
    M = Map('f%d' % (k+1), 'SIDE', ts, m, n, 'KITE', title, lvl=LVL[n], dk=64 | (128 if fast else 0)); M.letters = letters
    for x, y, t in sorted(ents): M.ent(x, y, t)
    M.ents.append([W-4, 6, __import__('ents').E['B_DAEMON'], 0, 0xFFFF, 0, 0]); M.need('b_daemon'); M.need('dart')
    assert len(M.ents) <= 250; return M
for k, (n, t, f, p) in enumerate(RUNS): sky(k, n, t, f, p)
if __name__ == '__main__':
    for k in ROWS:
        M = MAPS['f%d' % (k+1)]; a = [list(r) for r in ROWS[k]]
        for e in M.ents: a[e[1]][e[0]] = {v: q[0] for q, v in __import__('ents').E.items()}.get(e[2], '?')
        print('f%d' % (k+1), RUNS[k][1], 'letters', M.letters, 'need', NEED[k], 'things', len(M.ents)); [print(''.join(r)) for r in a]
