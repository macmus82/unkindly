"""How often does the game keep up with the screen? Counts the game's own frames against the console's, on the accurate core.   python speed.py [boss | maps r|d|cn]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sameboy
from bot import *
import build, story, places
class G(sameboy.SB, Bot):
    def __init__(s, *k, **q): sameboy.SB.__init__(s)
def rate(g, n, keys):
    """the share of frames in which the game took a step; worst stretch of 30"""
    last = g.g('tick'); got = []; 
    for i in range(n):
        while g.g('box_on'): g.tap('a', 5); g.run(3, ''); last = g.g('tick')      # somebody is talking: that waits for the player
        g.run(1, keys(i)); t = g.g('tick')
        if not g.g('box_on'): got.append((t-last) & 255)
        last = t
    n = len(got); return sum(got)/n, min(sum(got[i:i+30])/30 for i in range(0, n-30, 10))
walk = lambda i: ('rdlu'[i//50 % 4])+('b' if i % 8 < 5 else '')+('a' if i % 70 < 8 else '')
if 'boss' in sys.argv:
    for n in range(1, 10):
        g = G(); g.begin(); g.gear(n); g.w('god', 1); g.goto('b%d' % n, *build.MAPS['b%d' % n].start, 1); g.run(30, 'u')
        for i in range(80):
            if g.g('box_on'): g.tap('a', 5)
            elif g.g16('boss_hp'): break
            else: g.run(8, 'u')
        g.svw('hp', 255); print('b%d  %3.0f%% of frames, worst half second %3.0f%%' % ((n,)+tuple(100*v for v in rate(g, 900, walk))))
else:
    g = G(); g.begin(); g.w('god', 1); r = []
    only = sys.argv[sys.argv.index('maps')+1] if 'maps' in sys.argv else 'rdcn'
    for m, M in build.MAPS.items():
        if m[0] not in only: continue
        if m[0] == 'r': at = [(x, y) for y in (12, 32, 50) for x in (12, 32, 50)]
        elif m[0] == 'd': at = [(q[0]+4, q[1]+4) for q in M.rooms if q[4] == 1][:5]
        elif m[0] == 'c': at = [(20, 6), (100, 6)]
        elif m[0] == 'n': at = [(10, 12)]
        else: continue
        for x, y in at:
            g.gear(6); g.goto(m, x, y, 0); g.run(30, ''); m[0] == 'n' and ([g.w('nk', 2, i) for i in range(14)], g.run(260, '')); a, w = rate(g, 200, walk); r.append((a, w, m, x, y))
    r.sort(); print(len(r), 'places, average %.1f%%' % (100*sum(v[0] for v in r)/len(r)), 'below 95%:', sum(v[0] < .95 for v in r)); [print('%s %d,%d  %3.0f%%  worst half second %3.0f%%' % (m, x, y, 100*a, 100*w)) for a, w, m, x, y in r[:30]]
