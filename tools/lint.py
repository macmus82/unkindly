"""Finds words that do not fit before the compiler trips over them one at a time."""
import re, build, story, places, scr
from fonts import vwidth
n = 0
for k, t in scr.SCR.items():
    for l in t.split('\n'):
        l = l.strip()
        if l.startswith('|'):
            a = scr.clean(l[1:].split('>')[0].strip())
            if vwidth(a) >= 112: print('answer too wide', k, vwidth(a), a); n += 1
        m = re.match(r'^(\?\s*)?([A-Z0-9]+|-):\s*(.*)$', l)
        if m:
            bad = sorted({c for c in scr.clean(m.group(3)) if ord(c) > 126});
            if bad: print('odd letters', k, bad); n += 1
            if m.group(3).count('*') % 2: print('odd stars', k, l[:70]); n += 1
            if m.group(2) != '-' and m.group(2) not in scr.FID: print('no face', k, m.group(2)); n += 1
# the words in the menus: 18 letters a line and only so many lines
from ents import CHIPS
def lines(t, w=18):
    o = []
    while t:
        if len(t) <= w: o.append(t); break
        i = t.rfind(' ', 0, w+1); i = i if i > 0 else w; o.append(t[:i]); t = t[i:].lstrip()
    return o
def fits(what, t, room, most=999):
    global n
    k = lines(t)
    if len(k) > room or len(t) > most: print('%s: %d lines, %d letters, room for %d: %s' % (what, len(k), len(t), room, t)); n += 1
for q in scr.QUESTS:
    for s in q[1:]: fits('job '+q[0], s, 8, 140)
for f, t in story.GOALS: fits('goal '+f, t, 5)
for g in story.GUNTXT: fits('gun '+g[0], g[1], 3)
for c in CHIPS: fits('chip '+c[1], c[3], 3); fits('chip name', c[1], 1, 14)
for k, v in story.ITEMTXT.items(): fits('thing '+v[0], v[1], 3); fits('thing name '+v[0], v[0], 1, 13)
from files import FILES
for a, b in FILES: fits('file '+a, b.upper(), 5, 140); fits('file name', a, 1, 14)
# a ladder has to come out on top of something, not under it
import build
for c, (rows, *_) in build.CONDS.items():
    for y in range(1, len(rows)):
        for x, ch in enumerate(rows[y]):
            if ch == 'H' and rows[y-1][x] in '#B?': print('c%d: the ladder at %d,%d ends under a block' % (c, x, y)); n += 1
print(n, 'to fix')
