/* Draws Wren: body, gun, tether, kite and the moth that follows. Kept apart from player.c because that bank is full. */
#pragma bank 8
#include "game.h"
extern u8 fr_now, hs; extern u16 hx, hy;
static const u8 gun_t0[8] = { 0, 2, 4, 2, 0, 6, 8, 6 }, gun_a[8] = { 0, 0, 0, 0x20, 0x20, 0x20, 0, 0 }; static const i8 gun_x[8] = { 5, 4, -3, -12, -13, -12, 0, 4 }, gun_y[8] = { -11, -8, -5, -8, -11, -15, -18, -15 };
/* three specks that run from Wren the way Moth is pointing */
static void specks(void) { u8 i, r; for (i = 0; i < 3; i++) { r = (u8)((tick >> 1)+(i << 2)+(i << 3)) % 36; if (r > 5) spr_w((i16)((p_x >> 4)-camx)-4+(i16)((i16)way_cx*r >> 6), (i16)((p_y >> 4)-camy)-16+(i16)((i16)way_cy*r >> 6), T_DOT, 6); } }
static const u8 wk[4] = { 0, 1, 0, 2 };
/* a hat sits on top of everything, hops with every step and lifts when she falls. Its picture goes where a thing that this kind of map never has would be */
u8 hat_now = NONE; u16 hat_m; static u8 lift, hat_was; static const u8 hat_pal[10] = { HAT_PALS };
static void hat(i16 x, i16 y, u8 f, u8 a) {
  u8 k = 0, t = side ? T_BLOCK : T_PLAT, p = hat_pal[hat_on-1];
  if (f == HF_LIE) { x -= 11; y += 7; a = 0; } else if (f == HF_CLIMB || f == HF_JUMPU || (f >= HF_U && f < HF_S)) k = 1; else if ((f >= HF_S && f < HF_JUMPD) || f == HF_JUMPS) k = 2;
  if (f == HF_HOLD || f == HF_D+1 || f == HF_D+2 || f == HF_U+1 || f == HF_U+2 || f == HF_S+1 || f == HF_S+2) y--;
  if (side ? !p_gnd && p_vy > 14 : p_vz < -6 && p_z > 0) { if (lift < 5) lift++; } else lift = 0; y -= lift;
  k += (u8)(hat_on-1)*3; if (k != hat_now) { if (hero_dma(R_HAT_BANK, R_HAT+((u16)k << 6), 0x8000+((u16)t << 4), 4)) hat_now = k; if (hat_now == NONE || (u8)(hat_now-k+2) > 4) return; }
  if (a) { spr_w(x, y, t+2, p | a); spr_w(x+8, y, t, p | a); } else { spr_w(x, y, t, p); spr_w(x+8, y, t+2, p); }
}
void pl_draw(void) BANKED {
  i16 x = (i16)((p_x >> 4)-camx), y = (i16)((p_y >> 4)-camy), z = p_z > 0 ? p_z >> 4 : 0; u8 f, a = 0, i, n;
  p_sx = (u8)x; p_sy = (u8)y; if (hat_was != hat_on) { hat_was = hat_on; hat_m = hat_on > 9 ? 0x1FF : hat_on ? 1U << (hat_on-1) : 0; }
  if (p_st == PS_FALL && !side) { if (p_t > 20) return; spr_w(x-8+(p_t >> 2), y-10+(p_t >> 2), T_PUFF+((p_t >> 3) << 2), 4); return; }
  if (side) y += 13-16;      /* the anchor is the soles of the feet there */
  if (p_st == PS_DEAD) f = p_t < 30 ? HF_HURT : HF_LIE;
  else if (p_st == PS_HURT) f = HF_HURT;
  else if (p_st == PS_CLIMB) { f = HF_CLIMB; if (p_walk & 1) a = 0x20; }
  else if (p_fr) f = p_fr;
  else if (side) f = !p_gnd ? HF_JUMPS : HF_S+wk[p_walk];
  else if (z > 2 && !p_base) f = p_dir == 0 ? HF_JUMPD : p_dir == 1 ? HF_JUMPU : HF_JUMPS;
  else f = (p_dir == 0 ? HF_D : p_dir == 1 ? HF_U : HF_S)+wk[p_walk];
  if (p_dir == 2 && p_st != PS_CLIMB && f != HF_D && f != HF_U) a = 0x20;
  if (f != fr_now && hero_dma(R_HERO_BANK, R_HERO+((u16)f << 7), 0x8000, 8)) fr_now = f;
  if (p_inv & 4 && p_st != PS_DEAD) goto gun;
  x -= 8; y -= 13+z; if (hat_on) hat(x, y-8, f, a);
  if (p_fire && (p_aim == 6 || p_aim == 5 || p_aim == 7)) ; else if (p_fire) spr_w(x+8+gun_x[p_aim], y+13+gun_y[p_aim], T_GUN+gun_t0[p_aim], gun_a[p_aim] | 4);
  if (a) { spr_w(x, y, 6, 1 | a); spr_w(x+8, y, 4, 1 | a); spr_w(x, y, 2, a); spr_w(x+8, y, 0, a); }
  else { spr_w(x, y, 4, 1); spr_w(x+8, y, 6, 1); spr_w(x, y, 0, 0); spr_w(x+8, y, 2, 0); }
  if (p_fire && (p_aim == 6 || p_aim == 5 || p_aim == 7)) spr_w(x+8+gun_x[p_aim], y+13+gun_y[p_aim], T_GUN+gun_t0[p_aim], gun_a[p_aim] | 4);
  x += 8; y += 13+z;
gun:
  if (no_b && (no_b > 8 || (no_b & 1))) { i = no_b > 26 && no_b < 35 ? no_b-26 : 0; spr_w(x-8, y-36-z+i, T_NO, 0x0A); spr_w(x, y-36-z+i, T_NO+2, 0x0A); }
  if (z > 2 && !side) spr_w(x-4, y-10-(p_base ? 8 : 0), T_SHADOW, 6);
  if (hs) { n = 4; for (i = 1; i <= n; i++) spr_w((i16)((((p_x >> 4)*(n-i))+((hx >> 4)*i))/n-camx)-4, (i16)((((p_y >> 4)-(side ? 9 : 4))*(n-i)+(hy >> 4)*i)/n-camy)-8, i == n ? T_CLAW : T_LINK, 4); }
  if (HAS(T_GLIDE) && ((joy & J_A) || FLYING) && (side ? (!p_gnd && p_vy > 0) : (p_vz < 0 && z > 3)) && (p_st == PS_WALK || (FLYING && p_st == PS_HURT))) { spr_w(x-8, y-24-z, T_KITE, 1); spr_w(x, y-24-z, T_KITE, 0x21); }
  /* Moth keeps up in its own time */
  { static i16 mx, my; i16 tx = (i16)(p_x >> 4)+(p_dir == 3 ? -13 : p_dir == 2 ? 13 : 11), ty = (i16)(p_y >> 4)-20-z; if (way_on) { if ((u8)(way_x-HI(p_x)+5) < 11 && (u8)(way_y-HI(p_y)+4) < 9) { tx = ((i16)way_x << 4)+8; ty = ((i16)way_y << 4)-8; } else { tx = (i16)(p_x >> 4)+(way_cx >> 1); ty = (i16)(p_y >> 4)-8+(way_cy >> 1); specks(); } }
    if (tx-mx > 90 || mx-tx > 90 || ty-my > 90 || my-ty > 90) { mx = tx; my = ty; } mx += (tx-mx) >> 3; my += (ty-my) >> 3; if (yo > 1) { mx = yo_x; my = yo_y; }
    if (g.flags[FL_MOTH >> 3] & bit8[FL_MOTH & 7]) { spr_w(mx-camx-4, my-camy-8+((tick >> 4) & 1), T_MOTH+((tick & 8) >> 2), 6); if (p_near && p_z <= 0) spr_w(x-4, y-30-z, T_BUBBLE, 4); } else if (p_near) spr_w(x-4, y-30, T_BUBBLE, 4); }
  if (g.q[Q_SWAP] && g.q[Q_SWAP] != 255 && M.mode == M_FIELD) pet_draw();
}
