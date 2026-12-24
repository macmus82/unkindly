/* Things that are not enemies: people, signs, pick-ups, chests, switches, lamps, plates, bombs. */
#pragma bank 5
#include "game.h"
void look(void) BANKED;
u16 pend_scr; u8 pend_fish; u8 pend_item, pend_val; u16 pend_flag = NOFLAG;
u8 pend_tram, pend_shop;

static u8 near_front(u8 r) {      /* close enough and looked at */
  if (dist > r || p_z > 0) return 0; if (side) return 1;
  if (p_dir == 0) return dy < 2 && adx < 12; if (p_dir == 1) return dy > -2 && adx < 12; if (p_dir == 2) return dx > -2 && ady < 12; return dx < 2 && ady < 12;
}
static u8 asked(u8 r) { if (!near_front(r) || p_st != PS_WALK) return 0; p_near = cur_e+1; if (p_hold & 1) { p_hold &= 0xFE; return 1; } return 0; }
static void taken(void) { fx(FX_STAR, E.x, E.y-100); if (E.src != NONE) { flag_set(rec_flag(E.src)); sleep_dead(E.src); } E.type = 0; hud_dirty = 1; }
static void body(void) {          /* people and furniture push you out */
  if (side || dist > 12 || p_z > 100) return; if (adx < 10 && ady < 8) { if (adx > ady) { p_x += dx > 0 ? 20 : -20; if (kfl[kind_at(p_x+(dx > 0 ? 80 : -80), p_y)] & (F_SOLID | F_LOW)) p_x -= dx > 0 ? 20 : -20; } else { p_y += dy > 0 ? 20 : -20; if (kfl[kind_at(p_x, p_y+(dy > 0 ? 48 : -56))] & (F_SOLID | F_LOW)) p_y -= dy > 0 ? 20 : -20; } }
}
static u8 on_it(void) { u8 i, k; if (dist < 11 && p_z <= 0) return 1; k = kind_at(E.x, E.y); if (k == K_BLOCK) return 1; for (i = 0; i < MAXE; i++) { if (i == cur_e || !EN(i)->type) continue; if (EN(i)->type != E_ECHO && EN(i)->type != E_BOMB && (EN(i)->fl & EF_OBJ)) continue; if (HI(EN(i)->x) == HI(E.x) && HI(EN(i)->y) == HI(E.y) && EN(i)->z <= 0) return 1; } return 0; }

/* what a thing is drawn with besides its own sprite. Also called while time stands still: when people talk, and in the blink after a hit */
void obj_more(void) BANKED {
  static i16 x, y; static u8 i, k; x = (i16)((E.x >> 4)-camx); y = (i16)((E.y >> 4)-camy);
  if (E.type == E_PLAT) { spr_w(x-16, y-16+(E.st == 1 && (E.a & 2) ? tick & 1 : 0), T_PLAT, 4); if (E.fr != NONE) { spr_w(x-8, y-16, T_PLAT+2, 4); spr_w(x, y-16, T_PLAT+2, 4); spr_w(x+8, y-16, T_PLAT, 0x24); } }
  else if (E.type == E_SHOCK) { k = E.t; for (i = (tick & 1) ? 2 : 0; i < 32; i += 4) spr_w(x+(COS(i)*k >> 6)-4, y-(side ? 14 : 8)+(side ? 0 : (SIN(i)*k >> 6)), E.a ? T_SPARKI : T_SPARK, E.a ? 4 : 6); }
  else if (E.type == E_ODD) odd_more();
  else if (E.type == E_NPC && (E.a & 63) == NPC_DOT) { y -= 29; x += 8; spr_w(x, y, E.tile+12, (E.att & 8) | 4); spr_w(x+8, y, E.tile+14, (E.att & 8) | 4); }
}
/* somebody (or a sign, a chest, a bench) is where this one is strolling to */
static u8 crowd(void) {
  static u8 i, k; static i16 a, b;
  for (i = 0; i != MAXE; i++) {
    if (i == cur_e) continue; k = EN(i)->type; if (k != E_NPC && k != E_SIGN && k != E_CHEST && k != E_REST && k != E_TRAM) continue;
    a = (i16)(EN(i)->x-E.x); b = (i16)(EN(i)->y-E.y); if (a > 270 || a < -270 || b > 240 || b < -240) continue;
    if (E.vx > 0 ? a > 0 : E.vx < 0 ? a < 0 : E.vy > 0 ? b > 0 : b < 0) return 1;
  }
  return 0;
}
void obj_ai(void) BANKED {
  u8 i, k; u16 f;
  look_me();      /* the echo fools machines; plates, people and chests know Wren herself */
  switch (E.type) {
    case E_NPC:                      /* a = who (sheet number << 1 | walks about), b c = script */
      if (!E.st) { E.st = 1; i = slot_tile(npcs[E.a & 63].sheet); E.att = npcs[E.a & 63].pal; if (i & 1) { E.att |= 8; i--; } E.tile = i; E.dir = 0; E.kn = HI(E.x); E.xp = HI(E.y); E.cool = 60; }
      if (asked(22)) { if (!side) { if (adx > ady) E.dir = dx > 0 ? 3 : 2; else E.dir = dy > 0 ? 0 : 1; } else E.dir = dx > 0 ? 3 : 2; pend_scr = E.b | ((u16)E.c << 8); E.cool = 100; }
      if ((E.a & 64) && dist > 24) { if (E.t) { E.t--; if ((E.t & 3) == 3 && crowd()) E.t = 0; else { k = E.c; e_walk(); E.c = k; } } else if (!E.cool) { i = rnd() & 3; E.dir = i; E.t = 24; E.vx = i == 3 ? 7 : i == 2 ? -7 : 0; E.vy = i == 0 ? 7 : i == 1 ? -7 : 0; if (E.vx > 0 && HI(E.x) > E.kn+1) E.vx = -7, E.dir = 2; if (E.vx < 0 && HI(E.x) < E.kn-1) E.vx = 7, E.dir = 3; if (E.vy > 0 && HI(E.y) > E.xp) E.vy = -7, E.dir = 1; if (E.vy < 0 && HI(E.y) < E.xp) E.vy = 7, E.dir = 0; E.cool = 60+(rnd() & 63); } }
      if (E.cool) { if (!--E.cool && !(E.a & 64)) E.dir = 0; }
      E.fr = E.dir == 1 ? 3 : E.dir == 0 ? ((ticks+(E.kn << 4)) & 32 ? 1 : 0) : 2; if (E.dir == 2) E.att |= 0x20; else E.att &= 0xDF; body();
      if ((E.a & 63) == NPC_DOT) { if (E.fr == 3) E.fr = 0; if (dist < 200) obj_more(); }
      break;
    case E_SIGN: case E_TRAM: case E_REST: case E_CHEST:
      body();
      if (E.type == E_CHEST) { E.fr = E.st ? 1 : 0; if (!E.st && (side ? adx < 13 && ady < 18 && p_st != PS_DEAD : asked(18))) { E.st = 1; pend_item = E.b; pend_val = E.c; pend_flag = rec_flag(E.src); sfx(SFX_CHEST); } }
      else if (E.type == E_SIGN) { if (asked(18)) pend_scr = E.b | ((u16)E.c << 8); }
      else if (E.type == E_REST) { E.fr = (tick & 8) ? 1 : 0; if (asked(20)) pend_scr = SCR_REST; }
      else { E.fr = 0; if (asked(20)) { pend_tram = E.a+1; } }
      break;
    case E_TRIG:                     /* a = reach in cells */
      E.fr = NONE; if (E.a > 30) { k = 250; hush = 10; if (E.st < 50) { E.st++; break; } } else k = (E.a ? E.a : 1) << 3;      /* over 30 is the whole room, after a moment's quiet */
      if (adx < k && ady < k+4 && p_st == PS_WALK && (p_z <= 0 || side) && !pend_scr) {      /* two at once: one after the other */
        pend_scr = E.b | ((u16)E.c << 8); f = rec_flag(E.src); if (f != NOFLAG) flag_set(f); sleep_dead(E.src); E.type = 0; hush = 0; } break;
    case E_HEART: case E_COIN: case E_TIN: case E_KEY: case E_SPARK: case E_CELL: case E_VOICE: case E_CHIPI: case E_CORE: case E_CONSENT: case E_RELIC:
      if (E.st == 2) { if (side) { E.vy = E.vy < 40 ? E.vy+3 : 40; if (!(kfl[kind_at(E.x, E.y+E.vy)] & F_SIDE)) E.y += E.vy; else E.vy = 0; } else { E.z += E.vz; if (E.vz > -30) E.vz -= 2; if (E.z <= 0) { E.z = 0; E.vz = E.vz < -10 ? -E.vz >> 1 : 0; } } if (!(tick & 1) && !--E.t2) { E.type = 0; return; } if (E.t2 < 50) E.fr = (tick & 4) ? NONE : 0; }
      if ((E.type == E_HEART || E.type == E_COIN) && CHIP(CH_MAGNET) && dist < 70) { E.x += dx > 0 ? 28 : -28; E.y += dy > 0 ? 28 : -28; }
      if (E.type == E_SPARK || E.type == E_COIN || E.type == E_VOICE) E.fr = (tick & 8) ? 1 : 0;
      if (adx > 11 || ady > (side ? 14 : 11) || p_z > 200 || p_st == PS_FALL) break;
      switch (E.type) {
        case E_HEART: pl_heal(CHIP(CH_FEAST) ? 7 : 4); sfx(SFX_HEAL); break;
        case E_COIN: i = E.b ? E.b : 5; if (CHIP(CH_MISER)) i += i >> 1; g.bolts += i; if (g.bolts > 9999) g.bolts = 9999; sfx(SFX_COIN); break;
        case E_TIN: if (g.tins >= g.tinmax) return; g.tins++; sfx(SFX_ITEM); break;
        case E_KEY: g.keys[M.dng == NONE ? 9 : M.dng]++; sfx(SFX_ITEM); toast("A SMALL KEY."); break;
        case E_SPARK: g.sparks++; sfx(SFX_SPARK); break;
        default: pend_item = E.type == E_CELL ? I_CELL : E.type == E_VOICE ? I_VOICE : E.type == E_CHIPI ? I_CHIP : E.type == E_CORE ? I_CORE : E.type == E_CONSENT ? I_CONSENT : I_RELIC; pend_val = E.b; break;
      }
      taken(); break;
    case E_SWITCH:
      if (E.t) { E.t = 0; f = rec_flag(E.src); if (E.st) flag_set(f); else if (E.a) { flag_off(f); } else E.st = 1; } if (E.stun) E.stun--; E.fr = E.st ? 1 : 0; body(); break;
    case E_LAMP: n_need++; if (E.st) { n_on++; E.fr = 1+((tick >> 3) & 1); lit = 250; f = rec_flag(E.src); if (E.t == 0) { E.t = 1; flag_set(f); } } body(); break;
    case E_PLATE:                    /* a = 1: stays down once pressed */
      n_need++; k = on_it(); if (E.a && E.st) k = 1; if (k != E.st) { E.st = k; sfx(SFX_SWITCH); f = rec_flag(E.src); if (f != NOFLAG) { if (k) flag_set(f); } } if (E.st) n_on++; E.fr = E.st; break;
    case E_BOMB: E.fr = (E.t < 30 && (tick & 2)) ? 1 : (E.t & 8) ? 1 : 0; if (side) { E.vy = E.vy < 50 ? E.vy+3 : 50; if (!(kfl[kind_at(E.x+E.vx, E.y-40)] & F_SIDE)) E.x += E.vx; if (!(kfl[kind_at(E.x, E.y+E.vy)] & F_SIDE)) E.y += E.vy; else { E.vy = 0; E.vx = 0; } } else if (E.z > 0) { E.z -= 16; } if (!--E.t) { u16 x = E.x, y = E.y; E.type = 0; EN(cur_e)->type = E_DOOR; pl_blast(x, y-(side ? 80 : 32), CHIP(CH_BLAST) ? 36 : 26, 14+g.lv); } break;
    case E_ECHO: E.fr = (tick & 2) ? NONE : 0; if (!E.t2-- || !echo_t) { fx(FX_PUFF, E.x, E.y-100); E.type = 0; } break;
    case E_SLIDER: i = E.dir; if (i == 0) E.y += 16; else if (i == 1) E.y -= 16; else if (i == 2) E.x -= 16; else E.x += 16; if (!--E.t) { k = kind_at(E.x, E.y); if (kfl[k] & F_HOLE) { cell_break(HI(E.x), HI(E.y)); sfx(SFX_FALL); } else { set_cell(HI(E.x), HI(E.y), E.a); sfx(SFX_CLANK); } E.type = 0; } break;
    case E_PLAT: obj_more(); break;
    case E_SHOCK:                    /* a ring on the ground: jump it */
      E.fr = NONE; E.t += E.a ? 5 : 2; k = E.t; obj_more();
      if (E.a) {                     /* Wren's own. 2: whoever it reaches is hurt, once (b and c remember who) */
        if (E.a == 2) for (i = 0; i < MAXE; i++) { u8 *w = i < 8 ? &E.b : &E.c, q = bit8[i & 7], x, y; ent_t *e = EN(i);
          if (!e->type || (e->fl & (EF_OBJ | EF_ALLY)) || e_sx[i] == NONE || (*w & q)) continue;
          x = (u8)((E.x >> 4)-camx); y = (u8)((E.y >> 4)-camy); x = x > e_sx[i] ? x-e_sx[i] : e_sx[i]-x; y = y > e_sy[i] ? y-e_sy[i] : e_sy[i]-y; if (x < y) { u8 z = x; x = y; y = z; } y >>= 1; if (x > 150 || x+y > k) continue;
          *w |= q; e_hit(i, 4+(g.lv >> 1), 8); if (e->type && !(e->fl & (EF_BOSS | EF_OBJ)) && e->stun < 40) e->stun = 40; }
        if (E.t > 110) E.type = 0; break; }
      if (side) { if (ady < 10 && adx < k && adx > k-10) pl_hurt(E.dmg, E.x, E.y); } else if (p_z < 60) { u16 d2 = (u16)adx*adx+(u16)ady*ady, r0 = k > 6 ? k-6 : 0; if (d2 < (u16)(k+4)*(k+4) && d2 > r0*r0) pl_hurt(E.dmg, E.x, E.y); }
      if (E.t > 70) E.type = 0; break;
    case E_BLADE:                    /* runs back and forth. a: 0 across, 1 up and down; b = distance in half cells */
      if (!E.st) { E.st = 1; E.t = 0; E.vx = (E.a & 1) ? 0 : 20; E.vy = (E.a & 1) ? 20 : 0; if (!E.b) E.b = 6; } E.x += E.vx; E.y += E.vy; if (++E.t >= E.b*6) { E.t = 0; E.vx = -E.vx; E.vy = -E.vy; } E.fr = (tick & 2) ? 1 : 0; if (adx < 11 && ady < 11 && (side || p_z < 150)) pl_hurt(3+(M.lvl >> 1), E.x, E.y); break;
    case E_JET:                      /* a flame that comes and goes. a = direction 0-3 (S N W E), b = phase */
      E.fr = NONE; k = (u8)(ticks+(E.b << 4)) & 127; if (k < 56 && !(k & 3)) shot(E.x, E.y-100, E.a == 0 ? 8 : E.a == 1 ? 24 : E.a == 2 ? 16 : 0, 44, 4); break;
    case E_MARK: E.fr = (tick & 8) ? 1 : 0; if (E.a) { E.tile = T_MOTH; E.att = 6; } break;
    case E_JOY: case E_PSW: case E_BELL: toy_ai(); break;
    case E_ODD: odd_ai(); break;
    case E_GOAL: E.fr = NONE; break;
    case E_DOOR: E.fr = NONE; break;
  }
}
/* anything that opens a window waits until the frame is over */
void pending(void) BANKED {
  u16 s; u8 k;
  if (pend_item) { k = pend_item; pend_item = 0; item_get(k, pend_val); if (pend_flag != NOFLAG) { flag_set(pend_flag); pend_flag = NOFLAG; } }
  if (pend_scr) { s = pend_scr; pend_scr = 0; script_run(s); }
  if (pend_fish) { k = pend_fish-1; pend_fish = 0; fish(k); }
  if (pend_tram) { k = pend_tram-1; pend_tram = 0; g.trams |= bit8[k & 7]; trams_menu(); }
  if (pend_shop) { k = pend_shop-1; pend_shop = 0; shop(k); }
}
