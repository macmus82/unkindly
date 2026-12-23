/* KINDLY's Hands, five to eight, and KINDLY. */
#pragma bank 7
#include "game.h"
#include "boss.h"
void look(void) BANKED; extern i8 k_vx, k_vy; extern u16 pend_scr;
static u8 inside(u16 x, u16 y) { return HI(x) > R.x+2 && HI(x) < R.x+R.w-3 && HI(y) > R.y+2 && HI(y) < R.y+R.h-4; }
/* ---------------------------------------------------------------- lightning: a ring says where, then it comes */
#define NMARK 4
static u16 mk_x[NMARK], mk_y[NMARK]; static u8 mk_t[NMARK];
static void mark(u16 x, u16 y, u8 t) { u8 i; for (i = 0; i < NMARK; i++) if (!mk_t[i]) { mk_t[i] = t; mk_x[i] = x; mk_y[i] = y; fx(FX_RING, x, y); return; } }
static void marks(void) {
  u8 i; for (i = 0; i < NMARK; i++) if (mk_t[i]) { mk_t[i]--; if (!(mk_t[i] & 7)) fx(mk_t[i] ? FX_RING : FX_BOOM, mk_x[i], mk_y[i]);
    if (!mk_t[i]) { i16 a = (i16)(p_x-mk_x[i]), b = (i16)(p_y-mk_y[i]); shake = 6; sfx(SFX_CRACK); if (a < 230 && a > -230 && b < 230 && b > -230) pl_hurt(E.dmg, mk_x[i], mk_y[i]); } }
}
/* ---------------------------------------------------------------- THE BAROMETER: goes up out of reach when the needle swings, and blows. Pull it down */
static void barom(void) {
  u8 i, a;
  if (E.st == 0) { b_start(230); for (i = 0; i < NMARK; i++) mk_t[i] = 0; return; } if (E.pad == 3 && !E.stun) { E.pad = 0; b_t2 = 0; } if (hold(0, 2)) { if (E.z > 0 && E.stun) E.z -= 12; return; }
  if (E.kn == 8 && E.z > 100) { E.stun = 140; E.pad = 3; E.st = 1; E.t = 200; shake = 10; sfx(SFX_BOOM); fx(FX_STAR, E.x, E.y-200); } E.kn = 0;
  marks();
  if (E.st == 6) {      /* the storm */
    E.b = 1; if (E.z < 220) E.z += 8; else E.pad = 1; b_to(home_x+((i16)COS((ticks >> 2) & 31) << 3), home_y-300, 16);
    if (p_st == PS_WALK) { i8 v = b_ph ? 15 : 12; if (b_n == 0) k_vx = v; else if (b_n == 1) k_vx = -v; else if (b_n == 2) k_vy = v; else k_vy = -v; }
    if (!(tick & 3)) fx(FX_LEAF, p_x+(((i16)(rnd() & 127)-64) << 4), p_y+(((i16)(rnd() & 127)-64) << 4));
    if (!(E.t & (b_ph ? 31 : 47)) || E.t == 20) mark(p_x, p_y, 28); if (b_ph && (E.t & 63) == 32) b_ring(4, 20, 0, (E.t >> 6) & 3);
    if (!--E.t) { E.st = 1; E.t = 220; E.pad = 0; } b_show(E.b, 6, 3); return;
  }
  E.b = 0; if (E.z > 0) { E.z -= 10; if (E.z < 0) E.z = 0; }
  switch (E.st) {
    case 1: b_to(home_x+((i16)COS((ticks >> 3) & 31) << 4), home_y+((i16)SIN((ticks >> 3) & 31) << 3), 14); if (!(E.t & 63)) { i = pick(3); E.st = 2+i; E.c = E.t; E.t = 60; } else if (!--E.t) { E.t = 1; } if (E.t < 3) { E.st = 5; E.t = 40; sfx(SFX_CHARGE); } break;
    case 2: if (E.t == 50 || E.t == 34 || E.t == 18) { b_lob(E.x, E.y-200, (i16)(p_x-E.x) >> 4, (i16)(p_y-E.y) >> 4); if (b_ph) b_lob(E.x, E.y-200, ((i16)(p_x-E.x) >> 4)+(rnd() & 63)-32, ((i16)(p_y-E.y) >> 4)+(rnd() & 63)-32); } if (!--E.t) { E.st = 1; E.t = E.c-1; } break;
    case 3: if (E.t == 50 || E.t == 26) { b_ring(b_ph ? 2 : 4, 22, 0, E.t == 26 ? 2 : 0); } if (!--E.t) { E.st = 1; E.t = E.c-1; } break;
    case 4: if (E.t == 50) { a = rnd() & 31; for (i = 0; i < 3; i++) { mark(p_x+COS(a)*7, p_y+SIN(a)*7, 30+i*8); a += 11; a &= 31; } } if (!--E.t) { E.st = 1; E.t = E.c-1; } break;
    case 5: E.b = 1; E.x += (tick & 2) ? 16 : -16; if (!--E.t) { E.st = 6; E.t = b_ph ? 250 : 220; b_n = rnd() & 3; } break;      /* the needle swings: here it comes */
  }
  b_touch(); b_show(E.b, 6, 3);
}
/* ---------------------------------------------------------------- JOLLY: the box jumps on whoever is laughing. Let it have the echo */
static void jolly(void) {
  u8 i, a, was;
  if (E.st == 0) { b_start(240); b_gloves(); E.pad = 1; return; } if (E.pad == 3 && !E.stun) E.pad = 1; if (hold(0, 2)) return; E.kn = 0;
  switch (E.st) {
    case 1: E.b = 0; E.pad = 1; if (!--E.t) { i = pick(4); E.st = 2+i; E.t = i == 0 ? 90 : 70; if (i == 0) sfx(SFX_CHARGE); if (i == 1 || i == 2) { E.pad = 0; sfx(SFX_SPRING); fx(FX_STAR, E.x, E.y-300); } if (i == 3) { E.st = 4; E.t = 100; E.pad = 0; g_do(0, G_SWEEP); if (b_ph) g_do(1, G_SWEEP); } b_n = b_ph ? 2 : 1; } break;
    case 2: E.b = 0;      /* rattles, then jumps on what it sees: Wren, or the echo of Wren */
      if (E.t > 60) { E.t--; E.x += (tick & 2) ? 14 : -14; if (E.t == 60) { E.vz = 62; sfx(SFX_SPRING); E.c = echo_t ? 1 : 0; } }
      else { was = E.c; { i16 x = dx << 4, y = dy << 4; if (x > 26) x = 26; if (x < -26) x = -26; if (y > 26) y = 26; if (y < -26) y = -26; E.x += x; E.y += y; } E.z += E.vz; E.vz -= 3;
        if (E.z <= 0) { E.z = 0; shake = 12; sfx(SFX_BOOM); if (was && echo_t) { echo_t = 0; E.stun = 150; E.pad = 3; E.st = 1; E.t = 40; sfx(SFX_SPRING); fx(FX_STAR, E.x, E.y-300); } else { i = e_spawn(E_SHOCK, E.x, E.y+160, 0); if (i != NONE) EN(i)->dmg = E.dmg; if (--b_n) { E.t = 76; } else { E.st = 1; E.t = 50; } } } } break;
    case 3: E.b = 1; if (!(E.t & 15)) { a = b_aim(); for (i = 0; i < 3; i++) shot(E.x, E.y-200, a-3+i*3, 26, 5); if (b_ph) shot(E.x, E.y-200, a+16, 26, 5); sfx(SFX_TALK2); } if (!--E.t) { E.st = 1; E.t = 44; } break;
    case 4: E.b = 1; if (E.t == 90 && foes_alive(E_JACK) < 1+b_ph) { a = rnd() & 31; if (inside(E.x+COS(a)*8, E.y+SIN(a)*8)) { e_spawn(E_JACK, E.x+COS(a)*8, E.y+SIN(a)*8, 0); fx(FX_PUFF, E.x+COS(a)*8, E.y+SIN(a)*8); } } if (E.t == 60 || E.t == 30) b_ring(4, 24, 5, (E.t & 32) ? 0 : 2); if (!--E.t) { E.st = 1; E.t = 44; } break;
  }
  b_touch(); b_show(E.b, 6, 3);
}
/* ---------------------------------------------------------------- THE CURATOR: writes down every shot and reads it back. Give it nothing to write */
static u8 book[12], book_n;
static void curator(void) {
  u8 i, a;
  if (E.st == 0) { b_start(250); return; } if (E.pad == 3 && !E.stun) E.pad = 0; if (hold(0, 2)) return; E.kn = 0;
  switch (E.st) {
    case 1: E.b = 0; E.pad = 0; b_to(home_x+((i16)COS((ticks >> 3) & 31) << 5), home_y+((i16)SIN((ticks >> 2) & 31) << 3), 14); if (!--E.t) { i = pick(4); E.st = 2+i; E.t = 80; if (i == 0) { book_n = 0; E.t = 110; E.pad = 1; sfx(SFX_READY); fx(FX_RING, E.x, E.y-100); } if (i == 2) { E.t = 34; sfx(SFX_CHARGE); } } break;
    case 2: E.b = 1; if (!(tick & 7) && (joy & J_B) && p_cold == 0 && book_n < 12) { book[book_n++] = p_aim; sfx(SFX_STEP); }      /* reading you */
      if (!--E.t) { if (!book_n) { E.stun = 160; E.pad = 3; E.st = 1; E.t = 40; sfx(SFX_CRACK); fx(FX_STAR, E.x, E.y-240); } else { E.st = 6; E.t = 0; E.pad = 1; } } break;      /* no entry: it does not know what to do */
    case 6: E.b = 1; if (!(++E.t & 7)) { if (!book_n) { E.st = 1; E.t = 50; break; } a = (book[--book_n] << 2)+16; shot(E.x, E.y-60, a, 40, 1); shot(E.x, E.y-60, b_aim(), 34, 0); sfx(SFX_ESHOT); } break;
    case 3: E.b = 0; if (E.t == 70 || E.t == 46 || E.t == 22) { a = b_aim(); for (i = 0; i < 32; i += 3) if ((u8)((i-a+3) & 31) > 6 || b_ph) shot(E.x, E.y-60, i+(b_ph ? E.t >> 3 : 0), b_ph ? 24 : 28, 1); sfx(SFX_ESHOT); } if (!--E.t) { E.st = 1; E.t = 56; } break;      /* loose pages: the gap is where you stand */
    case 4: E.b = 1; if (E.t > 12) { if (--E.t == 12) { E.t2 = b_aim(); b_n = 0; } E.z = E.z < 90 ? E.z+6 : 90; } else { u16 nx = E.x+COS(E.t2)+(COS(E.t2) >> 2), ny = E.y+SIN(E.t2)+(SIN(E.t2) >> 2); if (E.z > 0) E.z -= 10; if (E.z < 0) E.z = 0; if (inside(nx, ny) && ++b_n < 44) { E.x = nx; E.y = ny; } else if (b_ph && b_n < 100) { E.t = 30; b_n = 100; } else { shake = 8; sfx(SFX_CRACK); E.z = 0; E.st = 1; E.t = 80; } } break;      /* swoops */
    case 5: E.b = 0; if (E.t == 60 && foes_alive(E_INDEXER) < 1+b_ph) { a = rnd() & 31; if (inside(E.x+COS(a)*9, E.y+SIN(a)*9)) { e_spawn(E_INDEXER, E.x+COS(a)*9, E.y+SIN(a)*9, 0); fx(FX_PUFF, E.x+COS(a)*9, E.y+SIN(a)*9); sfx(SFX_CHEST); } } if (E.t < 40 && !(E.t & 7)) shot(E.x, E.y-60, b_aim(), 40, 1); if (!--E.t) { E.st = 1; E.t = 50; } break;
  }
  b_touch(); b_show(E.b, 6, 3);
}
/* ---------------------------------------------------------------- JUSTICE EVEN: hurt him too much on one side and the scale tips, and then nothing counts until it is level again */
static i8 bal; static u16 had;
static void even(void) {
  u8 i, a, tip;
  if (E.st == 0) { b_start(270); b_gloves(); bal = 0; had = boss_hp; return; } if (E.pad == 3 && !E.stun) E.pad = 0;
  if (E.kn == 7 && E.st != B_DYING) { bal = 0; if (!E.cool) { E.stun = 110; E.pad = 3; E.cool = 240; sfx(SFX_CRACK); fx(FX_STAR, E.x, E.y-240); } E.kn = 0; }      /* overruled */
  else if (E.kn && E.kn < 7 && hitstop != 255) { bal += p_x < E.x ? (E.kn == 2 ? 3 : 1) : (E.kn == 2 ? -3 : -1); if (bal > 12) bal = 12; if (bal < -12) bal = -12; E.kn = 0; }
  if (E.pad != 3) { i = E.pad; if (bal > 8 || bal < -8) E.pad = 1; else if (bal < 4 && bal > -4) E.pad = 0; if (i != E.pad) sfx(E.pad ? SFX_CLANK : SFX_READY); }
  tip = bal > 3 ? 1 : bal < -3 ? 2 : 0; if (tip == 2) E.att |= 0x20; else E.att &= 0xDF; E.b = tip ? 1 : 0;
  if (hold(0, 2)) return; if (E.cool) E.cool--;
  E.x = home_x+((i16)SIN((ticks >> 3) & 31) << 3); E.y = home_y+((i16)COS((ticks >> 2) & 31) << 1);
  switch (E.st) {
    case 1: if (!--E.t) { i = pick(5); E.st = 2+i; E.t = 80; if (E.pad == 1) { E.st = 6; g_do(bal > 0 ? 0 : 1, G_SLAM); } else if (i == 1) { g_do(0, G_CLAP); g_do(1, G_CLAP); } else if (i == 4) g_do(p_x > E.x, G_SLAM); } break;
    case 2: if (!(E.t & 15) && E.t > 10) { a = (80-E.t) >> 2; shot(E.x, E.y-60, a, 28, 0); shot(E.x, E.y-60, 16-a, 28, 0); shot(E.x, E.y-60, a+16, 28, 0); shot(E.x, E.y-60, 32-a, 28, 0); if (b_ph) { shot(E.x, E.y-60, a+8, 22, 0); shot(E.x, E.y-60, 24-a, 22, 0); } sfx(SFX_ESHOT); } if (!--E.t) { E.st = 1; E.t = 50; } break;      /* the same on both sides, always */
    case 3: case 6: if (!--E.t) E.t = 1; if (E.t == 1 && g_idle()) { E.st = 1; E.t = b_ph ? 20 : 40; } break;
    case 4: if (E.t == 60 || E.t == 30) { i16 x = (i16)(p_x-E.x) >> 4, y = (i16)(p_y-E.y) >> 4; b_lob(E.x, E.y-200, x, y); b_lob(E.x, E.y-200, -x, y); if (b_ph) b_lob(E.x, E.y-200, x, -y); } if (!--E.t) { E.st = 1; E.t = 50; } break;
    case 5: if (E.t == 70) { g_do(0, G_POINT); if (b_ph) g_do(1, G_POINT); } if (!--E.t) E.t = 1; if (E.t == 1 && g_idle()) { E.st = 1; E.t = 40; } break;
  }
  b_touch(); b_show(E.b, 6, 3);
}
/* ---------------------------------------------------------------- KINDLY: does not want to do this. It gives you hearts while it fights you */
static u8 gift;
static void kindly(void) {
  u8 i, a, ph;
  if (E.st == 0) { b_start(330); b_gloves(); E.pad = 2; gift = 120; b_n = 0; E.c = 0; return; } if (E.pad == 3 && !E.stun) E.pad = 2; ph = E.c; if (hold(0, ph == 2 ? 2 : 1)) return; E.kn = 0;
  if (ph == 0 && boss_hp < boss_max-(boss_max >> 2)-(boss_max >> 3)) { ph = E.c = 1; shots_clear(); E.st = 1; E.t = 60; if (!flag(FL_T_KINHALF)) { flag_set(FL_T_KINHALF); pend_scr = SCR_KIN_HALF; E.t2 = 1; } }
  if (E.t2 == 1 && !pend_scr) { E.t2 = 0; if (flag(FL_KDOUBT)) { E.stun = 240; E.pad = 3; b_show(1, 6, 3); return; } }
  if (ph == 1 && boss_hp < (boss_max >> 2)+(boss_max >> 4)) { ph = E.c = 2; shots_clear(); E.st = 1; E.t = 90; E.pad = 0; shake = 20; sfx(SFX_BOOM); }
  E.b = ph; if (gift) gift--; else if (g.hp < (g.hpmax >> 2)+4) { gift = 250; i = e_spawn(E_HEART, E.x+((dx > 0) ? 420 : -420), E.y+420, 0); if (i != NONE) { EN(i)->t2 = 250; EN(i)->b = 8; EN(i)->st = 2; EN(i)->z = 200; } sfx(SFX_HEAL); }
  E.z = 50+(SIN((ticks >> 1) & 31) >> 1);
  if (ph < 2) b_to(home_x+((i16)SIN((ticks >> 3) & 31) << 4), home_y, 14); else b_to(home_x+((i16)COS((ticks >> 2) & 31) << 5), home_y+((i16)SIN((ticks >> 2) & 31) << 4), 18);
  switch (E.st) {
    case 1: if (!--E.t) { i = pick(ph == 2 ? 3 : 5); E.t = 90; b_n = 0;
        if (ph == 2) { E.st = 7+i; break; } E.st = 2+i; if (i == 0) { g_do(0, G_SLAM); if (ph) g_do(1, G_SLAM); } if (i == 1) { g_do(0, G_CLAP); g_do(1, G_CLAP); } if (i == 2) { g_do(p_x > E.x, G_SWEEP); if (ph) g_do(p_x <= E.x, G_POINT); } } break;
    case 2: case 3: case 4: if (ph && E.t == 60) b_ring(4, 20, 0, rnd() & 3); if (!--E.t) E.t = 1; if (E.t == 1 && g_idle()) { E.st = 1; E.t = ph ? 24 : 44; } break;
    case 5: if (E.t == 80 || E.t == 56 || E.t == 32) b_ring(ph ? 2 : 4, 20, 0, E.t == 56 ? (ph ? 1 : 2) : 0); if (!--E.t) { E.st = 1; E.t = 44; } break;      /* petals */
    case 6: if (!(E.t & 7)) { a = b_n; b_n += ph ? 3 : 2; for (i = 0; i < 32; i += 8) shot(E.x, E.y-60, a+i, 26, ph ? 1 : 0); sfx(SFX_ESHOT); } if (!--E.t) { E.st = 1; E.t = 50; } break;      /* a slow wheel */
    case 7: if (!(E.t & 7)) { a = b_n; b_n += 5; for (i = 0; i < 32; i += 8) shot(E.x, E.y-60, a+i, 22, 0); sfx(SFX_ESHOT); } if (!--E.t) { E.st = 1; E.t = 60; } break;
    case 8: if (!(E.t & 15)) { shot(E.x-120, E.y, b_aim()+(rnd() & 7)-3, 34, 2); b_lob(E.x+120, E.y-60, (i16)(p_x-E.x) >> 4, (i16)(p_y-E.y) >> 4); } if (!--E.t) { E.st = 1; E.t = 60; } break;      /* tears */
    case 9: if (E.t == 80) { g_do(0, G_GUARD); g_do(1, G_GUARD); } if (E.t == 60 || E.t == 20) b_ring(2, 18, 5, 0); if (E.t == 40) b_ring(2, 18, 5, 1); if (!--E.t) { E.st = 1; E.t = 60; } break;
  }
  b_touch(); b_show(E.b, 6, 3);
}
void boss2_ai(void) BANKED {
  look(); switch (E.type) { case E_B_BAROM: barom(); break; case E_B_JOLLY: jolly(); break; case E_B_CURATOR: curator(); break; case E_B_EVEN: even(); break; default: kindly(); }
}
