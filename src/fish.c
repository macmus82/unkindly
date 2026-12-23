/* Fishing. Throw, wait for the float to go right under, pull while it rests, let go while it pulls, and when it jumps say what Wren always says when something jumps at her.
   The world stands still meanwhile: nobody walks up from behind. */
#pragma bank 12
#include "game.h"
#include "fish.h"
extern u8 no_b; void script_run(u16 id) BANKED;
#define FISH_M ((u16)g.more[5] | (u16)g.more[6] << 8)
u8 fishes(void) BANKED { u8 i, n = 0; u16 m = FISH_M; for (i = 0; i != 10; i++) { if (m & 1) n++; m >>= 1; } return n; }
static i16 hx, hy, bx, by, qx, qy; static u8 away, dir, kind; u8 fi_ten, fi_ph, fi_on;      /* the hand, the float, whatever is drawn, how far out it still is, how tight the line is */
static const i8 ux[4] = { 0, 0, -1, 1 }, uy[4] = { 1, -1, 0, 0 };
/* what else is to be seen, and the line. Drawn after Wren: only ten small pictures fit next to each other, and if one has to go it had better be a bit of string */
static u8 li[12], ln, slack, bye;      /* bye: B was pressed while nobody was asking */
static void put(i16 x, i16 y, u8 t, u8 a) { u8 *p = li+(ln << 2); if (ln == 3) return; ln++; p[0] = (u8)(x-camx); p[1] = (u8)(y-camy); p[2] = t; p[3] = a; }
/* the line says how it feels: white, yellow, red */
void fish_draw(void) BANKED {
  u8 i, p; u8 *q = li; i16 x, y; for (i = ln; i; i--) { if (q[1] < 144) spr_w(q[0], q[1], q[2], q[3]); q += 4; }
  if (slack == 2) return; p = fi_ten < 45 ? 4 : fi_ten < 75 ? 6 : 2; if (fi_ten > 88 && (tick & 2)) p = 7;
  spr_w(hx-camx+(dir == 2 ? -9 : dir == 3 ? 1 : -1), hy-camy-14, T_LINK, 6);
  for (i = 1; i != 5; i++) { x = hx+((qx-hx)*i)/5; y = hy-6+((qy-hy+6)*i)/5; if (slack) y += i == 1 || i == 4 ? 2 : 4; else if (tick & i & 1) y++; spr_w(x-camx-4, y-camy-8, T_DOT, p); }
}
static void show(u8 s) { slack = s; if (no_b) no_b--; hud_update(); world_frame(); ln = 0; }
static void rest(u8 n) { while (n) { n--; input(); if (joyp & J_B) bye = 1; show(1); } }
static void at(u8 d, i8 s) { bx = hx+ux[dir]*(i16)(12+(d >> 2)+(d >> 4))+(ux[dir] ? 0 : s); by = hy+uy[dir]*(i16)(10+(d >> 2)+(d >> 5))+(ux[dir] ? s : 0); }
static u8 cast(void) {      /* 1: something is on the hook */
  u8 t, n, w; sfx(SFX_REEL); at(100, 0);
  for (t = 0; t != 24; t++) { qx = hx+((bx-hx)*(i16)t)/24; qy = hy-8+((by-hy+8)*(i16)t)/24-((t*(24-t)) >> 2); input(); if (joyp & J_B) bye = 1; put(qx-4, qy-12, T_BALLN, 10); show(1); }
  if (bye) return 0;
  sfx(SFX_SPLASH); fx(FX_SPLASH, (u16)bx << 4, (u16)by << 4); qx = bx; qy = by; n = 1+(rnd() & 1);
  for (;;) {
    w = 40+(rnd() & 63);
    for (t = 0; t != w; t++) { input(); if (joyp & J_B) return 0; if (joyp & J_A) { toast("TOO SOON."); sfx(SFX_DRY); rest(20); return 2; } put(qx-4, qy-12+((tick >> 4) & 1), T_BALLN, 10); put(qx-4+((t >> 2) & 7), qy-6, T_SHADOW, 6); show(1); }
    if (!n) break; n--;
    sfx(SFX_TOCK); for (t = 0; t != 12; t++) { input(); if (joyp & J_B) return 0; if (joyp & J_A) { toast("THAT WAS A NIBBLE."); sfx(SFX_DRY); rest(20); return 2; } put(qx-4, qy-10, T_BALLN, 10); show(1); }      /* only having a taste */
  }
  sfx(SFX_BITE); fx(FX_SPLASH, (u16)bx << 4, (u16)by << 4); shake = 4;
  for (t = 0; t != 34; t++) { input(); put(hx-4, hy-38, T_BANG, 0x0E); if (joyp & J_A) return 1; if (joyp & J_B) return 0; show(0); }
  toast("IT ATE THE BAIT."); sfx(SFX_GIGGLE); rest(16); return 2;
}
static u8 fight(void) {      /* 1: it is ours. 2: gone. good: how often it heard a NO */
  u8 t, w, z, said, k, cd = 0; i8 s; away = 100; fi_ten = 20; fi_ph = 0; t = 0; w = 50; said = 0; hitstop = 0;
  for (;;) {
    input(); if (cd) cd--; z = 0; s = fi_ph == 1 ? ((tick & 4) ? 5 : -5) : ((tick >> 3) & 3)-1;
    if (fi_ph == 2) {      /* in the air */
      z = (u8)(((u16)t*(40-t)) >> 3);
      if (joyp & J_B && !said && t > 5 && t < 34) { said = 1; no_b = 34; away = away > 24 ? away-24 : 1; fi_ten = fi_ten > 35 ? fi_ten-35 : 0; sfx(SFX_REFUSE); shake = 5; fx(FX_STAR, (u16)bx << 4, (u16)(by-z) << 4); shards((u16)bx << 4, (u16)(by-z) << 4, 4, 4); }
      if (joyp & J_A) { fi_ten += 24; sfx(SFX_CLANK); }
    } else if (joyp & J_A) { sfx(SFX_REEL); if (fi_ph) { fi_ten += 15; away--; } else if (cd) fi_ten += 5; else { cd = 5; fi_ten += 3; away = away > 5 ? away-5 : 0; } }      /* a hand that never rests only wears out the line */
    if (fi_ph == 1) { if (!(t & 3)) { fi_ten++; if (away < 120) away++; } if (!(t & 7)) fx(FX_SPLASH, (u16)bx << 4, (u16)by << 4); } else if (fi_ten && (t & 1)) fi_ten--;
    if (fi_ten > 99) { sfx(SFX_CRACK); toast("SNAP! IT GOT AWAY."); shake = 8; fi_ten = 0; rest(1); return 2; } if (!away) return 1;
    at(away, s); qx = bx; qy = by-z;
    if (fi_ph == 2) { put(qx-4, qy-12, T_FLOW, 8 | fish_p[kind] | (t > 20 ? 0x40 : 0)); if (t < 32 && !said && (tick & 4)) put(hx-4, hy-38, T_BANG, 0x0A); }
    else { k = (tick >> 2) & 1; put(qx-8+k, qy-7, T_SHADOW, 6); put(qx-1-k, qy-7, T_SHADOW, 6); }
    show(0);
    if (++t >= w) { t = 0; k = rnd() & 3;
      if (fi_ph == 0) { fi_ph = k < 2 ? 1 : 2; if (fi_ph == 2) { w = 40; said = 0; sfx(SFX_JUMP); fx(FX_SPLASH, (u16)bx << 4, (u16)by << 4); } else { w = 34+kind+kind+(rnd() & 15); sfx(SFX_SPLASH); } }
      else { if (fi_ph == 2) { sfx(SFX_SPLASH); fx(FX_SPLASH, (u16)bx << 4, (u16)by << 4); if (!said) away = away > 110 ? 120 : away+8; } fi_ph = 0; w = 74-kind*3-(rnd() & 15); } }
  }
}
#define HELD put((i16)(p_x >> 4)-4, (i16)(p_y >> 4)-(hat_on ? 42 : 36), T_FLOW, 8 | fish_p[n])
static void got(void) {
  char m[21]; u8 t, c, n, i; n = kind; sfx(SFX_SPLASH);
  for (t = 0; t != 20; t++) { qx = bx+((hx-bx)*(i16)t)/20; qy = by+((hy-30-by)*(i16)t)/20-((t*(20-t)) >> 2); put(qx-4, qy-8, T_FLOW, 8 | fish_p[n]); show(1); }
  p_fr = HF_HOLD; sfx(SFX_TADA); shards(p_x, p_y-400, 6, 6); c = fish_cm[n]+(rnd() & 15);
  for (i = 0; i != 12; i++) m[i] = fish_n[n][i]; m[12] = ' '; m[13] = ' '; m[14] = c > 99 ? '0'+c/100 : ' '; t = c%100; m[15] = c > 9 ? '0'+t/10 : ' '; m[16] = '0'+t%10; m[17] = ' '; m[18] = 'C'; m[19] = 'M'; toast(m); i = c > g.more[7]; if (i) g.more[7] = c;
  for (t = 0; t != 70; t++) { input(); if (t > 24 && (joyp & J_A)) break; HELD; show(2); } HELD;      /* and she goes on holding it while they talk about it */
  if (FISH_M & ((u16)1 << n)) { coins_add(8+(n << 2)); sfx(SFX_COIN); if (i) toast("YOUR BIGGEST SO FAR!"); }
  else { if (n > 7) g.more[6] |= bit8[n-8]; else g.more[5] |= bit8[n]; script_run(SCR_FISH0+n); }
  p_fr = ln = 0;
}
void fish(u8 k) BANKED {
  u8 r, n; dir = k >> 4; kind = k & 15; if (!flag(FL_ROD)) script_run(SCR_FISHROD);
  if (!kind && FISH_M == 0x1FF) kind = 9;      /* the others have told it about her */
  p_near = 0; p_dir = dir; p_walk = 0; hx = (i16)(p_x >> 4); hy = (i16)(p_y >> 4)-4; fi_ten = 0;
  gdma(R_FISH_BANK, R_FISH+((u16)kind << 5), 0x8000+((u16)T_FLOW << 4), 1, 2); gdma(R_FISH_BANK, R_FISH+320, 0x8000+((u16)T_BALLN << 4), 1, 2);
  ln = bye = 0; fi_on = 1; for (n = 0; n != 3 && !quit && !bye; n++) { r = cast(); if (!r) break; if (r == 1) { r = fight(); if (r == 1) got(); break; } }
  fi_on = 0; gdma(R_TOY_BANK, R_TOY+64, 0x8000+((u16)T_FLOW << 4), 1, 4); joyp = 0; p_hold = 0; no_b = 0; if (p_inv < 40) p_inv = 40;
}
