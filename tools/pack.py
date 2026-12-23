"""Puts every piece of data into 16 KB banks and remembers where it went."""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'gen')
FIRST = 16; KEEP = range(64, 72)      # these eight are for code and music
class Pack:
    def __init__(s): s.b = {}; s.loc = {}
    def add(s, data, name=None, align=16, bank=None):
        """returns (bank, address)"""
        data = bytes(data); assert len(data) <= 16384, (name, len(data)); k = FIRST if bank is None else bank
        while True:
            cur = s.b.setdefault(k, bytearray()); p = -(-len(cur)//align)*align
            if p+len(data) <= 16384: break
            k += 1; assert bank is None, ('bank full', name)
            if k in KEEP: k = KEEP[-1]+1
        cur.extend(bytes(p-len(cur))); cur.extend(data); r = (k, 0x4000+p)
        if name: s.loc[name] = r
        return r
    def reloc(s, code, rel, name=None):
        """code with 16-bit addresses at the offsets in rel, counted from its own start"""
        k, a = s.add(bytes(len(code)), name, align=1); b = bytearray(code)
        for o in rel: v = (b[o] | b[o+1] << 8)+a; b[o] = v & 255; b[o+1] = v >> 8
        s.b[k][a-0x4000:a-0x4000+len(b)] = b; return k, a
    def write(s):
        os.makedirs(OUT, exist_ok=True)
        for f in os.listdir(OUT):
            if f.startswith('bank') and int(f[4:].split('.')[0]) not in s.b: os.remove(os.path.join(OUT, f))
        for k, v in s.b.items():
            b = os.path.join(OUT, 'bank%d.bin' % k); old = open(b, 'rb').read() if os.path.exists(b) else None
            if old == bytes(v) and os.path.exists(b[:-3]+'c'): continue
            open(b, 'wb').write(v)
            open(os.path.join(OUT, 'bank%d.c' % k), 'w').write('#pragma bank %d\n#include <gbdk/incbin.h>\nINCBIN(bank%d, "build/gen/bank%d.bin")\n' % (k, k, k))
        return {k: len(v) for k, v in s.b.items()}
