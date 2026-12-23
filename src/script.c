/* The people of the world: a small bytecode machine, the talking window with real letter widths, and handing things over. */
#pragma bank 10
#include "game.h"
extern u16 pend_scr; extern u8 pend_shop, pend_item;
u8 box_on; static u8 sb, face_now, pen, line, col, col0, ink, nudged; static const u8 *pc; static u8 gl[9]; 
__at(0xC5C0) u8 tpx[32];      /* two tiles being written */
void cam_nudge(i8 d) BANKED;
#define TT 16            /* video tiles: 0-15 the face, 16-87 the words (18 x 4) */
static u8 rd(void) { u8 v = far_b(sb, pc); pc++; return v; }
static u16 rd16(void) { u8 a = rd(); return a | ((u16)rd() << 8); }
static void w(u8 x, u8 y, u8 t) { vq(0x9C00 | ((u16)y << 5) | x, t, 0x87); }
static void box_open(void) {
  u8 x, y; if (box_on) return; box_on = 1; face_now = 254; nudged = p_sy > 86 && !p_hide; if (p_hide && wy_n > 96) wy_n = 128;
  for (y = 0; y < 6; y++) for (x = 0; x < 20; x++) w(x, y, y == 0 ? T_LINE : T_BLANK);
  vq_flush(); if (nudged) for (y = 0; y < 8; y++) { cam_nudge(4); if (wy_n > 96) wy_n -= 4; world_frame(); } while (wy_n > 96) { wy_n -= 4; world_frame(); }
}
static void box_close(void) { u8 y; if (!box_on) return; box_on = 0; if (nudged) for (y = 0; y < 8; y++) { cam_nudge(-4); wy_n += 4; world_frame(); } else for (; wy_n < 128; wy_n += 4) world_frame(); wy_n = 128; hud_init(); }
static void face(u8 f) {
  u8 x, y, t = 0; const u8 *p; if (f == face_now) return; face_now = f; p = FACES+(u16)f*272;
  if (f == NONE) { for (y = 1; y < 5; y++) for (x = 0; x < 5; x++) w(x, y, T_BLANK); col0 = 1; vq_flush(); return; }
  for (y = 1; y < 5; y++) for (x = 0; x < 4; x++) w(x, y, T_BLANK); vq_flush();
  gdma(BANK_FACES, p, 0x9000, 0, 16); far_copy(BANK_FACES, p+256, bgp+24, 8); pal_push(bg_lv, 8);
  for (y = 1; y < 5; y++) for (x = 0; x < 4; x++) vq(0x9C00 | ((u16)y << 5) | x, t++, 0x86); w(4, 1, T_BLANK); w(4, 2, T_BLANK); w(4, 3, T_BLANK); w(4, 4, T_BLANK); col0 = 5; vq_flush();
}
static void wipe(void) { u8 x, y; for (y = 1; y < 6; y++) for (x = col0; x < 20; x++) w(x, y, T_BLANK); vq_flush(); pen = col = line = 0; memset(tpx, 0, 32); ink = 3; }
static void put_tiles(void) { u16 a = 0x9000+((u16)(TT+line*18+col) << 4); gdma(0, tpx, a, 0, col < 17 ? 2 : 1); }
static void nl(void) { line++; pen = col = 0; memset(tpx, 0, 32); }
static void letter(u8 c) {
  u8 r, x = pen & 7, b, *t = tpx; u16 v;
  if (c == '*') { ink ^= 1; return; } if (c == '\n') { nl(); return; }
  far_copy(BANK_VFONT, VFONT+(u16)(c-32)*9, gl, 9);
  if (pen == 0 || x == 0) w(col0+col, line+1, TT+line*18+col); if (x+gl[0] > 8 && col < 17) w(col0+col+1, line+1, TT+line*18+col+1);
  for (r = 1; r < 9; r++) { v = (u16)gl[r] << 8; for (b = x; b; b--) v >>= 1; if (ink & 1) { *t |= HI(v); t[16] |= (u8)v; } t++; *t |= HI(v); t[16] |= (u8)v; t++; }
  put_tiles(); pen += gl[0]; if ((pen >> 3) != col) { col = pen >> 3; memcpy(tpx, tpx+16, 16); memset(tpx+16, 0, 16); }
}
static void hold(void) { u8 t = 0; do { input(); w(19, 5, (t++ & 16) ? T_BLANK : T_ARROW); world_frame(); } while (!(joyp & (J_A | J_B | J_START))); w(19, 5, T_BLANK); sfx(SFX_MOVE); }
static void say(u8 f) {
  u8 c, n = 0; box_open(); face(f); wipe();
  while ((c = rd())) { letter(c); input(); if (joyp & (J_A | J_B)) n = 1; if (c > 32 && !n) { if (!(pen & 3)) sfx(f == NONE ? SFX_MOVE : SFX_TALK0+(f & 3)); world_frame(); } }
}
static u8 ask(void) {
  u8 n = rd(), i, c, s = 0; wipe(); ink = 3;
  for (i = 0; i < n; i++) { letter(' '); letter(' '); letter(' '); while ((c = rd())) letter(c); nl(); }
  for (i = 20;;) { spr((col0 << 3)-2, 100+(s << 3), T_CURS, 6); world_frame(); input(); if (i) { i--; joyp &= ~(J_A | J_B); }      /* a moment to look, so that hurrying through the words can't answer */
    if (joyp & J_DOWN) { s = s+1 >= n ? 0 : s+1; sfx(SFX_MOVE); } if (joyp & J_UP) { s = s ? s-1 : n-1; sfx(SFX_MOVE); } if (joyp & J_A) { sfx(SFX_OK); break; } if (joyp & J_B) { s = n-1; sfx(SFX_NO); break; } }
  while (joy & (J_A | J_B)) { input(); world_frame(); }
  return s;
}
static u8 many(u8 k) { switch (k) { case 0: return g.voices; case 1: return g.sparks; case 2: return g.cores; case 3: return g.consents; case 4: return g.cells; case 5: return g.lv; case 6: return g.tins; case 8: return HAS(T_GLIDE) ? 1 : 0; case 9: case 10: case 11: case 12: return g.medal[k-9]; case 13: return night_floors(); case 14: return g.ngp; case 15: return g.more[1]; case 16: return odds(); case 17: return fishes(); default: return g.keys[9]; } }
void item_get(u8 k, u8 v) BANKED;
void script_run(u16 id) BANKED {
  far_t t; u8 op, a, b; u16 f, n; const u8 *q, *r; u8 osb = sb; const u8 *opc = pc; u8 was = box_on;
  far_copy(BANK_TAB, &scripts[id], &t, sizeof(t)); sb = t.bank; pc = (const u8 *)t.p; p_near = 0;
  for (;;) {
    op = rd();
    switch (op) {
      case 0: if (!was) box_close(); sb = osb; pc = opc; joyp = 0; return;
      case 1: say(rd()); hold(); break;
      case 2: say(rd()); break;                                    /* the question; an answer follows */
      case 3: a = ask(); { u8 i, m = rd(); q = pc; for (i = 0; i < m; i++) { r = (const u8 *)rd16(); if (i == a) q = r; } pc = q; } break;
      case 4: f = rd16(); q = (const u8 *)rd16(); if (!flag(f)) pc = q; break;
      case 5: pc = (const u8 *)rd16(); break;
      case 6: flag_set(rd16()); break;
      case 7: flag_off(rd16()); break;
      case 8: a = rd(); b = rd(); item_get(a, b); break;
      case 9: a = rd(); b = rd(); g.q[a] = b; if (b != 1) { sfx(SFX_SPARK); } break;
      case 10: a = rd(); b = rd(); q = (const u8 *)rd16(); if (g.q[a] < b) pc = q; break;
      case 11: music(rd()); break;
      case 12: sfx(rd()); break;
      case 13: shake = rd(); break;
      case 14: for (a = rd(); a; a--) { input(); world_frame(); } break;
      case 15: a = rd(); b = rd(); op = rd(); { u8 d = rd(); if (box_on) box_close(); go(a, b, op, d); } break;
      case 16: g.hp = g.hpmax; hud_dirty = 1; sfx(SFX_HEAL); break;
      case 17: save_put(); break;
      case 18: pend_shop = rd()+1; break;
      case 19: n = rd16(); q = (const u8 *)rd16(); if (g.bolts < n) pc = q; else g.bolts -= n; break;
      case 20: a = rd(); b = rd(); q = (const u8 *)rd16(); if (many(a) < b) pc = q; break;
      case 21: if (box_on) { box_close(); } if (rd()) fade_in(); else fade_out(); break;
      case 22: a = rd(); { u8 x = rd(), y = rd(), k; b = rd(); k = e_spawn(a, ((u16)x << 8)+128, ((u16)y << 8)+208, b); if (k != NONE) { e_load(k); e_store(k); } } break;
      case 23: a = rd(); for (b = 0; b < MAXE; b++) if (EN(b)->type == a) { if (EN(b)->src != NONE && rec_due(EN(b)->src)) continue;      /* only who has no more reason to be here */
        fx(FX_PUFF, EN(b)->x, EN(b)->y-80); sleep_dead(EN(b)->src); EN(b)->type = 0; } break;
      case 24: a = rd(); if (a < 4) { p_dir = a; p_fr = 0; } else p_fr = a; break;
      case 25: if (box_on) box_close(); picture(rd()); break;
      case 26: a = rd(); if (box_on) box_close(); credits(a); quit = 1; sb = osb; pc = opc; return;
      case 27: { char m[21]; for (a = 0; a < 21; a++) { m[a] = rd(); if (!m[a]) break; } toast(m); } break;
      case 28: a = rd(); b = rd(); if (a == I_CORE) g.cores -= b; else if (a == I_TIN) g.tins -= b; else if (a == I_SPARK) g.sparks -= b; else if (a == I_KEY) g.keys[9] -= b; break;
      case 29: g.trams |= bit8[rd() & 7]; break;
      case 30: p_hide = rd(); break;
      case 31: ents_wake(1); break;
      case 32: g.bolts += rd16(); if (g.bolts > 9999) g.bolts = 9999; hud_dirty = 1; sfx(SFX_COIN); break;
      case 33: gain_xp(rd()); break;
      case 34: box_close(); break;
      case 36: a = rd(); q = (const u8 *)rd16(); if (hat_on == a+1) pc = q; break;      /* people notice a hat */
      case 37: q = (const u8 *)rd16(); if (mail()) pc = q; break;
      case 38: g.more[8]++; break;
      case 39: a = rd(); b = rd(); q = (const u8 *)rd16(); if (g.more[8] % b == a) pc = q; break;
      case 40: a = rd(); q = (const u8 *)rd16(); if (odd_hint() == a) pc = q; break;
    case 35: a = rd(); if (box_on) box_close(); night_go(a); break;
    }
  }
}
void item_get(u8 k, u8 v) BANKED {
  u16 s = 0; u8 i, big = 1;
  switch (k) {
    case I_KEY: g.keys[M.dng == NONE ? 9 : M.dng] += v ? v : 1; s = SCR_I_KEY; big = 0; break;
    case I_BOLTS: g.bolts += (u16)v*5; if (g.bolts > 9999) g.bolts = 9999; sfx(SFX_COIN); { static char m[] = "FOUND 0000 BOLTS."; u16 n = (u16)v*5; for (i = 9; i > 5; i--) { m[i] = '0'+n % 10; n /= 10; } toast(m); } hud_dirty = 2; return;
    case I_TIN: if (g.tins < g.tinmax) g.tins++; s = SCR_I_TIN; big = 0; break;
    case I_CELL: g.cells++; if (!(g.cells & 3)) { if (g.hpmax < 240) g.hpmax += 6; g.hp = g.hpmax; s = SCR_I_CELL4; } else s = SCR_I_CELL; break;
    case I_CHIP: g.chips[v >> 3] |= bit8[v & 7]; s = SCR_I_CHIP0+v; break;
    case I_VOICE: g.voices++; s = SCR_I_VOICE0+v; break;
    case I_CORE: g.cores++; s = SCR_I_CORE; break;
    case I_GUN: g.guns |= bit8[v]; g.gun = v; s = SCR_I_GUN0+v; break;
    case I_TOOL: g.tools |= bit8[v]; g.tool = v; s = SCR_I_TOOL0+v; break;
    case I_BIGKEY: if (M.dng < 8) g.big |= bit8[M.dng]; else g.trams |= 128; s = SCR_I_BIGKEY; break;
    case I_SPARK: g.sparks += v; sfx(SFX_SPARK); return;
    case I_CONSENT: g.consents++; s = SCR_I_CONSENT0+v; break;
    case I_TINMAX: if (g.tinmax < 9) g.tinmax++; g.tins = g.tinmax; s = SCR_I_TINMAX; break;
    case I_RELIC: s = SCR_I_RELIC0+v; break;
    case I_HAT: flag_set(FL_HAT1+v); g.more[4] = v+1; s = SCR_I_HAT0+v; break;
  }
  sfx(big ? SFX_GET : SFX_ITEM); p_fr = HF_HOLD; hud_dirty = 2; for (i = 0; i < 20; i++) world_frame(); if (s) script_run(s); p_fr = 0;
}
