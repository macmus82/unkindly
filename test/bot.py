"""A bot that plays with the buttons: it dodges, aims, stomps when the gun is hot, and uses the tool that a fight asks for."""
import sys, math; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from gb import *
import ents as EN
E = EN.E; TY = {v: k for k, v in E.items()}
SOLID, HOLE = 1, 8
D8 = {'r': (1, 0), 'rd': (.72, .72), 'd': (0, 1), 'ld': (-.72, .72), 'l': (-1, 0), 'lu': (-.72, -.72), 'u': (0, -1), 'ru': (.72, -.72), '': (0, 0)}
A8 = ['r', 'rd', 'd', 'ld', 'l', 'lu', 'u', 'ru']
HOLES = {3, 4}       # pit, water
BLOCKS = {1, 2, 7, 8, 9, 10, 11, 18, 19, 20, 23, 31, 32}
class Bot(GB):
    def __init__(s, *a, **k): super().__init__(*a, **k); s.fire_t = 0; s.keys = ''; s.log = []; s.hits = 0; s.hp0 = None; s.jump_t = 0; s.stat = {}; s.seen = []; s.lag = 3
    def begin(s, sleep=True):
        s.new()
        seen = 0
        for i in range(1500):
            if s.map == 'in1' and not s.g('box_on'):
                s.run(8, ''); seen += 1
                if seen > 12: break
            else: seen = 0; s.tap('a', 4, 3)
            if s.map == 'p0' and not s.g('box_on') and s.flag('t_first') and s.g('go_map') == 255:      # the first night has its own test: here Wren sleeps through it
                if not sleep: return
                [s.setflag(f) for f in NM['flags'] if f.startswith(('p0_', 't_first'))]; s.setflag('intro'); s.goto('in1', 44, 4)
    def gear(s, n):
        """what a player usually has when reaching region n"""
        lv = [0, 3, 7, 10, 13, 16, 19, 22, 25, 28][n]; s.svw('lv', lv); s.svw('xp', 0); hp = min(250, 24+lv*2+6*(n-1)); s.svw('hpmax', hp); s.svw('hp', hp); s.svw('heatmax', 40+lv)
        s.svw('tools', (1 << min(n, 8))-1); s.svw('guns', (1 << min(6, max(1, (n+1)//2+1)))-1); s.svw('gun', 0)
        for i in range(6): s.svw('gunlv', min(3, (n+1)//3), i)
        s.svw('tins', 3)
    def kind(s, x, y):
        if not (0 <= x < 64 and 0 <= y < 64): return 1
        m = s.g('M', 1)      # width
        return s.pb.memory[0xC300+s.pb.memory[0xD000+64*y+x]]
    def shots(s):
        o = []
        for i in range(14):
            if s.g('s_t', i): o.append((s.g16('s_x', i)/16, s.g16('s_y', i)/16, (s.g('s_vx', i)+128) % 256-128, (s.g('s_vy', i)+128) % 256-128, s.g('s_k', i), s.g('s_t', i)))
        return o
    def aim_at(s, dx, dy):
        a = round(math.atan2(dy, dx)/(math.pi/4)) % 8; off = abs(((math.atan2(dy, dx)/(math.pi/4)-a+4) % 8)-4)*45; return A8[a], off
    def step(s, target, near=44, far=70, hazards=(), shoot=True, stomp=False, n=4, goto=None, jump_ok=True):
        """n frames of fighting around target (x, y)"""
        px, py = s.g16('p_x')/16, s.g16('p_y')/16; z = s.g16('p_z'); z -= 65536 if z > 32767 else 0; s.seen.append(s.shots()); s.seen = s.seen[-1-s.lag:]; sh = [(a+vx*s.lag*4/16, b+vy*s.lag*4/16, vx, vy, kd, st-s.lag*4) for a, b, vx, vy, kd, st in s.seen[0]]; best = None; tx, ty = target
        shock = [(e['x'], e['y']) for e in s.ents() if e['type'] == E['SHOCK']]
        for k, (vx, vy) in D8.items():
            c = 0; sp = 1.25
            for t in (4, 8, 12, 18, 24):
                x, y = px+vx*sp*t, py+vy*sp*t
                for sx, sy, svx, svy, kd, st in sh:
                    if kd == 3 and st > t+6: continue
                    d = math.hypot(sx+svx*t/16-x, sy+svy*t/16-(y-5))
                    if d < 13: c += (15-d)*(30-t)*.5
                for hx, hy, r in hazards:
                    d = math.hypot(hx-x, hy-y)
                    if d < r: c += (r-d)*2.0*(1-t/40)
                cx, cy = int(x)//16, int(y)//16; kd = s.kind(cx, cy)
                if kd in HOLES or kd == 5: c += 200/(t/4)
                elif kd in BLOCKS and t <= 12: c += 14/(t/4)
            x, y = px+vx*sp*14, py+vy*sp*14; d = math.hypot(tx-x, ty-y)
            if goto: c += math.hypot(goto[0]-x, goto[1]-y)*.8
            elif stomp: c += d*.8
            else:
                if d < near: c += (near-d)*.7
                if d > far: c += (d-far)*.4
                c += min(s.aim_at(tx-x, ty-y)[1], 20)*.12
            c += .5 if k == '' else 0
            if k == s.keys: c -= .8
            if best is None or c < best[0]: best = (c, k)
        k = best[1]; s.keys = k; dx, dy = tx-px, ty-py; a, off = s.aim_at(dx, dy); heat = s.g('p_heat'); over = s.g('p_over'); hold = k; dist = math.hypot(dx, dy)
        jump = jump_ok and z <= 0 and (any(18 < math.hypot(qx-px, qy-py) < 40 for qx, qy in shock) or (stomp and dist < 34))
        if stomp and z > 0: hold = k+('a' if z < 200 and dist > 20 else '')
        if jump: s.run(2, k); s.run(n+6, k+'a'); s.fire_t = 0; return
        if shoot and not over and not stomp and off < 14 and dist < 110:
            if s.fire_t <= 0: s.run(1, ''); s.run(1, a); s.run(1, a+'b'); s.fire_t = 26
            s.fire_t -= n; hold = k+'b'
        else: s.fire_t = 0
        s.run(n, hold)
    def use(s, tool, dx=0, dy=0):
        """tool number, thrown towards"""
        s.svw('tool', tool); a = s.aim_at(dx, dy)[0] if (dx or dy) else ''
        s.run(1, ''); 
        if a: s.run(2, a[0] if len(a) == 1 else a)
        s.run(2, a+'e'); s.run(6, '')
