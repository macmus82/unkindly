/* KINDLY's Hands: what they share, the half-way guards, and the first four. The last five are in boss2.c */
#pragma bank 6
#include "game.h"
#include "boss.h"
#include "bosspal.h"
void look(void) BANKED;
u8 b_ph, b_n, b_t2, g_l, g_r, b_last, b_gift; u16 home_x, home_y;

/* ---------------------------------------------------------------- getting hit. pad: 0 open, 1 closed (rings), 2 thick (a quarter gets through), 3 helpless (twice the harm). kn = 1+the way it was last hit, so each can answer in its own way */
void b_harm(u8 dmg) BANKED {
  ent_t *e = EN(boss_i); if (e->st == B_DYING) return;
  if (boss_hp <= dmg) { boss_hp = 0; e->st = B_DYING; e->t = 130; e->stun = 0; if (cur_e == boss_i) { E.st = B_DYING; E.t = 130; E.stun = 0; } shots_clear(); music(0); hitstop = 12; sfx(SFX_BOOM); } else boss_hp -= dmg;
  hud_dirty |= 1;
}
void boss_hit(u8 i, u8 dmg, u8 how) BANKED {
  ent_t *e = EN(i); if (!boss_max || e->st == B_DYING) return;
  if (dmg > 160) dmg = 160;      /* half as much again still fits a byte */
  if (e->type == E_GLOVE) {      /* a glove on the ground can be stomped: that hurts */
    if (e->st == G_REST && (how == 1 || how == 2 || how == 9)) { dmg = (dmg << 1)+4; e->st = G_LIMP; e->t = 90; e->flash = 12; sfx(SFX_CRACK); fx(FX_BOOM, e->x, e->y-60); }
    else if (e->st == G_REST || e->st == G_LIMP) { dmg = (dmg+1) >> 1; e->flash = 6; sfx(SFX_HIT); }
    else { sfx(SFX_TINK); if (how == 0) fx(FX_SPARK, e->x, e->y-60); return; }
    i = boss_i; e = EN(i);
  } else {
    e->kn = how+1; if (how == 7 || how == 6) return;
    if (e->pad == 1) { sfx(SFX_TINK); return; }
    if (e->pad == 2 && how != 1 && how != 2 && how != 9) dmg = (dmg+3) >> 2;
    if (how == 1) dmg = dmg+(dmg >> 1)+2; if (e->pad == 3) { dmg += dmg >> 1; if (how == 1) e->stun = e->stun > 34 ? e->stun-34 : 1; }      /* every stomp shakes it a little more awake */
    e->flash = 8; sfx(SFX_HIT);
  }
  b_harm(dmg);
}
/* ---------------------------------------------------------------- pieces every boss uses */
void b_start(u16 hp) BANKED {
  boss_i = cur_e; boss_max = boss_hp = hp+(hp >> 3)*M.lvl; b_ph = b_n = b_t2 = 0; b_last = 0; home_x = E.x; home_y = E.y; g_l = g_r = NONE; E.st = 1; E.t = 60; E.pad = 0; hud_dirty = 2; music(MUS_BOSS); met(E.type == E_B_WARDEN ? 28 : E.type == E_B_DAEMON ? 29 : E.type+1);
}
void b_gloves(void) BANKED { g_l = e_spawn(E_GLOVE, E.x-600, E.y, 0); g_r = e_spawn(E_GLOVE, E.x+600, E.y, 1); }
static void b_draw(u8 f, u8 cw, u8 rh) {
  static u8 x, y, t, a, w, q, c, z; const u8 *p; u16 d;
  d = E.x-cam4x+512; if (HI(d) >= 14) return; x = PX(d)-24;      /* where its middle goes, as the hardware counts */
  d = E.y-cam4y+512; if (HI(d) >= 14) return; y = PX(d)-16;
  t = E.tile+f*(u8)(cw*rh << 1); a = E.att & 0xF8; w = E.flash & 2 ? 7 : 0; p = bpal[E.type-E_B_BOUNTY][f];
  if (E.z > 40 && (tick & 1)) { q = y-10+(rh << 3); put1(x-12, q, T_SHADOW, 6); put1(x-4, q, T_SHADOW, 6); put1(x+4, q, T_SHADOW, 6); }
  z = E.z > 0 ? PX(E.z) : 0; y -= z+(rh << 3); x -= cw << 2; if (E.st == B_DYING || E.pad == 3) x += (tick & 2) ? 1 : -1;
  if (a & 0x20) x += (cw << 3)-8;
  for (; rh; rh--) { q = x; for (c = cw; c; c--) { put1(q, y, t, a | *p | w); p++; t += 2; if (a & 0x20) q -= 8; else q += 8; } y += 16; }
}
void b_show(u8 f, u8 cw, u8 rh) BANKED { b_draw(f, cw, rh); }
/* 1 while it is falling apart */
u8 b_dying(void) BANKED {
  u8 i; if (E.st != B_DYING) return 0; n_foes++;
  if (!(E.t & 7)) { fx(FX_BOOM, E.x+((i16)(rnd() & 63)-32 << 4), E.y+((i16)(rnd() & 31)-16 << 4)); sfx(SFX_BOOM); shake = 6; }
  if (!--E.t) {
    for (i = 0; i < MAXE; i++) if (i != cur_e && EN(i)->type && !(EN(i)->fl & EF_OBJ)) { fx(FX_PUFF, EN(i)->x, EN(i)->y-80); EN(i)->type = 0; e_sx[i] = NONE; }
    gain_xp(E.xp); boss_max = 0; g.kills++; flag_set(rec_flag(E.src)); sleep_dead(E.src); music(E.type == E_B_WARDEN ? M.mus : 0); if (E.type != E_B_WARDEN) hush = 120; E.type = 0; n_foes = 0; hud_dirty = 2; p_inv = 60; ents_wake(1);      /* its own slot is still taken: whoever wakes in it would be written over */
  }
  return 1;
}
void b_touch(void) BANKED { u8 r = E.w+4; if (E.stun || E.z > 200) return; if (adx < r && ady < r && (side || p_z < 160)) { if (p_no && !p_inv) { u8 d = no_boss(); if (E.pad != 1) b_harm(d); return; } pl_hurt(E.dmg, E.x, E.y); } }      /* once: after that it cannot hurt for a while, and is not hurt by it either */
/* a glove, on its way. A no in time leaves it limp */
static void slap(void) { if (p_no && !p_inv) { b_harm(no_boss()); E.st = G_LIMP; E.t = 90; E.z = 0; E.flash = 12; sfx(SFX_CRACK); } else pl_hurt(E.dmg, E.x, E.y); }
void b_to(u16 x, u16 y, u8 s) BANKED {      /* glide toward a point */
  i16 a = (i16)(x-E.x), b = (i16)(y-E.y); while (a > 120 || a < -120 || b > 120 || b < -120) { a >>= 1; b >>= 1; }
  { u8 q = angle((i8)a, (i8)b); if ((a | b) == 0) return; E.x += (i8)((i16)COS(q)*s >> 6); E.y += (i8)((i16)SIN(q)*s >> 6); }
}
u8 b_near(u16 x, u16 y) BANKED { i16 a = (i16)(x-E.x), b = (i16)(y-E.y); return a < 80 && a > -80 && b < 80 && b > -80; }
u8 b_aim(void) BANKED { i16 a = dx, b = dy; while (a > 120 || a < -120 || b > 120 || b < -120) { a >>= 1; b >>= 1; } return angle((i8)a, (i8)b); }
void b_ring(u8 n, u8 s, u8 k, u8 off) BANKED { u8 a; for (a = off; a < off+32; a += n) shot(E.x, E.y-60, a & 31, s, k); sfx(SFX_ESHOT); }
void b_lob(u16 x, u16 y, i16 tx, i16 ty) BANKED {      /* lands where it is told: tx, ty in pixels from x, y */
  u8 i; for (i = 0; i < MAXS; i++) if (!s_t[i]) { i16 v = tx*2/5; s_t[i] = 40; s_k[i] = 3; s_x[i] = x; s_y[i] = y; s_vx[i] = v > 70 ? 70 : v < -70 ? -70 : (i8)v; v = ty*2/5; s_vy[i] = v > 70 ? 70 : v < -70 ? -70 : (i8)v; break; } sfx(SFX_LOB);
}
u8 foes_alive(u8 ty) BANKED { u8 i, n = 0; for (i = 0; i < MAXE; i++) if (EN(i)->type == ty) n++; return n; }
void g_do(u8 which, u8 what) BANKED { u8 i = which ? g_r : g_l; if (i == NONE || EN(i)->type != E_GLOVE || EN(i)->st != G_FLOAT) return; EN(i)->st = what; EN(i)->t = 0; }
u8 g_idle(void) BANKED { return (g_l == NONE || EN(g_l)->st == G_FLOAT) && (g_r == NONE || EN(g_r)->st == G_FLOAT); }

/* ---------------------------------------------------------------- the gloves. a: 0 left, 1 right */
static void glove(void) {
  ent_t *o = EN(boss_i); u8 i; i16 s = E.a ? 1 : -1; u8 f = 0;
  if (!boss_max || o->st == B_DYING) { E.z += 8; if (E.z > 900) E.type = 0; goto out; }
  switch (E.st) {
    case G_FLOAT: b_to(o->x+s*560, o->y+((i16)SIN((ticks+(E.a << 4) >> 1) & 31) << 1), 28); if (E.z < 120) E.z += 8; f = 0; break;
    case G_SLAM: f = 1; E.t++; if (E.z < 640 && E.t < 60) E.z += 24; if (E.t < 46) b_to(p_x, p_y, 34); else if (E.t == 46) { sfx(SFX_CHARGE); } else if (E.t > 60) { E.z -= 72; if (E.z <= 0) { E.z = 0; E.st = G_REST; E.t = b_ph ? 50 : 70; shake = 10; sfx(SFX_BOOM); i = e_spawn(E_SHOCK, E.x, E.y, 0); if (i != NONE) EN(i)->dmg = 3+(M.lvl >> 1); if (adx < 13 && ady < 12) pl_hurt(E.dmg+1, E.x, E.y); } } break;
    case G_REST: case G_LIMP: f = E.st == G_REST ? 1 : 3; if (!--E.t) { E.st = G_FLOAT; } break;
    case G_SWEEP: f = 0; if (E.t == 0) { E.b = p_y < home_y+400 ? 0 : 0; E.t = 1; } if (E.t == 1) { u16 gx = (u16)(R.x+2+(E.a ? R.w-5 : 0)) << 8; b_to(gx, p_y, 48); E.z = E.z > 24 ? E.z-8 : 24; if (b_near(gx, p_y)) { E.t = 2; sfx(SFX_BUZZ); } } else { if (++E.t > 24) { E.x -= s*56; if (HI(E.x) <= R.x+1 || HI(E.x) >= R.x+R.w-2) { E.st = G_REST; E.t = 50; E.z = 0; } if (adx < 12 && ady < 11 && p_z < 130) slap(); } } break;
    case G_POINT: f = 2; E.t++; b_to(o->x+s*720, o->y+200, 30); if (E.t > 30 && !(E.t & 15)) { shot(E.x, E.y-(E.z > 0 ? E.z : 0), b_aim(), 40, 1); sfx(SFX_ESHOT); } if (E.t > (b_ph ? 110 : 80)) E.st = G_FLOAT; break;
    case G_CLAP: f = 0; E.t++; if (E.t < 50) { b_to(p_x+s*1100, p_y, 60); E.z = E.z > 24 ? E.z-8 : 24; } else if (E.t == 50) sfx(SFX_CHARGE); else if (E.t > 62) { E.x -= s*64; if (adx < 11 && ady < 11 && p_z < 130) slap(); if (E.st == G_CLAP && E.t > 78) { E.st = G_REST; E.t = 50; E.z = 0; if (!E.a) { shake = 8; sfx(SFX_BOOM); } } } break;
    case G_GUARD: f = 0; E.t++; b_to(o->x+s*150, o->y+260, 40); E.z = 40; if (E.t > 120) E.st = G_FLOAT; break;
    case G_OFFER: f = 3; E.t++; b_to(o->x+s*400, o->y+300, 26); if (E.t == 50) { fx(FX_PUFF, E.x, E.y); e_spawn(b_gift, E.x, E.y+80, 0); sfx(SFX_CHEST); } if (E.t > 70) E.st = G_FLOAT; break;
  }
out:
  E.dir = E.a ? 2 : 3;
  { u16 d = E.x-cam4x+256; u8 x, y, z, a = E.att; if (HI(d) >= 12) return; x = PX(d)-16; d = E.y-cam4y+256; if (HI(d) >= 11) return; y = PX(d)-13; z = E.z > 0 ? PX(E.z) : 0;
    if (E.a) a |= 0x20; if (E.flash & 2) a |= 7; if (E.st == G_LIMP && (tick & 2)) x++; if (z > 3 && (tick & 1)) { put1(x, y, T_SHADOW, 6); put1(x+8, y, T_SHADOW, 6); } put2(x, y-z, E.tile+(f << 2), a); }
}

/* ---------------------------------------------------------------- the half-way guard. a = dungeon: every one adds a trick */
static const u8 w_hab[9] = { 0x01, 0x03, 0x05, 0x06, 0x0B, 0x0E, 0x17, 0x1D, 0x1F };      /* 1 charge, 2 rings, 4 leap, 8 fan, 16 blink */
static void warden(void) {
  u8 h = w_hab[E.a], i, f;
  if (E.st == 0) { b_start(70+E.a*8); return; }
  if (hitstop == 255) { b_draw(E.b, 4, 2); return; }
  if (b_dying()) { b_draw(3, 4, 2); return; } n_foes++;
  if (E.stun > 40) E.stun = 40; f = (tick & 8) ? 1 : 0;
  if (E.stun) { E.stun--; f = 3; }
  else switch (E.st) {
    case 1: b_to(p_x, p_y, 12); if (!--E.t) { do i = rnd() & 7; while (i > 4 || !(h & bit8[i]) || (i == b_last && (h & (h-1)) && (rnd() & 1))); b_last = i; E.st = 2+i; E.t = 36; E.b = b_aim(); if (i == 2) { E.vz = 60; } } break;
    case 2: f = 2; if (E.t > 12) { E.t--; E.x ^= 16; if (E.t == 12) { E.t2 = b_aim(); sfx(SFX_CHARGE); } } else { u16 nx = E.x+COS(E.t2), ny = E.y+SIN(E.t2); if (!(kfl[kind_at(nx+(COS(E.t2) > 0 ? 200 : -200), ny)] & (F_SOLID | F_LOW)) && !(kfl[kind_at(nx, ny+(SIN(E.t2) > 0 ? 200 : -160))] & (F_SOLID | F_LOW)) && ++b_n < 60) { E.x = nx; E.y = ny; } else { u8 cx = HI(nx+(COS(E.t2) > 0 ? 200 : -200)), cy = HI(ny); if (mkind[cell_at(cx, cy)] == K_CRATE) cell_break(cx, cy); b_n = 0; shake = 10; sfx(SFX_CRACK); E.stun = 40; E.st = 1; E.t = 60; } } break;      /* runs, and hits the wall */
    case 3: f = 2; if (!--E.t) { E.st = 1; E.t = 50; } else if (E.t == 24) b_ring(4, 24, 0, 0); else if (E.t == 8) b_ring(4, 24, 0, 2); break;
    case 4: f = 1; b_to(p_x, p_y, 22); E.z += E.vz; E.vz -= 2; if (E.z <= 0) { E.z = 0; shake = 10; sfx(SFX_BOOM); i = e_spawn(E_SHOCK, E.x, E.y, 0); if (i != NONE) EN(i)->dmg = E.dmg; E.stun = 26; E.st = 1; E.t = 50; } break;
    case 5: f = 2; if (!(E.t & 7)) { i = b_aim(); shot(E.x, E.y, i, 36, 1); shot(E.x, E.y, i+3 & 31, 34, 1); shot(E.x, E.y, i+29 & 31, 34, 1); sfx(SFX_ESHOT); } if (!--E.t) { E.st = 1; E.t = 50; } break;
    case 6: E.t--; if (E.t == 20) { fx(FX_PUFF, E.x, E.y); i = rnd() & 31; { u16 nx = p_x+COS(i)*12, ny = p_y+SIN(i)*12; if (HI(nx) > R.x+1 && HI(ny) > R.y+2 && HI(nx) < R.x+R.w-2 && HI(ny) < R.y+R.h-2) { E.x = nx; E.y = ny; } } fx(FX_PUFF, E.x, E.y); } if (E.t < 12 || !E.t) { E.st = 1; E.t = 20; } break;
  }
  E.b = f; b_touch(); b_draw(f, 4, 2);
}
/* ---------------------------------------------------------------- MOTHER BOUNTY: under a lid until it is pulled off with the tether */
static void bounty(void) {
  u8 i, f; i8 v;
  if (E.st == 0) { b_start(150); b_gloves(); E.pad = 1; return; }
  if (hitstop == 255) { b_draw(E.b, 6, 3); return; }
  if (b_dying()) { b_draw(1, 6, 3); return; }
  if (boss_hp < (boss_max >> 1) && !b_ph) { b_ph = 1; sfx(SFX_BOOM); shake = 16; fx(FX_BOOM, E.x, E.y-200); }
  if (E.pad == 1 && E.kn == 8) { E.pad = 0; b_t2 = 230; sfx(SFX_CRACK); fx(FX_STAR, E.x, E.y-300); shake = 8; E.st = 1; E.t = 40; } E.kn = 0;
  if (b_t2) { if (!--b_t2) { E.pad = 1; sfx(SFX_CLANK); } }
  f = E.pad ? 0 : 1; v = COS((ticks >> 2) & 31) >> 3; E.x = home_x+((i16)SIN((ticks >> 3) & 31) << 3); E.y = home_y+v*4;
  switch (E.st) {
    case 1: if (!--E.t) { do i = rnd() & 3; while (i == b_last); b_last = i; E.st = 2+i; E.t = 70; if (i == 1) { g_do(0, G_SLAM); if (b_ph) g_do(1, G_SLAM); } if (i == 3) g_do(p_x > E.x, G_SWEEP); } break;
    case 2: if (E.t == 60 || E.t == 40 || E.t == 20) { b_lob(E.x, E.y, (i16)(p_x-E.x) >> 4, (i16)(p_y-E.y) >> 4); if (b_ph) b_lob(E.x, E.y, ((i16)(p_x-E.x) >> 4)+(E.t & 32 ? 40 : -40), (i16)(p_y-E.y) >> 4); } if (!--E.t) { E.st = 1; E.t = 50; } break;
    case 3: case 5: if (!--E.t) E.t = 1; if (E.t == 1 && g_idle()) { E.st = 1; E.t = b_ph ? 20 : 40; } break;
    case 4: if (E.t == 60 && foes_alive(E_TENDER) < 2) { b_gift = E_TENDER; g_do(0, G_OFFER); if (b_ph) g_do(1, G_OFFER); } if (!--E.t) { E.st = 1; E.t = 60; } break;
  }
  E.b = f; b_touch(); b_draw(f, 6, 3);
}
/* what the rest have in common: 1 = nothing more to do this frame */
u8 hold(u16 hp, u8 f) BANKED {
  if (E.st == 0) { b_start(hp); return 1; }
  if (hitstop == 255) { b_draw(E.b, 6, 3); return 1; }
  if (b_dying()) { if (E.type) b_draw(f, 6, 3); return 1; }
  if (!b_ph && boss_hp < (boss_max >> 1)) { b_ph = 1; sfx(SFX_BOOM); shake = 14; fx(FX_BOOM, E.x, E.y-200); }
  if (b_t2) b_t2--;
  if (E.stun) { E.stun--; E.kn = 0; E.b = f; b_draw(f, 6, 3); return 1; }
  return 0;
}
u8 pick(u8 n) BANKED { u8 i; do i = rnd() & 7; while (i >= n || i == b_last); b_last = i; return i; }
void leap(u8 s) BANKED {      /* comes down where it was aimed; the ground answers */
  u8 i; b_to(p_x, p_y, s); E.z += E.vz; E.vz -= 3; if (E.z > 0) return;
  E.z = 0; E.vz = 0; shake = 12; sfx(SFX_BOOM); i = e_spawn(E_SHOCK, E.x, E.y+160, 0); if (i != NONE) EN(i)->dmg = E.dmg; E.st = 1; E.t = 46;
}
/* ---------------------------------------------------------------- LULL: asleep in the dark, and nothing hurts a dream. Fire wakes her, lamps keep her up, and she blows them out again */
static u8 lamps(u8 *near) {
  u8 i, n = 0; *near = NONE; for (i = 0; i < MAXE; i++) if (EN(i)->type == E_LAMP && EN(i)->st) { n++; if (*near == NONE || (rnd() & 1)) *near = i; } return n;
}
static void lull(void) {
  u8 i, n, k; static u8 goal;
  if (E.st == 0) { b_start(170); b_gloves(); E.pad = 1; return; } if (hold(0, 2)) return;
  n = lamps(&k); if (E.kn == 4) { b_t2 = 190; sfx(SFX_CRACK); fx(FX_STAR, E.x, E.y-240); } E.kn = 0;
  i = (b_t2 || n >= 2) ? 0 : 1; if (i != E.pad) { E.pad = i; sfx(i ? SFX_CLANK : SFX_CRACK); }
  E.b = E.pad ? 0 : 1; E.z = 60+(SIN((ticks >> 1) & 31) >> 1);
  switch (E.st) {
    case 1: b_to(home_x+((i16)COS((ticks >> 3) & 31) << 4), home_y+((i16)SIN((ticks >> 3) & 31) << 3), 12); if (!--E.t) { i = pick(5); E.st = 2+i; E.t = 80; goal = k; if (i == 1 && n == 0) E.st = 4; if (i == 2) { g_do(0, G_CLAP); g_do(1, G_CLAP); } if (i == 4) { if (foes_alive(E_LULLER) < 1+b_ph) { b_gift = E_LULLER; g_do(rnd() & 1, G_OFFER); } else E.st = 2; } } break;
    case 2: if (E.t == 60 || E.t == 36 || (b_ph && E.t == 12)) b_ring(4, 18, 5, (E.t >> 3) & 3); if (!--E.t) { E.st = 1; E.t = 56; } break;
    case 3: if (goal == NONE || EN(goal)->type != E_LAMP || !EN(goal)->st) { E.st = 1; E.t = 40; break; }      /* the lamp keeper's enemy */
      b_to(EN(goal)->x, EN(goal)->y, 26); if (b_near(EN(goal)->x, EN(goal)->y)) { EN(goal)->st = 0; EN(goal)->fr = 0; fx(FX_PUFF, EN(goal)->x, EN(goal)->y-80); sfx(SFX_STEAM); E.st = 1; E.t = 50; } break;
    case 4: case 6: if (!--E.t) E.t = 1; if (E.t == 1 && g_idle()) { E.st = 1; E.t = b_ph ? 24 : 44; } break;
    case 5: if (!(E.t & 15)) { i = b_aim()+(rnd() & 7)-3; shot(E.x, E.y, i, 40, 2); if (b_ph) shot(E.x, E.y, i+16, 40, 2); sfx(SFX_STEAM); } if (!--E.t) { E.st = 1; E.t = 50; } break;
  }
  b_touch(); b_draw(E.b, 6, 3);
}
/* ---------------------------------------------------------------- FOREMAN NINETY: walks at you like a wall. A charge cracks him; one that he swallows does better */
static void ninety(void) {
  u8 i, a;
  if (E.st == 0) { b_start(480); E.pad = 2; return; } if (hold(0, 2)) return;
  if (E.kn == 3) { E.pad = 0; b_t2 = 220; } E.kn = 0; if (E.pad != 2 && !b_t2) { E.pad = 2; sfx(SFX_CLANK); }
  E.b = (tick >> 3) & 1;
  if (b_ph && (ticks & 127) == 0) { b_ring(4, 20, 5, (ticks >> 7) & 3); sfx(SFX_CLANK); }      /* the hour strikes */
  switch (E.st) {
    case 1: b_to(p_x, p_y, b_ph ? 13 : 9); if (!--E.t) { i = pick(4); E.st = 2+i; E.t = 70; if (i == 0) { E.vz = 66; sfx(SFX_CHARGE); } if (i == 1) sfx(SFX_CHARGE); if (i == 3) E.t = 40; } break;
    case 2: E.b = 1; leap(b_ph ? 24 : 18); break;
    case 3: E.b = 2; E.t--;      /* breathes in, then out */
      for (i = 0; i < MAXE; i++) if (EN(i)->type == E_BOMB) { i16 x = (i16)(E.x-EN(i)->x), y = (i16)(E.y+60-EN(i)->y); if (x > -900 && x < 900 && y > -900 && y < 900) { EN(i)->x += x >> 4; EN(i)->y += y >> 4; if (x > -260 && x < 260 && y > -260 && y < 260) { EN(i)->type = 0; e_sx[i] = NONE; E.st = 6; E.t = 34; sfx(SFX_CHEST); break; } } }
      if (E.st == 3 && E.t < 34 && !(E.t & 3)) { a = b_aim(); for (i = 0; i < 3; i++) shot(E.x, E.y+80, a-3+i*3, 50, 4); if (!(E.t & 7)) sfx(SFX_FIRE); } if (E.st == 3 && !E.t) { E.st = 1; E.t = 60; } break;
    case 4: if (E.t == 60 || E.t == 40 || E.t == 20) { b_lob(E.x, E.y-200, (i16)(p_x-E.x) >> 4, (i16)(p_y-E.y) >> 4); if (b_ph) b_lob(E.x, E.y-200, ((i16)(p_x-E.x) >> 4)+(rnd() & 63)-32, ((i16)(p_y-E.y) >> 4)+(rnd() & 63)-32); } if (!--E.t) { E.st = 1; E.t = 60; } break;
    case 5: if (E.t > 14) { if (--E.t == 14) { E.t2 = b_aim(); sfx(SFX_CHARGE); b_n = 0; } } else { u16 nx = E.x+COS(E.t2), ny = E.y+SIN(E.t2); if (HI(nx) > R.x+2 && HI(nx) < R.x+R.w-3 && HI(ny) > R.y+2 && HI(ny) < R.y+R.h-4 && ++b_n < 48) { E.x = nx; E.y = ny; } else { shake = 10; sfx(SFX_CRACK); E.st = 1; E.t = 70; } } break;      /* clocks in, at a run */
    case 6: E.b = 1; if (!--E.t) { fx(FX_BOOM, E.x, E.y); fx(FX_BOOM, E.x-160, E.y-120); fx(FX_BOOM, E.x+160, E.y-120); shake = 16; sfx(SFX_BOOM); E.flash = 20; b_harm(24+(M.lvl << 2)+g.lv); if (E.st == B_DYING) break; E.pad = 3; b_t2 = 200; E.stun = 120; E.st = 1; E.t = 50; } break;
  }
  b_touch(); b_draw(E.b, 6, 3);
}
/* ---------------------------------------------------------------- DOCTOR MERCY: takes very good care of herself. Freeze the drip */
static void mercy(void) {
  u8 i, a;
  if (E.st == 0) { b_start(220); return; } if (E.pad == 3 && !E.stun) E.pad = 0; if (hold(0, 2)) return;
  if (E.kn == 5) { if (E.st == 5) { E.stun = 150; E.pad = 3; E.st = 1; E.t = 40; E.cool = 250; sfx(SFX_CRACK); fx(FX_STAR, E.x, E.y-240); } else if (!E.cool) { E.stun = 40; E.cool = 120; } } E.kn = 0;
  E.b = E.st == 1 ? 0 : 1; if (E.cool) E.cool--;
  switch (E.st) {
    case 1: a = b_aim(); if (dist < 60) a += 16; else if (dist < 90) a += 8; E.x += (i8)((i16)COS(a & 31)*13 >> 6); E.y += (i8)((i16)SIN(a & 31)*13 >> 6);
      if (HI(E.x) < R.x+3) E.x += 24; if (HI(E.x) > R.x+R.w-4) E.x -= 24; if (HI(E.y) < R.y+3) E.y += 24; if (HI(E.y) > R.y+R.h-5) E.y -= 24;
      if (!--E.t) { i = pick(3); E.st = 2+i; E.t = 64; if (boss_hp < boss_max-(boss_max >> 2) && !E.cool && (rnd() & 1)) { E.st = 5; E.t = 200; } if (E.st == 4 && foes_alive(E_DOSE)+foes_alive(E_DROP) > 2) E.st = 2; } break;
    case 2: if (E.t == 50 || E.t == 32 || E.t == 14) { a = b_aim(); for (i = 0; i < (b_ph ? 5 : 3); i++) shot(E.x, E.y-60, a+(i << 1)-(b_ph ? 4 : 2), 38, 1); sfx(SFX_ESHOT); } if (!--E.t) { E.st = 1; E.t = 50; } break;
    case 3: if (E.t > 30) { if (--E.t == 40) sfx(SFX_CHARGE); if (E.t == 30) { E.t2 = b_aim(); b_n = 0; } if (E.t > 40) E.x += (tick & 2) ? 12 : -12; } else { u16 nx = E.x+COS(E.t2), ny = E.y+SIN(E.t2); if (HI(nx) > R.x+2 && HI(nx) < R.x+R.w-3 && HI(ny) > R.y+2 && HI(ny) < R.y+R.h-4 && ++b_n < 40) { E.x = nx; E.y = ny; } else if (b_ph && b_n < 100) { E.t = 44; b_n = 100; } else { E.st = 1; E.t = 60; } } break;
    case 4: if (E.t == 40) { e_spawn(E_DOSE, E.x-320, E.y+100, 0); if (b_ph) e_spawn(E_DOSE, E.x+320, E.y+100, 0); sfx(SFX_CHEST); fx(FX_PUFF, E.x-320, E.y); } if (!--E.t) { E.st = 1; E.t = 50; } break;
    case 5: b_to(home_x, home_y, 30); if (b_near(home_x, home_y)) { E.b = 0; E.pad = 2; if (!(E.t & 7) && boss_hp < boss_max) { boss_hp += 1+(M.lvl >> 1); if (boss_hp > boss_max) boss_hp = boss_max; hud_dirty |= 1; fx(FX_STAR, E.x+((i16)(rnd() & 31)-16 << 4), E.y-300); } if (!(E.t & 31)) { sfx(SFX_HEAL); if (b_ph) b_ring(4, 22, 0, (E.t >> 5) & 3); } if (!--E.t) { E.pad = 0; E.st = 1; E.t = 50; E.cool = 250; } } break;
  }
  b_touch(); b_draw(E.b, 6, 3);
}
void boss_ai(void) BANKED {
  look(); if (E.type == E_GLOVE && E.src == NONE && E.cool) E.cool = 0;
  switch (E.type) { case E_GLOVE: glove(); break; case E_B_WARDEN: warden(); break; case E_B_BOUNTY: bounty(); break; case E_B_LULL: lull(); break; case E_B_NINETY: ninety(); break; default: mercy(); }
}
