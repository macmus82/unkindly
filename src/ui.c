/* The status strip, short messages, tool wheel, level-up, title and endings. */
#pragma bank 8
#include "game.h"
u16 xp_need(void) BANKED;
u8 hud_dirty; static u8 bar_hp = 255, bar_heat = 255, was_toast; 
static void h(u8 x, u8 y, u8 t, u8 p) { vq(0x9C00 | ((u16)y << 5) | x, t, 0x80 | p); }
static const u16 hud_pal2[4] = { 0x1862, 0x5D28, 0x7F0C, 0x7FFF };
void font_load(void) BANKED { gdma(R_FONT_BANK, R_FONT, 0x9000, 0, 88); }
void hud_init(void) BANKED {
  u8 i, fc = bgp[25] != hud_pal2[1];
  for (i = 0; i < 20; i++) { h(i, 0, T_BLANK, 7); h(i, 1, T_BLANK, 7); } vq_flush();      /* first empty, then the letters: or they show for a moment in alphabetical order */
  for (i = 0; i < 4; i++) bgp[24+i] = hud_pal2[i]; if (fc && wy_n < 144) pal_push(bg_lv, 8);
  if (FLYING) gdma(R_ILET_BANK, R_ILET, 0x9000+((u16)T_IBOLT << 4), 0, 1); else gdma(R_HUD_BANK, R_HUD+((u16)(T_IBOLT-88) << 4), 0x9000+((u16)T_IBOLT << 4), 0, 1);
  font_load(); hud_dirty = 2; bar_hp = bar_heat = 255; hud_update(); vq_flush();
}
static void bar(u8 x, u8 y, u8 n, u16 v, u16 m, u8 t, u8 p) { u8 i, f, on = v != 0; u16 k; while (m > 400) { m >>= 1; v >>= 1; } k = v*(u16)(n << 3)/m; if (on && !k) k = 1; for (i = 0; i < n; i++) { f = k > 8 ? 8 : (u8)k; h(x+i, y, t+f, p); k -= f; } }
void hud_update(void) BANKED {
  u8 p; u16 v;
  if (boss_max && !(tick & 3)) hud_dirty |= 1;
  if (!hud_dirty) return;
  if (hud_dirty > 1 || boss_max) { if (toast_t && !boss_max) { txt_pal = 7; txt(0, 1, toast_b); was_toast = 1; hud_dirty = 1; } }
  p = g.hp <= (g.hpmax >> 2) && (tick & 16) ? 6 : 7;
  if (bar_hp != g.hp || hud_dirty > 1) { bar_hp = g.hp; h(0, 0, T_IHEART, 7); bar(1, 0, 6, g.hp, g.hpmax, T_BAR, 7); num(7, 0, g.hp, 3); }
  if (bar_heat != p_heat || p_over || hud_dirty > 1) { bar_heat = p_heat; h(11, 0, p_over ? T_ISTEAM : T_IHEAT, 6); bar(12, 0, 5, p_heat, g.heatmax, p_over ? T_BAR : T_BAR2, 6); h(17, 0, p_cold ? T_ICOLD : T_BLANK, 6); }
  h(10, 0, nerve >= NERVE ? ((tick & 8) ? T_BAR2+8 : T_BAR+8) : T_BAR2+nerve/3, 6);
  h(18, 0, IC_GUN+g.gun, 6); h(19, 0, g.tool == NONE ? T_BLANK : IC_TOOL+g.tool, 7);
  if (boss_max) { h(0, 1, T_IHAND, 6); bar(1, 1, 18, boss_hp, boss_max, T_BAR, 7); was_toast = 1; hud_dirty = 0; return; }
  if (!toast_t) {
    if (was_toast) { u8 i; for (i = 0; i < 20; i++) h(i, 1, T_BLANK, 7); was_toast = 0; }
    h(0, 1, T_ILV, 6); num(1, 1, g.lv, 2); h(4, 1, T_IBOLT, 7); num(5, 1, FLYING ? fl_n : g.bolts, 4); h(10, 1, T_ITIN, 6); num(11, 1, g.tins, 1); v = g.keys[M.dng == NONE ? 9 : M.dng]; h(13, 1, v ? T_IKEY : T_BLANK, 7); if (v) num(14, 1, v, 1); else h(14, 1, T_BLANK, 7); h(16, 1, NIGHT ? T_IHAND : T_ISPARK, 6); num(17, 1, NIGHT ? nw+1 : g.sparks, 3); }
  hud_dirty = 0;
}
/* hold SELECT: time stops, pick with left and right. The tin at the end is for eating */
void toolpick(void) BANKED {
  u8 i, n = 0, s = 0, id[9]; for (i = 0; i < 8; i++) if (HAS(i)) { if (g.tool == i) s = n; id[n++] = i; } id[n++] = 100;
  for (i = 0; i < 20; i++) h(i, 1, T_BLANK, 7);
  for (i = 0; i < n; i++) h(1+(i << 1), 1, id[i] == 100 ? T_ITIN : IC_TOOL+id[i], 7);
  do { input(); if (joyp & J_RIGHT) { s = s+1 >= n ? 0 : s+1; sfx(SFX_MOVE); } if (joyp & J_LEFT) { s = s ? s-1 : n-1; sfx(SFX_MOVE); } spr(9+(s << 4), 122, T_CURS, 6); spr(8+(s << 4), 118+((tick >> 3) & 1), T_HAND, 6); world_frame(); } while (joy & J_SELECT);
  if (id[s] == 100) { if (g.tins && g.hp < g.hpmax) { g.tins--; pl_heal(CHIP(CH_FEAST) ? 40 : 24); sfx(SFX_HEAL); fx(FX_STAR, p_x, p_y-200); } else sfx(SFX_NO); } else { g.tool = id[s]; sfx(SFX_OK); }
  was_toast = 1; toast_t = 0; hud_dirty = 2;
}
static void blank(u8 y0, u8 y1) { u8 x, y; for (y = y0; y < y1; y++) for (x = 0; x < 20; x++) h(x, y, T_BLANK, 7); vq_flush(); }
void levelup(void) BANKED {
  u8 s = 0, y; lv_up--; sfx(SFX_GET); for (y = 0; y < 30; y++) { if (!(y & 7)) fx(FX_STAR, p_x-60+(rnd() & 127), p_y-200); world_frame(); }
  blank(0, 7); for (y = 0; y < 20; y++) h(y, 0, T_LINE, 7); txt_pal = 6; txt(1, 1, "LEVEL"); num(7, 1, g.lv, 2); txt_pal = 7; txt(10, 1, "PICK ONE:"); txt(3, 2, "HEALTH +4"); txt(3, 3, "HEAT ROOM +3"); txt(3, 4, "CHIP POINTS +1"); vq_flush();
  for (; wy_n > 96; wy_n -= 4) world_frame();
  for (y = 0; ; y++) { input(); if (joyp & J_DOWN) { s = s == 2 ? 0 : s+1; sfx(SFX_MOVE); } if (joyp & J_UP) { s = s ? s-1 : 2; sfx(SFX_MOVE); } spr(12, 108+(s << 3), T_CURS, 6); world_frame(); if ((joyp & J_A) && y > 20) break; if (y == 255) y = 100; }
  if (s == 0) { if (g.hpmax < 240) g.hpmax += 4; } else if (s == 1) g.heatmax += 3; else g.cpmax++; g.hp = g.hpmax; sfx(SFX_OK); pl_recalc();
  for (; wy_n < 128; wy_n += 4) world_frame(); hud_init(); joyp = 0;
}
void gameover(void) BANKED {
  u8 s = 0, i; fade_out(); wy_n = 0; PAGE_CLEAR(); txt_pal = 7; txt(2, 5, "KINDLY LIE DOWN."); txt_pal = 6; txt(2, 7, "YOU HAVE DONE SO"); txt(2, 8, "VERY WELL."); txt_pal = 7; txt(5, 12, "GET UP"); txt(5, 14, "REST"); vq_flush(); bg_lv = 8; p_hide = 1; frame_end(); fade_in(); music(MUS_OVER);
  for (i = 0;; i++) { input(); if (joyp & (J_UP | J_DOWN)) { s ^= 1; sfx(SFX_MOVE); } spr(28, 92+(s << 4), T_CURS, 6); frame_end(); if (joyp & (J_A | J_START)) break; }
  sfx(SFX_OK); fade_out(); p_hide = 0; if (s) { g.hp = g.hpmax; save_put(); quit = 1; }
}
void name_card(void) BANKED { if (M.mode == M_FIELD && !M.region && mail()) { toast("MAIL FOR YOU AT HOME"); return; } if (M.name[0]) { toast(M.name); if (side && M.cond != NONE && flag(FL_STAR1+M.cond-1)) toast_b[19] = '*'; } }
u8 title(void) BANKED {
  u8 s = 0, r = 0, i, ok[3], y; music(MUS_TITLE); wy_n = 0; bg_lv = 8; font_load(); PAGE_CLEAR(); for (i = 0; i < 4; i++) bgp[24+i] = hud_pal2[i]; far_copy(R_OPAL_BANK, R_HPAL, bgp+28, 8);
  p_hide = 1; picture(0); wy_n = 104;
  for (;;) {
    blank(0, 5); txt_pal = 7;
    for (i = 0; i < 3; i++) { ok[i] = save_get(i); txt(3, 1+i, "FILE"); num(8, 1+i, i+1, 1); if (ok[i]) { txt_pal = 6; txt(10, 1+i, "LV"); num(12, 1+i, g.lv, 2); num(15, 1+i, g.hours/60, 2); txt(17, 1+i, ":"); num(18, 1+i, g.hours % 60, 2); if (g.hours % 60 < 10) h(18, 1+i, T_DIGIT, 6); txt_pal = 7; } else txt(10, 1+i, "- NEW -"); }
    vq_flush(); fade_in();
    for (;;) { input(); if (joyp & J_DOWN) { s = s == 2 ? 0 : s+1; sfx(SFX_MOVE); } if (joyp & J_UP) { s = s ? s-1 : 2; sfx(SFX_MOVE); } spr(12, 108+(s << 3), T_CURS, 6); frame_end(); if (joyp & (J_A | J_START)) break; }
    sfx(SFX_OK); slot = s; if (!ok[s]) { new_game(); break; }
    save_get(s); y = (g.opt & 0x70) ? 1 : 0;      /* whoever has seen an ending may begin again with everything Wren has learnt */
    blank(0, 5); txt(3, 1, "CARRY ON"); if (y) { txt_pal = 6; txt(3, 2, "SAY IT AGAIN"); num(16, 2, g.ngp+2, 1); txt_pal = 7; } txt(3, 2+y, "START AGAIN"); txt(3, 3+y, "BACK"); vq_flush(); r = 0;
    for (;;) { input(); if (joyp & J_DOWN) { r = r == 2+y ? 0 : r+1; sfx(SFX_MOVE); } if (joyp & J_UP) { r = r ? r-1 : 2+y; sfx(SFX_MOVE); } spr(12, 108+(r << 3), T_CURS, 6); frame_end(); if (joyp & (J_A | J_START)) break; if (joyp & J_B) { r = 2+y; break; } }
    sfx(SFX_OK); if (r == 2+y) continue; if (r == 0) break; y = y && r == 1;
    blank(0, 5); txt(3, 1, "ARE YOU SURE?"); txt(3, 2, "NO"); txt(3, 3, y ? "YES, ONCE MORE" : "YES, FORGET IT"); vq_flush(); r = 0;
    for (;;) { input(); if (joyp & (J_DOWN | J_UP)) { r ^= 1; sfx(SFX_MOVE); } spr(12, 116+(r << 3), T_CURS, 6); frame_end(); if (joyp & (J_A | J_START)) break; if (joyp & J_B) { r = 0; break; } }
    sfx(SFX_OK); if (!r) continue; if (y) ng_plus(); else new_game(); break;
  }
  fade_out(); p_hide = 0; mapid = NONE; return 1;
}
/* a painted scene, 160 x 96, with the words below it */
void tiles_forget(void) BANKED;
void picture(u8 n) BANKED {
  u16 i; u8 x, y; const u8 *p = (const u8 *)0x4000; sheet_t t; u8 a[20];
  far_copy(BANK_TAB, &pics[n], &t, sizeof(t)); p = (const u8 *)t.p; fade_out(); p_hide = 1; ents_sleep(); shots_clear(); tiles_forget();
  gdma(t.bank, p, 0x9000, 1, 128); gdma(t.bank, p+2048, 0x8800, 1, 112);
  CAM_SET(0, 0) scx_n = scy_n = 0; frame_end();
  for (y = 0; y < 18; y++) { if (y < 12) far_copy(t.bank, p+3840+(u16)y*20, a, 20); for (x = 0; x < 20; x++) vq(0x9800 | ((u16)y << 5) | x, y < 12 ? y*20+x : T_BLANK, y < 12 ? a[x] : 0x87); }
  far_copy(t.bank, p+3840+240, bgp, 48); vq_flush(); bg_lv = 8; if (n) { if (wy_n > 96) wy_n = 144; fade_in(); }
}
void credits(u8 e) BANKED {
  u8 i, y; static const char *const c[] = { CREDITS }; fade_out(); wy_n = 0; PAGE_CLEAR(); bg_lv = 8; p_hide = 1; fade_in(); music(MUS_END);
  for (i = 0; c[i]; i++) { y = i % 14; if (!y && i) { for (y = 0; y < 250; y++) { input(); frame_end(); if (joyp & J_A) break; } PAGE_CLEAR(); y = 0; } txt_pal = c[i][0] == '*' ? 6 : 7; { const char *q = c[i][0] == '*' ? c[i]+1 : c[i]; txt((20-(u8)strlen(q)) >> 1, 1+y, q); } vq_flush(); for (y = 0; y < 12; y++) frame_end(); }
  txt_pal = 6; txt(e == 2 ? 1 : 3, 16, e == 0 ? "ENDING: COMFORT" : e == 1 ? "ENDING: SILENCE" : "THE LONG ARGUMENT"); g.opt |= 16 << e; save_put(); do { input(); frame_end(); } while (!(joyp & (J_START | J_A))); fade_out();
}
