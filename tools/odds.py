"""Where the Odds hide. Every one of them stands on ground that can be reached from the tram without any tool, and far from the others."""
import random
from collections import deque
from build import MAPS
from fieldmap import RG
from ents import NAMES, FOES
from world import flag
import story_odd, story_post
FOE = {f[0] for f in FOES}; BODY = ('NPC', 'SIGN', 'TRAM', 'REST', 'CHEST', 'SWITCH', 'LAMP'); D4 = ((1, 0), (0, 1), (-1, 0), (0, -1))
AT = []; WAY = []
def region(n):
    r = RG[n]; M = MAPS['r%d' % n]; R = random.Random(n*31+7); kd = lambda x, y: int(r.f.kind[int(r.m[y, x])]); body = {(e[0], e[1]) for e in M.ents if NAMES[e[2]] in BODY}
    l = r.at.get('l') or r.at.get('e') or r.at['o']; ok = lambda c: 1 < c[0] < 62 and 1 < c[1] < 62 and kd(*c) == 0 and c not in body
    def flood(q, lim=999, C=None):
        d = {c: 0 for c in q}; p = {}; Q = deque(q)
        while Q:
            c = Q.popleft()
            if d[c] >= lim: continue
            for a, b in D4:
                e = c[0]+a, c[1]+b
                if e not in d and (e in C if C else ok(e)): d[e] = d[c]+1; p[e] = c; Q.append(e)
        return d, p
    home = flood([next(c for j in (1, 0, -1) for i in (0, 1, -1) for c in [(l[0]+i, l[1]+j)] if ok(c))])[0]; C = set(home); assert len(C) > 1000, (n, len(C))
    door = [(x+i, y+j) for e in M.exits for x, y, w, h in [e[:4]] for i in range(w) for j in range(h)]; ents = [(e[0], e[1]) for e in M.ents if NAMES[e[2]] not in FOE]; foes = [(e[0], e[1]) for e in M.ents if NAMES[e[2]] in FOE]
    far = lambda c, q: min([max(abs(c[0]-a), abs(c[1]-b)) for a, b in q] or [99]); room = lambda c, k: sum((c[0]+i, c[1]+j) in C for i in range(-k, k+1) for j in range(-k, k+1))
    free = [c for c in sorted(C) if far(c, door) > 3 and far(c, ents) > 2]
    def trail(c):      # five places, each in sight of the one before
        def rec(w):
            if len(w) == 6: return w
            q = [(e, k) for e, k in flood([w[-1]], 5, C)[0].items() if k > 2 and room(e, 1) > 6 and far(e, w) > 2 and far(e, door) > 2 and far(e, ents) > 1 and abs(e[1]-w[-1][1]) < 4 and abs(e[0]-w[-1][0]) < 5]; R.shuffle(q)
            for e, _ in q[:4]:
                v = rec(w+[e])
                if v: return v
        v = rec([c]); return v and v[1:]
    def race(c):      # a run with a bend or two in it, eleven to fourteen steps long
        d, p = flood([c], 14, C); best = None
        for e, k in d.items():
            if k < 11 or room(e, 1) < 7 or far(e, door) < 3 or far(e, ents) < 2: continue
            path = [e]
            while path[-1] != c: path.append(p[path[-1]])
            path = path[::-1]; w = [path[i] for i in range(1, len(path)-1) if (path[i][0]-path[i-1][0], path[i][1]-path[i-1][1]) != (path[i+1][0]-path[i][0], path[i+1][1]-path[i][1])]+[e]
            if min(room(q, 1) for q in path) < 5 or len(w) > 9: continue
            s = max(abs(e[0]-c[0]), abs(e[1]-c[1]))*2-abs(len(w)-3)+R.random()
            if best is None or s > best[0]: best = s, w
        return best and best[1]
    got = []
    for i in range(4):
        g = story_odd.ODDS[(n-1)*4+i][0]; best = None
        for lax, c in ((q, c) for q in range(4) for c in free):      # a crowded region has to do with a little less room
            if lax and best: break
            o = room(c, 1); o2 = room(c, 2); s = min(far(c, got), 22)*1.6+min(far(c, foes), 6)*2.5+min(far(c, ents), 8)*.7+min(home[c], 60)*.12+R.random()*3
            if got and far(c, got) < 11-lax: continue
            if g == 'PEEK':      # in a corner that nobody has a reason to walk into
                if o > 6: continue
                s += (9-o)*3
            elif o < 9 or o2 < (22 if g in ('BUSH', 'BALLOONS') else 18)-lax: continue
            if g != 'PEEK' and far(c, foes) < 4-(lax+1)//2: continue
            if best is None or s > best[0]:
                w = trail(c) if g == 'TRAIL' else race(c) if g == 'RACE' else []
                if w is not None: best = s, c, w
        assert best, (n, g); got.append(best[1]); AT.append(best[1]); WAY.append(best[2]); k = len(AT)-1
        M.ent(*best[1], 'ODD %d %d @odd%d' % (story_odd.GAMES.index(g), k, k+1))
for n in range(1, 10): region(n)
MAPS['in1'].ent(46, 6, 'ODD 7')      # and this is where they all live afterwards
BOX = (17, 47); r = RG[1]; assert int(r.f.kind[int(r.m[BOX[1], BOX[0]])]) == 0; r.m[BOX[1], BOX[0]] = r.f.spec('mbox'); r.occ[BOX[1], BOX[0]] = True; MAPS['r1'].ent(*BOX, 'ODD 8')      # Wren's letterbox, by her door
def header():
    s = '#define N_ODDS 36\n'+''.join('static const u8 way%d[][2] = {%s};\n' % (i, ','.join('{%d,%d}' % c for c in w)) for i, w in enumerate(WAY) if w)
    s += '#define N_MAIL %d\nstatic const u16 mail_c[] = {%s};\n' % (story_post.N, ','.join(str(flag(c)) for c, _ in story_post.LETTERS))
    return s+'static const u8 (*const odd_way[])[2] = {%s};\nstatic const u8 odd_n[] = {%s};\nstatic const u8 odd_at[][2] = {%s};\n' % (','.join('way%d' % i if w else '0' for i, w in enumerate(WAY)), ','.join(str(len(w)) for w in WAY), ','.join('{%d,%d}' % c for c in AT))
