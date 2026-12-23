"""The sky over open country: a day goes round and gives the colours back, showers come and go, something is always in the air, and what lies far below slides at half speed.
   python x_air.py [sameboy] [REGION...] [OUT.png]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
import build, story, places, tiles
from px import enc
import numpy as np
hw = 'sameboy' in sys.argv; out = next((a for a in sys.argv[1:] if a.endswith('.png')), None); only = [int(a) for a in sys.argv[1:] if a.isdigit()] or (list(range(1, 10)) if 'all' in sys.argv else [1, 4, 5, 9])
if hw:
    import sameboy
    class G(sameboy.SB, Bot):
        def __init__(s): sameboy.SB.__init__(s); s.fire_t = 0; s.keys = ''; s.seen = []; s.lag = 3
else: G = Bot
bad = []; pics = []
def ok(what, v): print(('ok   ' if v else 'FAIL ')+what); v or bad.append(what)
g = G(); g.begin(); g.w('god', 1); g.gear(8); [g.setflag('dead_'+b[0]) for b in EN.BOSSES[:8]]
def clock(h, s=0): g.svw('hours', h); g.svw('sec', s); g.w('e_rot', 0)
def pal(): return [g.g16('bgp', i) for i in range(24)]
def shut():
    while g.g('box_on'): g.tap('a', 5)
WET = {n: next((h for h in range(0, 8) if ((h >> 1)+2*(n-1)) % 7 == 3), None) for n in (1, 5, 8)}
for n in only:
    H = places.RG[n].houses[0] if places.RG[n].houses else (places.RG[n].door[0], places.RG[n].door[1]); x, y = H[0], H[1]+2
    if n == 5: x, y = 22, 24
    dry = next(h for h in range(16, 24) if n not in WET or ((h >> 1)+2*(n-1)) % 7 != 3); clock(dry); g.goto('r%d' % n, x, y); g.run(130, ''); shut(); p0 = pal(); pics.append(g.shot()); air = []
    clock(dry-dry % 16+8, 25); g.run(140, ''); shut(); dusk = pal(); pics.append(g.shot())
    clock(dry-dry % 16+11, 0); g.run(140, ''); shut(); night = pal(); pics.append(g.shot()); s1 = g.g('sky')
    ok('region %d: %s' % (n, 'evening and night change the colours' if n not in (2, 9) else 'has no day'), (dusk != p0 and night != dusk and s1 == 8) if n not in (2, 9) else night == p0)
    if n in WET: clock(WET[n]+112*0); g.run(140, ''); shut(); ok('region %d: a shower' % n, g.g('wet') == 1 and pal() != p0); pics.append(g.shot())
    else: pics.append(g.shot())
    clock(dry); g.run(140, ''); shut(); ok('region %d: morning gives every colour back' % n, pal() == p0 and not g.g('wet'))
    if n in (5, 9) and not hw:
        P = tiles.skypic({5: 'cloud', 9: 'void'}[n]); good = 0; look = {}
        for sy in range(32):
            for sx in range(32): q = np.roll(np.roll(P, -sy, 0), -sx, 1); look[b''.join(enc(q[r*8:r*8+8, c*8:c*8+8]) for c in range(4) for r in range(4))] = sx, sy
        g.goto('r%d' % n, x, y); g.run(60, ''); was = None
        for i in range(60):      # the shift seen in video memory against half the way the camera has gone
            now = (g.g16('camx') >> 1) & 31, (g.g16('camy') >> 1) & 31; g.run(1, 'rdlu'[i//15]); v = look.get(bytes(g.pb.memory[1, 0x9680:0x9780]))
            nx, ny = (g.g16('camx') >> 1) & 31, (g.g16('camy') >> 1) & 31; dr = (g.g16('ticks') >> 4) & 31
            good += v is not None and min((v[1]-ny) % 32, (ny-v[1]) % 32) <= 2 and min((v[0]-nx-dr) % 32, (nx+dr-v[0]) % 32) <= 3
        ok('region %d: the sky below is in the right place (%d of 60 pictures)' % (n, good), good >= 58)
if out: sheet(pics, 4, out)
print('all ok' if not bad else 'WRONG: '+'; '.join(bad))
sys.exit(bool(bad))
