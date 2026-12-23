/* Machines that mean you well: what they do, how they get hit, and what they shoot. */
#pragma bank 4
#include "game.h"
u8 s_t[MAXS], s_k[MAXS]; u16 s_x[MAXS], s_y[MAXS]; i8 s_vx[MAXS], s_vy[MAXS]; void slide(void) BANKED; u8 kicked(void) BANKED;
u16 boss_hp, boss_max; u8 boss_i, alert_t, hush /* the way out stays shut until the beaten one has spoken */; static u8 start;
static u16 tx, ty; __at(0xC0CA) u8 e_tr[MAXE];
/* shot kinds */
enum { S_ROUND, S_NEEDLE, S_GAS, S_LOB, S_FLAME, S_NOTE };

u8 e_spawn(u8 type, u16 x, u16 y, u8 a) BANKED {
  u8 i; ent_t *e = en; etype_t t; u16 hp;
  for (i = 0; i < MAXE; i++, e++) if (!e->type && !(i == cur_e && E.type)) {
    far_copy(BANK_TAB, &etab[type], &t, sizeof(t)); memset(e, 0, 32);
    e->type = type; e->x = x; e->y = y; e->a = a; e->src = NONE; e->ai = t.ai; e->fl = t.fl; e->w = t.w; e->dmg = t.dmg; e->xp = t.xp; e->att = t.att; e->cool = 30+(rnd() & 63);
    hp = t.hp; if (!(t.fl & EF_OBJ)) { hp += (hp*M.lvl) >> 2; e->dmg += (u8)(M.lvl*t.dmg) >> 3; if (a & 8) { hp *= 4; e->dmg += 2; e->xp <<= 3; e->a &= 7; e->att = (e->att & 0xF8) | 2; } if (hp > 250) hp = 250; } e->hp = (u8)hp;
    if (t.sheet == NONE) e->tile = t.tile; else { u8 s = slot_tile(t.sheet); if (s & 1) { e->att |= 8; s--; } e->tile = s+(t.tile << 2); }
    e_sx[i] = NONE; e_tr[i] = 0; return i; }
  return NONE;
}
void drop(u16 x, u16 y) BANKED {
  u8 r = rnd(), k; if (CHIP(CH_LUCK)) r = r > 60 ? r-60 : 0;
  if (r < 34 || (g.hp < (g.hpmax >> 2) && r < 80)) k = E_HEART; else if (r < 150) k = E_COIN; else return;
  k = e_spawn(k, x, y, 0); if (k != NONE) { EN(k)->t2 = 250; EN(k)->vz = 24; EN(k)->z = 16; EN(k)->b = 3+(M.lvl << 1); EN(k)->st = 2; }
}
static u16 need(u8 lv) { return (u16)lv*lv*5+(u16)lv*12+8; }
u16 xp_need(void) BANKED { return need(g.lv); }
void gain_xp(u8 v) BANKED { u16 n = v; n += v >> 2; if (CHIP(CH_SCHOLAR)) n += (n >> 1)+1; g.xp += n; if (g.lv < 30 && g.xp >= need(g.lv)) { g.xp -= need(g.lv); g.lv++; lv_up++; } hud_dirty = 1; }

/* ---------------------------------------------------------------- shots */
void shot(u16 x, u16 y, u8 ang, u8 spd, u8 k) BANKED {
  u8 i; ang &= 31; for (i = nk[NK_SLOW]; i; i--) spd -= spd >> 2; for (i = 0; i < MAXS; i++) if (!s_t[i]) { s_t[i] = k == S_GAS ? 150 : k == S_FLAME ? 16 : k == S_LOB ? 40 : 200; s_k[i] = k; s_x[i] = x; s_y[i] = y; s_vx[i] = (i8)((i16)COS(ang)*spd >> 6); s_vy[i] = (i8)((i16)SIN(ang)*spd >> 6); return; }
}
void shots_clear(void) BANKED { u8 i; for (i = 0; i < MAXS; i++) s_t[i] = 0; }
static const u8 s_tile[6] = { T_SHOT, T_NEEDLE, T_GAS, T_LOBB, T_FIRE, T_NOTE }, s_att[6] = { 2, 2, 5, 3, 6, 5 };
void shots_update(void) BANKED {
  static u8 i, k, h, wall, foot, lw, nx, ny, jumped; u8 t, a;      /* static: SDCC drowns in its own stack otherwise, and this runs up to 14 times a frame */
  wall = side ? F_SIDE : F_SHOT; foot = side ? 0 : 48; lw = !(M.dk & 32) && (tick & 1); nx = p_sx+2; ny = side ? p_sy-7 : p_sy-4; jumped = !side && p_z >= 150;
  for (i = 0; i != MAXS; i++) {
    if (!s_t[i]) continue; if (!s_step(i)) { s_t[i] = 0; continue; }
    k = s_k[i]; h = 0;
    if (k == S_GAS) { if (!(tick & 7)) { s_vx[i] = q_vx-(q_vx >> 3); s_vy[i] = q_vy-(q_vy >> 3); } }
    else if (k == S_LOB) { if (side) s_vy[i] = q_vy+2; else h = q_t < 20 ? q_t : 40-q_t; if (!q_t) { fx(FX_PUFF, q_x, q_y); for (a = 4; a < 32; a += 8) shot(q_x, q_y, a, 24, S_ROUND); sfx(SFX_HIT); } }
    else if (lw) { t = kind_at(q_x, q_y+foot); if (kfl[t] & wall) { fx(FX_SPARK, q_x, q_y); s_t[i] = 0; continue; } }
    if (p_no && (u8)(q_sx-nx+13) < 38 && (u8)(q_sy-ny+13) < 40 && h < 12) { no_shot(i); continue; }      /* told in time */
    if (CHIP(CH_GRAZE) && q_t > 1 && !(q_t & 7) && (u8)(q_sx-nx+7) < 26 && (u8)(q_sy-ny+7) < 28 && h < 8) nerve_add(1);
    if ((u8)(q_sx-nx) < 12 && (u8)(q_sy-ny) < 14 && h < 8 && !jumped) {
      if (k == S_GAS) { p_slow = 60; if (!(tick & 31)) pl_hurt(1, q_x, q_y); }
      else { pl_hurt(2+(M.lvl >> 1)+(k == S_FLAME ? 1 : 0), q_x-q_vx, q_y-q_vy); s_t[i] = 0; continue; } }
    if (k == S_GAS && q_t < 40 && (tick & 1)) continue;
    t = s_tile[k]; a = s_att[k];
    if (k == S_NEEDLE) { u8 ax = q_vx < 0 ? -q_vx : q_vx, ay = q_vy < 0 ? -q_vy : q_vy; if (ay > (u8)(ax << 1)) t += 4; else if (ax <= (u8)(ay << 1)) { t += 2; if ((q_vx ^ q_vy) & 0x80) a |= 0x40; } }
    else if (k != S_LOB && (tick & 8)) t += 2;
    put1(q_sx-4, q_sy-h, t, a);
  }
}

/* ---------------------------------------------------------------- getting hit */
void boss_hit(u8 i, u8 dmg, u8 how) BANKED;
u8 sunk;
static void die(u8 i) {
  ent_t *e = EN(i); u8 k, t = e->type; u16 x = e->x, y = e->y, f = rec_flag(e->src); i16 z = e->z;
  if (f != NOFLAG) flag_set(f);      /* one somebody asked you to hunt */
  fx(FX_BOOM, x, y-100-(z > 0 ? z : 0)); sfx(SFX_KILL); g.kills++; no_kill(x, y-100, e_tr[i]); gain_xp(e->xp); sleep_dead(e->src); if (t <= E_MINE) met(t-1); if (e_tr[i]) met(27); e->type = 0; e_sx[i] = NONE;
  if (sunk) { sunk = 0; x = p_x; y = p_y; z = 0; }      /* it went down a hole: what it had on it comes back up */
  if (t == E_TICK) { pl_blast(x, y-40, 20, 12); return; }
  if (t == E_DOSE) { k = e_spawn(E_DROP, x-100, y, 0); if (k != NONE) EN(k)->stun = 12; k = e_spawn(E_DROP, x+100, y, 0); if (k != NONE) EN(k)->stun = 12; return; }
  if (t == E_MINE) { for (k = 0; k < 32; k += 5) shot(x, y-90, k, 22, S_ROUND); return; }
  if (e_tr[i]) { drop(x-120, y); drop(x+120, y); }
  if (t != E_DROP) drop(x, y);
}
void e_hit(u8 i, u8 dmg, u8 how) BANKED {
  ent_t *e = EN(i); u8 a;
  if (!e->type) return;
  if (e->type == E_LAMP) { if (how == 3 && !e->st) { e->st = 1; sfx(SFX_FIRE); } return; }
  if (e->type == E_SWITCH) { if (!e->stun) { e->st ^= 1; e->stun = 20; e->t = 1; sfx(SFX_SWITCH); } return; }
  if (e->fl & (EF_OBJ | EF_ALLY)) return;
  if (e->fl & EF_BOSS) { boss_hit(i, dmg, how); return; }
  if (e->pad) { sfx(SFX_TINK); return; }
  if (how == 6) { e->fl |= EF_ALLY; e->t2 = 0; e->cool = 240; e->att = (e->att & 0xF8) | 4; fx(FX_RING, e->x, e->y-100); return; }
  if (how == 4) { e->stun = 170; e->kn = KN_FROZEN; e->att = (e->att & 0xF8) | 4; }
  if (how == 5) { if (e->flash) return; }
  if ((e->fl & EF_SHIELD) && how == 0 && !e->stun) {      /* the shield covers a quarter turn */
    a = angle((i8)((i16)(p_x-e->x) >> 5), (i8)((i16)(p_y-e->y) >> 5)); a = (u8)(a-(e->dir == 3 ? 0 : e->dir == 0 ? 8 : e->dir == 2 ? 16 : 24)+5) & 31; if (a < 11) { sfx(SFX_TINK); fx(FX_SPARK, e->x, e->y-100); return; }
  }
  if (e_tr[i] == TR_WARD && how == 0 && !e->stun) { sfx(SFX_TINK); fx(FX_RING, e->x, e->y-60); return; }      /* shots do not reach this one. Anything else does */
  if (e->fl & EF_ARMOR) { if (how == 1 || how == 2 || how >= 8) { e->fl &= ~EF_ARMOR; e->stun = 60; sfx(SFX_CRACK); fx(FX_STAR, e->x, e->y-160); } else if (how == 0 && !e->stun) { dmg = (dmg+3) >> 2; sfx(SFX_TINK); } }
  if (how == 1) { if (SLIDES(e->kn)) { e->kn = e->kn == KN_ICED ? KN_FROZEN : 0; e->vx = e->vy = 0; e->stun = 100; } else if (e->kn == KN_FROZEN) dmg *= 3; else if (e->stun < 80) e->stun = 80; }
  if (CHIP(CH_LEECH) && how == 1 && dmg >= e->hp) pl_heal(2);
  e->flash = 8; if (dmg >= e->hp) { die(i); return; }
  e->hp -= dmg; if (how != 7) sfx(SFX_HIT);
  if (!(e->fl & (EF_ARMOR | EF_FLY)) && how == 0 && !side) { i8 kx = p_aim == 0 || p_aim == 1 || p_aim == 7 ? 20 : p_aim >= 3 && p_aim <= 5 ? -20 : 0, ky = p_aim >= 1 && p_aim <= 3 ? 20 : p_aim >= 5 ? -20 : 0; if (!(kfl[kind_at(e->x+kx*6, e->y+ky*6)] & (F_SOLID | F_LOW | F_HOLE))) { e->x += kx; e->y += ky; } }
}

/* ---------------------------------------------------------------- thinking */
static u8 mag(i16 v) { if (v < 0) v = -v; return v > 255 ? 255 : (u8)v; }
static void look_far(void) {      /* somebody else is more interesting: an echo, or, for one that changed sides, another machine */
  i16 x, y; u8 m, n; look_me(); x = pdx; y = pdy;
  if (E.fl & EF_ALLY) { u8 i, b = 255; ent_t *e = en; for (i = 0; i < MAXE; i++, e++) if (i != cur_e && e->type && !(e->fl & (EF_OBJ | EF_ALLY)) && e_sx[i] != NONE) { u8 d = mag((i16)(e->x-E.x) >> 4), q = mag((i16)(e->y-E.y) >> 4); if (d < 200 && q < 200) { d = (d >> 1)+(q >> 1); if (d < b) { b = d; x = (i16)(e->x-E.x) >> 4; y = (i16)(e->y-E.y) >> 4; if (d < 9 && !(tick & 15)) e_hit(i, 5+(g.lv >> 1), 2); } } } }
  else { x = (i16)(((u16)echo_x << 8)+128-E.x) >> 4; y = (i16)(((u16)echo_y << 8)+128-E.y) >> 4; }
  dx = x; dy = y; m = mag(x); n = mag(y); adx = m; ady = n;
  if (m < n) { u8 q = m; m = n; n = q; } n >>= 1; m += n; dist = m < n ? 255 : m;
}
static void look_no(void) { look_me(); dx = dx < 0 ? 200 : -200; dy = 0; adx = 200; ady = 0; dist = 255; }      /* she is asleep, poor thing: they tiptoe away */
#define LOOK() { if (ASLEEP && !(E.fl & (EF_ALLY | EF_BOSS))) look_no(); else if ((E.fl & EF_ALLY) || (echo_t && !side)) look_far(); else look_me(); }
void look(void) BANKED { LOOK() }
static void touch(void) {
  u8 ax, ay; if (E.fl & (EF_NOHIT | EF_ALLY) || E.stun) return;
  ax = mag(pdx); ay = mag(pdy); if (ax >= (u8)(E.w+4)) return;
  if (side ? ay < 13 : ay < (u8)(E.w+3) && p_z < (E.z > 0 ? E.z : 0)+120) { if (p_no && no_touch()) return; pl_hurt(E.dmg, E.x, E.y); }
}
static u8 aim(void) { i16 a = dx, b = dy; while (a > 120 || a < -120 || b > 120 || b < -120) { a >>= 1; b >>= 1; } return angle((i8)a, (i8)b); }
static void toward(u8 s) { u8 a = aim(); E.vx = (i8)((i16)COS(a)*s >> 6); E.vy = (i8)((i16)SIN(a)*s >> 6); }
static void face(void) { if (adx > ady) E.dir = dx > 0 ? 3 : 2; else E.dir = dy > 0 ? 0 : 1; }
static void wander(u8 s) { u8 r; if (E.t) { E.t--; return; } r = rnd(); E.t = 24+(r & 63); r >>= 6; if (rnd() & 1) face(); else E.dir = r; E.vx = E.dir == 3 ? s : E.dir == 2 ? -s : 0; E.vy = E.dir == 0 ? s : E.dir == 1 ? -s : 0; }
static void anim2(u8 n) { E.fr = (tick & n) ? 1 : 0; if (E.dir == 2) E.att |= 0x20; else E.att &= 0xDF; }
static void fire(u8 a, u8 s, u8 k) { shot(E.x, E.y-(side ? 130 : 80)-(E.z > 0 ? E.z : 0), a, s, k); sfx(SFX_ESHOT); }
/* gravity and feet for walkers in the side view. 1 = on the ground */
static u8 stand(void) {
  u16 n; u8 k; E.vy = E.vy < 56 ? E.vy+4 : 56; n = E.y+E.vy; if (HI(n) >= M.h && HI(n) < 60) { sleep_dead(E.src); E.type = 0; return 0; }
  if (E.vy > 0) { k = kind_at(E.x, n); if ((kfl[k] & F_SIDE) || (k == K_THRU && HI(E.y) != HI(n)) ) { E.y = (n & 0xFF00)-1; E.vy = 0; return 1; } }
  else if (kfl[kind_at(E.x, n-220)] & F_SIDE) { E.vy = 0; return 0; }
  E.y = n; return 0;
}
/* for kick.c */
void foe_stand(void) BANKED { stand(); }
void foe_gone(void) BANKED { e_store(cur_e); die(cur_e); e_load(cur_e); }
static u8 ledge(void) { u8 k = kind_at(E.vx > 0 ? E.x+110 : E.x-110, E.y+24); return !(kfl[k] & F_SIDE) && k != K_THRU; }
static void patrol(u8 s) { if (!E.vx) E.vx = dx > 0 ? s : -s; if (stand()) { if (ledge()) E.vx = -E.vx; } e_walk(); if (E.c & 1) E.vx = -E.vx; E.dir = E.vx > 0 ? 3 : 2; }

static void rise(i16 z) { if (E.z+16 < z) E.z += 14; else E.z = z; }

void foe_ai(void) BANKED {
  u8 a, i;
  LOOK() n_foes++; if (E.fl & EF_ALLY) { n_foes--; if (tick & 1) { if (!--E.cool) { E.fl &= ~EF_ALLY; E.stun = 40; } } }
  if (SLIDES(E.kn)) { slide(); return; }
  if (E.stun) { if ((joy & 15) && kicked()) return;
    E.stun--; if (E.fl & EF_FLY) { if (side) stand(); else if (E.z > 0) E.z = E.z > 14 ? E.z-14 : 0; }      /* the flying ones come down when they are stunned */
    if (!E.stun && E.kn == KN_FROZEN) { E.kn = 0; { etype_t t; far_copy(BANK_TAB, &etab[E.type], &t, sizeof(t)); E.att = (E.att & 0xF8) | (t.att & 7); } } if (side && !(E.fl & EF_FLY)) stand(); return; }
  if (E.cool && !(E.fl & EF_ALLY)) E.cool--;
  switch (E.type) {
    case E_TENDER:
      if (side) patrol(8); else { if (dist < 56 && !(tick & 7)) { toward(13); face(); E.t = 20; } else wander(8); e_walk(); if (E.c & 3) E.t = 0; } anim2(8); break;
    case E_BUZZER:
      if (E.st == 0) { rise(190+SIN(tick >> 2 & 31)); if (!(tick & 15)) { toward(9); E.vx += (rnd() & 15)-7; E.vy += (rnd() & 15)-7; } if (!E.cool && dist < 80) { E.st = 1; E.t = 24; E.vx = E.vy = 0; } }
      else if (E.st == 1) { E.z += 4; if (!--E.t) { E.st = 2; E.t = 30; toward(36); sfx(SFX_BUZZ); } }
      else { if (E.z > 40) E.z -= 12; if (!--E.t) { E.st = 0; E.cool = 70+(rnd() & 63); } }
      if (side) { E.z = 0; if (E.st == 0) { E.vy = SIN((tick >> 1) & 31) >> 3; } E.y += E.vy; } e_walk(); E.dir = E.vx > 0 ? 3 : 2; anim2(2); break;
    case E_SENTRY:
      E.fr = E.cool < 20 ? 1 : 0; if (E.a == 3) E.hp = 250;      /* Percy, who can take it */
      if (!E.cool && !M.lvl && p_z > 0) E.cool = 6;      /* the first ones ever are fair: not while Wren is over the ditch */
      if (!E.cool && dist < 110) { E.cool = 80; if (E.a == 0 || E.a == 3) fire(aim(), 26, S_ROUND); else if (E.a == 1) { a = (E.b++ & 1) ? 4 : 0; for (i = 0; i < 4; i++) { fire(a, 24, S_ROUND); a += 8; } } else for (a = 0; a < 32; a += 4) fire(a, 22, S_ROUND); } break;
    case E_USHER:
      if (side) { patrol(7); } else { if (!(tick & 31)) face(); if (E.st == 0) { toward(8); if (dist < 40 && !E.cool) { E.st = 1; E.t = 18; } } else { E.vx = E.vy = 0; if (E.t) { if (!--E.t) { E.t2 = 14; toward(40); } } else if (E.t2) { E.vx = E.a ? E.vx : E.vx; toward(38); if (!--E.t2) { E.st = 0; E.cool = 90; } } } e_walk(); }
      E.fr = E.dir == 1 ? 2 : E.dir == 0 ? 0 : 1; if (E.fr == 1 && (tick & 8)) E.fr = 3; E.att &= 0xDF; if (E.dir == 2) E.att |= 0x20; break;
    case E_ROLLER:
      if (side) { if (E.st == 0) { E.vx = 0; stand(); if (ady < 20 && adx < 90) { E.st = 1; E.t = 20; E.vx = 0; E.dir = dx > 0 ? 3 : 2; } } else if (E.t) { E.t--; } else { E.vx = E.dir == 3 ? 28 : -28; stand(); e_walk(); if (E.c & 1) { E.st = 0; E.stun = 50; } } }
      else if (E.st == 0) { wander(5); e_walk(); if (dist < 100 && (adx < 10 || ady < 10) && !E.cool) { E.st = 1; E.t = 22; face(); } }
      else if (E.st == 1) { if (!--E.t) { E.st = 2; E.t = 70; E.vx = E.dir == 3 ? 42 : E.dir == 2 ? -42 : 0; E.vy = E.dir == 0 ? 42 : E.dir == 1 ? -42 : 0; sfx(SFX_BUZZ); } }
      else { e_walk(); if ((E.c & 3) || !--E.t) { if (E.c & 3) { E.stun = 60; shake = 6; sfx(SFX_CRACK); } E.st = 0; E.cool = 50; } }
      E.fr = E.st == 1 ? 2 : (tick & (E.st ? 2 : 8)) ? 1 : 0; break;
    case E_SPITTER:
      if (side) { stand(); } else { if (dist < 44) { toward(9); E.vx = -E.vx; E.vy = -E.vy; } else wander(6); e_walk(); }
      if (E.cool < 16) E.fr = 2; else anim2(8);
      if (!E.cool) { E.cool = 100; if (dist < 120) { for (i = 0; i < MAXS; i++) if (!s_t[i]) { s_t[i] = 40; s_k[i] = S_LOB; s_x[i] = E.x; s_y[i] = E.y-60; { i16 v = dx*2/5; s_vx[i] = v > 60 ? 60 : v < -60 ? -60 : (i8)v; v = side ? -40 : dy*2/5; s_vy[i] = v > 60 ? 60 : v < -60 ? -60 : (i8)v; } break; } sfx(SFX_LOB); } } break;
    case E_TICK:
      if (E.st == 0) { if (side) patrol(6); if (dist < 72) { E.st = 1; sfx(SFX_BUZZ); } } else if (E.st == 1) { if (side) { E.vx = dx > 0 ? 18 : -18; stand(); e_walk(); } else { if (!(tick & 3)) toward(19); e_walk(); } if (dist < 18) { E.st = 2; E.t = 34; } }
      else { if (side) { E.vx = 0; stand(); } E.flash = 3; if (!--E.t) { u16 x = E.x, y = E.y; E.type = 0; sleep_dead(E.src); pl_blast(x, y-40, 22, 10); if (mag(pdx) < 24 && mag(pdy) < 22 && p_z < 200) pl_hurt(E.dmg, x, y); return; } }
      anim2(E.st ? 2 : 8); break;
    case E_LULLER:
      rise(90+(SIN(tick >> 1 & 31) >> 1)); if (side) { E.z = 0; E.vy = SIN((tick >> 1) & 31) >> 4; E.y += E.vy; } if (!(tick & 31)) toward(6); e_walk(); if (!E.cool && dist < 90) { E.cool = 90; a = aim(); fire(a, 14, S_GAS); fire(a+3, 12, S_GAS); fire(a-3, 12, S_GAS); } anim2(16); break;
    case E_WELDER:
      if (E.st == 0) { if (dist > 34) toward(11); else if (!E.cool) { E.st = 1; E.t = 50; E.b = aim(); } else E.vx = E.vy = 0; if (side) stand(); e_walk(); face(); anim2(8); }
      else { E.fr = 2; if (E.t < 34 && !(E.t & 3)) fire(E.b+(rnd() & 3)-1, 40, S_FLAME); if (!--E.t) { E.st = 0; E.cool = 60; } } break;
    case E_NURSE:
      if (dist < 60) { toward(12); E.vx = -E.vx; E.vy = -E.vy; } else wander(8); if (side) stand(); e_walk(); face(); anim2(8);
      if (!E.cool) { E.cool = 90; for (i = 0; i < MAXE; i++) if (i != cur_e && EN(i)->type && !(EN(i)->fl & (EF_OBJ | EF_BOSS)) && EN(i)->flash == 0 && EN(i)->hp < 20) { EN(i)->hp += 8; fx(FX_STAR, EN(i)->x, EN(i)->y-200); sfx(SFX_HEAL); E.b = 1; break; } if (i == MAXE) { a = aim(); fire(a, 34, S_NEEDLE); fire(a+2, 34, S_NEEDLE); fire(a-2, 34, S_NEEDLE); } } break;
    case E_DOSE: case E_DROP:
      if (E.t) { E.t--; E.fr = E.type == E_DOSE ? 0 : 0; if (side) { E.vx = 0; stand(); } } else if (E.st == 0) { E.st = 1; toward(E.type == E_DROP ? 20 : 14); E.vz = 30; if (side) { E.vz = 0; E.vy = -46; } }
      if (E.st == 1) { e_walk(); if (side) { if (stand()) { E.st = 0; E.t = 20+(rnd() & 31); } } else { E.z += E.vz; E.vz -= 2; if (E.z <= 0) { E.z = 0; E.st = 0; E.t = 14+(rnd() & 31); } } E.fr = 1; } break;
    case E_BOLTER:
      rise(380); if (E.st == 0) { if (!(tick & 7)) toward(14); if (side) E.y += E.vy; e_walk(); if (!E.cool && adx < 12 && ady < (side ? 90 : 12)) { E.st = 1; E.t = 44; E.vx = E.vy = 0; sfx(SFX_CHARGE); } }
      else if (--E.t == 10) { sfx(SFX_BOOM); shake = 6; fx(FX_BOOM, E.x, side ? p_y : E.y); if (mag(pdx) < 11 && (side || mag(pdy) < 11)) pl_hurt(E.dmg, E.x, E.y); } else if (!E.t) { E.st = 0; E.cool = 60; } else if (E.t > 10) { if (E.t & 4) { E.fr = 1; } else E.fr = 0; if (!side) spr_w((i16)((E.x >> 4)-camx)-4, (i16)((E.y >> 4)-camy)-10, T_MARK, 2); break; } E.fr = 0; break;
    case E_JACK:
      if (E.st == 0) { E.pad = 1; E.fr = 0; if (!E.cool && dist < 100) { E.st = 1; E.t = 70; E.pad = 0; fx(FX_STAR, E.x, E.y-200); sfx(SFX_SPRING); } }
      else { E.fr = (E.t & 8) ? 1 : 2; if (E.t == 44 || E.t == 24) { a = aim(); for (i = 0; i < 5; i++) fire(a-4+(i << 1), 28, S_NOTE); } if (!--E.t) { E.st = 0; E.cool = 70; } } break;
    case E_DOUBLE:
      E.vx = -p_vx; E.vy = -p_vy; if (E.vx > 24) E.vx = 24; if (E.vx < -24) E.vx = -24; if (side) { E.vy = 0; stand(); } e_walk(); E.dir = p_dir == 2 ? 3 : p_dir == 3 ? 2 : p_dir ^ 1; E.fr = E.dir == 1 ? 2 : (tick & 8 && (p_vx | p_vy)) ? 1 : 0; if (E.dir == 2) E.att |= 0x20; else E.att &= 0xDF; if (p_fire > 20 && !E.cool) { E.cool = 30; fire(aim(), 34, S_ROUND); } if (!side) E.z = p_z > 0 ? p_z : 0; break;
    case E_INDEXER:
      if (E.st == 0) { E.fr = (tick & 8) ? 1 : 0; if (E.t2 && !(E.cool & 15)) { E.t2--; fire(aim(), 34, S_NEEDLE); } if (!E.cool) { E.st = 1; E.t = 30; fx(FX_PUFF, E.x, E.y-100); E.fl |= EF_NOHIT; E.pad = 1; } }
      else { E.fr = NONE; if (!--E.t) { for (i = 0; i < 8; i++) { a = rnd() & 31; tx = p_x+COS(a)*13; ty = p_y+(side ? 0 : SIN(a)*13); if (!kfl[kind_at(tx, ty)] && kind_at(tx, ty) == K_FLOOR && HI(tx) >= R.x && HI(ty) >= R.y && HI(tx) < R.x+R.w && HI(ty) < R.y+R.h) { E.x = tx; E.y = ty; break; } } E.st = 0; E.cool = 80; E.t2 = 3; E.fl &= ~EF_NOHIT; E.pad = 0; fx(FX_PUFF, E.x, E.y-100); } } break;
    case E_GAVEL:
      if (E.st == 0) { E.fr = 0; E.vx = 0; if (side) stand(); if (!E.cool && dist < 110) { E.st = 1; E.vz = 52; toward(22); if (side) { E.vy = -64; } sfx(SFX_JUMP); } }
      else { E.fr = 1; e_walk(); if (side) { if (stand()) { E.z = 0; goto slam; } } else { E.z += E.vz; E.vz -= 2; if (E.z <= 0) { E.z = 0; goto slam; } } } break;
      slam: E.st = 0; E.cool = 60; E.stun = 26; shake = 10; sfx(SFX_BOOM); i = e_spawn(E_SHOCK, E.x, E.y, 0); if (i != NONE) EN(i)->dmg = E.dmg; break;
    case E_BAILIFF:
      if (E.st == 0) { toward(9); if (side) stand(); e_walk(); face(); anim2(8); if (!E.cool) { E.st = (rnd() & 1)+1; E.t = 50; E.b = aim(); } }
      else if (E.st == 1) { E.fr = 2; if (E.t < 34 && !(E.t & 7)) { a = aim(); fire(a, 32, S_ROUND); fire(a+2, 30, S_ROUND); fire(a-2, 30, S_ROUND); } if (!--E.t) { E.st = 0; E.cool = 80; } }
      else { E.fr = 2; if (E.t == 30) toward(44); if (E.t < 30) { if (side) stand(); e_walk(); } if (!--E.t) { E.st = 0; E.cool = 70; } } break;
    case E_GAZE:
      if (E.st == 0) { E.fr = 0; if (!E.cool && dist < 120) { E.st = 1; E.t = 66; E.b = aim()-8; E.a = rnd() & 1; if (E.a) E.b += 16; } } else { E.fr = 1; if (E.t < 50 && !(E.t & 3)) { fire(E.b, 48, S_NEEDLE); if (E.a) E.b--; else E.b++; } if (!--E.t) { E.st = 0; E.cool = 70; } } break;
    case E_HOPPER:
      if (side) { if (stand()) { E.fr = 0; if (!E.cool) { E.cool = 34; E.vy = -58; E.vx = dx > 0 ? 14 : -14; E.st = 1; } else E.vx = 0; } else E.fr = 1; e_walk(); } else { wander(10); e_walk(); anim2(8); } E.att &= 0xDF; if (dx < 0) E.att |= 0x20; break;
    case E_PRICKLE: if (side) patrol(9); else { wander(9); e_walk(); } anim2(8); break;
    case E_CANNON: E.fr = E.cool < 16 ? 1 : 0; E.dir = E.a ? 3 : 2; E.att &= 0xDF; if (E.dir == 2) E.att |= 0x20; if (!E.cool) { E.cool = 96; if (adx < 140) { shot(E.x+(E.a ? 100 : -100), E.y-120, E.a ? 0 : 16, 24, S_ROUND); sfx(SFX_LOB); } } break;
    case E_PISTON:
      E.pad = 1; if (E.st == 0) { E.kn = HI(E.y); if (adx < 22 && dy > 0) { E.st = 1; E.t = 12; } } else if (E.st == 1) { E.x ^= 16; if (!--E.t) E.st = 2; } else if (E.st == 2) { E.vy = 60; if (stand()) { E.st = 3; E.t = 40; shake = 6; sfx(SFX_CRACK); met(E_PISTON-1); } } else if (E.t) E.t--; else { E.y -= 12; if (HI(E.y) <= E.kn) { E.st = 0; E.y = ((u16)E.kn << 8)+255; } } break;
    case E_LEAPER:
      if (E.st == 0) { E.kn = HI(E.y); E.fr = 0; if (!E.cool) { E.st = 1; E.vy = -88; sfx(SFX_SPLASH); } else E.y = ((u16)E.kn << 8)+255; } else { E.y += E.vy; E.vy += 3; E.fr = E.vy > 0 ? 1 : 0; if (E.vy > 0 && HI(E.y) >= E.kn && HI(E.y) < 40) { E.st = 0; E.cool = 60; } } break;
  }
  if (E.type) touch();
}
/* ---------------------------------------------------------------- everyone, once a frame */
void ents_update(void) BANKED {
  static u8 i, n, roam, cx, cy; u8 f;
  roam = (M.mode == M_FIELD || M.mode == M_SIDE) && !(tick & 3); cx = HI(cam4x)-7; cy = HI(cam4y)-7;
  n_foes = 0; n_on = n_need = 0; p_near = 0; if (++start >= MAXE) start = 0; i = start;
  for (n = MAXE; n; n--) {
    if (EN(i)->type) {
      e_load(i); f = E.fl;
      if (roam && E.src != NONE && !(f & EF_BOSS) && ((u8)(HI(E.x)-cx) > 24 || (u8)(HI(E.y)-cy) > 22)) { ent_doze(E.src); EN(i)->type = 0; e_sx[i] = NONE; }
      else { if (E.ai == A_SKY) sky_ai(); else if (f & EF_OBJ) obj_ai(); else if (E.ai == A_BOSS2) boss2_ai(); else if (f & EF_BOSS) boss_ai(); else foe_ai();
        if (e_tr[i] && !(f & (EF_OBJ | EF_BOSS)) && E.type) { if (e_tr[i] == TR_SWIFT && (tick & 1)) { u8 q = n_foes; if (E.ai == A_SKY) sky_ai(); else foe_ai(); n_foes = q; } if (E.type) tr_tick(i); }
        e_draw(); e_store(i); }
    }
    if (++i == MAXE) i = 0;
  }
}
