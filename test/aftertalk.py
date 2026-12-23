"""Wins each of the nine great fights, then lets go of the pad: the talk with the beaten Hand must start by itself.
  python aftertalk.py [sameboy] [1 2 ... 9]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from play import *
import play
sb = 'sameboy' in sys.argv; P = Play
if sb: import film; P = film.Actor
ev = events(); bad = 0
for n in [int(a) for a in sys.argv[1:] if a.isdigit()] or range(1, 10):
    i = next(i for i, e in enumerate(ev) if e[0] and e[0][0] == 'b%d' % n and any(x[0] == 'flag' and x[1].startswith('dead_') for x in e[1]))
    g = P(); pretend(g, ev, i); g.w('god', 1)
    try: won = g.attempt(ev[i])
    except Fail as x: won = False; print(x)
    at = g.cell; t = 0; up = 0
    while t < 400 and not g.g('box_on') and not g.done(ev[i+1][1]):
        if g.g('wy_n') < 128: up += 1; g.settle()      # a new level: choose something, that is no walking either
        g.run(4, ''); t += 4
    talk = g.g('box_on') or g.done(ev[i+1][1]) or g.g('p_hide')
    try: g.settle()
    except Fail:
        if n < 9: raise      # after KINDLY the story is over and nobody comes back to play
    try: got = g.attempt(ev[i+1])
    except Fail as x: got = False; print(x)
    bad += not (won and talk and got)
    print('ok ' if won and talk and got else 'BAD', 'b%d: won %d standing at %s, talk after %d frames%s, then %s %d' % (n, won, at, t, ' (and a new level)' if up else '', [x for x in ev[i+1][1]][:2], got), flush=True)
print('all ok' if not bad else '%d BAD' % bad)
