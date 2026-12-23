"""Films real play, picture and sound, on the accurate core. The bot plays; its health is topped up.
python film.py OUT.mp4 CLIP [CLIP ...]     CLIP = title:<seconds> | <event>:<skip s>:<length s>[:map,x,y[,minutes on the clock]] | first:<skip>:<length>     (events are numbered as in play.py)
     | fly:<1-4>:<skip>:<length> | night:<floor>:<skip>:<length>     (a mail run, the night shift: flown and fought by x_fly.py and x_night.py)
     | chalk:<1-9>:<skip>:<length>[:hat]     (one of Dot's worlds)
     | x:<name>:<letter>:<skip>:<length>[:arguments]     (any other test at work, x_<name>.py, counted from the first map whose name begins with that letter)
python film.py look OUT.png CLIP ...       only a picture every second, to choose from. Needs SAMEBOY_LIB and SAMEBOY_BOOT"""
import sys, os, subprocess, tempfile, wave; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sameboy
from sameboy import SB, L
from play import *
R = 48000; FPS = 4194304/70224
class Done(Exception): pass
class Actor(SB, Play):
    def __init__(s):
        SB.__init__(s, rate=R); s.fire_t = 0; s.keys = ''; s.log = []; s.hits = 0; s.hp0 = None; s.jump_t = 0; s.stat = {}; s.seen = []; s.lag = 3
        s.pf = 0; s.ban = {}; s.talks = 0; s.note = []; s.cache = {}; s.plan_ans = []; s.quiet = False; s.solving = False; s.notyet = set(); s.sink = None; s.left = s.wait = 0; s.t0 = 0
        s.pb.tick = lambda n=1, draw=False: s.go(n); s.pb.hook_register = lambda *a: None
    def go(s, n):
        for _ in range(n):
            L.m_run(s.m, 1); t = s.g('e_rot'); s.pf += (t-s.t0) % 60; s.t0 = t      # e_rot counts frames of play: it stands still in talks and menus
            if s.sink is None: continue
            if s.wait > 0: s.wait -= 1; continue
            s.sink(np.ctypeslib.as_array(L.m_px(s.m), (144, 160, 4))[..., :3]); s.left -= 1
            if s.left <= 0: raise Done
    def run(s, n=1, keys=None, render=False):
        if keys is not None: s.hold(keys)
        s.go(n); s.n += n
def guest(name, args, letter, sink, wait, left, started):
    """films another test at work: it gets a console that shows every picture to us. The clip counts from the first map whose name begins with that letter"""
    import runpy
    class Seen(SB):
        def __init__(s, *a, **k): SB.__init__(s, rate=R); s.on = False; s.wait = int(wait*FPS); s.left = int(left*FPS); s.fire_t = 0; s.keys = ''; s.seen = []; s.lag = 3
        def run(s, n=1, keys=None, render=False):
            if keys is not None: s.hold(keys)
            s.n += n
            for i in range(n):
                L.m_run(s.m, 1)
                if not s.on: s.on = i == 0 and (s.map or '-')[0] == letter; continue
                if s.wait > 0: s.wait -= 1; continue
                if s.left == int(left*FPS): started(s)
                sink(np.ctypeslib.as_array(L.m_px(s.m), (144, 160, 4))[..., :3]); s.left -= 1
                if s.left <= 0: raise Done
    old = sameboy.SB, sys.argv, sys.stdout; sameboy.SB = Seen; sys.argv = [name]+args; sys.stdout = open(os.devnull, 'w')
    try: runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), name), run_name='guest')
    except SystemExit: pass
    finally: sameboy.SB, sys.argv, sys.stdout = old
def play(c, sink, ev, started):
    t = c.split(':')
    if t[0] in ('fly', 'night'): return guest('x_%s.py' % t[0], [t[1], 'sameboy', 'god'], t[0][0], sink, float(t[2]), float(t[3]), started)
    if t[0] == 'x': return guest('x_%s.py' % t[1], ['sameboy']+[a for a in t[5:]], t[2], sink, float(t[3]), float(t[4]), started)
    g = Actor()
    if t[0] == 'title': g.go(150); g.sink = sink; g.left = int(float(t[1])*FPS); started(g); g.go(99999)
    if t[0] == 'chalk':
        n = int(t[1]); g.begin(); g.gear(n); g.w('god', 1); [g.setflag(f) for f in ('met_elder', 'moth', 'percy1', 'no3', 'hat%s' % (t[4] if len(t) > 4 else 1))]; g.svw('more', int(t[4]) if len(t) > 4 else 0, 4); g.goto('c%d' % (27+n), 2, 9, 3); g.settle(); g.wait = int(float(t[2])*FPS); g.left = int(float(t[3])*FPS); g.sink = sink; started(g)
        for _ in range(9): g.side_go(g.M.m.shape[1]-5, 9)
        return
    if t[0] == 'first': n = 1; g.begin(sleep=False)
    else: n = int(t[0]); pretend(g, ev, n)
    g.w('god', 1)
    if len(t) > 3: m, x, y, *h = t[3].split(','); h and g.svw('hours', int(h[0])); g.goto(m, int(x), int(y))
    g.settle(); g.wait = int(float(t[1])*FPS)
    g.sink = sink; g.left = int(float(t[2])*FPS); started(g)
    for q in range(n, n+30):
        try: g.attempt(ev[q])
        except Fail as x: print('failed', q, x)
def main():
    look = sys.argv[1] == 'look'; out = sys.argv[2 if look else 1]; clips = sys.argv[3 if look else 2:]; ev = events(); parts = []; ims = []
    with tempfile.TemporaryDirectory() as T:
        for q, c in enumerate(clips):
            path = os.path.join(T, 'c%d' % q); k = [0]
            if look:
                def sink(a):
                    if k[0] % 60 == 0: ims.append(Image.fromarray(a.copy(), 'RGB'))
                    k[0] += 1
                try: play(c, sink, ev, lambda g: None)
                except Done: pass
                while len(ims) % 12: ims.append(Image.new('RGB', (160, 144)))
                continue
            p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '160x144', '-r', '%f' % FPS, '-i', '-', '-vf', 'scale=960:864:flags=neighbor', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', path+'.v.mp4'], stdin=subprocess.PIPE)
            buf = np.zeros((int(R*60), 2), np.int16); who = []
            def sink(a):
                if not k[0]: L.m_aud(who[0].m, buf.ctypes.data, len(buf))
                k[0] += 1; p.stdin.write(a.tobytes())
            try: play(c, sink, ev, who.append)
            except Done: pass
            n = L.m_an(who[0].m); L.m_aud(who[0].m, None, 0); p.stdin.close(); p.wait(); x = buf[:n]; f = np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1])/2400)[:, None]
            w = wave.open(path+'.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*f).astype(np.int16).tobytes()); w.close()
            subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', path+'.v.mp4', '-i', path+'.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', path+'.mp4']); parts.append(path+'.mp4'); print(c, k[0], 'frames', flush=True)
        if look: sameboy.sheet(ims, 12, out, 1); return
        open(os.path.join(T, 'l.txt'), 'w').write(''.join("file '%s'\n" % v for v in parts)); subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(T, 'l.txt'), '-c', 'copy', '-movflags', '+faststart', out])
    print(out, os.path.getsize(out)//1024, 'KB')
if __name__ == '__main__': main()
