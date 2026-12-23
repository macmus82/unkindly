"""Walks the whole world on paper: from the first bed, with nothing, taking everything it can reach, over and over.
Says in which order things open, and what can never be reached. Rules come from src/player.c (jump 2 cells, glide 5, tether 5)."""
import sys, re, time
from collections import deque
import build, story, places, scr
from build import MAPS, NOFLAG, CONDS, E
from tiles import KN
from ents import TOOLS, I, ITEMS, FIRST_STAY
from world import FL, flag
NM = {v: k for k, v in E.items()}; IN = {v: k for k, v in I.items()}
SOLID = {'WALL', 'CRACK', 'WEB', 'GLASS', 'LOCK', 'BIGLOCK', 'SHUT', 'BRICK', 'QBLOCK', 'SCAN'}; HOLE = {'PIT', 'WATER'}; LOW = {'LOW', 'POST', 'CRATE', 'GRASS'}; BODY = {'CHEST', 'SWITCH', 'LAMP', 'TRAM', 'REST', 'SIGN', 'NPC'}      # nobody can stand where one of these is
DIRS = ((1, 0), (0, 1), (-1, 0), (0, -1)); ITEMT = {'HEART', 'COIN', 'TIN', 'KEY', 'SPARK', 'CELL', 'VOICE', 'CHIPI', 'CORE', 'CONSENT', 'RELIC'}
class Names(dict):
    def get(s, f, d=None): return next((k for k, v in FL.items() if v == f), d)
    def __getitem__(s, f): return s.get(f, '?%s' % f)
    def __contains__(s, f): return f in FL.values()
FN = Names()
class W:
    def __init__(s, tools=(), flags=(), lockorder=None):
        s.tools = set(tools); s.flags = set(flags); s.reach = {}; s.keys = {}; s.used = {}; s.q = {}; s.got = []; s.log = []; s.seen = set(); s.exits = set(); s.items = {}; s.bad = set(); s.grid = {}; s.dirty = set(); s.done = set(); s.opened = []; s.auto = True; s.ev = []; s.cur = None; s.tok = 0
    def k(s, M):
        if M.name not in s.grid:
            kd = M.ts.kind; g = [[KN[kd[int(v)]][2:] for v in r] for r in M.m]
            for f, x, y, m, m2 in M.patches:
                if f & 0x4000: g[y][x] = KN[kd[int(m2)]][2:]      # doors of a room: open, if the room can be finished
                elif f in s.flags: g[y][x] = KN[kd[int(m)]][2:]
            s.grid[M.name] = g
        return s.grid[M.name]
    def mark(s, *e):
        """what to do, in order, for test/play.py: [where, what comes of it]"""
        if s.ev and s.ev[-1][2] == s.tok: s.ev[-1][1].append(e)
        else: s.ev.append([s.cur, [e], s.tok])
    def set(s, f, why=''):
        if f in s.flags or f == NOFLAG: return
        s.mark('flag', FN.get(f, f))
        s.flags.add(f); s.log.append((FN.get(f, f), why)); s.ch = True
        for M in MAPS.values():
            if any(p[0] == f for p in M.patches) or any(r[6] == f for r in M.rooms): s.grid.pop(M.name, None); s.dirty.add(M.name)
    def give(s, k, v, why):
        s.mark('give', k, v)
        s.items[k] = s.items.get(k, 0)+(1 if k != 'BOLTS' else v*5); s.got.append((k, v, why)); s.ch = True
        if k == 'TOOL': s.tools.add(TOOLS[v]); s.script('i_tool%d' % v, 'tool'); s.log.append(('** '+TOOLS[v], why)); s.dirty |= set(s.reach)
        elif k == 'KEY': d = why.split(' ')[0]; d = d if d[0] == 'd' and d[1:].isdigit() else 'world'; s.keys[d] = s.keys.get(d, 0)+max(1, v); s.dirty |= set(s.reach)
        elif k == 'BIGKEY': s.keys['big '+why.split(' ')[0]] = 1; s.dirty |= set(s.reach)
        elif k in ('CONSENT', 'GUN'): s.log.append(('** %s %d' % (k, v), why))
    # ---- what a script can do, over every answer
    def script(s, n, why):
        key = (n, len(s.flags), len(s.tools), tuple(sorted(s.q.items())), s.items.get('VOICE', 0), s.items.get('CONSENT', 0), s.items.get('SPARK', 0), s.items.get('CORE', 0))
        if key in s.done: return
        s.done.add(key); L = [l.strip() for l in scr.SCR[n].strip().split('\n') if l.strip() and not l.strip().startswith('//')]; lab = {l[1:].strip(): i for i, l in enumerate(L) if l[0] == ':'}; seen = set()
        def run(i):
            while i < len(L):
                if i in seen: return
                seen.add(i); l = L[i]; i += 1
                if l[0] == ':' : continue
                if re.match(r'^(\?\s*)?([A-Z0-9]+|-):', l): continue
                if l[0] == '|':
                    if '>' in l: run(lab[l.split('>')[1].strip()])
                    continue
                c, *r = l.split(); to = lab.get(l.split('>')[-1].strip()) if '>' in l else None
                if c == 'if':
                    f = r[0]; v = (flag(f.lstrip('!')) in s.flags) != (f[0] == '!')
                    if v: return run(to)
                elif c == 'ifq':
                    if s.q.get(r[0], 0) < int(r[2]): return run(to)
                elif c == 'ifless':
                    have = {'voices': 'VOICE', 'sparks': 'SPARK', 'cores': 'CORE', 'consents': 'CONSENT', 'cells': 'CELL', 'tins': 'TIN', 'keys': 'KEY'}.get(r[0]); n_ = s.items.get(have, 0) if have else int('GLIDE' in s.tools) if r[0] == 'kite' else 0 if r[0] == 'again' else 99
                    if n_ < int(r[1]): return run(to)
                elif c == 'pay': run(to)
                elif c == 'goto': return run(lab[r[0]])
                elif c == 'end': return
                elif c == 'on': s.set(flag(r[0]), n)
                elif c == 'give':
                    k = (n, i)
                    if k not in s.seen: s.seen.add(k); s.give(r[0], scr.val(r[0], r[1] if len(r) > 1 else 0), why+' '+n)
                elif c == 'quest':
                    v = 255 if r[1] == 'done' else int(r[1])
                    if v > s.q.get(r[0], 0): s.q[r[0]] = v; s.ch = True; s.mark('quest', r[0], v); s.log.append(('quest %s %s' % (r[0], r[1]), why))
                elif c == 'warp': s.spawn(r[0], int(r[1]), int(r[2]), n)
                elif c == 'night': [s.spawn('n%d' % k, *MAPS['n%d' % k].start, n) for k in range(1, 9)]
                elif c == 'ending': s.mark('ending', int(r[0])); s.log.append(('ENDING '+r[0], n)); s.ends = getattr(s, 'ends', set()) | {r[0]}
                elif c == 'shop' and int(r[0]) < len(story.SHOPS):
                    for it in story.SHOPS[int(r[0])]:
                        k = ('shop', int(r[0]), it[0], it[1])
                        if it[3] and k not in s.seen: s.seen.add(k); s.give(it[0], scr.val(it[0], it[1]) if it[0] in ('CHIP', 'GUN') else 0, 'shop %s' % r[0]); s.set(flag(it[3]), 'shop')
        run(0)
    def spawn(s, m, x, y, why):
        if m not in MAPS: return
        if MAPS[m].mode != 1:
            k = s.k(MAPS[m])[y][x]
            if k in SOLID | HOLE | LOW | {'HAZ', 'LEDGE', 'BLOCK', 'WARP'}: s.bad.add('%s: Wren arrives inside %s at %d,%d (from %s)' % (m, k, x, y, why))
        if (x, y) not in s.reach.setdefault(m, set()): s.reach[m].add((x, y)); s.dirty.add(m); s.ch = True; s.src.setdefault(m, why)
    # ---- walking
    def flood(s, M):
        R = s.reach.setdefault(M.name, set()); g = s.k(M); H, WW = len(g), len(g[0]); glide = 'GLIDE' in s.tools; cry = 'CRYO' in s.tools; fl = 'FLARE' in s.tools; dash = 'DASH' in s.tools; far = 5 if glide else 2; Q = deque(R); body = {(e[0], e[1]) for e in M.ents if NM[e[2]] in BODY and not e[6]}
        big = 'big '+M.name in s.keys; wsw = 'WRIT' in s.tools; cha = 'CHARGE' in s.tools; teth = 'TETHER' in s.tools
        def at(x, y): return s.k(M)[y][x] if 0 <= x < WW and 0 <= y < H else 'WALL'
        def tool_open(x, y, k):
            if k == 'WEB' and fl or k == 'CRACK' and cha or k == 'SCAN' and wsw or k == 'BIGLOCK' and big: s.crack(M, x, y, k); return True
            if k == 'LOCK' and s.auto:
                d = M.name if M.dng != 255 else 'world'
                if s.keys.get(d, 0) > s.used.get(d, 0): s.used[d] = s.used.get(d, 0)+1; s.crack(M, x, y, k); return True
            return False
        def ok(k): return k not in SOLID and k not in HOLE and k != 'LEDGE'
        # a door that a room shuts: Wren may come in by it, but from inside it opens only when the room is done
        shut = {(p[1], p[2]) for p in M.patches if p[0] & 0x4000 and M.rooms[p[0] & 0x3FFF][6] != NOFLAG and M.rooms[p[0] & 0x3FFF][6] not in s.flags}; own = {(p[1], p[2]): M.rooms[p[0] & 0x3FFF] for p in M.patches if p[0] & 0x4000}
        def held(x, y, c): r = own[c]; return (x, y) not in own and r[0] < x < r[0]+r[2]-1 and r[1]+1 < y < r[1]+r[3]-1
        while Q:
            x, y = Q.popleft()
            if M.mode != 1 and at(x, y) in ('WARP', 'STAIR'): continue      # stepping there leaves the map, so nobody walks on across it
            for dx, dy in DIRS:
                for n in range(1, far+2):
                    a, b = x+dx*n, y+dy*n; k = at(a, b)
                    if (a, b) in body or (a, b) in shut and held(x, y, (a, b)): break
                    if k == 'BLOCK': k = 'FLOOR'
                    if k == 'GLASS' and dash and n == 1:      # a dash ends one cell behind the glass; with no room there Wren bounces back
                        m = 2
                        while at(x+dx*m, y+dy*m) == 'GLASS': m += 1
                        c = x+dx*m, y+dy*m
                        if ok(at(*c)) and at(*c) not in LOW and c not in body and c not in R: R.add(c); Q.append(c)
                        break
                    if k in SOLID:
                        if n == 1 and tool_open(a, b, k): g = s.k(M); k = at(a, b)
                        if k in SOLID: break
                    if k == 'LEDGE':
                        if dy == 1 and n == 1:
                            for j in (2, 3):
                                if ok(at(x, y+j)) and (x, y+j) not in body: (x, y+j) in R or (R.add((x, y+j)), Q.append((x, y+j))); break
                        break
                    if k == 'WATER' and cry: k = 'FLOOR'
                    if ok(k):
                        if (a, b) not in R: R.add((a, b)); Q.append((a, b))
                        if n == 1 and k not in LOW and k != 'HAZ' and not glide: break
                        if n == 1 and glide and k not in LOW and ok(at(a+dx, b+dy)): break
                        # with a glider Wren can sail on over holes; keep looking
                if teth and at(x, y) != 'POST':      # the rope is for solid ground; from the top of a post it would only be a trick
                    for n in range(1, 7):
                        a, b = x+dx*n, y+dy*n; k = at(a, b)
                        if k == 'POST':
                            if n <= 5:
                                for q in ((a, b), (a+dx, b+dy), (a+2*dx, b+2*dy), (a+dy, b+dx), (a-dy, b-dx)):
                                    if ok(at(*q)) and q not in R and q not in body: R.add(q); Q.append(q)
                            break
                        if k in SOLID or k == 'BLOCK': break
    def crack(s, M, x, y, k):
        s.cur = (M.name, 'O', x, y, k); s.tok += 1
        for p in M.patches:
            if p[1] == x and p[2] == y and not p[0] & 0x4000: s.set(p[0], '%s %s' % (M.name, k)); s.opened.append((M.name, x, y, k)); break
        else: raise SystemExit('%s: %s at %d,%d has no patch' % (M.name, k, x, y))
        s.k(M)[y][x] = 'FLOOR'
        for p2 in M.patches:
            if p2[0] == p[0]: s.k(M)[p2[2]][p2[1]] = 'FLOOR'
    def room_ok(s, M, i):
        X, Y, w, h, cond, fl, f = M.rooms[i]; g = s.k(M); P = [NM[e[2]] for e in M.ents if X <= e[0] < X+w and Y <= e[1] < Y+h]
        if cond == 2:
            pl = [e for e in M.ents if NM[e[2]] == 'PLATE' and X <= e[0] < X+w and Y <= e[1] < Y+h]; hard = sum(1 for e in pl if not e[3]); bl = sum(r[X:X+w].count('BLOCK') for r in g[Y:Y+h])
            if 'LAMP' in P and 'FLARE' not in s.tools: return False
            if hard > bl+1+('ECHO' in s.tools): return False
            if not pl and 'LAMP' not in P: s.bad.add('%s room %d: nothing to switch on' % (M.name, i))
            return True
        if cond == 3: return f in s.flags
        if cond == 1 and not any(e in build.FOE or e.startswith('B_') for e in P): s.bad.add('%s room %d,%d: nobody to fight' % (M.name, X//10, Y//8))
        return True
    def look(s, M):
        """use everything next to a reached cell"""
        R = s.reach.get(M.name, set())
        if not R: return
        g = s.k(M); side = M.mode == 1
        for i, r in enumerate(M.rooms):
            if any((r[0] < x < r[0]+r[2]-1 and r[1] < y < r[1]+r[3]-1) for x, y in R) and r[4] in (1, 2) and s.room_ok(M, i): s.cur = (M.name, 'R', i); s.tok += 1; s.set(r[6], M.name+' room')
        for j, e in enumerate(M.ents):
            x, y, t, a, f, arg, cond = e; n = NM[t]; key = (M.name, j); s.cur = (M.name, 'E', j); s.tok += 1
            if cond and ((cond & 0x7FFF) in s.flags) == bool(cond & 0x8000): continue
            if n in ('NPC', 'SIGN'):
                if any((x+dx*i, y+dy*i) in R for dx, dy in DIRS for i in (0, 1)) or side or any((x+i, y+j_) in R for i in (-1, 0, 1) for j_ in (-1, 0, 1)): s.seen.add(key); s.script(scr.ORDER[arg-1], M.name)
                continue
            if key in s.seen and n != 'TRIG': continue
            near = side or (x, y) in R or any((x+dx, y+dy) in R for dx, dy in DIRS)
            if not near and n in ITEMT | {'SWITCH', 'LAMP'}:
                for dx, dy in DIRS:
                    for i in range(1, 7 if n != 'SWITCH' else 8):
                        q = (x+dx*i, y+dy*i); k = g[q[1]][q[0]] if 0 <= q[1] < len(g) and 0 <= q[0] < len(g[0]) else 'WALL'
                        if k in SOLID or k == 'BLOCK': break
                        if q in R and (n == 'SWITCH' or n == 'LAMP' and 'FLARE' in s.tools or 'TETHER' in s.tools and i <= 5): near = True
            if n == 'TRIG': near = near or any(abs(p-x) < max(1, a//2) and abs(q-y) < max(1, a//2) for p, q in R)
            if not near: continue
            if n in ITEMT and n != 'HEART' and n != 'COIN' and g[y][x] in SOLID: s.bad.add('%s: %s inside a wall at %d,%d' % (M.name, n, x, y))
            s.seen.add(key)
            if n == 'TRIG':
                if f != NOFLAG and f in s.flags and key in s.done: continue
                s.done.add(key); s.script(scr.ORDER[arg-1], M.name); s.set(f, M.name)
            elif n == 'CHEST': s.give(IN[arg & 255], arg >> 8, M.name); s.set(f, M.name)
            elif n in ITEMT:
                if n not in ('HEART', 'COIN'): s.give({'CHIPI': 'CHIP'}.get(n, n), arg if n not in ('KEY',) else 1, M.name); s.set(f, M.name)
            elif n == 'SWITCH' or n == 'PLATE' or n == 'LAMP':
                if n != 'LAMP' or 'FLARE' in s.tools: s.set(f, M.name+' '+n)
                else: s.seen.discard(key)
            elif n.startswith('B_'): s.set(f, M.name+' beaten')
            elif n in build.FOE and f != NOFLAG: s.set(f, M.name+' foe')
        for i, e in enumerate(M.exits):
            if (M.name, i) in s.exits: continue
            x, y, w, h, to, tx, ty, d = e
            if side or any((a, b) in R for a in range(x, x+w) for b in range(y, y+h)): s.exits.add((M.name, i)); s.spawn(to, tx, ty, M.name)
    def visit_side(s, M):
        """a proved stage: with the tools it was proved with, everything in it is open; without, only the end Wren came in by"""
        if M.cond == 255: s.reach[M.name] = {(-1, -1)}; s.look(M); return      # a mail run: the kite brings Wren in, the game brings Wren out
        _, tools, _, ends = CONDS[M.cond]; have = sum(1 << TOOLS.index(t) for t in s.tools)
        if tools & ~have: s.weak = getattr(s, 'weak', set()) | {M.name}; return
        s.reach[M.name] = {(-1, -1)}; s.look(M)
    def go(s, m, x, y, only=None):
        s.src = {}; s.ch = True; s.spawn(m, x, y, 'start'); n = 0
        while s.ch:
            s.ch = False; n += 1
            for M in list(MAPS.values()):
                if only and M.name not in only: continue
                if M.name in s.reach:
                    if M.mode == 1: s.visit_side(M); continue
                    if M.name in s.dirty: s.dirty.discard(M.name); s.flood(M)
                    s.look(M)
        return s
def keys(n):
    """can the small keys of dungeon n be spent in a way that leaves Wren stuck?"""
    D = MAPS['d%d' % n]; tools = set(TOOLS[:n-1]); name = D.name; worst = []; memo = set(); fl0 = {flag('cons%d' % i) for i in range(1, n)} | {flag('moth')}
    allL = {p[0] for p in D.patches if FN.get(p[0], '').startswith(name+'_L_')}
    def rec(op):
        op = frozenset(op)
        if op in memo: return
        memo.add(op); w = W(tools, fl0 | set(op)); w.auto = False; w.go(name, *D.start, only={name}); have = w.keys.get(name, 0)-len(op); g = w.k(D); near = set()
        for p in D.patches:
            if p[0] in allL and p[0] not in op and any((p[1]+dx, p[2]+dy) in w.reach[name] for dx, dy in DIRS): near.add(p[0])
        if have <= 0 and near: worst.append((sorted(FN[o] for o in op), 'locked out of', sorted(FN[x] for x in near)))
        if have > 0:
            for f in near: rec(op | {f})
    rec(()); return worst, len(allL)
def stuck(w):
    """cells Wren can get into but not out of again"""
    return []
def main():
    t0 = time.time(); w = W().go(*places.START); v = '-v' in sys.argv; err = 0
    if v: print('\n'.join('%-28s %s' % l for l in w.log))
    else: print('order: '+', '.join('%s (%s)' % (a[3:], b) for a, b in w.log if str(a).startswith('** ')))
    for M in MAPS.values():
        if M.name not in w.reach: print('NEVER SEEN: map', M.name); err += 1; continue
        if M.mode == 1: continue
        miss = ['%s %d,%d%s' % (NM[e[2]], e[0], e[1], ' ('+FN.get(e[6] & 0x7FFF, '?')+')' if e[6] else '') for j, e in enumerate(M.ents) if (M.name, j) not in w.seen and NM[e[2]] not in ('BLADE', 'JET', 'PLAT', 'CANNON') and not e[6] & 0x8000 and not (NM[e[2]] in build.FOE and e[4] == NOFLAG)]
        ex = ['%d,%d -> %s' % (e[0], e[1], e[4]) for i, e in enumerate(M.exits) if (M.name, i) not in w.exits and not any((M.name, k) in w.exits and q[4:7] == e[4:7] and abs(q[0]-e[0])+abs(q[1]-e[1]) == 1 for k, q in enumerate(M.exits))]; ro = [i for i, r in enumerate(M.rooms) if not any(r[0] <= x < r[0]+r[2] and r[1] <= y < r[1]+r[3] for x, y in w.reach[M.name])]
        if miss: print(M.name, 'out of reach:', '; '.join(miss)); err += 1
        if ex: print(M.name, 'doors never used:', '; '.join(ex)); err += 1
        if ro: print(M.name, 'rooms never seen:', [(M.rooms[i][0]//10, M.rooms[i][1]//8) for i in ro]); err += 1
    for b in sorted(w.bad): print(b); err += 1
    q = [n for n in scr.QID if w.q.get(n, 0) != 255]
    if q: print('jobs that cannot be finished:', q); err += 1
    used = {f for M in MAPS.values() for p in M.patches for f in [p[0]] if not f & 0x4000}; shut = sorted(FN[f] for f in used if f not in w.flags)
    if shut: print('never opened:', shut); err += 1
    ask = set(re.findall(r'^\s*if !?(\w+)', '\n'.join(scr.SCR.values()), re.M)); setf = {FN[f] for f in w.flags if f in FN}; un = sorted(a for a in ask if a not in setf)
    if un: print('asked about but never true:', un)
    for n in range(1, 10):
        if 'd%d' % n in MAPS:
            b, k = keys(n)
            if b: print('d%d keys: %d ways to get stuck, such as %s' % (n, len(b), b[0])); err += 1
    print('items', {k: v for k, v in sorted(w.items.items())}, ' ends', getattr(w, 'ends', None)); print('%d problems, %.1fs' % (err, time.time()-t0)); return err
if __name__ == '__main__': sys.exit(min(1, main()))
