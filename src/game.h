#ifndef GAME_H
#define GAME_H
#include <gb/gb.h>
#include <gb/cgb.h>
#include <gb/isr.h>
#include <gb/hardware.h>
#include <stdint.h>
#include <string.h>
typedef uint8_t u8; typedef int8_t i8; typedef uint16_t u16; typedef int16_t i16; typedef uint32_t u32;
#include "res.h"
#define HI(v) ((u8)((v) >> 8))
#define NONE 255
#define NOFLAG 0xFFFF
/* Positions are u16 in 1/16 pixel: the high byte is the 16-pixel cell. Work RAM: C000/C100 sprite pages, C200 row table + palette buffer,
   C300 kind of every metatile, C400 entities, C600 up data, stack below D000. D000-DFFF (bank 2) is the map, always selected. */
#define STACKTOP 0xD000
extern __at(0xC200) u8 row_lo[64]; extern __at(0xC240) u8 row_hi[64]; extern __at(0xC280) u16 pbuf[64]; extern __at(0xC300) u8 mkind[256];
#define MAPMEM ((u8 *)0xD000)

/* ---- what a cell is */
enum { K_FLOOR, K_WALL, K_LOW, K_PIT, K_WATER, K_HAZ, K_GRASS, K_LEDGE, K_POST, K_CRACK, K_WEB, K_GLASS, K_ICE, K_CONVL, K_CONVR, K_CONVU, K_CONVD,
       K_WARP, K_LOCK, K_BIGLOCK, K_SHUT, K_PLATE, K_FROZEN, K_CRATE, K_LADDER, K_THRU, K_SPIKE, K_BRICK, K_QBLOCK, K_SPRING, K_STAIR, K_SCAN, K_BLOCK, K_COIN, N_KINDS };
#define F_SOLID 1      /* stops walkers */
#define F_SHOT 2       /* stops shots */
#define F_LOW 4        /* can be jumped on */
#define F_HOLE 8       /* pit or water */
#define F_BREAK 16     /* breaks when hit by the right thing */
#define F_SIDE 32      /* solid in the side view */
extern const u8 kfl[N_KINDS];

/* ---- entities, 32 bytes each. The one being worked on is copied to E */
typedef struct {
  u8 type, st; u16 x, y; i16 z; i8 vx, vy, vz; u8 dir; u8 t, t2, hp, flash; u8 stun, fr, tile, att; u8 ai, fl, src, a; u8 b, c, dmg, w; u8 cool, xp, kn, pad;
} ent_t;
#define MAXE 14
extern __at(0xC400) ent_t en[MAXE]; extern __at(0xC5E0) ent_t E;
extern ent_t *const en_p[MAXE];               /* where each one lives: much quicker than letting SDCC multiply by 32 */
#define EN(i) en_p[i]
extern u8 cur_e;
#define EF_ARMOR 1     /* shots do a quarter until it is cracked by a stomp */
#define EF_FLY 2
#define EF_NOHIT 4     /* touching it does not hurt */
#define EF_OBJ 8       /* not a creature: shots pass, does not count for the room */
#define EF_BOSS 16
#define EF_ALLY 32
#define EF_NOSTOMP 64  /* spikes on top */
#define EF_SHIELD 128  /* shots from the front bounce */
extern __at(0xC0A0) u8 e_sx[MAXE]; extern __at(0xC0AE) u8 e_sy[MAXE];          /* where it was drawn; NONE = off screen */
extern u8 n_need, n_on;                       /* plates and lamps in the room, and how many are on */
extern u8 n_foes;                           /* living creatures in the room */

/* ---- input, time */
extern u8 joy, joyp, tick, rnd_a; extern u16 ticks;
extern volatile u8 vbl_n;
/* ---- camera and map */
extern u16 camx, camy, cam4x, cam4y;     /* cam4: the same in 1/16 pixel */
#define CAM_SET(x, y) { camx = (x); camy = (y); cam4x = camx << 4; cam4y = camy << 4; }
#define PX(d) ((u8)((u8)(HI(d) << 4) | (u8)((u8)(d) >> 4)))      /* 1/16 pixels below 4096 to pixels */
extern extern u8 mapid, side, dark, lit, shake, hitstop;
extern map_t M; extern room_t R; extern u8 room_no, room_state;
#define RS_OPEN 0
#define RS_LOCKED 1
#define RS_DONE 2
/* ---- player */
extern u16 p_x, p_y; extern i16 p_z, p_vz; extern i8 p_vx, p_vy; extern u8 p_dir, p_aim, p_st, p_t, p_inv, p_base, p_fr, p_walk, p_fire, p_cold, p_over, p_near, p_sx, p_sy, p_hold, p_gnd, p_hide; extern u8 p_heat, p_slow, god;
extern u16 safe_x, safe_y;
enum { PS_WALK, PS_HURT, PS_FALL, PS_HOOK, PS_DASH, PS_CLIMB, PS_DEAD, PS_AUTO };
/* ---- shots */
#define MAXB 8
#define MAXS 14
extern u8 b_t[MAXB], b_dmg[MAXB], b_k[MAXB], b_hit[MAXB]; extern u16 b_x[MAXB], b_y[MAXB]; extern i8 b_vx[MAXB], b_vy[MAXB];
extern u8 s_t[MAXS], s_k[MAXS]; extern u16 s_x[MAXS], s_y[MAXS]; extern i8 s_vx[MAXS], s_vy[MAXS];
/* ---- effects */
#define MAXF 8
enum { FX_NONE, FX_PUFF, FX_BOOM, FX_SPARK, FX_SPLASH, FX_STAR, FX_RING, FX_LEAF };
/* ---- the saved game */
typedef struct {
  u8 magic, map; u8 x, y; u8 lv; u16 xp; u8 hp, hpmax, heatmax, cpmax; u16 bolts; u8 tins, tinmax, gun, guns, gunlv[6], tool, tools; u8 keys[10], big; u8 cores, cells, sparks, voices, consents;
  u8 chips[5], chon[5]; u8 q[48]; u8 seen[9][8], rooms[9][8]; u8 trams; u16 cleared[2]; u16 sec, hours, deaths, kills; u8 opt, region, lastx, lasty; u8 flags[256];
  u16 nos; u8 ngp, night, medal[4], met[4]; u8 more[12];      /* new in version 2. What an older save holds ends here */
  u8 sum;
} save_t;
extern save_t g; extern u8 slot;
#define lv_up g.more[3]      /* levels gained that Wren has not chosen anything for yet. more[1]: floors of the night that are paid for; more[2]: the last of the FILES */
#define MAGIC 0x5D
#define MAGIC1 0x5C      /* version 1 */
/* flags >= TEMPF are forgotten when a room or map is left */
#define TEMPF 1984
/* ---- tools and guns */
enum { T_TETHER, T_FLARE, T_CHARGE, T_CRYO, T_GLIDE, T_ECHO, T_DASH, T_WRIT };
#define HAS(t) (g.tools & (1 << (t)))
extern const u8 bit8[8];
#define CHIP(n) (g.chon[(n) >> 3] & bit8[(n) & 7])

/* ---- bank 0 */
void far_copy(u8 bank, const void *src, void *dst, u16 n) NONBANKED;
u8 far_b(u8 bank, const u8 *src) NONBANKED;
u8 rnd(void) NONBANKED;
void wait_vbl(void) NONBANKED;
void vq(u16 addr, u8 tile, u8 attr) NONBANKED;
void vq_flush(void) NONBANKED;
void gdma(u8 bank, const u8 *src, u16 dst, u8 vbk, u16 blocks) NONBANKED;
u8 anim_dma(u8 bank, const u8 *src, u16 dst, u8 blocks) NONBANKED;      /* 0: something else is on its way, ask again */
void mt_from(u8 bank, const u8 *p) NONBANKED;
u8 hero_dma(u8 bank, const u8 *src, u16 dst, u8 blocks) NONBANKED;
void frame_end(void) NONBANKED;
void input(void) NONBANKED;
void spr(u8 x, u8 y, u8 t, u8 a) NONBANKED;
void spr16(u8 x, u8 y, u8 t, u8 a) NONBANKED;
void spr_w(i16 x, i16 y, u8 t, u8 a) NONBANKED;
void put1(u8 x, u8 y, u8 t, u8 a) NONBANKED; void put2(u8 x, u8 y, u8 t, u8 a) NONBANKED;      /* straight into the sprite page: x is 8 more and y 16 more than on the screen */
extern u8 q_t, q_sx, q_sy; extern i8 q_vx, q_vy; extern u16 q_x, q_y; u8 s_step(u8 i) NONBANKED; u8 b_step(u8 i) NONBANKED;
extern u8 *oam_p; extern u8 oam_n;
void pal_push(u8 bg, u8 ob) NONBANKED;
void fade_out(void) NONBANKED; void fade_in(void) NONBANKED; extern u8 bg_lv; extern u16 bgp[32], obp[32];
u8 kind_at(u16 x, u16 y) NONBANKED;
u8 hook_aim(void) BANKED; extern u8 tugged;      /* side view: a tether that would miss goes to the nearest ring ahead. 1 = already in Wren's hand. tugged: this jump has used a ring */
u8 cell_at(u8 x, u8 y) NONBANKED;
void set_cell(u8 x, u8 y, u8 m) NONBANKED;
void strip_col(u16 tx) NONBANKED; void strip_row(u16 ty) NONBANKED; void redraw(void) NONBANKED;
extern volatile u8 col_on, row_on;
u8 flag(u16 f) NONBANKED; void flag_on(u16 f) NONBANKED; void flag_off(u16 f) NONBANKED;
void save_put(void) NONBANKED; u8 save_get(u8 s) NONBANKED; void save_wipe(u8 s) NONBANKED;
u8 boot(u8 i) BANKED; void e_load(u8 i) NONBANKED; void e_store(u8 i) NONBANKED;
extern const i8 sn32[40];
#define COS(a) sn32[(u8)((a)+8)]
#define SIN(a) sn32[a]
u8 angle(i8 dx, i8 dy) NONBANKED;        /* 32 steps, 0 = east, 8 = south */
void fx(u8 k, u16 x, u16 y) NONBANKED;
void txt(u8 x, u8 y, const char *s) NONBANKED;          /* menu text, row and column of the window */
void txt_far(u8 x, u8 y, u8 bank, const char *s, u8 max) NONBANKED;
void num(u8 x, u8 y, u16 v, u8 w) NONBANKED;
void world_frame(void) NONBANKED;        /* draws everything standing still: used while people talk */
void play_frame(void) NONBANKED;
extern volatile u8 px_want; extern u8 px_bank, px_sh, px_sl, px_go, px_4; extern __at(0xC0F8) u16 px_src[4];
extern volatile u8 scx_n, scy_n, wy_n; extern u8 txt_pal, quit;
u8 bcd_div(u16 *v) NONBANKED;
void new_game(void) NONBANKED;
/* map.c */
void map_enter(u8 id, u8 x, u8 y, u8 dir) BANKED;
void map_tick(void) BANKED;
void cam_snap(void) BANKED;
void flag_set(u16 f) BANKED;             /* sets it and lets the map change */
void cell_break(u8 x, u8 y) BANKED;      /* the right tool hit this cell */
void ents_wake(u8 all) BANKED;
void room_kick(void) BANKED; void rec_of(u8 src) BANKED; u16 rec_flag(u8 src) BANKED; u16 rec_arg(u8 src) BANKED; u8 rec_due(u8 src) BANKED; void ents_sleep(void) BANKED; void ent_doze(u8 src) BANKED; void go_now(void) BANKED;
void slots_reload(void) BANKED; u8 slot_tile(u8 sheet) BANKED; void cell_push(u8 x, u8 y, u8 dir) BANKED; void sleep_dead(u8 src) BANKED;
void go(u8 map, u8 x, u8 y, u8 dir) BANKED; extern u8 go_map, go_x, go_y, go_d;
/* player.c, side.c */
void pl_reset(void) BANKED; void pl_update(void) BANKED; void pl_draw(void) BANKED; void pl_hurt(u8 dmg, u16 fx_, u16 fy_) BANKED; void pl_shots(void) BANKED; void pl_fire(void) BANKED; void pl_tool(void) BANKED; void pl_heal(u8 n) BANKED; void pl_recalc(void) BANKED;
void sd_reset(void) BANKED; void pl_blast(u16 x, u16 y, u8 r, u8 dmg) BANKED; void pl_vent(void) BANKED; void sd_update(void) BANKED; void sd_plats(void) BANKED;
/* Dot's hats: the one Wren is wearing is more[4], one more than its number */
enum { H_PAPER, H_NIGHT, H_LAMP, H_NURSE, H_FROG, H_PARTY, H_TOP, H_WIG, H_BUNNY };
#define hat_on g.more[4]
#define HAT(n) (hat_m & (1U << (n)))      /* what it does: the tenth hat does it all */
#define ASLEEP (p_still > 39)      /* in the nightcap, standing quite still */
extern u8 hat_now, p_still; extern u16 hat_m;
extern u8 echo_x, echo_y, echo_t; extern u8 d_pow, d_guard;
void pl_bat(u16 x, u16 y, u8 a) BANKED; extern i8 k_vx, k_vy;
/* fly.c */
extern u16 fl_x; extern u8 fl_n, fl_bg; void fly_reset(void) BANKED; void fly_update(void) BANKED; void sky_ai(void) BANKED;
#define FLYING (M.dk & 64)
/* night.c */
#define NIGHT (!side && (M.dk & 2))
enum { NK_HOT, NK_FAST, NK_BACK, NK_BURST, NK_BOOT, NK_RING, NK_COAT, NK_SUPPER, NK_LOUD, NK_COLD, NK_FRIEND, NK_SPITE, NK_SLOW, NK_LAST, N_NK };      /* what Wren has picked up tonight */
extern __at(0xC0BC) u8 nk[N_NK]; extern u8 nw, nq; void night_go(u8 deep) BANKED; void night_in(void) BANKED; void night_step(void) BANKED; void night_fall(void) BANKED; u8 night_floors(void) BANKED; void ng_plus(void) BANKED;
/* air.c */
extern u8 sky, wet; void air_in(void) BANKED; void air_tick(void) BANKED; void pal_day(u16 *p) BANKED;
/* way.c */
extern u8 way_on, way_x, way_y; extern i8 way_cx, way_cy; u8 way_find(void) BANKED; void way_tick(void) BANKED; void met(u8 n) BANKED;
#define MET(n) ((n) < 32 ? g.met[(n) >> 3] & bit8[(n) & 7] : g.more[((n) >> 3)-2] & bit8[(n) & 7])
/* no.c */
#define NERVE 24
extern u8 p_no, no_b, nerve, chain, dim_t; void no_tick(void) BANKED; void ball_ai(void) BANKED; u8 fishes(void) BANKED; void fish(u8 k) BANKED; void fish_draw(void) BANKED; extern u8 pend_fish; extern u8 pet_now, yo; extern i16 yo_x, yo_y; void pet_draw(void) BANKED; void yo_tick(void) BANKED; void no_clear(u8 all) BANKED; void no_shot(u8 i) BANKED; u8 no_touch(void) BANKED; u8 no_boss(void) BANKED; void no_kill(u16 x, u16 y, u8 tr) BANKED; void shards(u16 x, u16 y, u8 n, u8 pal) BANKED; void juice(void) BANKED; u8 tr_pick(u8 i) BANKED; void tr_tick(u8 i) BANKED; extern u8 tr_seed; void tr_put(u8 i, u8 k) BANKED; void nerve_add(u8 n) BANKED;
/* ents: foe.c, obj.c, boss.c */
extern __at(0xC0CA) u8 e_tr[MAXE];      /* what an UPDATED machine can do */
enum { TR_NONE, TR_SWIFT, TR_LAST, TR_HELP, TR_WARD };
u8 e_spawn(u8 type, u16 x, u16 y, u8 a) BANKED;
void ents_update(void) BANKED;
void e_hit(u8 i, u8 dmg, u8 how) BANKED;     /* how: 0 shot, 1 stomp, 2 blast, 3 fire, 4 ice, 5 dash, 6 writ, 7 tether, 8 NO, 9 kicked into */
void foe_ai(void) BANKED; void obj_ai(void) BANKED; void obj_more(void) BANKED; void boss_ai(void) BANKED; void boss2_ai(void) BANKED;
void shot(u16 x, u16 y, u8 ang, u8 spd, u8 k) BANKED;
void shots_update(void) BANKED; void shots_clear(void) BANKED;
void e_draw(void) NONBANKED;
void look_me(void) NONBANKED;            /* where Wren is, seen from E: dx, dy, their sizes and a rough distance */
extern i16 dx, dy, pdx, pdy; extern u8 adx, ady, dist;
void e_walk(void) NONBANKED;             /* moves E by vx, vy and stops at walls. c gets bit 0 when it bumped */
void drop(u16 x, u16 y) BANKED;
void gain_xp(u8 n) BANKED;
extern u16 boss_hp, boss_max; extern u8 boss_i, alert_t, hush;
/* toys.c */
#define KN_FROZEN 77     /* E.kn of a machine that is frozen, sliding after a kick, or both */
#define KN_SLIDE 88
#define KN_ICED 89
#define SLIDES(k) ((k) == KN_SLIDE || (k) == KN_ICED)
extern u8 hop_n; void combo_up(u16 x, u16 y, u8 n) BANKED; void pop(u16 x, u16 y, u8 k) BANKED; void pop_draw(void) BANKED; void hopped(u16 x, u16 y) BANKED; void coins_add(u16 n) BANKED;
extern u8 in_x, coin_n, coin_all; extern u16 joy_t, psw_t; void toys_in(void) BANKED; void toys_tick(void) BANKED; void toy_ai(void) BANKED;      /* coins, the star, the button and the bell of the side stages */
#define C_COIN 16        /* these two cells are the same in every side set */
#define C_BRICK 17
extern volatile u8 pj_n; extern u16 pj[4];      /* one sprite palette, sent in the next vblank: number+1 */
enum { POP_2, POP_5, POP_10, POP_20, POP_30, POP_50, POP_UP, POP_OK };
/* odd.c */
void odd_ai(void) BANKED; void odd_more(void) BANKED; u8 odds(void) BANKED; u8 odd_hint(void) BANKED; void moth_sense(void) BANKED; u8 mail(void) BANKED;
/* ui.c, menu.c, script.c */
void hud_init(void) BANKED; void hud_update(void) BANKED; void toast(const char *s) NONBANKED; extern u8 hud_dirty, toast_t; extern char toast_b[21];
void menu(void) BANKED; u8 title(void) BANKED; void levelup(void) BANKED; void gameover(void) BANKED; void toolpick(void) BANKED; void shop(u8 id) BANKED; void trams_menu(void) BANKED; void chapter(void) BANKED; void credits(u8 end) BANKED; void picture(u8 n) BANKED;
void script_run(u16 id) BANKED; void item_get(u8 k, u8 v) BANKED; void pending(void) BANKED; void font_load(void) BANKED; void tiles_forget(void) BANKED;
#define PAGE_CLEAR() { vq_flush(); gdma(R_PAGE_BANK, R_PAGE, 0x9C00, 0, 36); gdma(R_PAGE_BANK, R_PAGE+576, 0x9C00, 1, 36); }
void name_card(void) BANKED;
/* sound.c */
void snd_isr(void) NONBANKED; void snd_init(void) NONBANKED; void music(u8 n) NONBANKED; void sfx(u8 n) NONBANKED;
#endif
