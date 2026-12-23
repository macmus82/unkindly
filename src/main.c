/* UNKINDLY: start-up, everything that must stay in bank 0, and the main loop. */
#include "game.h"
#include <gb/isr.h>
__at(0xC200) u8 row_lo[64]; __at(0xC240) u8 row_hi[64]; __at(0xC280) u16 pbuf[64]; __at(0xC300) u8 mkind[256]; __at(0xC400) ent_t en[MAXE]; __at(0xC5E0) ent_t E;
save_t g; u8 slot; u8 joy, joyp, tick, rnd_a = 77, quit; static u8 rnd_b = 31, rnd_c = 5; u16 ticks; volatile u8 vbl_n, scx_n, scy_n, wy_n = 144; u16 bgp[32], obp[32]; u8 bg_lv = 8, txt_pal = 7;
map_t M; room_t R; u8 cur_e, n_foes; __at(0xC0A0) u8 e_sx[MAXE]; __at(0xC0AE) u8 e_sy[MAXE];
static u8 cb[40], rb[44]; volatile u8 col_on, row_on; static volatile u8 commit, v_pal; static u16 col_a, row_a; static u8 q_n; static __at(0xC1A0) u8 qb[24*4];      /* the ends of the two sprite pages are free: 96 bytes each */
typedef struct { volatile u8 n; u8 bank, sh, sl, dh, dl, vbk; } gd_t; static gd_t gj[2];
volatile u8 px_want; u8 px_bank, px_sh, px_sl, px_go, px_n, px_4; __at(0xC0F8) u16 px_src[4];      /* the picture behind a side stage: 64 tiles in one go, when there is time left */
u8 *oam_p; u8 oam_n; static u8 oam_pg = 0xC0;
const u8 bit8[8] = { 1, 2, 4, 8, 16, 32, 64, 128 };
const i8 sn32[40] = { 0, 12, 24, 36, 45, 53, 59, 63, 64, 63, 59, 53, 45, 36, 24, 12, 0, -12, -24, -36, -45, -53, -59, -63, -64, -63, -59, -53, -45, -36, -24, -12, 0, 12, 24, 36, 45, 53, 59, 63 };
const u8 kfl[N_KINDS] = {
  /* FLOOR */ 0, /* WALL */ F_SOLID | F_SHOT | F_SIDE, /* LOW */ F_LOW | F_SIDE, /* PIT */ F_HOLE, /* WATER */ F_HOLE, /* HAZ */ 0, /* GRASS */ F_BREAK | F_LOW, /* LEDGE */ F_LOW, /* POST */ F_LOW,
  /* CRACK */ F_SOLID | F_SHOT | F_SIDE | F_BREAK, /* WEB */ F_SOLID | F_SHOT | F_SIDE | F_BREAK, /* GLASS */ F_SOLID | F_SHOT | F_SIDE, /* ICE */ F_SIDE, /* CONVL..D */ F_SIDE, F_SIDE, 0, 0,
  /* WARP */ 0, /* LOCK */ F_SOLID | F_SHOT | F_SIDE, /* BIGLOCK */ F_SOLID | F_SHOT | F_SIDE, /* SHUT */ F_SOLID | F_SHOT | F_SIDE, /* PLATE */ 0, /* FROZEN */ F_SIDE, /* CRATE */ F_LOW | F_SIDE | F_BREAK,
  /* LADDER */ 0, /* THRU */ 0, /* SPIKE */ 0, /* BRICK */ F_SOLID | F_SHOT | F_SIDE | F_BREAK, /* QBLOCK */ F_SOLID | F_SHOT | F_SIDE, /* SPRING */ F_SIDE, /* STAIR */ 0, /* SCAN */ F_SOLID | F_SHOT | F_SIDE, /* BLOCK */ F_SOLID | F_SHOT | F_SIDE, /* COIN */ 0 };

/* ---------------------------------------------------------------- vblank */
/* 20 cells down a column of the background map: source in DE, address in BC */
static void put_col(const u8 *s, u16 a) NONBANKED __naked {
  s; a;
  __asm
    ld h, b
    ld l, c
    ld bc, #32
    .rept 20
    ld a, (de)
    inc de
    ld (hl), a
    add hl, bc
    res 2, h
    .endm
    ret
  __endasm;
}
static void put_row(const u8 *s, u16 a) NONBANKED __naked {
  s; a;
  __asm
    ld h, b
    ld l, c
    ld a, c
    and #0xE0
    ld b, a
    .rept 22
    ld a, (de)
    inc de
    ld (hl), a
    ld a, l
    inc a
    and #0x1F
    or b
    ld l, a
    .endm
    ret
  __endasm;
}
static void put_q(void) NONBANKED __naked {
  __asm
    ld a, (_q_n)
    or a
    ret z
    ld b, a
    ld hl, #_qb
1$: ld a, (hl+)
    ld e, a
    ld a, (hl+)
    ld d, a
    ld a, (hl+)
    ld (de), a
    ld a, #1
    ldh (0x4F), a
    ld a, (hl+)
    ld (de), a
    xor a
    ldh (0x4F), a
    dec b
    jr nz, 1$
    ld (_q_n), a
    ret
  __endasm;
}
static void pal_copy(void) NONBANKED __naked {
  __asm
    ld hl, #_pbuf
    ld a, #0x80
    ldh (0x68), a
    ld c, #0x69
    call 2$
    ld a, #0x80
    ldh (0x6A), a
    ld c, #0x6B
2$: ld b, #32
1$: ld a, (hl+)
    ldh (c), a
    ld a, (hl+)
    ldh (c), a
    dec b
    jr nz, 1$
    ret
  __endasm;
}
/* sprites stop where the window starts, so nothing walks over the status bar or the words. Not when a cursor has to be drawn there (ui_on) */
static u8 ui_spr; static volatile u8 ui_on;
static void bar_isr(void) NONBANKED __naked {
  __asm
    push af
    ldh a, (0x40)
    res 1, a
    ldh (0x40), a
    pop af
    reti
  __endasm;
}
ISR_VECTOR(0x48, bar_isr)
#define FOUR(i, h, l) HDMA1_REG = HI(px_src[i]); HDMA2_REG = (u8)px_src[i]; HDMA3_REG = h; HDMA4_REG = l; HDMA5_REG = 3;
volatile u8 pj_n; u16 pj[4];
static void vbl(void) NONBANKED {
  u8 vb = VBK_REG; gd_t *j;
  LCDC_REG |= LCDCF_OBJON; vbl_n++; VBK_REG = 0;
  if (commit) { commit = 0; SCX_REG = scx_n; SCY_REG = scy_n; px_go = px_want;
    if (col_on) { put_col(cb, col_a); VBK_REG = 1; put_col(cb+20, col_a); VBK_REG = 0; col_on = 0; }
    if (row_on) { put_row(rb, row_a); VBK_REG = 1; put_row(rb+22, row_a); VBK_REG = 0; row_on = 0; }
  }
  WY_REG = wy_n; LYC_REG = ui_on || wy_n > 143 ? 200 : wy_n;
  for (j = gj; j != gj+2; j++) if (j->n) { rROMB0 = j->bank; VBK_REG = j->vbk; HDMA1_REG = j->sh; HDMA2_REG = j->sl; HDMA3_REG = j->dh; HDMA4_REG = j->dl; HDMA5_REG = j->n-1; j->n = 0; VBK_REG = 0; }
  rROMB0 = _current_bank;
  put_q();
  if (v_pal) { pal_copy(); v_pal = 0; }
  else if (pj_n) { const u8 *p = (const u8 *)pj; u8 i; OCPS_REG = 0x80 | (u8)((u8)(pj_n-1) << 3); for (i = 8; i; i--) OCPD_REG = *p++; pj_n = 0; }
  if (px_go && px_4) { if ((u8)(LY_REG-144) < 8) { rROMB0 = px_bank; VBK_REG = 1; FOUR(0, 0x96, 0x80) FOUR(1, 0x96, 0xC0) FOUR(2, 0x97, 0x00) FOUR(3, 0x97, 0x40) px_go = px_want = 0; rROMB0 = _current_bank; } }
  else if (px_go && (u8)(LY_REG-144) < 5) { rROMB0 = px_bank; VBK_REG = 1; HDMA1_REG = px_sh; HDMA2_REG = px_sl; HDMA3_REG = 0x88; HDMA4_REG = 0; HDMA5_REG = 63; px_go = px_want = 0; px_n++; rROMB0 = _current_bank; }
  VBK_REG = vb;
  snd_isr();
}
void wait_vbl(void) NONBANKED { vsync(); }
u8 rnd(void) NONBANKED { rnd_c++; rnd_a ^= rnd_b ^ rnd_c; rnd_b += rnd_a; rnd_c += (rnd_b >> 1) ^ rnd_a; return rnd_c; }
void far_copy(u8 bank, const void *src, void *dst, u16 n) NONBANKED { u8 o = _current_bank; SWITCH_ROM(bank); memcpy(dst, src, n); SWITCH_ROM(o); }
u8 far_b(u8 bank, const u8 *src) NONBANKED { u8 o = _current_bank, v; SWITCH_ROM(bank); v = *src; SWITCH_ROM(o); return v; }
/* one 8x8 of the background or the window, written in the next vblank */
void vq(u16 addr, u8 tile, u8 attr) NONBANKED {
  u8 n, *p;
  while (q_n >= 24) vsync();
  n = q_n; p = qb+(n << 2); *p++ = (u8)addr; *p++ = HI(addr); *p++ = tile; *p = attr; q_n = n+1;
}
void vq_flush(void) NONBANKED { while (q_n) vsync(); }
static void job(gd_t *j, u8 bank, const u8 *src, u16 dst, u8 vbk, u8 n) NONBANKED { while (j->n) vsync(); j->bank = bank; j->sh = HI((u16)src); j->sl = (u8)(u16)src; j->dh = HI(dst); j->dl = (u8)dst; j->vbk = vbk; j->n = n; }
/* source must be 16-byte aligned. Waits until everything is in place */
void gdma(u8 bank, const u8 *src, u16 dst, u8 vbk, u16 blocks) NONBANKED { u8 n; while (blocks) { n = blocks > 48 ? 48 : (u8)blocks; job(&gj[1], bank, src, dst, vbk, n); src += (u16)n << 4; dst += (u16)n << 4; blocks -= n; } while (gj[1].n) vsync(); }
u8 anim_dma(u8 bank, const u8 *src, u16 dst, u8 blocks) NONBANKED { if (gj[1].n) return 0; job(&gj[1], bank, src, dst, 1, blocks); return 1; }
u8 hero_dma(u8 bank, const u8 *src, u16 dst, u8 blocks) NONBANKED { if (gj[0].n) return 0; job(&gj[0], bank, src, dst, 0, blocks); return 1; }

/* ---------------------------------------------------------------- sprites */
static void oam_start(void) NONBANKED { oam_pg ^= 1; oam_p = (u8 *)((u16)oam_pg << 8); oam_n = 0; }
void spr(u8 x, u8 y, u8 t, u8 a) NONBANKED { u8 *o = oam_p; ui_spr++; if (oam_n >= 40) return; *o++ = y+16; *o++ = x+8; *o++ = t; *o++ = a; oam_p = o; oam_n++; }
void spr16(u8 x, u8 y, u8 t, u8 a) NONBANKED { if (a & 0x20) { spr(x, y, t+2, a); spr(x+8, y, t, a); } else { spr(x, y, t, a); spr(x+8, y, t+2, a); } }
/* 8x16 at any position, dropped when it is off the screen */
void spr_w(i16 x, i16 y, u8 t, u8 a) NONBANKED {
  u8 *o; x += 7; y += 15; if (HI(x) | HI(y)) return; if ((u8)x >= 167 || (u8)y >= 159 || oam_n >= 40) return;
  o = oam_p; *o++ = (u8)y+1; *o++ = (u8)x+1; *o++ = t; *o++ = a; oam_p = o; oam_n++;
}
/* one, and two side by side, already in the hardware's own coordinates. A sprite page starts at 0 and never runs over, so only the low byte moves */
void put1(u8 x, u8 y, u8 t, u8 a) NONBANKED __naked {
  x; y; t; a;
  __asm
    ld d, a
    pop hl
    pop bc
    push hl
    ld a, (_oam_n)
    cp a, #40
    ret nc
    inc a
    ld (_oam_n), a
    ld hl, #_oam_p
    ld a, (hl+)
    ld h, (hl)
    ld l, a
    ld a, e
    ld (hl+), a
    ld a, d
    ld (hl+), a
    ld a, c
    ld (hl+), a
    ld a, b
    ld (hl+), a
    ld a, l
    ld (_oam_p), a
    ret
  __endasm;
}
void put2(u8 x, u8 y, u8 t, u8 a) NONBANKED __naked {
  x; y; t; a;
  __asm
    ld d, a
    pop hl
    pop bc
    push hl
    ld a, (_oam_n)
    cp a, #39
    ret nc
    add a, #2
    ld (_oam_n), a
    ld hl, #_oam_p
    ld a, (hl+)
    ld h, (hl)
    ld l, a
    ld a, e
    ld (hl+), a
    ld a, d
    ld (hl+), a
    ld a, c
    bit 5, b
    jr z, 1$
    add a, #2
1$: ld (hl+), a
    ld a, b
    ld (hl+), a
    ld a, e
    ld (hl+), a
    ld a, d
    add a, #8
    ld (hl+), a
    ld a, c
    bit 5, b
    jr nz, 2$
    add a, #2
2$: ld (hl+), a
    ld a, b
    ld (hl+), a
    ld a, l
    ld (_oam_p), a
    ret
  __endasm;
}
/* ---- shots: ages number A, moves it and finds it on the screen. 0 = it left. q_sx and q_sy are 8 more than the place, so they never go below nought */
u8 q_t, q_sx, q_sy; i8 q_vx, q_vy; u16 q_x, q_y;
#define AXIS(P, V, QV, Q, CAM, S, LIM) \
  "ld hl, #_" V "\n add hl, bc\n ld a, (hl)\n ld (_" QV "), a\n ld e, a\n rla\n sbc a, a\n ld d, a\n" \
  "ld hl, #_" P "\n add hl, bc\n add hl, bc\n ld a, (hl)\n add a, e\n ld (hl+), a\n ld e, a\n ld a, (hl)\n adc a, d\n ld (hl), a\n ld d, a\n" \
  "ld hl, #_" Q "\n ld a, e\n ld (hl+), a\n ld (hl), d\n" \
  "ld hl, #_" CAM "\n sub a, (hl)\n inc hl\n ld e, a\n ld a, d\n sbc a, (hl)\n ld d, a\n ld a, e\n add a, #128\n ld e, a\n ld a, d\n adc a, #0\n cp a, #" LIM "\n jr nc, 00009$\n" \
  "swap a\n ld d, a\n ld a, e\n swap a\n and a, #15\n or a, d\n ld (_" S "), a\n"
#define STEP(T, X, Y, VX, VY) __asm__("ld c, a\n ld b, #0\n ld hl, #_" T "\n add hl, bc\n dec (hl)\n ld a, (hl)\n ld (_q_t), a\n" AXIS(X, VX, "q_vx", "q_x", "cam4x", "q_sx", "11") AXIS(Y, VY, "q_vy", "q_y", "cam4y", "q_sy", "9") "ld a, #1\n ret\n00009$:\n xor a, a\n ret\n");
u8 s_step(u8 i) NONBANKED __naked { i; STEP("s_t", "s_x", "s_y", "s_vx", "s_vy") }
u8 b_step(u8 i) NONBANKED __naked { i; STEP("b_t", "b_x", "b_y", "b_vx", "b_vy") }
/* the same for E, which does not move here: q_sx is 16 more than the place on the screen, q_sy 8 more */
static u8 e_seen(void) NONBANKED __naked {
  __asm
    ld hl, #(_E+2)
    ld a, (hl+)
    ld d, (hl)
    ld hl, #_cam4x
    sub a, (hl)
    inc hl
    ld e, a
    ld a, d
    sbc a, (hl)
    inc a
    cp a, #12
    jr nc, 9$
    swap a
    ld d, a
    ld a, e
    swap a
    and a, #15
    or a, d
    ld (_q_sx), a
    ld hl, #(_E+4)
    ld a, (hl+)
    ld d, (hl)
    ld hl, #_cam4y
    sub a, (hl)
    inc hl
    ld e, a
    ld a, d
    sbc a, (hl)
    ld d, a
    ld a, e
    add a, #128
    ld e, a
    ld a, d
    adc a, #0
    cp a, #11
    jr nc, 9$
    swap a
    ld d, a
    ld a, e
    swap a
    and a, #15
    or a, d
    ld (_q_sy), a
    ld a, #1
    ret
9$: xor a, a
    ret
  __endasm;
}
static u8 vbl_was, late, spare;
void frame_end(void) NONBANKED {
  u8 i = 40-oam_n; u8 *o = oam_p;      /* counted down by hand: SDCC turns "for (i = oam_n; i < 40; i++)" round and forgets that it may run no times at all */
  while (i) { *o++ = 0; *o++ = 0; o += 2; i--; }
  if (ui_spr && wy_n && wy_n < 144) {   /* a cursor in the box, always drawn first: then leave out whatever of the world reaches into it */
    o = (u8 *)(((u16)oam_pg << 8) | (u8)(ui_spr << 2)); for (i = oam_n; i > ui_spr; i--) { if (*o > wy_n+2) *o = 0; o += 4; }
  }
  if (commit) {                         /* the picture before this one is still waiting for its turn */
    if (LY_REG >= 90) spare = 0; else if (++spare > 90) { spare = 0; late = 2; }      /* a second and a half of quiet: get back in step */
    while (commit) vsync();
  }
  if (shake) { shake--; scx_n = (u8)camx+((shake & 2) ? 2 : 0)-1; scy_n = (u8)camy+((shake & 1) ? 1 : 0); } else { scx_n = (u8)camx; scy_n = (u8)camy; }
  __critical { _shadow_OAM_base = oam_pg; commit = 1; ui_on = ui_spr; } ui_spr = 0;
  /* in time: wait for the screen. Too late: go straight on, so that one busy picture borrows from the next instead of halving the speed */
  if (late == 2) late = 0; else if (vbl_n != vbl_was) late = 1;
  if (!late) vsync();
  vbl_was = vbl_n; oam_start(); tick++; ticks++;
}
void input(void) NONBANKED { u8 o = joy; joy = joypad(); joyp = joy & ~o; rnd_a += joy; }

/* ---------------------------------------------------------------- palettes */
static const u8 mul[9][32] = {
#define R1(k) {0*k/8,1*k/8,2*k/8,3*k/8,4*k/8,5*k/8,6*k/8,7*k/8,8*k/8,9*k/8,10*k/8,11*k/8,12*k/8,13*k/8,14*k/8,15*k/8,16*k/8,17*k/8,18*k/8,19*k/8,20*k/8,21*k/8,22*k/8,23*k/8,24*k/8,25*k/8,26*k/8,27*k/8,28*k/8,29*k/8,30*k/8,31*k/8}
R1(0), R1(1), R1(2), R1(3), R1(4), R1(5), R1(6), R1(7), R1(8) };
static u16 dim(u16 c, const u8 *m) NONBANKED { return m[c & 31] | ((u16)m[(u8)(c >> 5) & 31] << 5) | ((u16)m[(u8)(c >> 10) & 31] << 10); }
static u8 txt_lv = 8;
void pal_push(u8 bg, u8 ob) NONBANKED {
  u8 i; while (v_pal) vsync();
  for (i = 0; i < 24; i++) pbuf[i] = bg == 8 ? bgp[i] : dim(bgp[i], mul[bg]);
  for (; i < 32; i++) pbuf[i] = dim(bgp[i], mul[txt_lv]);
  for (i = 0; i < 32; i++) pbuf[32+i] = ob == 8 ? obp[i] : dim(obp[i], mul[ob]);
  v_pal = 1; vsync();
}
void fade_out(void) NONBANKED { i8 i; for (i = txt_lv > 6 ? 6 : txt_lv; i >= 0; i -= 2) { txt_lv = i; pal_push((u8)i < bg_lv ? i : bg_lv, i); } }
void fade_in(void) NONBANKED { u8 i; for (i = 2; i <= 8; i += 2) { txt_lv = i; pal_push((u8)i < bg_lv ? i : bg_lv, i); } }

/* ---------------------------------------------------------------- the map in work RAM */
u8 cell_at(u8 x, u8 y) NONBANKED { return *(u8 *)(((u16)row_hi[y & 63] << 8) | (u8)(row_lo[y & 63]+x)); }
/* kind of the cell under a position. DE = x, BC = y */
u8 kind_at(u16 x, u16 y) NONBANKED __naked {
  x; y;
  __asm
    ld a, b
    cp #64
    jr nc, 1$
    ld l, a
    ld h, #0xC2
    ld a, (hl)
    add a, d
    ld c, a
    set 6, l
    ld b, (hl)
    ld a, (bc)
    ld l, a
    ld h, #0xC3
    ld a, (hl)
    ret
1$: xor a
    ret
  __endasm;
}
static u8 mtb; static const u8 *mtp;
void mt_from(u8 bank, const u8 *p) NONBANKED { mtb = bank; mtp = p; }
/* one 8-pixel column / row of the picture, starting at an even row / column so a whole cell is always complete */
void strip_col(u16 tx) NONBANKED {
  u8 i, m, s = (u8)tx & 1, cy = HI(cam4y), o = _current_bank; const u8 *t = mtp+((u16)s << 8), *p; u8 *d = cb, cx = (u8)(tx >> 1);
  while (col_on) { commit = 1; vsync(); }      /* a strip is only sent with a picture: ask for one, or this waits for ever */
  SWITCH_ROM(mtb);
  for (i = 10; i; i--) { m = cell_at(cx, cy); cy++; p = t+m; *d = *p; d[1] = p[512]; p += 1024; d[20] = *p; d[21] = p[512]; d += 2; }
  SWITCH_ROM(o);
  col_a = 0x9800 | ((u16)(HI(cam4y) & 15) << 6) | ((u8)tx & 31); col_on = 1;
}
void strip_row(u16 ty) NONBANKED {
  u8 i, m, cx = HI(cam4x), o = _current_bank; const u8 *t = mtp+(((u16)ty & 1) << 9), *p; u8 *d = rb, *c, cy = (u8)(ty >> 1);
  while (row_on) { commit = 1; vsync(); }
  c = (u8 *)(((u16)row_hi[cy & 63] << 8) | row_lo[cy & 63]);
  SWITCH_ROM(mtb);
  for (i = 11; i; i--) { m = c[cx]; cx++; p = t+m; *d = *p; d[1] = p[256]; p += 1024; d[22] = *p; d[23] = p[256]; d += 2; }
  SWITCH_ROM(o);
  row_a = 0x9800 | ((u16)((u8)ty & 31) << 5) | ((HI(cam4x) & 15) << 1); row_on = 1;
}
void redraw(void) NONBANKED { u8 i; u16 ty = (camy >> 4) << 1; col_on = row_on = 0; for (i = 0; i < 20; i++) { strip_row(ty+i); scx_n = (u8)camx; scy_n = (u8)camy; commit = 1; vsync(); } }
static void cell_put(u8 x, u8 y, u8 m) NONBANKED {
  u16 a = 0x9800 | ((u16)(y & 15) << 6) | ((x & 15) << 1); u8 o = _current_bank, t[8], i; const u8 *p = mtp+m;
  SWITCH_ROM(mtb); for (i = 0; i < 8; i++) { t[i] = *p; p += 256; } SWITCH_ROM(o);
  vq(a, t[0], t[4]); vq(a+1, t[1], t[5]); vq(a+32, t[2], t[6]); vq(a+33, t[3], t[7]);
}
void set_cell(u8 x, u8 y, u8 m) NONBANKED {
  u8 cx = HI(cam4x), cy = HI(cam4y);
  if (side && m < 16) m = ((y & 3) << 2) | (x & 3);      /* the picture behind goes on through the hole */
  *(u8 *)(((u16)row_hi[y & 63] << 8) | (u8)(row_lo[y & 63]+x)) = m;
  if ((u8)(x-cx) < 11 && (u8)(y-cy) < 10) cell_put(x, y, m);
}

/* ---------------------------------------------------------------- flags and saving */
u8 flag(u16 f) NONBANKED { u8 n; if (f & 0x8000) { f &= 0x7FF; return !(g.flags[(u8)(f >> 3)] & bit8[(u8)f & 7]); } n = g.flags[(u8)(f >> 3)] & bit8[(u8)f & 7]; return n ? 1 : 0; }
void flag_on(u16 f) NONBANKED { g.flags[(u8)(f >> 3)] |= bit8[(u8)f & 7]; }
void flag_off(u16 f) NONBANKED { g.flags[(u8)(f >> 3)] &= ~bit8[(u8)f & 7]; }
static u8 sum(u16 i) NONBANKED { const u8 *p = (const u8 *)&g; u8 s = 0x5A; for (; i; i--) s = (u8)(s << 1 | s >> 7) ^ *p++; return s; }
#define SRAM(s) ((u8 *)0xA000+((u16)(s) << 10))
/* every slot is kept twice, so pulling the power while saving costs nothing */
void save_put(void) NONBANKED { g.magic = MAGIC; g.sum = sum(sizeof(g)-1); ENABLE_RAM; SWITCH_RAM(0); memcpy(SRAM(slot+4), &g, sizeof(g)); memcpy(SRAM(slot), &g, sizeof(g)); DISABLE_RAM; }
u8 save_get(u8 s) NONBANKED {
  u8 k; for (k = 0; k < 8; k += 4) { ENABLE_RAM; SWITCH_RAM(0); memcpy(&g, SRAM(s+k), sizeof(g)); DISABLE_RAM; if (g.magic == MAGIC && g.sum == sum(sizeof(g)-1)) return 1;
    if (g.magic == MAGIC1 && *(u8 *)&g.nos == sum((u16)((u8 *)&g.nos-(u8 *)&g))) { memset(&g.nos, 0, (u16)((u8 *)&g+sizeof(g)-(u8 *)&g.nos)); return 1; } }      /* a game begun in version 1 goes on */
  return 0;
}
void save_wipe(u8 s) NONBANKED { ENABLE_RAM; SWITCH_RAM(0); *SRAM(s) = 0; *SRAM(s+4) = 0; DISABLE_RAM; }

/* ---------------------------------------------------------------- entities */
#define EAT(n) (ent_t *)(0xC400+(n)*32)
ent_t *const en_p[MAXE] = { EAT(0), EAT(1), EAT(2), EAT(3), EAT(4), EAT(5), EAT(6), EAT(7), EAT(8), EAT(9), EAT(10), EAT(11), EAT(12), EAT(13) };
/* 32 bytes from HL to DE; both start at a multiple of 32 */
static void copy32(void) NONBANKED __naked {
  __asm
    .rept 31
    ld a, (hl+)
    ld (de), a
    inc e
    .endm
    ld a, (hl)
    ld (de), a
    ret
  __endasm;
}
void e_load(u8 i) NONBANKED __naked {
  i;
  __asm
    ld (_cur_e), a
    ld l, a
    swap a
    add a, a
    ld e, a
    ld a, l
    rra
    rra
    rra
    and #1
    add a, #0xC4
    ld h, a
    ld l, e
    ld de, #_E
    jp _copy32
  __endasm;
}
void e_store(u8 i) NONBANKED __naked {
  i;
  __asm
    ld e, a
    swap a
    add a, a
    ld l, a
    ld a, e
    rra
    rra
    rra
    and #1
    add a, #0xC4
    ld d, a
    ld e, l
    ld hl, #_E
    jp _copy32
  __endasm;
}
u8 angle(i8 dx, i8 dy) NONBANKED {
  u8 x = dx < 0 ? -dx : dx, y = dy < 0 ? -dy : dy, r = 0; u16 t, b;
  if (x >= y) { t = (u16)y << 5; b = x; } else { t = (u16)x << 5; b = y; }
  if (t > b*3) { r = 1; if (t > b*10) { r = 2; if (t > b*17) { r = 3; if (t > b*26) r = 4; } } }
  if (x < y) r = 8-r;
  if (dx < 0) r = 16-r;
  if (dy < 0) r = (32-r) & 31;
  return r;
}
i16 dx, dy, pdx, pdy; u8 adx, ady, dist;
/* DE - the word at HL, in pixels: BC. Its size, 255 at most: A */
static void axis(void) NONBANKED __naked {
  __asm
    ld a, (hl+)
    ld c, a
    ld b, (hl)
    ld a, e
    sub a, c
    ld c, a
    ld a, d
    sbc a, b
    ld b, a
    ld a, c
    and #0xF0
    ld c, a
    ld a, b
    and #0x0F
    or c
    swap a
    ld c, a
    ld a, b
    swap a
    and #0x0F
    bit 3, a
    jr nz, 2$
    ld b, a
    or a
    ld a, c
    ret z
    ld a, #255
    ret
2$: or #0xF0
    ld b, a
    xor a
    sub a, c
    ld e, a
    ld a, #0
    sbc a, b
    ld a, e
    ret z
    ld a, #255
    ret
  __endasm;
}
void look_me(void) NONBANKED __naked {
  __asm
    ld hl, #_p_y
    ld a, (hl+)
    ld d, (hl)
    ld e, a
    ld hl, #(_E+4)
    call _axis
    ld (_ady), a
    ld hl, #_dy
    ld (hl), c
    inc hl
    ld (hl), b
    ld hl, #_pdy
    ld (hl), c
    inc hl
    ld (hl), b
    ld hl, #_p_x
    ld a, (hl+)
    ld d, (hl)
    ld e, a
    ld hl, #(_E+2)
    call _axis
    ld (_adx), a
    ld hl, #_dx
    ld (hl), c
    inc hl
    ld (hl), b
    ld hl, #_pdx
    ld (hl), c
    inc hl
    ld (hl), b
    ld b, a
    ld a, (_ady)
    cp b
    jr nc, 1$
    ld c, a
    ld a, b
    ld b, c
1$: srl b
    add a, b
    jr nc, 2$
    ld a, #255
2$: ld (_dist), a
    ret
  __endasm;
}
void e_draw(void) NONBANKED {
  static u8 a, f, z; u8 t, y; f = E.fl;
  if (E.type == 0 || !e_seen()) { e_sx[cur_e] = NONE; return; }
  t = q_sx; e_sx[cur_e] = t < 16 ? 0 : t-16; z = 8;
  if (HI(E.z) < 128 && (t = PX(E.z))) { if (t > 3 && (tick & 1) && !side) { z = t; put1(q_sx-12, q_sy-3, T_SHADOW, 6); t = z; } z = t+8; }
  y = q_sy; e_sy[cur_e] = y < z ? 0 : y-z;
  if (E.fr == NONE) return;
  y -= z; if (!side) y += 3; a = E.att;
  if (E.flash) { E.flash--; if (E.flash & 2) a |= 7; }
  if (f & EF_BOSS) return;
  if (E.stun && E.st != NONE && (tick & 2) && E.stun < 24) q_sx++;
  if ((f & EF_OBJ) && E.w == 4) put1(q_sx-12, y, E.tile+(u8)(E.fr << 1), a); else put2(q_sx-16, y, E.tile+(u8)(E.fr << 2), a);
}
static u8 blocked(u16 x, u16 y) NONBANKED { u8 k = kind_at(x, y), f = kfl[k]; if (E.fl & EF_FLY) return f & F_SOLID; if (side) return (f & F_SIDE); return (f & (F_SOLID | F_LOW | F_HOLE)) || k == K_HAZ || k == K_WARP || k == K_STAIR; }
void e_walk(void) NONBANKED {
  u16 n, w = (u16)E.w << 4; E.c &= 0xFC;
  if (E.vx) { n = E.x+E.vx; if (blocked(E.vx > 0 ? n+w : n-w, side ? E.y-32 : E.y)) E.c |= 1; else E.x = n; }
  if (E.vy && !side) { n = E.y+E.vy; if (blocked(E.x, E.vy > 0 ? n+48 : n-80)) E.c |= 2; else E.y = n; }
}

/* ---------------------------------------------------------------- effects */
static u8 f_k[MAXF], f_t[MAXF], f_i; static u16 f_x[MAXF], f_y[MAXF];
void fx(u8 k, u16 x, u16 y) NONBANKED { f_k[f_i] = k; f_x[f_i] = x; f_y[f_i] = y; f_t[f_i] = 0; if (++f_i == MAXF) f_i = 0; }
static const u8 fx_tile[8] = { 0, T_PUFF, T_BOOM, T_SPARK, T_SPLASH, T_STAR, T_RING, T_LEAF }, fx_att[8] = { 0, 4, 6, 6, 4, 6, 4, 3 }, fx_big[8] = { 0, 1, 1, 0, 1, 0, 1, 0 }, fx_len[8] = { 0, 3, 3, 2, 3, 2, 3, 2 };
static void fx_draw(void) NONBANKED {
  u8 i, k, t, l, x, y; u16 d;
  for (i = 0; i < MAXF; i++) { k = f_k[i]; if (!k) continue;
    l = fx_len[k]; t = f_t[i]++; t >>= 2; if (l != 3) t >>= 1; if (t >= l) { f_k[i] = 0; continue; }
    d = f_x[i]-cam4x+256; if (HI(d) >= 12) continue; x = PX(d); d = f_y[i]-cam4y+128; if (HI(d) >= 10) continue; y = PX(d);
    if (fx_big[k]) put2(x-16, y, fx_tile[k]+(t << 2), fx_att[k]);
    else put1(x-12, k == FX_STAR ? y-t : y, fx_tile[k]+(t << 1), fx_att[k]); }
}

/* ---------------------------------------------------------------- menu text */
#define WIN(x, y) (0x9C00 | ((u16)(y) << 5) | (x))
const u8 cmap[96] = { CMAP };
void txt(u8 x, u8 y, const char *s) NONBANKED { u16 a = WIN(x, y); while (*s) vq(a++, cmap[(u8)(*s++-32)], 0x80 | txt_pal); }
static char tb[42];
void txt_far(u8 x, u8 y, u8 bank, const char *s, u8 max) NONBANKED { far_copy(bank, s, tb, max+1); tb[max] = 0; txt(x, y, tb); }
void num(u8 x, u8 y, u16 v, u8 w) NONBANKED { u16 a = WIN(x+w, y); do { a--; vq(a, T_DIGIT+(u8)(v % 10), 0x80 | txt_pal); v /= 10; w--; } while (w && v); while (w--) vq(--a, T_BLANK, 0x80 | txt_pal); }
u8 toast_t; char toast_b[21];
void toast(const char *s) NONBANKED { u8 i; for (i = 0; i < 20; i++) toast_b[i] = *s ? *s++ : ' '; toast_b[20] = 0; toast_t = 130; hud_dirty = 2; }

/* ---------------------------------------------------------------- frames */
u8 e_rot; static u8 save_due, frozen;
void world_frame(void) NONBANKED {
  u8 i; p_inv &= 0xFB; if (!p_hide) pl_draw();      /* time stands still: not in the half of a blink where Wren cannot be seen */
  for (i = 0; i < MAXE; i++) if (EN(i)->type) { e_load(i); if (E.fl & EF_BOSS) { u8 s = hitstop; hitstop = 255; if (E.ai == A_SKY) sky_ai(); else if (E.ai < A_BOSS2) boss_ai(); else boss2_ai(); hitstop = s; } else { if (E.fl & EF_OBJ) obj_more(); e_draw(); } }
  fx_draw(); juice(); pop_draw(); air_tick(); frame_end();
}
void play_frame(void) NONBANKED {
  input();
  if (joyp & J_START && p_st != PS_DEAD && !alert_t) { frozen = 0; menu(); return; }
  if (hitstop) { hitstop--; frozen |= joyp; world_frame(); return; }
  joyp |= frozen; frozen = 0;      /* a button pressed while time stood still */
  if (!side) pl_update(); else if (FLYING) fly_update(); else { sd_plats(); sd_update(); }
  map_tick(); if (hush) hush--;
  if (go_map != NONE) { map_enter(go_map, go_x, go_y, go_d); save_due = 1; return; }
  toys_tick(); if (yo) yo_tick(); pl_draw(); fx_draw(); juice(); pop_draw(); pl_shots(); ents_update(); shots_update(); hud_update(); air_tick(); way_tick();
  frame_end();
  if (p_st == PS_WALK || p_st == PS_CLIMB) { if (lv_up && !boss_max && (p_gnd || !side) && p_z <= 0) levelup(); pending(); }
  if (NIGHT) night_step();
  /* the game saves by itself in every new place and once a minute, but never in the middle of a story or a fight with a Hand */
  if (save_due && p_st == PS_WALK && go_map == NONE && !boss_max && !alert_t && !quit) { save_due = 0; save_put(); }
  if (++e_rot == 60) { e_rot = 0; if (++g.sec == 60) { g.sec = 0; g.hours++; save_due = 1; } }   /* g.hours: minutes played, really */
}
void new_game(void) NONBANKED {
  u8 i; memset(&g, 0, sizeof(g)); g.map = START_MAP; g.x = START_X; g.y = START_Y; g.lv = 1; g.hpmax = g.hp = 24; g.heatmax = 24; g.cpmax = 3; g.tinmax = 3; g.tins = 1; g.guns = 1; g.tool = NONE; for (i = 0; i < 6; i++) g.gunlv[i] = 1; g.opt = 1;
}
static void play(void) NONBANKED {
  quit = 0; p_hide = 0; hitstop = frozen = 0; no_clear(1); hud_init(); pl_recalc(); map_enter(g.map, g.x, g.y, 0);
  while (!quit) {
    play_frame();
    if (p_st == PS_DEAD && p_t > 90) { if (NIGHT) { night_fall(); continue; } g.deaths++; gameover(); if (!quit) { g.hp = g.hpmax; pl_reset(); map_enter(g.map, g.x, g.y, 0); } }
  }
  fade_out(); music(0);
}
void main(void) {
  u8 i;
  if (_cpu != CGB_TYPE) { while (1) vsync(); }
  cpu_fast(); DISPLAY_OFF; SVBK_REG = 2;
  LCDC_REG = LCDCF_OFF | LCDCF_BGON | LCDCF_OBJON | LCDCF_OBJ16 | LCDCF_WIN9C00 | LCDCF_WINON | LCDCF_BG9800 | LCDCF_BG8800;
  memset((void *)0xC000, 0, 0x200); memset(MAPMEM, 0, 0x1000); WX_REG = 7; WY_REG = 144; go_map = NONE;
  for (i = 0; i < MAXE; i++) EN(i)->type = 0;
  oam_start();
  __critical { add_VBL(vbl); }
  snd_init(); LYC_REG = 200; STAT_REG = STATF_LYC; set_interrupts(VBL_IFLAG | LCD_IFLAG); enable_interrupts(); DISPLAY_ON; txt_lv = 0; pal_push(0, 0);
  gdma(R_OBJ3_BANK, R_OBJ3, 0x8F00, 1, 16);
  gdma(R_OBJ_BANK, R_OBJ, 0x8080, 0, R_OBJ_N); gdma(R_OBJ2_BANK, R_OBJ2, 0x8B00, 0, R_OBJ2_N); gdma(R_HUD_BANK, R_HUD, 0x9580, 0, 40); far_copy(R_OPAL_BANK, R_OPAL, obp, 64);
  for (;;) { if (title()) play(); wy_n = 144; }
}
