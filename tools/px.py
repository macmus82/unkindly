"""Small pixel-drawing kit: canvases of colour indexes 0-3 (-1 = see-through) plus one palette number per 8x8 tile."""
import numpy as np


def rgb(h):
    r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return (r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10)


def enc(t):
    """8x8 array -> 16 bytes of Game Boy tile data"""
    o = bytearray()
    for r in t:
        o.append(sum((int(v) & 1) << (7-i) for i, v in enumerate(r)))
        o.append(sum((int(v) >> 1 & 1) << (7-i) for i, v in enumerate(r)))
    return bytes(o)


def grid(txt):
    """text grid -> array; '.' is 0"""
    rows = [r for r in txt.split()]
    w = max(map(len, rows))
    return np.array([[0 if c == '.' else int(c) for c in r.ljust(w, '.')] for r in rows], np.int8)


def carr(name, b, ty='uint8_t'):
    b = list(b)
    return 'const %s %s[%d] = {\n%s\n};\n' % (ty, name, len(b), ',\n'.join(','.join(str(int(v)) for v in b[i:i+32]) for i in range(0, len(b), 32)))


class Cv:
    """w, h in pixels (multiples of 8)"""
    def __init__(s, w, h, pal=0, fill=-1):
        s.w, s.h = w, h
        s.a = np.full((h, w), fill, np.int8)
        s.p = np.full((h//8, w//8), pal, np.int8)

    def rect(s, x, y, w, h, c):
        s.a[max(0, y):max(0, y+h), max(0, x):max(0, x+w)] = c
        return s

    def box(s, x, y, w, h, line, fill=None):
        if fill is not None: s.rect(x, y, w, h, fill)
        s.rect(x, y, w, 1, line); s.rect(x, y+h-1, w, 1, line); s.rect(x, y, 1, h, line); s.rect(x+w-1, y, 1, h, line)
        return s

    def dot(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h: s.a[y, x] = c
        return s

    def dots(s, pts, c):
        for x, y in pts: s.dot(x, y, c)
        return s

    def line(s, x0, y0, x1, y1, c):
        n = int(max(abs(x1-x0), abs(y1-y0), 1))
        for i in range(n+1): s.dot(int(round(x0+(x1-x0)*i/n)), int(round(y0+(y1-y0)*i/n)), c)
        return s

    def disc(s, cx, cy, rx, ry, c, line=None):
        yy, xx = np.mgrid[0:s.h, 0:s.w]
        d = ((xx-cx)/max(rx, .5))**2+((yy-cy)/max(ry, .5))**2
        m = d <= 1
        s.a[m] = c
        if line is not None:
            i = ((xx-cx)/max(rx-1, .5))**2+((yy-cy)/max(ry-1, .5))**2 <= 1
            s.a[m & ~i] = line
        return s

    def art(s, x, y, txt):
        for j, r in enumerate(txt.split()):
            for i, c in enumerate(r):
                if c != '.': s.dot(x+i, y+j, int(c))
        return s

    def pal(s, x, y, w, h, p):
        """palette for a rectangle given in tiles"""
        s.p[y:y+h, x:x+w] = p
        return s

    def mirror(s):
        """copy the left half onto the right"""
        s.a[:, s.w//2:] = s.a[:, :s.w//2][:, ::-1]
        return s
