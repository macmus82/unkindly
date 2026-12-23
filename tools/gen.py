#!/usr/bin/env python3
"""Makes everything in build/gen: pictures, maps, tables, text. Run by build.sh."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import fonts, hero, hats, pets, things, foes, npcs, faces, ents, scr, bosses, pics, gen_music, world
from px import rgb, enc, carr
from tiles import skydata
from pack import Pack, OUT
from look import OB
import story, places, back, sky, way, files    # the words, then the world
from build import MAPS, NOFLAG
from squeeze import squeeze
from ents import *
gen_music.write(); P = Pack(); H = []; tab = []; T0 = time.time()
def D(n, v): H.append('#define %s %s' % (n, v))
# ---- pictures that are always there
a, b, tn, use = things.build(); k, p = P.add(a[128:]); D('R_OBJ_BANK', k); D('R_OBJ', '((const u8 *)0x%X)' % p); D('R_OBJ_N', 120); k, p = P.add(b); D('R_OBJ2_BANK', k); D('R_OBJ2', '((const u8 *)0x%X)' % p); D('R_OBJ2_N', 80)
for n, v in tn.items(): D(n, v)
a, tn3 = things.build3(); k, p = P.add(a); D('R_OBJ3_BANK', k); D('R_OBJ3', '((const u8 *)0x%X)' % p); [D(n, v) for n, v in tn3.items()]
a, tn4 = things.build4(); k, p = P.add(a); D('R_TOY_BANK', k); D('R_TOY', '((const u8 *)0x%X)' % p); [D(n, v) for n, v in tn4.items()]
a = things.pops(); k, p = P.add(a); D('R_POP_BANK', k); D('R_POP', '((const u8 *)0x%X)' % p)
o, n = fonts.hud(); k, p = P.add(o); D('R_HUD_BANK', k); D('R_HUD', '((const u8 *)0x%X)' % p); [D(a, b) for a, b in n.items()]; blank = n['T_BLANK']
k, p = P.add(bytes([blank])*576+bytes([0x87])*576); D('R_PAGE_BANK', k); D('R_PAGE', '((const u8 *)0x%X)' % p)      # an empty page of words, copied in one go
k, p = P.add(enc(fonts.grid(fonts.LETTER))); D('R_ILET_BANK', k); D('R_ILET', '((const u8 *)0x%X)' % p)      # stands in for the bolt during a mail run
o, n = fonts.fontblock(); k, p = P.add(o); D('R_FONT_BANK', k); D('R_FONT', '((const u8 *)0x%X)' % p); [D(a, b) for a, b in n.items()]
D('CMAP', ','.join(map(str, fonts.cmap(blank))))
o = fonts.vfont(); k, p = P.add(o); D('BANK_VFONT', k); D('VFONT', '((const u8 *)0x%X)' % p)
o = faces.data(); k, p = P.add(o); D('BANK_FACES', k); D('FACES', '((const u8 *)0x%X)' % p)
o = hats.data(); k, p = P.add(o); D('R_HAT_BANK', k); D('R_HAT', '((const u8 *)0x%X)' % p); D('NPC_DOT', npcs.NID['DOT']); D('NPC_TAM', npcs.NID['TAM']); D('NPC_CAT', npcs.NID['CAT']); D('HAT_PALS', ','.join(map(str, hats.PAL)))
o = places.fish.data(); k, p = P.add(o); D('R_FISH_BANK', k); D('R_FISH', '((const u8 *)0x%X)' % p)
o = pets.data(); k, p = P.add(o); D('R_PET_BANK', k); D('R_PET', '((const u8 *)0x%X)' % p); D('Q_SWAP', scr.QID['SWAP'])
o = hero.data(); k, p = P.add(o); D('R_HERO_BANK', k); D('R_HERO', '((const u8 *)0x%X)' % p); [D(a, b) for a, b in hero.NAMES.items()]
c5 = lambda c: (c[0] >> 3) | (c[1] >> 3) << 5 | (c[2] >> 3) << 10
op = [c5(c) for pal in OB for c in pal]; hp = [rgb(h) for h in ('101830', '885020', 'e8a030', 'f8e8a0')]; o = b''.join(bytes([v & 255, v >> 8]) for v in op+hp); k, p = P.add(o); D('R_OPAL_BANK', k); D('R_OPAL', '((const u8 *)0x%X)' % p); D('R_HPAL', '((const u8 *)0x%X)' % (p+64))
# ---- sprite sheets
SH = {}
allsheets = {**{n: foes.sheet(f) for n, f in foes.S.items()}, **{n: foes.sheet(f) for n, f in npcs.S.items()}, **bosses.sheets()}
for i, (n, d) in enumerate(allsheets.items()): SH[n] = (i,)+P.add(d)+(len(d)//16,)
# ---- maps
mids = {n: i for i, n in enumerate(MAPS)}; tsid = {}; tsl = []
for M in MAPS.values():
    if M.ts.name not in tsid: tsid[M.ts.name] = len(tsl); tsl.append(M.ts)
for t in tsl:
    n = squeeze(t, t.room-(16 if t.sky else 0), [M for M in MAPS.values() if M.ts is t])
    if n: print('  %s: %d tiles given back' % (t.name, n))
tsrec = []; stat = []
for t in tsl:
    tl, nt, mt, kinds, und, pal, an = t.pack(); body = tl+mt+an+kinds+und+pal; k, p = P.add(body, t.name); q = p+len(tl); tsrec.append('{%d,%d,%d,%d,%d,%d,%d,%d,%d}' % (k, p, nt, q, q+2048+len(an), q+2048+len(an)+256, q+2048+len(an)+512, q+2048, getattr(t, 'far_bank', 0) or {None: 0, 'cloud': 58, 'void': 60}[t.sky])); stat.append((t.name, len(t.tl), len(t.ml)))
maprec = []; w16 = lambda v: bytes([v & 255, v >> 8])
for M in MAPS.values():
    h, w = M.m.shape; cells = bytes(int(v) for v in M.m.ravel()); en = b''.join(bytes((e[0], e[1], e[2], e[3]))+w16(e[4])+w16(e[5])+w16(e[6]) for e in M.ents); ro = b''.join(bytes(r[:6])+w16(r[6]) for r in M.rooms)
    ex = b''.join(bytes((e[0], e[1], e[2], e[3], mids[e[4]], e[5], e[6], e[7])) for e in M.exits); pa = b''.join(w16(a[0])+bytes(int(v) for v in a[1:]) for a in M.patches); k, p = P.add(cells+en+ro+ex+pa, M.name, align=1)
    p1 = p+len(cells); p2 = p1+len(en); p3 = p2+len(ro); p4 = p3+len(ex); slots = [255]*16; i = 0; big = sorted(M.sheets, key=lambda s: -SH[s][3])
    for s in big:
        nn = -(-SH[s][3]//16)
        if i < 8 < i+nn: raise SystemExit('%s: sprite sheets do not fit' % M.name)
        slots[i] = SH[s][0]; i += nn
    assert i <= 11, (M.name, 'too many sprite sheets', M.sheets); assert len(M.ents) <= 255 and len(M.rooms) <= 64 and len(M.exits) < 60, (M.name, len(M.ents), len(M.rooms))
    maprec.append('{%d,%d,%d,%d,%s,%d,%d, %d,%d,%d,%d,%d, %d,%d,%d,%d, %d,%d,%d,%d,%d,{%s},"%s"}' % (M.mode, w & 255, h, tsid[M.ts.name], gen_music.MID(M.mus), M.dk, k, p, p1, p2, p3, p4, len(M.ents), len(M.rooms), len(M.exits), len(M.patches), M.region-1, M.dng, M.cond, M.lvl, (scr.ORDER.index(M.script)+1 if M.script else 0), ','.join(map(str, slots)), M.title))
# ---- what slides behind the side stages: a bank each
for r in range(1, 11):
    k, p = P.add(back.data(r), 'back%d' % r, bank=48+r if r < 10 else 80); assert p == 0x4000
for st, b in (('cloud', 58), ('void', 60)):      # and what lies under the last two regions: two banks each
    for i, v in enumerate(skydata(st)): k, p = P.add(v, st+str(i), bank=b+i); assert p == 0x4000
# ---- region maps for the menu: 64 tiles each, land in three greys
o = bytearray()
for r in range(1, 10):
    M = MAPS.get('r%d' % r)
    if not M: o += bytes(1024); continue
    R = places.RG[r]; a = np.array([[{'#': 1, '~': 0, ':': 3, '=': 3}.get(R.T[y][x], 2) for x in range(64)] for y in range(64)], np.int8)
    for y in range(0, 64, 8):
        for x in range(0, 64, 8): o += enc(a[y:y+8, x:x+8])
k, p = P.add(o); D('R_MAPS_BANK', k); D('R_MAPS', '((const u8 *)0x%X)' % p)
# ---- words
scrrec = ['{0,0}']
for n in scr.ORDER: c, rel = scr.compile1(n, scr.SCR[n], mids, gen_music.MUS, gen_music.SFX); k, p = P.reloc(c, rel); scrrec.append('{%d,%d}' % (k, p))
qrec = []
for q in scr.QUESTS: k, p = P.add(b''.join(scr.sb(s) for s in q), align=1); qrec.append('{%d,%d}' % (k, p))
frec = []
for q in files.FILES: k, p = P.add(b''.join(scr.sb(s.upper()) for s in q), align=1); frec.append('{%d,%d}' % (k, p))
D('N_FILES', len(frec)); prec = []
for d in pics.all(): k, p = P.add(d); prec.append('{%d,%d,1}' % (k, p))
sizes = P.write()
# ---- tables
et = []; kindno = {'foe': 0}
et.append('{0,255,0,0,0,0,0,0,0,0}')
def bits(f): return '%d' % f
for i, (n, sh, fr, pal, hp, dm, fl, w, xp, bo) in enumerate(FOES): et.append('{%d,%d,%d,%d,%d,%d,%d,%d,%d,%d}' % (3 if n in ents.SKY else 1, SH[sh][0], fr, pal, hp, dm, fl, w, xp, bo))
for i, (n, sh, pal, two) in enumerate(BOSSES): et.append('{%d,%d,0,%d,250,3,16,14,60,0}' % ((50, 100, 3)[two], SH[sh][0], pal))
for n, sh, t, pal, fl in OBJS+STAYS: et.append('{%d,%d,%s,%d,1,0,%d,%d,0,0}' % (3 if sh else 2, SH[sh][0] if sh else 255, t, pal, fl, 4 if t in things.THIN else 7))
D('A_BOSS2', 100); D('A_SKY', 3); D('FLY_NEED', '{'+','.join('{%d,%d}' % q for q in sky.NEED)+'}')
for n, v in ents.E.items(): D('E_'+n, v)
D('E_STAYS', FIRST_STAY); D('E_ITEM0', E[ITEM0]); D('E_ITEMZ', E[ITEMZ])
for i, n in enumerate(ITEMS): D('I_'+n, i)
for i, c in enumerate(CHIPS): D('CH_'+c[0], i)
D('N_CHIPS', len(CHIPS)); sm = places.START; D('START_MAP', mids[sm[0]]); D('START_X', sm[1]); D('START_Y', sm[2])
sid = lambda n: scr.ORDER.index(n)+1
for n in ('REST',): D('SCR_'+n, sid('rest'))
for n in ('KEY', 'TIN', 'CELL', 'CELL4', 'CORE', 'BIGKEY', 'TINMAX'): D('SCR_I_'+n, sid('i_'+n.lower()))
for n, f in (('CHIP0', 'i_chip0'), ('VOICE0', 'i_voice0'), ('GUN0', 'i_gun0'), ('TOOL0', 'i_tool0'), ('CONSENT0', 'i_consent0'), ('RELIC0', 'i_relic0'), ('HAT0', 'i_hat0')): D('SCR_I_'+n, sid(f))
for n in ('oddshy', 'oddask', 'oddhome', 'post', 'fishrod', 'mothtalk', 'ball1', 'ballcat', 'ball3', 'ball3c', 'ball7', 'ball7c'): D('SCR_'+n.upper(), sid(n))
D('SCR_FISH0', sid('fish0')); assert sid('fish9')-sid('fish0') == 9; D('SCR_ODD1', sid('odd0')); assert [sid('odd%d' % i)-sid('odd0') for i in range(36)] == list(range(36))
D('FL_ROD', world.flag('rod')); [D('FL_'+n.upper(), world.flag(n)) for n in ('ball', 'ball3', 'ball7')]; D('FL_MOTH', world.flag('moth')); D('FL_TRAM8', world.flag('tram8'))
for n in story.CFLAGS: D('FL_'+n.upper(), world.flag(n))
for n in story.CSCR: D('SCR_'+n.upper(), sid(n))
for n, a, b in (('star', 1, 36), ('chalk', 1, 9), ('hat', 1, 10), ('odd', 1, 36), ('ltr', 1, 40)): q = [world.flag('%s%d' % (n, i)) for i in range(a, b+1)]; assert q == list(range(q[0], q[0]+len(q))), n; D('FL_%s1' % n.upper(), q[0])
D('CREDITS', ','.join('"%s"' % s for s in story.CREDITS)+',0')
res = ['#ifndef RES_H', '#define RES_H', '#include "fmt.h"', '#include "names_snd.h"', '#define BANK_TAB 15', 'extern const map_t maps[]; extern const sheet_t sheets[], pics[]; extern const tset_t tsets[]; extern const etype_t etab[]; extern const far_t scripts[], quests[], files[]; extern const shop_t shops[][6]; extern const npc_t npcs[];']+H+['#endif']
def put(fn, s):
    f = os.path.join(OUT, fn)
    if not os.path.exists(f) or open(f).read() != s: open(f, 'w').write(s)
put('res.h', '\n'.join(res)+'\n')
IDX = {n: i for i, n in enumerate(ITEMS)}
def shop(s): return '{'+','.join('{%d,%d,%d,%d}' % (IDX[k], scr.val(k, v) if k in ('CHIP', 'GUN') else 0, p, NOFLAG if f is None else world.flag(f)) for k, v, p, f in s)+('' if len(s) == 6 else ','+','.join(['{0,0,0,0}']*(6-len(s))))+'}'
put('tables.c', '#pragma bank 15\n#include "game.h"\nconst map_t maps[] = {\n'+',\n'.join(maprec)+'};\nconst sheet_t sheets[] = {'+','.join('{%d,%d,%d}' % SH[n][1:] for n in allsheets)+'};\nconst tset_t tsets[] = {'+','.join(tsrec)+'};\nconst etype_t etab[] = {\n'+',\n'.join(et)+'};\nconst far_t scripts[] = {'+','.join(scrrec)+'};\nconst far_t quests[] = {'+','.join(qrec)+'};\nconst far_t files[] = {'+','.join(frec)+'};\nconst shop_t shops[][6] = {'+',\n'.join(shop(s) for s in story.SHOPS)+'};\nconst sheet_t pics[] = {'+','.join(prec)+'};\n')
put('bosspal.h', bosses.header()); put('night.h', places.night.header(mids, SH)); put('way.h', way.header(places.RG)); put('odd.h', places.odds.header()); put('pets.h', pets.header()); put('fish.h', places.fish.header())
put('npctab.c', '#include "game.h"\nconst npc_t npcs[] = {'+','.join('{%d,%d}' % (SH[s][0], p) for s, p in npcs.NPCS.values())+'};\n')
st = lambda n, l: 'static const char *const %s[] = {%s};\n' % (n, ','.join('"%s"' % s for s in l)); up = lambda l: [s.upper().replace('"', "'") for s in l]
from fieldmap import NAMES
trams = [places.TRAMS.get(r, (0, 0, 0)) for r in range(1, 9)]
put('text.h', st('regions', up(NAMES[i] for i in range(1, 10)))+st('gunn', up(g[0] for g in story.GUNTXT))+st('gund', up(g[1] for g in story.GUNTXT))+st('chipn', up(c[1] for c in CHIPS))+st('chipd', up(c[3] for c in CHIPS))+'static const uint8_t chipc[] = {%s};\n' % ','.join(str(c[2]) for c in CHIPS)+st('itemn', up(story.ITEMTXT[n][0] for n in ITEMS))+st('itemd', up(story.ITEMTXT[n][1] for n in ITEMS))+st('hatn', up(n for n, t in story.story_dot.HATS))+st('hatd', up(t for n, t in story.story_dot.HATS))+st('goals', up(g for _, g in story.GOALS))+'static const uint16_t goal_f[] = {%s};\n#define N_GOALS %d\n#define N_QUESTS %d\n' % (','.join(str(world.flag(f)) for f, _ in story.GOALS), len(story.GOALS), len(scr.QUESTS))+'static const uint8_t tram_m[] = {%s}, tram_x[] = {%s}, tram_y[] = {%s};\n' % tuple(','.join(str(mids.get('r%d' % (i+1), 0) if j == 0 else t[j-1]) for i, t in enumerate(trams)) for j in range(3)))
assert len(scr.QUESTS) <= 48; assert len(npcs.NPCS) < 64
assert list(MAPS)[:len(world.V1['maps'])] == world.V1['maps'] and sorted(scr.QID, key=scr.QID.get)[:len(world.V1['quests'])] == world.V1['quests'], 'a saved game would lose its way'
import json; json.dump(dict(flags=world.FL, scripts=scr.ORDER, maps=list(MAPS), quests=scr.QID, seen=places.SEEN['count']), open(OUT+'/names.json', 'w'))
print('  banks %d (%d KB)  maps %d  tilesets %d  scripts %d  flags %d/1984  quests %d  %.1fs' % (len(sizes), sum(sizes.values())//1024, len(MAPS), len(tsl), len(scr.ORDER), len(world.FL), len(scr.QUESTS), time.time()-T0))
if '-v' in sys.argv: print(stat, places.SEEN['count'])
