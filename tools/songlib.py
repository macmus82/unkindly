#!/usr/bin/env python3
"""Song compiler (shared with Hivebreak). One token = one 16th note: note name, - hold, . rest."""
import os, math
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'gen')
N = {'c': 0, 'c#': 1, 'db': 1, 'd': 2, 'd#': 3, 'eb': 3, 'e': 4, 'f': 5, 'f#': 6, 'gb': 6, 'g': 7, 'g#': 8, 'ab': 8, 'a': 9, 'a#': 10, 'bb': 10, 'b': 11}
def num(t): return N[t[:-1]]+12*(int(t[-1])-2)
def nm(n): return ['c', 'c#', 'd', 'd#', 'e', 'f', 'f#', 'g', 'g#', 'a', 'a#', 'b'][n % 12]+str(n//12+2)
FREQ = [max(0, min(2047, round(2048-131072/(440*2**((n+36-69)/12))))) for n in range(96)]    # index 0 = C2

# ------------------------------------------------ FM waves: 2-operator FM rendered to 32 x 4 bit, index decays over 4 frames
def fm(ratio, idx, fb=0.0):
    s = []; prev = 0
    for i in range(32):
        p = 2*math.pi*(i+.5)/32; m = math.sin(ratio*p+fb*prev); prev = m; s.append(math.sin(p+idx*m))
    k = max(abs(v) for v in s); v = [max(0, min(15, int(round(7.5+7.5*x/k)))) for x in s]
    return bytes((v[i] << 4) | v[i+1] for i in range(0, 32, 2))
WAVES = b''.join([fm(1, i, .6) for i in (3.6, 2.4, 1.4, .7)]+[fm(2, i, .3) for i in (3.0, 2.0, 1.1, .4)]+[fm(3, i) for i in (2.4, 1.5, .8, .3)]+[fm(1, i, 1.4) for i in (5.0, 4.2, 3.4, 2.6)])
ARPS = [(0, 0, 0), (0, 3, 7), (0, 4, 7), (0, 7, 12), (0, 5, 7), (0, 3, 6), (0, 4, 9), (0, 3, 10), (0, 12, 24), (0, 4, 11)]
# instruments: [duty|wave, envelope|NR32, arp, vib(|0x80 slow arp), slide(0x80=down), gate, duty-switch tick | wave step ticks, second duty | last wave]
I = {}
def ins(name, *v): I[name] = (len(I), v)
ins('lead', 0x80, 0xB4, 0, 3, 0, 0, 5, 0x40); ins('lead2', 0x40, 0xA3, 0, 2, 0, 0, 3, 0x80); ins('soft', 0x80, 0x74, 0, 3, 0, 0, 0, 0); ins('echo', 0x40, 0x43, 0, 2, 0, 0, 0, 0)
ins('amin', 0x40, 0x82, 1, 0, 0, 0, 0, 0); ins('amaj', 0x40, 0x82, 2, 0, 0, 0, 0, 0); ins('afif', 0x00, 0x82, 3, 0, 0, 0, 0, 0); ins('adim', 0x40, 0x82, 5, 0, 0, 0, 0, 0)
ins('pmin', 0x80, 0x57, 1, 0x80, 0, 0, 0, 0); ins('pmaj', 0x80, 0x57, 2, 0x80, 0, 0, 0, 0); ins('pdim', 0x80, 0x57, 5, 0x80, 0, 0, 0, 0)
ins('pluck', 0x00, 0x91, 0, 0, 0, 0, 2, 0x40); ins('tick', 0x00, 0x61, 0, 0, 0, 0, 0, 0)
ins('bass', 0, 0x20, 0, 0, 0, 0, 3, 3); ins('bass2', 4, 0x20, 0, 0, 0, 0, 3, 3); ins('sub', 8, 0x20, 0, 0, 0, 0, 5, 3); ins('growl', 12, 0x20, 0, 0, 0, 0, 5, 3); ins('stab', 0, 0x20, 0, 0, 0, 5, 2, 2)
ins('hero', 0x80, 0xC5, 0, 4, 0, 0, 8, 0x40); ins('siren', 0x40, 0x97, 0, 5, 0, 0, 0, 0)
DR = {'k': (0xC1, 0x55, 2, 0x67), 's': (0xA1, 0x33, 2, 0x42), 'h': (0x51, 0x02, 0, 0), 'o': (0x62, 0x01, 0, 0), 't': (0xA2, 0x54, 4, 0x65), 'c': (0xA5, 0x21, 3, 0x12), 'x': (0x71, 0x23, 0, 0)}
DK = {k: i for i, k in enumerate(DR)}

DATA = bytearray(); SONGS = []; cache = {}
def comp(txt, kind):
    """compile one bar-string into bytes"""
    o = bytearray(); toks = txt.split(); i = 0; dur = None
    while i < len(toks):
        t = toks[i]; i += 1
        if t[0] == '@': o.append(0xC0 | I[t[1:]][0]); continue
        n = 1
        while i < len(toks) and (toks[i] == '-' or (t == '.' and toks[i] == '.')): n += 1; i += 1
        while n > 0:
            d = min(n, 64)
            if d != dur: o.append(0x80 | (d-1)); dur = d
            if t == '.': o.append(0x60)
            elif t == '-': o.append(0x61)
            elif kind == 'd': o.append(DK[t])
            else: o.append(num(t)+(12 if kind == 'w' else 0))
            n -= d
            if n > 0: t = '-'
    return bytes(o)
def block(txt, kind):
    b = comp(txt, kind)+b'\xE1'
    if b not in cache: cache[b] = len(DATA); DATA.extend(b)
    return cache[b]
def song(speed, p1, p2, wv, dr, loop=True):
    """each part: list of phrase strings (or (string, transpose))"""
    ptr = []; lens = []
    for part, kind in ((p1, 'p'), (p2, 'p'), (wv, 'w'), (dr, 'd')):
        seq = []; ln = 0
        for ph in part:
            tr = 0
            if isinstance(ph, tuple): ph, tr = ph
            ln += len([t for t in ph.split() if t[0] != '@']); seq.append((block(ph, kind), tr))
        lens.append(ln); s = len(DATA); cur = 0
        for a, tr in seq:
            if tr != cur: DATA.extend((0xE3, tr & 255)); cur = tr
            DATA.extend((0xE0, a & 255, a >> 8))
        if cur: DATA.extend((0xE3, 0))
        DATA.extend((0xE2, s & 255, s >> 8) if loop else (0xE5,)); ptr.append(s)
    assert len(set(lens)) == 1, ('parts differ in length', lens, len(SONGS)+1)
    SONGS.append([speed]+[v for p in ptr for v in (p & 255, p >> 8)]); return lens[0]

def bl(roots, pat, inst):      # bassline from roots; pattern chars: r root, o octave, f fifth, . rest, - hold, s seventh, u semitone up
    out = ['@'+inst]
    for r in roots:
        b = num(r)
        for c in pat: out.append({'r': nm(b), 'o': nm(b+12), 'f': nm(b+7), 's': nm(b+10), 'u': nm(b+1), 't': nm(b+3), '.': '.', '-': '-'}[c])
    return ' '.join(out)
def st(ch, pat):               # chord stabs: ch = [(root, 'min')...]
    out = []
    for r, q in ch:
        out.append('@a'+q); out += [r if c == 'x' else c for c in pat]
    return ' '.join(out)
def pd(ch, n=16): return ' '.join('@p%s %s %s' % (q, r, ' '.join(['-']*(n-1))) for r, q in ch)
def d(*bars): return ' '.join(' '.join(b.replace(' ', '')) for b in bars)
def rl(ch, order, inst, oc=0): # rolling 16th arpeggio on notes
    out = ['@'+inst]; Q = {'min': (0, 3, 7, 12), 'maj': (0, 4, 7, 12), 'dim': (0, 3, 6, 9), 'phr': (0, 1, 7, 12)}
    for r, q in ch: out += [nm(num(r)+oc+Q[q][int(c)]) if c.isdigit() else c for c in order]
    return ' '.join(out)

# ------------------------------------------------ sound effects
def hz(f): return max(0, min(2047, int(2048-131072/f)))
FXD = bytearray(); FXT = []
def fx(pri, p1=None, p4=None):
    a = b = 0xFFFF
    if p1:
        a = len(FXD)
        for (t, sw, du, env, f) in p1: x = hz(f); FXD.extend((t, sw, du, env, x & 255, (x >> 8) | 0x80))
        FXD.append(0); FXD.extend([0]*5)
    if p4:
        b = len(FXD)
        for (t, env, poly) in p4: FXD.extend((t, env, poly))
        FXD.append(0); FXD.extend([0]*2)
    FXT.append([pri, a & 255, a >> 8, b & 255, b >> 8])
