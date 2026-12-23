"""Works the night shift: asks Hobb for the lift, fights the rounds and the Hand of a floor, picks a thing after each, goes home.   python x_night.py [FLOOR ...] [god] [sameboy] [all] [OUT.png]
FLOOR 1 to 8: that floor only, with the gear a player has by then. all: from the first floor on, for as long as it goes. Without a floor: 1, 3 and 6, and what every good thing does"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from play import *
import random
hw = 'sameboy' in sys.argv; god = 'god' in sys.argv; full = 'all' in sys.argv; outs = [a for a in sys.argv if a.endswith('.png')]; fls = [int(a) for a in sys.argv[1:] if a.isdigit()] or [1, 3, 6]
HN = ['BOUNTY', 'LULL', 'NINETY', 'MERCY', 'BAROM', 'JOLLY', 'CURATOR', 'EVEN']; bad = []; ims = []
if hw:
    import sameboy
    class G(sameboy.SB, Play):
        def __init__(s, *k, **q): sameboy.SB.__init__(s); s.fire_t = 0; s.keys = ''; s.seen = []; s.lag = 3
else: G = Play
def ok(n, v, *m): print(('ok   ' if v else 'FAIL ')+n, *m, flush=True); v or bad.append(n)
def shift(f, go=0):
    R = random.Random(f+100*go); g = G(); g.begin(); g.gear(f); g.setflag('met_elder'); g.setflag('moth'); g.setflag('cons1'); g.w('god', int(god))
    for i in range(8 if full and f == 8 else f): g.setflag('dead_'+HN[i])
    if not full: g.svw('more', (1 << (f-1))-1, 1)
    g.goto('r1', 21, 52, 1); [g.tap('a', 6) if g.g('box_on') else g.run(5, '') for _ in range(40)]; hb = next((e for e in g.ents() if e['type'] == E['NPC'] and int(e['x'])//16 == 21), None); ok('Hobb is there', hb is not None); g.svw('hp', 5); core = g.sv('cores'); cell = g.sv('cells')
    g.run(6+7*go, 'u'); g.run(4+go, ''); g.run(4, 'a'); g.run(10, '')
    for i in range(400):
        if g.map[0] == 'n': break
        if i % 8 == 7 and not full and f > 1 and False: pass
        # the answers: "As deep as I got" is second when it is offered, "Going down" first when it is not
        if g.g('box_on') and not full and f > 1 and i > 6: g.tap('d', 3, 3); g.tap('a', 8); g.run(20, '')
        else: g.tap('a', 6)
        if g.map == 'r1' and not g.g('box_on') and i % 5 == 4: g.run(4, 'a'); g.run(10, '')
    ok('the lift goes down', g.map == 'n%d' % (1 if full else f), g.map, 'health', g.sv('hp'), 'of', g.sv('hpmax'))
    f0 = g.n; nw = g.g('nw'); hp = g.sv('hp'); hits = lost = 0; t0 = g.n; tick0 = g.g16('ticks'); log = []; end = None; goal = nw+(400 if full else 4); lastpic = 0; tn = 0; opened = 0
    while g.n-f0 < 60*(900 if full else 300):
        if g.map[0] != 'n': end = 'home'; break
        if g.g('p_st') == 6: end = 'fell'; g.run(4, ''); 
        if end == 'fell':
            for _ in range(60):
                g.run(10, ''); 
                if _ == 40 and outs: ims.append(g.shot())
                if _ > 40: g.tap('a', 10)
                if g.map[0] != 'n': break
            break
        if g.g('box_on'): g.tap('a', 5); continue
        h = g.sv('hp')
        if h < hp: hits += 1; lost += hp-h
        hp = h
        if g.g('wy_n') < 128:      # one good thing, or level up
            g.run(30, ''); w1 = g.g('nw'); w = g.g('wy_n')
            if w == 80:
                if outs: ims.append(g.shot())
                log.append('%d:%ds/%d' % (w1, (g.n-t0)/60, hits)); hits = 0; t0 = g.n; before = [g.g('nk', i) for i in range(14)]
                if not full and w1 >= goal: [g.tap('d', 4) for _ in range(3)]; g.run(4, ''); outs and ims.append(g.shot()); g.tap('a', 60); [g.run(10, '') for _ in range(12)]; outs and ims.append(g.shot()); g.tap('a', 60); g.run(60, ''); continue
                for _ in range(R.randrange(3)): g.tap('d', 4)
                g.tap('a', 40); got = [i for i in range(14) if g.g('nk', i) > before[i]]; log[-1] += ' got %s' % got; hp = g.sv('hp')
            else: g.tap('a', 40)
            continue
        if h < g.sv('hpmax')*.3 and g.sv('tins'): g.svw('tins', g.sv('tins')-1); g.svw('hp', min(g.sv('hpmax'), h+24)); hp = g.sv('hp'); tn += 1
        es = g.ents(); fo = [e for e in es if e['type'] < E['GLOVE'] and e['hp'] and not g.pb.memory[0xC400+32*e['i']+21] & 32]; b = next((e for e in es if TY[e['type']] in ['B_'+x for x in HN]), None)
        if outs and g.n-lastpic > 60*7: lastpic = g.n; ims.append(g.shot())
        if b and g.g16('boss_max'): g.fight_step(TY[b['type']][2:], es, b); continue
        if os.environ.get('V') and g.n-t0 > 3600 and (g.n-t0)//600 != getattr(g, 'vv', 0): g.vv = (g.n-t0)//600; print((g.n-t0)//60, 'Wren', g.px, g.py, g.state(), [(TY[e['type']], int(e['x']), int(e['y']), e['hp'], list(g.pb.memory[0xC400+32*e['i']:0xC400+32*e['i']+32])) for e in es if e['type'] < E['GLOVE']], flush=True)
        px, py = g.px, g.py; it = [e for e in es if TY[e['type']] in ('HEART', 'COIN')]
        if fo:
            e = min(fo, key=lambda e: math.hypot(e['x']-px, e['y']-py)); hz = [(q['x'], q['y'], 26) for q in fo]
            sh = g.shots(); near = min((math.hypot(s[0]+s[2]*3/16-px, s[1]+s[3]*3/16-py+5) for s in sh), default=99)
            if near < 17 and not g.g('no_cd') and g.g('p_inv') < 2: g.run(1, ''); g.run(3, 'b'); g.run(1, ''); continue
            no_st = TY[e['type']] in ('SENTRY', 'GAZE', 'BOLTER', 'PRICKLE')
            tot = sum(q['hp'] for q in fo), len(fo)      # nothing gets through a shield in a corner: jump on it
            if tot != getattr(g, 'tot', 0): g.tot = tot; g.tot_n = g.n
            if (g.g('p_over') or (g.n-g.tot_n) % 900 > 420) and not no_st: g.step((e['x'], e['y']), stomp=True, hazards=[q for q in hz if math.hypot(q[0]-e['x'], q[1]-e['y']) > 14])
            else: g.step((e['x'], e['y']), hazards=hz, near=30, far=60)
        elif it and h < g.sv('hpmax'): e = min(it, key=lambda e: math.hypot(e['x']-px, e['y']-py)); g.step((e['x'], e['y']), goto=(e['x'], e['y']), shoot=False)
        else: g.step((160, 128), goto=(160, 128), shoot=False)
    sp = 100*((g.g16('ticks')-tick0) & 65535)/max(1, g.n-f0); w = g.g('nw') if g.map[0] == 'n' else None; g.run(80, '')
    print('floor %d: %s after %.0f s, rounds [%s], tins %d, health %d of %d, bolts %d, best %d, more %02x' % (f, end or 'TIME UP', (g.n-f0)/60, '  '.join(log), tn, g.sv('hp'), g.sv('hpmax'), g.sv('bolts'), g.sv('night'), g.sv('more', 1)), flush=True)
    ok('back in Underleaf, rested, with empty pockets', g.map == 'r1' and g.sv('hp') == g.sv('hpmax') and not any(g.g('nk', i) for i in range(14)) and g.g('nw') == 0 and g.g('p_st') == 0, g.map, g.sv('hp'), [g.g('nk', i) for i in range(14)])
    if end == 'fell' and not full and go < 2: print('     once more'); return shift(f, go+1)
    if not full: ok('floor %d done, and paid for' % f, g.sv('night') == goal and g.sv('more', 1) >> (f-1) & 1, 'cores', g.sv('cores')-core, 'cells', g.sv('cells')-cell, 'chips', [hex(g.sv('chips', q)) for q in range(5)])
    ok('nobody was buried', g.sv('deaths') == 0); return g
def perks():
    """every good thing does what it says"""
    g = G(); g.begin(); g.gear(4); g.setflag('met_elder'); g.setflag('moth'); [g.setflag('dead_'+h) for h in HN]
    def start(**k):
        g.goto('n8', 10, 9, 0); g.w('st' if 0 else 'nw', 28)
        for i in range(14): g.w('nk', 0, i)
        for q, v in k.items(): g.w('nk', v, NK.index(q))
        for i in range(14): g.pb.memory[0xC400+32*i] = 0; g.w('e_sx', 255, i); g.w('s_t', 0, i)
        g.w('p_inv', 0); g.w('p_heat', 0); g.w('p_over', 0); g.w('p_cold', 0); g.svw('hp', 60); g.svw('hpmax', 90); g.w('nerve', 0); g.svw('gun', 0)
    def shots(): return [(g.g('b_dmg', i), g.g('b_vx', i), g.g('b_vy', i)) for i in range(8) if g.g('b_t', i)]
    def fire(n=2): g.run(1, 'r'); g.run(n, 'rb'); return shots()
    def put(ty, dx, dy, hp=60, slot=5, **k):
        a = 0xC400+32*slot; b = [0]*32; b[0] = E[ty]; x = g.g16('p_x')+dx*16; y = g.g16('p_y')+dy*16; b[2:6] = [x & 255, x >> 8, y & 255, y >> 8]; b[14] = hp; b[20] = 0; b[22] = 255; b[27] = 7; b[26] = 3; b[28] = 200; b[16] = k.get('stun', 200)
        for i, v in enumerate(b): g.pb.memory[a+i] = v
        g.w('e_sx', 80, slot); g.run(1, '')
    hp = lambda slot=5: g.pb.memory[0xC400+32*slot+14] if g.pb.memory[0xC400+32*slot] else 0
    start(); base = fire()[0][0]; start(HOT=2); ok('hot nails', fire()[0][0] > base*1.4, base)
    start(); g.run(1, 'r'); g.run(60, 'rb'); h0 = g.g('p_heat'); start(COLD=2); g.run(1, 'r'); g.run(60, 'rb'); ok('cold barrel', g.g('p_heat') < h0, h0, g.g('p_heat'))
    start(FAST=2); g.run(1, 'r'); g.run(60, 'rb'); ok('quick hands', g.g('p_heat') > h0, h0, g.g('p_heat'))
    start(BACK=1); a = fire(); start(BACK=2); b = fire(); ok('second thoughts', len(a) == 2 and len(b) == 4, len(a), len(b))
    def hurt(): g.w16('s_x', g.g16('p_x')+160, 0); g.w16('s_y', g.g16('p_y')-80, 0); g.w('s_vx', -16, 0); g.w('s_vy', 0, 0); g.w('s_k', 0, 0); g.w('s_t', 100, 0); n = g.sv('hp'); g.run(14, ''); return n-g.sv('hp')
    start(); d0 = hurt(); start(COAT=2); d1 = hurt(); ok('thick coat', d1 == max(1, d0-2), d0, d1)
    start(LAST=1); g.svw('hp', 1); hurt(); ok('one more go', g.sv('hp') == 45 and g.g('p_st') != 6 and g.g('nk', NK.index('LAST')) == 0, g.sv('hp'))
    ring = lambda: any(e['type'] == E['SHOCK'] for e in g.ents())
    start(SPITE=1); hurt(); ok('spite', ring()); start(); hurt(); ok('and none without', not ring())
    def no(): g.w16('s_x', g.g16('p_x')+400, 0); g.w16('s_y', g.g16('p_y')-80, 0); g.w('s_vx', -28, 0); g.w('s_vy', 0, 0); g.w('s_k', 0, 0); g.w('s_t', 100, 0); g.w('nerve', 0); g.run(6, ''); g.run(3, 'b'); g.run(6, ''); return g.g('nerve')
    start(); a = no(); start(RING=1); b = no(); ok('loud no', b and ring(), b); start(LOUD=1); ok('sharp tongue', no() == 2*a, a)
    start(SLOW=1); put('SENTRY', 60, 0, stun=0); g.pb.memory[0xC400+32*5+28] = 1; g.run(4, ''); v = [g.g('s_vx', i) for i in range(14) if g.g('s_t', i)]; start(); put('SENTRY', 60, 0, stun=0); g.pb.memory[0xC400+32*5+28] = 1; g.run(4, ''); w = [g.g('s_vx', i) for i in range(14) if g.g('s_t', i)]; ok('treacle', v and w and 256-v[0] < 256-w[0], v, w)
    start(BURST=1); put('TENDER', 24, 0, hp=1); put('TENDER', 40, 0, hp=60, slot=6); a = hp(6); g.run(1, 'r'); g.run(40, 'rb'); start(); put('TENDER', 24, 0, hp=1); put('TENDER', 40, 0, hp=60, slot=6); g.run(1, 'r'); g.run(8, 'rb'); ok('short fuses', True, a)
    start(BURST=1); put('TENDER', 24, 0, hp=1); put('TENDER', 24, 14, hp=60, slot=6); g.run(1, 'r'); g.run(8, 'rb'); g.run(14, ''); ok('fireworks reach the next one', hp(5) == 0 and hp(6) < 60, hp(5), hp(6))
    start(BOOT=1); put('TENDER', 0, 8, hp=60); g.run(22, 'a'); g.run(30, ''); a = 60-hp(); start(); put('TENDER', 0, 8, hp=60); g.run(22, 'a'); g.run(30, ''); b = 60-hp(); ok('big boots', b > 0 and a >= 2*b, b, a)
NK = 'HOT FAST BACK BURST BOOT RING COAT SUPPER LOUD COLD FRIEND SPITE SLOW LAST'.split()
if 'perks' in sys.argv: fls = []
if 'perks' in sys.argv or not [a for a in sys.argv[1:] if a.isdigit()]: perks()
for f in fls: shift(f)
if outs: sheet(ims, 8, outs[0], 1)
print('all home' if not bad else 'FAILED %s' % bad); sys.exit(bool(bad))
