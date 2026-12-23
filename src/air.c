/* The sky over open country: what time it is, and what is coming down. The clock is the one that counts the minutes played: sixteen of them are a day.
   At night the lamps and the fronts of the houses are lit, and machines are more likely to have been UPDATED: that is when they do it. */
#pragma bank 14
#include "game.h"
#define MAXA 8
static __at(0xC0D8) u8 a_x[MAXA]; static __at(0xC0E0) u8 a_y[MAXA]; static __at(0xC0E8) u8 a_t[MAXA];
#define FIRST (M.mode == M_DUNGEON && (M.dk & 4))      /* last night: fireflies, and the colours are night colours already */
u8 sky /* 0 noon .. 8 night */, wet; static u8 a_k, lx, ly;
enum { W_LEAF, W_FLY, W_SNOW, W_EMBER, W_RAIN, W_WIND, W_PAPER, W_CONF, W_DATA };
static const u8 byday[9] = { W_LEAF, W_FLY, W_EMBER, W_SNOW, W_WIND, W_CONF, W_PAPER, W_LEAF, W_DATA }, bynight[9] = { W_FLY, W_FLY, W_EMBER, W_SNOW, W_FLY, W_CONF, W_PAPER, W_FLY, W_DATA };
/* how many, tile, colours, what turns it over; how far and how often it goes across and down */
typedef struct { u8 n, t, p, turn; i8 vx; u8 mx; i8 vy; u8 my, sway; } air_t;
static const air_t kinds[9] = {
  { 4, T_LEAF, 3, 8, -1, 1, 1, 1, 1 }, { 6, T_AMB, 14, 0, 1, 7, -1, 7, 1 }, { 7, T_AMB, 12, 0, -1, 3, 1, 0, 1 }, { 5, T_AMB, 14, 0, 1, 3, -1, 0, 1 }, { 8, T_RAIN, 12, 0, -3, 0, 7, 0, 0 },
  { 4, T_LEAF, 4, 4, -3, 0, 1, 3, 1 }, { 4, T_SHARD, 12, 8, -1, 3, 1, 1, 1 }, { 6, T_SHARD, 8, 4, 1, 3, 1, 0, 1 }, { 6, T_AMB, 8, 0, 0, 0, -1, 0, 0 } };
static const u8 tint[9][3] = { { 8, 8, 8 }, { 8, 8, 7 }, { 8, 7, 6 }, { 8, 6, 6 }, { 7, 6, 6 }, { 6, 5, 6 }, { 5, 5, 7 }, { 4, 5, 6 }, { 3, 4, 6 } };
static u8 when(void) {
  u8 m = (u8)g.hours & 15, s = (u8)(g.sec << 1)/15; if (M.region == 1 || M.region == 8) return 0;      /* Stillwater is always asleep, and nobody ever turns the Crown off */
  return m < 8 || m == 15 ? 0 : m == 8 ? s+1 : m == 14 ? 7-s : 8;
}
static u8 rains(void) { return (M.region == 0 || M.region == 4 || M.region == 7) && (u8)((u8)(g.hours >> 1)+M.region+M.region) % 7 == 3; }
static void colours(void) {
  u8 i, r, gr, b; const u8 *t = tint[sky]; u16 c; a_k = wet ? W_RAIN : sky > 5 || FIRST ? bynight[M.region] : byday[M.region];
  pal_day(bgp); if (!(sky | wet)) return; r = t[0]; gr = t[1]; b = t[2]; if (wet) { r = r > 4 ? r-2 : 3; if (gr > 4) gr--; if (b > 7) b--; }
  for (i = 0; i < 24; i++) { c = bgp[i]; bgp[i] = (u8)((u8)((u8)c & 31)*r) >> 3 | (u16)((u8)((u8)((u8)(c >> 5) & 31)*gr) >> 3) << 5 | (u16)((u8)((u8)((u8)(c >> 10) & 31)*b) >> 3) << 10; }
  if (sky > 4) { bgp[20] = 0x2A9A; bgp[16] = 0x21D3; }      /* somebody has put the lights on */
}
void air_in(void) BANKED { u8 i; sky = wet = 0; if (M.mode == M_FIELD) { sky = when(); wet = rains(); } else if (!FIRST) return; colours(); for (i = 0; i < MAXA; i++) { a_x[i] = rnd(); a_y[i] = rnd(); a_t[i] = i << 1; } }
void air_tick(void) BANKED {
  static u8 i, x, y, n, k, tl, p, cx, cy; static const air_t *a;
  if (M.mode != M_FIELD && !FIRST) return;
  if (!(tick & 63) && !FIRST) { x = when(); y = rains(); if (x != sky || y != wet) { sky = x; wet = y; colours(); pal_push(bg_lv, 8); } }
  a = &kinds[a_k]; n = a->n; if (oam_n > 26) n >>= 1; cx = (u8)camx-lx; cy = (u8)camy-ly; lx = (u8)camx; ly = (u8)camy; tl = a->t; p = a->p;
  for (i = 0; i != n; i++) {
    x = a_x[i]-cx; y = a_y[i]-cy; k = tick+(i << 5);
    if (a_k == W_RAIN) {
      if (!--a_t[i]) { x = rnd(); y = rnd() & 63; a_t[i] = 13+(y & 7); }
      if (a_t[i] > 4) { x -= 3; y += 7; tl = T_RAIN; } else tl = T_AMB;
    } else {
      if (!(k & a->mx)) x += a->vx; if (!(k & a->my)) y += a->vy; if (a->sway && (k & 1)) { u8 w = (k >> 4) & 7; if (w < 2) x++; else if (w > 3 && w < 6) x--; }
      if (a->turn) tl = a->t+((k & a->turn) ? 2 : 0);
    }
    if (x > 175) x += x < 216 ? 80 : 176; if (y > 143) y += y < 200 ? 112 : 144;
    a_x[i] = x; a_y[i] = y;
    if (a_k == W_FLY && (k & 72) < 64) continue;      /* fireflies go on and off */
    put1(x, y+8, tl, a_k == W_CONF ? 8 | (1+(i & 3)) : p);
  }
}
