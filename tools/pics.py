"""Painted scenes, 160 x 96: 240 tiles, six palettes of four colours."""
import numpy as np, os, sys
from px import enc
def chroma(u, v): return np.array([[.30, .59, .11], [-.30*u, -.59*u, .89*u], [.70*v, -.59*v, -.11*v]]).T
def quant(im, npal=6, seed=0, dither=.02, focus=None, dark=None, ch=(1.0, 1.1)):
    """k-means over tiles and pixels at once (from Hivebreak's picture tool)"""
    CH = chroma(*ch); h, w, _ = im.shape; b = np.array([[0, 2], [3, 1]])/4-.375; im = np.clip(im+np.tile(b, (h//2, w//2))[..., None]*dither*2, 0, 1); g = np.round(np.clip(im, 0, 1)*31)/31
    T = g.reshape(h//8, 8, w//8, 8, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 64, 3); n = len(T); W = np.ones(n) if focus is None else focus.reshape(-1).astype(float); L = T@CH; best = None
    feat = np.concatenate([L.mean(1), np.sort(L, 1)[:, [2, 32, 61]].reshape(n, -1)*.6], 1)
    err = lambda P: ((L[:, :, None, None]-(P@CH)[None, None])**2).sum(-1).min(-1).sum(1)
    for rs in range(14):
        r = np.random.RandomState(seed+rs); c = [r.choice(n, p=W/W.sum())]
        while len(c) < npal: d = ((feat[:, None]-feat[c][None])**2).sum(-1).min(1)*W+1e-9; c.append(r.choice(n, p=d/d.sum()))
        a = ((feat[:, None]-feat[c][None])**2).sum(-1).argmin(1); P = np.zeros((npal, 4, 3))
        for it in range(12):
            for i in range(npal):
                m = a == i; it0 = it == 0
                if not m.any(): m = np.zeros(n, bool); m[(err(P).min(1)*W).argmax()] = True; it0 = True
                px = T[m].reshape(-1, 3); pw = np.repeat(W[m], 64); pl = px@CH
                if it0: o = np.argsort(pl[:, 0]); P[i] = px[o[[int(len(o)*q) for q in (.04, .36, .68, .97)]]]
                for _ in range(3):
                    q = ((pl[:, None]-(P[i]@CH)[None])**2).sum(-1).argmin(1)
                    for k in range(4):
                        z = q == k
                        if z.any(): P[i, k] = np.average(px[z], axis=0, weights=pw[z])
                if dark is not None: P[i, np.argmin(P[i]@CH[:, 0])] = dark
            D = err(P); a = D.argmin(1)
        e = (D.min(1)*W).sum()
        if best is None or e < best[0]: best = (e, a.copy(), P.copy())
    _, a, P = best; P = np.round(P*31); o = np.argsort(P@CH[:, 0], axis=1); P = np.take_along_axis(P, o[..., None], 1)
    idx = np.array([((L[i][:, None]*31-(P[a[i]]@CH)[None])**2).sum(-1).argmin(1).reshape(8, 8) for i in range(n)]); return idx.astype(np.uint8), a, P.astype(int)
def pack(im, **k):
    idx, a, P = quant(im, **k); o = b''.join(enc(t) for t in idx)+bytes(int(v) | 8 for v in a)+b''.join(bytes((v & 255, v >> 8)) for p in P for c in p for v in (int(c[0]) | int(c[1]) << 5 | int(c[2]) << 10,)); return o, idx, a, P
# ================================================================ painting: everything is drawn four times too large, then shrunk
from PIL import Image, ImageDraw, ImageFilter
Q = 4; W, H = 160*Q, 96*Q
def hx(c): return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))
class Paint:
    def __init__(s, *sky):
        """sky: (height 0..1, colour) stops"""
        y = np.linspace(0, 1, H); st = sorted(sky); a = np.stack([np.interp(y, [q[0] for q in st], [hx(q[1])[k] for q in st]) for k in range(3)], -1); s.im = Image.fromarray(np.repeat(a[:, None], W, 1).astype(np.uint8)); s.d = ImageDraw.Draw(s.im)
    def e(s, x, y, rx, ry, c): s.d.ellipse([(x-rx)*Q, (y-ry)*Q, (x+rx)*Q, (y+ry)*Q], fill=hx(c)); return s
    def r(s, x, y, w, h, c, rad=0): s.d.rounded_rectangle([x*Q, y*Q, (x+w)*Q-1, (y+h)*Q-1], rad*Q, fill=hx(c)); return s
    def p(s, pts, c): s.d.polygon([(x*Q, y*Q) for x, y in pts], fill=hx(c)); return s
    def l(s, pts, c, w=1): s.d.line([(x*Q, y*Q) for x, y in pts], fill=hx(c), width=int(w*Q), joint='curve'); return s
    def arc(s, x, y, rx, ry, a, b, c, w=1): s.d.arc([(x-rx)*Q, (y-ry)*Q, (x+rx)*Q, (y+ry)*Q], a, b, fill=hx(c), width=int(w*Q)); return s
    def glow(s, x, y, r, c, k=.6):
        yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot(xx/Q-x, yy/Q-y)/r; a = np.asarray(s.im).astype(float); w = (np.clip(1-d, 0, 1)**1.6*k)[..., None]; s.im = Image.fromarray((a*(1-w)+np.array(hx(c))*w).astype(np.uint8)); s.d = ImageDraw.Draw(s.im); return s
    def hills(s, y, amp, c, seed, step=1.0):
        R = np.random.RandomState(seed); ph = R.rand(4)*7; f = (1, 2.3, 3.9, 7.1); x = np.arange(0, 161, 2); h = y+sum(amp/(k+1)*np.sin(x/160*6.28*f[k]*step+ph[k]) for k in range(4)); s.p([(0, 96)]+list(zip(x, h))+[(160, 96)], c); s.h = np.interp(np.arange(161), x, h); return s
    def stars(s, n, seed, top=60, c='f8f0d0'):
        R = np.random.RandomState(seed)
        for _ in range(n): x, y = int(R.randint(0, 160)), int(R.randint(0, top)); s.r(x, y, 1, 1, c if R.rand() < .6 else '9098d0')
        return s
    def face(s, x, y, r, a='d8f8f0', b='58c0b8', ink='183058', mood=0):
        """KINDLY"""
        for q in range(14): an = q/14*2*np.pi+.2; s.e(x+np.cos(an)*r*1.13, y+np.sin(an)*r*1.13, r*.12, r*.12, a)
        s.e(x, y, r, r, b); s.e(x, y, r*.86, r*.86, a); w = max(1, r*.07)
        if mood == 0: s.arc(x-r*.36, y-r*.12, r*.17, r*.17, 180, 360, ink, w); s.arc(x+r*.36, y-r*.12, r*.17, r*.17, 180, 360, ink, w); s.arc(x, y+r*.1, r*.5, r*.42, 20, 160, ink, w)
        else: s.e(x-r*.34, y-r*.12, r*.09, r*.13, ink); s.e(x+r*.34, y-r*.12, r*.09, r*.13, ink); s.arc(x, y+r*.2, r*.3, r*.2, 25, 155, ink, w)
        return s
    def glove(s, x, y, k=1.0, fl=1, c='f8f8f8', sh='b0c0d8'):
        """an open white hand, palm up"""
        P = lambda a, b: (x+a*k*fl, y+b*k)
        for a0, b0, a1, b1, w in ((-6, 2, -16, -4, 5), (-2, 3, -19, 2, 5), (-1, 5, -17, 8, 5), (4, -1, -3, -9, 5)): s.l([P(a0, b0), P(a1, b1)], sh, w*k+1.2); s.e(*P(a1, b1), (w*k+1.2)/2, (w*k+1.2)/2, sh)
        s.e(*P(3, 4), 10*k+.7, 8*k+.7, sh)
        for a0, b0, a1, b1, w in ((-6, 2, -16, -4, 5), (-2, 3, -19, 2, 5), (-1, 5, -17, 8, 5), (4, -1, -3, -9, 5)): s.l([P(a0, b0), P(a1, b1)], c, w*k); s.e(*P(a1, b1), w*k/2, w*k/2, c)
        s.e(*P(3, 4), 10*k, 8*k, c); a, b = P(11, 4); s.r(a-(0 if fl > 0 else 7*k), b-7*k, 7*k, 14*k, c, 2*k); s.l([(a+(1 if fl > 0 else -1)*2*k, b-6*k), (a+(1 if fl > 0 else -1)*2*k, b+6*k)], sh, 1); return s
    def wren(s, x, y, k=1.0, coat='28a0a0', dark=None):
        """standing with her back to us, feet at y"""
        c = lambda v: dark or v
        s.r(x-3*k, y-5*k, 2.4*k, 5*k, c('483858')); s.r(x+.6*k, y-5*k, 2.4*k, 5*k, c('483858')); s.p([(x-4.5*k, y-4*k), (x+4.5*k, y-4*k), (x+3*k, y-12*k), (x-3*k, y-12*k)], c(coat)); s.r(x-3.4*k, y-13*k, 6.8*k, 2.4*k, c('e84838'), .8*k); s.p([(x+2*k, y-12*k), (x+7*k, y-10*k), (x+6*k, y-7.6*k), (x+2*k, y-10.6*k)], c('e84838')); s.e(x, y-16.4*k, 4*k, 4.2*k, c('302028')); return s
    def moth(s, x, y, k=1.0, lit=True):
        if lit: s.glow(x, y, 16*k, 'f8d878', .8)
        s.e(x-3.4*k, y-1.6*k, 3*k, 2.4*k, 'f8e8c0' if lit else '8088a0'); s.e(x+3.4*k, y-1.6*k, 3*k, 2.4*k, 'f8e8c0' if lit else '8088a0'); s.e(x, y, 2.4*k, 3*k, 'f8c048' if lit else '505870'); return s
    def out(s): return np.asarray(s.im.resize((160, 96), Image.LANCZOS)).astype(float)/255
LOGO = {'U': 'X...X X...X X...X X...X X...X X...X .XXX.', 'N': 'X...X XX..X XX..X X.X.X X..XX X..XX X...X', 'K': 'X...X X..X. X.X.. XX... X.X.. X..X. X...X', 'I': 'XXX .X. .X. .X. .X. .X. XXX', 'D': 'XXXX. X...X X...X X...X X...X X...X XXXX.', 'L': 'X.... X.... X.... X.... X.... X.... XXXXX', 'Y': 'X...X X...X .X.X. ..X.. ..X.. ..X.. ..X..'}
def logo(a, x, y, hi='f8f0c8', mid='f8b850', lo='d86040', ink='181030'):
    """painted straight onto the finished picture so that every edge stays sharp"""
    m = np.zeros((96, 160), bool); cx = x
    for i, ch in enumerate('UNKINDLY'):
        g = LOGO[ch].split(); s = 3; dy = (0, 1, 0, 1, 0, 1, 0, 1)[i] if 0 else 0
        for j, r in enumerate(g):
            for k, c in enumerate(r):
                if c == 'X': m[y+dy+j*s:y+dy+j*s+s, cx+k*s:cx+k*s+s] = 1
        cx += (len(g[0])+1)*s
    o = np.zeros_like(m)
    for dx in (-1, 0, 1, 2):
        for dy in (-1, 0, 1, 2): o |= np.roll(np.roll(m, dx, 1), dy, 0)
    a[o] = np.array(hx(ink))/255; yy = np.mgrid[0:96, 0:160][0]
    for b, c in ((0, hi), (8, mid), (15, lo)): a[m & (yy >= y+b)] = np.array(hx(c))/255
    return a
def houses(p, y, xs, wall='383060', roof='282048', lit='f8c860'):
    for i, x in enumerate(xs): w = 9+i % 3*2; h = 6+i % 2*2; p.r(x, y-h, w, h, wall); p.p([(x-2, y-h), (x+w+2, y-h), (x+w/2, y-h-6)], roof); p.r(x+w/2-1.5, y-h+2, 3, 3, lit)
def title():
    p = Paint((0, '181040'), (.45, '583078'), (.75, 'c85878'), (1, 'f09868')); p.stars(46, 3, 44); p.glow(80, 62, 62, 'a0f0e0', .55); p.face(80, 60, 30); p.hills(74, 4, '603068', 5); p.hills(82, 3, '402050', 9); houses(p, 88, (8, 24, 40, 108, 126, 143), '301840', '201030'); p.hills(89, 1.5, '181030', 12); p.wren(74, 91, .95); p.moth(88, 74, .9); return logo(p.out(), 14, 6)
def offer():
    p = Paint((0, '405888'), (.28, 'a87890'), (.5, 'f0a878'), (1, 'f8c888')); p.hills(66, 3, 'a87858', 2); p.hills(74, 2, '785040', 8)
    for x in range(4, 60, 7): p.l([(x, 82), (x+1, 74)], 'd8b050', 1); p.e(x+1, 73, 1.4, 2.4, 'f8d868')
    p.r(0, 80, 160, 16, '483038'); p.glove(98, 44, 1.75); p.r(66, 26, 26, 19, 'f8f0d8', 1); 
    for j in range(4): p.r(69, 29+j*3, (19, 16, 18, 8)[j], 1, '9080a0')
    p.l([(80, 42), (89, 39)], 'c03040', 1)
    for i, x in enumerate((12, 23, 33, 46)): k = (1, .8, 1.05, .6)[i]; p.wren(x, 88, k, ('7858a0', 'a86050', '507090', 'c09050')[i], None)
    return p.out()
def comfort():
    p = Paint((0, 'f8b0a0'), (.6, 'f8d8b8'), (1, 'f8f0d0')); p.glow(80, 34, 70, 'f8f8e8', .8); p.face(80, 32, 25, 'f8f8f0', 'f0a890', '905068'); p.hills(66, 1, '98c088', 4); p.r(0, 70, 160, 26, '78a878')
    for r, (y, n, s) in enumerate(((70, 9, 1), (80, 7, 1.3), (92, 5, 1.7))):
        for i in range(n): x = (i+.5)*160/n; w = 8*s; p.r(x-w/2, y-6*s, w, 6*s, 'f8f0e0'); p.p([(x-w*.7, y-6*s), (x+w*.7, y-6*s), (x, y-11*s)], 'd87878'); p.r(x-1*s, y-3.4*s, 2*s, 3.4*s, 'a06070')
    p.glove(16, 34, 1.1, -1); p.glove(144, 34, 1.1); return p.out()
def silence():
    p = Paint((0, '080820'), (.6, '182050'), (1, '304070')); R = np.random.RandomState(4)
    for k in range(30): t = R.rand(); p.glow(20+t*130, 64-t*62+R.randn()*5, 10+R.rand()*8, '7078c8', .16)
    p.stars(190, 8, 74); p.stars(30, 10, 60, 'f8f8f8')
    for x, y in ((34, 18), (120, 12), (92, 34), (58, 44)): p.r(x-1, y, 3, 1, 'f8f8f8'); p.r(x, y-1, 1, 3, 'f8f8f8')
    p.hills(80, 5, '101838', 6, .6); p.hills(90, 2, '080818', 3, .7); y = p.h[62]; p.wren(62, y+1, 1.5, dark='04040c'); p.moth(74, y-9, 1.0, False); p.e(140, p.h[140], 11, 11, '080818'); p.arc(140, p.h[140], 11, 11, 180, 360, '384878', 1); return p.out()
def crowd():
    p = Paint((0, '081028'), (.6, '103050'), (1, '205068')); p.glow(80, 30, 64, '90f0e0', .6); p.face(80, 29, 24, mood=1); R = np.random.RandomState(3)
    for i in range(32):
        a = i/32*2*np.pi*2.2; r = 26+i*1.55; x, y = 80+np.cos(a)*r*1.05, 48+np.sin(a)*r*.52
        if 2 < x < 158 and 4 < y < 82 and np.hypot(x-80, y-29) > 30: c = ('f8c858', 'f89068', 'f8f0b8', 'f0a0c8')[i % 4]; p.glow(x, y, 6, c, .5); p.r(x-2, y-2.5, 4, 5, c, 1); p.r(x-2, y-1, 4, 1, 'a06040')
    p.r(0, 84, 160, 12, '081020'); p.wren(74, 91, 1.15); p.moth(90, 66, 1.3); return p.out()
def meeting():
    p = Paint((0, '68b8e8'), (.5, 'b0e0f0'), (1, 'b0e0f0')); p.e(136, 14, 10, 10, 'f8e080'); p.hills(50, 4, '88b868', 2); p.hills(60, 3, '609850', 7); houses(p, 60, (6, 24, 128, 144), 'e8d0a8', 'b05848', '584060')
    p.p([(20, 64), (140, 64), (156, 82), (4, 82)], 'b87848'); p.r(4, 82, 152, 3, '805030'); p.r(12, 85, 4, 11, '805030'); p.r(144, 85, 4, 11, '805030')
    C = ('d05848', '5878b8', 'e0a040', '58a070', '9060a8', 'c87090', '487888')
    for i, x in enumerate((30, 46, 62, 98, 114, 130)): k = 1.0+(i % 3)*.08; y = 66; p.r(x-4*k, y-9*k, 8*k, 9*k, C[i], 2); p.e(x, y-13*k, 3.8*k, 4*k, ('f0c8a0', 'b87850', 'e8b890')[i % 3]); p.e(x, y-15*k, 3.9*k, 2.6*k, ('483028', 'd8d8d8', '302028', 'a85030')[i % 4])
    p.l([(47, 57), (54, 46)], C[1], 3); p.l([(113, 57), (105, 47)], C[4], 3)
    p.r(70, 40, 20, 24, '907898', 2); p.face(80, 50, 8, 'f8f8e8', 'f8c058', '583048', 1); p.e(80, 72, 9, 3, 'f8f8f8'); p.r(74, 65, 12, 6, 'f0b0b8', 1); p.r(74, 65, 12, 2, 'f8f8f8', 1); p.r(79.5, 61, 1, 4, 'e84838')
    p.wren(40, 95, 1.2); p.moth(56, 74, 1.1, True) if 0 else [p.e(53, 73, 3, 2.4, 'f8f0d0'), p.e(59, 73, 3, 2.4, 'f8f0d0'), p.e(56, 75, 2.4, 3, 'f8c048')]; p.wren(112, 95, 1.05, 'a07048'); return p.out()
LIST = ((title, .02, (66, 60, 34, 34)), (offer, .02, (6, 64, 48, 28)), (comfort, .02, (56, 8, 48, 50)), (silence, .02, (50, 56, 36, 30)), (crowd, .016, (62, 56, 42, 36)), (meeting, .016, (24, 58, 44, 38)))
def one(i):
    f, d, (x, y, w, h) = LIST[i]; fo = np.ones((12, 20)); fo[y//8:(y+h+7)//8, x//8:(x+w+7)//8] = 5; return pack(f(), seed=i, dither=d, focus=fo)[0]      # the figures matter more than the sky
def all():
    """slow, so kept until this file changes"""
    import hashlib, pickle
    import subprocess
    from pack import OUT
    h = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest(); f = os.path.join(OUT, '..', 'pics.cache')
    if os.path.exists(f):
        k, v = pickle.load(open(f, 'rb'))
        if k == h: return v
    q = [subprocess.Popen([sys.executable, os.path.abspath(__file__), '-one', str(i)], stdout=subprocess.PIPE) for i in range(len(LIST))]; v = [x.communicate()[0] for x in q]; assert {len(x) for x in v} == {3840+240+48}, [len(x) for x in v]; os.makedirs(OUT, exist_ok=True); pickle.dump((h, v), open(f, 'wb')); return v
if __name__ == '__main__' and sys.argv[1] == '-one': sys.stdout.buffer.write(one(int(sys.argv[2])))
elif __name__ == '__main__':
    o = Image.new('RGB', (3*164, 2*200)); 
    for i, (f, d, (x, y, w, h)) in enumerate(LIST):
        a = f(); fo = np.ones((12, 20)); fo[y//8:(y+h+7)//8, x//8:(x+w+7)//8] = 5; idx, at, P = quant(a, seed=i, dither=d, focus=fo); im = np.zeros((96, 160, 3), np.uint8)
        for t in range(240): y, x = t//20*8, t % 20*8; im[y:y+8, x:x+8] = P[at[t]][idx[t]]*8
        o.paste(Image.fromarray(im), (i % 3*164, i//3*200)); o.paste(Image.fromarray((a*255).astype(np.uint8)), (i % 3*164, i//3*200+99))
    o.resize((o.width*2, o.height*2), 0).save(sys.argv[1])
