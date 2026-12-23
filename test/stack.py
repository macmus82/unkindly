"""How deep does the stack go? Paints the free memory under it, plays, and looks where the paint is gone.   python stack.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bot import *
import build, story, places
def low():
    v = {}
    for l in open(os.path.join(ROOT, 'build', 'unkindly.noi')):
        m = re.match(r'DEF (s__BSS|s__INITIALIZED|l__BSS|l__INITIALIZED|s__DATA|l__DATA) 0x([0-9A-Fa-f]+)', l)
        if m: v[m.group(1)] = int(m.group(2), 16)
    return max((v.get('s__'+k, 0) & 0xFFFF)+v.get('l__'+k, 0) for k in ('BSS', 'INITIALIZED', 'DATA'))
import scr
g = Bot(); g.begin(); g.w('god', 1); L = low(); M = g.pb.memory
for a in range(L, 0xCF00): M[a] = 0xA5
def left():
    a = L
    while a < 0xCF00 and M[a] == 0xA5: a += 1
    return a-L
worst = left(); print('memory ends at %04X, stack at D000, %d bytes between' % (L, 0xD000-L))
walk = lambda i: ('rdlu'[i//40 % 4])+('b' if i % 8 < 5 else '')+('a' if i % 60 < 8 else '')
for m, x, y in (('r1', 32, 34), ('r5', 30, 30), ('d3', 5, 5), ('c13', 30, 6), ('b1', *build.MAPS['b1'].start), ('b9', *build.MAPS['b9'].start), ('f4', 3, 6), ('n8', 10, 12), ('n3', 10, 12), ('in1', 5, 5), ('p0', 4, 22)):
    g.gear(8); [g.setflag('dead_'+b[0]) for b in EN.BOSSES[:8]]; g.goto(m, x, y, 1); nt = m[0] == 'n'
    if nt: [g.w('nk', 2, i) for i in range(14)]; g.w('nw', 31 if m == 'n8' else 8)      # every good thing at once, and a Hand
    g.svw('q', 6 if m == 'r1' else 255, scr.QID['SWAP'])      # with something on the string, or with Moth on it
    for i in range(1500 if nt else 500):
        if i % 50 == 40 and not g.g('yo') and m != 'r1': g.w('yo', 1)
        if g.g('box_on'): g.tap('a', 4)
        g.run(1, walk(i))
    g.run(4, ''); m in ('r1', 'r5') and g.run(220, ''); g.tap('s', 30)
    for k in 'rrrrrr': g.tap(k, 12); g.tap('d', 6)
    g.tap('b', 40); g.run(24, 'e'); g.run(10, ''); n = left(); print('%-4s still untouched: %d' % (m, n)); worst = min(worst, n)
print('spare:', worst, 'ok' if worst > 40 else 'TOO CLOSE')
