/* START: map, gear, chips, jobs, system. Also shops and the tram. */
#pragma bank 9
#include "game.h"
extern u16 pend_scr;
#include "text.h"
u16 xp_need(void) BANKED;
u8 page, sel; static u8 top;
/* what only the menus need lives behind the map, in another bank of work memory */
static __at(0xD000) char lb[64]; static __at(0xD040) u8 own[N_CHIPS+2]; static __at(0xD080) u8 job[48]; static __at(0xD0C0) char qb2[142];
#define ALT SVBK_REG = 3
#define MAP SVBK_REG = 2
static void h(u8 x, u8 y, u8 t, u8 p) { vq(0x9C00 | ((u16)y << 5) | x, t, 0x80 | p); }
static void blank(u8 y0, u8 y1) { u8 x, y; for (y = y0; y < y1; y++) for (x = 0; x < 20; x++) h(x, y, T_BLANK, 7); }
static void mframe(void) { input(); frame_end(); }
static void t7(u8 x, u8 y, const char *s) { txt_pal = 7; txt(x, y, s); }
static void t6(u8 x, u8 y, const char *s) { txt_pal = 6; txt(x, y, s); }
/* wraps a description over lines of 18 */
static void para(u8 y, const char *s, u8 rows) {
  u8 n, i, k; while (rows--) { for (n = 0; s[n] && n < 18; n++) ; if (s[n]) while (n && s[n] != ' ') n--; for (i = 0; i < 18; i++) lb[i] = i < n ? s[i] : ' '; lb[18] = 0; txt(1, y++, lb); s += n; while (*s == ' ') s++; k = 0; }
}
static u8 updown(u8 n) { u8 o = sel; if (!n) return 0; if (joyp & J_DOWN) sel = sel+1 >= n ? 0 : sel+1; if (joyp & J_UP) sel = sel ? sel-1 : n-1; if (o != sel) sfx(SFX_MOVE); return o != sel; }
static void cursor(u8 x, u8 y) { spr(x+((tick >> 3) & 1), y+4, T_CURS, 6); }      /* y: one line above */
#define TABS 6
static const char *const tabs[TABS] = { "MAP", "GEAR", "CHIPS", "JOBS", "FILES", "SYSTEM" }; static u8 aim;
static void head(void) { u8 i; PAGE_CLEAR(); t6(1, 0, "<"); t7(3, 0, tabs[page]); t6(18, 0, ">"); for (i = 0; i < 20; i++) h(i, 1, T_LINE, 7); for (i = 0; i < TABS; i++) h(11+i, 0, i == page ? T_BAR+8 : T_BAR, 6); }

static void p_map(void) {
  u8 i, x, y, b; t7(1, 2, regions[g.region]);
  aim = 0; if (M.mode == M_DUNGEON && M.dng != NONE) {
    for (i = 0; i < M.nr; i++) { room_t r; far_copy(M.bank, (const u8 *)M.rooms+((u16)i << 3), &r, 8); if (!(g.rooms[M.dng][i >> 3] & bit8[i & 7]) && !(r.fl & RF_BOSS)) continue; for (y = 0; y < r.h/8; y++) for (x = 0; x < r.w/10; x++) h(3+r.x/10+x, 5+r.y/8+y, (r.fl & RF_BOSS) ? T_IHAND : i == room_no ? T_BAR+8 : T_BAR2+8, i == room_no ? 7 : 6); }
    t7(11, 5, "KEYS"); num(16, 5, g.keys[M.dng], 1); if (M.dng < 8 ? (g.big & bit8[M.dng]) : (g.trams & 128)) t6(11, 7, "SEAL KEY");
  } else {
    if (M.mode == M_FIELD) { g.lastx = HI(p_x); g.lasty = HI(p_y); } aim = way_find();
    gdma(R_MAPS_BANK, R_MAPS+((u16)g.region << 10), 0x8800, 0, 64);
    for (y = 0; y < 8; y++) for (x = 0; x < 8; x++) { i = (y << 3) | x; b = g.seen[g.region][y] & bit8[x]; vq(0x9C00 | ((u16)(y+4) << 5) | (x+1), b ? 128+i : T_BLANK, 0x06); }
    t6(10, 4, "CONSENTS"); num(19, 4, g.consents, 1); t6(10, 5, "VOICES"); num(18, 5, g.voices, 2); t6(10, 6, "SPARKS"); num(18, 6, g.sparks, 2); t6(10, 7, "CELLS"); num(18, 7, g.cells, 2); t6(10, 8, "CORES"); num(18, 8, g.cores, 2);
    b = 0; for (i = 0; i != 36; i++) if (flag(FL_STAR1+i)) b++; if (b) { t6(10, 9, "STARS"); num(18, 9, b, 2); } if ((b = odds()) != 0) { t6(10, 10, "ODDS"); num(18, 10, b, 2); } if ((b = fishes()) != 0) { t6(10, 11, "FISH"); num(18, 11, b, 2); }      /* nobody says that there are any before the first one turns up */
  }
  txt_pal = 7; for (i = 0; i < N_GOALS; i++) if (!flag(goal_f[i])) break; t6(1, 12, "NEXT:"); if (flag(FL_MOTH)) t7(8, 12, "A: ASK MOTH"); txt_pal = 7; para(13, goals[i < N_GOALS ? i : N_GOALS-1], 5);
}
/* the next hat she owns after this one, 0: none (takes it off) */
static u8 hat_next(u8 n) { for (; n < 10; n++) if (flag(FL_HAT1+n)) return n+1; return 0; }
static void p_gear(void) {
  u8 i; t6(1, 2, "LEVEL"); txt_pal = 7; num(7, 2, g.lv, 2); if (g.lv < 30) { t6(10, 2, "NEXT"); txt_pal = 7; num(15, 2, xp_need()-g.xp, 5); } else t6(10, 2, "THE TOP");
  t6(1, 3, "HP"); txt_pal = 7; num(4, 3, g.hp, 3); h(7, 3, cmap_slash, 7); num(8, 3, g.hpmax, 3); t6(12, 3, "HEAT"); txt_pal = 7; num(17, 3, g.heatmax, 2);
  for (i = 0; i < 6; i++) { if (g.guns & bit8[i]) { h(3, 5+i, IC_GUN+i, 6); txt_pal = g.gun == i ? 6 : 7; txt(5, 5+i, gunn[i]); t6(16, 5+i, "LV"); txt_pal = 7; num(18, 5+i, g.gunlv[i], 1); } else t7(5, 5+i, "---"); }
  blank(11, 12); if (hat_on) { h(3, 11, T_BAR+8, 6); t6(5, 11, hatn[hat_on-1]); } else t7(5, 11, hat_next(0) ? "NO HAT" : "---");
  h(3, 12, T_ITIN, 6); t7(5, 12, "EAT A TIN"); txt_pal = 7; num(17, 12, g.tins, 1); h(18, 12, cmap_slash, 7); num(19, 12, g.tinmax, 1);
  txt_pal = 6; for (i = 0; i < 8; i++) h(1+(i << 1), 17, HAS(i) ? IC_TOOL+i : T_BLANK, 7);
}
static void gear_txt(void) { txt_pal = 7; if (sel < 6) { if (g.guns & bit8[sel]) para(14, gund[sel], 3); else blank(14, 17); } else if (sel == 6) para(14, hat_on ? hatd[hat_on-1] : hat_next(0) ? "A: PUT ON A HAT." : "A HEAD WITH NO HAT ON IT. NOT YET.", 3); else para(14, "HEALS 24. HOLD SELECT TO EAT ONE ANYWHERE.", 3); }
static u8 n_own;
static u8 used(void) { u8 i, s = 0; for (i = 0; i < N_CHIPS; i++) if (CHIP(i)) s += chipc[i]; return s; }
static void p_chips(void) {
  u8 i, k; n_own = 0; for (i = 0; i < N_CHIPS; i++) if (g.chips[i >> 3] & bit8[i & 7]) own[n_own++] = i;
  t6(1, 2, "IN USE"); txt_pal = 7; num(8, 2, used(), 2); t6(11, 2, "OF"); txt_pal = 7; num(14, 2, g.cpmax, 2);
  for (i = 0; i < 9; i++) { blank(4+i, 5+i); k = top+i; if (k < n_own) { k = own[k]; txt_pal = CHIP(k) ? 6 : 7; if (CHIP(k)) h(2, 4+i, T_BAR+8, 6); txt(3, 4+i, chipn[k]); num(18, 4+i, chipc[k], 1); } }
  if (!n_own) para(6, "CHIPS CHANGE HOW YOU FIGHT. FIND THEM, OR BUY THEM.", 4);
}
static u8 n_job;
static void qtext(u8 q, u8 st) {      /* title is string 0 */
  far_t t; const u8 *p; u8 c; far_copy(BANK_TAB, &quests[q], &t, sizeof(t)); p = (const u8 *)t.p; while (st--) { do { c = far_b(t.bank, p); p++; } while (c); }
  for (c = 0; c < 63; c++) { lb[c] = far_b(t.bank, p); p++; if (!lb[c]) break; } lb[63] = 0;
}
#define JROWS 6      /* the list is short so that every word of the job fits under it */
static void p_jobs(void) {
  u8 i, q; n_job = 0; for (i = 0; i < N_QUESTS; i++) if (g.q[i] && g.q[i] != 255) job[n_job++] = i; for (i = 0; i < N_QUESTS; i++) if (g.q[i] == 255) job[n_job++] = i;
  for (i = 0; i < JROWS; i++) { blank(3+i, 4+i); q = top+i; if (q < n_job) { q = job[q]; txt_pal = g.q[q] == 255 ? 6 : 7; qtext(q, 0); lb[17] = 0; txt(3, 3+i, lb); } }
  if (!n_job) para(6, "NOBODY HAS ASKED YOU FOR ANYTHING YET.", 3);
}
static void job_txt(void) { far_t t; const u8 *p; u8 c, st; if (!n_job) return; c = job[sel]; st = g.q[c]; if (st == 255) { blank(10, 18); t6(1, 10, "DONE."); return; } far_copy(BANK_TAB, &quests[c], &t, sizeof(t)); p = (const u8 *)t.p; while (st--) { do { c = far_b(t.bank, p); p++; } while (c); } far_copy(t.bank, p, qb2, 141); qb2[141] = 0; txt_pal = 7; para(10, qb2, 8); }
static const char *const sysl[5] = { "SAVE", "MUSIC", "GENTLE MODE", "TITLE SCREEN", "BACK" };
static void p_sys(void) { u8 i; for (i = 0; i < 5; i++) t7(3, 4+(i << 1), sysl[i]); t6(15, 6, (g.opt & 1) ? "ON " : "OFF"); t6(15, 8, (g.opt & 4) ? "ON " : "OFF"); t6(1, 15, "TIME"); txt_pal = 7; num(6, 15, g.hours/60, 2); t7(8, 15, ":"); num(9, 15, g.hours % 60, 2); if (g.hours % 60 < 10) h(9, 15, T_DIGIT, 7); t6(1, 16, "FALLEN"); txt_pal = 7; num(8, 16, g.deaths, 4); }
#define FROWS 6
/* what Wren knows about the machines. A picture of the one under the cursor goes where the first sheet of the map was: slots_reload() puts that back */
static u8 pic_t, pic_a;
static void p_files(void) {
  u8 i, q, n = 0; far_t t; for (i = 0; i < N_FILES; i++) if (MET(i)) n++; t6(1, 2, "ON FILE"); txt_pal = 7; num(9, 2, n, 2); t6(12, 2, "OF"); txt_pal = 7; num(15, 2, N_FILES, 2);
  for (i = 0; i < FROWS; i++) { blank(4+i, 5+i); q = top+i; if (MET(q)) { far_copy(BANK_TAB, &files[q], &t, sizeof(t)); far_copy(t.bank, (const u8 *)t.p, lb, 14); lb[14] = 0; txt_pal = q > 27 ? 6 : 7; txt(3, 4+i, lb); } else t7(3, 4+i, "?????"); }
}
static void file_txt(void) {
  far_t t; const u8 *p; u8 c; etype_t e; sheet_t s; pic_t = NONE; if (!MET(sel)) { blank(11, 18); t7(1, 11, sel > 27 ? "YOU WILL KNOW." : "NOT MET YET."); return; }
  far_copy(BANK_TAB, &files[sel], &t, sizeof(t)); p = (const u8 *)t.p; do { c = far_b(t.bank, p); p++; } while (c); far_copy(t.bank, p, qb2, 141); qb2[141] = 0; txt_pal = 7; para(11, qb2, 5);
  c = sel < 27 ? sel+1 : sel == 27 ? E_TENDER : E_GLOVE; far_copy(BANK_TAB, &etab[c], &e, sizeof(e)); far_copy(BANK_TAB, &sheets[e.sheet], &s, sizeof(s)); vq_flush(); gdma(s.bank, (const u8 *)s.p, 0x8000, 1, s.n < 16 ? s.n : 16); pic_t = e.tile << 2; pic_a = e.att | 8;
}
static void build(void) { head(); switch (page) { case 0: p_map(); break; case 1: p_gear(); gear_txt(); break; case 2: p_chips(); if (n_own) { txt_pal = 7; para(14, chipd[own[sel]], 3); } break; case 3: p_jobs(); job_txt(); break; case 4: p_files(); file_txt(); break; case 5: p_sys(); } vq_flush(); }
void menu(void) BANKED {
  u8 k, x, y; sfx(SFX_OK); p_fr = 0; fade_out(); ALT; wy_n = 0; bg_lv = 8; sel = top = 0; build(); frame_end(); fade_in();
  for (;;) {
    mframe(); if (joyp & (J_START | J_B)) break;
    if (joyp & (J_LEFT | J_RIGHT)) { page = joyp & J_RIGHT ? (page+1) % TABS : (page+TABS-1) % TABS; sel = top = 0; sfx(SFX_MOVE); build(); continue; }
    switch (page) {
      case 0: if ((joyp & J_A) && flag(FL_MOTH) && !boss_max) { pend_scr = SCR_MOTHTALK; goto out; } if (M.mode == M_DUNGEON && M.dng != NONE) break; if (aim) spr(8+way_x-4, 32+way_y-9-((tick >> 3) & 1), T_WAY, 0x4A); if (tick & 16) { if (M.mode == M_FIELD) { x = HI(p_x); y = HI(p_y); } else { x = g.lastx; y = g.lasty; } spr(8+x-4, 32+y-8, T_DOT, 6); } break;
      case 1: if (updown(8)) gear_txt(); cursor(12, 32+(sel << 3)); if (joyp & J_A) { if (sel < 6 && (g.guns & bit8[sel])) { g.gun = sel; sfx(SFX_OK); build(); } else if (sel == 6 && hat_next(0)) { hat_on = hat_next(hat_on); sfx(hat_on ? SFX_OK : SFX_NO); build(); } else if (sel == 7 && g.tins && g.hp < g.hpmax) { g.tins--; pl_heal(CHIP(CH_FEAST) ? 40 : 24); sfx(SFX_HEAL); build(); } else sfx(SFX_NO); } break;
      case 2: if (!n_own) break; if (updown(n_own)) { if (sel < top) top = sel; if (sel > top+8) top = sel-8; p_chips(); txt_pal = 7; para(14, chipd[own[sel]], 3); } cursor(4, 24+((sel-top) << 3)); if (joyp & J_A) { k = own[sel]; if (CHIP(k)) { g.chon[k >> 3] &= ~bit8[k & 7]; sfx(SFX_NO); } else if (used()+chipc[k] <= g.cpmax) { g.chon[k >> 3] |= bit8[k & 7]; sfx(SFX_OK); } else { sfx(SFX_DRY); t6(1, 17, "NOT ENOUGH POINTS"); break; } pl_recalc(); p_chips(); } break;
      case 3: if (!n_job) break; if (updown(n_job)) { if (sel < top) top = sel; if (sel > top+JROWS-1) top = sel-(JROWS-1); p_jobs(); job_txt(); } cursor(12, 16+((sel-top) << 3)); break;
      case 4: if (updown(N_FILES)) { if (sel < top) top = sel; if (sel > top+FROWS-1) top = sel-(FROWS-1); p_files(); file_txt(); } cursor(12, 24+((sel-top) << 3)); if (pic_t != NONE) { x = pic_t+((tick & 16) >> 2); spr(140, 44, x, pic_a); spr(148, 44, x+2, pic_a); } break;
      case 5: updown(5); cursor(12, 24+(sel << 4)); if (joyp & J_A) { sfx(SFX_OK); if (sel == 0) { save_put(); t6(9, 4, "SAVED."); } else if (sel == 1) { g.opt ^= 1; music(0); music(M.mus); p_sys(); } else if (sel == 2) { g.opt ^= 4; p_sys(); } else if (sel == 3) { save_put(); quit = 1; goto out; } else goto out; } break;
    }
  }
out:
  sfx(SFX_NO); fade_out(); MAP; wy_n = 128; bg_lv = dark && !lit ? 3 : 8; slots_reload(); hud_init(); pl_draw(); world_frame(); if (!quit) fade_in(); joyp = 0;
}
/* ---------------------------------------------------------------- buying things */
void shop(u8 id) BANKED {
  shop_t it[6]; u8 i, n; u16 pr; const char *s; fade_out(); ALT; wy_n = 0; bg_lv = 8; sel = 0; if (id != 99) { far_copy(BANK_TAB, &shops[id], it, sizeof(it)); if (HAT(H_TOP)) for (i = 0; i < 6; i++) it[i].p -= it[i].p >> 2; }
again:
  PAGE_CLEAR(); t7(2, 0, id == 99 ? "WORKBENCH" : "FOR SALE"); h(12, 0, T_IBOLT, 7); num(13, 0, g.bolts, 4); for (i = 0; i < 20; i++) h(i, 1, T_LINE, 7); n = 0;
  if (id == 99) { t6(1, 12, "CORES"); txt_pal = 7; num(7, 12, g.cores, 2); for (i = 0; i < 6; i++) if (g.guns & bit8[i]) { t7(3, 3+n, gunn[i]); t6(12, 3+n, "LV"); txt_pal = 7; num(14, 3+n, g.gunlv[i], 1); own[n++] = i; } }
  else for (i = 0; i < 6; i++) if (it[i].k && !(it[i].f != NOFLAG && flag(it[i].f))) { s = it[i].k == I_CHIP ? chipn[it[i].v] : it[i].k == I_GUN ? gunn[it[i].v] : itemn[it[i].k]; t7(3, 3+n, s); num(16, 3+n, it[i].p, 4); own[n++] = i; }
  t7(3, 3+n, "LEAVE"); n++; vq_flush(); if (sel >= n) sel = n-1; if (wy_n == 0) { frame_end(); fade_in(); }
  for (i = 1;;) {
    if (i) { i = 0; blank(14, 17); txt_pal = 7; if (sel < n-1) { u8 k = own[sel]; if (id == 99) { if (g.gunlv[k] >= 3) para(14, "AS GOOD AS IT GETS.", 2); else { t7(1, 14, "BOLTS"); num(8, 14, g.gunlv[k] == 1 ? 250 : 700, 4); t7(1, 15, "CORES"); num(8, 15, g.gunlv[k], 1); } } else para(14, it[k].k == I_CHIP ? chipd[it[k].v] : it[k].k == I_GUN ? gund[it[k].v] : itemd[it[k].k], 3); } }
    mframe(); cursor(12, 16+(sel << 3)); if (updown(n)) i = 1; if (joyp & J_B) break;
    if (joyp & J_A) {
      if (sel == n-1) break; { u8 k = own[sel];
      if (id == 99) { pr = g.gunlv[k] == 1 ? 250 : 700; if (g.gunlv[k] < 3 && g.bolts >= pr && g.cores >= g.gunlv[k]) { g.bolts -= pr; g.cores -= g.gunlv[k]; g.gunlv[k]++; sfx(SFX_GET); goto again; } sfx(SFX_DRY); }
      else if (g.bolts < it[k].p || (it[k].k == I_TIN && g.tins >= g.tinmax)) sfx(SFX_DRY);
      else { g.bolts -= it[k].p; if (it[k].f != NOFLAG) flag_on(it[k].f); switch (it[k].k) { case I_CHIP: g.chips[it[k].v >> 3] |= bit8[it[k].v & 7]; break; case I_GUN: g.guns |= bit8[it[k].v]; g.gun = it[k].v; break; case I_TIN: g.tins++; break; case I_CELL: g.cells++; if (!(g.cells & 3)) { if (g.hpmax < 240) g.hpmax += 6; g.hp = g.hpmax; } break; case I_CORE: g.cores++; break; case I_TINMAX: if (g.tinmax < 9) g.tinmax++; g.tins = g.tinmax; break; case I_KEY: g.keys[9]++; break; } sfx(SFX_GET); goto again; } } }
  }
  sfx(SFX_NO); fade_out(); MAP; wy_n = 128; bg_lv = dark && !lit ? 3 : 8; hud_init(); world_frame(); fade_in(); joyp = 0;
}
void trams_menu(void) BANKED {
  u8 i, n = 0; fade_out(); ALT; wy_n = 0; bg_lv = 8; sel = 0; PAGE_CLEAR(); t7(2, 0, "THE OLD TRAM"); for (i = 0; i < 20; i++) h(i, 1, T_LINE, 7);
  for (i = 0; i < 8; i++) if (g.trams & bit8[i] && i != 7) { t7(3, 3+n, regions[i]); own[n++] = i; } if (flag(FL_TRAM8)) { t7(3, 3+n, regions[7]); own[n++] = 7; } t7(3, 3+n, "STAY"); n++; vq_flush(); frame_end(); fade_in();
  for (;;) { mframe(); cursor(12, 16+(sel << 3)); updown(n); if (joyp & J_B) { sel = n-1; break; } if (joyp & J_A) break; }
  fade_out(); i = own[sel]; MAP; wy_n = 128; bg_lv = 8; hud_init(); if (sel < n-1) { sfx(SFX_DOOR); go(tram_m[i], tram_x[i], tram_y[i], 0); go_now(); } else { sfx(SFX_NO); world_frame(); fade_in(); } joyp = 0;
}
