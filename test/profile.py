"""Where the game's time goes, function by function, on the accurate core.   python profile.py map x y [frames] [still]"""
import sys, os, bisect, ctypes; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sameboy, numpy as np
from bot import *
import build, story, places
class G(sameboy.SB, Bot):
    def __init__(s, *k, **q): sameboy.SB.__init__(s)
P = sameboy.L.m_prof; P.restype = None; P.argtypes = (ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_int)
def names():
    o = []
    for l in open(os.path.join(ROOT, 'build', 'unkindly.noi')):
        m = re.match(r'DEF (\S+) 0x([0-9A-Fa-f]+)', l)
        if not m: continue
        n, v = m.group(1), int(m.group(2), 16); b, a = v >> 16, v & 0xFFFF
        if n[0] in '._' and not re.match(r'^(\.|_)?(l__|s__|__start|__end|\.)', n) and a < 0x8000 and not n.startswith(('l__', 's__')): o.append(((b*0x4000+a-0x4000) if a >= 0x4000 else a, n))
    return sorted(set(o))
def main():
    m, x, y = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    if m[0] == 'b': x, y = build.MAPS[m].start
    n = int(sys.argv[4]) if len(sys.argv) > 4 else 240; still = 'still' in sys.argv
    g = G(); g.begin(); g.gear(int(re.sub(r'\D', '', m) or 1) if m[0] != 'c' else 6); g.w('god', 1); g.goto(m, x, y, 1); g.run(30, '')
    if m[0] == 'b':
        for i in range(80):
            if g.g('box_on'): g.tap('a', 5)
            elif g.g16('boss_hp'): break
            else: g.run(8, 'u')
    h = np.zeros(64*0x4000, np.uint32); t0 = g.g('ticks'); c = 0; last = t0
    if 'late' in sys.argv: g.run(600, '')
    for i in range(n):
        while g.g('box_on'): g.tap('a', 5); g.run(3, ''); last = g.g('ticks')
        g.hold('' if still else ('rdlu'[i//50 % 4])+('b' if i % 8 < 5 else '')+('a' if i % 70 < 8 else '')); P(g.m, 1, h.ctypes.data, 64); g.n += 1; t = g.g('ticks'); c += (t-last) & 255; last = t
    N = names(); A = [a for a, _ in N]; d = {}
    for a in np.nonzero(h)[0]:
        i = bisect.bisect_right(A, a)-1; k = N[i][1] if i >= 0 else '?'; k += ' b%d' % (a >> 14); d[k] = d.get(k, 0)+int(h[a])
    tot = sum(d.values()); print('%s %d,%d: %d game frames in %d (%.0f%%), %d things' % (m, x, y, c, n, 100*c/n, len(g.ents())))
    for k, v in sorted(d.items(), key=lambda q: -q[1])[:34]: print('%5.1f%%  %6.2f%% of a screen frame per game frame  %s' % (100*v/tot, 100*v/tot*n/max(1, c), k))
main()
