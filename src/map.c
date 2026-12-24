/* Loading maps, the camera, rooms and their rules, doors, and waking up whatever lives nearby. */
#pragma bank 1
#include "game.h"
u16 camx, camy, cam4x, cam4y; u8 mapid = NONE, side, dark, lit, shake, hitstop, room_no, room_state, n_need, n_on; u8 go_map, go_x, go_y, go_d;
u8 room_t0; static u8 tset_now = NONE, slot_now[16], mus_now, anim_f, scan_i; static tset_t T; static u8 awake[32], gone[32]; static u16 c_tx, c_ty; u8 in_x;      /* in_x: the column where Wren came in */
static rec_t rc; static patch_t pt; static exit_t ex;
static const u8 *const D0 = (const u8 *)0;
#define FAR(off, i, sz) ((const u8 *)(off)+(u16)(i)*(sz))

void go(u8 map, u8 x, u8 y, u8 dir) BANKED { go_map = map; go_x = x; go_y = y; go_d = dir; }
/* ---------------------------------------------------------------- sprite sheets in video RAM */
static void slot_load(u8 i) { sheet_t s; u8 id = M.sheets[i]; if (id == NONE || slot_now[i] == id) return; slot_now[i] = id; far_copy(BANK_TAB, &sheets[id], &s, sizeof(s)); if (i < 8) gdma(s.bank, (const u8 *)s.p, 0x8000+((u16)i << 8), 1, s.n); else gdma(s.bank, (const u8 *)s.p, 0x8800+((u16)(i-8) << 8), 0, s.n); }
void slots_reload(void) BANKED { u8 i; hat_now = NONE; gdma(R_OBJ2_BANK, R_OBJ2, 0x8B00, 0, R_OBJ2_N); for (i = 0; i < 16; i++) { slot_now[i] = NONE; slot_load(i); } }
/* first tile of a sheet; bit 0 set = video bank 1 */
u8 slot_tile(u8 sheet) BANKED { u8 i; for (i = 0; i < 16; i++) if (M.sheets[i] == sheet) return i < 8 ? (i << 4) | 1 : 128+((i-8) << 4); return 0; }

/* ---------------------------------------------------------------- patches: the map remembers what you did */
static void patch_get(u16 i) { far_copy(M.bank, FAR(M.patches, i, 6), &pt, 6); }
void flag_set(u16 f) BANKED {
  u16 i; if (f == NOFLAG || flag(f)) return; flag_on(f);
  for (i = 0; i < M.np; i++) { patch_get(i); if (pt.flag == f) { set_cell(pt.x, pt.y, pt.m); fx(FX_PUFF, ((u16)pt.x << 8)+128, ((u16)pt.y << 8)+128); } }
  scan_i = 0;
}
static void room_doors(u8 shut) { u16 i, k = 0x4000 | room_no; for (i = 0; i < M.np; i++) { patch_get(i); if (pt.flag == k) { set_cell(pt.x, pt.y, shut ? pt.m : pt.m2); fx(FX_PUFF, ((u16)pt.x << 8)+128, ((u16)pt.y << 8)+128); } } sfx(SFX_DOOR); }
static u8 under(u8 m) { return far_b(T.bank, (const u8 *)T.under+m); }
void cell_break(u8 x, u8 y) BANKED {
  u16 i; for (i = 0; i < M.np; i++) { patch_get(i); if (pt.x == x && pt.y == y && !(pt.flag & 0x4000)) { flag_set(pt.flag); return; } }
  set_cell(x, y, under(cell_at(x, y)));
}
/* a stone block slides one cell; the sliding itself is an entity */
void cell_push(u8 x, u8 y, u8 dir) BANKED {
  u8 nx = x, ny = y, k, m = cell_at(x, y); if (dir == 0) ny++; else if (dir == 1) ny--; else if (dir == 2) nx--; else nx++;
  if (nx < R.x || ny < R.y || nx >= R.x+R.w || ny >= R.y+R.h) return;
  k = mkind[cell_at(nx, ny)]; if (kfl[k] & (F_SOLID | F_LOW) || k == K_WARP || k == K_STAIR) return;
  set_cell(x, y, under(m)); k = e_spawn(E_SLIDER, ((u16)x << 8)+128, ((u16)y << 8)+208, m); if (k != NONE) { EN(k)->dir = dir; EN(k)->t = 16; } sfx(SFX_PUSH);
}
/* ---------------------------------------------------------------- waking things up */
void sleep_dead(u8 src) BANKED { if (src != NONE) gone[src >> 3] |= bit8[src & 7]; }
/* All places are taken: a machine out of sight (or something that was dropped) gives way to whoever and whatever belongs here. */
static u8 make_room(void) {
  static u8 i, seen; static ent_t *e;
  for (seen = 0; seen != 2; seen++) for (i = 0; i != MAXE; i++) {
    if (i == cur_e) continue; e = EN(i);
    if ((e->type == E_COIN || e->type == E_HEART) && e->src == NONE) { if (!seen && e_sx[i] != NONE) continue; }
    else if (e_sx[i] != NONE || (e->fl & (EF_OBJ | EF_BOSS | EF_ALLY))) continue;
    ent_doze(e->src); e->type = 0; e_sx[i] = NONE; return 1;
  }
  return 0;
}
static void wake_one(u8 i) {
  u8 k, b = bit8[i & 7], *w = &awake[i >> 3];
  if ((*w | gone[i >> 3]) & b) return;
  far_copy(M.bank, FAR(M.ents, i, 10), &rc, 10);
  if (M.mode == M_FIELD || M.mode == M_SIDE) { u8 dx = rc.x-HI(cam4x)+4, dy = rc.y-HI(cam4y)+4; if (dx > 18 || dy > 16) return; }
  else if (rc.x < R.x || rc.y < R.y || rc.x >= R.x+R.w || rc.y >= R.y+R.h) return;
  if (rc.cond && !flag(rc.cond)) return;
  if (rc.flag != NOFLAG && rc.type < E_STAYS && flag(rc.flag)) return;
  k = e_spawn(rc.type, ((u16)rc.x << 8)+128, ((u16)rc.y << 8)+(side ? 255 : 208), rc.a);
  if (k == NONE) { if (rc.type <= E_BOMB || M.mode != M_FIELD || !make_room()) return; k = e_spawn(rc.type, ((u16)rc.x << 8)+128, ((u16)rc.y << 8)+208, rc.a); if (k == NONE) return; }
  EN(k)->src = i; EN(k)->b = (u8)rc.arg; EN(k)->c = HI(rc.arg); if (rc.type >= E_STAYS && rc.flag != NOFLAG && flag(rc.flag)) EN(k)->st = 1; *w |= b; if (rc.flag == NOFLAG && rc.type < E_STAYS && !(rc.a & 8)) e_tr[k] = tr_pick(k);
}
void ents_wake(u8 all) BANKED {
  u8 i, n; if (!M.ne) return;
  if (all) { for (i = 0; i < M.ne; i++) wake_one(i); return; }
  for (n = 6; n; n--) { wake_one(scan_i); if (++scan_i >= M.ne) scan_i = 0; }
}
/* the persistent flag and the argument of the record an entity came from */
void rec_of(u8 src) BANKED { if (src == NONE) { rc.flag = NOFLAG; rc.arg = 0; return; } far_copy(M.bank, FAR(M.ents, src, 10), &rc, 10); }
u16 rec_flag(u8 src) BANKED { rec_of(src); return rc.flag; }
u16 rec_arg(u8 src) BANKED { rec_of(src); return rc.arg; }
u8 rec_due(u8 src) BANKED { rec_of(src); return !rc.cond || flag(rc.cond); }      /* does the story still want it here? */
void ents_sleep(void) BANKED { u8 i; for (i = 0; i < MAXE; i++) { if (EN(i)->type && EN(i)->src != NONE) awake[EN(i)->src >> 3] &= ~bit8[EN(i)->src & 7]; EN(i)->type = 0; e_sx[i] = NONE; } boss_max = 0; n_foes = 0; }
void ent_doze(u8 src) BANKED { if (src != NONE) awake[src >> 3] &= ~bit8[src & 7]; }

/* ---------------------------------------------------------------- camera */
static u16 want_x, want_y; static i16 hold_y; u8 cam_up;      /* looks further up for as long as somebody keeps asking: the goal has to be on the screen */
static void cam_want(void) {
  i16 x = (i16)(p_x >> 4)-80, y = (i16)(p_y >> 4)-(side ? 76 : 70); i16 lo, hi;
  if (FLYING) x = fl_x; else if (side) { i16 q = y+76-(i16)camy; x += p_dir == 3 ? 20 : -20; if (p_gnd || p_st == PS_CLIMB || q < 34 || q > 108) hold_y = y+(p_gnd ? 0 : q < 34 ? 40 : q > 108 ? -30 : 0); y = hold_y; }
  else if (p_fire) { x += COS(p_aim << 2) >> 2; y += SIN(p_aim << 2) >> 2; }
  if (cam_up) { y -= 36; cam_up--; }
  lo = (i16)R.x << 4; hi = lo+(R.w ? (i16)R.w << 4 : 4096)-160; if (x < lo) x = lo; if (x > hi) x = hi; want_x = x;
  lo = (i16)R.y << 4; hi = lo+((i16)R.h << 4)-128; if (y < lo) y = lo; if (y > hi) y = hi; want_y = y;
}
static u8 px_s, px_t;
/* the picture behind a side stage goes half as fast as the ground */
static void sky_ask(void) {      /* open sky under the ground: half as fast as Wren both ways, and it drifts */
  u8 x = ((u8)(camx >> 1)+(u8)(ticks >> 4)) & 31, y = (u8)(camy >> 1) & 31, i; u16 b;
  if (x == px_s && y == px_t) return; px_s = x; px_t = y; px_want = px_go = 0; px_bank = T.sky+((y & 4) >> 2);
  b = (u8)(((y & 3) << 3) | (x & 7)); b = 0x4000+(b << 9)-(b << 6)+((u16)(y >> 3) << 4); x >>= 3;
  for (i = 0; i < 4; i++) { px_src[i] = b+(u16)x*112; x = (x+1) & 3; } px_want = 1;
}
static void px_ask(void) { u8 s = (u8)((camx+fl_bg) >> 1) & 63, k; if (s == px_s) return; px_s = s; k = (8-(s >> 3)) & 7; px_want = px_go = 0; px_bank = T.sky; px_sh = 0x40 | ((s & 7) << 3) | (k >> 1); px_sl = k << 7; px_want = 1; }
static void cam_to(u16 x, u16 y) {
  u16 t; CAM_SET(x, y)
  if (side) px_ask(); else if (T.sky) sky_ask();
  t = x >> 3; if (t != c_tx) { strip_col(t > c_tx ? t+20 : t); c_tx = t; }
  t = y >> 3; if (t != c_ty) { strip_row(t > c_ty ? t+16 : t); c_ty = t; }
}
void cam_snap(void) BANKED { cam_want(); CAM_SET(want_x, want_y) c_tx = camx >> 3; c_ty = camy >> 3; redraw(); }
static u16 ease(u16 a, u16 b, u8 cap) { i16 d = (i16)(b-a), s; if (!d) return a; s = d >> 3; if (d > 0) { if (s < 1) s = 1; if (s > cap) s = cap; } else { if (s > -1) s = -1; if (s < -cap) s = -cap; } return a+s; }

/* ---------------------------------------------------------------- rooms */
static u8 room_find(u8 x, u8 y) { u8 i; room_t r; for (i = 0; i < M.nr; i++) { far_copy(M.bank, FAR(M.rooms, i, 8), &r, 8); if (x >= r.x && y >= r.y && x < r.x+r.w && y < r.y+r.h) { memcpy(&R, &r, 8); return i; } } return NONE; }
static void room_in(void) {
  u16 f; ents_sleep(); for (f = TEMPF >> 3; f < 256; f++) g.flags[f] = 0;
  room_state = RS_OPEN; room_t0 = 0; n_need = n_on = 0; lit = 0; if (M.dng != NONE) g.rooms[M.dng][room_no >> 3] |= bit8[room_no & 7];
  if (R.cond && (R.flag == NOFLAG || !flag(R.flag))) room_state = RS_LOCKED; else room_state = RS_DONE;
  ents_wake(1);
  dark = (R.fl & RF_DARK) || (M.dk & 1);
}
static void dark_set(void) { u8 v = dark && !lit ? 3 : 8; if (v != bg_lv) { bg_lv = v; pal_push(bg_lv, 8); } }
/* blocks, crates and bushes go back where they were when a room is left */
static void room_reset(void) {
  u8 i; u16 n; const u8 *s = (const u8 *)M.cells+(u16)R.y*M.w+R.x; u8 y = R.y; if (M.nr == 1) return;
  for (i = R.h; i; i--) { far_copy(M.bank, s, (u8 *)(((u16)row_hi[y] << 8) | (u8)(row_lo[y]+R.x)), R.w); s += M.w; y++; }
  for (n = 0; n < M.np; n++) { patch_get(n); if (pt.x >= R.x && pt.y >= R.y && pt.x < R.x+R.w && pt.y < R.y+R.h && !(pt.flag & 0x4000) && flag(pt.flag)) *(u8 *)(((u16)row_hi[pt.y] << 8) | (u8)(row_lo[pt.y]+pt.x)) = pt.m; }
}
static void room_pan(void) {
  u8 i, d = p_dir, n; u8 cx = HI(p_x), cy = HI(p_y); u8 old = room_no;
  room_t old_R; memcpy(&old_R, &R, 8); n = room_find(cx, cy); if (n == NONE || n == old) return;
  room_no = n; shots_clear(); ents_sleep(); room_state = RS_OPEN; if (!side) { if (p_y>>4 < camy) d = 1; else if ((p_y>>4) >= camy+128) d = 0; else if ((p_x>>4) < camx) d = 2; else d = 3; }
  cam_want(); i = 0;
  while (camx != want_x || camy != want_y) {
    u16 x = camx, y = camy; if (x < want_x) x = x+4 > want_x ? want_x : x+4; else if (x > want_x) x = x < want_x+4 ? want_x : x-4;
    if (y < want_y) y = y+4 > want_y ? want_y : y+4; else if (y > want_y) y = y < want_y+4 ? want_y : y-4;
    if (i < 14 && !side) { if (d == 0) p_y += 16; else if (d == 1) p_y -= 16; else if (d == 2) p_x -= 16; else p_x += 16; if ((++i & 7) == 0) p_walk ^= 1; }
    cam_to(x, y); pl_draw(); frame_end();
  }
  if (i < 14 && !side) for (; i < 14; i++) { if (d == 0) p_y += 16; else if (d == 1) p_y -= 16; else if (d == 2) p_x -= 16; else p_x += 16; pl_draw(); frame_end(); }
  { room_t now; memcpy(&now, &R, 8); memcpy(&R, &old_R, 8); room_reset(); memcpy(&R, &now, 8); }
  safe_x = p_x; safe_y = p_y; room_in(); dark_set(); hud_dirty = 1;
}
/* called when something may have finished the room */
void room_kick(void) BANKED {
  u8 ok = 0;
  if (room_state != RS_LOCKED) return;
  if (room_t0 < 40) { u8 x = HI(p_x), y = HI(p_y); if (room_t0 < 23 && (R.fl & RF_LOCK) && (x == R.x || y <= R.y+1 || x == R.x+R.w-1 || y == R.y+R.h-1)) return; room_t0++; if (room_t0 == 24 && (R.fl & RF_LOCK)) room_doors(1); return; }
  if (R.cond == RC_KILL) ok = n_foes == 0; else if (R.cond == RC_ALLON) ok = n_need && n_on >= n_need; else if (R.cond == RC_FLAG) ok = flag(R.flag);
  if (!ok) return;
  room_state = RS_DONE; if (R.fl & RF_LOCK) room_doors(0); flag_set(R.flag); sfx(SFX_SOLVED); ents_wake(1);
}

/* ---------------------------------------------------------------- entering a map */
void map_enter(u8 id, u8 x, u8 y, u8 dir) BANKED {
  u8 i, w, m, old_r = M.region, old_mode = M.mode, first = mapid == NONE; const u8 *s; u8 *d; u16 st, n;
  go_map = NONE; if (mapid != NONE) { fade_out(); } wy_n = 144; wait_vbl(); ents_sleep(); shots_clear(); no_clear(0); if (first) memset(slot_now, NONE, 16);
  mapid = id; far_copy(BANK_TAB, &maps[id], &M, sizeof(M)); side = M.mode == M_SIDE; memset(awake, 0, 32); memset(gone, 0, 32); scan_i = 0; tr_seed = rnd();
  st = side ? 256 : 64; d = MAPMEM; s = (const u8 *)M.cells; w = M.w; n = w ? w : 256;
  for (i = 0; i < 64; i++) { row_lo[i] = side ? 0 : (u8)(i << 6); row_hi[i] = 0xD0+(side ? (i & 15) : (i >> 2)); }
  for (i = 0; i < M.h; i++) { far_copy(M.bank, s, d, n); s += n; d += st; }
  if (M.tset != tset_now) {
    tset_now = M.tset; far_copy(BANK_TAB, &tsets[tset_now], &T, sizeof(T)); far_copy(T.bank, (const u8 *)T.kinds, mkind, 256);
    gdma(T.bank, (const u8 *)T.tiles, 0x9000, 1, T.nt > 8 ? 128 : (u16)T.nt << 4); if (T.nt > 8) gdma(T.bank, (const u8 *)T.tiles+2048, 0x8800, 1, (u16)(T.nt-8) << 4);
    far_copy(T.bank, (const u8 *)T.pals, bgp, 48); mt_from(T.bank, (const u8 *)T.mt);
  }
  for (i = 0; i < 16; i++) slot_load(i);
  gdma(R_TOY_BANK, R_TOY+(side ? 192 : 0), 0x8E40, 1, 12); pet_now = 0; if (hat_now != NONE) { gdma(R_OBJ2_BANK, R_OBJ2, 0x8B00, 0, R_OBJ2_N); hat_now = NONE; }
  for (n = 0; n < M.np; n++) { patch_get(n); if (!(pt.flag & 0x4000) && flag(pt.flag)) *(u8 *)(((u16)row_hi[pt.y] << 8) | (u8)(row_lo[pt.y]+pt.x)) = pt.m; }
  p_x = ((u16)x << 8)+128; p_y = ((u16)y << 8)+(side ? 255 : 192); p_dir = dir; pl_reset(); sd_reset(); if (FLYING) fly_reset(); safe_x = p_x; safe_y = p_y;
  if (M.nr) { room_no = room_find(x, y); if (room_no == NONE) room_no = 0; } else { room_no = NONE; R.x = R.y = 0; R.w = M.w; R.h = M.h; R.cond = R.fl = 0; R.flag = NOFLAG; }
  g.region = M.region; if (M.mode != M_SIDE && !NIGHT) { g.map = id; g.x = x; g.y = y; }
  in_x = x; anim_f = 0; toys_in(); if (!side) anim_dma(T.bank, (const u8 *)T.anim, 0x9780, 8);
  px_want = 0; if (side) { px_s = 255; cam_want(); CAM_SET(want_x, want_y) px_ask(); px_want = 0; gdma(px_bank, (const u8 *)(((u16)px_sh << 8) | px_sl), 0x8800, 1, 64); } else if (T.sky) { px_s = 255; cam_want(); CAM_SET(want_x, want_y) sky_ask(); px_want = 0; for (i = 0; i < 4; i++) gdma(px_bank, (const u8 *)px_src[i], 0x9680+((u16)i << 6), 1, 4); }
  px_4 = !side;
  M.lvl += g.ngp*6; night_in(); air_in(); cam_snap(); room_in(); bg_lv = dark ? 3 : 8; hud_init(); wy_n = 128;
  music(M.mus); pl_draw(); frame_end(); fade_in();
  if (first || old_r != M.region || M.mode >= M_DUNGEON || (M.mode != old_mode && M.mode != M_FIELD)) name_card();
  if (M.script) { m = 0; script_run(M.script); }
}
void go_now(void) BANKED { if (go_map != NONE) map_enter(go_map, go_x, go_y, go_d); }

/* the colours of the land as they are in full daylight */
void pal_day(u16 *p) BANKED { far_copy(T.bank, (const u8 *)T.pals, p, 48); }
/* ---------------------------------------------------------------- every frame */
static void exits(u8 cx, u8 cy) {
  u8 i; for (i = 0; i < M.nx; i++) { far_copy(M.bank, FAR(M.exits, i, 8), &ex, 8); if (cx >= ex.x && cy >= ex.y && cx < ex.x+ex.w && cy < ex.y+ex.h) { sfx(SFX_STEP); go(ex.map, ex.tx, ex.ty, ex.dir & 3); if (side && M.cond && (u8)(cx > in_x ? cx-in_x : in_x-cx) > 20) { if (M.cond > 27) flag_on(FL_CHALK1+M.cond-28); else g.cleared[M.cond >> 4] |= (u16)1 << (M.cond & 15); } return; } }
}
void map_tick(void) BANKED {
  u8 k, cx = HI(p_x), cy = HI(p_y);
  if (M.nr && (cx < R.x || cy < R.y || cx >= R.x+R.w || cy >= R.y+R.h) && p_st != PS_DEAD) room_pan();
  cam_want(); cam_to(ease(camx, want_x, 6), ease(camy, want_y, 6));
  if (!(tick & 7) && !col_on && !row_on) { anim_f = (anim_f+1) & 3; if (side) anim_dma(T.bank, (const u8 *)T.anim+((u16)(psw_t ? anim_f+4 : anim_f) << 8), 0x9700, 16); else anim_dma(T.bank, (const u8 *)T.anim+((u16)anim_f << 7), 0x9780, 8); }
  if (M.mode == M_FIELD) { if (!(tick & 31)) { g.lastx = cx; g.lasty = cy; k = (cy & 0x38) | (cx >> 3); g.seen[M.region][k >> 3] |= bit8[k & 7]; } }
  if (tick & 1) { if (!M.nr) ents_wake(0); } else dark_set();
  /* a dash or a knock must not carry Wren over the way out and off the map */
  if ((p_st == PS_WALK && p_z <= 0) || p_st == PS_DASH || p_st == PS_HURT) { k = kind_at(p_x, side ? p_y-64 : p_y); if (p_st != PS_WALK && k != K_WARP) k = 0; if (!boss_max && !hush && (k == K_WARP || (k == K_STAIR && (!side || (joyp & J_UP))))) exits(cx, side ? HI(p_y-64) : cy); }
  room_kick();
}

/* the talking window hides the bottom of the screen: move the picture up when Wren stands there */
void cam_nudge(i8 d) BANKED { cam_to(camx, camy+d); }
void tiles_forget(void) BANKED { tset_now = NONE; }
