"""Compiles the story. A script is text, one step a line; see story.py for how it looks."""
import re
from fonts import vwidth
from faces import FID
from ents import E, I, TOOLS, GUNS, CHIPS
from world import flag
SCR = {}; ORDER = []; QUESTS = []; QID = {}
PAGE = 4
def clean(t): return t.replace('’', "'").replace('“', '"').replace('”', '"').replace('—', '-').replace('…', '...')
def wrap(t, w):
    out = []; 
    for para in clean(t).split('\\n'):
        ln = ''; star = False
        for word in para.split():
            n = (ln+' '+word) if ln else word
            if vwidth(n) > w and ln: out.append(ln); ln = word
            else: ln = n
        out.append(ln)
    return out
def pages(t, face):
    ls = wrap(t, 118 if face != 255 else 142); r = ['\n'.join(ls[i:i+PAGE]) for i in range(0, len(ls), PAGE)]; res = []; on = False
    for p in r:      # the highlight colour carries over a page
        q = ('*' if on else '')+p
        if p.count('*') % 2: on = not on
        if on: q += '*'
        res.append(q)
    return res
def sb(s): return bytes(ord(c) for c in s)+b'\0'
def script(name, text):
    if name in SCR: raise SystemExit('twice: '+name)
    SCR[name] = text; ORDER.append(name)
def quest(name, title, *stages):
    """stage 1.. are what the journal says; finished = 255"""
    QID[name] = len(QUESTS); assert len(title) <= 16, title; QUESTS.append([title.upper()]+[clean(s).upper() for s in stages]); return QID[name]
def fl(n):
    n = n.strip(); neg = n[0] == '!'; v = flag(n.lstrip('!')); return v | (0x8000 if neg else 0)
def val(kind, v):
    if kind == 'TOOL': return TOOLS.index(v)
    if kind == 'GUN': return GUNS.index(v)
    if kind == 'CHIP': return [c[0] for c in CHIPS].index(v)
    return int(v or 0)
def compile1(name, text, maps, mus, sfx):
    o = bytearray(); lab = {}; ref = []; asks = None
    def w16(v): o.extend((v & 255, v >> 8))
    def to(l): ref.append((len(o), l)); w16(0)
    lines = [l.strip() for l in text.strip().split('\n') if l.strip()]; i = 0
    while i < len(lines):
        l = lines[i]; i += 1
        if l.startswith('//'): continue
        if l[0] == ':': lab[l[1:].strip()] = len(o); continue
        m = re.match(r'^(\?\s*)?([A-Z0-9]+|-):\s*(.*)$', l)
        if m:
            f = 255 if m.group(2) == '-' else FID[m.group(2)]; ps = pages(m.group(3), f); q = bool(m.group(1))
            for k, p in enumerate(ps): last = q and k == len(ps)-1; o.append(2 if last else 1); o.append(f); o += sb(p)
            if q:
                ans = []
                while i < len(lines) and lines[i][0] == '|': a = lines[i][1:].split('>'); ans.append((clean(a[0].strip()), a[1].strip() if len(a) > 1 else None)); i += 1
                assert 2 <= len(ans) <= 4, (name, l); o.append(3); o.append(len(ans))
                for a, _ in ans: assert vwidth(a) < 112, a; o += sb(a)
                n = max([k+1 for k, (_, t) in enumerate(ans) if t] or [0]); o.append(n)
                for k in range(n):
                    if ans[k][1]: to(ans[k][1])
                    else: lab['_a%d' % len(o)] = None; ref.append((len(o), '_next%d' % i)); w16(0)
                lab['_next%d' % i] = len(o)
            continue
        c, *r = l.split(); L = l.split('>')[-1].strip() if '>' in l else None
        if c == 'if': n = ' '.join(r).split('>')[0].strip(); o.append(4); w16(fl(n) ^ 0x8000); to(L)
        elif c == 'ifq': o.append(10); o.append(QID[r[0]]); o.append(int(r[2])); to(L)        # ifq NAME < stage > label
        elif c == 'goto': o.append(5); to(r[0])
        elif c == 'end': o.append(0)
        elif c == 'on': o.append(6); w16(fl(r[0]))
        elif c == 'off': o.append(7); w16(fl(r[0]))
        elif c == 'give': o += bytes((8, I[r[0]], val(r[0], r[1] if len(r) > 1 else 0)))
        elif c == 'quest': o += bytes((9, QID[r[0]], 255 if r[1] == 'done' else int(r[1])))
        elif c == 'music': o += bytes((11, mus.index(r[0])+1 if r[0] != '0' else 0))
        elif c == 'sfx': o += bytes((12, sfx.index(r[0])+1))
        elif c == 'shake': o += bytes((13, int(r[0])))
        elif c == 'wait': o += bytes((14, int(r[0])))
        elif c == 'warp': o += bytes((15, maps[r[0]], int(r[1]), int(r[2]), int(r[3])))
        elif c == 'heal': o.append(16)
        elif c == 'save': o.append(17)
        elif c == 'shop': o += bytes((18, int(r[0])))
        elif c == 'pay': o.append(19); w16(int(r[0])); to(L)
        elif c == 'ifless': o += bytes((20, ['voices', 'sparks', 'cores', 'consents', 'cells', 'level', 'tins', 'keys', 'kite', 'mail1', 'mail2', 'mail3', 'mail4', 'floors', 'again', 'deeper', 'odds', 'fish'].index(r[0]), int(r[1]))); to(L)
        elif c == 'fade': o += bytes((21, int(r[0])))
        elif c == 'spawn': o += bytes((22, E[r[0]], int(r[1]), int(r[2]), int(r[3]) if len(r) > 3 else 0))
        elif c == 'remove': o += bytes((23, E[r[0]]))
        elif c == 'pose': o += bytes((24, int(r[0])))
        elif c == 'pic': o += bytes((25, int(r[0])))
        elif c == 'ending': o += bytes((26, int(r[0])))
        elif c == 'toast': t = l[6:].upper()[:20]; o.append(27); o += sb(t)
        elif c == 'take': o += bytes((28, I[r[0]], int(r[1])))
        elif c == 'tram': o += bytes((29, int(r[0])))
        elif c == 'hide': o += bytes((30, int(r[0])))
        elif c == 'wake': o.append(31)
        elif c == 'bolts': o.append(32); w16(int(r[0]))
        elif c == 'xp': o += bytes((33, int(r[0])))
        elif c == 'close': o.append(34)
        elif c == 'night': o += bytes((35, int(r[0])))
        elif c == 'ifhat': o += bytes((36, ['paper', 'nightcap', 'lamp', 'nurse', 'frog', 'party', 'tophat', 'wig', 'bunny', 'odd'].index(r[0]))); to(L)
        elif c == 'turn': o.append(38)      # next time something else
        elif c == 'ifturn': o += bytes((39, int(r[0]), int(r[1]))); to(L)      # ifturn k n > label: this is the k-th time out of n
        elif c == 'ifway': o += bytes((40, int(r[0]))); to(L)      # where the next Odd is, seen from here
        elif c == 'ifmail': o.append(37); to(L)      # something in the letterbox that nobody has read
        else: raise SystemExit('script %s: %s' % (name, l))
    o.append(0)
    for p, l in ref:
        if l not in lab or lab[l] is None: raise SystemExit('script %s: no label %s' % (name, l))
        o[p] = lab[l] & 255; o[p+1] = lab[l] >> 8
    return bytes(o), [p for p, _ in ref]
