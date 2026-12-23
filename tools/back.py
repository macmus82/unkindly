"""What lies far behind the side stages: a 64x64 picture per region that repeats and slides at half the speed of the ground.
Colours: 1 = the air (the same as everywhere in the stage), 2 = a little nearer, 3 = darker, 0 = the light in it. One bank each: the picture shifted by
0-7 pixels, every shift twice as wide as needed, so the engine can copy any position in one go (see px_want in map.c)."""
import numpy as np, random
from px import enc
W = 64
PALS = {     # light, air, near, dark
 1: ('58a070', '183848', '205058', '0c2430'), 2: ('d8d8a0', '181838', '282858', '0c0c24'), 3: ('e87028', '381c20', '582c28', '200c14'), 4: ('a0d8d8', '386078', '4c7890', '284858'), 5: ('d8f0f8', '5888c0', '80b0e0', '4470a8'),
 6: ('f8d048', '482058', '703070', '2c1040'), 7: ('b88840', '483020', '5c3c28', '301c14'), 8: ('c8c0a0', '283058', '404c80', '181c3c'), 9: ('38d8c8', '0c1028', '1c2448', '04061a'), 10: ('50786c', '203830', '2a463c', '182c26')}
class B:
    """a canvas that wraps round on every side"""
    def __init__(s): s.a = np.full((W, W), 1, np.int8)
    def rect(s, x, y, w, h, c): s.a[np.ix_([(y+j) % W for j in range(h)], [(x+i) % W for i in range(w)])] = c; return s
    def dot(s, x, y, c): s.a[y % W, x % W] = c; return s
    def dots(s, pts, c): [s.dot(x, y, c) for x, y in pts]; return s
    def mask(s, cx, cy, rx, ry): yy, xx = np.mgrid[0:W, 0:W]; dx = (xx-cx+W/2) % W-W/2; dy = (yy-cy+W/2) % W-W/2; return (dx/rx)**2+(dy/ry)**2 <= 1
    def disc(s, cx, cy, rx, ry, c): s.a[s.mask(cx, cy, rx, ry)] = c; return s
    def ring(s, cx, cy, r, t, c): s.a[s.mask(cx, cy, r, r) & ~s.mask(cx, cy, r-t, r-t)] = c; return s
    def line(s, x0, y0, x1, y1, c):
        n = int(max(abs(x1-x0), abs(y1-y0), 1)); [s.dot(int(round(x0+(x1-x0)*i/n)), int(round(y0+(y1-y0)*i/n)), c) for i in range(n+1)]; return s
def orchard():      # the old cistern: brick arches, roots, a little green light
    b = B(); b.rect(0, 0, 64, 9, 2); b.rect(0, 9, 64, 1, 3); b.rect(0, 3, 64, 1, 3); [b.rect(x, 0, 1, 3, 3) for x in range(5, 64, 12)]; [b.rect(x, 4, 1, 5, 3) for x in range(11, 64, 12)]
    yy, xx = np.mgrid[0:64, 0:64]; d = np.hypot(np.minimum(abs(xx-32), 32), (yy-34).clip(max=0)); wall = (yy >= 10) & (yy < 34) & (d > 24); b.a[wall] = 2; b.a[(yy >= 10) & (yy < 34) & (d > 22.6) & (d <= 24)] = 3
    b.rect(56, 34, 16, 30, 2); b.rect(55, 34, 1, 30, 3); b.rect(8, 34, 1, 30, 3); [b.rect(56, y, 16, 1, 3) for y in range(38, 64, 6)]; [b.rect(56+(5 if (y//6) % 2 else 11), y, 1, 6, 3) for y in range(38, 64, 6)]
    for x, l in ((20, 12), (27, 20), (38, 9), (44, 16)):      # roots
        for i in range(l): b.dot(x+(i//4) % 2, 13+i, 2)
        b.dot(x, 13+l, 0)
    for x, y in ((57, 14), (60, 20), (3, 24), (62, 30)): b.dots([(x, y), (x+1, y), (x, y+1)], 0)      # moss
    b.disc(32, 62, 9, 3, 3); return b
def still():        # tall windows in a dormitory, a moon in every one
    b = B(); b.rect(12, 14, 40, 34, 2); b.disc(32, 16, 20, 13, 2); b.rect(15, 16, 34, 29, 3); b.disc(32, 17, 17, 11, 3); b.rect(31, 5, 2, 41, 2); b.rect(15, 28, 34, 2, 2)
    b.disc(41, 17, 5, 5, 0); b.disc(38, 15.5, 5, 5, 3); b.rect(31, 5, 2, 41, 2); b.dots([(20, 14), (25, 22), (19, 35), (27, 40), (37, 36), (45, 41), (44, 32)], 0)
    b.rect(10, 48, 44, 3, 2); b.rect(10, 51, 44, 1, 3)
    for x in (0, 56): b.rect(x, 0, 8, 64, 2 if 0 else 1)
    b.rect(58, 2, 3, 62, 2); b.rect(61, 2, 1, 62, 3); b.rect(3, 2, 2, 62, 2); b.rect(5, 2, 1, 62, 3); b.rect(58, 0, 12, 3, 3)      # curtain cords
    b.rect(0, 60, 64, 2, 3); return b
def gear(b, cx, cy, r, n, ph=0, hub=3):
    for i in range(n):
        t = 2*np.pi*(i+ph)/n; b.disc(cx+r*np.cos(t), cy+r*np.sin(t), 2.6, 2.6, 2)
    b.disc(cx, cy, r, r, 2); b.ring(cx, cy, r-1, 1.2, 3); b.disc(cx, cy, r*.56, r*.56, 1)
    for i in range(3): t = np.pi*i/3+.3; b.line(cx-r*.6*np.cos(t), cy-r*.6*np.sin(t), cx+r*.6*np.cos(t), cy+r*.6*np.sin(t), 2); b.line(cx-r*.6*np.cos(t)+1, cy-r*.6*np.sin(t), cx+r*.6*np.cos(t)+1, cy+r*.6*np.sin(t), 2)
    b.disc(cx, cy, hub, hub, 3); b.disc(cx, cy, 1, 1, 0)
def works():        # wheels as big as houses, and a fire behind bars
    b = B(); gear(b, 20, 20, 16, 14); gear(b, 48, 45, 13, 12, .5); b.rect(43, 4, 18, 16, 3); b.rect(45, 6, 14, 12, 2)
    for y in (7, 10, 13, 16): b.rect(46, y, 12, 1, 0)
    b.rect(6, 42, 6, 22, 2); b.rect(6, 42, 1, 22, 3); b.rect(11, 42, 1, 22, 3); b.rect(4, 46, 10, 3, 2); b.rect(4, 49, 10, 1, 3); b.rect(4, 42, 10, 2, 3); b.rect(0, 62, 30, 1, 3); b.dots([(24, 54), (27, 49), (22, 58)], 0); return b
def ward():         # a clean wall, blinds, a drip on a stand
    b = B(); [b.rect(0, y, 64, 1, 2) for y in range(7, 64, 16)]; [b.rect(x, y, 1, 16, 2) for y in range(8, 64, 16) for x in range((y//16 % 2)*8+3, 64, 16)]
    b.rect(8, 10, 30, 27, 2); b.rect(10, 12, 26, 23, 3); [b.rect(11, y, 24, 1, 0) for y in range(13, 26, 3)]; b.rect(22, 26, 1, 9, 2); b.rect(6, 37, 34, 2, 2); b.rect(6, 39, 34, 1, 3)
    b.rect(50, 18, 1, 40, 3); b.rect(46, 18, 9, 1, 3); b.rect(44, 58, 13, 1, 3); b.disc(47, 24, 2.6, 4, 2); b.rect(46, 25, 3, 3, 0); b.line(47, 29, 44, 44, 2); b.rect(53, 19, 1, 3, 3); return b
def high():         # weather, seen from its own height
    b = B()
    def cloud(x, y, s):
        for dx, dy, r in ((-9, 2, 5), (-3, -2, 7), (5, 0, 6), (11, 3, 4)): b.disc(x+dx*s, y+dy*s+1.6, r*s, r*s*.8, 2)
        for dx, dy, r in ((-9, 2, 4), (-3, -2.5, 5.6), (5, -.6, 4.6)): b.disc(x+dx*s-.6, y+dy*s, r*s*.8, r*s*.55, 0)
        b.rect(int(x-16*s), int(y+5*s)+1, int(32*s), int(4*s)+1, 1)
        b.rect(int(x-12*s), int(y+5*s)+1, int(24*s), 1, 3)
    cloud(18, 16, 1); cloud(50, 40, .8); cloud(10, 56, .5)
    b.disc(49, 9, 7, 2.6, 3); b.rect(44, 10, 10, 3, 3); b.rect(46, 13, 6, 3, 3); b.rect(48, 16, 2, 3, 3); b.rect(43, 7, 12, 1, 2); b.rect(47, 3, 1, 4, 3); b.disc(47, 3, 2, 1.6, 3)      # an island, a long way off
    return b
def carousel():     # tents, a wheel and strings of bulbs
    b = B(); b.ring(40, 26, 19, 1.8, 2)
    for i in range(8): t = np.pi*i/4+.2; b.line(40, 26, 40+18*np.cos(t), 26+18*np.sin(t), 2); b.disc(40+18*np.cos(t), 26+18*np.sin(t), 2.4, 2.4, 3); b.dot(int(40+18*np.cos(t)), int(26+18*np.sin(t)), 0)
    b.disc(40, 26, 3, 3, 3); b.line(40, 28, 32, 52, 2); b.line(40, 28, 48, 52, 2)
    for y in range(40, 64):
        w = (y-39)*.9+2 if y < 52 else 13
        for x in range(int(-w), int(w)+1): b.dot(12+x, y, 2 if int((x+60)//(4 if y >= 52 else max(1, w/3.2))) % 2 else 3)
    b.rect(12, 34, 1, 6, 2); b.dots([(13, 34), (14, 35), (13, 36)], 0); b.rect(0, 62, 64, 2, 3)
    for x in range(64): y = 5+int(4*np.sin(np.pi*(x % 32)/32)); b.dot(x, y, 3); x % 8 == 4 and b.dots([(x, y+1), (x, y+2)], 0)
    return b
def stacks():       # shelves without end
    b = B(); r = random.Random(4)
    for k, y in enumerate((0, 16, 32, 48)):
        b.rect(2, y, 60, 2, 2); b.rect(2, y+2, 60, 1, 3); b.rect(4, y+3, 56, 13, 3); x = 5
        while x < 58:
            w, h = r.choice(((2, 9), (3, 11), (2, 11), (3, 8), (4, 10))); w = min(w, 59-x)
            if r.random() < .16: x += 3; continue
            b.rect(x, y+16-h, w, h, 2); b.rect(x+w-1, y+16-h, 1, h, 1)
            if r.random() < .3: b.rect(x, y+18-h, max(1, w-1), 1, 0)
            x += w
    b.rect(60, 0, 2, 64, 2); b.rect(2, 0, 2, 64, 2); b.rect(62, 0, 4, 64, 1); return b
def court():        # pillars, and what hangs between them
    b = B(); b.rect(0, 0, 14, 64, 2); [b.rect(x, 6, 1, 52, 3) for x in (4, 8, 12)]; b.rect(1, 6, 1, 52, 0); b.rect(62, 0, 18, 3, 2); b.rect(61, 3, 20, 2, 0); b.rect(62, 5, 18, 1, 3); b.rect(62, 58, 18, 2, 0); b.rect(61, 60, 20, 4, 2); b.rect(61, 63, 20, 1, 3)
    b.rect(26, 0, 24, 38, 3); b.a[38:44, 26:50] = np.where(np.add.outer(np.arange(6), abs(np.arange(24)-11.5)) < 12, 3, 1); b.rect(26, 0, 24, 2, 2); b.rect(27, 2, 1, 36, 2); b.rect(48, 2, 1, 36, 2)
    b.rect(37, 9, 2, 20, 0); b.rect(30, 12, 16, 1, 0); b.line(31, 12, 28, 20, 2); b.line(31, 12, 34, 20, 2); b.line(45, 12, 42, 20, 2); b.line(45, 12, 48, 20, 2); b.rect(28, 20, 7, 1, 0); b.rect(42, 20, 6, 1, 0); b.rect(34, 28, 8, 2, 0); return b
def crown():        # everything anyone ever said, blinking
    b = B(); r = random.Random(11)
    for x in (2, 34):
        b.rect(x, 0, 26, 64, 2); b.rect(x+1, 0, 24, 64, 3)
        for y in range(2, 64, 8):
            b.rect(x+2, y, 22, 6, 2); b.rect(x+3, y+1, 20, 4, 3)
            for i in range(9):
                if r.random() < .34: b.dot(x+4+i*2, y+2+(i % 2), 0)
            if r.random() < .4: b.rect(x+13, y+3, 7, 1, 2)
    b.line(30, 0, 31, 30, 2); b.line(31, 30, 30, 63, 2); b.rect(61, 0, 1, 64, 2); return b
def chalk():        # a blackboard: what was on it before shows through
    b = B(); r = random.Random(3)
    for y in (9, 27, 50): [b.dot(x, y+(x//9) % 2, 2) for x in range(64) if r.random() < .7]
    for i in range(70): x, y = r.randrange(64), r.randrange(64); b.dots([(x, y), (x+1, y)], 2)
    b.ring(14, 14, 7, 1, 0)      # the sun, and it smiles
    for i in range(8): t = np.pi*i/4+.2; b.line(14+9*np.cos(t), 14+9*np.sin(t), 14+12*np.cos(t), 14+12*np.sin(t), 0)
    b.dots([(12, 12), (16, 12), (11, 16), (12, 17), (13, 18), (14, 18), (15, 18), (16, 17), (17, 16)], 0)
    for x, y, w in ((44, 12, 1), ): [b.dots([(x+int(c*np.cos(t)), y-int(4*np.sin(t))) for t in np.linspace(0, np.pi, 14)], 0) for c in (0,)]; [b.dots([(x+dx+int(round(5*np.cos(t))), y-int(round(4*np.sin(t)))) for t in np.linspace(0, np.pi, 16)], 0) for dx in (-8, 0, 8)]; b.rect(x-13, y+1, 27, 1, 0)      # a cloud
    b.line(28, 52, 28, 42, 0); b.line(40, 52, 40, 42, 0); b.rect(28, 52, 13, 1, 0); b.line(26, 43, 34, 35, 0); b.line(42, 43, 34, 35, 0); b.rect(32, 47, 1, 5, 0); b.rect(36, 47, 1, 5, 0); b.rect(32, 46, 5, 1, 0); b.line(38, 38, 38, 34, 0); b.dots([(39, 32), (40, 31), (39, 30), (41, 29)], 0)      # a house, somebody is at home
    b.ring(8, 38, 3, 1, 0); b.line(8, 41, 8, 48, 0); b.line(8, 48, 5, 53, 0); b.line(8, 48, 11, 53, 0); b.line(4, 43, 12, 43, 0); b.dots([(7, 37), (9, 37)], 0)      # who
    b.dots([(56, 40), (55, 39), (54, 39), (53, 40), (53, 41), (54, 42), (55, 43), (56, 44), (57, 43), (58, 42), (59, 41), (59, 40), (58, 39), (57, 39)], 0)      # a heart
    b.line(50, 60, 56, 60, 0); b.line(49, 57, 49, 60, 0); b.line(56, 57, 56, 60, 0); b.dots([(58, 56), (59, 56), (57, 56), (59, 57)], 0); b.line(50, 57, 57, 57, 0); return b
DRAW = {1: orchard, 2: still, 3: works, 4: ward, 5: high, 6: carousel, 7: stacks, 8: court, 9: crown, 10: chalk}
def picture(n): return np.clip(DRAW[n]().a, 0, 3)
def data(n):
    p = picture(n); o = bytearray()
    for s in range(8):
        q = np.roll(p, s, 1)
        for k in range(16):
            for r in range(8): o += enc(q[r*8:r*8+8, (k % 8)*8:(k % 8)*8+8])
    assert len(o) == 16384; return bytes(o)
if __name__ == '__main__':
    import sys; from PIL import Image
    im = Image.new('RGB', (3*170, 3*138))
    for n in DRAW:
        p = np.tile(picture(n), (2, 3))[:128, :160]; c = np.array([[int(h[i:i+2], 16) for i in (0, 2, 4)] for h in PALS[n]], np.uint8); im.paste(Image.fromarray(c[p]), ((n-1) % 3*170, (n-1)//3*138))
    im.resize((im.width*2, im.height*2), 0).save(sys.argv[1])
