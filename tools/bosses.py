"""KINDLY's Hands: big machines, 48 x 48, three frames each. 1 outline, 2 body, 3 light; every 8 x 16 piece has its own palette.
Palettes: 0 teal, 2 red, 3 green, 4 steel, 5 purple, 6 gold (7 is the white flash)."""
import numpy as np
from px import enc
PALS = {}; ART = {}
class Big:
    def __init__(s, w=48, h=48): s.w, s.h = w, h; s.a = np.zeros((h, w), np.int8); s.yy, s.xx = np.mgrid[0:h, 0:w]
    def d(s, cx, cy, rx, ry): return ((s.xx-cx)/rx)**2+((s.yy-cy)/ry)**2 <= 1
    def ball(s, cx, cy, rx, ry, c=2, lite=True, cut=None):
        """a round thing with an outline and light from the top left. cut: only rows above/below"""
        o = s.d(cx, cy, rx, ry); i = s.d(cx, cy, rx-1.1, ry-1.1)
        if cut: k = (s.yy < cut) if cut > 0 else (s.yy >= -cut); o &= k; i &= k
        s.a[o] = 1; s.a[i] = c
        if lite: l = i & s.d(cx, cy, rx-2.2, ry-2.2) & ~s.d(cx+rx*.22, cy+ry*.26, rx-1.5, ry-1.5); s.a[l] = 3
        return s
    def slab(s, x, y, w, h, c=2, lite=True, r=1):
        """a box with an outline, rounded by r"""
        for j in range(h):
            q = max(0, r-j, r-(h-1-j)); b, e = max(0, x+q), min(s.w, x+w-q)
            if 0 <= y+j < s.h and e > b: s.a[y+j, b:e] = 1
            if 0 < j < h-1 and 0 <= y+j < s.h and e-1 > b+1: s.a[y+j, b+1:e-1] = c
        if lite and h > 4: s.a[y+1, max(0, x+r+1):x+w-r-1] = 3; s.a[y+2:y+h-2, max(0, x+1)] = 3 if x+1 >= 0 and x > 0 else s.a[y+2:y+h-2, max(0, x+1)]
        return s
    def r(s, x, y, w, h, c): s.a[max(0, y):y+h, max(0, x):x+w] = c; return s
    def l(s, x0, y0, x1, y1, c=1, t=1):
        n = int(max(abs(x1-x0), abs(y1-y0), 1))
        for i in range(n+1): x, y = int(round(x0+(x1-x0)*i/n)), int(round(y0+(y1-y0)*i/n)); s.r(x, y, t, t, c)
        return s
    def t(s, x, y, txt, flip=False):
        for j, row in enumerate(txt.split()):
            for i, c in enumerate(row[::-1] if flip else row):
                if c != '.' and 0 <= y+j < s.h and 0 <= x+i < s.w: s.a[y+j, x+i] = int(c)
        return s
    def m(s): s.a[:, s.w//2:] = s.a[:, :s.w//2][:, ::-1]; return s
    def cp(s): n = Big(s.w, s.h); n.a = s.a.copy(); return n
def put(name, frames, pal):
    """pal: rows of digits, one per 8 x 16 piece (one plan for all frames, or a list of plans)"""
    ART[name] = frames; ps = [pal] if isinstance(pal, str) else pal; PALS[name] = [[int(c) for c in ''.join(p.split())] for p in (ps*len(frames))[:len(frames)]]
EYE = '.11. 1331 1311 1331 .11.'; ZZ = '1....1 .1111.'; HAPPY = '.111. 1...1'; ANG = '11... .111. .1331 .1311 ..11.'
# ---- MOTHER BOUNTY: a silver dish cover over something that has been cooking for a hundred years
b = Big(); b.ball(23.5, 34, 21, 25, cut=36); b.ball(23.5, 7, 4, 4); b.r(21, 10, 6, 2, 1); b.r(3, 35, 42, 1, 1); b.slab(0, 36, 48, 7, r=3); b.slab(8, 42, 32, 5, r=2)
b.t(13, 22, '.111. 1...1'); b.t(30, 22, '.111. 1...1'); b.l(18, 29, 21, 31); b.r(21, 31, 6, 1, 1); b.l(29, 29, 26, 31); b.t(12, 38, '333333333333333333333333')
c = Big(); c.ball(23.5, 26, 20, 16); c.slab(0, 36, 48, 7, r=3); c.slab(8, 42, 32, 5, r=2); c.r(9, 25, 30, 9, 1); c.r(10, 26, 28, 7, 3)
for x in range(12, 38, 5): c.r(x, 26, 1, 7, 1)
c.r(9, 29, 30, 1, 1); c.t(12, 15, '11.... 11111. .11331 ..1331 ...11.'); c.t(30, 15, '....11 .11111 13311. 1331.. .11...'); c.l(16, 6, 18, 11, 1, 2); c.l(30, 4, 29, 11, 1, 2); c.l(23, 2, 23, 10, 1, 2); c.t(12, 38, '333333333333333333333333')
e = c.cp(); e.r(9, 24, 30, 11, 2); e.ball(23.5, 30, 5, 4, 1, False); e.t(12, 15, '1...1. .1.1.. ..1... .1.1.. 1...1. ......'); e.t(30, 15, '1...1. .1.1.. ..1... .1.1.. 1...1.')
put('b_bounty', [b, c, e], ['444444 444444 666666', '333333 333333 666666', '333333 333333 666666'])
# ---- LULL: a moon in a nightcap
def lull(eye, mouth):
    a = Big(); a.ball(23, 29, 18, 17); a.t(33, 6, '....11.... ...1331... 1111331111 1333333331 .13333331. ..133331.. .13311331. .131..131. 11......11')
    for j in range(13): a.r(9+j, 17-j, 27-j*2 if j < 6 else 20-j, 1, 2); a.a[17-j, 9+j] = 1; a.a[17-j, 9+j+(27-j*2 if j < 6 else 20-j)] = 1
    a.l(21, 4, 30, 5, 1); a.l(30, 5, 36, 9, 1); a.l(28, 8, 35, 11, 1); a.slab(5, 15, 36, 6, 3, False, 2)
    a.t(12, 26, eye); a.t(28, 26, eye); a.t(20, 34, mouth); a.t(8, 32, '.3.3 3.3.'); a.t(35, 32, '.3.3 3.3.'); return a
n0 = lull('1.....1 .1...1. ..111..', '.1....1. ..1111..'); n1 = lull('1111111 1333331 1331331 1333331 .11111.', '.111111. 13333331 13333331 .111111.'); n2 = lull('1...1 .1.1. ..1.. .1.1. 1...1', '..1111.. .1....1.')
put('b_lull', [n0, n1, n2], '555566 555555 555555')
# ---- FOREMAN NINETY: a furnace with a clock for a face
def nine(fire, arm, hand):
    a = Big(); a.slab(9, 14, 30, 27, r=3); a.r(20, 14, 8, 3, 1); a.ball(23.5, 7.5, 8.4, 8.2, 3, False); a.r(23, 2, 1, 6, 1); a.l(23, 7, 23+hand[0], 7+hand[1], 1)
    for q in range(12): an = q*np.pi/6; a.r(int(round(23.2+6*np.cos(an))), int(round(7.5+6*np.sin(an))), 1, 1, 1 if q % 3 == 0 else 2)
    a.slab(13, 24, 22, 13, 1, False, 2)
    if fire: a.t(15, 26, '.3....3....3....3. .33..333..33...33 333.33333.333.3333 333333333333333333 .3333333333333333. ..33333333333333..')
    else:
        for x in range(15, 33, 3): a.r(x, 25, 1, 11, 2)
    a.slab(1, 18+arm, 9, 8, r=2); a.slab(38, 18-arm, 9, 8, r=2); a.slab(0, 25+arm, 10, 10, r=3); a.slab(38, 25-arm, 10, 10, r=3); a.slab(11, 40, 10, 8, r=2); a.slab(27, 40, 10, 8, r=2); return a
put('b_ninety', [nine(0, 0, (4, 0)), nine(0, 2, (0, 4)), nine(1, -3, (-3, -3))], '466664 422224 444444')
# ---- DOCTOR MERCY: white enamel, a red cross, and a drip that keeps her well
def mercy(eye, mouth, arm):
    a = Big(); a.slab(12, 24, 24, 23, 3, False, 4); a.ball(23.5, 17, 14, 12, 3, False); a.slab(13, 1, 22, 8, 3, False, 2); a.r(22, 2, 4, 6, 1); a.r(20, 4, 8, 2, 1); a.t(14, 15, eye); a.t(28, 15, eye); a.t(20, 23, mouth)
    a.r(21, 32, 6, 12, 1); a.r(18, 35, 12, 6, 1); a.r(22, 33, 4, 10, 3); a.r(19, 36, 10, 4, 3); a.slab(4, 28+arm, 9, 7, r=2); a.slab(35, 28-arm, 9, 7, r=2); a.slab(0, 12+arm, 7, 17, 3, False, 2); a.r(1, 18+arm, 5, 9, 2); a.l(3, 28+arm, 6, 32+arm)
    a.r(40, 13-arm, 5, 14, 1); a.r(41, 14-arm, 3, 12, 3); a.r(41, 20-arm, 3, 6, 2); a.r(42, 6-arm, 1, 9, 1); a.r(39, 26-arm, 7, 2, 1); return a
put('b_mercy', [mercy('.111. 1...1 .....', '1......1 .111111.', 0), mercy('11111 13331 13131 .111.', '.111111. 13333331 .111111.', 3), mercy('1.1 .1. 1.1', '..1111.. .1....1.', -2)], '444444 444444 442244')
# ---- THE BAROMETER: brass, glass, and a temper
def baro(needle, eye, mouth):
    a = Big(); 
    for x, y, r in ((8, 13, 8), (17, 7, 8), (29, 6, 8), (39, 12, 8), (24, 11, 9)): a.ball(x, y, r, r*.85)
    a.ball(23.5, 29, 18, 17); a.ball(23.5, 29, 14, 13, 3, False)
    for q in range(-3, 4): an = -np.pi/2+q*.42; a.l(23.5+12*np.cos(an), 29+11*np.sin(an), 23.5+10*np.cos(an), 29+9*np.sin(an), 1)
    an = -np.pi/2+needle; a.l(23, 30, 23.5+9*np.cos(an), 29+8.5*np.sin(an), 1, 2); a.ball(23.5, 30, 2.5, 2.5, 1, False); a.t(14, 28, eye); a.t(29, 28, eye, True); a.t(19, 35, mouth); a.r(20, 45, 8, 3, 1); a.r(21, 45, 6, 2, 2); return a
put('b_barom', [baro(-.9, '.111. 1...1', '1........1 .11111111.'), baro(1.0, '11... .111. ..111 ..11.', '.11111111. 1222222221 .11111111.'), baro(2.6, '1.1.. .1... 1.1..', '...1111... .11....11.')], '444444 666666 666666')
# ---- JOLLY: a jack-in-the-box that nobody has let stop laughing
def box(a): a.slab(6, 28, 36, 20, r=1); a.slab(4, 26, 40, 5, r=1); a.t(18, 34, '....11.... ...1331... .11133111. 1333333331 .13333331. ..133331.. .13311331. .11....11.'); return a
def jolly(eye, mouth, dy):
    a = Big()
    for k in range(4): a.slab(15+k % 2*2, 24+k*2-0, 16, 4, 3, False, 1)
    a.ball(8, 14+dy, 7, 6); a.ball(39, 14+dy, 7, 6); a.ball(23.5, 16+dy, 15, 12, 3, False); a.t(18, 0+dy, '.....1111... ...1122221.. ..122222221. .1222222221. 122222222221 111111111111') ; a.t(13, 12+dy, eye); a.t(29, 12+dy, eye); a.ball(23.5, 18+dy, 3, 3, 2, False); a.t(16, 21+dy, mouth); return box(a)
shut = box(Big()); shut.slab(4, 21, 40, 7, r=2); shut.t(20, 17, '.111111. 13333331 13333331 .111111.')
put('b_jolly', [shut, jolly('.11111. 1.....1 ..111.. .11111. ..111..', '1..............1 .11111111111111. ..133131313331.. ...1111111111...', 0), jolly('1.....1 .1...1. ..111.. ..2.... ..2....', '....11111111.... ..11........11..', 3)], ['666666 666666 555555', '644446 644446 555555', '644446 644446 555555'])
# ---- THE CURATOR: an owl made of drawers
def owl(look, beak):
    a = Big(); a.ball(23.5, 28, 20, 20); a.t(4, 3, '11........ 1211...... 12221111.. 1222222211 .122222222 .122222222 ..12222222 ..12222222'); a.t(34, 3, '11........ 1211...... 12221111.. 1222222211 .122222222 .122222222 ..12222222 ..12222222', True); a.r(14, 6, 20, 8, 2); a.r(14, 6, 20, 1, 1)
    a.r(3, 15, 42, 1, 1); a.ball(13, 23.5, 8.6, 8, 3, False); a.ball(34, 23.5, 8.6, 8, 3, False); a.r(21, 21, 6, 2, 1); a.ball(13+look, 23.5, 3.4, 3.4, 1, False); a.ball(34+look, 23.5, 3.4, 3.4, 1, False); a.r(12+look, 21, 2, 2, 3); a.r(33+look, 21, 2, 2, 3); a.t(20, 26, beak)
    for y in (32, 38):
        for x in (8, 19, 30): a.slab(x, y, 10, 6, 2, True, 0); a.r(x+4, y+3, 2, 1, 1)
    a.t(12, 44, '1.1.1 11111'); a.t(31, 44, '1.1.1 11111'); return a
put('b_curator', [owl(0, '11111111 .133331. ..1331.. ...11...'), owl(3, '11111111 .133331. .111111. ..1331.. ...11...'), owl(-3, '11111111 .1....1. ..1331.. ...11...')], '555555 666666 555555')
# ---- JUSTICE EVEN: a blindfold, a robe, two pans
def even(t, mouth):
    a = Big(); a.slab(15, 22, 18, 26, r=5); a.ball(23.5, 13, 10, 11); a.slab(12, 9, 24, 6, 3, False, 1); a.r(15, 11, 6, 2, 1); a.r(27, 11, 6, 2, 1); a.t(19, 18, mouth); a.r(22, 27, 4, 20, 3); a.r(21, 27, 1, 20, 1); a.r(26, 27, 1, 20, 1)
    a.l(4, 25+t, 23, 25, 1, 2); a.l(24, 25, 43, 25-t, 1, 2); a.r(22, 23, 4, 5, 1)
    for x, y in ((5, 25+t), (42, 25-t)): a.l(x, y, x-5, y+11); a.l(x, y, x+5, y+11); a.slab(x-5 if x < 20 else x-5, y+11, 11, 5, 2, True, 2)
    return a
put('b_even', [even(0, '.11111111.'), even(5, '1111111111'), even(0, '..111111.. .1......1.')], '444444 642246 642246')
# ---- KINDLY: a round pane of light with a face on it
def kind(eye, mouth, ray):
    a = Big()
    for q in range(12):
        an = q*np.pi/6+ray; x, y = 23.5+21*np.cos(an), 23.5+21*np.sin(an); a.ball(x, y, 3.2, 3.2, 3, False)
    a.ball(23.5, 23.5, 20, 20, 2, False); a.ball(23.5, 23.5, 16.5, 16.5, 3, False); a.t(13, 17, eye); a.t(28, 17, eye, True); a.t(15, 29, mouth); return a
put('b_kindly', [kind('..111.. .1...1. 1.....1', '1................1 .11............11. ...111......111... ......111111......', 0), kind('1111111 .13331. .13331. ..111..', '.................. 111111111111111111 ..................', .26), kind('....11. ..11... 11..... ..2.... ..22... ..2....', '.................. ....1111111111.... ..11..........11.. .1..............1.', 0)], '000000 000000 000000')
# ---- the half-way guards, 32 x 32, four frames: two steps, a swing, and seeing stars
def ward(a0, l, eye):
    a = Big(32, 32); a.slab(5, 9, 22, 17, r=4); a.ball(15.5, 9, 8, 8); a.slab(8, 7, 16, 6, 1, False, 1); a.t(10, 8, eye); a.r(15, 0, 2, 4, 1); a.slab(0, 11+a0, 8, 7, r=2); a.slab(24, 11-a0, 8, 7, r=2); a.slab(0, 17+a0, 7, 8, r=2); a.slab(25, 17-a0, 7, 8, r=2)
    a.slab(7, 25-(l == 1), 8, 7+(l == 1)-(l == 1)*2, r=1); a.slab(17, 25-(l == 2), 8, 7+(l == 2)-(l == 2)*2, r=1); a.slab(11, 16, 10, 7, 3, False, 1); a.r(13, 18, 6, 1, 1); a.r(13, 20, 6, 1, 1); return a
put('b_warden', [ward(0, 1, '.333..333. .333..333.'), ward(1, 2, '.333..333. .333..333.'), ward(-4, 0, '33......33 .333..333. ..33..33..'), ward(4, 0, '3.3....3.3 .3......3. 3.3....3.3')], '4224 4444')
# ---- MAILER DAEMON, 48 x 32: a sorting office that learnt to fly. A slot for a mouth, a flag, two rotors
def mail(eye, mouth, tilt):
    a = Big(48, 32); a.slab(8, 7, 32, 21, r=4); a.slab(4, 12, 6, 11, r=2); a.slab(38, 12, 6, 11, r=2); a.r(23, 1, 2, 6, 1); a.r(12+tilt, 1, 24-2*tilt, 2, 1); a.r(5, 9, 2, 3, 1); a.r(41, 9, 2, 3, 1); a.r(tilt, 8, 12-2*tilt, 2, 1); a.r(36+tilt, 8, 12-2*tilt, 2, 1)
    a.t(12, 10, eye); a.t(30, 10, eye, True)
    if mouth == 0: a.slab(13, 19, 22, 4, 1, False, 1); a.r(15, 20, 18, 1, 2)
    elif mouth == 1: a.slab(12, 17, 24, 9, 1, False, 1); a.r(15, 19, 18, 5, 3); a.l(15, 19, 24, 22, 1); a.l(32, 19, 24, 22, 1)
    else: a.slab(12, 18, 24, 7, 3, False, 1); [a.r(q, 18, 1, 7, 1) for q in range(15, 35, 4)]
    a.r(12, 28, 5, 3, 1); a.r(31, 28, 5, 3, 1); return a
put('b_daemon', [mail('.1111. 113311 113311 .1111.', 0, 0), mail('.1111. 133331 133331 .1111.', 1, 4), mail('11.... 11111. .13311 ..1111', 2, 1)], '442244 666666')
def cut(b):
    a = b.a; return b''.join(enc(a[y+j:y+j+8, x:x+8]) for y in range(0, b.h, 16) for x in range(0, b.w, 8) for j in (0, 8))
def sheets(): return {n: b''.join(cut(f) for f in fs) for n, fs in ART.items()}
def header():
    """which palette every piece of every frame wears"""
    return 'static const u8 bpal[%d][4][18] = {%s};\n' % (len(ART), ','.join('{'+','.join('{'+','.join(map(str, (q[k] if k < len(q) else q[-1])+[0]*(18-len(q[0]))))+'}' for k in range(4))+'}' for q in PALS.values()))
if __name__ == '__main__':
    import sys
    from PIL import Image
    from look import OB
    im = Image.new('RGB', (12*50, 3*50), (96, 128, 96)); px = im.load(); n = 0
    for nm, fs in ART.items():
        for k, f in enumerate(fs):
            ox, oy = n % 12*50, n//12*50; n += 1
            for y in range(f.h):
                for x in range(f.w):
                    if f.a[y, x]: px[ox+x, oy+y] = tuple(OB[PALS[nm][k][y//16*(f.w//8)+x//8]][f.a[y, x]])
    im.resize((1800, 450), 0).save(sys.argv[1])
