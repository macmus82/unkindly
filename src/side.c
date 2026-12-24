/* The side view: running, jumping, ladders, platforms. tools/sim.c includes the same numbers, so change them in phys.h only. */
#pragma bank 3
#include "game.h"
#include "phys.h"
u8 run_t, coy; static u8 ride = NONE, jb, air_t, step_t, safe_t; static u16 auto_x;
extern i8 k_vx, k_vy;
void pl_common(void) BANKED; void pl_hook(void) BANKED; extern u8 dash_n, dash_in; void pl_vent(void) BANKED; void pl_blast(u16 x, u16 y, u8 r, u8 dmg) BANKED;
#define WIND_R (M.dk & 2)
#define WIND_L (M.dk & 4)
#define LOWG (M.dk & 8)
#define AUTO (M.dk & 16)
void sd_reset(void) BANKED { fl_bg = 0; ride = NONE; run_t = 0; coy = 0; jb = 0; auto_x = 0; }
static u8 wall(u16 x, u16 y) { u8 k; if (M.w && HI(x) >= M.w) return K_WALL; k = kind_at(x, y);      /* there is nothing beyond the last column */
  if (!(kfl[k] & F_SIDE)) return 0; if (k == K_GLASS && p_st == PS_DASH) return 0; return k ? k : 1; }
/* platforms move first, then carry whoever stands on them */
void sd_plats(void) BANKED {
  u8 i; ent_t *e = en; i8 dx, dy;
  for (i = 0; i < MAXE; i++, e++) {
    if (e->type != E_PLAT) continue; dx = dy = 0;
    if (e->a == 2) {      /* gives way under your feet, comes back later. kn = home row */
      if (e->st == 0) { e->fr = 0; e->kn = HI(e->y); if (ride == i) { e->st = 1; e->t = 26; } }
      else if (e->st == 1) { if (!--e->t) { e->st = 2; e->t = 40; } }
      else if (e->st == 2) { dy = 40; if (!--e->t) { e->st = 3; e->t = 70; e->fr = NONE; } }
      else if (!--e->t) { e->st = 0; e->y = ((u16)e->kn << 8)+255; fx(FX_PUFF, e->x, e->y-160); }
    } else {
      if (e->st == 0) { e->st = 1; e->vx = e->a ? 0 : 12; e->vy = e->a ? 12 : 0; e->t = 0; e->t2 = e->b ? e->b : 64; }
      dx = e->vx; dy = e->vy; if (++e->t >= e->t2) { e->t = 0; e->vx = -e->vx; e->vy = -e->vy; }
    }
    e->x += dx; e->y += dy;
    if (ride == i) { if (e->fr == NONE) { ride = NONE; continue; } if (dx && !wall(p_x+dx+(dx > 0 ? 80 : -80), p_y-100)) p_x += dx; p_y = e->y-256; }
  }
}
static u8 plat_under(u16 oy) {
  u8 i; ent_t *e = en; u16 top; i16 d;
  for (i = 0; i < MAXE; i++, e++) { if (e->type != E_PLAT || e->fr == NONE) continue; top = e->y-256; d = (i16)(p_x-e->x); if (d < -310 || d > 310) continue; if (p_y >= top && oy <= top+80) return i; }
  return NONE;
}
static void hurt_fall(void) { u8 h = 4; p_x = safe_x; p_y = safe_y; p_vx = p_vy = 0; p_st = PS_WALK; p_inv = 0; ride = NONE; if (HAT(H_FROG)) sfx(SFX_FROG); else pl_hurt(h, p_x, p_y); if (p_st == PS_HURT) p_st = PS_WALK; p_vy = 0; p_inv = p_st == PS_DEAD ? 0 : 90; p_gnd = 1; }
static void stomps(void) {
  u8 i, dx; i16 dy;
  for (i = 0; i < MAXE; i++) {
    if (!EN(i)->type || e_sx[i] == NONE || (EN(i)->fl & (EF_OBJ | EF_ALLY))) continue;
    dx = e_sx[i] > p_sx ? e_sx[i]-p_sx : p_sx-e_sx[i]; if (dx > EN(i)->w+6) continue;
    dy = (i16)(EN(i)->y-p_y); if (EN(i)->fl & EF_BOSS) dy -= (i16)EN(i)->w << 4; if (dy < 60 || dy > 290) continue;
    if (EN(i)->fl & EF_NOSTOMP) { pl_hurt(EN(i)->dmg, EN(i)->x, EN(i)->y); return; }
    if (!boot(i)) e_hit(i, 4+(g.lv >> 2)+(CHIP(CH_BOOTS) ? 4 : 0), 1); p_vy = (joy & J_A) ? -PH_JUMP : -48; if (HAT(H_PAPER)) p_vy -= 22; pl_vent(); hitstop = 3; hopped(p_x, p_y-320); fx(FX_STAR, p_x, p_y); if (CHIP(CH_QUAKE)) pl_blast(p_x, p_y, 24, 4+(g.lv >> 1)); return;
  }
}
static void head(u16 y) {      /* something overhead was hit */
  u8 i, k; u16 x = p_x; for (i = 0; i < 3; i++) { k = kind_at(x, y); if (k == K_BRICK || k == K_QBLOCK) { u8 cx = HI(x), cy = HI(y); cell_break(cx, cy); sfx(k == K_BRICK ? SFX_BREAK : SFX_COIN); fx(FX_PUFF, ((u16)cx << 8)+128, ((u16)cy << 8)+128); if (k == K_QBLOCK) { if (!(rnd() & 7)) e_spawn(E_HEART, ((u16)cx << 8)+128, (u16)cy << 8, 0); else { g.bolts += 5; hud_dirty = 1; fx(FX_STAR, ((u16)cx << 8)+128, ((u16)cy << 8)-64); } } return; } x = i ? p_x+70 : p_x-70; }
}
static u8 fall_step(void) {      /* vertical move. 1 = landed */
  u16 ny = p_y+p_vy, oy = p_y; u8 a, b, k;
  if (p_vy < 0) {
    if (HI(ny-220) < 200 && (wall(p_x-64, ny-220) || wall(p_x+64, ny-220))) {
      if (!wall(p_x+16, ny-220) && !wall(p_x+76, ny-220) && !wall(p_x+76, p_y-100)) { p_x += 24; return 0; } if (!wall(p_x-16, ny-220) && !wall(p_x-76, ny-220) && !wall(p_x-76, p_y-100)) { p_x -= 24; return 0; }
      head(ny-220); p_vy = 0; return 0; }
    p_y = ny; return 0;
  }
  if (HI(ny) >= M.h) { if ((u8)(HI(ny)-M.h) < 40) hurt_fall(); return 1; }
  a = kind_at(p_x-64, ny); b = kind_at(p_x+64, ny);
  k = 0; if ((kfl[a] | kfl[b]) & F_SIDE) k = 1; else if ((a == K_THRU || b == K_THRU || (kind_at(p_x, ny) == K_LADDER && kind_at(p_x, oy-1) != K_LADDER)) && HI(oy-1) != HI(ny) && !(joy & J_DOWN && joyp & J_A)) k = 1;
  if (k) {
    if (a == K_GLASS && b == K_GLASS && p_st == PS_DASH) { p_y = ny; return 0; }
    p_y = (ny & 0xFF00)-1; ride = NONE;
    if (a == K_SPRING || b == K_SPRING) { p_vy = (joy & J_A) ? -PH_SPRING2 : -PH_SPRING; p_gnd = 0; coy = 0; sfx(SFX_SPRING); return 0; }
    return 1; }
  p_y = ny; b = plat_under(oy); if (b != NONE) { ride = b; p_y = EN(b)->y-256; return 1; }
  return 0;
}
static void step_x(i8 v) {
  u16 e = p_x+v+(v > 0 ? 80 : -80); u8 k;
  k = wall(e, p_y-16); if (!k) k = wall(e, p_y-112); if (!k) k = wall(e, p_y-208);
  if (!k) { p_x += v; return; }
  p_x = v > 0 ? (e & 0xFF00)-81 : (e | 0xFF)+81; p_vx = 0; run_t = 0;
  if (k == K_LOCK && g.keys[9]) { g.keys[9]--; sfx(SFX_UNLOCK); cell_break(HI(e), HI(p_y-112)); hud_dirty = 1; }
}
void sd_update(void) BANKED {
  u8 k, d, mx, i; i8 w = 0, tgt;
  pl_common(); if (jb) jb--; if (coy) coy--;
  p_sx = (u8)((p_x >> 4)-camx); p_sy = (u8)((p_y >> 4)-camy);
  if (AUTO) { if (camx > auto_x) auto_x = camx; if ((tick & 1) || M.cond > 27) auto_x++; if (auto_x > (M.w ? (u16)M.w << 4 : 4096)-160) auto_x = (M.w ? (u16)M.w << 4 : 4096)-160; if ((p_x >> 4) < auto_x+6) { p_x = (auto_x+6) << 4; if (wall(p_x+80, p_y-100)) { pl_hurt(99, p_x, p_y); } } }
  if (p_st == PS_DEAD) { p_t++; return; }
  if (p_st == PS_HOOK) { pl_hook(); return; }
  if (p_st == PS_DASH) { p_vx = (i8)(COS(dash_n)*9 >> 3); p_vy = 0; if (p_vx == 0) p_vx = p_dir == 3 ? 72 : -72; i = p_vx > 0 ? 16 : 0; step_x(p_vx); k = kind_at(p_x, p_y-100);
    if (k == K_GLASS) { dash_in = 1; if (!p_vx) { dash_n = i; p_dir = i ? 2 : 3; } } else if (dash_in) { dash_in = 0; p_t = DASH_OUT; }
    if (!(p_t & 3)) fx(FX_PUFF, p_x, p_y-100); if (!--p_t) { if (k == K_GLASS) p_t = 1; else { p_st = PS_WALK; p_vx = i ? PH_RUN : -PH_RUN; } }
    for (k = 0; k < MAXE; k++) if (EN(k)->type && e_sx[k] != NONE && !(EN(k)->fl & (EF_OBJ | EF_ALLY)) && (u8)(e_sx[k]-p_sx+14) < 28 && (u8)(e_sy[k]-p_sy+14) < 28) e_hit(k, 5+(g.lv >> 1), 5);
    return; }
  if (p_st == PS_CLIMB) {
    i8 v = (joy & J_UP) ? -16 : (joy & J_DOWN) ? 16 : 0; ride = NONE;
    if (joyp & J_A) { p_st = PS_WALK; p_vy = (joy & J_DOWN) ? 0 : -PH_JUMP+14; p_gnd = 0; jb = 0; sfx(SFX_JUMP); return; }
    if (v) { if (++step_t > 7) { step_t = 0; p_walk++; } if (v < 0 && kind_at(p_x, p_y+v-20) != K_LADDER) { p_st = PS_WALK; p_y = (p_y+v) | 0xFF; p_y = ((p_y-20) & 0xFF00)-1+((kind_at(p_x, p_y) == K_LADDER) ? 0 : 0); if (kind_at(p_x, p_y+1) != K_LADDER) p_y += 256; p_gnd = 1; p_vy = 0; return; } if (v > 0 && wall(p_x, p_y+v)) { p_st = PS_WALK; p_gnd = 1; return; } p_y += v; if (v > 0 && kind_at(p_x, p_y-20) != K_LADDER) p_st = PS_WALK; }
    return; }
  if (p_st == PS_HURT) { if (k_vx) step_x(k_vx > 0 ? 20 : -20); if (p_vy < 60) p_vy += 4; if (fall_step()) { p_gnd = 1; p_vy = 0; } if (p_st == PS_HURT && !--p_t) { p_st = PS_WALK; k_vx = 0; p_vx = 0; } return; }
  /* legs */
  d = joy & 15; mx = p_slow ? 14 : run_t >= PH_RUNUP ? PH_RUN+(CHIP(CH_BOOTSP) ? 3 : 0)+(HAT(H_BUNNY) ? 3 : 0) : PH_WALK; k = p_gnd ? kind_at(p_x, p_y+16) : 0;
  tgt = (d & J_RIGHT) ? (i8)mx : (d & J_LEFT) ? -(i8)mx : 0;
  if (tgt) { if (run_t < 255) run_t++; if (tgt > 0 ? p_vx < 0 : p_vx > 0) run_t = 0; if (!((joy & J_B) && 0)) p_dir = tgt > 0 ? 3 : 2; if (++step_t >= (run_t > PH_RUNUP ? 4 : 6)) { step_t = 0; p_walk = (p_walk+1) & 3; } } else { run_t = 0; if (p_gnd) p_walk = 0; }
  if (k == K_ICE || k == K_FROZEN) { if (tick & 1) { if (p_vx < tgt) p_vx++; else if (p_vx > tgt) p_vx--; } }
  else if (p_gnd) { if (p_vx < tgt) { p_vx += PH_ACC; if (p_vx > tgt) p_vx = tgt; } else if (p_vx > tgt) { p_vx -= PH_ACC; if (p_vx < tgt) p_vx = tgt; } }
  else if (tgt) { if (p_vx < tgt) { p_vx += PH_AIR; if (p_vx > tgt) p_vx = tgt; } else if (p_vx > tgt) { p_vx -= PH_AIR; if (p_vx < tgt) p_vx = tgt; } } else if (tick & 1) { if (p_vx > 0) p_vx--; else if (p_vx < 0) p_vx++; }
  if (k == K_CONVL) w = -12; else if (k == K_CONVR) w = 12;
  if (WIND_R && (ticks & 128)) w += p_gnd ? 6 : 10; else if (WIND_L && (ticks & 128)) w -= p_gnd ? 6 : 10;
  if (p_vx) step_x(p_vx); if (w) step_x(w);
  /* aim */
  if (d & J_UP) p_aim = (d & (J_LEFT | J_RIGHT)) ? (p_dir == 3 ? 7 : 5) : 6; else if ((d & J_DOWN) && !p_gnd) p_aim = (d & (J_LEFT | J_RIGHT)) ? (p_dir == 3 ? 1 : 3) : 2; else p_aim = p_dir == 3 ? 0 : 4;
  if (joy & J_B) pl_fire();
  /* ladders */
  if (d & (J_UP | J_DOWN)) { k = kind_at(p_x, p_y-((d & J_UP) ? 40 : -20)); if (k == K_LADDER && (p_gnd || (d & J_UP)) && !((d & J_DOWN) && wall(p_x, p_y+20))) { p_st = PS_CLIMB; p_x = (p_x & 0xFF00)+128; p_vx = p_vy = 0; if (d & J_DOWN) p_y += 20; ride = NONE; p_gnd = 0; return; } }
  /* jumping and falling */
  if (joyp & J_A) { if (p_near && p_gnd) p_hold |= 1; else jb = 7; }
  if (jb && (p_gnd || coy)) { jb = 0; coy = 0; p_gnd = 0; ride = NONE; p_vy = -PH_JUMP; air_t = 0; sfx(SFX_JUMP); }
  if (p_gnd) {
    k = 0; if (ride != NONE) { i16 dx = (i16)(p_x-EN(ride)->x); if (dx < -310 || dx > 310 || EN(ride)->type != E_PLAT || EN(ride)->fr == NONE) ride = NONE; else k = 1; }
    if (!k) { u8 a = kind_at(p_x-64, p_y+1), b = kind_at(p_x+64, p_y+1); if (((kfl[a] | kfl[b]) & F_SIDE) || a == K_THRU || b == K_THRU || kind_at(p_x, p_y+1) == K_LADDER) k = 1; if (k && (a == K_THRU || b == K_THRU) && (joy & J_DOWN) && (joyp & J_A)) { p_y += 20; k = 0; jb = 0; }
      if (k && ++safe_t > 5) { safe_t = 0; if ((kfl[a] & kfl[b] & F_SIDE) && a != K_CRATE && b != K_CRATE && a != K_FROZEN && b != K_FROZEN && a != K_ICE && b != K_ICE && p_st == PS_WALK && kind_at(p_x-200, p_y-64) != K_SPIKE && kind_at(p_x+200, p_y-64) != K_SPIKE) { safe_x = p_x; safe_y = p_y; } } }
    if (!k) { p_gnd = 0; coy = 6; p_vy = 0; }
  }
  if (!p_gnd) {
    k = p_vy < 0 ? ((joy & J_A) ? PH_GUP : PH_GCUT) : PH_GDN; if (LOWG && (tick & 1)) k >>= 1;
    if (p_vy < PH_FALL) { p_vy += k; if (p_vy > PH_FALL) p_vy = PH_FALL; }
    if (HAS(T_GLIDE) && (joy & J_A) && p_vy > PH_GLIDE) p_vy = PH_GLIDE;
    if (p_vy > 6) stomps();
    if (p_vy >= 0 && p_vy < 1) p_vy = 1;
    if (fall_step()) { if (p_vy > 30) fx(FX_PUFF, p_x, p_y-20); p_vy = 0; p_gnd = 1; hop_n = tugged = 0; } else p_gnd = 0;
  }
  k = kind_at(p_x, p_y-64); if (k == K_SPIKE || k == K_HAZ) pl_hurt(4, p_x+p_vx, p_y); else if (k == K_WATER && p_y > 256) { sfx(SFX_SPLASH); fx(FX_SPLASH, p_x, p_y-80); hurt_fall(); }
  if (kind_at(p_x, p_y-200) == K_SPIKE) pl_hurt(4, p_x, p_y);
}
