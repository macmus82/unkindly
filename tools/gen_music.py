#!/usr/bin/env python3
"""UNKINDLY's original soundtrack and sound effects -> build/gen/music.h, music.c (bank 11)"""
import os
from songlib import *
import songlib as L
MUS = []
def S(name, *a, **k): MUS.append(name); song(*a, **k)
Z = lambda n, bar=16: ' '.join(['.']*(n*bar))
def build():
    M, m = 'maj', 'min'
    # TITLE: a lullaby that is a little too kind. C, Am, F, Fm
    ch = [('c4', M), ('a3', m), ('f3', M), ('f3', m)]
    S('TITLE', 9, [rl(ch, '0.1.2.3.2.1.2.1.', 'pluck', 12)]*2+[pd(ch)],
      ['@soft '+Z(4), '@soft e5 - - - g5 - - - e5 - - - - - d5 - c5 - - - e5 - - - a4 - - - - - - - a4 - - - c5 - - - f5 - - - e5 - d5 - c5 - - - ab4 - - - g4 - - - - - - -', '@lead g5 - - - - - e5 - c5 - - - d5 - e5 - a5 - - - - - g5 - e5 - - - - - - - f5 - - - e5 - d5 - c5 - - - a4 - - - ab4 - - - c5 - - - g5 - - - - - - -'],
      [bl(['c2', 'a1', 'f1', 'f1'], 'r-------f-------', 'sub')]*2+[bl(['c2', 'a1', 'f1', 'f1'], 'r---o---f---o---', 'bass2')],
      [d(*['h.......h.......']*4), d(*['h...h...h...h.h.']*4), d(*['k...h...s...h.h.']*4)])
    # ORCHARD: a bright walk, G
    ch = [('g3', M), ('c4', M), ('g3', M), ('d4', M)]; c2 = [('e3', m), ('c4', M), ('a3', m), ('d4', M)]
    S('ORCHARD', 6, [st(ch, '..x...x...x...x.'), st(ch, '..x...x...x..xx.'), rl(c2, '0121032102123210', 'pluck', 12)],
      ['@lead d5 - b4 - g4 - b4 - d5 - - - e5 - d5 - e5 - c5 - g4 - c5 - e5 - - - g5 - e5 - d5 - b4 - g4 - b4 - d5 - g5 - f#5 - e5 - d5 - - - a4 - - - f#4 - a4 - d5 - - -', '@lead d5 - b4 - g4 - b4 - d5 - - - e5 - d5 - e5 - g5 - e5 - c5 - e5 - - - d5 - c5 - b4 - d5 - g5 - - - b5 - a5 - g5 - e5 - d5 - f#5 - a5 - - - g5 - f#5 - d5 - - -', '@soft b4 - - - e5 - - - g5 - - - - - f#5 - e5 - - - c5 - - - g4 - - - - - . . c5 - - - e5 - - - a5 - - - g5 - e5 - f#5 - - - - - d5 - a4 - - - - - . .'],
      [bl(['g1', 'c2', 'g1', 'd2'], 'r...o...f...o.r.', 'bass')]*2+[bl(['e1', 'c2', 'a1', 'd2'], 'r..r..o.r..r.f..', 'bass2')],
      [d(*['k...h..hs...h.h.']*4), d(*['k...h.khs...h.hh']*4), d(*['k.h.h.h.s.h.h.h.']*4)])
    # STILLWATER: half asleep, D minor nine
    ch = [('d3', m), ('bb3', M), ('f3', M), ('c4', M)]
    S('STILL', 10, [rl(ch, '0...2...3...1...', 'pluck', 12), pd(ch), rl(ch, '0.2.3.2.1.2.0.2.', 'pluck', 12)],
      ['@echo '+Z(4), '@soft f4 - - - - - - - a4 - - - - - - - d5 - - - - - c5 - bb4 - - - - - - - a4 - - - - - - - c5 - - - a4 - - - g4 - - - - - - - - - - - . . . .', '@soft a4 - - - d5 - - - f5 - - - e5 - - - d5 - - - bb4 - - - - - - - f4 - - - a4 - - - c5 - - - f5 - - - - - - - e5 - - - d5 - c5 - g4 - - - - - - -'],
      [bl(['d2', 'bb1', 'f1', 'c2'], 'r---------------', 'sub'), bl(['d2', 'bb1', 'f1', 'c2'], 'r-------f-------', 'sub'), bl(['d2', 'bb1', 'f1', 'c2'], 'r-----r-o-------', 'bass2')],
      [d(*['h.......h.......']*4), d(*['h.......h...h...']*4), d(*['k.......h.......']*4)])
    # WORKS: hammers, E minor
    ch = [('e3', m), ('e3', m), ('c3', M), ('b2', M)]; b = bl(['e1', 'e1', 'c2', 'b1'], 'r.r.o.r..rr.s.o.', 'bass')
    S('WORKS', 6, [st(ch, 'x...x..x..x.x...'), st(ch, 'x...x..x..x.x.x.'), rl(ch, '0.3.1.3.2.3.1.3.', 'tick', 24)],
      ['@lead2 '+Z(4), '@lead2 e4 - g4 - b4 - - - a4 - g4 - e4 - - - e4 - g4 - b4 - e5 - d5 - b4 - a4 - - - g4 - e4 - c4 - - - e4 - g4 - c5 - - - b4 - - - d#4 - f#4 - b4 - - - - - . .', '@lead b4 - - - e5 - - - d5 - b4 - a4 - g4 - b4 - - - g4 - - - e4 - - - - - - - c5 - - - b4 - a4 - g4 - - - e4 - g4 - f#4 - - - a4 - - - b4 - d#5 - f#5 - - -'],
      [b]*3, [d(*['k..tx.k.s..tx.t.']*4), d(*['k..tx.kks..tx.th']*4), d(*['k.hxk.hxs.hxk.xt']*4)])
    # WARD: clean and too quiet, F lydian
    ch = [('f3', M), ('g3', M), ('e3', m), ('a3', m)]
    S('WARD', 8, [rl(ch, '0..1..2..1..3...', 'tick', 24), rl(ch, '0..1..2..1..3.2.', 'pluck', 12)],
      ['@soft a4 - - - - - c5 - e5 - - - - - - - d5 - - - - - b4 - g4 - - - - - - - b4 - - - - - g4 - e4 - - - g4 - - - a4 - - - - - - - - - - - . . . .', '@soft c5 - - - e5 - - - a5 - - - g5 - - - b4 - - - d5 - - - g5 - - - - - - - g5 - - - e5 - - - b4 - - - d5 - - - c5 - - - b4 - - - a4 - - - - - - -'],
      [bl(['f1', 'g1', 'e1', 'a1'], 'r-----......r---', 'sub'), bl(['f1', 'g1', 'e1', 'a1'], 'r---..r---..f---', 'bass2')],
      [d(*['h.....h...h.....']*4), d(*['k...h...x...h..h']*4)])
    # HIGH WEATHER: wide open, D
    ch = [('d3', M), ('a3', M), ('b3', m), ('g3', M)]
    S('HIGH', 6, [rl(ch, '0121232101212321', 'pluck', 12), rl(ch, '0121232101212321', 'pluck', 12), st(ch, 'x..x..x.x..x..x.')],
      ['@hero f#5 - - - - - - - d5 - - - e5 - f#5 - e5 - - - - - c#5 - a4 - - - - - - - d5 - - - - - e5 - f#5 - - - d5 - - - b4 - - - - - d5 - g4 - - - - - - -', '@hero f#5 - - - - - g5 - a5 - - - f#5 - - - e5 - - - - - c#5 - e5 - - - a5 - - - b5 - - - a5 - f#5 - d5 - - - f#5 - - - g5 - - - - - f#5 - e5 - - - d5 - - -', '@lead a5 - - f#5 - - d5 - - - f#5 - a5 - - - a5 - - e5 - - c#5 - - - e5 - a5 - - - b5 - - f#5 - - d5 - - - f#5 - b5 - - - b5 - - a5 - - g5 - - - e5 - d5 - - -'],
      [bl(['d2', 'a1', 'b1', 'g1'], 'r-....r-o-....f-', 'bass'), bl(['d2', 'a1', 'b1', 'g1'], 'r.r.o.r.r.r.o.f.', 'bass'), bl(['d2', 'a1', 'b1', 'g1'], 'r..r..o.r..r..f.', 'bass2')],
      [d(*['k.h.h.h.k.h.h.hh']*4), d(*['k.h.s.h.k.h.s.hh']*4), d(*['k..h..s.k..h..s.']*4)])
    # CAROUSEL: a waltz with a loose screw, twelve steps a bar
    w = lambda *c: ' '.join('@bass2 %s - - - @pluck %s - . . @pluck %s - . .' % (r, a, b) for r, a, b in c)
    oom = lambda rs: '@bass '+' '.join('%s - - . . . . . . . . .' % r for r in rs); pah = lambda cs: ' '.join('@a%s . . . . %s - . . %s - . .' % (q, r, r) for r, q in cs)
    c1 = [('c4', M), ('c4', M), ('g3', M), ('g3', M), ('g3', M), ('g3', M), ('c4', M), ('ab3', M)]
    S('CAROUSEL', 5, [pah(c1)]*2,
      ['@lead2 e5 - - - g5 - - - e5 - - - c5 - - - e5 - - - c5 - - - d5 - - - f5 - - - d5 - - - b4 - - - - - - - . . . . d5 - - - f5 - - - d5 - - - b4 - - - d5 - - - g5 - - - e5 - - - d#5 - - - e5 - - - ab5 - - - g5 - f#5 - g5 - - -', '@siren c6 - - - b5 - - - c6 - - - g5 - - - - - - - e5 - - - f5 - - - e5 - - - f5 - - - d5 - - - - - - - . . . . b5 - - - a#5 - - - b5 - - - f5 - - - - - - - d5 - - - e5 - - - g5 - - - c6 - - - ab5 - - - eb5 - - - c5 - - -'],
      [oom(['c2', 'g1', 'g1', 'd2', 'g1', 'b1', 'c2', 'ab1'])]*2, [d(*['k...h...h...']*8), d(*['k...s...s.h.']*8)])
    # STACKS: dust, A dorian
    ch = [('a3', m), ('a3', m), ('d4', M), ('e3', m)]
    S('STACKS', 7, [st(ch, 'x.....x...x.....'), rl(ch, '0.2.1.3.0.2.1.2.', 'pluck', 12)],
      ['@lead a4 - - - c5 - b4 - a4 - - - e4 - - - g4 - a4 - - - - - - - - - . . . . d5 - - - c5 - b4 - a4 - - - f#4 - - - g4 - - - b4 - - - e4 - - - - - . .', '@lead e5 - - - d5 - c5 - b4 - - - a4 - - - c5 - b4 - a4 - - - e4 - - - g4 - - - f#4 - - - a4 - - - d5 - - - f#5 - - - e5 - - - d5 - b4 - g4 - - - e4 - - -'],
      [bl(['a1', 'a1', 'd2', 'e1'], 'r...r.o...r.s...', 'bass2')]*2, [d(*['k..h..k.x..h..h.']*4), d(*['k..h.hk.x..h.hhx']*4)])
    # COURT: a very correct dance, D minor
    ch = [('d3', m), ('a3', M), ('bb3', M), ('a3', M)]; c2 = [('f3', M), ('c4', M), ('g3', m), ('a3', M)]
    S('COURT', 6, [rl(ch, '0.2.1.2.0.2.1.2.', 'pluck', 12), rl(c2, '0.2.1.2.0.2.1.2.', 'pluck', 12)],
      ['@lead2 d5 - - - a4 - d5 - e5 - f5 - e5 - d5 - c#5 - - - a4 - c#5 - e5 - g5 - f5 - e5 - f5 - - - d5 - f5 - bb5 - a5 - g5 - f5 - e5 - d5 - c#5 - d5 - e5 - - - a4 - - -', '@lead2 a5 - - - f5 - a5 - c6 - bb5 - a5 - g5 - g5 - - - e5 - g5 - c5 - - - e5 - - - bb5 - - - g5 - bb5 - d5 - g5 - bb5 - a5 - g5 - f5 - e5 - d5 - c#5 - e5 - a5 - - -'],
      [bl(['d2', 'a1', 'bb1', 'a1'], 'r-..o-..f-..o-..', 'bass'), bl(['f1', 'c2', 'g1', 'a1'], 'r-..o-..f-..o-..', 'bass')], [d(*['k...h.h.s...h.h.']*4)]*2)
    # CROWN: cold light, C minor
    ch = [('c4', m), ('ab3', M), ('f3', m), ('g3', M)]
    S('CROWN', 7, [rl(ch, '0123210301232103', 'tick', 12), rl(ch, '0321032103210321', 'pluck', 12)],
      ['@siren g4 - - - - - - - - - - - ab4 - - - g4 - - - - - eb4 - c4 - - - - - - - f4 - - - - - - - ab4 - - - - - - - g4 - - - - - - - b4 - - - - - - -', '@siren c5 - - - - - d5 - eb5 - - - g5 - - - f5 - - - eb5 - - - c5 - - - ab4 - - - c5 - - - f5 - - - ab5 - - - g5 - f5 - g5 - - - - - f5 - d5 - - - b4 - - -'],
      [bl(['c2', 'ab1', 'f1', 'g1'], 'r---------r---o-', 'growl')]*2, [d(*['k.......t.......']*4), d(*['k...h.k.t...h.h.']*4)])
    # TOWN: soup on the stove, F
    ch = [('f3', M), ('d3', m), ('bb3', M), ('c4', M)]
    S('TOWN', 8, [pd(ch), rl(ch, '0.2.3.2.1.2.3.2.', 'pluck', 12)],
      ['@soft c5 - - - a4 - c5 - f5 - - - e5 - d5 - d5 - - - a4 - - - f4 - - - - - - - bb4 - - - d5 - f5 - g5 - - - f5 - d5 - e5 - - - c5 - - - g4 - - - - - . .', '@soft a5 - - - g5 - f5 - c5 - - - f5 - - - f5 - - - e5 - d5 - a4 - - - - - - - d5 - - - f5 - - - bb5 - - - a5 - g5 - g5 - - - e5 - - - c5 - - - - - - -'],
      [bl(['f1', 'd2', 'bb1', 'c2'], 'r-----o---f-----', 'sub')]*2, [d(*['k...h...x...h...']*4)]*2)
    # DEEP: under everything (dungeon 1), G minor
    ch = [('g3', m), ('eb3', M), ('g3', m), ('d3', M)]; g = '@bass g1 . . g1 . . bb1 . c2 . . d2 . . f1 . eb1 . . eb1 . . g1 . bb1 . . c2 . . bb1 . g1 . . g1 . . bb1 . c2 . . d2 . . f2 . d1 . . d1 . . f#1 . a1 . . c2 . . d2 .'
    S('DEEP', 7, [st(ch, '....x.....x.....'), st(ch, '....x..x..x...x.'), rl(ch, '0..2..1..3..2..1', 'tick', 24)],
      ['@echo '+Z(4), '@lead2 d4 - - - g4 - - - f4 - d4 - - - - - eb4 - - - g4 - - - bb4 - - - - - - - a4 - - - g4 - f4 - d4 - - - f4 - - - f#4 - - - a4 - - - d4 - - - - - - -', '@siren bb4 - - - - - - - a4 - - - g4 - - - g4 - - - - - - - eb4 - - - - - - - d5 - - - - - - - c5 - - - bb4 - - - a4 - - - - - - - f#4 - - - - - - -'],
      [g]*3, [d(*['k.....h.t...h...']*4), d(*['k..h..h.t..h..h.']*4), d(*['k..h..k.t..h.kh.']*4)])
    # DEEPER (dungeon 2), B minor, five uneasy notes
    ch = [('b3', m), ('g3', M), ('e3', m), ('f#3', M)]
    S('DEEPER', 6, [rl(ch, '0.1.2.0.1.2.0.1.', 'tick', 24), rl(ch, '0.1.2.0.1.2.0.1.', 'pluck', 12), st(ch, 'x.....x.....x...')],
      ['@siren '+Z(4), '@lead2 b4 - c#5 - d5 - - - f#5 - - - - - e5 - d5 - - - b4 - - - g4 - - - - - - - e4 - g4 - b4 - - - e5 - - - d5 - b4 - a#4 - - - c#5 - - - f#4 - - - - - - -', '@lead f#5 - - - - - e5 - d5 - c#5 - b4 - - - b4 - d5 - g5 - - - f#5 - - - d5 - - - g5 - - - - - f#5 - e5 - d5 - b4 - - - c#5 - - - e5 - - - a#4 - - - c#5 - - -'],
      [bl(['b1', 'g1', 'e1', 'f#1'], 'r..r....r..r..o.', 'bass'), bl(['b1', 'g1', 'e1', 'f#1'], 'r..r..o.r..r..f.', 'bass'), bl(['b1', 'g1', 'e1', 'f#1'], 'r-------r---o---', 'growl')],
      [d(*['k.......h.......']*4), d(*['k..h..s.k..h..s.']*4), d(*['k...t...k...t.t.']*4)])
    # CONDUIT: run, C
    ch = [('c4', M), ('a3', m), ('f3', M), ('g3', M)]; c2 = [('a3', m), ('e3', m), ('f3', M), ('g3', M)]
    S('CONDUIT', 5, [st(ch, '..x...x...x...xx'), st(ch, '..x...x...x...xx'), rl(c2, '0210321002103210', 'pluck', 12)],
      ['@lead g4 - c5 - e5 - g5 - - - e5 - c5 - d5 - e5 - c5 - a4 - e4 - - - a4 - c5 - e5 - f5 - e5 - c5 - a4 - - - c5 - f5 - a5 - g5 - - - f5 - d5 - b4 - - - g4 - - -', '@lead g5 - g5 . g5 - e5 - - - c5 - e5 - g5 - a5 - a5 . a5 - e5 - - - c5 - e5 - a5 - a5 - g5 - f5 - e5 - f5 - - - c5 - - - d5 - e5 - f5 - g5 - b5 - - - g5 - - -', '@hero e5 - - - - - c5 - a4 - - - c5 - e5 - g5 - - - - - e5 - b4 - - - - - - - a5 - - - - - g5 - f5 - - - c5 - - - d5 - - - g5 - - - b5 - a5 - g5 - - -'],
      [bl(['c2', 'a1', 'f1', 'g1'], 'r.r.o.r.r.r.o.f.', 'bass')]*2+[bl(['a1', 'e1', 'f1', 'g1'], 'r.rro.r.r.rro.o.', 'bass')],
      [d(*['k.h.s.h.k.h.s.h.']*4), d(*['k.h.s.hkk.h.s.hh']*4), d(*['k.hhs.hkk.hhs.ss']*4)])
    # PIPES: a sneakier run, F minor
    ch = [('f3', m), ('f3', m), ('db4', M), ('c4', M)]
    S('PIPES', 5, [st(ch, 'x..x....x..x..x.'), rl(ch, '0.2.3.2.0.2.3.2.', 'pluck', 12)],
      ['@lead2 f4 . f4 . ab4 - c5 - . . c5 . bb4 . ab4 . f4 - - - . . c4 - eb4 - f4 - . . . . db5 . db5 . c5 - ab4 - . . f4 . ab4 . db5 . c5 - - - e4 - g4 - c5 - - - . . . .', '@lead c5 - - ab4 - - f4 - - - ab4 - c5 - f5 - eb5 - - c5 - - ab4 - - - f4 - ab4 - - - ab5 - - f5 - - db5 - - - f5 - ab5 - - - g5 - - e5 - - c5 - - - g4 - c5 - - -'],
      [bl(['f1', 'f1', 'db2', 'c2'], 'r..r..o.r..r.fo.', 'bass')]*2, [d(*['k..hs..hk..hs.hh']*4), d(*['k.hhs.hkk.hhs.xx']*4)])
    # BOSS: may I help you, D minor
    ch = [('d3', m), ('d3', m), ('bb3', M), ('a3', M)]; r = '@bass d1 d1 d2 d1 f1 d1 d2 d1 g1 d1 d2 d1 f1 e1 d1 c#1'
    S('BOSS', 5, [st(ch, 'x..x..x.x..x..x.'), st(ch, 'x..x..x.x..x.xx.'), rl([('g3', m), ('d3', m), ('bb3', M), ('a3', M)], '0123012301230123', 'pluck', 12)],
      ['@siren d5 - - - - - - - c#5 - - - d5 - - - a4 - - - - - - - - - - - f4 - - - bb4 - - - - - - - a4 - - - g4 - - - a4 - - - - - - - c#5 - - - e5 - - -', '@lead d5 - a4 - d5 - f5 - - - e5 - d5 - c#5 - d5 - a4 - - - f4 - a4 - - - d5 - - - f5 - d5 - bb4 - d5 - f5 - - - g5 - f5 - e5 - c#5 - a4 - c#5 - e5 - - - g5 - - -', '@hero bb5 - - - a5 - g5 - d5 - - - g5 - bb5 - a5 - - - f5 - - - d5 - - - f5 - a5 - f5 - - - g5 - f5 - d5 - - - bb4 - - - c#5 - e5 - g5 - e5 - a5 - - - - - - -'],
      [' '.join([r, r, bl(['bb1', 'a1'], 'rrorrrorrrorrofs', 'bass')])]*2+[bl(['g1', 'd2', 'bb1', 'a1'], 'rrorrrorrrorrofs', 'bass')],
      [d(*['k.hks.hkk.hks.hk']*4), d(*['k.hks.hkk.hks.hh']*3, 'k.s.k.s.ssssttss'), d(*['kkhks.hkk.hks.hk']*4)])
    # FINAL: the long argument, C minor to E flat
    ch = [('c4', m), ('ab3', M), ('eb4', M), ('bb3', M)]; fb = bl(['c2', 'ab1', 'eb2', 'bb1'], 'rrorrorrorrorofs', 'bass')
    S('FINAL', 5, [rl(ch, '0123123023013012', 'pluck', 12), st(ch, 'x..x..x..x..x.x.'), rl(ch, '3210321032103210', 'pluck', 12)],
      ['@siren c5 - - - - - - - eb5 - - - g5 - - - ab5 - - - - - - - eb5 - - - c5 - - - bb4 - - - eb5 - - - g5 - - - - - - - f5 - - - - - - - d5 - - - bb4 - - -', '@hero g5 - - - eb5 - c5 - - - - - d5 - eb5 - c5 - - - ab4 - - - c5 - - - eb5 - - - g5 - - - f5 - eb5 - bb4 - - - eb5 - - - d5 - - - f5 - - - bb5 - - - ab5 - f5 -', '@hero c6 - - - - - bb5 - g5 - - - eb5 - - - ab5 - - - - - g5 - eb5 - - - c5 - - - g5 - - - - - f5 - eb5 - - - g5 - - - bb5 - - - - - - - f5 - - - d5 - - -'],
      [fb, fb, bl(['c2', 'ab1', 'eb2', 'bb1'], 'r.r.o.r.r.r.o.f.', 'growl')], [d(*['k.hks.hkk.hks.hk']*4), d(*['kkhks.hkk.hks.hh']*4), d(*['k.h.s.h.k.h.s.h.']*3, 'k.h.s.s.ssssttcc')])
    # KITE: the mail run, E, all the way up
    ch = [('e3', M), ('b3', M), ('c#4', m), ('a3', M)]; c2 = [('a3', M), ('b3', M), ('g#3', m), ('c#4', m)]
    S('KITE', 5, [rl(ch, '0121232101212321', 'pluck', 12), st(ch, 'x..x..x.x..x..x.'), rl(c2, '0212321202123212', 'pluck', 12)],
      ['@hero b4 - - - e5 - - - g#5 - - - f#5 - e5 - f#5 - - - - - d#5 - b4 - - - - - - - g#5 - - - e5 - - - c#5 - - - e5 - g#5 - f#5 - e5 - c#5 - e5 - - - - - - - - -', '@hero b5 - - - g#5 - e5 - g#5 - b5 - c#6 - b5 - a5 - g#5 - f#5 - - - d#5 - f#5 - - - - - g#5 - - - e5 - c#5 - e5 - g#5 - b5 - a5 - a5 - g#5 - e5 - c#5 - e5 - - - - - - -', '@lead c#5 - e5 - a5 - - - g#5 - a5 - b5 - - - a5 - - - f#5 - - - d#5 - f#5 - b5 - - - b5 - g#5 - d#5 - - - g#5 - b5 - d#6 - - - c#6 - b5 - g#5 - e5 - c#5 - e5 - g#5 - - -'],
      [bl(['e1', 'b1', 'c#2', 'a1'], 'r.r.o.r.r.r.o.f.', 'bass'), bl(['e1', 'b1', 'c#2', 'a1'], 'r.rro.r.r.rro.f.', 'bass'), bl(['a1', 'b1', 'g#1', 'c#2'], 'r..r..o.r..r..f.', 'bass2')],
      [d(*['k.h.s.h.k.k.s.hh']*4), d(*['k.hhs.hkk.hhs.sh']*4), d(*['k..h..s.k..h..s.']*4)])
    # NIGHT: the lift goes down, E minor, with a grin
    ch = [('e3', m), ('e3', m), ('c4', M), ('b3', M)]; c2 = [('a3', m), ('e3', m), ('c4', M), ('b3', M)]
    S('NIGHT', 5, [st(ch, '..x..x..x..x..x.'), st(ch, 'x..x..x...x.x.x.'), rl(c2, '0212021202120212', 'pluck', 12)],
      ['@lead2 b4 - - e5 - - b4 - g4 - - - a4 - bb4 - b4 - - - - - - - . . . . e4 - g4 - c5 - - e5 - - c5 - g4 - - - a4 - g4 - f#4 - - - - - b4 - d#5 - - - f#5 - - -', '@lead e5 . e5 . g5 - e5 - b4 . b4 . d5 - b4 - e5 . e5 . g5 - a5 - bb5 - b5 - - - . . c6 - b5 - g5 - e5 - g5 - e5 - c5 - e5 - d#5 - - - f#5 - - - b5 - a5 - f#5 - d#5 -', '@hero a4 - - - c5 - - - e5 - - - g5 - - - f#5 - e5 - - - - - b4 - - - - - - - c5 - - - e5 - - - g5 - - - b5 - - - a5 - g5 - f#5 - e5 - d#5 - - - f#5 - - -'],
      [bl(['e1', 'e1', 'c2', 'b1'], 'r.rr.r.of.r.r.o.', 'bass'), bl(['e1', 'e1', 'c2', 'b1'], 'r.rrorr.r.rrorof', 'bass'), bl(['a1', 'e1', 'c2', 'b1'], 'r..r..o.r..r..f.', 'growl')],
      [d(*['k.h.s.hkk.h.s.h.']*4), d(*['k.hhs.hkk.hhs.sh']*4), d(*['k..hs..hk.khs..h']*4)])
    # MOTH: the small lamp, A minor
    ch = [('a3', m), ('e3', m), ('f3', M), ('c4', M)]
    S('MOTH', 10, [rl(ch, '0...1...2...1...', 'pluck', 12)]*2, ['@soft '+Z(4), '@soft e5 - - - - - d5 - c5 - - - - - - - b4 - - - - - c5 - g4 - - - - - - - a4 - - - - - b4 - c5 - - - f5 - - - e5 - - - - - - - - - - - . . . .'],
      [bl(['a1', 'e1', 'f1', 'c2'], 'r---------------', 'sub')]*2, [d(*['................']*4)]*2)
    # END: morning, G
    ch = [('g3', M), ('b3', m), ('c4', M), ('d4', M)]
    S('END', 8, [rl(ch, '0121232101212321', 'pluck', 12)]*2, ['@soft d5 - - - b4 - - - g4 - - - a4 - b4 - d5 - - - - - b4 - f#4 - - - - - - - e5 - - - - - d5 - c5 - - - e5 - - - d5 - - - - - - - a4 - - - - - - -', '@hero g5 - - - - - f#5 - g5 - - - b5 - - - a5 - - - f#5 - - - d5 - - - - - - - e5 - - - g5 - - - c6 - - - b5 - a5 - a5 - - - - - - - f#5 - - - d5 - - -'],
      [bl(['g1', 'b1', 'c2', 'd2'], 'r-----r-o---f---', 'sub'), bl(['g1', 'b1', 'c2', 'd2'], 'r.r.o.r.r.r.o.f.', 'bass2')], [d(*['k...h...s...h...']*4), d(*['k.h.s.h.k.hks.h.']*4)])
    # OVER (once)
    S('OVER', 9, ['@pmaj c4 - - - - - - - @pmin a3 - - - - - - - @pmin f3 - - - - - - - @pmaj c4 - - - - - - -'], ['@soft g4 - - - e4 - - - c4 - - - e4 - - - ab4 - - - f4 - - - g4 - - - - - - -'], ['@sub c2 - - - - - - - a1 - - - - - - - f1 - - - - - - - c1 - - - - - - -'], [d('h.......h.......', 'h.......h.......')], loop=False)
    # JOY: eight seconds in which nothing can touch Wren. C, as fast as it will go
    ch = [('c4', M), ('f3', M), ('d4', m), ('g3', M)]
    S('JOY', 3, [rl(ch, '0123321001233210', 'pluck', 12)], ['@hero c5 - e5 - g5 - c6 - b5 - g5 - e5 - g5 - a5 - f5 - c5 - f5 - a5 - c6 - a5 - f5 - d5 - f5 - a5 - d6 - c6 - a5 - f5 - a5 - b5 - g5 - d5 - g5 - b5 - d6 - b5 - g5 -'],
      [bl(['c2', 'f1', 'd2', 'g1'], 'r.o.r.o.r.o.r.o.', 'bass')], [d(*['k.h.s.h.k.h.s.hh']*4)])
    # CHALK: what children would sing while drawing. F, skipping
    ch = [('f3', M), ('c4', M), ('d3', m), ('bb3', M)]; c2 = [('bb3', M), ('c4', M), ('a3', m), ('d3', m)]
    S('CHALK', 5, [st(ch, '..x...x...x...x.'), st(ch, '..x...x...x..xx.'), rl(c2, '0121012101210121', 'pluck', 12)],
      ['@lead2 f4 . a4 . c5 . a4 . f5 - - . c5 - - . e5 . c5 . g4 . c5 . e5 - - - . . . . d5 . f5 . a4 . d5 . f5 - e5 - d5 - c5 - bb4 . d5 . f5 . d5 . g5 - f5 - d5 - . .', '@lead2 a5 . f5 . c5 . f5 . a5 - - . f5 - - . g5 . e5 . c5 . e5 . g5 - - - . . . . f5 . d5 . a4 . d5 . f5 - g5 - a5 - f5 - d5 . f5 . bb5 . a5 . g5 - f5 - e5 - d5 -', '@soft d5 - - - f5 - - - bb5 - - - a5 - g5 - e5 - - - g5 - - - c5 - - - - - - - c5 - - - e5 - - - a5 - - - g5 - e5 - f5 - - - a4 - - - d5 - - - - - . .'],
      [bl(['f1', 'c2', 'd2', 'bb1'], 'r...f...r...f.o.', 'bass')]*2+[bl(['bb1', 'c2', 'a1', 'd2'], 'r...f...r...f...', 'bass2')],
      [d(*['k...x...k...x.x.']*4), d(*['k.h.x.h.k.h.x.hh']*4), d(*['k...x...k.k.x...']*4)])
SFX = []
def X(name, pri, p1=None, p4=None): SFX.append(name); L.fx(pri, p1, p4)
def sfxs():
    X('NAIL', 2, [(3, 0, 0x40, 0x81, 900), (3, 0, 0x40, 0x41, 600)], [(2, 0x91, 0x31)]); X('SCAT', 3, None, [(2, 0xF1, 0x32), (3, 0xD2, 0x43), (8, 0x82, 0x54)]); X('STITCH', 2, [(2, 0, 0x00, 0x71, 1300)], [(2, 0x71, 0x20)])
    X('LANCE', 3, [(10, 0x1B, 0x40, 0xB2, 1900)], [(3, 0xA1, 0x10)]); X('LOB', 3, [(6, 0x1C, 0x80, 0xA2, 260)], [(4, 0x91, 0x53)]); X('ARC', 2, [(2, 0, 0, 0x91, 1700), (2, 0, 0, 0x71, 2200), (3, 0, 0, 0x61, 1500)], None)
    X('DIE', 9, [(14, 0x2D, 0x80, 0xC3, 500), (14, 0x2D, 0x80, 0xA3, 330), (20, 0x3D, 0x80, 0x84, 200)], None); X('HURT', 7, [(8, 0x1A, 0x40, 0xD2, 420)], [(6, 0xA1, 0x55)]); X('UNLOCK', 5, [(4, 0, 0x80, 0x91, 700), (4, 0, 0x80, 0x91, 940), (8, 0, 0x80, 0xA2, 1400)], [(3, 0xA1, 0x22), (4, 0, 0), (4, 0xA1, 0x32)])
    X('JUMP', 1, [(8, 0x15, 0x80, 0x72, 330)], None); X('DRY', 2, [(3, 0, 0, 0x51, 180)], None); X('STEAM', 5, None, [(24, 0xA4, 0x11)])
    X('BOOM', 6, None, [(3, 0xF1, 0x44), (6, 0xE2, 0x55), (18, 0xB4, 0x66)]); X('FIRE', 3, None, [(12, 0x93, 0x42)]); X('STAMP', 3, [(3, 0, 0x80, 0xB1, 160)], [(3, 0xD1, 0x43)]); X('ICE', 3, [(2, 0, 0, 0x81, 2600), (2, 0, 0, 0x81, 3200), (4, 0, 0, 0x71, 2900)], [(4, 0x51, 0x02)])
    X('REFUSE', 7, [(2, 0, 0x80, 0xF1, 392), (3, 0, 0x80, 0xE1, 784), (10, 0, 0x40, 0xD2, 1568)], [(3, 0xD1, 0x20), (6, 0x91, 0x10)]); X('NOBIG', 9, [(4, 0, 0x80, 0xF1, 196), (4, 0, 0x80, 0xF1, 392), (6, 0x1B, 0x80, 0xF2, 1568), (30, 0x2C, 0x40, 0xE5, 1175)], [(4, 0xF1, 0x32), (8, 0xF2, 0x44), (40, 0xD6, 0x55)])
    X('BREAK', 3, None, [(2, 0xB1, 0x41), (6, 0x81, 0x33)]); X('HOOK', 2, [(7, 0x14, 0x40, 0x81, 700)], [(3, 0x51, 0x11)]); X('PUSH', 2, None, [(12, 0x73, 0x65)]); X('ECHO', 4, [(4, 0, 0x80, 0x82, 660), (4, 0, 0x80, 0x62, 990), (4, 0, 0x80, 0x42, 660), (6, 0, 0x80, 0x32, 990)], None)
    X('DASH', 4, None, [(4, 0x79, 0x22), (8, 0xB2, 0x21)]); X('CLANK', 3, [(6, 0, 0, 0xA1, 1100)], [(3, 0xA1, 0x19)]); X('TINK', 3, [(5, 0, 0, 0x91, 2300)], None); X('READY', 3, [(3, 0, 0x80, 0x71, 900), (5, 0, 0x80, 0x71, 1200)], None)
    X('STOMP', 5, [(6, 0x1B, 0x80, 0xD1, 700)], [(4, 0xC1, 0x53)]); X('SPLASH', 3, None, [(4, 0xA9, 0x32), (12, 0x93, 0x40)]); X('FALL', 4, [(20, 0x2C, 0x80, 0x93, 800)], None); X('SPRING', 4, [(12, 0x13, 0x40, 0xA2, 300)], None)
    X('DOOR', 4, None, [(6, 0xB2, 0x64), (10, 0x92, 0x55)]); X('SOLVED', 6, [(5, 0, 0x80, 0xA2, 784), (5, 0, 0x80, 0xA2, 740), (5, 0, 0x80, 0xA2, 622), (5, 0, 0x80, 0xA2, 440), (5, 0, 0x80, 0xA2, 415), (5, 0, 0x80, 0xA2, 659), (12, 0, 0x80, 0xB3, 1046)], None); X('STEP', 2, None, [(4, 0x61, 0x44), (4, 0, 0), (4, 0x61, 0x45)])
    X('COIN', 3, [(3, 0, 0x80, 0x91, 1318), (10, 0, 0x80, 0xA2, 1760)], None); X('ITEM', 5, [(3, 0, 0x80, 0x91, 880), (3, 0, 0x80, 0x91, 1108), (8, 0, 0x80, 0xA2, 1318)], None); X('HEAL', 4, [(3, 0, 0x80, 0x81, 660), (3, 0, 0x80, 0x81, 880), (6, 0, 0x80, 0x82, 1100)], None); X('SPARK', 6, [(3, 0, 0x40, 0x91, 1568), (3, 0, 0x40, 0x91, 2093), (3, 0, 0x40, 0x91, 2637), (14, 0, 0x40, 0xA3, 3136)], None)
    X('SWITCH', 4, [(3, 0, 0x80, 0xA1, 500), (5, 0, 0x80, 0xA1, 800)], [(2, 0xA1, 0x33)]); X('CHEST', 4, [(10, 0x15, 0x40, 0x92, 260)], [(6, 0x71, 0x54)]); X('KILL', 4, [(5, 0x1B, 0x40, 0xA1, 900)], [(3, 0xD1, 0x43), (10, 0xA2, 0x54)]); X('HIT', 2, None, [(2, 0xA1, 0x33), (3, 0x71, 0x44)])
    X('CRACK', 5, [(4, 0, 0, 0xB1, 1500), (6, 0, 0, 0x91, 900)], [(3, 0xE1, 0x22), (6, 0xA1, 0x33)]); X('ESHOT', 1, [(4, 0x1B, 0x00, 0x61, 700)], None); X('BUZZ', 2, [(12, 0x14, 0x00, 0x62, 220)], None); X('CHARGE', 3, [(30, 0x35, 0x00, 0x7A, 160)], None)
    X('MOVE', 1, [(2, 0, 0x80, 0x51, 1000)], None); X('OK', 5, [(3, 0, 0x80, 0x81, 800), (6, 0, 0x80, 0x91, 1200)], None); X('NO', 5, [(4, 0, 0x80, 0x81, 500), (6, 0, 0x80, 0x81, 330)], None)
    for i, f in enumerate((700, 520, 880, 300)): X('TALK%d' % i, 1, [(2, 0, 0x80 if i != 3 else 0, 0x51, f)], None)
    X('GET', 8, [(6, 0, 0x80, 0xB2, 587), (6, 0, 0x80, 0xB2, 740), (6, 0, 0x80, 0xB2, 880), (6, 0, 0x80, 0xB2, 1175), (4, 0, 0, 0, 100), (30, 0, 0x80, 0xC5, 1480)], None)
    # version 3: a ladder of notes for stomps and kicks in a row, another for coins, and the toys
    for i, f in enumerate((523, 587, 659, 698, 784, 880, 988, 1046)): X('N%d' % i, 6, [(3, 0, 0x80, 0xE1, f), (8, 0, 0x80, 0xB2, f)], [(3, 0xC1, 0x53)])
    for i, f in enumerate((988, 1046, 1175, 1318, 1397, 1568, 1760, 1976)): X('C%d' % i, 4, [(2, 0, 0x80, 0x91, f), (9, 0, 0x80, 0xA2, f*4/3)], None)
    X('ONEUP', 8, [(5, 0, 0x80, 0xB2, 659), (5, 0, 0x80, 0xB2, 784), (5, 0, 0x80, 0xB2, 1318), (5, 0, 0x80, 0xB2, 1046), (5, 0, 0x80, 0xB2, 1175), (16, 0, 0x80, 0xC3, 1568)], None)
    X('FROG', 6, [(3, 0, 0x40, 0xC1, 180), (3, 0, 0x40, 0x81, 260), (3, 0, 0x40, 0xD1, 180), (8, 0x15, 0x40, 0xD2, 240)], None); X('SNORE', 1, [(14, 0x15, 0x00, 0x39, 90), (14, 0x1C, 0x00, 0x52, 150)], None)
    X('KICK', 6, [(2, 0, 0x80, 0xF1, 330), (7, 0x1A, 0x80, 0xE1, 990)], [(2, 0xF1, 0x32), (6, 0xA1, 0x53)]); X('BUMP', 4, [(5, 0x1C, 0x40, 0xC1, 260)], [(3, 0xB1, 0x43)])
    X('CLEAR', 9, [(5, 0, 0x80, 0xB2, 784), (5, 0, 0x80, 0xB2, 988), (5, 0, 0x80, 0xB2, 1175), (9, 0, 0x80, 0xB2, 1568), (5, 0, 0x80, 0xB2, 1318), (9, 0, 0x80, 0xB2, 1568), (5, 0, 0x80, 0xB2, 1760), (40, 0, 0x80, 0xC5, 1976)], None)
    X('TOCK', 5, [(2, 0, 0x40, 0xA1, 1200)], [(1, 0x91, 0x20)]); X('TADA', 8, [(4, 0, 0x80, 0xB1, 784), (4, 0, 0x80, 0xB1, 784), (4, 0, 0x80, 0xB1, 784), (26, 0, 0x80, 0xC4, 1046)], None)
    X('ODD', 7, [(3, 0x16, 0x80, 0xA1, 900), (3, 0x16, 0x80, 0xA1, 1200), (4, 0, 0, 0, 100), (3, 0x16, 0x80, 0xA1, 1100), (10, 0x15, 0x80, 0xA2, 1500)], None); X('MEOW', 6, [(6, 0x24, 0x80, 0x9B, 620), (14, 0x2C, 0x80, 0xB2, 1050)], None)
    X('REEL', 2, [(2, 0, 0x00, 0x61, 1500)], [(1, 0x51, 0x11)]); X('BITE', 7, [(3, 0, 0x80, 0xC1, 1318), (3, 0, 0x80, 0xC1, 1318), (8, 0, 0x80, 0xC2, 1760)], [(4, 0xA1, 0x32)]); X('CLUCK', 5, [(3, 0x13, 0x80, 0xA1, 700), (3, 0, 0, 0, 100), (5, 0x12, 0x80, 0xB1, 900)], None)
    X('GIGGLE', 3, [(2, 0x15, 0x80, 0x81, 1100), (2, 0, 0, 0, 100), (2, 0x15, 0x80, 0x81, 1300), (2, 0, 0, 0, 100), (2, 0x15, 0x80, 0x81, 1150), (2, 0, 0, 0, 100), (4, 0x15, 0x80, 0x71, 1400)], None); X('HUM', 1, [(8, 0, 0x40, 0x59, 330), (6, 0, 0x40, 0x61, 392), (14, 0, 0x40, 0x62, 330)], None); X('POP', 6, [(3, 0x15, 0x80, 0xC1, 900)], [(1, 0xF1, 0x20), (3, 0xA1, 0x41)])
def put(f, s):      # an untouched file keeps its date, so nothing is compiled for nothing
    if not os.path.exists(f) or open(f).read() != s: open(f, 'w').write(s)
def write():
    build(); sfxs(); os.makedirs(OUT, exist_ok=True)
    def arr(n, b, t='uint8_t'): return 'const %s %s[] = {%s};\n' % (t, n, ','.join(str(int(v)) for v in b))
    inst = b''.join(bytes(v & 255 for v in x[1]) for x in L.I.values()); dr = b''.join(bytes(v) for v in L.DR.values()); arp = b''.join(bytes(a)+b'\0' for a in L.ARPS)
    c = '#pragma bank 11\n#include <stdint.h>\n'+arr('mus_waves', L.WAVES)+arr('mus_arps', arp)+arr('mus_inst', inst)+arr('mus_drums', dr)+arr('mus_freq', L.FREQ, 'uint16_t')+arr('mus_songs', sum(L.SONGS, []))+arr('sfx_data', L.FXD)+arr('sfx_tab', sum(L.FXT, []))
    put(OUT+'/music.c', c)
    put(OUT+'/music2.c', '#pragma bank 66\n#include <stdint.h>\n'+arr('mus_data', L.DATA))
    h = '#include <stdint.h>\n'+''.join('extern const uint8_t %s[];\n' % n for n in ('mus_waves', 'mus_arps', 'mus_inst', 'mus_drums', 'mus_data', 'mus_songs', 'sfx_data', 'sfx_tab'))+'extern const uint16_t mus_freq[];\n'; put(OUT+'/music.h', h)
    put(OUT+'/names_snd.h', ''.join('#define MUS_%s %d\n' % (n, i+1) for i, n in enumerate(MUS))+''.join('#define SFX_%s %d\n' % (n, i+1) for i, n in enumerate(SFX)))
    print('music', len(L.DATA), 'bytes,', len(MUS), 'songs,', len(SFX), 'effects')
MID = lambda n: MUS.index(n)+1
if __name__ == '__main__': write()
