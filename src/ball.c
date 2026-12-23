/* A ball on the village green. Nothing tells Wren what it is for: she walks into it, it rolls, and somebody shouts that they are in goal. */
#pragma bank 65
#include "game.h"
extern u16 pend_scr; extern u8 cam_up;
#define SPOT_X ((u16)(31 << 8)+128)
#define SPOT_Y ((u16)(46 << 8)+208)
#define GOAL_Y ((u16)(42 << 8)+176)
#define HALF 480      /* from the middle of the goal to a flower */
static u8 who;      /* which slot the goalkeeper is in. E: hp goals in a row, t2 how long until the ball is put back, cool until it can be kicked again */
static u8 wall(u16 x, u16 y) { return kfl[kind_at(x, y)] & (F_SOLID | F_LOW | F_HOLE); }
static u16 gap(u16 a, u16 b) { return a > b ? a-b : b-a; }
static void score(void) {
  static char m[] = "GOAL!    00 IN A ROW"; u8 n; if (E.hp < 99) E.hp++; n = E.hp; m[9] = n > 9 ? '0'+n/10 : ' '; m[10] = '0'+n%10; toast(m); sfx(SFX_TADA); shards(E.x, E.y-80, 8, 6); fx(FX_STAR, E.x, E.y-160); shake = 6; E.st = 2; E.t2 = 50; if (n > g.more[9]) g.more[9] = n;
  if (who == NONE) return; n = (EN(who)->a & 63) == NPC_CAT;
  if (E.hp >= 3 && !flag(FL_BALL3)) pend_scr = n ? SCR_BALL3C : SCR_BALL3; else if (E.hp >= 7 && !flag(FL_BALL7)) pend_scr = n ? SCR_BALL7C : SCR_BALL7;
}
static void keeper(void) {
  u8 i, s; u16 x; ent_t *k;
  if (!(tick & 31) || who == NONE) { who = NONE; for (i = 0; i != MAXE; i++) if (EN(i)->type == E_NPC) { s = EN(i)->a & 63; if (s == NPC_TAM) { who = i; break; } if (s == NPC_CAT) who = i; } }
  if (who == NONE || !flag(FL_BALL)) return; k = EN(who); if (k->type != E_NPC || !k->st) return; k->a &= 63; k->cool = 8; s = E.hp > 5 ? 5 : E.hp; s = 12+(s << 1);
  x = E.st == 1 && E.vy < 0 && E.y < SPOT_Y-200 ? E.x : SPOT_X+(COS((ticks >> 3) & 31) << 2)+(COS((ticks >> 3) & 31) << 1); if (x > SPOT_X+400) x = SPOT_X+400; if (x < SPOT_X-400) x = SPOT_X-400;
  if (gap(k->y, GOAL_Y) > 20) { s = 26; k->y += k->y > GOAL_Y ? -14 : 14; }
  if (gap(k->x, x) > s) { if (x > k->x) { k->x += s; k->dir = 3; } else { k->x -= s; k->dir = 2; } } if (gap(k->x, SPOT_X) < 500) k->dir = 0;
  if (E.st == 1 && gap(k->x, E.x) < 190 && gap(k->y, E.y) < 170 && E.z < 200) {
    E.vy = 34; E.vx = (rnd() & 31)-16; E.st = 3; E.t2 = 60; sfx(SFX_BUMP); fx(FX_STAR, E.x, E.y-120); toast((k->a & 63) == NPC_CAT ? "THE CAT HAS IT." : E.hp ? "TAM SAVES IT!" : "TAM HAS IT!"); E.hp = 0; }
}
void ball_ai(void) BANKED {
  u8 a; u16 n; i16 q;
  E.tile = T_BOMB; E.att = 4; E.fr = 0; if (!E.pad) { E.pad = 1; E.hp = 0; } keeper(); if (E.cool) E.cool--; if (flag(FL_BALL) && gap(p_x, SPOT_X) < 1400 && p_y < SPOT_Y+1000 && p_y > GOAL_Y) cam_up = 3;
  q = 0; if (joy & J_RIGHT) q -= dx; if (joy & J_LEFT) q += dx; if (joy & J_DOWN) q -= dy; if (joy & J_UP) q += dy;      /* over 0: she is walking to it, not away from it */
  if (dist < 13 && q > 2 && !E.cool && E.st < 2 && p_st == PS_WALK && p_z < 100) {
    a = angle((i8)-dx, (i8)-dy); E.vx = COS(a)-(COS(a) >> 3); E.vy = SIN(a)-(SIN(a) >> 3); if (E.vy < -14) { E.vx >>= 1; if (E.vx > 24) E.vx = 24; if (E.vx < -24) E.vx = -24; E.vy = -72; }      /* a shot at the goal is always a proper one, and there is a little help with the aim */
    E.vz = 14; E.z = 1; E.st = 1; E.cool = 12; E.t2 = 0; sfx(SFX_KICK); fx(FX_PUFF, E.x, E.y-40);
    if (!flag(FL_BALL) && who != NONE) { pend_scr = (EN(who)->a & 63) == NPC_CAT ? SCR_BALLCAT : SCR_BALL1; return; }
  }
  if (E.vx || E.vy) {
    n = E.x+E.vx; if (wall(E.vx > 0 ? n+60 : n-60, E.y-40)) { E.vx = -(E.vx-(E.vx >> 2)); sfx(SFX_BUMP); } else E.x = n;
    n = E.y+E.vy; if (wall(E.x, E.vy > 0 ? n+16 : n-90)) { E.vy = -(E.vy-(E.vy >> 2)); sfx(SFX_BUMP); } else { if (E.st == 1 && n < GOAL_Y-90 && E.y >= GOAL_Y-90 && gap(E.x, SPOT_X) < HALF) score(); E.y = n; }
    if (!(tick & 3)) { E.vx -= E.vx >> 3; E.vy -= E.vy >> 3; if ((u8)(E.vx+7) < 15 && (u8)(E.vy+7) < 15) E.vx = E.vy = 0; } a = (tick >> 2) & 3; if (a & 1) E.att |= 0x20; if (a & 2) E.att |= 0x40;
  } else if (E.st == 1) E.st = 0;
  if (E.z > 0) { E.z += E.vz; E.vz -= 3; if (E.z <= 0) { E.z = 0; E.vz = E.vz < -10 ? 8 : 0; if (E.vz) E.z = 1; } }
  /* it never gets lost: once it is over, or when it lies about somewhere, it is back on its spot */
  if (E.st > 1) { if (!--E.t2) goto back; } else if (!E.st && (gap(E.x, SPOT_X) > 700 || gap(E.y, SPOT_Y) > 700)) { if (++E.t2 == 100) goto back; } else E.t2 = 0;
  odd_more(); return;
back: fx(FX_PUFF, E.x, E.y-80); E.x = SPOT_X; E.y = SPOT_Y; E.vx = E.vy = E.vz = 0; E.z = 0; E.st = 0; E.t2 = 0; fx(FX_PUFF, E.x, E.y-80); sfx(SFX_POP);
}
