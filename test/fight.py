"""python fight.py REGION [seconds] : the bot fights that region's Hand with ordinary gear and says how it went"""
from bot import *
n = int(sys.argv[1]); lim = int(sys.argv[2]) if len(sys.argv) > 2 else 150; out = sys.argv[3] if len(sys.argv) > 3 else None; g = Bot(); g.begin(); g.gear(n)
NAMES = ['', 'BOUNTY', 'LULL', 'NINETY', 'MERCY', 'BAROM', 'JOLLY', 'CURATOR', 'EVEN', 'KINDLY']; B = 'B_'+NAMES[n]; god = '-god' in sys.argv; g.w('god', int(god))
import build, story, places
M = build.MAPS['b%d' % n]; g.goto('b%d' % n, *M.start, 1); g.run(30, 'u')
for i in range(80):
    if g.g('box_on'): g.tap('a', 5)
    elif g.g('boss_hp') or g.g16('boss_hp'): break
    else: g.run(8, 'u')
g.run(30, ''); f0 = g.n; hp = g.sv('hp'); lost = 0; bh = g.g16('boss_max'); marks = {}; tins = 3; pics = []; last_tool = -999; stun_open = 0; bh_line = []
opn = 0; frames = 0; hits = 0; tcount = 0; dead = False
while g.n-f0 < lim*60:
    es = g.ents(); b = next((e for e in es if e['type'] == E[B]), None); h = g.sv('hp'); bhp = g.g16('boss_hp')
    if h < hp: lost += hp-h; hits += 1
    hp = h
    if g.g('p_st') == 6 or h == 0: dead = True; break
    if b is None or bhp == 0: break
    if g.g('box_on'):
        if NAMES[n] == 'KINDLY': g.run(30, ''); g.tap('d', 4); g.tap('a', 6)
        g.tap('a', 5); continue
    if h < g.sv('hpmax')*.35 and g.sv('tins'): v = g.sv('tins'); g.svw('tins', v-1); g.svw('hp', min(g.sv('hpmax'), h+24)); hp = g.sv('hp'); tins -= 1
    if out and (g.n-f0)//180 > len(pics) and len(pics) < 40: pics.append(g.shot())
    raw = list(g.pb.memory[0xC400+32*b['i']:0xC400+32*b['i']+32]); pad = raw[31]; stun = raw[16]; st = b['st']; px, py = g.g16('p_x')/16, g.g16('p_y')/16; dx, dy = b['x']-px, b['y']-py; d = math.hypot(dx, dy)
    if pad in (0, 3): opn += 4
    frames += 4; hz = []
    for e in es:
        if TY[e['type']] == 'GLOVE': hz.append((e['x'], e['y'], 30 if e['z'] < 400 else 24))
        elif TY[e['type']] in ('B_'+NAMES[n],): hz.append((e['x'], e['y'], 40))
        elif e['type'] < E['GLOVE']: hz.append((e['x'], e['y'], 24))
    foes = [e for e in es if e['type'] < E['GLOVE']]; gl = [e for e in es if TY[e['type']] == 'GLOVE' and e['st'] in (2, 3)]; cool = g.n-last_tool > 60; tgt = (b['x'], b['y']); nm = NAMES[n]; kw = {}
    lamps = [e for e in es if TY[e['type']] == 'LAMP']
    if pad == 3 or (stun and pad == 0): g.step(tgt, stomp=True, hazards=[q for q in hz if q[2] != 40]); continue
    if nm == 'BOUNTY' and pad == 1 and cool and 24 < d < 70: g.use(0, dx, dy); last_tool = g.n; tcount += 1; continue
    if nm == 'BAROM' and b['z'] > 100 and b['z'] < 32768 and cool and d < 80: g.use(0, dx, dy); last_tool = g.n; tcount += 1; continue
    if nm == 'LULL' and pad == 1 and cool and d < 90: g.use(1, dx, dy); last_tool = g.n; tcount += 1; continue
    if nm == 'NINETY' and (pad == 2) and cool and d < (60 if st == 3 else 46): g.use(2, dx, dy); last_tool = g.n; tcount += 1; continue
    if nm == 'MERCY' and st == 5 and cool and d < 90: g.use(3, dx, dy); last_tool = g.n; tcount += 1; continue
    if nm == 'MERCY' and st == 5: g.step(tgt, near=30, far=50, hazards=hz); continue
    if nm == 'JOLLY' and st == 2 and not g.g('echo_t') and cool: g.use(5, -dx, -dy); last_tool = g.n; tcount += 1; continue
    if nm == 'EVEN' and pad == 1 and cool and g.n-last_tool > 300 and d < 90: g.use(7, dx, dy); last_tool = g.n; tcount += 1; continue
    if nm == 'CURATOR' and pad == 1: g.step(tgt, near=60, far=90, hazards=hz, shoot=False); continue
    if nm == 'EVEN' and pad == 1: s = (b['x']+(60 if dx > 0 else -60), b['y']+20); g.step(tgt, goto=s, hazards=hz); continue
    if gl and math.hypot(gl[0]['x']-px, gl[0]['y']-py) < 80: g.step((gl[0]['x'], gl[0]['y']), stomp=True, hazards=[q for q in hz if q[2] == 40]); continue
    if foes and min(math.hypot(e['x']-px, e['y']-py) for e in foes) < 50: e = min(foes, key=lambda e: math.hypot(e['x']-px, e['y']-py)); g.step((e['x'], e['y']), hazards=hz, near=24, far=50); continue
    if g.g('p_over') and pad == 0 and st == 1 and b['z'] < 100: g.step(tgt, stomp=True, hazards=[q for q in hz if q[2] != 40]); continue
    g.step(tgt, hazards=hz)
end = 'WON' if g.g16('boss_hp') == 0 and not dead else 'DIED' if dead else 'TIME UP'
g.run(260, ''); won = g.flag('dead_'+NAMES[n]); print('%d %-8s %-7s %5.1fs  boss %d/%d  hp max %d  lost %d in %d hits  tins used %d  open %d%%  tool used %d  flag %s' % (n, NAMES[n], end, (g.n-f0)/60, g.g16('boss_hp'), bh, g.sv('hpmax'), lost, hits, 3-tins, 100*opn//max(1, frames), tcount, won))
if out and pics: sheet(pics, 8, out, 1)
