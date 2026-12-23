/* The mail run: Wren on the kite. The sky moves by itself; the pad flies, B shoots (the aim is the way you were flying when you pressed it, so you can back away and still
   shoot ahead), A rolls out of the way, and a NO works up here too. Letters are what counts. At the end waits the MAILER DAEMON, which returns things to senders. */
#pragma bank 13
#include "game.h"
#include "boss.h"
void pl_common(void) BANKED;
u16 fl_x; u8 fl_n, fl_bg /* the sky goes on moving when the way has ended */; static u8 fl_go, roll, roll_cd, f_last;
#define LIM ((M.w ? (u16)M.w << 4 : 4096)-160)
#define FAST (M.dk & 128)
static const i8 vx8[8] = { 22, 16, 0, -16, -22, -16, 0, 16 }, vy8[8] = { 0, 16, 22, 16, 0, -16, -22, -16 };
static const u8 way[16] = { NONE, 0, 4, NONE, 6, 7, 5, 6, 2, 1, 3, 2, NONE, 0, 4, NONE };
void fly_reset(void) BANKED { fl_x = 0; fl_bg = 0; fl_n = 0; fl_go = 0; roll = roll_cd = 0; f_last = 0; }
static u8 bad(u16 x, u16 y) { u8 k; if (HI(y) >= M.h) return 1; k = kind_at(x, y); return (kfl[k] & F_SIDE) || k == K_SPIKE || k == K_HAZ || k == K_WATER; }
static u8 in_wall(u16 x, u16 y) { return bad(x+72, y-40) || bad(x-64, y-40) || bad(x+72, y-190) || bad(x-64, y-190); }
/* what a run was worth: 1 bronze, 2 silver, 3 gold. Every new medal brings something */
static void landed(void) {
  static const u8 need[4][2] = FLY_NEED, gift[4][3][2] = { { { I_BOLTS, 40 }, { I_CORE, 0 }, { I_CHIP, CH_VOICE } }, { { I_BOLTS, 60 }, { I_CORE, 0 }, { I_CHIP, CH_GRAZE } }, { { I_BOLTS, 80 }, { I_CORE, 0 }, { I_CHIP, CH_STEADY } }, { { I_BOLTS, 120 }, { I_CORE, 0 }, { I_TINMAX, 0 } } };
  static u8 k, m, i; k = M.region == 4 ? 0 : M.region == 5 ? 1 : M.region == 6 ? 2 : 3; m = 1; if (fl_n >= need[k][0]) m++; if (fl_n >= need[k][1]) m++;
  p_inv = 200; script_run(SCR_FLY1+m-1);
  for (i = g.medal[k]; i < m; i++) item_get(gift[k][i][0], gift[k][i][1]);
  if (m > g.medal[k]) g.medal[k] = m;
  go(g.map, g.x, g.y, 0);
}
void fly_update(void) BANKED {
  static u8 d, k, sp; static i8 vx, vy; static u16 lo;
  pl_common(); p_sx = (u8)((p_x >> 4)-camx); p_sy = (u8)((p_y >> 4)-camy); p_gnd = 0; p_vy = 1; p_walk = 0;
  if (p_st == PS_DEAD) { p_t++; p_y += 24; return; }
  if (p_st == PS_HURT) { if (p_t) p_t--; if (!p_t) p_st = PS_WALK; } else p_st = PS_WALK;
  sp = 0; if (fl_x < LIM) { sp = FAST && (tick & 1) ? 2 : 1; fl_x += sp; } else fl_bg += FAST ? 3 : 2;
  d = way[joy & 15]; vx = vy = 0; if (d != NONE) { vx = vx8[d]; vy = vy8[d]; if (p_slow) { vx >>= 1; vy >>= 1; } }
  if (roll_cd) roll_cd--; if ((joyp & J_A) && !roll_cd) { roll = 16; roll_cd = 46; if (p_inv < 18) p_inv = 18; sfx(SFX_DASH); fx(FX_PUFF, p_x, p_y-100); }
  if (roll) { roll--; vx <<= 1; vy <<= 1; }
  if (vy && !in_wall(p_x, p_y+vy)) p_y += vy;
  p_x += (u16)sp << 4; if (vx && !in_wall(p_x+vx, p_y)) p_x += vx;
  if (in_wall(p_x, p_y)) p_x -= (u16)sp << 4;      /* a wall ahead: it pushes Wren back, until there is no more back */
  lo = (camx+148) << 4; if (p_x > lo) p_x = lo; lo = (camx+12) << 4;
  if (p_x < lo) { p_x = lo; if (in_wall(lo, p_y)) { for (k = 1; k < 20; k++) { if (!in_wall(lo, p_y-((u16)k << 7))) { p_y -= (u16)k << 7; break; } if (!in_wall(lo, p_y+((u16)k << 7))) { p_y += (u16)k << 7; break; } } pl_hurt(3, p_x, p_y); fx(FX_STAR, p_x, p_y-100); } }
  if (!(joy & J_B) && !p_fire) p_aim = d == NONE ? 0 : d; p_dir = p_aim >= 3 && p_aim <= 5 ? 2 : 3; if (roll & 4) p_dir ^= 1;
  if (joy & J_B) pl_fire();
  if (fl_go && !--fl_go) landed();
}
/* ---------------------------------------------------------------- what else is up here */
static void leave(void) { sleep_dead(E.src); E.type = 0; }
static u8 aim_me(void) { i16 a = pdx, b = pdy-60; while (a > 120 || a < -120 || b > 120 || b < -120) { a >>= 1; b >>= 1; } return angle((i8)a, (i8)b); }
static void hit_me(u8 r) { if (E.stun || (E.fl & EF_ALLY)) return; if (adx < r && ady < r+3) { if (p_no && no_touch()) return; pl_hurt(E.dmg, E.x, E.y); } }
static void daemon(void) {
  static u8 i, f; static u16 hx, t;
  if (E.st == 0) { if (fl_x < LIM) { E.fr = NONE; return; } shots_clear(); b_start(110+(M.lvl << 3)); E.y = (u16)M.h << 7; E.x = (camx+200) << 4; f_last = 9; toast("RETURN TO SENDER"); return; }
  if (hitstop == 255) { b_show(E.b, 6, 2); return; }
  if (b_dying()) { b_show(2, 6, 2); if (!E.type) { fl_go = 130; hush = 0; shots_clear(); sfx(SFX_GET); } return; }
  n_foes++; if (E.stun > 60) E.stun = 60; f = 0;
  if (E.stun) { E.stun--; f = 2; }
  else switch (E.st) {
    case 1:      /* drifts, and thinks of something */
      hx = (camx+126) << 4; E.x += (i16)(hx-E.x) >> 5; t = ((u16)M.h << 7)+((i16)SIN((ticks >> 2) & 31) << 4)+128; E.y += (i16)(t-E.y) >> 4;
      if (!--E.t) { do i = rnd() & 3; while (i == f_last); f_last = i; E.st = 2+i; E.t = i == 0 ? 80 : i == 1 ? 96 : i == 2 ? 56 : 40; E.b = 0; } break;
    case 2: f = 1; if (!(E.t & (boss_hp < (boss_max >> 1) ? 7 : 15))) { i = aim_me(); shot(E.x-300, E.y, i, 30, 1); shot(E.x-300, E.y, i+3, 28, 1); shot(E.x-300, E.y, i+29, 28, 1); sfx(SFX_ESHOT); } if (!--E.t) { E.st = 1; E.t = 50; } break;      /* fans of paper knives */
    case 3: f = 1; if (E.t == 90 || E.t == 45 || (boss_hp < (boss_max >> 1) && E.t == 22)) { u8 gap = HI(p_y-80); if (rnd() & 1) gap++; for (i = camy >> 4; i < (camy >> 4)+8; i++) if (i != gap && i != gap-1) shot((camx+154) << 4, ((u16)i << 8)+128, 16, 26, 0); sfx(SFX_LOB); } if (!--E.t) { E.st = 1; E.t = 50; } break;      /* bulk mail, with one address missing */
    case 4: f = 2; if (E.t > 26) { E.t--; E.x ^= 24; E.y += (i16)(p_y-60-E.y) >> 4; if (E.t == 26) sfx(SFX_CHARGE); } else { E.x -= 56; if ((E.x >> 4) < camx+22 || --E.t == 0) { shake = 8; E.st = 1; E.t = 70; } } break;      /* delivers itself */
    case 5: f = 1; if (E.t == 36 || E.t == 14) { i = e_spawn(E_DART, (camx+150) << 4, E.y+(E.t == 36 ? -500 : 600), 0); sfx(SFX_SPRING); } if (!--E.t) { E.st = 1; E.t = 60; } break;
  }
  E.b = f; if (E.st != 200) b_touch(); b_show(f, 6, 2);
}
void sky_ai(void) BANKED {
  u8 i;
  if (E.type == E_B_DAEMON) { look_me(); ady = ady > 6 ? ady-6 : 0; daemon(); return; }
  if ((E.x >> 4)+30 < camx) { leave(); return; }
  look_me();
  if (E.type == E_LETTER) {
    if (!E.st) { E.st = 1; E.t = rnd() & 31; } E.t++; E.fr = (E.t & 16) ? 1 : 0; E.y += (E.t & 16) ? 1 : -1;
    if (CHIP(CH_MAGNET) && adx < 40 && ady < 40) { E.x += pdx > 0 ? 24 : -24; E.y += pdy > 60 ? 20 : -20; }
    if (adx < 15 && ady < 19) { fl_n++; hud_dirty |= 1; nerve_add(1); if (p_heat > 3) p_heat -= 3; sfx(SFX_COIN); fx(FX_STAR, E.x, E.y-100); leave(); }
    return; }
  n_foes++; if (E.stun) { E.stun--; if (!E.stun && E.kn == 77) { E.kn = 0; E.att = (E.att & 0xF8) | 4; } return; }
  switch (E.type) {
    case E_GULL: E.fr = (tick & 4) ? 1 : 0; if (e_sx[cur_e] == NONE && !E.st) break; E.st = 1; E.t++;
      E.x -= 14; if (E.a == 1) { if (!(E.t & 3)) E.vy += pdy > 60 ? 1 : -1; if (E.vy > 14) E.vy = 14; if (E.vy < -14) E.vy = -14; E.y += E.vy; } else E.y += (i8)(SIN((E.t >> 1) & 31) >> 2);
      if (E.a == 2 && !(E.t & 63) && adx > 30) { shot(E.x-60, E.y-100, aim_me(), 24, 0); sfx(SFX_ESHOT); } hit_me(10); break;
    case E_DART:
      if (!E.st) { if (e_sx[cur_e] == NONE) break; E.st = 1; E.t = 44; }
      if (E.st == 1) { E.fr = 0; E.x = (camx+142) << 4; E.y += pdy > 60 ? 12 : -12; if (!--E.t) { E.st = 2; E.t = 20; } }
      else if (E.st == 2) { E.fr = (tick & 2) ? 1 : 0; E.x = (camx+142+(tick & 1)) << 4; if (!--E.t) { E.st = 3; sfx(SFX_DASH); } }
      else { E.fr = 1; E.x -= 58; } hit_me(10); break;
    case E_MINE: E.t++; E.fr = (E.t & 32) ? 1 : 0; E.y += (E.t & 32) ? 2 : -2; if (adx < 22 && ady < 24 && !E.stun) { e_store(cur_e); e_hit(cur_e, 99, 2); E.type = EN(cur_e)->type; } break;
  }
}
