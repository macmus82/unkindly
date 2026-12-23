/* Things that are here because they are fun: numbers that jump out of what you do, notes that climb, and all that came with them. */
#pragma bank 64
#include "game.h"
u8 hop_n;      /* stomps since Wren last stood on something */
/* ---------------------------------------------------------------- numbers */
static u8 po_t, po_k, po_new, po_n; static u16 po_x, po_y;
void coins_add(u16 n) BANKED { g.bolts += n; if (g.bolts > 9999) g.bolts = 9999; hud_dirty |= 1; }
void pop(u16 x, u16 y, u8 k) BANKED { po_x = x; po_y = y; po_t = 44; po_k = k; po_new = 1; po_n = 0; }
/* once a frame. The picture of the number is sent when there is a gap; until then the old one is not shown */
void pop_draw(void) BANKED {
  i16 y; if (!po_t) return;
  if (po_new) { if (!anim_dma(R_POP_BANK, R_POP+((u16)po_k << 6), 0x8E00, 4)) return; po_new = 0; return; }
  po_t--; if (po_n < 14) po_n++; y = (i16)((po_y >> 4)-camy)-(i16)(po_n+(po_n >> 1)); if (po_t < 10 && (po_t & 1)) return;
  spr_w((i16)((po_x >> 4)-camx)-8, y, T_POP, po_k == POP_UP ? 0x0B : 0x0E); spr_w((i16)((po_x >> 4)-camx), y, T_POP+2, po_k == POP_UP ? 0x0B : 0x0E);
}
/* the n-th in a row, without a pause: worth more every time, and the eighth is worth a tin */
void combo_up(u16 x, u16 y, u8 n) BANKED {
  static const u8 pay[8] = { 0, 2, 5, 10, 20, 30, 50, 50 }; if (!n) return;
  if (n > 8) { sfx(SFX_N0+7); pop(x, y, POP_10); coins_add(10); return; }      /* the eighth pays, the ones after it are only for joy */
  sfx(SFX_N0+n-1); if (n < 2) return; pop(x, y, n-2);
  if (HAT(H_PARTY)) { coins_add(pay[n-1]); shards(x, y, 4, 2+(tick & 3)); shards(x, y, 2, 6); }
  if (n == 8) { if (g.tins < g.tinmax) g.tins++; else coins_add(50); sfx(SFX_ONEUP); hud_dirty |= 1; return; }
  coins_add(pay[n-1]);
}
void hopped(u16 x, u16 y) BANKED { if (hop_n < 250) hop_n++; if (hop_n == 1) sfx(SFX_STOMP); else combo_up(x, y, hop_n); }
/* ---------------------------------------------------------------- coins */
u8 coin_n, coin_all; u16 joy_t, psw_t; static u8 co_c, co_t, joy_n, rung;
static const u8 hue[6][4] = { {31,8,4,0}, {31,20,2,0}, {28,29,4,0}, {6,28,10,0}, {8,18,31,0}, {24,10,31,0} };
static void coat(u8 h) { if (pj_n) return; pj[0] = obp[0]; pj[1] = obp[1]; pj[2] = h == NONE ? obp[2] : (u16)hue[h][0] | (u16)hue[h][1] << 5 | (u16)hue[h][2] << 10; pj[3] = obp[3]; pj_n = 1; }
void toys_in(void) BANKED {
  u8 x, y; const u8 *p; coin_n = coin_all = 0; psw_t = 0; co_c = co_t = 0; rung = 0; if (joy_t) { joy_t = 0; coat(NONE); }
  if (!side) return; mkind[C_BRICK] = K_BRICK;
  for (y = 0; y != M.h; y++) { p = (const u8 *)(0xD000+((u16)y << 8)); x = 0; do { if (*p++ == C_COIN) coin_all++; } while (++x != M.w); }
}
static void take(u8 cx, u8 cy) {
  if (cell_at(cx, cy) == C_COIN) coin_n++; set_cell(cx, cy, 0); if (!co_t) co_c = 0; sfx(SFX_C0+co_c); if (++co_c > 7) co_c = 4; co_t = 40;
  coins_add(CHIP(CH_MISER) && (coin_n & 1) ? 2 : 1); fx(FX_STAR, ((u16)cx << 8)+128, ((u16)cy << 8)+128);
}
/* every coin Wren's body is over. d: how far her sides reach */
static void sweep(u8 d) {
  static u8 i; static u16 x, y;
  for (i = 0; i != 4; i++) { x = i & 1 ? p_x+d : p_x-d; y = p_y-((i & 2) ? 200 : 60); if (HI(y) < M.h && kind_at(x, y) == K_COIN) take(HI(x), HI(y)); }
}
static void kick_all(void) {      /* the star: whatever Wren runs into goes flying */
  static u8 i, x, y; static ent_t *e;
  for (i = 0; i != MAXE; i++) {
    e = EN(i); if (!e->type || e_sx[i] == NONE || (e->fl & (EF_OBJ | EF_ALLY | EF_BOSS)) || e->type == E_PISTON) continue;
    x = e_sx[i] > p_sx ? e_sx[i]-p_sx : p_sx-e_sx[i]; y = e_sy[i] > p_sy ? e_sy[i]-p_sy : p_sy-e_sy[i]; if (x > e->w+10 || y > 20) continue;
    if (joy_n < 8) joy_n++; combo_up(e->x, e->y-240, joy_n); shards(e->x, e->y-120, 6, 6); e->pad = 0; e->fl &= ~(EF_ARMOR | EF_SHIELD); e_hit(i, 250, 9); if (e->type) e_hit(i, 250, 9); sfx(SFX_KICK); hitstop = 2; shake = 4; return; }
}
/* once a frame, after Wren has moved */
u8 p_still;
void toys_tick(void) BANKED {
  if (HAT(H_NIGHT) && !joy && p_st == PS_WALK && !p_fire && (side ? p_gnd : p_z <= 0)) { if (p_still < 40) { if (++p_still == 40) sfx(SFX_SNORE); } else if (!(tick & 63)) { fx(FX_LEAF, p_x+60, p_y-280); if (!(tick & 128)) sfx(SFX_SNORE); } } else p_still = 0;
  if (HAT(H_LAMP) && dark && lit < 4) lit = 4;
  if (co_t) co_t--; if (side && p_st != PS_DEAD) sweep(64);
  if (psw_t) { if (!--psw_t) { sweep(84); mkind[C_BRICK] = K_BRICK; sfx(SFX_BUMP); } else if (!((u8)psw_t & (psw_t > 160 ? 31 : 15))) sfx(SFX_TOCK); }
  if (joy_t) {
    if (p_st == PS_DEAD) joy_t = 1; else { if (p_inv < 3) p_inv = 3; kick_all(); if (!(tick & 7)) fx(FX_STAR, p_x+((rnd() & 127)-64), p_y-(rnd() & 255)); }
    if (!--joy_t) { coat(NONE); if (p_st != PS_DEAD) { music(M.mus); p_inv = 40; } } else if (joy_t > 90 || (joy_t & 4)) { if (!(tick & 3)) coat((u8)((u8)(tick >> 2) % 6)); } else coat(NONE); }
}
/* ---------------------------------------------------------------- the star, the button, the bell */
static void put_n(u8 at, u8 v) { if (v > 99) { toast_b[at++] = '0'+v/100; v %= 100; toast_b[at++] = '0'+v/10; } else if (v > 9) toast_b[at++] = '0'+v/10; toast_b[at] = '0'+v%10; }
static void ring(void) {
  u16 f; u8 far = HI(E.x) > in_x ? HI(E.x)-in_x : in_x-HI(E.x);
  shards(E.x, E.y-120, 12, 6); shards(E.x, E.y-120, 8, 3); if (rung || far < 20) { sfx(SFX_TADA); return; }
  rung = 1; sfx(SFX_CLEAR); if (M.cond > 27) flag_set(FL_CHALK1+M.cond-28); else g.cleared[M.cond >> 4] |= (u16)1 << (M.cond & 15); f = FL_STAR1+M.cond-1;
  if (coin_all && coin_n >= coin_all && !flag(f)) { toast("EVERY COIN! A STAR!"); pop(p_x, p_y-320, POP_50); flag_set(f); coins_add(50); }
  else { toast("ALL CLEAR!    OF"); put_n(11, coin_n); put_n(17, coin_all); pop(p_x, p_y-320, POP_10); coins_add(10); }
}
void toy_ai(void) BANKED {
  static const i8 sway[8] = { 0, 2, 3, 2, 0, -2, -3, -2 };
  switch (E.type) {
    case E_JOY:      /* it hangs in the air and turns every colour there is */
      E.z = 24+(SIN((tick >> 1) & 31) >> 2); E.att = 8 | (2+((tick >> 2) & 3)); if (!(tick & 15)) fx(FX_SPARK, E.x+((rnd() & 127)-64), E.y-(rnd() & 255));
      if (adx < 14 && ady < 20 && p_st != PS_DEAD) { joy_t = 540; joy_n = 0; E.type = 0; sleep_dead(E.src); shards(p_x, p_y-120, 12, 6); hitstop = 8; music(MUS_JOY); sfx(SFX_ONEUP); toast("OVERJOYED!"); } break;
    case E_PSW:      /* stomp on it: for ten seconds every brick is a coin */
      if (E.st) { E.fr = NONE; if (!psw_t) { E.st = 0; E.fr = 0; fx(FX_PUFF, E.x, E.y-100); } break; }
      E.fr = 0; if (psw_t) { E.st = 1; break; }
      if (adx < 14 && !p_gnd && p_vy > 0 && pdy < -4 && pdy > -19) { psw_t = 600; mkind[C_BRICK] = K_COIN; E.st = 1; p_vy = -44; hitstop = 5; shake = 10; sfx(SFX_TADA); fx(FX_PUFF, E.x, E.y-100); shards(E.x, E.y-60, 8, 2); } break;
    case E_BELL:     /* at both ends. The one Wren did not start from says that she is through */
      E.fr = 0; if (E.t) { E.t--; E.x = ((u16)E.kn << 8)+128+((i16)sway[(E.t >> 2) & 7] << 4)*(E.t > 40 ? 1 : 0); if (E.t & 4 && E.t < 41) E.x += 16; break; }
      E.kn = HI(E.x); E.x = ((u16)E.kn << 8)+128; if (adx < 13 && ady < 17) { E.t = 70; ring(); } break;
  }
}
