"""Makes room in a tile set: throws out tiles nobody uses, then lets the two most alike share one, until it is small enough."""
import numpy as np
FLIP = ((0, lambda a: a), (0x20, lambda a: a[:, ::-1]), (0x40, lambda a: a[::-1]), (0x60, lambda a: a[::-1, ::-1]))
def squeeze(t, limit, maps):
    if len(t.tl) <= limit: return 0
    use = np.zeros(len(t.tl), int); seen = set()
    for M in maps:
        for m in list(M.m.ravel())+[c for p in M.patches for c in (p[3], p[4])]: 
            seen.add(int(m))
            for q, _ in t.ml[int(m)]:
                if q >= 0: use[q] += 1
    more = {int(t.und[m]) for m in seen}
    for m in more-seen:
        for q, _ in t.ml[m]:
            if q >= 0: use[q] += 3
    n = 0; alive = set(range(len(t.tl))); A = np.array(t.tl).astype(int); to = {}; pairs = []
    for f, g in FLIP:
        B = np.array([g(a) for a in A])
        for i in range(1, len(A)): d = np.abs(B[:i]-A[i]).sum((1, 2)); pairs += [(int(v)*min(use[i], use[j]), int(v), i, j, f) for j, v in enumerate(d)]
    for w, d, i, j, f in sorted(pairs):
        if len(alive) <= limit: break
        if i not in alive or j not in alive: continue
        if use[i] > use[j]: i, j = j, i
        alive.discard(i); to[i] = (j, f); use[j] += use[i]; n += 1
    def end(i, f=0):
        while i in to: j, g = to[i]; i = j; f ^= g
        return i, f
    new = {o: k for k, o in enumerate(sorted(alive))}
    for q in t.ml:
        for k, (i, at) in enumerate(q):
            if i >= 0: j, f = end(i); q[k] = (new[j], at ^ f)
    t.tl = [t.tl[o] for o in sorted(alive)]; return n
