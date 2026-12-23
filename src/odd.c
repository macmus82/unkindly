/* The Odds: thirty-six small household machines that KINDLY forgot to write down. They hide, and every one of them wants to be found in its own way. */
#pragma bank 65
#include "game.h"
#include "odd.h"
extern u16 pend_scr;
static const u8 coat[5] = { 2, 3, 4, 5, 6 };
static i16 sx, sy;      /* where it is on the screen */
static void look_like(u8 t, u8 pal) { E.tile = t; E.att = 8 | pal; E.fr = 0; }
static void me(void) { look_like(T_ODD, coat[(u8)(E.b % 5)]); E.fr = (tick >> 3) & 1; }
u8 odds(void) BANKED { u8 i, n = 0; for (i = 0; i != N_ODDS; i++) if (flag(FL_ODD1+i)) n++; return n; }
static void found(void) { E.st = 200; E.t = 64; if (E.z < 0) E.z = 0; E.vz = 24; E.vx = E.vy = 0; me(); hitstop = 6; sfx(SFX_ODD); shards(E.x, E.y-100, 8, 6); fx(FX_STAR, E.x, E.y-200); }
static void hop(void) { if (E.z > 0 || E.vz > 0) { E.z += E.vz; E.vz -= 3; if (E.z <= 0) { E.z = 0; E.vz = 0; } } }
static void cheer(void) {      /* it is so glad. Then it goes home, which from now on is Wren's */
  static char m[] = "AN ODD!  00 OF 36"; u8 n;
  me(); hop(); if (!E.z && E.t > 12) E.vz = 20; if (--E.t) return;
  flag_set(FL_ODD1+E.b); sleep_dead(E.src); fx(FX_PUFF, E.x, E.y-80); E.type = 0; n = odds(); m[9] = n > 9 ? '0'+n/10 : ' '; m[10] = '0'+n%10; toast(m); pend_scr = SCR_ODD1+E.b;
}
static u8 room(u16 x, u16 y) { u8 k = kind_at(x, y); return !(kfl[k] & (F_SOLID | F_LOW | F_HOLE)) && k != K_WARP && k != K_STAIR && k != K_HAZ; }
/* 1: runs away as a flower, until it is out of breath */
static void bush(void) {
  static const u8 turn[5] = { 0, 5, 27, 10, 22 }; static u8 i, a;
  if (!E.st) E.st = 1;
  if (E.st == 3) { me(); E.fr = 1; if (!(tick & 15)) fx(FX_STAR, E.x+((tick & 16) ? 60 : -60), E.y-190); if (dist < 15) { found(); return; } if (!--E.t) { fx(FX_PUFF, E.x, E.y-80); E.st = 1; E.t2 = 0; } return; }
  look_like(T_FLOW, 2); if (dist < 13) { found(); return; }
  if (E.st == 2) { e_walk(); hop(); if (E.c & 3) E.t = 1; if (!--E.t) { E.st = 1; E.z = 0; E.vz = 0; if (++E.t2 > 6) { E.st = 3; E.t = 130; sfx(SFX_SNORE); } } return; }
  if (dist < 42 && (p_vx || p_vy || p_z > 0)) {
    a = angle((i8)-dx, (i8)-dy);
    for (i = 0; i != 5; i++) { E.dir = (a+turn[i]) & 31; if (room(E.x+(i16)COS(E.dir)*6, E.y+(i16)SIN(E.dir)*6)) break; }
    E.vx = COS(E.dir)*27 >> 6; E.vy = SIN(E.dir)*27 >> 6; E.t = 15; E.vz = 18; E.st = 2; if (!(E.t2 & 1)) sfx(SFX_GIGGLE);
  } else if (dist < 90 && !(tick & 3)) E.x ^= 16;
}
/* 2: a flower that is somewhere else as soon as it is touched. Six times, and it gives up */
static void trail(void) {
  static u8 n; static u16 x, y; const u8 *w;
  if (!E.st) E.st = 1; look_like(T_FLOW, 6); if (E.z > 0) { E.z -= 14; if (E.z < 0) E.z = 0; return; }
  if (dist > 14) { if (!(tick & 31)) fx(FX_SPARK, E.x, E.y-210); return; }
  n = E.st; sfx(SFX_N0+n-1); shards(E.x, E.y-80, 3, 2+(n & 3)); if (n > 5) { found(); return; }
  w = odd_way[E.b][n-1]; x = ((u16)w[0] << 8)+128; y = ((u16)w[1] << 8)+208;
  fx(FX_STAR, (E.x >> 1)+(x >> 1), (E.y >> 1)+(y >> 1)-80); fx(FX_STAR, (E.x >> 2)+(x >> 2)+(x >> 1), (E.y >> 2)+(y >> 2)+(y >> 1)-80); E.x = x; E.y = y; E.z = 140; E.st++;
}
static const u8 col[3] = { 2, 3, 6 }; static i16 bx, by;
static void where_b(u8 i) { u8 a = ((tick >> 1)+(i << 3)+(i << 1)) & 31; bx = sx+(COS(a)*20 >> 6); by = sy-34+(SIN(a)*9 >> 6); }
/* 3: three balloons. Shoot them, or jump at them */
static void balloons(void) {
  static u8 i, j; static i16 x, y, u, v;
  if (!E.st) { E.st = 1; E.t2 = 7; } if (E.st == 2) { me(); E.z -= 14; if (E.z <= 0) { E.z = 0; found(); } return; }
  E.fr = NONE; odd_more();
  for (i = 0; i != 3; i++) {
    if (!(E.t2 & bit8[i])) continue; where_b(i); x = bx; y = by;
    if ((u8)(tick & 3) != i) continue; j = NONE;
    if (p_z > 40) { u = (i16)((p_x >> 4)-camx)-x; v = (i16)((p_y >> 4)-camy)-(p_z >> 4)-8-y; if (u < 12 && u > -12 && v < 14 && v > -14) j = 0; }
    if (j) for (j = 0; j != MAXB; j++) if (b_t[j]) { u = (i16)((b_x[j] >> 4)-camx)-x; v = (i16)((b_y[j] >> 4)-camy)-y; if (u < 13 && u > -13 && v < 13 && v > -13) break; }
    if (j == MAXB || j == NONE) continue;
    E.t2 &= ~bit8[i]; sfx(SFX_POP); shards(((u16)(x+camx)) << 4, ((u16)(y+camy)) << 4, 5, col[i]); if (!E.t2) { E.st = 2; E.z = 400; E.vz = 0; } return;
  }
}
/* 4: first at the flag */
static void race(void) {
  static u16 x, y; static i16 u, v; const u8 *w; static u8 n;
  me(); n = odd_n[E.b]; w = odd_way[E.b][n-1]; x = ((u16)w[0] << 8)+128; y = ((u16)w[1] << 8)+208;
  odd_more();
  switch (E.st) {
    case 0: if (!E.kn) { E.kn = HI(E.x); E.cool = HI(E.y); E.t = 0; } if (E.t) { E.t--; break; } hop(); if (!E.z) E.vz = 14; spr_w(sx-4, sy-36, T_BANG, 0x0E); if (dist < 27 && p_z <= 0) { E.st = 1; E.t = 96; E.z = 0; E.vz = 0; toast("RACE YOU TO THE ARROW"); } break;
    case 1: E.fr = 0; if (!(E.t & 31)) sfx(SFX_TOCK); if (!--E.t) { E.st = 2; E.t2 = 0; sfx(SFX_SPRING); fx(FX_PUFF, E.x, E.y-20); } break;
    case 2:
      u = (i16)(p_x-x); v = (i16)(p_y-y); if (u < 220 && u > -220 && v < 220 && v > -220) { E.z = 0; found(); break; }
      E.fr = (tick >> 2) & 1; w = odd_way[E.b][E.t2]; x = ((u16)w[0] << 8)+128; y = ((u16)w[1] << 8)+208; n = 0;
      if (E.x+16 < x) E.x += 17; else if (E.x > x+16) E.x -= 17; else n = 1; if (E.y+16 < y) E.y += 17; else if (E.y > y+16) E.y -= 17; else if (n) { if (++E.t2 == odd_n[E.b]) { E.st = 3; E.t = 80; sfx(SFX_GIGGLE); } } break;
    case 3: hop(); if (!E.z) E.vz = 16; if (!--E.t) { fx(FX_PUFF, E.x, E.y-80); E.x = ((u16)E.kn << 8)+128; E.y = ((u16)E.cool << 8)+208; E.st = 0; E.t = 60; E.z = 0; E.vz = 0; toast("AGAIN! AGAIN!"); }
  }
}
/* 5: a flower as long as she looks at it. When she doesn't, it comes nearer */
static void shy(void) {
  u8 l = p_dir == 0 ? dy < 0 : p_dir == 1 ? dy > 0 : p_dir == 2 ? dx > 0 : dx < 0; if (p_dir < 2 ? adx > ady+24 : ady > adx+24) l = 0;
  if (l || dist > 120) { if (E.st == 2) { sfx(SFX_TINK); fx(FX_LEAF, E.x, E.y-120); } E.st = 1; look_like(T_FLOW, 5); if (dist < 18 && p_st == PS_WALK && p_z <= 0) { p_near = cur_e+1; if (p_hold & 1) { p_hold &= 0xFE; pend_scr = SCR_ODDSHY; } } return; }
  E.st = 2; me(); if (dist < 16) { sfx(SFX_REFUSE); found(); return; }
  E.vx = dx > 3 ? 11 : dx < -3 ? -11 : 0; E.vy = dy > 3 ? 11 : dy < -3 ? -11 : 0; e_walk(); if (!(tick & 15)) sfx(SFX_MOVE);
}
/* 6: may it? may it? may it? NO, on the hop, three times */
static void ask(void) {
  me(); if (dist > 44) { E.t = 0; E.kn = 0; E.pad = 1; E.z = 0; if (dist < 100) spr_w(sx-4, sy-34, T_BANG, 0x0E); return; }
  if (!flag(FL_ODDASK)) { flag_set(FL_ODDASK); pend_scr = SCR_ODDASK; return; }
  if (++E.t == 46) { E.t = 0; if (!E.pad) E.kn = 0; E.pad = 0; sfx(SFX_TOCK); }
  E.z = E.t < 24 ? (i16)E.t*(24-E.t)*2 : 0; E.fr = E.t < 24; if (E.t < 24) spr_w(sx-4, sy-34-(E.z >> 4), T_BANG, 0x0E);
  if (joyp & J_B) { if (E.t > 1 && E.t < 24 && !E.pad) { E.pad = 1; E.kn++; shards(E.x, E.y-(u16)E.z-160, 3, 6); if (E.kn == 3) { E.z = 0; found(); return; } sfx(SFX_N0+(E.kn << 1)); } else { E.kn = 0; sfx(SFX_DRY); } }
}
/* in Wren's room: everybody who has been found so far */
static void home(void) {
  static u8 n;
  if (!E.st) { E.st = 1; E.hp = odds(); } n = E.hp; if (!n) { E.fr = NONE; return; }
  me(); if (dist < 22 && p_st == PS_WALK && p_z <= 0 && (p_dir == 0 ? dy < 2 : p_dir == 1 ? dy > -2 : p_dir == 2 ? dx > -2 : dx < 2)) { p_near = cur_e+1; if (p_hold & 1) { p_hold &= 0xFE; pend_scr = SCR_ODDHOME; } }
  odd_more();
}
/* the letterbox by Wren's door: is there anything in it that she has not read? */
u8 mail(void) BANKED { u8 i; for (i = 0; i != N_MAIL; i++) if (!flag(FL_LTR1+i) && flag(mail_c[i])) return 1; return 0; }
static void box(void) {
  if (!(tick & 63) || !E.st) { E.st = 1; E.hp = mail(); } E.fr = NONE;
  if (dist < 23 && p_st == PS_WALK && p_z <= 0 && (p_dir == 1 ? dy > 0 && adx < 12 : p_dir == 2 ? dx > 0 && ady < 12 : p_dir == 3 ? dx < 0 && ady < 12 : dy < 0 && adx < 12)) { p_near = cur_e+1; if (p_hold & 1) { p_hold &= 0xFE; E.st = 0; pend_scr = SCR_POST; return; } }
  odd_more();
}
/* the rest of the picture: the crowd, the balloons, the arrow at the end of the race. It stays there while people talk */
void odd_more(void) BANKED {
  static u8 i, n, k, t; static i16 x, y; const u8 *w; sx = (i16)((E.x >> 4)-camx); sy = (i16)((E.y >> 4)-camy);
  if (E.a == 3) { if (E.st == 1) for (i = 0; i != 3; i++) if (E.t2 & bit8[i]) { where_b(i); spr_w(bx-4, by-8, T_BALLN, 8 | col[i]); } return; }
  if (E.a == 4) { if (E.st && E.st < 4) {      /* when it is off the screen it waits at the edge, on the side one has to run to */
    w = odd_way[E.b][odd_n[E.b]-1]; x = (i16)(((u16)w[0] << 4)+8-camx); y = (i16)(((u16)w[1] << 4)+13-camy)-22; if (x < 6) x = 6; else if (x > 154) x = 154; if (y < 2) y = 2; else if (y > 108) y = 108; spr_w(x-4, y-((tick >> 3) & 1), T_WAY, 0x4A); } return; }
  if (E.a == 8) { if (E.st && E.hp) spr_w(sx-4, sy-31-((tick >> 3) & 3 ? 0 : 1), T_BANG, 0x0E); return; }
  if (E.a == 9) { extern u8 fi_on; if (fi_on) { fish_draw(); return; }      /* a shadow that goes round and round in there, and now and then breathes out */
    static const i8 ux[4] = { 0, 0, -1, 1 }, uy[4] = { 1, -1, 0, 0 }; k = E.b >> 4; t = tick >> 2; x = sx+(i16)ux[k]*34+(COS(t & 31) >> 3); y = sy+(i16)uy[k]*32-4+(SIN(t & 31) >> 4); spr_w(x-7, y-8, T_SHADOW, 6); spr_w(x-1, y-8, T_SHADOW, 6);
    if (!(ticks & 127)) fx(FX_SPLASH, (u16)(x+camx) << 4, (u16)(y+camy) << 4); return; }
  if (E.a == 10) { x = (31 << 4)+8-(i16)camx-4; y = (42 << 4)-(i16)camy; spr_w(x-34, y, T_FLOW, 14); spr_w(x+34, y, T_FLOW, 14); return; }      /* from this flower to that one */
  if (E.a != 7) return; n = E.hp;
  if (n > 17) n = 17;
  for (i = 1; i < n; i++) {
    k = (i << 5)+(i << 2)+i; t = (u8)((ticks >> 1)+k) & 127; x = (R.x << 4)-(i16)camx+20+(i16)((k >> 1) & 31)+(t > 63 ? 127-t : t); y = ((i16)R.y << 4)-(i16)camy+46+((i << 3)+(i << 1) & 63); t += tick; 
    k = (u8)(tick+(i << 3)) & 31; if (k < 8) y -= k < 4 ? k : 8-k; spr_w(x-4, y-14, T_ODD+(((tick >> 3)+i & 1) << 1), 8 | coat[(u8)(i % 5)]);
  }
}
void odd_ai(void) BANKED {
  sx = (i16)((E.x >> 4)-camx); sy = (i16)((E.y >> 4)-camy);
  if (E.st == 200) { cheer(); return; }
  switch (E.a) {
    case 0: E.fr = NONE; if (!(tick & 31)) fx(FX_SPARK, E.x+(rnd() & 63)-32, E.y-20-(rnd() & 63)); if (dist < 90 && !((u8)ticks)) sfx(SFX_GIGGLE); if (dist < 13) found(); break;
    case 1: bush(); break; case 2: trail(); break; case 3: balloons(); break; case 4: race(); break; case 5: shy(); break; case 6: ask(); break; case 8: box(); break;
    case 9: E.fr = NONE; if (dist < 13 && p_st == PS_WALK && p_z <= 0) { p_near = cur_e+1; if (p_hold & 1) { p_hold &= 0xFE; pend_fish = E.b+1; } } odd_more(); break;
    case 10: ball_ai(); break;
    default: home();
  }
}
/* the chip called Moth Sense: every two seconds she hums, and specks fly towards the nearest thing nobody has found yet */
void moth_sense(void) BANKED {
  static u8 i, d, b, n; static i16 u, v; ent_t *e; b = 150; n = NONE; if (!flag(FL_MOTH) || boss_max || p_hide) return;
  for (i = 0; i != MAXE; i++) { e = EN(i); d = e->type;
    if (!(d == E_ODD ? e->a != 7 && e->st != 200 : d == E_CHEST ? !e->st : d == E_CELL || d == E_VOICE || d == E_SPARK || d == E_CORE || d == E_CHIPI || d == E_RELIC)) continue;
    u = (i16)(e->x-p_x) >> 4; v = (i16)(e->y-p_y) >> 4; if (u < 0) u = -u; if (v < 0) v = -v; if (u > 150 || v > 130) continue; d = u > v ? (u8)u : (u8)v; if (d < b) { b = d; n = i; } }
  if (n == NONE || b < 14) return; sfx(SFX_HUM); e = EN(n); for (i = 1; i != 4; i++) fx(FX_SPARK, p_x+(COS(d = angle((i8)((i16)(e->x-p_x) >> 5), (i8)((i16)(e->y-p_y) >> 5)))*i << 1), p_y-120+(SIN(d)*i << 1));
}
/* where the next one is, seen from Wren: 10 not a place for them, 0 nobody left here, 1 to 8 east and then round by the south, 9 close by */
u8 odd_hint(void) BANKED {
  u8 i, j, n = NONE, d, b = 255; const u8 *q; if (M.mode != M_FIELD) return 10;
  for (j = 0; j != 4; j++) { i = (g.region << 2)+j; if (i >= N_ODDS || flag(FL_ODD1+i)) continue; q = odd_at[i]; d = (q[0] > HI(p_x) ? q[0]-HI(p_x) : HI(p_x)-q[0])+(q[1] > HI(p_y) ? q[1]-HI(p_y) : HI(p_y)-q[1]); if (d < b) { b = d; n = i; } }
  if (n == NONE) return 0; if (b < 9) return 9; q = odd_at[n]; return 1+((u8)(angle((i8)(q[0]-HI(p_x)), (i8)(q[1]-HI(p_y)))+2 & 31) >> 2);
}
