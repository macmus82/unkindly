"""A Hand is beaten, the game saves itself, the battery dies. Can the story still go on from there?"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from play import *
ev = events(); bad = 0
for n in range(1, 9):
    i = next(i for i, e in enumerate(ev) if e[0] and e[0][0] == 'b%d' % n and any(x[0] == 'give' and x[1] == 'CONSENT' for x in e[1]))
    g = Play(); pretend(g, ev, i); g.w('god', 1); g.w('boss_hp', 0); c0 = g.sv('consents'); g.goto('b%d' % n, *MAPS['b%d' % n].start); g.w('god', 1)
    g.run(200, ''); first = g.g('box_on'); g.settle()        # the talk with the beaten Hand
    g.run(3700, ''); g.settle(); g.w('quit', 1); g.run(200, ''); g.tap('a', 4); g.run(30, ''); g.tap('a', 4); g.run(260, ''); g.settle()      # a minute later the power goes; CARRY ON
    where = g.map; got = g.sv('consents')
    try: x, y = MAPS['r%d' % n].ents[[e[2] for e in MAPS['r%d' % n].ents].index(E['REST'])][:2]; g.travel('r%d' % n, lambda b, M: min((b[(x+p, y+q)][0] for p in (-1, 0, 1) for q in (-1, 0, 1) if (x+p, y+q) in b), default=None)); out = True
    except Fail as x: out = False; print(x)
    ok = got == c0+1 and out and g.map == 'r%d' % n; bad += not ok
    print('ok ' if ok else 'BAD', 'b%d: talk at once %d, carried on in %s, consents %d -> %d, then outside: %s' % (n, first, where, c0, got, g.map), flush=True)
print('all ok' if not bad else '%d BAD' % bad)
