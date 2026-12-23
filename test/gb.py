"""Headless test harness: PyBoy + the linker's symbol table + names from the generator."""
import json, os, re, sys, warnings; warnings.filterwarnings('ignore')
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, os.path.join(ROOT, 'tools'))
B = {'a': 'a', 'b': 'b', 's': 'start', 'e': 'select', 'u': 'up', 'd': 'down', 'l': 'left', 'r': 'right'}
NM = json.load(open(os.path.join(ROOT, 'build', 'gen', 'names.json')))
# offsets inside save_t (see game.h)
SV = {}
def _sv():
    o = 0
    for n, z in (('magic', 1), ('map', 1), ('x', 1), ('y', 1), ('lv', 1), ('xp', 2), ('hp', 1), ('hpmax', 1), ('heatmax', 1), ('cpmax', 1), ('bolts', 2), ('tins', 1), ('tinmax', 1), ('gun', 1), ('guns', 1), ('gunlv', 6), ('tool', 1), ('tools', 1), ('keys', 10), ('big', 1), ('cores', 1), ('cells', 1), ('sparks', 1), ('voices', 1), ('consents', 1), ('chips', 5), ('chon', 5), ('q', 48), ('seen', 72), ('rooms', 72), ('trams', 1), ('cleared', 4), ('sec', 2), ('hours', 2), ('deaths', 2), ('kills', 2), ('opt', 1), ('region', 1), ('lastx', 1), ('lasty', 1), ('flags', 256), ('nos', 2), ('ngp', 1), ('night', 1), ('medal', 4), ('met', 4), ('more', 12), ('sum', 1)): SV[n] = (o, z); o += z
    return o
SVN = _sv()
class GB:
    def __init__(s, rom=None, sound=False, ram=None):
        from pyboy import PyBoy
        s.rom = rom or os.path.join(ROOT, 'build', 'unkindly.gbc'); s.pb = PyBoy(s.rom, window='null', sound_emulated=sound, cgb=True, log_level='ERROR', ram_file=ram); s.pb.set_emulation_speed(0); s.syms()
    def syms(s):
        s.sym = {}; s.held = set(); s.n = 0
        for l in open(os.path.join(ROOT, 'build', 'unkindly.noi')):
            m = re.match(r'DEF (\S+) 0x([0-9A-Fa-f]+)', l)
            if m: s.sym[m.group(1)] = int(m.group(2), 16)
    def a(s, n): return s.sym['_'+n] & 0xFFFF
    def g(s, n, i=0): return s.pb.memory[s.a(n)+i]
    def g16(s, n, i=0): a = s.a(n)+2*i; return s.pb.memory[a] | s.pb.memory[a+1] << 8
    def w(s, n, v, i=0): s.pb.memory[s.a(n)+i] = v & 255
    def w16(s, n, v, i=0): a = s.a(n)+2*i; s.pb.memory[a] = v & 255; s.pb.memory[a+1] = v >> 8 & 255
    # the saved game
    def sv(s, n, i=0): o, z = SV[n]; a = s.a('g')+o; return s.pb.memory[a] | s.pb.memory[a+1] << 8 if z == 2 else s.pb.memory[a+i]
    def svw(s, n, v, i=0):
        o, z = SV[n]; a = s.a('g')+o
        if z == 2: s.pb.memory[a] = v & 255; s.pb.memory[a+1] = v >> 8
        else: s.pb.memory[a+i] = v & 255
    def flag(s, n): f = NM['flags'][n]; return s.pb.memory[s.a('g')+SV['flags'][0]+(f >> 3)] >> (f & 7) & 1
    def setflag(s, n, v=1):
        f = NM['flags'][n]; a = s.a('g')+SV['flags'][0]+(f >> 3); b = s.pb.memory[a]; s.pb.memory[a] = b | 1 << (f & 7) if v else b & ~(1 << (f & 7))
    def ents(s):
        o = []
        for i in range(14):
            b = list(s.pb.memory[0xC400+32*i:0xC400+32*i+32])
            if b[0]: o.append(dict(i=i, type=b[0], st=b[1], x=(b[2] | b[3] << 8)/16, y=(b[4] | b[5] << 8)/16, z=(b[6] | b[7] << 8), hp=b[14], src=b[22], a=b[23]))
        return o
    @property
    def pos(s): return s.g16('p_x')/256, s.g16('p_y')/256
    @property
    def map(s): return NM['maps'][s.g('mapid')] if s.g('mapid') < len(NM['maps']) else None
    def hold(s, keys):
        k = set(keys)
        for x in s.held-k: s.pb.button_release(B[x])
        for x in k-s.held: s.pb.button_press(B[x])
        s.held = k
    def run(s, n=1, keys=None):
        if keys is not None: s.hold(keys)
        if n > 1: s.pb.tick(n-1, False)
        s.pb.tick(1, True); s.n += n
    def tap(s, k, after=8, n=4): s.run(n, k); s.run(after, '')
    def shot(s, path=None, z=1):
        im = s.pb.screen.image.convert('RGB').copy()
        if z != 1: im = im.resize((160*z, 144*z), 0)
        if path: im.save(path)
        return im
    def new(s):
        """title -> new game in slot 1"""
        s.run(150, ''); s.tap('s', 30)
    def goto(s, m, x, y, d=0):
        """jump to another map"""
        s.w('go_x', x); s.w('go_y', y); s.w('go_d', d); s.w('go_map', NM['maps'].index(m)); s.run(80, '')
    def talk(s, lim=60, cb=None):
        """press A until nobody is talking"""
        for i in range(lim):
            if not s.g('box_on') : break
            s.tap('a', 6)
            if cb: cb(i)
def sheet(ims, cols, path, z=2):
    w, h = ims[0].size; r = (len(ims)+cols-1)//cols; o = Image.new('RGB', (cols*(w+4), r*(h+4)), (60, 60, 60))
    for i, im in enumerate(ims): o.paste(im, (i % cols*(w+4), i//cols*(h+4)))
    if z != 1: o = o.resize((o.width*z, o.height*z), 0)
    o.save(path)
