"""Preview helpers: contact sheets as PNG."""
import numpy as np
from PIL import Image
OB = [[(0,0,0),(32,24,48),(40,152,160),(208,248,232)], [(0,0,0),(88,40,32),(224,72,56),(248,200,152)], [(0,0,0),(64,16,32),(208,56,56),(248,184,152)], [(0,0,0),(16,48,40),(64,152,72),(200,240,144)], [(0,0,0),(32,32,56),(112,128,160),(232,240,248)], [(0,0,0),(48,16,72),(144,80,184),(240,192,240)], [(0,0,0),(72,40,16),(224,144,40),(248,232,136)], [(0,0,0),(248,248,248),(248,248,248),(248,248,248)]]
def sheet(items, fn, cols=8, bg=(120, 168, 96), z=4):
    """items: list of (array, palette number)"""
    w = max(a.shape[1] for a, _ in items)+4; h = max(a.shape[0] for a, _ in items)+4; rows = -(-len(items)//cols); im = np.zeros((rows*h, cols*w, 3), np.uint8); im[:] = bg
    for i, (a, p) in enumerate(items):
        y0, x0 = i//cols*h+2, i % cols*w+2; pal = np.array(p if isinstance(p, list) else OB[p], np.uint8); m = a > 0; v = im[y0:y0+a.shape[0], x0:x0+a.shape[1]]; v[m] = pal[a[m]]
    Image.fromarray(im).resize((cols*w*z, rows*h*z), 0).save(fn)
