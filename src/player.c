/* Wren: walking, jumping, guns, tools, getting hurt. Shared by both views; the side view's physics are in side.c */
#pragma bank 2
#include "game.h"
#include "phys.h"
u16 p_x, p_y, safe_x, safe_y; i16 p_z, p_vz; i8 p_vx, p_vy; u8 p_dir, p_aim, p_st, p_t, p_inv, p_base, p_fr, p_walk, p_fire, p_cold, p_over, p_near, p_sx, p_sy, p_hold, p_gnd, p_hide, p_heat, p_slow, god;
u8 b_t[MAXB], b_dmg[MAXB], b_k[MAXB], b_hit[MAXB]; u16 b_x[MAXB], b_y[MAXB]; i8 b_vx[MAXB], b_vy[MAXB]; static i8 b_vz[MAXB]; static u8 b_z[MAXB];
extern u8 run_t; u8 echo_x, echo_y, echo_t, d_pow, d_guard; static u8 cd, heat_d, push_t, wt, sel_t, low_t; u8 dash_n, dash_in, tcd, fr_now = NONE, hs; static i8 hk; i8 hvx, hvy; u16 hx, hy; static u8 hd, he; i8 k_vx, k_vy;
static u8 fz_n[6], fz_x[6], fz_y[6], fz_m[6]; static u8 jbuf;
/* bullet kinds */
enum { B_NAIL, B_PELLET, B_STITCH, B_LANCE, B_LOB, B_ARC, B_FLARE, B_CRYO, B_WRIT, B_NO };
typedef struct { u8 rate, heat, dmg, spd, life, sfx; } gun_t;
static const gun_t guns[6] = { { 13, 3, 4, 66, 30, SFX_NAIL }, { 28, 8, 3, 62, 13, SFX_SCAT }, { 6, 2, 2, 74, 24, SFX_STITCH }, { 36, 11, 13, 116, 22, SFX_LANCE }, { 38, 9, 11, 44, 34, SFX_LOB }, { 17, 5, 4, 56, 34, SFX_ARC } };
static const u8 dir_of[16] = { NONE, 0, 4, NONE, 6, 7, 5, 6, 2, 1, 3, 2, NONE, 0, 4, NONE };       /* pad bits: right 1, left 2, up 4, down 8 -> 0 east .. 2 south .. 6 north */
static const u8 face_aim[4] = { 2, 6, 4, 0 };
static const i8 d8x[8] = { 1, 1, 0, -1, -1, -1, 0, 1 }, d8y[8] = { 0, 1, 1, 1, 0, -1, -1, -1 };

void pl_recalc(void) BANKED { d_pow = 8+(g.lv >> 1)+(CHIP(CH_SHARP) ? 2 : 0)+(CHIP(CH_EDGE) && g.hp <= (g.hpmax >> 2) ? 5 : 0); d_guard = CHIP(CH_PLATE) ? 1 : 0; }
void pl_reset(void) BANKED { u8 i; p_z = p_vz = 0; p_vx = p_vy = 0; p_st = PS_WALK; p_t = 0; p_inv = 40; p_base = 0; p_fire = 0; p_near = 0; hs = 0; p_heat = 0; p_over = 0; p_cold = 0; p_slow = 0; p_gnd = 1; cd = tcd = 0; echo_t = 0; k_vx = k_vy = 0; fr_now = NONE; p_hold = 0; jbuf = 0; for (i = 0; i < MAXB; i++) b_t[i] = 0; for (i = 0; i < 6; i++) fz_n[i] = 0; p_aim = face_aim[p_dir]; }
void pl_heal(u8 n) BANKED { if (HAT(H_NURSE)) n <<= 1; g.hp += n; if (g.hp > g.hpmax) g.hp = g.hpmax; hud_dirty = 1; pl_recalc(); }
/* that would have been the end, but something says otherwise */
static u8 spared(void) {
  if (CHIP(CH_SECOND) && !(p_hold & 128)) { p_hold |= 128; g.hp = 1; toast("SECOND WIND!"); return 1; }
  if (nk[NK_LAST]) { nk[NK_LAST]--; g.hp = g.hpmax >> 1; nerve = NERVE; toast("NOT YET."); sfx(SFX_GET); return 1; }
  return 0;
}
void pl_hurt(u8 dmg, u16 fx_, u16 fy_) BANKED {
  u8 a;
  if (p_inv || p_st == PS_DEAD || p_st == PS_DASH || p_st == PS_FALL || god) return;
  if (d_guard && dmg > 1) dmg -= (dmg+2) >> 2;
  if (CHIP(CH_GLASS)) dmg <<= 1;
  if (g.opt & 4) dmg = (dmg+1) >> 1;
  if (nk[NK_COAT]) dmg = dmg > nk[NK_COAT] ? dmg-nk[NK_COAT] : 1;
  if (nk[NK_SPITE]) nq = 1;
  if (dmg >= g.hp) {
    if (!spared()) { g.hp = 0; p_st = PS_DEAD; p_t = 0; sfx(SFX_DIE); music(0); hud_dirty = 1; return; }
  } else g.hp -= dmg;
  if (!CHIP(CH_STEADY)) nerve >>= 1; sfx(SFX_HURT); shake = 8; hitstop = 3; p_inv = CHIP(CH_CALM) ? 110 : 64; hud_dirty = 1; hs = 0;
  a = angle((i8)((i16)(p_x-fx_) >> 5), (i8)((i16)(p_y-fy_) >> 5)); k_vx = COS(a) >> 1; k_vy = SIN(a) >> 1; p_st = PS_HURT; p_t = side ? 14 : 9; if (side) { p_vy = -34; p_gnd = 0; }
  pl_recalc();
}
static void vent(void) { p_heat = 0; p_over = 0; p_cold = CHIP(CH_COLD) ? 5 : 3; nerve_add(2); }

/* ---------------------------------------------------------------- walls */
static u8 stop(u16 x, u16 y) {
  u8 k = kind_at(x, y), f = kfl[k];
  if (f & F_SOLID) { if (k == K_GLASS && p_st == PS_DASH) return 0; return k; }
  if ((f & F_LOW) && p_z < 96) return k;
  if (k == K_LEDGE) return k;
  return 0;
}
static void bump(u8 k, u16 x, u16 y) {
  u8 cx = HI(x), cy = HI(y);
  if (p_st != PS_WALK) return;
  if (k == K_LOCK) { u8 d = M.dng == NONE ? 9 : M.dng; if (g.keys[d]) { g.keys[d]--; sfx(SFX_UNLOCK); cell_break(cx, cy); hud_dirty = 1; } else if (!toast_t) toast("LOCKED. FIND A KEY."); }
  else if (k == K_BIGLOCK) { if (g.big & bit8[M.dng & 7] || (M.dng == 8 && (g.trams & 128))) { sfx(SFX_UNLOCK); cell_break(cx, cy); } else if (!toast_t) toast("A CONSENT SEAL."); }
  else if (k == K_BLOCK) { if (++push_t > 16) { push_t = 0; cell_push(cx, cy, p_dir); } wt = 2; }
  else if (k == K_LEDGE && p_dir == 0 && p_vy > 0 && p_z <= 0) { p_st = PS_AUTO; p_t = 26; p_vz = 30; p_z = 1; p_vx = 0; p_vy = 21; sfx(SFX_JUMP); }
}
#define BW 80      /* half width of the feet, 5 px */
static void move_x(i8 v) {
  u16 nx = p_x+v, e = v > 0 ? nx+BW : nx-BW; u8 a = stop(e, p_y-48), b = stop(e, p_y+40);
  if (!a && !b) { p_x = nx; return; }
  if (!a && p_vy == 0) p_y -= 12; else if (!b && p_vy == 0) p_y += 12;      /* slide round a corner */
  else { p_x = v > 0 ? (e & 0xFF00)-BW-1 : (e | 0xFF)+BW+1; if (a) bump(a, e, p_y-48); else bump(b, e, p_y+40); }
}
static void move_y(i8 v) {
  u16 ny = p_y+v, e = v > 0 ? ny+48 : ny-56; u8 a = stop(p_x-BW, e), b = stop(p_x+BW, e);
  if (!a && !b) { p_y = ny; return; }
  if (!a && p_vx == 0) p_x -= 12; else if (!b && p_vx == 0) p_x += 12;
  else { p_y = v > 0 ? (e & 0xFF00)-49 : (e | 0xFF)+57; if (a) bump(a, p_x-BW, e); else bump(b, p_x+BW, e); }
}
static u8 low_under(void) { return ((kfl[kind_at(p_x-BW, p_y-40)] | kfl[kind_at(p_x+BW, p_y-40)] | kfl[kind_at(p_x-BW, p_y+40)] | kfl[kind_at(p_x+BW, p_y+40)]) & F_LOW) && kind_at(p_x, p_y) != K_LEDGE; }

/* ---------------------------------------------------------------- shooting */
static u8 snap(u8 a, u8 x, u8 y) {      /* bend a shot by up to two steps toward something in front of the barrel */
  u8 i, best = a, bd = 255, d, q; i8 dx, dy, df;
  for (i = 0; i < MAXE; i++) { if (e_sx[i] == NONE || !EN(i)->type || ((EN(i)->fl & (EF_OBJ | EF_ALLY)) && !(EN(i)->type == E_SWITCH && (!EN(i)->st || EN(i)->a)))) continue;
    dx = (i8)((e_sx[i]-x) >> 1); if (e_sx[i] < x) dx = -(i8)((x-e_sx[i]) >> 1); dy = e_sy[i] < y ? -(i8)((y-e_sy[i]) >> 1) : (i8)((e_sy[i]-y) >> 1);
    q = angle(dx, dy); df = (i8)(q-a) & 31; if (df > 16) df -= 32; if (df > 2 || df < -2) continue;
    d = (dx < 0 ? -dx : dx)+(dy < 0 ? -dy : dy); if (d < bd) { bd = d; best = q; } }
  return best;
}
static void bullet(u8 k, u8 ang, u8 spd, u8 dmg, u8 life) {
  u8 i; for (i = 0; i < MAXB; i++) if (!b_t[i]) {
    b_k[i] = k; b_t[i] = life; b_dmg[i] = dmg; b_hit[i] = NONE; b_vx[i] = (i8)((i16)COS(ang)*spd >> 6); b_vy[i] = (i8)((i16)SIN(ang)*spd >> 6);
    b_x[i] = p_x+(COS(ang) << 1); b_y[i] = p_y-(side ? 144 : 72)+(SIN(ang) << 1)-(p_z > 0 ? p_z : 0); b_vz[i] = 20; b_z[i] = 0; return; }
}
/* a shot of theirs that was sent back */
void pl_bat(u16 x, u16 y, u8 a) BANKED {
  u8 i, j = 0; for (i = 0; i < MAXB; i++) if (!b_t[i]) { j = i; break; }
  b_k[j] = B_NO; b_t[j] = 60; b_dmg[j] = (u8)((u16)12*d_pow >> 3); b_hit[j] = NONE; b_vx[j] = (i8)((i16)COS(a)*84 >> 6); b_vy[j] = (i8)((i16)SIN(a)*84 >> 6); b_x[j] = x; b_y[j] = y; b_vz[j] = 0; b_z[j] = 0;
}
void pl_fire(void) BANKED {
  const gun_t *q = &guns[g.gun]; u16 d; u8 a, lv = g.gunlv[g.gun], h; i8 k;
  if (cd) return;
  if (p_over) { if (joyp & J_B) sfx(SFX_DRY); return; }
  cd = q->rate; if (CHIP(CH_QUICK) && cd > 4) cd -= cd >> 2; for (h = nk[NK_FAST]; h; h--) if (cd > 4) cd -= cd >> 2;
  d = (u16)q->dmg*d_pow >> 3; if (lv > 1) d += (d >> 2)+1; if (lv > 2) d += (d >> 2)+1; if (CHIP(CH_GLASS)) d <<= 1; for (h = nk[NK_HOT]; h; h--) d += (d >> 2)+1;
  if (p_cold) { d <<= 1; if (d > 240) d = 240; p_cold--; h = 0; } else { if (d > 240) d = 240; h = q->heat; if (lv > 2) h -= h >> 2; if (CHIP(CH_VENT)) h -= (h+2) >> 2; if (nk[NK_COLD]) h -= nk[NK_COLD] > 1 ? h >> 1 : (h+1) >> 2; }
  p_heat += h; heat_d = 36; if (p_heat >= g.heatmax) { p_heat = g.heatmax; p_over = CHIP(CH_COOL) ? 60 : 100; sfx(SFX_STEAM); fx(FX_PUFF, p_x, p_y-200); if (CHIP(CH_BURST)) { for (k = 0; k < 8; k++) bullet(B_PELLET, k << 2, 60, d+2, 12); } }
  p_fire = 22; hud_dirty = 1; a = snap(p_aim << 2, p_sx, p_sy); sfx(q->sfx);
  if (g.gun == 1) { bullet(B_PELLET, a, q->spd, d, q->life); bullet(B_PELLET, (a+2) & 31, q->spd, d, q->life); bullet(B_PELLET, (a+30) & 31, q->spd, d, q->life); if (lv > 1) { bullet(B_PELLET, (a+4) & 31, q->spd-8, d, q->life); bullet(B_PELLET, (a+28) & 31, q->spd-8, d, q->life); } }
  else if (g.gun == 2) bullet(B_STITCH, (a+(rnd() & 1)+31+(rnd() & 1)) & 31, q->spd, d, q->life);
  else bullet(g.gun, a, q->spd, d, q->life);
  if (nk[NK_BACK] || CHIP(CH_BEHIND)) { bullet(B_PELLET, (a+16) & 31, 62, (d+1) >> 1, 12); if (nk[NK_BACK] > 1) { bullet(B_PELLET, (a+8) & 31, 62, (d+1) >> 1, 12); bullet(B_PELLET, (a+24) & 31, 62, (d+1) >> 1, 12); } }
  if (!side && !(p_z > 0)) { if (d8x[p_aim]) k_vx = -d8x[p_aim]*((g.gun & 1) ? 10 : 4); if (d8y[p_aim]) k_vy = -d8y[p_aim]*((g.gun & 1) ? 10 : 4); }
}
static void blast(u16 x, u16 y, u8 r, u8 dmg) {
  u8 i, sx = (u8)((x >> 4)-camx), sy = (u8)((y >> 4)-camy), dx, dy; fx(FX_BOOM, x, y); sfx(SFX_BOOM); shake = 10;
  for (i = 0; i < MAXE; i++) { if (!EN(i)->type || e_sx[i] == NONE) continue; dx = e_sx[i] > sx ? e_sx[i]-sx : sx-e_sx[i]; dy = e_sy[i] > sy ? e_sy[i]-sy : sy-e_sy[i]; if (dx < r && dy < r) e_hit(i, dmg, 2); }
}
void pl_blast(u16 x, u16 y, u8 r, u8 dmg) BANKED {
  u8 cx, cy; blast(x, y, r, dmg);
  for (cy = HI(y-(u16)(r << 3)); cy <= HI(y+(u16)(r << 3)); cy++) for (cx = HI(x-(u16)(r << 3)); cx <= HI(x+(u16)(r << 3)); cx++) { u8 k = mkind[cell_at(cx, cy)]; if (k == K_CRACK || k == K_CRATE || k == K_GRASS || k == K_BRICK) cell_break(cx, cy); }
}
static void freeze(u8 cx, u8 cy) {
  u8 m = 0, j; for (j = 0; j < 6; j++) { if (!fz_n[j]) break; if (fz_n[j] < fz_n[m] || (fz_x[m] == HI(p_x) && fz_n[m] < 240)) m = j; }
  if (j == 6) { j = m; set_cell(fz_x[j], fz_y[j], fz_m[j]); }      /* six at a time: the oldest melts to make room */
  m = cell_at(cx, cy); fz_x[j] = cx; fz_y[j] = cy; fz_m[j] = m; cell_break(cx, cy); fz_n[j] = 250; sfx(SFX_ICE);
}
/* a shot that comes down on the water goes on along the top of it */
static void slide(u8 i, u8 cy) { b_y[i] = q_y = ((u16)cy << 8)-40; b_vy[i] = 0; b_vx[i] = p_dir == 3 ? 52 : -52; if (b_t[i] < 24) b_t[i] = 24; }
/* seen from the side, snow skims along the water: it freezes the surface up to two cells below it, so facing a pool and using the tool is enough */
static void skim(u8 i) {
  u8 cx = HI(q_x), cy = HI(q_y), n, k; for (n = 0; n < 3; n++, cy++) { k = mkind[cell_at(cx, cy)]; if (k == K_WATER) { freeze(cx, cy); if (n < 2 && b_vy[i] > 0) slide(i, cy); return; } if (kfl[k] & F_SIDE) return; }
}
/* what a player's shot does to the scenery. Returns 1 when the shot is used up */
static u8 hit_cell(u8 i, u8 k) {
  u8 cx = HI(b_x[i]), cy = HI(b_y[i]), b = b_k[i]; u8 f = kfl[k];
  if (b == B_FLARE && (k == K_WEB || k == K_GRASS)) { cell_break(cx, cy); fx(FX_BOOM, b_x[i], b_y[i]); sfx(SFX_FIRE); return k == K_WEB; }
  if (b == B_WRIT && k == K_SCAN) { cell_break(cx, cy); sfx(SFX_STAMP); return 1; }
  if (b == B_CRYO && k == K_WATER) {
    freeze(cx, cy); if (side) slide(i, cy);
    return 0;
  }
  if (b == B_LOB && !side) return (f & F_SOLID) != 0;
  if (k == K_CRATE || (k == K_GRASS && b != B_CRYO && b != B_WRIT)) { cell_break(cx, cy); fx(k == K_GRASS ? FX_LEAF : FX_PUFF, b_x[i], b_y[i]); sfx(SFX_BREAK); if ((rnd() & 3) == 0 || (CHIP(CH_LUCK) && (rnd() & 1))) drop(((u16)cx << 8)+128, ((u16)cy << 8)+160); return k == K_CRATE; }
  return (f & F_SHOT) || (side && (f & F_SIDE));
}
static const u8 b_tile[10] = { T_NAIL, T_PELLET, T_PELLET, T_LANCE, T_LOBB, T_ARCB, T_FIRE, T_ICEB, T_WRITB, T_SHOT }, b_att[10] = { 6, 6, 6, 4, 3, 5, 6, 4, 6, 4 };
/* moves, collides and draws every shot of the player's */
void pl_shots(void) BANKED {
  static u8 i, j, k, x, y, n, foot, id[MAXE], wd[MAXE], ht[MAXE]; u8 r, t, a; ent_t *e;
  n = NONE; foot = side ? 0 : 48;
  for (i = 0; i != MAXB; i++) {
    if (!b_t[i]) continue;
    if (n == NONE) for (n = 0, e = en, j = 0; j != MAXE; j++, e++) {      /* who can be hit at all: worked out once, and only while something is flying */
      if (e_sx[j] == NONE || !(t = e->type)) continue; a = e->fl; if ((a & (EF_OBJ | EF_ALLY)) && t != E_LAMP && t != E_SWITCH) continue;
      id[n] = j; wd[n] = e->w+3; ht[n] = (a & EF_BOSS) ? e->w+4 : 10; n++; }
    k = b_k[i]; if (!b_step(i)) { if (k == B_LOB && !q_t) pl_blast(b_x[i], b_y[i], 22, b_dmg[i]); b_t[i] = 0; continue; }
    if (k == B_LOB) { if (side) { if (q_vy < 90) b_vy[i] = q_vy+3; } else { b_z[i] += b_vz[i] >> 3; b_vz[i]--; } if (!q_t) { pl_blast(q_x, q_y, 22, b_dmg[i]); continue; } }
    else if (k == B_FLARE && dark) lit = lit ? lit : 1;
    if (!q_t) continue;
    x = q_sx-8; y = q_sy-8;
    if (side && k == B_CRYO) skim(i);
    r = kind_at(q_x, q_y+foot); if (r && hit_cell(i, r)) { b_t[i] = 0; if (k == B_LOB) pl_blast(q_x, q_y, 22, b_dmg[i]); else fx(FX_SPARK, q_x, q_y); continue; }
    if ((k == B_ARC || k == B_NO) && !(q_t & 3)) { u8 bd = 90, d, m = NONE; for (e = en, j = 0; j < MAXE; j++, e++) if (e_sx[j] != NONE && e->type && (!(e->fl & (EF_OBJ | EF_ALLY)) || (e->type == E_SWITCH && !e->st)) && b_hit[i] != j) { d = (e_sx[j] > x ? e_sx[j]-x : x-e_sx[j]); if (d < bd) { u8 d2 = e_sy[j] > y ? e_sy[j]-y : y-e_sy[j]; if (d2+d < bd) { bd = d+d2; m = j; } } } if (m != NONE) { a = angle((i8)((i16)(e_sx[m]-x) >> 1), (i8)((i16)(e_sy[m]-6-y) >> 1)); b_vx[i] = (b_vx[i]+(COS(a) >> 1)) >> 1; b_vy[i] = (b_vy[i]+(SIN(a) >> 1)) >> 1; if (bd > 60) { b_vx[i] += b_vx[i] >> 1; b_vy[i] += b_vy[i] >> 1; } } }
    for (r = 0; r != n; r++) {
      j = id[r]; a = wd[r]; if ((u8)(e_sx[j]-x+a) > (u8)(a << 1)) continue;
      a = ht[r]; if ((u8)(e_sy[j]-6-y+a) > (u8)(a << 1)) continue;
      if (b_hit[i] == j || !EN(j)->type) continue;
      if (k == B_LOB) { b_t[i] = 1; break; }
      if (k == B_CRYO) e_hit(j, 2, 4); else if (k == B_FLARE) e_hit(j, 6+(g.lv >> 2), 3); else if (k == B_WRIT) e_hit(j, 0, 6); else e_hit(j, b_dmg[i], k == B_NO ? 8 : 0);
      if (k == B_LANCE || k == B_ARC || (CHIP(CH_PIERCE) && k <= B_STITCH)) { b_hit[i] = j; if (k == B_ARC) { b_dmg[i] = b_dmg[i]-(b_dmg[i] >> 2); } } else b_t[i] = 0;
      break;
    }
    if (!b_t[i]) continue;
    t = b_tile[k]; a = b_att[k];
    if (k == B_NAIL || k == B_LANCE) { u8 ax = q_vx < 0 ? -q_vx : q_vx, ay = q_vy < 0 ? -q_vy : q_vy; if (ay > (u8)(ax << 1)) t += 4; else if (ax <= (u8)(ay << 1)) { t += 2; if ((q_vx ^ q_vy) & 0x80) a |= 0x40; } }
    else if ((k == B_ARC || k == B_FLARE || k == B_NO) && (q_t & 4)) t += 2;      /* these two have a second picture */
    put1(q_sx-4, k == B_LOB ? q_sy-b_z[i] : q_sy, t, a);
  }
}

/* ---------------------------------------------------------------- tools */
static u8 bombs(void) { u8 i, n = 0; for (i = 0; i < MAXE; i++) if (EN(i)->type == E_BOMB) n++; return n; }
void pl_tool(void) BANKED {
  u8 t = g.tool, a = p_aim << 2, i;
  if (t == NONE || tcd) return;
  if (joy & 15) { i = dir_of[joy & 15]; if (i != NONE && !(joy & J_B)) { a = i << 2; p_aim = i; } }
  switch (t) {
    case T_TETHER: if (hs) return; hs = 1; hk = 0; hd = side ? ((p_aim & 1) ? (p_aim == 5 || p_aim == 3 ? 5 : 7) : p_aim) : (p_aim & 6); if (side && p_aim == 2) hd = p_dir == 3 ? 0 : 4; hvx = d8x[hd]*56; hvy = d8y[hd]*56; tcd = 10; p_t = 0; if (side && hook_aim()) { hs = 2; p_st = PS_HOOK; sfx(SFX_CLANK); break; } hx = p_x; hy = p_y-(side ? 144 : 64); he = NONE; if (!side) { p_st = PS_HOOK; p_t = 0; } else { p_st = PS_HOOK; p_t = 0; } sfx(SFX_HOOK); tcd = 10; break;
    case T_FLARE: bullet(B_FLARE, a, 46, 6, 34); tcd = 24; p_fire = 14; sfx(SFX_FIRE); if (dark) lit = 120; break;
    case T_CHARGE: if (bombs() > 1) return; i = e_spawn(E_BOMB, p_x, side ? p_y : p_y+16, 0); if (i != NONE) { EN(i)->t = 80; EN(i)->z = p_z > 0 ? p_z : 0; if (side && (joy & J_UP)) { EN(i)->vy = -60; EN(i)->vx = p_dir == 3 ? 20 : -20; } } tcd = 20; sfx(SFX_PUSH); break;
    case T_CRYO: bullet(B_CRYO, a, 52, 2, 30); tcd = 16; p_fire = 14; sfx(SFX_ICE); break;
    case T_GLIDE: toast("HOLD A IN THE AIR."); tcd = 60; break;
    case T_ECHO: for (i = 0; i < MAXE; i++) if (EN(i)->type == E_ECHO) EN(i)->type = 0; i = e_spawn(E_ECHO, p_x, p_y, 0); if (i != NONE) { EN(i)->t2 = 250; EN(i)->dir = p_dir; } echo_t = 250; echo_x = HI(p_x); echo_y = HI(p_y); tcd = 30; sfx(SFX_ECHO); break;
    case T_DASH: if (p_st != PS_WALK) return; p_st = PS_DASH; p_t = CHIP(CH_STRIDE) ? 15 : 12; dash_n = a; dash_in = 0; tcd = 34; sfx(SFX_DASH); break;
    case T_WRIT: bullet(B_WRIT, a, 60, 0, 34); tcd = 40; p_fire = 14; sfx(SFX_STAMP); break;
  }
}
/* the tether flies out, grabs, and pulls */
static void hook(void) {
  u8 i, k, n; i16 dx, dy; u8 px, py;
  if (hs == 1) {
    for (n = 0; n < 2; n++) {
      hx += hvx; hy += hvy; hk++;
      k = kind_at(hx, hy+(side ? 0 : 32));
      if (k == K_POST && !(HI(hx) == HI(p_x) && HI(hy+(side ? 0 : 32)) == HI(p_y-(side ? 144 : 32)))) { hs = 2; hx = (hx & 0xFF00)+128; hy = (hy+(side ? 0 : 32) & 0xFF00)+(side ? 128 : 96); sfx(SFX_CLANK); return; }
      if (kfl[k] & (side ? F_SIDE : F_SOLID)) { hs = 3; sfx(SFX_TINK); return; }
      px = (u8)((hx >> 4)-camx); py = (u8)((hy >> 4)-camy);
      for (i = 0; i < MAXE; i++) if (EN(i)->type && e_sx[i] != NONE && (u8)(e_sx[i]-px+9) < 18 && (u8)(e_sy[i]-5-py+9) < 18) {
        if (EN(i)->type == E_SWITCH) { e_hit(i, 1, 0); hs = 3; return; }
        if (EN(i)->fl & EF_BOSS) { e_hit(i, 1, 7); hs = 3; return; }
        if (EN(i)->type >= E_ITEM0 && EN(i)->type <= E_ITEMZ) { he = i; hs = 3; return; }
        if (!(EN(i)->fl & (EF_OBJ | EF_ALLY))) { EN(i)->fl &= ~EF_SHIELD; EN(i)->stun = 50; e_hit(i, 1, 7); he = i; hs = 3; sfx(SFX_CLANK); return; }
      }
      if (hk > (CHIP(CH_REACH) ? 30 : 22)) { hs = 3; return; }
    }
  } else if (hs == 2) {
    dx = (i16)(hx-p_x); dy = (i16)(hy-(p_y-(side ? 144 : 0)));
    n = side ? 200 : 8;      /* from above Wren is carried right onto the post */
    if (dx > -(i16)n && dx < (i16)n && dy > -(i16)n && dy < (i16)n) { hs = 0; p_st = PS_WALK; p_gnd = 0; p_vy = side ? -PH_POP : 0; p_vx = 0; tugged = 1; if (side && (joy & (J_LEFT | J_RIGHT))) { p_vx = (joy & J_RIGHT) ? PH_RUN : -PH_RUN; run_t = PH_RUNUP; }      /* whoever keeps holding a direction keeps the swing */
      if (!side) { p_z = 160; p_vz = 10; p_vy = 0; } return; }
    p_x += dx > 60 ? 60 : dx < -60 ? -60 : dx; p_y += dy > 60 ? 60 : dy < -60 ? -60 : dy; if (++p_t > 60) { hs = 0; p_st = PS_WALK; } p_z = side ? 0 : 32;
  } else {
    hk -= 3; hx -= ((i16)hvx*11) >> 2; hy -= ((i16)hvy*11) >> 2;
    if (he != NONE && EN(he)->type) { EN(he)->x = hx; EN(he)->y = hy+64; }
    if (hk <= 3) { hs = 0; he = NONE; p_st = PS_WALK; }
  }
}
void pl_common(void) BANKED {      /* timers every view shares; runs first */
  u8 i;
  no_tick();
  if (p_inv) p_inv--; if (cd) cd--; if (tcd) tcd--; if (p_fire && !(joy & J_B)) p_fire--; if (echo_t) echo_t--; if (toast_t) { if (!--toast_t) hud_dirty = 2; }
  if (p_slow) p_slow--;
  if (lit > 1 && lit < 250 && !(tick & 1)) { if (!--lit) lit = 0; } else if (lit == 1) lit = 0;
  if (p_over) { if (!--p_over) { p_heat = 0; hud_dirty = 1; sfx(SFX_READY); } else if ((p_over & 15) == 0) { fx(FX_PUFF, p_x, p_y-220); hud_dirty = 1; } }
  else if (heat_d) heat_d--; else if (p_heat && !(tick & (CHIP(CH_COOL) ? 1 : 3))) { p_heat--; hud_dirty = 1; }
  if (CHIP(CH_MEND) && !(ticks & 511)) pl_heal(1);
  for (i = 0; i < 6; i++) if (fz_n[i] && !(tick & 1) && !--fz_n[i]) { if (HI(p_x) == fz_x[i] && HI(p_y) == fz_y[i]) fz_n[i] = 10; else set_cell(fz_x[i], fz_y[i], fz_m[i]); }
  if (joyp & J_SELECT) sel_t = 1;
  if (sel_t) { if (joy & J_SELECT) { if (++sel_t > 16) { sel_t = 0; toolpick(); } } else { sel_t = 0; if (p_st == PS_WALK && !FLYING) pl_tool(); } }
}
void pl_hook(void) BANKED { hook(); }
void pl_vent(void) BANKED { vent(); }

/* ---------------------------------------------------------------- walking, seen from above */
static void respawn(void) { p_x = safe_x; p_y = safe_y; p_z = 0; p_vz = 0; p_st = PS_WALK; p_inv = 0; p_vx = p_vy = 0; if (HAT(H_FROG)) { p_inv = 70; sfx(SFX_FROG); } else if (g.hp > 2) { u8 s = d_guard; d_guard = 0; g.hp -= 2; d_guard = s; p_inv = 70; sfx(SFX_HURT); hud_dirty = 1; } else { p_inv = 0; if (god) p_inv = 60; else if (spared()) p_inv = 70; else { g.hp = 0; p_st = PS_DEAD; p_t = 0; sfx(SFX_DIE); music(0); } hud_dirty = 1; } }
static void stomps(void) {
  u8 i, dx, dy;
  for (i = 0; i < MAXE; i++) {
    if (!EN(i)->type || e_sx[i] == NONE || (EN(i)->fl & (EF_OBJ | EF_ALLY))) continue;
    dx = e_sx[i] > p_sx ? e_sx[i]-p_sx : p_sx-e_sx[i]; dy = (u8)(p_sy+(EN(i)->z > 0 ? 0 : 0)); { u8 ey = (u8)((EN(i)->y >> 4)-camy); dy = ey > p_sy ? ey-p_sy : p_sy-ey; }
    if (dx > EN(i)->w+6 || dy > EN(i)->w+5 || p_z > (EN(i)->z > 0 ? EN(i)->z : 0)+230) continue;
    if (EN(i)->fl & EF_NOSTOMP) { pl_hurt(EN(i)->dmg, EN(i)->x, EN(i)->y); return; }
    dx = 3+(g.lv >> 2)+(CHIP(CH_BOOTS) ? 4 : 0); if (nk[NK_BOOT]) dx <<= nk[NK_BOOT]; if (!boot(i)) e_hit(i, dx, 1); p_vz = (joy & J_A) ? 38 : 28; if (HAT(H_PAPER)) p_vz += 9; vent(); hitstop = 4; hopped(p_x, p_y-(u16)p_z-160); fx(FX_STAR, p_x, p_y-(u16)p_z); if (CHIP(CH_QUAKE)) pl_blast(p_x, p_y, 26, 4+(g.lv >> 1)); return;
  }
}
void pl_update(void) BANKED {
  u8 d, k, sp; i8 ax = 0, ay = 0;
  pl_common(); if (p_st != PS_WALK) push_t = 0; if (wt) wt--; else push_t = 0;
  if (jbuf) jbuf--;
  p_sx = (u8)((p_x >> 4)-camx); p_sy = (u8)((p_y >> 4)-camy);
  switch (p_st) {
    case PS_DEAD: p_t++; return;
    case PS_FALL: if (++p_t > 26) respawn(); return;
    case PS_HOOK: hook(); return;
    case PS_DASH: { u16 ox = p_x, oy = p_y; i8 vx = (i8)(COS(dash_n)*9 >> 3), vy = (i8)(SIN(dash_n)*9 >> 3); p_vx = vx; p_vy = vy; p_z = 16; if (vx) move_x(vx); if (vy) move_y(vy); if (!(p_t & 3)) fx(FX_PUFF, p_x, p_y-60); k = kind_at(p_x, p_y);
      /* one pane to a dash: it ends just behind the glass, or comes back out if there is no room there */
      if (k == K_GLASS) { dash_in = 1; if (ox == p_x && oy == p_y) dash_n = (dash_n+16) & 31; } else if (dash_in) { dash_in = 0; p_t = DASH_OUT; }
      if (!--p_t) { if (k == K_GLASS) { p_t = 1; } else { p_st = PS_WALK; p_z = 0; } }
      for (k = 0; k < MAXE; k++) if (EN(k)->type && e_sx[k] != NONE && !(EN(k)->fl & (EF_OBJ | EF_ALLY)) && EN(k)->kn != 99 && (u8)(e_sx[k]-p_sx+12) < 24 && (u8)(e_sy[k]-p_sy+12) < 24) { e_hit(k, 5+(g.lv >> 1), 5); } return; }
    case PS_AUTO: { u8 z = 0; p_y += p_vy; p_z += p_vz; p_vz -= 2; if (p_z <= 0 && !stop(p_x, p_y)) z = 1; if (p_z < 0) p_z = 0; if (z || !--p_t) { p_st = PS_WALK; p_z = 0; p_vz = 0; if (kfl[kind_at(p_x, p_y)] & F_SOLID) { p_x = safe_x; p_y = safe_y; } } return; }
  }
  if (p_st == PS_HURT) { if (k_vx) move_x(k_vx); if (k_vy) move_y(k_vy); if (!--p_t) { p_st = PS_WALK; k_vx = k_vy = 0; } }
  else {
    d = dir_of[joy & 15]; sp = p_slow ? 10 : CHIP(CH_BOOTSP) ? 24 : 20; if (HAT(H_BUNNY)) sp += 4;
    if (d != NONE) {
      if (d & 1) sp = sp-(sp >> 2)-(sp > 20 ? 1 : 0); ax = d8x[d]*sp; ay = d8y[d]*sp;
      if (!(joy & J_B) && !p_fire) { if (!(d & 1)) p_dir = d == 0 ? 3 : d == 2 ? 0 : d == 4 ? 2 : 1; else if (d8x[d] > 0 ? p_dir == 2 : p_dir == 3) p_dir ^= 1; else if (d8y[d] > 0 ? p_dir == 1 : p_dir == 0) p_dir ^= 1; p_aim = d; }
      if (++low_t >= 7) { low_t = 0; p_walk = (p_walk+1) & 3; }
    } else { p_walk = 0; low_t = 5; if (!(joy & J_B) && !p_fire) p_aim = face_aim[p_dir]; }
    if (joyp & J_B) { p_aim = d != NONE ? d : face_aim[p_dir]; k = p_aim; p_dir = (k == 2 || k == 1 || k == 3) ? 0 : (k >= 5 && k <= 7) ? 1 : k == 0 ? 3 : 2; if ((k & 1) && ax) p_dir = d8x[k] > 0 ? 3 : 2; }
    if (joy & J_B) pl_fire();
    k = kind_at(p_x, p_y);
    if (p_z <= 0 && k == K_ICE) { p_vx += (ax-p_vx) >> 4; p_vy += (ay-p_vy) >> 4; if (ax && p_vx == 0) p_vx = ax > 0 ? 1 : -1; if (ay && p_vy == 0) p_vy = ay > 0 ? 1 : -1; } else { p_vx = ax; p_vy = ay; }
    ax = p_vx+k_vx; ay = p_vy+k_vy; if (k_vx) k_vx -= k_vx > 0 ? 1 : -1; if (k_vy) k_vy -= k_vy > 0 ? 1 : -1;
    if (p_z <= 0) { if (k == K_CONVL) ax -= 10; else if (k == K_CONVR) ax += 10; else if (k == K_CONVU) ay -= 10; else if (k == K_CONVD) ay += 10; }
    if (ax) move_x(ax); if (ay) move_y(ay);
  }
  /* height */
  if (joyp & J_A) jbuf = 6;
  p_base = low_under() && (p_z >= 96 || p_base) ? 1 : 0;
  if (p_z > 0 || p_vz > 0) {
    if (p_vz > 14 && !(joy & J_A)) p_vz = 14;
    p_vz -= 2; if (HAS(T_GLIDE) && (joy & J_A) && p_vz < -5) p_vz = -5;
    p_z += p_vz; k = p_base ? 128 : 0;
    if (p_vz < 0 && p_z < 260) stomps();
    if (p_vz <= 0 && p_z <= k) { hop_n = 0; p_z = k; p_vz = 0; p_base = k != 0; if (!k) { p_z = 0; if (CHIP(CH_QUAKE) == 0) fx(FX_PUFF, p_x, p_y); } }
  }
  if (p_vz == 0 && (p_z == 0 || p_z == 128)) {
    if (p_z == 128 && !low_under()) { p_vz = -2; p_z = 127; p_base = 0; }
    else if (jbuf && p_st == PS_WALK) { jbuf = 0; if (p_near && p_z == 0) p_hold |= 1; else { p_vz = 36; p_z += 1; sfx(SFX_JUMP); } }
    else if (p_z == 0) {
      k = kind_at(p_x, p_y);
      if (kfl[k] & F_HOLE) { p_st = PS_FALL; p_t = 0; sfx(k == K_WATER ? SFX_SPLASH : SFX_FALL); if (k == K_WATER) { fx(FX_SPLASH, p_x, p_y); p_t = 10; } return; }
      if (k == K_HAZ) pl_hurt(3, p_x+p_vx, p_y+p_vy);
      else if (k == K_SPRING) { p_vz = 58; p_z = 1; sfx(SFX_SPRING); }
      else if (k <= K_FLOOR && !(tick & 7) && !low_under() && p_st == PS_WALK && stop(p_x-BW, p_y-48) == 0 && !(kfl[kind_at(p_x-120, p_y)] & F_HOLE) && !(kfl[kind_at(p_x+120, p_y)] & F_HOLE) && !(kfl[kind_at(p_x, p_y-120)] & F_HOLE) && !(kfl[kind_at(p_x, p_y+120)] & F_HOLE)) { safe_x = p_x; safe_y = p_y; }
    }
  }
}
