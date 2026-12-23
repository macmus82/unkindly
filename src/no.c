/* Saying NO. Nobody in this world remembers how; Wren never learnt not to. B pressed at the very moment something arrives sends it back.
   Pressing it over and over does nothing: a no that is always there means nothing. NERVE fills with every no, stomp and win; when it is full, the next no is a big one. */
#pragma bank 12
#include "game.h"
u8 p_no, no_cd, no_b, no_big, nerve, chain, chain_t, dim_t; static u16 chain_b;
void no_press(void) BANKED { if (!no_cd && p_st != PS_DEAD && p_st != PS_FALL) p_no = CHIP(CH_BACK) ? 13 : 9; no_cd = 20; }
void nerve_add(u8 n) BANKED { if (nk[NK_LOUD]) n <<= 1; if (HAT(H_WIG)) n <<= 1; nerve += n; if (nerve > NERVE) nerve = NERVE; hud_dirty |= 1; }
static void said(void) {
  u8 i; if (nk[NK_RING]) { i = e_spawn(E_SHOCK, p_x, p_y, 2); if (i != NONE) EN(i)->t = 4; } if (CHIP(CH_OWL)) pl_heal(1);
  if (g.q[Q_SWAP] == 255 && !yo) yo = 1; no_b = 34; if (p_no < 5) p_no = 5; if (p_inv < 14) p_inv = 14; hitstop = 5; p_heat = p_heat > 8 ? p_heat-8 : 0; if (p_over > 20) p_over = 20; if (g.nos < 9999) g.nos++; if (g.nos == 3) flag_set(FL_NO3); hud_dirty |= 1;
  if (nerve >= NERVE) { nerve = 0; no_big = 1; } else { nerve_add(CHIP(CH_VOICE) ? 6 : 4); sfx(SFX_REFUSE); }
}
/* one of their shots, on its way back to whoever is nearest */
void no_shot(u8 i) BANKED {
  u8 j, a, m = NONE, bd = 255, dx, dy; s_t[i] = 0;
  if (s_k[i] == 2 || s_k[i] == 4) { fx(FX_PUFF, q_x, q_y); if (!(no_b)) said(); return; }      /* gas and flame are only blown away */
  for (j = 0; j < MAXE; j++) { if (e_sx[j] == NONE || !EN(j)->type || (EN(j)->fl & (EF_OBJ | EF_ALLY))) continue; dx = e_sx[j] > p_sx ? e_sx[j]-p_sx : p_sx-e_sx[j]; dy = e_sy[j] > p_sy ? e_sy[j]-p_sy : p_sy-e_sy[j]; dx >>= 1; dx += dy >> 1; if (dx < bd) { bd = dx; m = j; } }
  if (m == NONE) a = angle(-q_vx, -q_vy); else a = angle((i8)((i16)((i16)e_sx[m]-p_sx) >> 1), (i8)((i16)((i16)e_sy[m]-6-p_sy) >> 1));
  pl_bat(q_x, q_y, a); fx(FX_SPARK, q_x, q_y); said();
}
/* E ran into Wren at the wrong moment. 1 = it was told */
u8 no_touch(void) BANKED {
  u8 d = 4+(g.lv >> 1);
  if (E.pad || E.type == E_PISTON) return 0;
  E.stun = 80; E.flash = 12; E.fl &= ~EF_ARMOR; E.st = 0; E.t = 0; E.cool = 70; E.hp = E.hp > d ? E.hp-d : 1; if (!side) { E.x += pdx > 0 ? -80 : 80; if (kfl[kind_at(E.x, E.y)] & (F_SOLID | F_LOW | F_HOLE)) E.x += pdx > 0 ? 80 : -80; }
  fx(FX_STAR, E.x, E.y-160); said(); return 1;
}
/* the same for a Hand: it hurts a little, and Wren gets out from under it */
u8 no_boss(void) BANKED { said(); p_inv = 40; k_vx = pdx > 0 ? 34 : -34; k_vy = pdy > 0 ? 34 : -34; fx(FX_STAR, E.x, E.y-200); return 5+(g.lv >> 1); }
/* the big one: every shot on the screen is gone, and everybody has heard it */
static void refuse(void) {
  u8 i; no_big = 0; for (i = 0; i < MAXS; i++) if (s_t[i]) { s_t[i] = 0; if (i < 6) fx(FX_STAR, s_x[i], s_y[i]); }
  for (i = 0; i < MAXE; i++) if (EN(i)->type && e_sx[i] != NONE && !(EN(i)->fl & (EF_OBJ | EF_ALLY))) { e_hit(i, 14+g.lv+(g.lv >> 1), 8); if (EN(i)->type && !(EN(i)->fl & (EF_BOSS | EF_OBJ)) && EN(i)->stun < 90) EN(i)->stun = 90; }
  i = e_spawn(E_SHOCK, p_x, p_y, 1); if (i != NONE) EN(i)->t = 4; shake = 18; hitstop = 9; no_b = 60; p_inv = 50; sfx(SFX_NOBIG); dim_t = 16; pal_push(2, 8);
}
static u8 bu_t[3]; static u16 bu_x[3], bu_y[3];      /* what is about to go off, one after the other: a blast inside a blast inside a blast would be too much for the stack */
/* nothing half said is taken along: to another map, or (all) to another game */
void no_clear(u8 all) BANKED { bu_t[0] = bu_t[1] = bu_t[2] = 0; no_big = p_no = dim_t = yo = 0; if (all) nerve = chain = chain_t = 0; }
/* once a frame, from both views */
void no_tick(void) BANKED {
  if (p_no) p_no--; if (no_cd) no_cd--; if (no_b) no_b--;
  if (joyp & J_B) no_press();
  { u8 i; for (i = 0; i < 3; i++) if (bu_t[i] && !--bu_t[i]) { pl_blast(bu_x[i], bu_y[i], 24, 5+(g.lv >> 1)+(nk[NK_BURST] << 2)); break; } }
  if (no_big) refuse();
  if (dim_t && !--dim_t) pal_push(bg_lv, 8);
  if (nerve >= NERVE && !(tick & 7)) hud_dirty |= 1;
  if (chain_t && !--chain_t) { if (chain >= 4) { static char m[] = "00 IN A ROW! +000"; u8 b; u16 v = (u16)chain*(NIGHT ? 3 : 3+M.lvl); if (HAT(H_PARTY)) v <<= 1; if (v > 999) v = 999; coins_add(v); b = chain > 99 ? 99 : chain; m[0] = b > 9 ? '0'+b/10 : ' '; m[1] = '0'+b % 10; m[14] = '0'+v/100; v %= 100; m[15] = '0'+v/10; m[16] = '0'+v % 10; toast(m); sfx(SFX_COIN); } chain = 0; }
}
/* ---------------------------------------------------------------- bits that fly off */
#define MAXD 6
static u8 d_t[MAXD], d_p[MAXD], d_i; static u16 d_x[MAXD], d_y[MAXD]; static i8 d_vx[MAXD], d_vy[MAXD];
void shards(u16 x, u16 y, u8 n, u8 pal) BANKED {
  u8 a = rnd() & 31; for (; n; n--) { if (++d_i == MAXD) d_i = 0; d_x[d_i] = x; d_y[d_i] = y; d_vx[d_i] = COS(a) >> 1; d_vy[d_i] = (SIN(a) >> 1)-22; a = (a+9) & 31; d_t[d_i] = 22+(rnd() & 7); d_p[d_i] = pal; }
}
void juice(void) BANKED {
  static u8 i, t, x; static u16 d;
  for (i = 0; i != MAXD; i++) { t = d_t[i]; if (!t) continue;
    if (!hitstop) { d_t[i] = t-1; d_x[i] += d_vx[i]; d_y[i] += d_vy[i]; d_vy[i] += 3; }
    d = d_x[i]-cam4x+256; if (HI(d) >= 12) continue; x = PX(d); d = d_y[i]-cam4y+128; if (HI(d) >= 10) continue;
    if (t > 6 || (t & 1)) put1(x-12, PX(d), T_SHARD+((t >> 1) & 2), 8 | d_p[i]); }
}
/* one more machine is down */
void no_kill(u16 x, u16 y, u8 tr) BANKED {
  u8 a; if (nk[NK_BURST] || CHIP(CH_SPLINT)) for (a = 0; a < 3; a++) if (!bu_t[a]) { bu_t[a] = 5+(a << 1); bu_x[a] = x; bu_y[a] = y+40; break; }
  nerve_add(1); if (chain < 250) chain++; chain_t = 170; if (hitstop < 2) hitstop = 2; shards(x, y, tr ? 6 : 3, tr ? 6 : 4);
  if (!tr) return;
  hitstop = 6; toast("UPDATE REJECTED"); nerve_add(5);
  if (tr == TR_LAST) { for (a = 0; a < 32; a += 4) shot(x, y, a, 26, 0); sfx(SFX_BOOM); }
}
/* ---------------------------------------------------------------- UPDATED machines: one in eleven has had the newest version put in, and wants you to know */
u8 tr_seed;
void tr_put(u8 i, u8 k) BANKED {
  ent_t *e = EN(i); if ((e->fl & (EF_OBJ | EF_BOSS | EF_ALLY)) || e->type == E_PISTON || e->type == E_DROP || e->type == E_CANNON || e->type == E_LEAPER) return;
  if (k == TR_WARD && ((e->fl & EF_NOSTOMP) || side)) k = TR_SWIFT;
  e->hp = e->hp > 160 ? 250 : e->hp+(e->hp >> 1); e->xp = e->xp > 50 ? 200 : e->xp << 2; e_tr[i] = k;
}
u8 tr_pick(u8 i) BANKED {      /* i: the slot of one that has just woken. The same one on the same visit gets the same answer */
  static const u8 one_in[4] = { 11, 8, 5, 4 }; u8 r = (u8)(EN(i)->src*37)+tr_seed; e_tr[i] = TR_NONE; if (M.lvl < 1 || r % one_in[(g.ngp & 3)+(sky > 5 && g.ngp < 3 ? 1 : 0)] != 3) return TR_NONE;      /* the second time round there are many more of them, and at night */
  tr_put(i, 1+((r >> 4) & 3)); return e_tr[i];
}
/* the mark over its head, and helping the others. E is the one being worked on */
void tr_tick(u8 i) BANKED {
  static const u8 pal[5] = { 0, 6, 2, 3, 4 }; u8 k = e_tr[i], j; ent_t *e;
  if (e_sx[i] == NONE) return;
  if (E.fr != NONE) spr_w((i16)((E.x >> 4)-camx)-4, (i16)((E.y >> 4)-camy)-(E.z > 0 ? E.z >> 4 : 0)-30+((tick >> 3) & 1), T_ELITE, 8 | pal[k]);
  if (k == TR_HELP && !(tick & 127)) for (j = 0; j < MAXE; j++) { e = EN(j); if (j != i && e->type && e_sx[j] != NONE && !(e->fl & (EF_OBJ | EF_BOSS | EF_ALLY)) && e->hp < 40) { e->hp += 6; fx(FX_STAR, e->x, e->y-200); sfx(SFX_HEAL); } }
}
