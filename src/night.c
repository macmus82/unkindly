/* THE NIGHT SHIFT. A lift under Underleaf goes down through the rooms of the Hands Wren has beaten. Every floor has three rounds and then the Hand itself, mended and
   bearing no grudge. After every round Wren takes one good thing along; none of it comes home. Being carried home costs nothing.   And: beginning the whole story again. */
#pragma bank 14
#include "game.h"
#include "night.h"
#define CAST 6      /* three light ones, three heavy ones */
#define BIG 8
__at(0xC0BC) u8 nk[N_NK]; u8 nw /* rounds behind Wren */, nq; static u8 st, t, fl, lap, left, kind, most, gap, calm, seen, fr[2]; static u16 k0, won; static u8 old;
static u8 mx[3], my[3], mt[3], mk[3];      /* where somebody is about to come in */
enum { N_CALL, N_COME, N_HAND, N_REST };
static const char *const kname[] = { "", "RUSH HOUR", "UPDATED", "A BIG ONE", "LIGHTS OUT" };
static const char *const hname[] = { "MOTHER BOUNTY", "LULL", "FOREMAN NINETY", "DOCTOR MERCY", "THE BAROMETER", "JOLLY", "THE CURATOR", "JUSTICE EVEN" };
static const u8 most_of[N_NK] = { 3, 2, 2, 2, 2, 1, 2, 3, 1, 2, 2, 1, 2, 2 };
static const char *const pname[N_NK+1] = { "HOT NAILS", "QUICK HANDS", "SECOND THOUGHTS", "SHORT FUSES", "BIG BOOTS", "LOUD NO", "THICK COAT", "PACKED SUPPER", "SHARP TONGUE", "COLD BARREL", "BORROWED FRIEND", "SPITE", "TREACLE", "ONE MORE GO", "A PROPER MEAL" };
static const char *const pdesc[N_NK+1][2] = {
  { "YOUR SHOTS HIT", "HARDER." }, { "YOUR GUNS FIRE", "FASTER." }, { "YOU ALSO FIRE THE", "OTHER WAY." }, { "MACHINES GO OFF", "LIKE FIREWORKS." }, { "STOMPS HIT TWICE", "AS HARD." }, { "A NO SENDS OUT A", "RING." }, { "EVERYTHING HURTS", "YOU ONE LESS." },
  { "YOU HEAL AFTER", "EVERY ROUND." }, { "NERVE COMES TWICE", "AS FAST." }, { "YOUR GUNS STAY", "COOLER." }, { "A TENDER WALKS", "WITH YOU." }, { "WHEN YOU ARE HURT,", "SO ARE THEY." }, { "THEIR SHOTS ARE", "SLOWER." }, { "WHEN YOU FALL, YOU", "GET UP. ONCE." }, { "HEALS EVERYTHING,", "RIGHT NOW." } };

static void h(u8 x, u8 y, u8 c, u8 p) { vq(0x9C00 | ((u16)y << 5) | x, c, 0x80 | p); }
static void row(u8 y) { u8 x; for (x = 0; x < 20; x++) h(x, y, T_BLANK, 7); }
static u8 floors(void) { u8 i, n = 0; for (i = 0; i < 8; i++) if (flag(n_dead[i])) n = i+1; else break; return n; }      /* the lift goes as far down as Wren has been */
u8 night_floors(void) BANKED { return floors(); }
static void ring(void) { u8 i = e_spawn(E_SHOCK, p_x, p_y, 2); if (i != NONE) EN(i)->t = 2; }

/* ---------------------------------------------------------------- the lift */
void night_go(u8 deep) BANKED {
  u8 i; memset(nk, 0, N_NK); fl = lap = nw = 0; won = 0; old = g.night; k0 = g.kills; g.hp = g.hpmax;
  if (deep) { for (i = 0; i < 8; i++) if (g.more[1] & bit8[i]) fl = i+1; if (fl >= floors()) fl = floors()-1; nw = fl << 2; }
  go(N_MAP0+fl, 10, 12, 1);
}
/* every time a map is entered */
void night_in(void) BANKED { st = N_CALL; t = 0; nq = 0; mt[0] = mt[1] = mt[2] = 0; fr[0] = fr[1] = NONE; if (NIGHT) M.lvl += lap*14+1; else { memset(nk, 0, N_NK); nw = 0; } }

/* ---------------------------------------------------------------- a round */
static void call(void) {
  static char m[] = "ROUND 00:           "; const char *s; u8 i, w = nw & 3, n = nw+1; calm = seen = 0;
  if (n > 99) n = 99; m[6] = '0'+n/10; m[7] = '0'+n % 10; dark = (R.fl & RF_DARK) != 0; kind = 0;
  if (w == 3) { toast(hname[fl]); sfx(SFX_DOOR); shots_clear(); ents_sleep(); far_copy(BANK_TAB, maps[n_hand[fl]].sheets, M.sheets, 16); M.sheets[N_TENDER] = SH_TENDER; slots_reload(); ents_wake(1); }
  else {
    if (w) { kind = 1+(rnd() & 3); if (kind == 4 && dark) kind = 1; }
    left = 5+(fl > 4 ? 8 : fl << 1)+(w << 1)+(lap << 2); most = 4+(w > 0)+(fl > 2)+(fl > 5); gap = 30;
    if (kind == 1) { left += left >> 1; most++; gap = 16; } else if (kind == 2) left = 2+(left >> 2)+(left >> 3); else if (kind == 3) left = 4+(left >> 2); else if (kind == 4) dark = 1;
    s = kname[kind]; for (i = 0; i < 10; i++) m[10+i] = *s ? *s++ : ' '; if (!kind) m[8] = ' '; else m[8] = ':'; toast(m); sfx(SFX_CHARGE);
  }
  for (i = 0; i < nk[NK_FRIEND]; i++) if (fr[i] == NONE || EN(fr[i])->type != E_TENDER || !(EN(fr[i])->fl & EF_ALLY)) {
    u8 k = e_spawn(E_TENDER, p_x+(i ? 180 : -180), p_y, 0); fr[i] = k; if (k == NONE) break; EN(k)->fl |= EF_ALLY; EN(k)->att = (EN(k)->att & 0xF8) | 4; EN(k)->cool = 250; fx(FX_STAR, EN(k)->x, p_y-160); }
  t = 0; st = w == 3 ? N_HAND : N_COME;
}
/* somewhere Wren is not */
static void mark(void) {
  u8 i, x, y, d, k; for (i = 0; i < 3; i++) if (!mt[i]) break; if (i == 3) return;
  for (k = 0; k < 6; k++) {
    x = R.x+2+(rnd() & 15); y = R.y+2+(rnd() & 15); if (x >= R.x+R.w-2 || y >= R.y+R.h-2 || mkind[cell_at(x, y)] != K_FLOOR) continue;
    d = HI(p_x); d = x > d ? x-d : d-x; if (d < 4) { d = HI(p_y); d = y > d ? y-d : d-y; if (d < 4) continue; }
    mx[i] = x; my[i] = y; mt[i] = 38; d = rnd() & 7; mk[i] = n_cast[fl][kind == 1 ? d % 3 : d < 3+(nw & 3) ? 3+d % 3 : d % 3]; if (kind == 3 && !seen) { seen = 1; mk[i] = n_cast[fl][3+d % 3] | 128; } left--; return; }
}
static void come(u8 i) {
  u8 k, ty = mk[i] & 127, tr = NONE; k = e_spawn(ty, ((u16)mx[i] << 8)+128, ((u16)my[i] << 8)+208, (mk[i] & 128) ? BIG : ty == E_SENTRY ? rnd() % 3 : 0); fx(FX_PUFF, ((u16)mx[i] << 8)+128, ((u16)my[i] << 8)+100); sfx(SFX_SPRING);
  if (k == NONE) { left++; return; } EN(k)->xp = (EN(k)->xp+1) >> 1;
  if (kind == 2 || (rnd() & 31) < fl+lap*12) tr = 1+(rnd() & 3); if (tr != NONE) tr_put(k, tr);
}
static const u8 prize[8][2] = { { I_CORE, 0 }, { I_CELL, 0 }, { I_CHIP, CH_BEHIND }, { I_CORE, 0 }, { I_CELL, 0 }, { I_CHIP, CH_SPLINT }, { I_CORE, 0 }, { I_CHIP, CH_OWL } };

/* ---------------------------------------------------------------- one good thing. 1 = Wren would rather go home */
static u8 choose(void) {
  u8 c[3], n = 0, i, k, y, s = 0, o = NONE;
  for (y = 0; n < 3 && y < 90; y++) { k = rnd() % N_NK; if (nk[k] >= most_of[k]) continue; for (i = 0; i < n; i++) if (c[i] == k) break; if (i == n) c[n++] = k; }
  while (n < 3) c[n++] = N_NK;
  for (y = 0; y < 8; y++) row(y); for (i = 0; i < 20; i++) h(i, 0, T_LINE, 7); vq_flush();
  txt_pal = 6; txt(1, 1, "ROUND"); num(7, 1, nw, 2); txt(10, 1, "DONE."); txt_pal = 7; for (i = 0; i < 3; i++) { txt(3, 2+i, pname[c[i]]); for (k = 0; c[i] < N_NK && k < nk[c[i]]; k++) h(18-k, 2+i, T_BAR+8, 6); } txt(3, 5, "GO HOME"); vq_flush();
  for (; wy_n > 80; wy_n -= 4) world_frame();
  for (y = 0; ; y++) {
    if (s != o) { o = s; row(6); row(7); txt_pal = 6; if (s < 3) { txt(1, 6, pdesc[c[s]][0]); txt(1, 7, pdesc[c[s]][1]); } else txt(1, 6, "IT IS NEARLY LIGHT."); }
    input(); if (joyp & J_DOWN) { s = (s+1) & 3; sfx(SFX_MOVE); } if (joyp & J_UP) { s = (s-1) & 3; sfx(SFX_MOVE); } spr(12, 92+(s << 3), T_CURS, 6); world_frame(); if ((joyp & J_A) && y > 24) break; if (y == 255) y = 100; }
  if (s < 3) { k = c[s]; if (k == N_NK) pl_heal(250); else nk[k]++; sfx(SFX_GET); }
  for (; wy_n < 128; wy_n += 4) world_frame(); hud_init(); joyp = 0; return s == 3;
}
/* ---------------------------------------------------------------- going home: 0 carried, 1 walked, 2 the lift goes no lower */
static const char *const ends[3][2] = { { "YOU WERE CARRIED", "HOME. IT HAPPENS." }, { "YOU WALKED HOME.", "THE SUN WAS UP." }, { "THE LIFT GOES NO", "LOWER. YET." } };
static void home(u8 how) {
  u8 best = nw > old; fade_out(); music(0); wy_n = 0; PAGE_CLEAR(); p_hide = 1; bg_lv = 8; shots_clear(); ents_sleep();
  txt_pal = 6; txt(2, 2, "THE NIGHT SHIFT"); txt_pal = 7; txt(2, 5, "ROUNDS"); num(14, 5, nw, 3); txt(2, 6, "MACHINES"); num(14, 6, g.kills-k0, 3); txt(2, 7, "BOLTS"); num(13, 7, won, 4); txt_pal = 6; txt(2, 9, best ? "YOUR BEST NIGHT!" : "BEST NIGHT"); if (!best) num(14, 9, g.night, 3);
  txt_pal = 7; txt(2, 12, ends[how][0]); txt(2, 13, ends[how][1]); vq_flush(); frame_end(); fade_in(); music(how ? MUS_TOWN : MUS_OVER); for (t = 0; t < 40; t++) frame_end();
  do { input(); frame_end(); } while (!(joyp & (J_A | J_START))); sfx(SFX_OK); fade_out(); p_hide = 0; g.hp = g.hpmax; map_enter(g.map, g.x, g.y, 0); save_put();
}
void night_fall(void) BANKED { home(0); }
/* once a frame, after everything else */
void night_step(void) BANKED {
  u8 i, n; if (p_st == PS_DEAD || quit) return;
  if (nq) { nq = 0; ring(); }
  for (i = 0; i < 2; i++) if (fr[i] != NONE && EN(fr[i])->type == E_TENDER && (EN(fr[i])->fl & EF_ALLY)) EN(fr[i])->cool = 250;      /* a friend for the whole floor, not just for a while */
  switch (st) {
    case N_CALL: if (++t > 50) call(); return;
    case N_COME:
      for (n = 0, i = 0; i < 3; i++) if (mt[i]) { n++; if (--mt[i]) { if (mt[i] & 4) spr_w((i16)(((u16)mx[i] << 4)+4-camx), (i16)(((u16)my[i] << 4)+2-camy), T_MARK, 2); } else come(i); }
      if (t) t--; else if (left && n_foes+n < most) { mark(); t = gap; }
      if (left || n || n_foes) calm = 0; else if (++calm > 24) break; return;
    case N_HAND:
      if (++t == 40) { i = e_spawn(E_B_BOUNTY+fl, ((u16)n_bx[fl] << 8)+128, ((u16)n_by[fl] << 8)+208, 0); t = 100; if (i == NONE) t = 30; return; }
      if (t > 200) t = 200; if (boss_max) seen = 1; if (!seen || boss_max || n_foes) calm = 0; else if (++calm > 60) break; return;
    case N_REST:      /* a moment to pick up what fell */
      if (++t < 100) return;
      if (choose()) { home(1); return; }
      if (nw & 3) { st = N_CALL; t = 0; return; }
      if (++fl == 8) { fl = 0; lap++; } else if (fl >= floors()) { home(2); return; }
      map_enter(N_MAP0+fl, 10, 12, 1); return;
  }
  /* the round is over */
  n = (nw & 3) == 3; nw++; i = 4+(nw < 60 ? nw >> 1 : 30)+(n ? 20 : 0); g.bolts += i; won += i; if (g.bolts > 9999) g.bolts = 9999; hud_dirty = 2; if (nk[NK_SUPPER]) pl_heal(nk[NK_SUPPER]*7); if (dark && !(R.fl & RF_DARK)) dark = 0; sfx(SFX_SOLVED); shots_clear(); hush = 0;
  if (nw > g.night) g.night = nw;
  if (n) { music(M.mus); if (!(g.more[1] & bit8[fl])) { g.more[1] |= bit8[fl]; item_get(prize[fl][0], prize[fl][1]); } }
  st = N_REST; t = 0;
}
/* ---------------------------------------------------------------- the same story again: Wren keeps guns, chips, strength and money. The machines have been thinking, too */
void ng_plus(void) BANKED {
  if (g.ngp < 3) g.ngp++; g.map = START_MAP; g.x = START_X; g.y = START_Y; g.hp = g.hpmax; g.tools = 0; g.tool = NONE; memset(g.keys, 0, sizeof(g.keys)); g.big = g.cells = g.sparks = g.voices = g.consents = 0; g.tins = g.tinmax;
  { u8 s = g.q[Q_SWAP]; memset(g.q, 0, sizeof(g.q)); if (s == 255) g.q[Q_SWAP] = s; } memset(g.seen, 0, sizeof(g.seen)); memset(g.rooms, 0, sizeof(g.rooms)); g.trams = 0; g.cleared[0] = g.cleared[1] = 0; g.sec = 0; g.hours = 0; g.region = g.lastx = g.lasty = 0; g.nos = 0; { u8 i; u16 h = 0; for (i = 0; i < 10; i++) if (flag(FL_HAT1+i)) h |= (u16)1 << i; memset(g.flags, 0, sizeof(g.flags)); for (i = 0; i < 10; i++) if (h & ((u16)1 << i)) flag_on(FL_HAT1+i); } save_put();
}
