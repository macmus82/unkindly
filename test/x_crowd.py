"""People who stroll about: nobody walks into anybody else, nobody wanders off, and nobody is missing because of too many machines.   python x_crowd.py [seconds]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
import build, story, places
T = int(next((a for a in sys.argv[1:] if a.isdigit()), '40'))*60; g = Bot(); g.begin(); [g.setflag(f) for f in ('met_elder', 'moth', 'percy1', 'no3')]; M8 = g.pb.memory; bad = 0; n = 0; near = 999; far = 0; seen = []
def people(): return {M8[a+22]: ((M8[a+2] | M8[a+3] << 8)/16, (M8[a+4] | M8[a+5] << 8)/16) for a in (0xC400+32*i for i in range(14)) if M8[a] == E['NPC']}
for nm, M in build.MAPS.items():
    if M.mode == 1: continue
    for j, e in enumerate(M.ents):
        if e[2] != E['NPC'] or not e[3] & 64: continue
        for dx, dy in ((-4, 0), (4, 0), (0, 3), (0, -3), (-4, 2), (4, 2), (-3, -2), (3, -2)):      # not so near that they stand still to look at her
            g.w('god', 1); g.goto(nm, e[0]+dx, e[1]+dy, 3); g.run(4, '')
            for a in range(30):              # whoever has something to say first
                if g.g('box_on'): g.run(4, 'a'); g.run(8, '')
                elif j in people(): break
                else: g.run(4, '')
            if j in people() and not g.g('box_on') and g.g('mapid') == NM['maps'].index(nm): break
        else: print('     %s %d,%d is not there now' % (nm, e[0], e[1])); continue
        n += 1; home = people()[j]; k = 999; w = 0
        for t in range(0, T, 6):
            g.run(6, ''); p = people()
            if g.g('box_on'): g.run(4, 'a'); continue
            if j not in p: continue
            w = max(w, abs(p[j][0]-home[0]), abs(p[j][1]-home[1])); k = min([k]+[max(abs(q[0]-p[j][0]), abs(q[1]-p[j][1])) for i, q in p.items() if i != j])
        seen.append('%s %d,%d' % (nm, *e[:2])); near = min(near, k); far = max(far, w)
        if k < 12 or w > 44: bad += 1; print('FAIL %s %d,%d: nearest neighbour %.0f pixels, %.0f from home' % (nm, e[0], e[1], k, w), flush=True)
# ---- fourteen places are all there are. With machines in every one of them, people still have to be at home
def chased(nm, j):
    e = build.MAPS[nm].ents[j]; foe = next(q for q in EN.FOES if q[0] == 'TENDER'); g.w('god', 1)
    for d, h in ((22, 0), (-22, 0), (24, 4), (-24, 4), (24, -4), (-24, -4), (0, 22), (0, -22), (6, 22), (-6, 22), (6, -22), (-6, -22)):      # a place out of sight, with firm ground
        far_ = (e[0]+d, e[1]+h)
        if not (2 < far_[0] < 61 and 2 < far_[1] < 61): continue
        g.goto(nm, *far_, 0); g.run(14, '')
        if g.g('p_st') == 0 and not g.g('box_on') and g.g('mapid') == NM['maps'].index(nm) and abs((g.g16('p_x') >> 8)-far_[0]) < 2 and abs((g.g16('p_y') >> 8)-far_[1]) < 2: break
    else: return None
    def fill():
        for i in range(14):
            a = 0xC400+32*i
            if M8[a]: continue
            x, y = far_[0]*256+128, far_[1]*256+208; b = [0]*32; b[0] = E['TENDER']; b[2:6] = [x & 255, x >> 8, y & 255, y >> 8]; b[14] = 60; b[22] = 255; b[27] = 7; b[26] = 3; b[28] = 200; b[20] = 1; b[21] = foe[6]
            for k, v in enumerate(b): M8[a+k] = v
    fill(); g.w16('p_x', e[0]*256+128); g.w16('p_y', (e[1]+1)*256+208)
    for t in range(30):
        if j in people(): return True
        fill(); g.run(8, '')
    return False
import ents as EN
who = [(nm, j) for nm in ('r1', 'r2', 'r5', 'r9') for j, e in enumerate(build.MAPS[nm].ents) if e[2] == E['NPC'] and not e[6]][:24]; home = [chased(nm, j) for nm, j in who]; lost = ['%s %d,%d' % (nm, *build.MAPS[nm].ents[j][:2]) for (nm, j), h in zip(who, home) if h is False]
if lost or home.count(True) < 16: bad += 1; print('FAIL not at home when machines are about: '+', '.join(lost), home)
else: print('%d of %d people are at home, however many machines are about (for the others there was no firm ground to come from)' % (home.count(True), len(who)))
print(', '.join(seen)); print('%s: %d strollers, never nearer than %.0f pixels, never further from home than %.0f' % ('FAIL' if bad else 'nobody in the way', n, near, far)); sys.exit(bool(bad))
