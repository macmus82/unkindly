#ifndef BOSS_H
#define BOSS_H
#define B_DYING 200
enum { G_FLOAT, G_SLAM, G_REST, G_LIMP, G_SWEEP, G_POINT, G_CLAP, G_GUARD, G_OFFER };
extern u8 b_ph, b_n, b_t2, g_l, g_r, b_last, b_gift; extern u16 home_x, home_y;
u8 hold(u16 hp, u8 f) BANKED; u8 pick(u8 n) BANKED; void leap(u8 s) BANKED; void b_harm(u8 dmg) BANKED; void b_start(u16 hp) BANKED; void b_gloves(void) BANKED; void b_show(u8 f, u8 cw, u8 rh) BANKED; u8 b_dying(void) BANKED; void b_touch(void) BANKED; void b_to(u16 x, u16 y, u8 s) BANKED; u8 b_near(u16 x, u16 y) BANKED; u8 b_aim(void) BANKED;
void b_ring(u8 n, u8 s, u8 k, u8 off) BANKED; void b_lob(u16 x, u16 y, i16 tx, i16 ty) BANKED; u8 foes_alive(u8 ty) BANKED; void g_do(u8 which, u8 what) BANKED; u8 g_idle(void) BANKED;
#endif
