/* What Wren has on her string: it hops along behind her from town to town. And what the string is for in the end: Moth flies out on it, and always comes back. */
#pragma bank 65
#include "game.h"
#include "pets.h"
u8 pet_now, yo; i16 yo_x, yo_y;
static i16 px, py; static u16 was;
void pet_draw(void) BANKED {
  static const u8 hop[8] = { 0, 2, 4, 5, 5, 4, 2, 0 };
  static u8 k, m, n, a; static i16 x, y, u, v;
  if (p_hide || p_st == PS_FALL || p_st == PS_DEAD) return; k = g.q[Q_SWAP]; x = (i16)(p_x >> 4); y = (i16)(p_y >> 4);
  if (k != pet_now) { if (anim_dma(R_PET_BANK, R_PET+((u16)(k-1) << 5), 0x8000+((u16)T_BOB << 4), 2)) pet_now = k; return; }
  u = x-px; v = y-py; if (u > 90 || u < -90 || v > 90 || v < -90) { px = x+(p_dir == 3 ? -15 : p_dir == 2 ? 15 : 0); py = y+(p_dir == 0 ? -13 : p_dir == 1 ? 12 : 0); u = v = 0; } m = (u8)((u < 0 ? -u : u)+(v < 0 ? -v : v)); a = 0;
  if (m > 17) { px += u > 7 ? u >> 3 : u < -7 ? -(-u >> 3) : 0; py += v > 7 ? v >> 3 : v < -7 ? -(-v >> 3) : 0; a = hop[(tick >> 1) & 7]; }
  k--; x = px-camx; y = py-camy; n = 0;
  if (k == 4) { a = 12+((tick >> 4) & 1); n = tick & 15; spr_w(x-7, y-a-2+n, T_DOT, 4); spr_w(x+1, y-a-2+(n+8 & 15), T_DOT, 4); }      /* the cloud floats, and drips */
  else if (k == 6) a = (a >> 1)+((tick >> 3) & 1);
  if ((u8)ticks != (u8)was) { was = ticks;      /* not while people are talking */
    if (k == 0 && (ticks & 127) < 12) a = 2; if (k == 3 && !(ticks & 255)) { fx(FX_PUFF, (u16)px << 4, (u16)(py-14) << 4); sfx(SFX_POP); } if (k == 1 && !(ticks & 1023)) sfx(SFX_TOCK); }
  if (k == 1 && (ticks & 1023) < 40) x += (tick >> 1) & 1;
  y -= 14+a; n = pet_pal[k] | 8; if (pet_w[k]) { spr_w(x-8, y, T_BOB, n); spr_w(x, y, T_BOB, n | 0x20); } else spr_w(x-4, y, T_BOB, n);
  u = (i16)(p_x >> 4)-camx; v = (i16)(p_y >> 4)-camy-(p_z > 0 ? p_z >> 4 : 0)-8; y += 8; if (m > 14) spr_w(((u+x) >> 1)-4, ((v+y) >> 1)-5, T_DOT, 1);      /* the string */
}
/* the same trick in a fight: a NO, and off goes Moth to whoever is nearest, and to the next, and the next, and home again */
static u16 seen; static u8 left, at, yt;
static u8 off(u8 a, u8 b) { return a > b ? a-b : b-a; }
static void next(void) {
  static u8 j, d, b, x, y; at = NONE; yt = 0; b = 110; x = (u8)(yo_x-camx); y = (u8)(yo_y-camy); yo = 3; if (!left) return;
  for (j = 0; j != MAXE; j++) { if (e_sx[j] == NONE || !EN(j)->type || (EN(j)->fl & (EF_OBJ | EF_ALLY)) || (seen & ((u16)1 << j))) continue; d = (off(e_sx[j], x) >> 1)+(off(e_sy[j], y) >> 1); if (d < b) { b = d; at = j; } }
  if (at != NONE) { yo = 2; left--; }
}
void yo_tick(void) BANKED {
  static i16 u, v; static u8 a; ent_t *e;
  if (yo == 1) { yo_x = (i16)(p_x >> 4); yo_y = (i16)(p_y >> 4)-14; seen = 0; left = 3; next(); if (yo == 3) { yo = 0; return; } }
  if (yo == 2 && (e_sx[at] == NONE || !EN(at)->type)) next();
  if (yo == 2) { u = (i16)e_sx[at]+camx; v = (i16)e_sy[at]+camy-8; } else { u = (i16)(p_x >> 4); v = (i16)(p_y >> 4)-16; }
  u -= yo_x; v -= yo_y; yt++;
  if (u < 9 && u > -9 && v < 9 && v > -9) {
    if (yo == 3) { yo = 0; return; }
    e = EN(at); seen |= (u16)1 << at; fx(FX_STAR, (u16)yo_x << 4, (u16)yo_y << 4); e_hit(at, 4+(g.lv >> 1), 8); if (e->type && !(e->fl & (EF_BOSS | EF_OBJ)) && e->stun < 40) e->stun = 40; next(); return;
  }
  if (yt > 50) { if (yo == 3) yo = 0; else { seen |= (u16)1 << at; next(); } return; }
  if (u > 120) u = 120; else if (u < -120) u = -120; if (v > 120) v = 120; else if (v < -120) v = -120;
  a = angle((i8)u, (i8)v); yo_x += (i16)COS(a)*7 >> 6; yo_y += (i16)SIN(a)*7 >> 6;
  spr_w(((yo_x+(i16)(p_x >> 4)) >> 1)-camx-4, ((yo_y+(i16)(p_y >> 4)-10) >> 1)-camy-8, T_DOT, 1);
}
