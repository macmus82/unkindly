"""The last question: gives each answer once, from a saved game just before it, and keeps every new picture.
  python endings.py OUTDIR 0|1|2|title     (ending 2 needs 24 voices; 'few' asks for it without them)"""
from play import *
from PIL import Image
def sheet(ims, path, cols=5):
    w = Image.new('RGB', (cols*164, (len(ims)+cols-1)//cols*148), (40, 40, 60))
    for i, im in enumerate(ims): w.paste(im, (i % cols*164+2, i//cols*148+2))
    w.save(path)
def main():
    out, what = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); g = Play(); ims = []
    if what == 'title':
        for i in range(40): g.run(12, ''); ims.append(g.shot())
        g.new(); last = None
        for i in range(700):
            if g.map == 'p0' and not g.g('box_on') and g.fl(FL['t_first']): ims.append(g.shot()); break
            g.run(6, ''); im = g.shot(); b = im.tobytes()
            if i % 7 == 0: ims.append(im)
            g.tap('a', 4, 3)
        keep = []; [keep.append(im) for im in ims if not keep or im.tobytes() != keep[-1].tobytes()]; sheet(keep[:60], out+'/title.png', 6); print('title and intro:', len(keep), 'pictures'); return
    ev = events(); n = next(i for i, e in enumerate(ev) if any(x[0] == 'ending' for x in e[1])); pretend(g, ev, n); g.w('god', 1); e = 2 if what == 'few' else int(what)
    g.svw('voices', 8 if what == 'few' else 30); ans = [2] if what == 'few' else g.answers('kin2', [('ending', e)]); print('ending', what, 'answers', ans, 'dead_KINDLY', g.fl(FL['dead_KINDLY'])); opt = g.sv('opt'); g.goto('b9', 10, 12, 1); q = list(ans); quiet = 0; since = 0
    for i in range(150 if what == 'few' else 4000):
        g.adv(1, '') if g.g('box_on') else g.adv(4, '')
        g.pb.tick(1, True); g.n += 1
        if i % 9 == 0:
            im = g.shot()
            if not ims or im.crop((0, 0, 160, 92)).tobytes() != ims[-1].crop((0, 0, 160, 92)).tobytes(): ims.append(im)
        if g.g('box_on') and g.cursor():
            ims.append(g.shot()); k = q.pop(0) if q else 0
            for _ in range(k): g.adv(3, 'd'); g.adv(3, '')
            g.adv(3, 'a'); g.adv(5, '')
        elif g.sv('opt') != opt: break
        else: g.adv(2, 'a'); g.adv(3, '')
    for i in range(4): g.adv(20, ''); g.pb.tick(1, True); ims.append(g.shot())
    d = g.sv('opt') ^ opt; print('ending', what, 'options changed by', hex(d), '->', 'ok' if d == 16 << e and what != 'few' else ('ok, refused' if what == 'few' else 'none') if not d else 'NOT the one asked for', 'after', i, 'steps,', len(ims), 'pictures')
    step = max(1, len(ims)//40); sheet(ims[::step][:44]+ims[-4:], '%s/end_%s.png' % (out, what), 6)
if __name__ == '__main__': main()
