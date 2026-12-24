"""Plays the whole game with the buttons, from the first bed to the last question. What to do next comes from tools/reach.py; how to do
it is worked out here from what the console shows: it walks, jumps, pushes blocks, uses the tools, talks, fights. Wren can't be hurt
('god'), because the question is only: can everything be done? (test/fight.py asks how hard it is.)
  python play.py OUTDIR [first [last]]   events first..last; starts from OUTDIR/<first>.pkl if there is one: the saved game is kept every 20 events."""
import ctypes, heapq, os, pickle, subprocess, time
from bot import *
import reach, places, scr, build, story
from build import MAPS, NOFLAG, CONDS
from tiles import KN
from ents import TOOLS, FIRST_STAY
KS = [k[2:] for k in KN]; KI = {k: i for i, k in enumerate(KS)}; FL = reach.FL; FL.update(NM['flags']); FN = {v: k for k, v in FL.items()}
SOLIDK = {KI[k] for k in ('WALL', 'CRACK', 'WEB', 'GLASS', 'LOCK', 'BIGLOCK', 'SHUT', 'BRICK', 'QBLOCK', 'SCAN', 'BLOCK')}; NOLAND = SOLIDK | {KI[k] for k in ('PIT', 'WATER', 'LEDGE', 'HAZ', 'POST')}; LOWK = {KI['LOW'], KI['CRATE'], KI['GRASS']}
OUTK = {KI['WARP'], KI['STAIR']}; NOSHOT = {KI[k] for k in ('WALL', 'CRACK', 'WEB', 'GLASS', 'LOCK', 'BIGLOCK', 'SHUT', 'BRICK', 'QBLOCK', 'SCAN', 'BLOCK', 'CRATE')}
DIR = ((1, 0, 'r'), (0, 1, 'd'), (-1, 0, 'l'), (0, -1, 'u')); BODY = {E[k] for k in ('NPC', 'SIGN', 'CHEST', 'SWITCH', 'LAMP', 'TRAM', 'REST')}
INF = 1e9
LIB = os.path.join(ROOT, 'build', 'libsim.dylib'); SRC = [os.path.join(ROOT, 'tools', 'sim.c'), os.path.join(ROOT, 'src', 'phys.h')]
if not os.path.exists(LIB) or os.path.getmtime(LIB) < max(map(os.path.getmtime, SRC)): subprocess.check_call(['cc', '-O2', '-Wno-unused-result', '-shared', '-o', LIB+str(os.getpid()), SRC[0]]); os.replace(LIB+str(os.getpid()), LIB)
SIM = ctypes.CDLL(LIB); SIM.live.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_int]; SIM.live.restype = ctypes.c_char_p
ITEMS = {E[k] for k in ('HEART', 'COIN', 'TIN', 'KEY', 'SPARK', 'CELL', 'VOICE', 'CHIPI', 'CORE', 'CONSENT', 'RELIC')}
class Fail(Exception): pass
class Play(Bot):
    def __init__(s, *a, **k):
        super().__init__(*a, **k); s.pf = 0; s.ban = {}; s.talks = 0; s.note = []; s.cache = {}; s.plan_ans = []; s.quiet = False; s.solving = False; s.notyet = set()
        s.pb.hook_register(0, s.a('play_frame'), s.beat, None)
    def beat(s, _): s.pf += 1
    def adv(s, n=1, keys=None):
        if keys is not None: s.hold(keys)
        s.pb.tick(n, False); s.n += n
    def frames(s, n):
        """n frames of play (the game may take two screens for a busy one)"""
        t = s.pf+n
        for _ in range(n*4):
            s.pb.tick(1, False); s.n += 1
            if s.pf >= t: return
    # ---- what is going on
    def fl(s, f): return s.pb.memory[s.a('g')+SV['flags'][0]+(f >> 3)] >> (f & 7) & 1
    def cond(s, c): return not c or bool(s.fl(c & 0x7FFF)) != bool(c & 0x8000)
    def tool(s, n): return s.sv('tools') >> TOOLS.index(n) & 1
    @property
    def px(s): return s.g16('p_x')/16
    @property
    def py(s): return s.g16('p_y')/16
    @property
    def z(s): z = s.g16('p_z'); return z-65536 if z > 32767 else z
    @property
    def cell(s): return s.g('p_x', 1), s.g('p_y', 1)
    @property
    def M(s): return MAPS[s.map]
    def cursor(s):
        o = s.pb.memory[0xFE00:0xFEA0]; return any(o[i+2] == 246 and 16 < o[i] < 160 for i in range(0, 160, 4))
    def state(s): return ' '.join('%s=%d' % (k, s.g(k)) for k in ('mapid', 'side', 'p_st', 'p_gnd', 'go_map', 'box_on', 'wy_n', 'room_state', 'hitstop', 'boss_max', 'p_hide'))+' z=%d pf=%d' % (s.z, s.pf)
    def settle(s, ans=None, lim=1200):
        """goes along with whatever is being said or shown until Wren can walk again"""
        ans = list(ans if ans is not None else s.plan_ans); calm = 0; s.asked = 0; stuck = 0
        for i in range(lim):
            pf = s.pf
            if s.g('p_hide') and not s.g('box_on') and s.fl(FL['the_end']): return      # the last pictures: nobody walks again after those
            if s.g('box_on'):
                calm = 0; s.talks += 1
                if s.cursor():
                    k = ans.pop(0) if ans else 0; s.asked += 1
                    for _ in range(k): s.adv(3, 'd'); s.adv(3, '')
                    s.adv(3, 'a'); s.adv(5, '')
                else: s.adv(2, 'a'); s.adv(3, '')
                continue
            s.adv(3, '')
            if s.pf == pf:
                stuck += 1
                if stuck > 14 and s.g('wy_n') == 0: s.adv(3, 'b'); s.adv(6, '')
                elif stuck > 60: s.adv(3, 'a'); s.adv(6, '')          # a picture, or a level gained
                continue
            stuck = 0
            if s.g('go_map') == 255 and s.g('p_st') == 0 and (s.g('side') or s.still()): calm += 1
            else: calm = 0
            if calm > 2: s.plan_ans = []; return True
        raise Fail('never comes back to play: '+s.state())
    # ---- the map
    def stamp(s): return (bytes(s.pb.memory[s.a('g')+SV['flags'][0]:s.a('g')+SV['flags'][0]+248]), s.sv('tools'), bytes(s.pb.memory[s.a('g')+SV['keys'][0]:s.a('g')+SV['keys'][0]+11]), s.sv('trams') & 128)
    def paper(s, M):
        kd = M.ts.kind; g = [[int(kd[int(v)]) for v in r] for r in M.m]
        for f, x, y, m, m2 in M.patches:
            if f & 0x4000: g[y][x] = int(kd[int(m2)])
            elif s.fl(f): g[y][x] = int(kd[int(m)])
        return g
    def grid(s):
        M = s.M; H, W = M.m.shape; b = bytes(s.pb.memory[0xD000:0xE000]); k = bytes(s.pb.memory[0xC300:0xC400]); st = 256 if M.mode == 1 else 64
        return [[k[b[y*st+x]] for x in range(W)] for y in range(H)]
    def bodies(s, M, live):
        o = {(e[0], e[1]) for e in M.ents if e[2] in BODY and s.cond(e[6])}
        if live:
            for e in s.ents():
                if e['type'] in BODY: o.add((int(e['x'])//16, int(e['y'])//16))
        return o
    def world(s, M, live):
        g = s.grid() if live else s.paper(M); doors = {(p[1], p[2]) for p in M.patches if p[0] & 0x4000}; pits = set()
        if live:
            for (x, y) in doors:
                if g[y][x] == KI['SHUT'] or g[y][x] in SOLIDK: g[y][x] = KI['FLOOR']; pits.add((x, y))
        return g, s.bodies(M, live), pits
    def flood(s, M, start, live=False, g=None):
        """cheapest ways from a cell: {cell: (cost, cell before, how)}"""
        g, body, doors = g or s.world(M, live); H, W = len(g), len(g[0]); T = {t for i, t in enumerate(TOOLS) if s.sv('tools') >> i & 1}; far = 5 if 'GLIDE' in T else 2; d9 = 9 if M.dng == 255 else M.dng
        keys = s.sv('keys', d9); big = M.dng != 255 and (s.sv('big') >> M.dng & 1 if M.dng < 8 else s.sv('trams') >> 7); best = {start: (0, None, None)}; Q = [(0, start)]; fin = set()
        def at(x, y): return g[y][x] if 0 <= x < W and 0 <= y < H else 1
        def put(c, b, how, cost):
            if (M.name, b, how) in s.ban: cost += 60*s.ban[(M.name, b, how)]
            if c < best.get(b, (INF,))[0]: best[b] = (c+0, None, None)
        def opens(k):
            return 3 if k == KI['LOCK'] and keys else 3 if k == KI['BIGLOCK'] and big else 4 if k == KI['WEB'] and 'FLARE' in T else 12 if k == KI['CRACK'] and 'CHARGE' in T else 4 if k == KI['SCAN'] and 'WRIT' in T else 9 if k == KI['BLOCK'] else 0
        def relax(a, c, b, how, cost):
            if not (0 <= b[0] < W and 0 <= b[1] < H) or b in body: return
            cost += 40*s.ban.get((M.name, a, b), 0); n = c+cost
            if n < best.get(b, (INF,))[0]: best[b] = (n, a, how); heapq.heappush(Q, (n, b))
        while Q:
            c, a = heapq.heappop(Q)
            if a in fin: continue
            fin.add(a); x, y = a
            if at(x, y) in OUTK and a != start: continue      # stepping there leaves the map
            for dx, dy, ch in DIR:
                k = at(x+dx, y+dy); b = (x+dx, y+dy)
                if k == KI['LEDGE']:
                    if dy == 1:
                        for j in (2, 3):
                            if at(x, y+j) not in NOLAND: relax(a, c, (x, y+j), ('ledge', ch, j), 3); break
                    continue
                o = opens(k)
                if k == KI['BLOCK'] and at(x+2*dx, y+2*dy) not in (0, KI['PLATE'], KI['PIT'], KI['ICE']): o = 0
                if o: relax(a, c, b, ('open', ch, k), o+1)
                elif k == KI['GLASS'] and 'DASH' in T:
                    n = 1
                    while at(x+dx*n, y+dy*n) == KI['GLASS']: n += 1
                    if at(x+dx*n, y+dy*n) not in NOLAND | LOWK: relax(a, c, (x+dx*n, y+dy*n), ('dash', ch, n), 4)
                elif k == KI['WATER'] and 'CRYO' in T: relax(a, c, b, ('ice', ch, 1), 3)
                elif k not in NOLAND and k not in LOWK: relax(a, c, b, ('walk', ch, 1), 1 if b not in doors else 4)
                elif k == KI['GRASS']: relax(a, c, b, ('cut', ch, 1), 3)
                elif k == KI['CRATE']: relax(a, c, b, ('cut', ch, 1), 3)
                # over something
                if at(x, y) not in (KI['WATER'],):
                    for n in range(1, far+1):
                        q = at(x+dx*n, y+dy*n)
                        if q in SOLIDK or q == KI['LEDGE'] or (x+dx*n, y+dy*n) in body: break
                        t = (x+dx*(n+1), y+dy*(n+1)); kt = at(*t)
                        if kt not in NOLAND and kt not in LOWK and kt not in OUTK and any(at(x+dx*i, y+dy*i) in NOLAND or at(x+dx*i, y+dy*i) in LOWK for i in range(1, n+1)): relax(a, c, t, ('jump', ch, n+1), 3+n)
                if 'TETHER' in T:
                    for n in range(1, 6):
                        q = at(x+dx*n, y+dy*n)
                        if q == KI['POST']:
                            if n > 1:
                                p = (x+dx*n, y+dy*n)       # Wren lands on the post and steps off it
                                for e in ((p[0]+dx, p[1]+dy), (p[0]+dy, p[1]+dx), (p[0]-dy, p[1]-dx)):
                                    if at(*e) not in NOLAND and at(*e) not in LOWK: relax(a, c, e, ('hook', ch, n), 6 if e == (p[0]+dx, p[1]+dy) else 7)
                            break
                        if q in SOLIDK: break
        return best
    @staticmethod
    def way(best, b):
        o = []
        while best[b][1] is not None: c, a, how = best[b]; o.append((a, how, b)); b = a
        return o[::-1]
    # ---- moving
    def steer(s, tx, ty, tol=2.0):
        dx, dy = tx-s.px, ty-s.py; return ('r' if dx > tol else 'l' if dx < -tol else '')+('d' if dy > tol else 'u' if dy < -tol else '')
    def to_px(s, tx, ty, tol=2.5, lim=80, step=2):
        """walks to a spot. False when something is in the way"""
        still = 0; last = None; m = s.g('mapid')
        for i in range(lim):
            if s.g('box_on') or s.g('mapid') != m or s.g('go_map') != 255: return 'event'
            k = s.steer(tx, ty, tol)
            if not k: s.adv(1, ''); return True
            pf = s.pf; s.adv(step, k); p = (s.g16('p_x'), s.g16('p_y'))
            if s.pf == pf: continue
            still = still+1 if p == last else 0; last = p
            if still > 10: s.hold(''); return False
        s.hold(''); return False
    def to_cell(s, x, y, tol=2.5): return s.to_px(x*16+8, y*16+8, tol)
    def face(s, ch): s.adv(2, ch); s.adv(1, '')
    def use_tool(s, n, ch):
        s.svw('tool', TOOLS.index(n)); s.adv(1, ''); s.face(ch); s.adv(2, ch+'e'); s.adv(3, ch); s.adv(2, '')
    def rest(s, n=60):
        for _ in range(n):
            s.adv(2, '')
            if s.g('p_st') == 0 and s.still(): return True
        return False
    def still(s): z = s.z; return z <= 0 or z == 128 and s.g('p_base') == 1
    def get_down(s, ch):
        """off the top of a post"""
        for _ in range(40):
            if s.z <= 0: return
            s.adv(2, ch)
        s.adv(2, '')
    def do(s, step):
        """one step of a way. True if Wren ends up where it leads"""
        a, (how, ch, n), b = step; dx, dy = next((d[0], d[1]) for d in DIR if d[2] == ch); m = s.g('mapid')
        r = s.to_cell(*a, tol=5 if how == 'walk' else 2) if how != 'ice' or True else True
        if r == 'event': return 'event'
        if not r and s.cell != a: return False
        if how == 'walk':
            live = s.grid()
            if live[b[1]][b[0]] == KI['SHUT'] or live[b[1]][b[0]] in SOLIDK: return False
            r = s.to_px(b[0]*16+8, b[1]*16+8, 3.0); return r if r == 'event' else s.cell == b
        if how == 'cut':
            if s.grid()[b[1]][b[0]] in LOWK: s.adv(2, ch); s.adv(4, ch+'b'); s.adv(14, '')
            r = s.to_px(b[0]*16+8, b[1]*16+8, 3.0); return r if r == 'event' else s.cell == b
        if how == 'open':
            for t in range(4):
                k = s.grid()[b[1]][b[0]]
                if k not in SOLIDK: break
                if k == KI['WEB']: s.use_tool('FLARE', ch); s.adv(30, '')
                elif k == KI['SCAN']: s.use_tool('WRIT', ch); s.adv(40, '')
                elif k == KI['CRACK']:
                    s.to_px(a[0]*16+8+dx*3, a[1]*16+8+dy*3, 1.5); s.use_tool('CHARGE', ch); s.adv(110, '')
                elif k in (KI['LOCK'], KI['BIGLOCK']): s.adv(24, ch); s.adv(4, '')
                elif k == KI['BLOCK']:
                    for q in range(30):
                        s.adv(3, ch)
                        if s.grid()[b[1]][b[0]] != k: break
                    s.adv(20, '')
                else: return False
                if s.g('box_on'): return 'event'
            r = s.to_px(b[0]*16+8, b[1]*16+8, 3.0); return r if r == 'event' else s.cell == b
        if how == 'ice':
            for t in range(3):
                if s.grid()[b[1]][b[0]] != KI['WATER']: break
                s.use_tool('CRYO', ch); s.adv(16, '')
            else: return False
            r = s.to_px(b[0]*16+8, b[1]*16+8, 4.0); return r if r == 'event' else s.cell == b
        if how == 'ledge':
            for i in range(40):
                s.adv(2, 'd')
                if s.g('p_st') == 7: break
            s.rest(); return s.cell[1] >= b[1]-1
        if how == 'dash':
            s.to_px(a[0]*16+8+dx*3, a[1]*16+8+dy*3, 1.5); s.use_tool('DASH', ch); s.rest(); return (s.cell[0]-a[0])*dx+(s.cell[1]-a[1])*dy >= n      # anywhere behind the glass
        if how == 'hook':
            s.use_tool('TETHER', ch); s.adv(6, ''); s.rest(90); s.adv(4, ''); s.rest()
            if s.z == 128: s.to_px((a[0]+dx*n)*16+8, (a[1]+dy*n)*16+8, 2, lim=20); s.to_cell(*b); s.get_down(ch)
            return abs(s.cell[0]-b[0])+abs(s.cell[1]-b[1]) <= 1 and s.cell != a
        if how == 'jump':
            ex = a[0]*16+8+dx*5.5, a[1]*16+8+dy*5.5; s.to_px(*ex, 1.2, lim=24, step=1); s.adv(1, ''); tx, ty = b[0]*16+8, b[1]*16+8
            s.adv(1, ch+'a')
            for i in range(110):
                left = (tx-s.px)*dx+(ty-s.py)*dy; s.adv(1, ('' if left < 1 else ch)+'a')
                if s.g('go_map') != 255 or s.g('box_on'): return 'event'
                if i > 6 and s.z <= 0 and s.g('p_st') == 0 and s.g16('p_vz') == 0: break
                if s.g('p_st') == 2: s.rest(90); return False
            s.adv(2, ''); return s.cell == b
        raise Fail(how)
    def lockin(s):
        """a room that has to be finished first?"""
        if s.solving or s.g('room_no') == 255 or not s.M.rooms: return
        R = s.M.rooms[s.g('room_no')]
        if s.g('room_state') == 1 and R[4] in (1, 2) and R[5] & 1 and (s.map, s.g('room_no'), s.sv('tools')) not in s.notyet: s.solve()
    def go_cell(s, want, tries=40):
        """to one of these cells on this map. Returns False if there is no way, 'event' if something happened"""
        for t in range(tries):
            s.lockin(); M = s.M
            if s.cell in want: return True
            best = s.flood(M, s.cell, True); c = min((w for w in want if w in best), key=lambda w: best[w][0], default=None)
            if c is None:
                if s.g('room_state') == 1 and not s.solving and M.rooms and M.rooms[s.g('room_no')][4] in (1, 2): s.solve(); continue
                return False
            for st in s.way(best, c):
                rm = s.g('room_no'); m = s.g('mapid'); r = s.do(st)
                if r == 'event' or s.g('mapid') != m or s.g('go_map') != 255: s.settle(); return True if s.g('mapid') == m and s.cell in want else 'event'
                if not r and os.environ.get('V'): print('      cannot', M.name, st, 'now at', s.cell, '%.1f %.1f' % (s.px, s.py), 'kind', s.grid()[st[2][1]][st[2][0]], s.state())
                if not r: k = (M.name, st[0], st[2]); s.ban[k] = s.ban.get(k, 0)+1; s.settle(); break
                if s.g('room_no') != rm: s.settle(); s.lockin(); break
            s.adv(1, '')
        return s.cell in want
    # ---- between maps
    def near_cells(s, M, x, y, reach_=1): return [(x+dx*reach_, y+dy*reach_) for dx, dy, _ in DIR]
    def route(s, name, goal):
        """goal(best, M) -> cost or None. The exit to take first, or [] when already there, or None"""
        v = s.stamp(); s.cache = s.cache if s.cache.get('v') == v else {'v': v}; best_goal = (INF, None); seen = set(); Q = [(0, 0, s.map, s.cell, [])]; n = 0; tm = s.sv('tools')
        while Q:
            c, _, m, at, path = heapq.heappop(Q)
            if c >= best_goal[0]: break
            if (m, at) in seen: continue
            seen.add((m, at)); M = MAPS[m]; first = not path
            if M.mode == 1:
                if m == name: best_goal = (c, path); continue
                _, tools, _, ends = CONDS[M.cond]
                for e in M.exits:
                    here = abs(e[0]-at[0]) < 8
                    if not here and not first and tools & ~tm: continue
                    n += 1; heapq.heappush(Q, (c+(6 if here else 10+abs(e[0]-at[0]))+300*s.ban.get(('side', M.name, e[0]), 0), n, e[4], (e[5], e[6]), path+[(m, e)]))
                continue
            if first: fl_ = s.flood(M, at, True)
            else:
                k = (m, at)
                if k not in s.cache: s.cache[k] = s.flood(M, at)
                fl_ = s.cache[k]
            if m == name:
                q = goal(fl_, M)
                if q is not None and c+q < best_goal[0]: best_goal = (c+q, path)
            for e in M.exits:
                q = min(((fl_[(x, y)][0], (x, y)) for x in range(e[0], e[0]+e[2]) for y in range(e[1], e[1]+e[3]) if (x, y) in fl_), default=None)
                if q: n += 1; heapq.heappush(Q, (c+q[0]+12+30*s.ban.get(('exit', m, tuple(e)), 0), n, e[4], (e[5], e[6]), path+[(m, e)]))
        return best_goal[1]
    def travel(s, name, goal, lim=40):
        for i in range(lim):
            p = s.route(name, goal)
            if p is None: raise Fail('no way to %s from %s %s' % (name, s.map, s.cell))
            if not p: return True
            m, e = p[0]
            if s.M.mode == 1: s.side_exit(e); continue
            r = s.go_cell({(x, y) for x in range(e[0], e[0]+e[2]) for y in range(e[1], e[1]+e[3])}); s.settle()
            if s.map == m and r is not False and s.cell != (0, 0) and s.cell[0] in range(e[0], e[0]+e[2]) and s.cell[1] in range(e[1], e[1]+e[3]):
                s.adv(30, ''); s.settle()
                if s.map == m: s.note.append('exit %s %s does nothing' % (m, e)); s.ban[('exit', m, tuple(e))] = 9
            elif s.map == m and r is False: s.ban[('exit', m, tuple(e))] = s.ban.get(('exit', m, tuple(e)), 0)+1
        raise Fail('too many legs to '+name)
    # ---- side stages: the simulator finds the way from where Wren is, the buttons follow it
    def side_state(s):
        vx, vy = s.g('p_vx'), s.g('p_vy'); vx -= 256*(vx > 127); vy -= 256*(vy > 127); st = {0: 0, 3: 2, 4: 3, 5: 4}.get(s.g('p_st'), 0); return s.g16('p_x'), s.g16('p_y'), vx, vy, s.g('p_gnd'), st
    def plats(s):
        o = {}
        for i in range(14):
            b = list(s.pb.memory[0xC400+32*i:0xC400+32*i+32])
            if b[0] == E['PLAT']:
                x, y, vx, vy, t, t2, a = b[2] | b[3] << 8, b[4] | b[5] << 8, b[8], b[9], b[12], b[13], b[23]; vx -= 256*(vx > 127); vy -= 256*(vy > 127); per = t2 or b[24] or 64; o[b[22]] = (x, y, a, per, vx, vy, t, b[1])
        return o
    def side_plan(s, target, sd, hor=0, win='22'):
        """jumping comes first; a road of ice only where there is no other way"""
        s.iced = False; p = s.side_plan1(target, sd, hor, win)
        if p is None and s.sv('tools') & 8 and any('%' in r for r in CONDS[s.M.cond][0]): s.iced = True; p = s.side_plan1(target, sd, hor, win)
        return p
    def side_plan1(s, target, sd, hor=0, win='22'):
        M = s.M; g = s.grid(); H, W = len(g), len(g[0]); T = s.sv('tools'); C = {KI[k]: c for k, c in dict(WALL='#', THRU='=', SPIKE='^', BRICK='B', QBLOCK='?', SPRING='S', ICE='i', FROZEN='i', CRATE='C', GLASS='Y', CRACK='X', WEB='W', POST='Q', LOCK='L', CONVL='<', CONVR='>', LADDER='H', WATER='~', HAZ='~', SHUT='#', BLOCK='#', LOW='#').items()}
        rows = CONDS[M.cond][0]; o = []
        for y in range(H):
            r = ''
            for x in range(W):
                c = C.get(g[y][x], '.')
                if c == 'X' and T & 4 or c == 'W' and T & 2 or c == 'C' or c == 'L' and s.sv('keys', 9): c = '.'
                if c == '~' and rows[y][x] == '%' and s.iced: c = 'i'
                r += c
            o.append(r)
        s.side_rows = o; pl = []; live = s.plats()
        for j, e in enumerate(M.ents):
            if e[2] != E['PLAT']: continue
            a, b = e[3], e[5] or 64
            if j in live:
                x, y, k, per, vx, vy, t, st = live[j]
                if k == 2: pl.append((x, y, 2, 0, 0)) if st < 2 else None
                elif st == 0: pl.append((x, y, k, per, 0))
                else:
                    fw = (vy if k else vx) > 0; v = t if fw else per-t; pl.append((x-(0 if k else v*12), y-(v*12 if k else 0), k, per, t if fw else per+t))
            else: pl.append((e[0]*256+128, e[1]*256+255, a, b if a != 2 else 0, 0))
        x, y, vx, vy, gn, st = s.side_state(); txt = '%d %d %d %d\n%s\n%d\n%s\n1\n%d %d\n%d %d %d %d %d %d %d %d %d %d %d %d\n' % (W, H, T & ~8, M.dk, '\n'.join(o), len(pl), '\n'.join('%d %d %d %d %d' % q for q in pl), *target, x, y, sd, vx, vy, gn, s.g('run_t'), st, 'a' in s.held, s.g('coy'), s.g('ticks') & 255, s.g('tcd'))
        s.last_txt = txt; r = SIM.live(txt.encode(), hor, int(win)).decode().split('\n')
        if r[0] != '1': return None
        return [tuple(map(int, l.split())) for l in r[1:] if l]
    KEYS = ['r', 'ra', 'l', 'la', '', 'a', 'u', 'd', 'ru', 'lu']; HK = ['r', 'rd', 'd', 'ld', 'l', 'lu', 'u', 'ru']
    def side_go(s, tx, ty, near=None, lim=70):
        """to a cell of a side stage"""
        m = s.g('mapid'); hor = 14; same = 0; lastx = None
        for t in range(lim):
            if s.g('mapid') != m or s.g('go_map') != 255: s.settle(); return 'event'
            if s.g('box_on') or s.g('wy_n') < 128: s.settle()      # words, or a level gained
            x, y, *_ = s.side_state(); sd = 1 if tx*256+128 >= x else -1; d = abs(tx*256+128-x)/256
            if near and near(): return True
            if lastx is not None and abs(x-lastx[0]) < 200 and abs(y-lastx[1]) < 200: same += 1
            else: same = 0
            lastx = x, y
            if same > 3: s.adv(20+7*same, ''); hor = 8+same % 9
            for k in range(60):
                if s.g('p_st') in (0, 5): break
                s.frames(1)
            if s.g('mapid') != m or s.g('go_map') != 255: s.settle(); return 'event'
            if s.g('p_inv') > 50 and getattr(s, 'inv_n', 0) < s.n: s.inv_n = s.n+90; k = s.map, x >> 10, sd; s.falls = getattr(s, 'falls', {}); s.falls[k] = s.falls.get(k, 0)+1      # falls and bumps, by place
            if s.g('p_gnd') and s.side_foe(sd): continue
            p = s.side_plan((tx, ty), sd, hor if d > hor+2 and same < 8 else 0, '22' if same < 4 else '40')
            if p is None:                                        # not from here in the air: come down first
                s.hold(''); s.ground(); s.out_of_spikes(sd)
                if s.g('mapid') != m or s.g('go_map') != 255: s.settle(); return 'event'
                p = s.side_plan((tx, ty), sd, hor if d > hor+2 and same < 8 else 0, '40')
            if p is None and same < 12:
                s.adv(15, ''); same += 1
                if s.g('mapid') != m or s.g('go_map') != 255: s.settle(); return 'event'
                p = s.side_plan((tx, ty), sd, 0, '40')
            if p is None: return False
            n0 = set(s.plats()); W = s.M.m.shape[1]
            for n_, (act, qx, qy, st) in enumerate(p):
                soon = n_+1 < len(p) and p[n_+1][0] >= 12      # select goes down one frame early, because a tool works when it is let go
                if soon: s.svw('tool', TOOLS.index('TETHER' if p[n_+1][0] < 20 else 'DASH'))
                if s.g('mapid') != m or s.g('go_map') != 255: s.settle(); return 'event'
                # something to open on the way?
                g = None; c = (qx+(120 if sd > 0 else -120)) >> 8; rw = (qy-64) >> 8; stop = False
                for ox in (0, 1, 2, 3):
                    for oy in (-1, 0, 1):
                        a, b = c+sd*ox, rw+oy
                        if 0 <= a < W and 0 <= b < len(s.side_rows):
                            k = s.pb.memory[0xC300+s.pb.memory[0xD000+256*b+a]]
                            if k in (KI['WEB'], KI['CRACK'], KI['CRATE'], KI['LOCK']) and s.side_rows[b][a] == '.' and ox < 2: stop = (k, a, b)
                            if k == KI['WATER'] and s.side_rows[b][a] == 'i' and oy == 1: stop = (k, a, b)
                    if stop: break
                if stop and stop[0] == KI['WATER'] and s.g('p_gnd'): s.ice_run(sd); break
                if stop and s.g('p_gnd'): s.side_open(stop, sd); s.ground(); break
                if act >= 20: s.svw('tool', TOOLS.index('DASH')); ch = 'r' if act == 20 else 'l'; 'e' in s.held or (s.hold(ch+'e'), s.frames(1)); s.hold(ch); s.frames(1); s.hold(''); [s.frames(1) for _ in range(30) if s.g('p_st') == 4]; break
                if act >= 12:
                    ch = s.HK[act-12]; s.svw('tool', TOOLS.index('TETHER')); 'e' in s.held or (s.hold(ch+'e'), s.frames(1)); s.hold(ch); s.frames(1); s.hold('')
                    for _ in range(60):
                        s.frames(1)
                        if s.g('p_st') != 3: break
                    break
                s.hold(s.KEYS[act]); s.frames(4 if soon else 5); soon and (s.hold(s.KEYS[act]+'e'), s.frames(1)); x, y = s.g16('p_x'), s.g16('p_y')
                if near and near(): s.hold(''); return True
                if abs(x-qx) > 56 or abs(y-qy) > 90: break
                if set(s.plats())-n0 and s.g('p_gnd'): break
            s.hold('' if s.g('p_st') != 5 else s.held)
        return False
    def ground(s):
        for k in range(60):
            if s.g('p_gnd') and s.g('p_st') == 0 or s.g('p_st') == 5: return
            s.frames(2)
    def out_of_spikes(s, sd):
        for k in range(12):
            x, y = s.cell
            if s.pb.memory[0xC300+s.pb.memory[0xD000+256*y+x]] != KI['SPIKE']: return
            s.hold(('r' if sd > 0 else 'l')+'a'); s.frames(24); s.hold(''); s.ground()
    def side_foe(s, sd, lim=420):
        """a machine in the way: face it and shoot, jump on it when that does nothing"""
        f0 = s.n; last = None; since = s.n; did = False
        while s.n-f0 < lim:
            fs = [e for e in s.foes() if TY[e['type']] not in ('PISTON', 'BLADE', 'JET') and e['hp'] < 200 and 0 < (e['x']-s.px)*sd < 84 and abs(e['y']-s.py) < 22]
            if not fs or s.g('go_map') != 255: s.hold(''); return did
            did = True; e = min(fs, key=lambda e: abs(e['x']-s.px)); d = abs(e['x']-s.px); ch = 'r' if sd > 0 else 'l'; bk = 'l' if sd > 0 else 'r'
            if e['hp'] != last: last = e['hp']; since = s.n
            if s.n-since > 100 and s.g('p_gnd'):              # over the shield
                s.hold(ch+'a'); s.frames(22 if d > 30 else 14); s.hold(ch if d > 24 else ''); s.frames(14); s.hold(''); s.ground(); since = s.n-60; continue
            s.hold(ch if s.sv('gun') is not None and not getattr(s, 'faced', 0) == sd else ''); s.frames(1); s.faced = sd
            if d < 26: s.hold(bk); s.frames(6); s.faced = 0; continue
            s.hold('b'); s.frames(6)
        s.hold(''); s.frames(2); return False
    def ice_run(s, sd):
        """over open water: keep walking and use the tool again and again; the snow skims along the surface"""
        ch = 'r' if sd > 0 else 'l'; s.svw('tool', 3); s.hold(''); s.frames(4)
        for t in range(60):
            x, y = s.g16('p_x') >> 8, s.g16('p_y') >> 8; k = [s.pb.memory[0xC300+s.pb.memory[0xD000+256*(y+1)+x+sd*i]] for i in range(6)]
            if s.g('p_vy') and not s.g('p_gnd') and t > 3: s.hold(''); s.ground(); return
            if KI['WATER'] in k and KI['WATER'] not in k[:3] and KI['FROZEN'] not in k: s.hold(ch); s.frames(3); continue      # up to the edge first
            if KI['WATER'] not in k and KI['FROZEN'] not in k[:2]: s.hold(''); s.ground(); return
            s.hold(ch+'e'); s.frames(1); s.hold(ch); s.frames(1); go = k[1] != KI['WATER']; s.hold(ch if go else ''); s.frames(14 if go else 8)
        s.hold(''); s.ground()
    def side_open(s, what, sd):
        k, a, b = what; ch = 'r' if sd > 0 else 'l'; s.hold(''); s.frames(10)
        if k == KI['LOCK']: s.hold(ch); s.frames(40); return
        if k == KI['CRATE']: s.hold(ch); s.frames(2); s.hold(ch+'b'); s.frames(4); s.hold(''); s.frames(16); return
        if k == KI['WEB']: s.svw('tool', 1); s.hold(ch+'e'); s.frames(2); s.hold(ch); s.frames(2); s.hold(''); s.frames(30); return
        if k == KI['CRACK']:
            for _ in range(30):
                if abs(s.g16('p_x')/256-a-.5) < 1.0: break
                s.hold(ch); s.frames(2)
            s.svw('tool', 2); s.hold(''); s.frames(6); s.hold('e'); s.frames(2); s.hold(''); s.frames(100); return
        s.svw('tool', 3)
        for q in range(2):
            s.hold(ch+'de'); s.frames(2); s.hold(ch+'d'); s.frames(1); s.hold(''); s.frames(20)
    def side_exit(s, e):
        r = s.side_go(e[0]+(e[2] > 1)*0, e[1]+e[3]-1); s.settle()
        if r != 'event' and s.map[0] == 'c':
            s.hold('r' if e[0] > 20 else 'l'); s.frames(30); s.settle()
            if s.map[0] == 'c': k = ('side', s.map, e[0]); s.ban[k] = s.ban.get(k, 0)+1; r = s.ban[k]
            if s.map[0] == 'c' and r > 3: raise Fail('stuck in %s at %s, going to %s: %s' % (s.map, s.cell, e, s.side_state()))
    # ---- rooms
    def solve(s):
        s.solving = True
        try:
            M = s.M; i = s.g('room_no'); R = M.rooms[i]
            for t in range(4):
                if s.g('room_state') == 2: return True
                if R[4] == 1: s.clear_room(R)
                elif R[4] == 2: s.plates(R)
                s.adv(8, ''); s.settle()
            if s.g('room_state') != 2: raise Fail('%s room %d,%d (cond %d) is not solved' % (M.name, R[0]//10, R[1]//8, R[4]))
        except Fail:
            if R[4] == 2: s.notyet.add((M.name, i, s.sv('tools')))      # something is missing: go out again by the open side
            raise
        finally: s.solving = False
    def foes(s): return [e for e in s.ents() if e['type'] < E['GLOVE'] and e['hp']]
    def clear_room(s, R, lim=5400):
        f0 = s.n; mid = R[0]*16+80, R[1]*16+64; last = None; since = s.n
        for i in range(60):       # the doors close once Wren is inside
            if s.g('room_t0') >= 24 or s.g('room_state') == 2: break
            s.to_px(*mid, 20, lim=6)
            if s.g('room_t0') < 24: s.adv(4, '')
        while s.n-f0 < lim and s.g('room_state') != 2:
            if s.g('box_on'): s.settle()
            fs = s.foes()
            if any(TY[e['type']].startswith('B_') for e in s.ents()): s.boss('WARDEN'); return
            if not fs: s.adv(8, ''); s.n_empty = getattr(s, 'n_empty', 0)+1; continue
            e = min(fs, key=lambda e: math.hypot(e['x']-s.px, e['y']-s.py)); hp = sum(q['hp'] for q in fs)
            if hp != last: last = hp; since = s.n
            wait = s.n-since; mode = (wait//240) % 4 if wait > 240 else 0; d = math.hypot(e['x']-s.px, e['y']-s.py); dx, dy = e['x']-s.px, e['y']-s.py
            if mode == 1: s.step((e['x'], e['y']), stomp=True)
            elif mode == 2 and s.tool('TETHER') and 20 < d < 80 and min(abs(dx), abs(dy)) < 8: s.use(0, dx, dy); s.adv(30, '')
            elif mode == 3 and s.tool('CHARGE') and d < 30: s.use(2, dx, dy); s.adv(20, '')
            else: s.step((e['x'], e['y']), near=20 if mode == 3 else 34, far=26 if mode == 3 else 60)
    def plates(s, R):
        """push the blocks, light the lamps, stand on what is left"""
        M = s.M; X, Y, w, h = R[:4]; inside = lambda c: X <= c[0] < X+w and Y <= c[1] < Y+h; es = [(j, e) for j, e in enumerate(M.ents) if inside((e[0], e[1]))]
        for j, e in es:
            if e[2] == E['LAMP'] and not next((q['st'] for q in s.ents() if q['src'] == j), 0): s.shoot_at(e[0], e[1], lamp=True)
        pl = [(e[0], e[1], e[3]) for j, e in es if e[2] == E['PLATE']]
        if not pl: return
        for k in range(3):
            sol = s.push_plan(R, [p[:2] for p in pl if not p[2]], [p[:2] for p in pl if p[2]])
            if sol is None: raise Fail('%s room %d,%d: the blocks cannot be pushed onto the plates' % (M.name, X//10, Y//8))
            ok = True
            for pos, ch in sol:
                if s.go_cell({pos}) is not True: ok = False; break
                dx, dy = next((d[0], d[1]) for d in DIR if d[2] == ch); b = (pos[0]+dx, pos[1]+dy); g0 = s.grid()[b[1]][b[0]]; s.to_cell(*pos, tol=1.6)
                for q in range(40):
                    s.adv(2, ch)
                    if s.grid()[b[1]][b[0]] != g0: break
                else: ok = False
                s.adv(20, '')
                if not ok: break
            if ok: break
        for p in pl:
            if p[2]: s.go_cell({p[:2]}); s.adv(6, '')
        if s.g('room_state') == 2: return
        g = s.grid(); left = [p[:2] for p in pl if not p[2] and g[p[1]][p[0]] != KI['BLOCK']]
        if len(left) == 2: s.go_cell({left[0]}); s.to_cell(*left[0]); s.svw('tool', TOOLS.index('ECHO')); s.adv(1, ''); s.adv(2, 'e'); s.adv(3, ''); s.go_cell({left[1]}); s.adv(20, '')
        elif left: s.go_cell({left[0]}); s.adv(50, '')
        else: s.adv(50, '')
    def push_plan(s, R, need, stay):
        """breadth first over (Wren, blocks): a list of (stand here, push that way)"""
        X, Y, w, h = R[:4]; g, body, _ = s.world(s.M, True); at = lambda c: g[c[1]][c[0]] if X <= c[0] < X+w and Y <= c[1] < Y+h else 1; B0 = frozenset((x, y) for x in range(X, X+w) for y in range(Y, Y+h) if g[y][x] == KI['BLOCK']); spare = 1+bool(s.tool('ECHO'))
        floor = {(x, y) for x in range(X, X+w) for y in range(Y, Y+h) if g[y][x] not in NOLAND and g[y][x] not in LOWK and (x, y) not in body} | B0; far = 5 if s.tool('GLIDE') else 2; hop = {(x, y) for x in range(X, X+w) for y in range(Y, Y+h) if g[y][x] in (KI['PIT'], KI['WATER'], KI['LOW'], KI['HAZ'], KI['CRATE'], KI['GRASS'])}; ice = bool(s.tool('CRYO'))
        def walk(a, B, hol):
            r = {a}; Q = [a]
            while Q:
                x, y = Q.pop()
                for dx, dy, _ in DIR:
                    for n in range(1, far+2):
                        c = (x+dx*n, y+dy*n)
                        if c in B or c in body: break
                        if c in floor or c in hol:
                            if c not in r: r.add(c); Q.append(c)
                            break
                        if c not in hop: break
            return r
        def done(r, B, hol): left = [p for p in need if p not in B]; return len(left) <= spare and all(p in r for p in left) and all(p in r or p in B for p in stay)
        a = s.cell; st = (min(walk(a, B0, frozenset())), B0, frozenset()); seen = {st}; Q = [(st, a, ())]; i = 0
        while i < len(Q) and i < 200000:
            (rep, B, hol), a, path = Q[i]; i += 1; r = walk(a, B, hol)
            if done(r, B, hol): return list(path)
            for b in B:
                for dx, dy, ch in DIR:
                    f = (b[0]-dx, b[1]-dy); t = (b[0]+dx, b[1]+dy)
                    if f not in r or t in B or t in body: continue
                    k = at(t)
                    if t in floor and k not in OUTK: nb = (B-{b}) | {t}; nh = hol
                    elif k in (KI['PIT'], KI['WATER']) and t not in hol: nb = B-{b}; nh = hol | {t}
                    elif t in hol: nb = (B-{b}) | {t}; nh = hol
                    else: continue
                    q = (min(walk(f, nb, nh)), frozenset(nb), nh)
                    if q not in seen: seen.add(q); Q.append((q, f, path+((f, ch),)))
        return None
    # ---- doing things
    def line_cells(s, M, x, y, n, tether=False, g=None):
        """cells from which something at x, y can be hit straight"""
        g = g or s.world(M, M.name == s.map)[0]; o = {}
        for dx, dy, ch in DIR:
            for i in range(1, n+1):
                c = (x-dx*i, y-dy*i)
                if not (0 <= c[1] < len(g) and 0 <= c[0] < len(g[0])): break
                k = g[c[1]][c[0]]
                if k in NOSHOT or (tether and k == KI['POST']): break
                if k not in NOLAND and k not in LOWK and k not in OUTK: o[c] = ch
        return o
    def shoot_at(s, x, y, lamp=False, tether=False, n=5):
        for t in range(5):
            o = s.line_cells(s.M, x, y, n, tether); o = {c: v for c, v in o.items() if tether is False or abs(c[0]-x)+abs(c[1]-y) <= 5}
            if s.go_cell(set(o)) is not True: return False
            c = s.cell; ch = o.get(c)
            if not ch: continue
            s.to_cell(*c, tol=1.6)
            if lamp: s.use_tool('FLARE', ch); s.adv(40, '')
            elif tether: s.use_tool('TETHER', ch); s.adv(50, ''); s.rest()
            else: s.adv(2, ch); s.adv(1, ''); s.adv(1, ch); s.adv(4, ch+'b'); s.adv(26, '')
            yield_ = True
            return True
        return False
    def live(s, j): return next((e for e in s.ents() if e['src'] == j), None)
    def other(s, k):
        """the rest of what a script can ask about: see many() in src/script.c"""
        if k == 'kite': return s.tool('GLIDE')
        if k == 'again': return s.sv('ngp')
        if k == 'deeper': return s.sv('more', 1)
        if k == 'floors': return sum(bool(s.fl(FL['dead_'+b])) for b in ('BOUNTY', 'LULL', 'NINETY', 'MERCY', 'BAROM', 'JOLLY', 'CURATOR', 'EVEN'))
        return s.sv('medal', int(k[-1])-1)      # mail1 .. mail4
    def answers(s, name, eff):
        """which answers lead to these effects? walks the script's text with the flags as they are now"""
        L = [l.strip() for l in scr.SCR[name].strip().split('\n') if l.strip() and not l.strip().startswith('//')]; lab = {l[1:].strip(): i for i, l in enumerate(L) if l[0] == ':'}; want = {('flag', e[1]) if e[0] == 'flag' else ('quest', e[1], e[2]) if e[0] == 'quest' else ('ending', e[1]) if e[0] == 'ending' else None for e in eff}-{None}; best = [(-1, [], False)]
        have = {'voices': 'voices', 'sparks': 'sparks', 'cores': 'cores', 'consents': 'consents', 'cells': 'cells', 'level': 'lv', 'tins': 'tins'}
        def run(i, ch, got, on, depth):
            down = 0
            while i < len(L) and depth < 9:
                l = L[i]; i += 1
                if l[0] == ':': continue
                if re.match(r'^\?\s*([A-Z0-9]+|-):', l):
                    k = 0; opts = []
                    while i < len(L) and L[i][0] == '|': opts.append(L[i].split('>')[1].strip() if '>' in L[i] else None); i += 1
                    for k, o in enumerate(opts): run(lab[o] if o else i, ch+[k], set(got), set(on), depth+1)
                    return
                if re.match(r'^([A-Z0-9]+|-):', l): continue
                c, *r = l.split(); to = lab.get(l.split('>')[-1].strip()) if '>' in l else None
                if c == 'if':
                    f = r[0].lstrip('!'); v = (bool(s.fl(FL[f])) if f in FL else False) or f in on
                    if v != (r[0][0] == '!'): i = to
                elif c == 'ifq':
                    if s.sv('q', scr.QID[r[0]]) < int(r[2]): i = to
                elif c == 'ifless':
                    v = s.sv('keys', 9) if r[0] == 'keys' else s.other(r[0]) if r[0] not in have else s.sv(have[r[0]])
                    if v < int(r[1]): i = to
                elif c == 'pay':
                    if s.sv('bolts') < int(r[0]): s.poor = int(r[0]); i = to
                elif c == 'goto': i = lab[r[0]]
                elif c == 'end': break
                elif c == 'on': got.add(('flag', r[0])); on.add(r[0])
                elif c == 'quest': got.add(('quest', r[0], 255 if r[1] == 'done' else int(r[1])))
                elif c == 'ending': got.add(('ending', int(r[0]))); break
                elif c == 'night': down = .5; break      # not tonight: x_night.py does that
            n = len(got & want)-down
            if n > best[0][0]: best[0] = (n, ch, True)
        s.poor = 0; run(0, [], set(), set(), 0); return best[0][1]
    def done(s, eff):
        for e in eff:
            if e[0] == 'flag' and not re.match(r's\d_', e[1]) and not s.fl(FL[e[1]]): return False
            if e[0] == 'quest' and s.sv('q', scr.QID[e[1]]) < e[2]: return False
        return True
    def goal_for(s, ev):
        (m, kind, *r), eff, _ = ev; M = MAPS[m]
        if kind == 'O': cells = [(r[0]+dx, r[1]+dy) for dx, dy, _ in DIR]; return lambda b, M: min((b[c][0] for c in cells if c in b), default=None)
        if kind == 'R': X, Y, w, h = M.rooms[r[0]][:4]; return lambda b, M: min((b[(x, y)][0] for x in range(X+1, X+w-1) for y in range(Y+2, Y+h-1) if (x, y) in b), default=None)
        x, y, t, a, f, arg, cond = M.ents[r[0]]; n = TY[t]
        if n == 'TRIG': k = max(1, a//2); cells = {(p, q) for p in range(x-k+1, x+k) for q in range(y-k+1, y+k)}
        elif n in ('SWITCH', 'LAMP'): cells = None
        elif t in ITEMS: cells = {(x, y)}
        elif n == 'PLATE': cells = {(x, y)}
        elif n.startswith('B_') or t < E['GLOVE']: cells = {(p, q) for p in range(x-3, x+4) for q in range(y-3, y+4)}
        else: cells = {(x+dx, y+dy) for dx, dy, _ in DIR}
        def goal(b, M):
            c = min((b[c][0] for c in cells if c in b), default=None) if cells else None
            if c is None and (cells is None or t in ITEMS and s.tool('TETHER')): c = min((b[c][0]+2 for c in s.line_cells(M, x, y, 5, True) if c in b), default=None)
            return c
        return goal
    def attempt(s, ev):
        (m, kind, *r), eff, _ = ev; M = MAPS[m]
        if s.done(eff) and any(e[0] in ('flag', 'quest') for e in eff): return True
        if M.mode == 1: return s.side_event(ev)
        if kind == 'E':
            e = M.ents[r[0]]
            if not s.cond(e[6]): raise Fail('not there yet: '+str(FN.get(e[6] & 0x7FFF)))
        s.travel(m, s.goal_for(ev)); s.settle()
        if kind == 'O':
            x, y, k = r
            if k == 'LOCK' and M.dng == 255 and not s.sv('keys', 9): s.svw('keys', 1, 9); s.note.append('given the key that the shop sells')
            best = s.flood(s.M, s.cell, True)
            if (x, y) in best: s.go_cell({(x, y)})
            else: s.go_cell({(x+dx, y+dy) for dx, dy, _ in DIR}); raise Fail('cannot open')
        elif kind == 'R':
            X, Y, w, h = M.rooms[r[0]][:4]; s.go_cell({(x, y) for x in range(X+1, X+w-1) for y in range(Y+2, Y+h-1)}); s.settle()
            if s.g('room_state') != 2: s.solve()
        else: s.touch(M, r[0], eff)
        s.settle(); return s.done(eff)
    def touch(s, M, j, eff):
        x, y, t, a, f, arg, cond = M.ents[j]; n = TY[t]
        if n in ('NPC', 'SIGN', 'CHEST'):
            for k in range(8):
                e = s.live(j); cx, cy = (int(e['x'])//16, int(e['y'])//16) if e else (x, y); o = {(cx-dx, cy-dy): ch for dx, dy, ch in DIR}
                r = s.go_cell(set(o))
                if r is False: s.adv(40, ''); continue
                e = s.live(j)
                if not e: s.adv(20, ''); continue
                dx, dy = e['x']-s.px, e['y']-s.py; ch = ('r' if dx > 0 else 'l') if abs(dx) > abs(dy) else ('d' if dy > 0 else 'u')
                if n != 'CHEST': s.plan_ans = s.answers(scr.ORDER[arg-1], eff)
                if s.poor_fix(): s.plan_ans = s.answers(scr.ORDER[arg-1], eff)
                s.adv(3, ch); s.adv(2, ''); s.adv(3, 'a'); s.adv(14, ''); t0 = s.talks; s.settle()
                if s.done(eff) or (s.talks > t0 and not any(q[0] in ('flag', 'quest') for q in eff)): return
                if s.map != M.name: return
        elif n == 'SWITCH':
            for k in range(4):
                s.shoot_at(x, y, n=5-k); s.settle()          # a short gun: step closer each time
                if s.done(eff): return
        elif n == 'LAMP': s.shoot_at(x, y, lamp=True)
        elif n == 'PLATE': s.go_cell({(x, y)}); s.adv(10, '')
        elif n == 'TRIG':
            s.plan_ans = s.answers(scr.ORDER[arg-1], eff); k = max(1, a//2); s.go_cell({(p, q) for p in range(x-k+1, x+k) for q in range(y-k+1, y+k)}); s.adv(75 if a > 30 else 12, ''); s.settle()
        elif t in ITEMS:
            for k in range(4):
                r = s.go_cell({(x, y)})
                if r != 'event' or s.map != M.name or s.done(eff): break      # a level gained on the way: walk on
            if r is False and s.tool('TETHER'): s.shoot_at(x, y, tether=True)
            s.adv(6, ''); s.settle()
        elif n.startswith('B_'): s.boss(n[2:])
        else:      # a creature with a name
            f0 = s.n
            while s.n-f0 < 7200 and not s.done(eff):
                if s.g('box_on'): s.settle()
                e = s.live(j)
                if not e:
                    if s.map != M.name or s.g('go_map') != 255: s.adv(40, ''); s.settle()
                    if s.map != M.name: s.travel(M.name, lambda b, Q: min((b[(p, q)][0] for p in range(x-2, x+3) for q in range(y-2, y+3) if (p, q) in b), default=None))      # backed through somebody's door
                    if s.go_cell({(p, q) for p in range(x-2, x+3) for q in range(y-2, y+3)}) is not True: s.adv(10, '')
                    s.adv(10, ''); continue
                w = s.n-f0; s.step((e['x'], e['y']), stomp=(w//300) % 3 == 1, near=30, far=60)
    def poor_fix(s):
        if getattr(s, 'poor', 0): s.note.append('topped up to %d bolts' % s.poor); s.svw('bolts', s.poor+50); s.poor = 0; return True
        return False
    def side_event(s, ev):
        (m, kind, j), eff, _ = ev; M = MAPS[m]; x, y, t = M.ents[j][:3]
        if s.map != m: s.travel(m, lambda b, M: 0)
        c = lambda: s.done(eff)
        r = s.side_go(x, y, c)
        if t == E['CHEST'] and not c():
            for k in range(6):
                d = x*16+8-s.px; s.hold('r' if d > 0 else 'l'); s.frames(2); s.hold('')
                if abs(d) < 14: s.frames(8); s.hold('a'); s.frames(3); s.hold(''); s.frames(14); s.settle()
                if c(): break
                s.side_go(x, y, c)
        s.settle(); return c()
    # ---- the big ones
    def boss(s, name, lim=240):
        f0 = s.n; at = None; still = 0
        while s.n-f0 < lim*60:
            if s.cell != at: at = s.cell; still = s.n
            elif s.n-still > 480: s.run(40, 'u'); s.run(20, 'l'); still = s.n      # nobody stands in one spot for ever
            es = s.ents(); b = next((e for e in es if TY[e['type']] == 'B_'+name), None)
            if s.g('box_on'): s.settle(); continue
            if b is None or (s.g16('boss_hp') == 0 and s.n-f0 > 120): break
            s.fight_step(name, es, b)
        s.adv(200, ''); s.settle()
    def fight_step(s, nm, es, b):
        raw = list(s.pb.memory[0xC400+32*b['i']:0xC400+32*b['i']+32]); pad = raw[31]; stun = raw[16]; st = b['st']; px, py = s.px, s.py; dx, dy = b['x']-px, b['y']-py; d = math.hypot(dx, dy); s.lt = getattr(s, 'lt', -999); cool = s.n-s.lt > 60; tgt = (b['x'], b['y'])
        T = {'BOUNTY': (0, pad == 1 and 24 < d < 70), 'BAROM': (0, 100 < b['z'] < 32768 and d < 80), 'LULL': (1, pad == 1 and d < 90), 'NINETY': (2, pad == 2 and d < (60 if st == 3 else 46)), 'MERCY': (3, st == 5 and d < 90), 'JOLLY': (5, st == 2 and not s.g('echo_t')), 'EVEN': (7, pad == 1 and s.n-s.lt > 300 and d < 90)}
        if pad == 3 or (stun and pad == 0): s.step(tgt, stomp=True); return
        if nm in T and T[nm][1] and cool: sg = -1 if nm == 'JOLLY' else 1; s.use(T[nm][0], dx*sg, dy*sg); s.lt = s.n; return
        if nm == 'CURATOR' and pad == 1: s.step(tgt, near=60, far=90, shoot=False); return
        if nm == 'EVEN' and pad == 1: s.step(tgt, goto=(b['x']+(60 if dx > 0 else -60), b['y']+20)); return
        gl = [e for e in es if TY[e['type']] == 'GLOVE' and e['st'] in (2, 3)]; fo = [e for e in es if e['type'] < E['GLOVE']]
        if gl and math.hypot(gl[0]['x']-px, gl[0]['y']-py) < 80: s.step((gl[0]['x'], gl[0]['y']), stomp=True); return
        if fo and nm != 'WARDEN' and min(math.hypot(e['x']-px, e['y']-py) for e in fo) < 40: e = min(fo, key=lambda e: math.hypot(e['x']-px, e['y']-py)); s.step((e['x'], e['y']), near=24, far=50); return
        if s.g('p_over') and pad == 0 and b['z'] < 100: s.step(tgt, stomp=True); return
        if nm == 'WARDEN' and (s.n//420) % 3 == 2: s.step(tgt, stomp=True); return
        s.step(tgt, hazards=[(b['x'], b['y'], 30)])
def events():
    w = reach.W().go(*places.START); return w.ev
def label(ev):
    (m, k, *r), eff, _ = ev; return '%s %s %s' % (m, TY[MAPS[m].ents[r[0]][2]]+' %d,%d' % tuple(MAPS[m].ents[r[0]][:2]) if k == 'E' else 'room %d,%d' % (MAPS[m].rooms[r[0]][0]//10, MAPS[m].rooms[r[0]][1]//8) if k == 'R' else '%s %d,%d' % (r[2], r[0], r[1]), ' '.join(str(e[1]) if e[0] != 'quest' else '%s=%d' % e[1:] for e in eff))
def save(g, out, n, todo):
    """keeps the saved game itself, so that it still works after the game has been built again"""
    a = g.a('g'); pickle.dump((bytes(g.pb.memory[a:a+SVN]), g.n, todo, g.note), open('%s/%d.pkl' % (out, n), 'wb'))
def load(g, out, n):
    b, t, todo, g.note = pickle.load(open('%s/%d.pkl' % (out, n), 'rb')); g.begin(); a = g.a('g')
    for i, v in enumerate(b): g.pb.memory[a+i] = v
    g.goto(NM['maps'][b[1]], b[2], b[3]); g.settle(); g.n = t; return todo
def pretend(g, ev, n):
    """a saved game as it would be after the first n events, to look at a later part on its own (-pretend)"""
    from ents import GUNS
    g.begin(); q = {}; keys = [0]*10
    for e in ev[:n]:
        if e[0] is None: continue
        m, kind, *r = e[0]; d = MAPS[m].dng; d = 9 if d == 255 else d
        if kind == 'O' and r[2] == 'LOCK': keys[d] -= 1
        for x in e[1]:
            if x[0] == 'flag': g.setflag(x[1])
            elif x[0] == 'quest': q[x[1]] = x[2]
            elif x[0] == 'give':
                k, v = x[1:]
                if k == 'KEY': keys[d] += max(1, v)
                elif k == 'TOOL': g.svw('tools', g.sv('tools') | 1 << v)
                elif k == 'GUN': g.svw('guns', g.sv('guns') | 1 << v)
                elif k == 'BIGKEY': g.svw('big', g.sv('big') | 1 << d) if d < 8 else g.svw('trams', g.sv('trams') | 128)
                elif k in ('VOICE', 'SPARK', 'CORE', 'CELL', 'CONSENT'): f = k.lower()+'s'; g.svw(f, g.sv(f)+1)
    for k, v in q.items(): g.svw('q', v, scr.QID[k])
    for i, v in enumerate(keys): g.svw('keys', max(0, v), i)
    reg = int(re.search(r'\d+', next(e[0][0] for e in ev[n:] if e[0] and e[0][0][0] != 'c'))[0]); reg = min(9, reg); lv = [0, 3, 7, 10, 13, 16, 19, 22, 25, 28][reg]; g.svw('lv', lv); g.svw('hpmax', 24+lv*2); g.svw('hp', 24+lv*2); g.svw('heatmax', 40+lv); g.svw('bolts', 300)
    x, y = MAPS['r%d' % reg].ents[[e[2] for e in MAPS['r%d' % reg].ents].index(E['REST'])][:2]; M = MAPS['r%d' % reg]; p = g.paper(M); bd = g.bodies(M, False); x, y = next((x+dx, y+dy) for dx, dy, _ in DIR if p[y+dy][x+dx] == 0 and (x+dx, y+dy) not in bd); g.goto('r%d' % reg, x, y, 0); g.settle(); return []
def main():
    out = sys.argv[1]; a = int(sys.argv[2]) if len(sys.argv) > 2 else 0; b = int(sys.argv[3]) if len(sys.argv) > 3 else 9999; os.makedirs(out, exist_ok=True); ev = events(); g = Play(); todo = []; t0 = time.time()
    if '-pretend' in sys.argv: todo = pretend(g, ev, a)
    elif a and os.path.exists('%s/%d.pkl' % (out, a)): todo = load(g, out, a)
    else: g.begin(sleep=False); a = 0
    g.w('god', 1); g.settle()
    log = open('%s/log_%d.txt' % (out, a), 'w'); bad = 0
    def say(*x): print(*x, flush=True); print(*x, file=log, flush=True)
    def go(q, tag=''):
        n0 = g.n; g.w('god', 1); why = ''
        try: ok = g.attempt(ev[q])
        except Fail as x: ok = False; why = str(x)
        if ok and q in todo: todo.remove(q); tag = tag or '   later: '
        if not tag and not ok: todo.append(q)
        if ok or not tag: say('%s%3d %s %-60s %5.0fs  (%.1f h, at %s %s) %s' % (tag, q, 'ok ' if ok else '-- ', label(ev[q]), (g.n-n0)/60, g.n/216000, g.map, g.cell, why))
        if not ok and not tag: g.shot('%s/fail_%d.png' % (out, q))
    def again():            # what was not possible the first time
        for q in todo[:]: go(q, '   later: ')
    last = min(b, len(ev))
    for i in range(a, last):
        if i % 20 == 0 and i > a: save(g, out, i, todo)
        if i == len(ev)-1:
            for _ in range(4): again()      # before the ending: nobody walks again after that
        if ev[i][0] is not None: go(i)
        if i % 10 == 9: again()
    if last < len(ev):
        for _ in range(4): again()
    save(g, out, min(b, len(ev)), todo); say('left undone: %s' % [(q, label(ev[q])) for q in todo]); say('hurt most often at: %s' % ', '.join('%s col %d-%d going %s: %d' % (m, x*4, x*4+3, 'right' if d > 0 else 'left', c) for (m, x, d), c in sorted(getattr(g, 'falls', {}).items(), key=lambda q: -q[1])[:14])); say('notes: %s' % g.note); say('%.1f h of play in %.0f s; level %d, hp %d, bolts %d, voices %d, sparks %d' % (g.n/216000, time.time()-t0, g.sv('lv'), g.sv('hpmax'), g.sv('bolts'), g.sv('voices'), g.sv('sparks')))
if __name__ == '__main__': main()
