/* The kick. A stomp, a NO, the tether or the cold leaves a machine helpless for a moment; walk into it then and it goes skating into all the others. */
#pragma bank 64
#include "game.h"
extern u8 sunk; void foe_stand(void) BANKED; void foe_gone(void) BANKED;
static u8 mag(i16 v) { if (v < 0) v = -v; return v > 255 ? 255 : (u8)v; }
/* ---------------------------------------------------------------- the kick: walk into a machine that is stunned and off it goes, into all the others */
#define SLIDE_T 170
static u8 kickable(void) { if (E.fl & (EF_OBJ | EF_BOSS | EF_ALLY) || E.pad) return 0; return E.type != E_SENTRY && E.type != E_CANNON && E.type != E_PISTON && E.type != E_LEAPER && E.type != E_GAZE; }
/* is Wren walking into E? The way she is pushing, or NONE */
static u8 kick_dir(void) {
  i8 x, y; i16 q = 0; if (!(joy & 15) || p_st != PS_WALK || p_z > 50) return NONE;
  if (mag(pdx) > (u8)(E.w+8) || mag(pdy) > (u8)(side ? 14 : E.w+5)) return NONE;
  x = joy & J_RIGHT ? 32 : joy & J_LEFT ? -32 : 0; y = side ? 0 : joy & J_DOWN ? 32 : joy & J_UP ? -32 : 0; if (!(x | y)) return NONE;
  if (x) q = x > 0 ? pdx : -pdx; if (y) q += y > 0 ? pdy : -pdy; if (q > 5) return NONE;      /* walking away from it */
  return angle(x, y);
}
static void kick(u8 a) {
  static u8 i, m, b, d; static i8 x, y;
  if (!side) for (m = a, b = 255, i = 0; i != MAXE; i++) {      /* it bends a little toward somebody who is in the way */
    if (i == cur_e || !EN(i)->type || (EN(i)->fl & (EF_OBJ | EF_ALLY)) || e_sx[i] == NONE) continue;
    x = (i8)((i16)(EN(i)->x-E.x) >> 5); y = (i8)((i16)(EN(i)->y-E.y) >> 5); d = angle(x, y); if ((u8)((d-m+3) & 31) > 6) continue;
    d = (x < 0 ? -x : x)+(y < 0 ? -y : y); if (d < b) { b = d; a = angle(x, y); } }
  E.vx = (i8)((i16)COS(a)*62 >> 6); E.vy = side ? -12 : (i8)((i16)SIN(a)*62 >> 6);
  if (!SLIDES(E.kn)) { E.kn = E.kn == KN_FROZEN ? KN_ICED : KN_SLIDE; E.t2 = E.cool = 0; } else if (E.cool) E.cool--;
  E.t = SLIDE_T; E.stun = 2; E.st = 0; E.z = 0; E.fr = 0; hitstop = 3; sfx(SFX_KICK); fx(FX_STAR, (E.x >> 1)+(p_x >> 1), (E.y >> 1)+(p_y >> 1)-80); nerve_add(1);
}
/* E is stunned and Wren is pushing: 1 = off it goes */
u8 kicked(void) BANKED { u8 a = kick_dir(); if (a == NONE || !kickable()) return 0; kick(a); return 1; }
/* coming down on one that already sees stars, and holding a direction: that is where it goes */
u8 boot(u8 i) BANKED {
  i8 x, y; x = joy & J_RIGHT ? 32 : joy & J_LEFT ? -32 : 0; y = side ? 0 : joy & J_DOWN ? 32 : joy & J_UP ? -32 : 0; if (!(x | y) || !EN(i)->stun) return 0;
  e_load(i); if (!kickable()) return 0; kick(angle(x, y)); e_store(i); return 1;
}
/* does it bounce off this? Grass, crates and bricks only slow it down for as long as it takes to break them */
static u8 bounces(u16 x, u16 y) {
  u8 k, f, cx = HI(x), cy = HI(y); if (M.nr && (cx < R.x || cy < R.y || cx >= R.x+R.w || cy >= R.y+R.h)) return 1;
  k = kind_at(x, y); f = kfl[k];
  if (k == K_GRASS || k == K_CRATE || k == K_BRICK) { cell_break(cx, cy); fx(k == K_GRASS ? FX_LEAF : FX_PUFF, x, y); sfx(SFX_BREAK); if (!(rnd() & 3)) drop(((u16)cx << 8)+128, ((u16)cy << 8)+160); return 0; }
  if (side) return f & F_SIDE; return (f & (F_SOLID | F_LOW)) || k == K_WARP || k == K_STAIR;
}
void slide(void) BANKED {
  static u8 j, b, h, r; static u16 n, w; static i16 x, y; static ent_t *e;
  E.stun = 2; b = 0; w = (u16)E.w << 4; if (tick & 4) E.att |= 0x20; else E.att &= 0xDF; if (!(tick & 7)) fx(FX_PUFF, E.x, E.y-30);
  /* it comes back to Wren: whoever walks to meet it sends it off again, whoever says NO does too, and whoever does neither is knocked over */
  if (E.t < SLIDE_T-16 && mag(pdx) < (u8)(E.w+7) && mag(pdy) < (u8)(side ? 13 : E.w+5) && p_z < 110) {
    j = kick_dir(); if (j != NONE) { kick(j); return; }
    if (p_no) { h = E.hp; if (no_touch()) { E.hp = h; E.vx = pdx > 0 ? -60 : 60; E.vy = side ? -12 : 0; E.t = SLIDE_T; E.stun = 2; return; } }
    else if (!p_inv && p_st == PS_WALK) { pl_hurt(2+(M.lvl >> 2), E.x, E.y); E.t = 1; } }
  if (E.vx) { n = E.x+E.vx; if (bounces(E.vx > 0 ? n+w : n-w, side ? E.y-90 : E.y-16)) { E.vx = -(E.vx-(E.vx >> 3)); b = 1; } else E.x = n; }
  if (side) { if (HI(E.y+64) >= M.h) { sunk = 1; sfx(SFX_FALL); coins_add(5); pop(p_x, p_y-300, POP_5); foe_gone(); return; } foe_stand(); }
  else {
    if (E.vy) { n = E.y+E.vy; if (bounces(E.x, E.vy > 0 ? n+48 : n-80)) { E.vy = -(E.vy-(E.vy >> 3)); b = 1; } else E.y = n; }
    if (!(E.fl & EF_FLY)) { r = kind_at(E.x, E.y); if (kfl[r] & F_HOLE) { sunk = 1; fx(FX_SPLASH, E.x, E.y); sfx(r == K_WATER ? SFX_SPLASH : SFX_FALL); coins_add(5); pop(E.x, E.y-160, POP_5); foe_gone(); return; } } }
  if (b) { E.cool++; h = 3+(g.lv >> 2); sfx(SFX_BUMP); fx(FX_SPARK, E.x+(E.vx > 0 ? -90 : 90), E.y-90); if (shake < 3) shake = 3; if (E.type == E_TICK || h >= E.hp) { foe_gone(); return; } E.hp -= h; E.flash = 6; }
  for (j = 0; j != MAXE; j++) {
    e = EN(j); if (j == cur_e || !e->type || e->flash) continue; if ((e->fl & (EF_OBJ | EF_ALLY)) && e->type != E_SWITCH) continue; if (!side && e->z > 130) continue;
    n = (u16)(E.w+e->w+2) << 4; x = (i16)(e->x-E.x); y = (i16)(e->y-E.y); if (x < 0) x = -x; if (y < 0) y = -y; if ((u16)x > n || (u16)y > (side ? 250 : n)) continue;
    if (e->type == E_SWITCH) { e_hit(j, 1, 0); continue; }
    if (e->pad && !(e->fl & EF_BOSS)) { E.vx = -E.vx; E.vy = -E.vy; E.x += E.vx; if (!side) E.y += E.vy; e_hit(j, 0, 9); E.cool++; continue; }
    h = d_pow+g.lv; if (E.kn == KN_ICED) h += h >> 1; r = e->fl & EF_BOSS; n = e->y; w = e->x; E.t2++; e_hit(j, h, 9); combo_up(w, n-240, E.t2); if (E.t2 == 3) { toast("STRIKE!"); sfx(SFX_TADA); coins_add(10); } hitstop = 3; shake = 4;
    if (r || E.type == E_TICK) { foe_gone(); return; }      /* it does not survive one of the Hands */
    if (e->type) { if (e->stun < 60) e->stun = 60; if (e->kn == KN_FROZEN) e->stun = 1; } w = (u16)E.w << 4;
  }
  if (!--E.t || E.cool > 5) { E.kn = E.kn == KN_ICED ? KN_FROZEN : 0; E.stun = 50; E.vx = E.vy = 0; E.cool = 60; E.t = E.t2 = 0; }
}
/* The tether in the side view. Whatever is in line is taken as it always was. But a throw in the air (or upwards) that would miss
   goes to the nearest ring on the side Wren is heading for: hitting a single cell on an exact diagonal in mid-jump is no fun. */
extern i8 hvx, hvy; extern u16 hx, hy;
u8 tugged;
u8 hook_aim(void) BANKED {
  static u8 n, k, x, y, x1, y1, ox, oy, lx, ly; static i16 dx, dy, a, b, far_, best; static u16 qx, qy; static i8 r;
  qx = p_x; qy = p_y-144; ox = HI(qx); oy = HI(qy);
  for (n = CHIP(CH_REACH) ? 30 : 22; n; n--) { qx += hvx; qy += hvy; k = kind_at(qx, qy); if (k == K_POST && !(HI(qx) == ox && HI(qy) == oy)) return 0; if (kfl[k] & F_SIDE) break; }
  if (p_gnd && !(joy & J_UP)) return 0;
  lx = tugged ? HI(hx) : NONE; ly = HI(hy);      /* the ring she has just come from: only if there is no other */
  r = CHIP(CH_REACH) ? 6 : 5; far_ = CHIP(CH_REACH) ? 1650 : 1260; best = 9999;
  y = oy > 5 ? oy-5 : 0; y1 = oy+3; x1 = ox+r+1; ox = ox > r ? ox-r : 0;
  for (; y != y1; y++) for (x = ox; x != x1; x++) {
    if (kind_at((u16)x << 8, (u16)y << 8) != K_POST) continue;
    dx = (i16)(((u16)x << 8)+128-p_x); dy = (i16)(((u16)y << 8)+272-p_y); a = dx < 0 ? -dx : dx; b = dy < 0 ? -dy : dy;
    if (a > far_ || b > far_) continue;
    if (a < 200 && b < 200) { if (x == lx && y == ly) continue; hx = ((u16)x << 8)+128; hy = ((u16)y << 8)+128; return 1; }
    if (joy & J_RIGHT) { if (dx < 100) continue; } else if (joy & J_LEFT) { if (dx > -100) continue; } else if (joy & J_UP) { if (a > 400) continue; } else if (p_dir == 3 ? dx < 100 : dx > -100) continue;
    k = (u8)((a > b ? a : b)/56)+1; a += b; if (x == lx && y == ly) a += 3000;
    if (a < best) { best = a; hvx = (i8)(dx/(i16)k); hvy = (i8)(dy/(i16)k); }
  }
  return 0;
}
