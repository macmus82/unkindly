/* Proves that a side stage can be crossed. Plays the real movement rules (src/side.c, numbers from src/phys.h) through every
   sensible sequence of button presses and reports what can be touched. Input on stdin:
     W H tools dk  /  H rows of kind letters  /  n platforms: x y kind arg  /  n targets: x y (cells)  /  start x y dir
   Output: one line per target: 1 or 0, the frames needed; with -p N the button list for target N. TRACE=1: also where Wren is
   every five frames on the way to each target, x y (1/16 pixel) and 1 on the ground, 0 in the air, 2 on a ladder or a line (tools/coins.py).
   LIVE=1 (test/play.py): platforms are x y kind arg phase and the start is x y dir vx vy gnd run st hold coy clock tool-wait, all in the game's own
   units; HOR=n: standing safely n columns further on will do. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "../src/phys.h"
/* CLUMSY (tools/prove.py clumsy): Wren is a little slower than she really is, has less to stand on and hardly any grace behind an edge. What she cannot
   do then is possible, but asks for more than a person should need. She does keep the swing of a ring, as somebody does who holds the direction. */
#ifdef CLUMSY
#undef PH_RUN
#undef PH_WALK
#define PH_RUN 28
#define PH_WALK 19
#define FOOT 42
#define COY 2
#else
#define FOOT 64
#define COY 6
#endif
typedef uint8_t u8; typedef int8_t i8; typedef uint16_t u16; typedef int16_t i16; typedef int32_t i32; typedef uint64_t u64;
#define MW 256
static char map[24][MW+1]; static int W, H, tools, dk; static struct { int x, y, k, a, ph; } pl[40]; static int np, nt; static struct { int x, y, got; } tg[200];
enum { T_TETHER = 1, T_GLIDE = 16, T_DASH = 64, T_CRYO = 8 };
enum { A_ = 1, R_ = 2, L_ = 4, U_ = 8, D_ = 16, S_ = 32 };
typedef struct { i32 x, y; i16 vx, vy; u8 run, gnd, coy, st, t, air, hold, cd, in; i8 ride, dir; u16 tm; i16 hx, hy; } S;      /* st: 0 walk 2 hook-pull 3 dash 4 climb */
static char at(i32 x, i32 y) { int c = x >> 8, r = y >> 8; if (r < 0 || r >= H) return r >= H ? ' ' : '.'; if (c < 0 || c >= W) return '#'; return map[r][c]; }
static int solid(char c) { return c == '#' || c == 'B' || c == '?' || c == 'S' || c == 'i' || c == 'Y' || c == 'X' || c == 'W' || c == 'L' || c == '<' || c == '>' || c == 'C' || c == 'F'; }
static int wall(S *s, i32 x, i32 y) { char c = at(x, y); if (!solid(c)) return 0; if (c == 'Y' && s->st == 3) return 0; return 1; }
/* where a moving platform is at time t. returns 0 when it is away */
static int plat(int i, int t, i32 *x, i32 *y, int *dx, int *dy) {
  int p = pl[i].a ? pl[i].a : 64, q = (t+pl[i].ph) % (2*p), v = q < p ? q : 2*p-q; *x = pl[i].x; *y = pl[i].y; *dx = *dy = 0;
  if (pl[i].k == 0) { *x += v*12; *dx = q < p ? 12 : -12; } else if (pl[i].k == 1) { *y += v*12; *dy = q < p ? 12 : -12; } return 1;
}
static int under(S *s, i32 oy) { int i, dx, dy; i32 x, y; for (i = 0; i < np; i++) { plat(i, s->tm, &x, &y, &dx, &dy); i32 top = y-256, d = s->x-x; if (d < -310 || d > 310) continue; if (s->y >= top && oy <= top+80) return i; } return -1; }
static void step_x(S *s, int v) {
  i32 e = s->x+v+(v > 0 ? 80 : -80); if (!wall(s, e, s->y-16) && !wall(s, e, s->y-112) && !wall(s, e, s->y-208)) { s->x += v; return; }
  s->x = v > 0 ? (e & ~255)-81 : (e | 255)+81; s->vx = 0; s->run = 0;
}
/* 1 landed, 0 not, -1 dead */
static int fall(S *s, int keys) {
  i32 ny = s->y+s->vy, oy = s->y; char a, b; int k = 0;
  if (s->vy < 0) {
    if (ny-220 >= 0 && (wall(s, s->x-64, ny-220) || wall(s, s->x+64, ny-220))) {
      if (!wall(s, s->x+16, ny-220) && !wall(s, s->x+76, ny-220) && !wall(s, s->x+76, s->y-100)) { s->x += 24; return 0; }
      if (!wall(s, s->x-16, ny-220) && !wall(s, s->x-76, ny-220) && !wall(s, s->x-76, s->y-100)) { s->x -= 24; return 0; }
      s->vy = 0; return 0; }
    s->y = ny; return 0; }
  if ((ny >> 8) >= H) return -1;
  a = at(s->x-FOOT, ny); b = at(s->x+FOOT, ny); if (solid(a) || solid(b)) k = 1; else if ((a == '=' || b == '=' || (at(s->x, ny) == 'H' && at(s->x, oy-1) != 'H')) && ((oy-1) >> 8) != (ny >> 8)) k = 1;
  if (k) { if (a == 'Y' && b == 'Y' && s->st == 3) { s->y = ny; return 0; } s->y = (ny & ~255)-1; s->ride = -1; if (a == 'S' || b == 'S') { s->vy = (keys & A_) ? -PH_SPRING2 : -PH_SPRING; s->gnd = 0; s->coy = 0; return 0; } return 1; }
  s->y = ny; k = under(s, oy); if (k >= 0) { i32 x, y; int dx, dy; plat(k, s->tm, &x, &y, &dx, &dy); s->ride = k; s->y = y-256; return 1; }
  return 0;
}
static int bad(S *s) { char k = at(s->x, s->y-64); if (k == '^' || k == '~' || k == 'w') return 1; k = at(s->x, s->y-200); if (k == '^' || k == 'w') return 1; return 0; }
/* one frame. press = A went down this frame. returns -1 when it ends badly */
static int frame(S *s, int keys, int press) {
  int i, dx, dy, w = 0, tgt, mx; i32 x, y; char k; s->tm++;
  if (s->ride >= 0) { plat(s->ride, s->tm, &x, &y, &dx, &dy); if (dx && !wall(s, s->x+dx+(dx > 0 ? 80 : -80), s->y-100)) s->x += dx; s->y = y-256; }
  if (s->coy) s->coy--; if (s->cd) s->cd--;
  if (s->st == 2) { dx = s->hx*16-s->x; dy = s->hy*16-(s->y-144); if (dx > -200 && dx < 200 && dy > -200 && dy < 200) { s->st = 0; s->gnd = 0; s->vy = -PH_POP; s->vx = 0;
#ifdef CLUMSY
    s->vx = s->dir > 0 ? PH_RUN : -PH_RUN; s->run = PH_RUNUP;
#endif
    return 0; } s->x += dx > 60 ? 60 : dx < -60 ? -60 : dx; s->y += dy > 60 ? 60 : dy < -60 ? -60 : dy; return ++s->t > 60 ? -1 : 0; }
  if (s->st == 3) { s->vx = s->dir > 0 ? 72 : -72; { step_x(s, s->vx); if (at(s->x, s->y-100) == 'Y') { s->in = 1; if (!s->vx) s->dir = -s->dir; } else if (s->in) { s->in = 0; s->t = DASH_OUT; } } if (!--s->t) { if (at(s->x, s->y-100) == 'Y') s->t = 1; else { s->st = 0; s->vx = s->dir > 0 ? PH_RUN : -PH_RUN; } } return 0; }
  if (s->st == 4) {
    int v = (keys & U_) ? -16 : (keys & D_) ? 16 : 0; s->ride = -1;
    if (press) { s->st = 0; s->vy = (keys & D_) ? 0 : -PH_JUMP+14; s->gnd = 0; return 0; }
    if (v < 0 && at(s->x, s->y+v-20) != 'H') { s->st = 0; s->y = (s->y+v) | 255; s->y = ((s->y-20) & ~255)-1; if (at(s->x, s->y+1) != 'H') s->y += 256; s->gnd = 1; s->vy = 0; return 0; }
    if (v > 0 && wall(s, s->x, s->y+v)) { s->st = 0; s->gnd = 1; return 0; }
    s->y += v; if (v > 0 && at(s->x, s->y-20) != 'H') s->st = 0; return 0; }
  mx = s->run >= PH_RUNUP ? PH_RUN : PH_WALK; k = s->gnd ? at(s->x, s->y+16) : 0; tgt = (keys & R_) ? mx : (keys & L_) ? -mx : 0;
  if (tgt) { if (s->run < 255) s->run++; if (tgt > 0 ? s->vx < 0 : s->vx > 0) s->run = 0; s->dir = tgt > 0 ? 1 : -1; } else s->run = 0;
  if (k == 'i' || k == 'F') { if (s->tm & 1) { if (s->vx < tgt) s->vx++; else if (s->vx > tgt) s->vx--; } }
  else if (s->gnd) { if (s->vx < tgt) { s->vx += PH_ACC; if (s->vx > tgt) s->vx = tgt; } else if (s->vx > tgt) { s->vx -= PH_ACC; if (s->vx < tgt) s->vx = tgt; } }
  else if (tgt) { if (s->vx < tgt) { s->vx += PH_AIR; if (s->vx > tgt) s->vx = tgt; } else if (s->vx > tgt) { s->vx -= PH_AIR; if (s->vx < tgt) s->vx = tgt; } } else if (s->tm & 1) { if (s->vx > 0) s->vx--; else if (s->vx < 0) s->vx++; }
  if (k == '<') w = -12; else if (k == '>') w = 12;
  if ((dk & 2) && (s->tm & 128)) w += s->gnd ? 6 : 10; else if ((dk & 4) && (s->tm & 128)) w -= s->gnd ? 6 : 10;
  if (s->vx) step_x(s, s->vx); if (w) step_x(s, w);
  if (keys & (U_ | D_)) { k = at(s->x, s->y-((keys & U_) ? 40 : -20)); if (k == 'H' && (s->gnd || (keys & U_)) && !((keys & D_) && wall(s, s->x, s->y+20))) { s->st = 4; s->x = (s->x & ~255)+128; s->vx = s->vy = 0; if (keys & D_) s->y += 20; s->ride = -1; s->gnd = 0; return 0; } }
  if (press && (s->gnd || s->coy)) { s->coy = 0; s->gnd = 0; s->ride = -1; s->vy = -PH_JUMP; }
  if (s->gnd) {
    int g = 0; if (s->ride >= 0) { plat(s->ride, s->tm, &x, &y, &dx, &dy); if (s->x-x < -310 || s->x-x > 310) s->ride = -1; else g = 1; }
    if (!g) { char a = at(s->x-FOOT, s->y+1), b = at(s->x+FOOT, s->y+1); if (solid(a) || solid(b) || a == '=' || b == '=' || at(s->x, s->y+1) == 'H') g = 1; }
    if (!g) { s->gnd = 0; s->coy = COY; s->vy = 0; } }
  if (!s->gnd) {
    int q = s->vy < 0 ? ((keys & A_) ? PH_GUP : PH_GCUT) : PH_GDN; if ((dk & 8) && (s->tm & 1)) q >>= 1;
    if (s->vy < PH_FALL) { s->vy += q; if (s->vy > PH_FALL) s->vy = PH_FALL; } if ((tools & T_GLIDE) && (keys & A_) && s->vy > PH_GLIDE) s->vy = PH_GLIDE;
    if (s->vy == 0) s->vy = 1; i = fall(s, keys); if (i < 0) return -1; if (i) { s->vy = 0; s->gnd = 1; } else s->gnd = 0; }
  return bad(s) ? -1 : 0;
}
/* the tether from here in one of the 8 ways: finds a post */
static int hook(S *s, int d) { static const int X[8] = { 1, 1, 0, -1, -1, -1, 0, 1 }, Y[8] = { 0, 1, 1, 1, 0, -1, -1, -1 }; i32 x = s->x, y = s->y-144; int n; for (n = 0; n < 22; n++) { char k; x += X[d]*56; y += Y[d]*56; k = at(x, y); if (k == 'Q') { s->hx = ((x & ~255)+128) >> 4; s->hy = ((y & ~255)+128) >> 4; s->st = 2; s->t = 0; s->ride = -1; s->cd = n < 20 ? 10-n/2 : 0; return 1; } if (solid(k) || k == '=') break; }
#ifdef CLUMSY
  if (!s->gnd) { int c, r, best = 9999; for (r = 0; r < H; r++) for (c = 0; c < W; c++) if (map[r][c] == 'Q') { i32 dx = c*256+128-s->x, dy = r*256+272-s->y; int a = abs((int)dx), b = abs((int)dy); if (a > 1260 || b > 1260 || (s->dir > 0 ? dx < 100 : dx > -100) || a+b >= best) continue; best = a+b; s->hx = c*16+8; s->hy = r*16+8; }
    if (best < 9999) { s->st = 2; s->t = 0; s->ride = -1; s->cd = 0; return 1; } }
#endif
  return 0; }
#define CAP 6000000
typedef struct { S s; int par; u8 act; } N; static N *q; static int qn; static u8 *seen; static int per = 1, useT; static u64 sn;
static u8 tcol[MW];      /* columns where the time matters: near something that moves */
static int hb = 34;      /* bits of the table of places already seen */
static u64 key(S *s) { int vx = (s->vx+72) >> 3, vy = (s->vy+110) >> 4, tq = useT && tcol[(s->x >> 8) & 255] ? tcol[(s->x >> 8) & 255] == 2 ? ((s->tm % per) >> 5) << 2 : (s->tm % per) >> 3 : 0; u64 k = s->x >> 6; k = k*110+(s->y >> 6); k = k*19+vx; k = k*12+vy; k = k*5+s->st; k = k*2+s->gnd; k = k*2+(s->run >= PH_RUNUP); k = k*2+(s->hold & 1); k = k*4+(s->run > 12 && s->run < PH_RUNUP); k = k*40+tq; k = k*6+((s->cd+7) >> 3); return k*0x9E3779B97F4A7C15ull; }
static u64 *hist; static int nhist;
static int put(S *s, int par, int act) { u64 h = key(s) >> (64-hb); if (seen[h >> 3] & (1 << (h & 7))) return 0; if (qn >= CAP) return 0; seen[h >> 3] |= 1 << (h & 7); hist[nhist++] = h >> 3; q[qn].s = *s; q[qn].par = par; q[qn].act = act; qn++; return 1; }
static int path[CAP/16];
static int run(FILE *in, FILE *out, int show, int live, int hor, int win) {
  int i, j, sx, sy, sd; S s; static const int KEYS[12] = { R_, R_ | A_, L_, L_ | A_, 0, A_, U_, D_, R_ | U_, L_ | U_, 0, 0 }; int left, hg = -1; i32 front, x0; qn = 0; useT = 0; per = 1; hb = live ? 29 : 34;
  if (fscanf(in, "%d %d %d %d", &W, &H, &tools, &dk) != 4) return 2; for (i = 0; i < H; i++) if (fscanf(in, "%256s", map[i]) != 1) return 2;
  fscanf(in, "%d", &np); for (i = 0; i < np; i++) { int x, y; fscanf(in, "%d %d %d %d", &x, &y, &pl[i].k, &pl[i].a); pl[i].x = x*256+128; pl[i].y = y*256+255; if (live) { pl[i].x = x; pl[i].y = y; fscanf(in, "%d", &pl[i].ph); } if (pl[i].k != 2) { int p = 2*(pl[i].a ? pl[i].a : 64); useT = 1; per = per == 1 ? p : per % p == 0 ? per : p % per == 0 ? p : per*p > 512 ? 512 : per*p; } } if (dk & 6) { useT = 1; per = 256; }
  fscanf(in, "%d", &nt); for (i = 0; i < nt; i++) fscanf(in, "%d %d", &tg[i].x, &tg[i].y), tg[i].got = -1; fscanf(in, "%d %d %d", &sx, &sy, &sd);
  for (i = 0; i < W; i++) { tcol[i] = (dk & 6) ? 2 : 0; for (j = 0; j < np; j++) { int px = pl[j].x >> 8; if (pl[j].k != 2 && i >= px-6 && i <= px+12) tcol[i] = 1; } }
  if (!q) q = malloc(sizeof(N)*(size_t)CAP); if (!seen) seen = calloc(1, (size_t)1 << (hb-3)); if (!hist) hist = malloc(sizeof(u64)*(size_t)(CAP+99)); while (nhist) seen[hist[--nhist]] = 0; memset(&s, 0, sizeof s); s.x = sx*256+128; s.y = sy*256+255; s.gnd = 1; s.ride = -1; s.dir = sd; if (live) { int vx, vy, gn, ru, st, ho, co; fscanf(in, "%d %d %d %d %d %d %d", &vx, &vy, &gn, &ru, &st, &ho, &co); s.x = sx; s.y = sy; s.vx = vx; s.vy = vy; s.gnd = gn; s.run = ru; s.st = st; s.hold = ho; s.coy = co; if (fscanf(in, "%d", &ho) == 1) { s.tm = ho; for (i = 0; i < np; i++) { int p = 2*(pl[i].a ? pl[i].a : 64); pl[i].ph = ((pl[i].ph-ho) % p+p) % p; } if (fscanf(in, "%d", &ho) == 1) s.cd = ho; } } x0 = s.x; put(&s, -1, 0); left = nt; front = s.x;
  for (i = 0; i < qn && left; i++) {
    if (hor) { S *a = &q[i].s; if (a->gnd && a->ride < 0 && !a->st && (sd > 0 ? a->x-x0 : x0-a->x) >= hor) { hg = i; break; } }
    /* a sliding window: once Wren stands safely further on, what is far behind is not looked at again */
    if (win) { S *a = &q[i].s; if (a->gnd && a->ride < 0 && !a->st && (sd > 0 ? a->x > front : a->x < front)) front = a->x; if (sd > 0 ? a->x < front-win : a->x > front+win) continue; }
    for (j = 0; j < 12+16; j++) {
      int f, bad_ = 0, keys, n = 5, pr; s = q[i].s;
      if (s.st == 2 || s.st == 3) { if (j) break; keys = 0; }
      else if (j < 12) keys = KEYS[j]; else if (j < 20) { if (!(tools & T_TETHER) || s.cd || !hook(&s, j-12)) continue; keys = 0; } else if (j < 22) { if (!(tools & T_DASH) || s.st || s.cd) continue; s.st = 3; s.in = 0; s.t = 12; s.cd = 34; s.dir = j == 20 ? 1 : -1; s.vy = 0; keys = 0; } else break;
      if (j == 10 || j == 11) continue; if ((keys & (U_ | D_)) && at(s.x, s.y-40) != 'H' && at(s.x, s.y+20) != 'H') continue;
      pr = (keys & A_) && !(s.hold & 1); if ((keys & A_) && !pr && s.gnd) continue; s.hold = (keys & A_) ? 1 : 0;
      for (f = 0; f < n; f++) {
        if (frame(&s, keys, pr && f == 0) < 0) { bad_ = 1; break; }
        { int cx = s.x >> 4, cy = s.y >> 4, z; for (z = 0; z < nt; z++) if (tg[z].got < 0) { int ax = abs(tg[z].x*16+8-cx), ay = abs(tg[z].y*16+15-cy); if (ax <= 9 && ay <= 13) { tg[z].got = qn; if (!put(&s, i, j)) { q[qn].s = s; q[qn].par = i; q[qn].act = j; if (qn < CAP-1) qn++; } left--; } } }
        if (s.st == 2 || s.st == 3) { if (j < 12 && q[i].s.st == 0) break; }
      }
      if (!bad_) put(&s, i, j);
    } }
  if (live) { int n = 0, z = hg; if (z < 0) z = tg[0].got; fprintf(out, "%d\n", z >= 0); if (z >= 0) { for (j = z; q[j].par >= 0; j = q[j].par) path[n++] = j; while (n--) fprintf(out, "%d %d %d %d\n", q[path[n]].act, q[path[n]].s.x, q[path[n]].s.y, q[path[n]].s.st); } return 0; }
  if (getenv("TRACE")) for (i = 0; i < nt; i++) { int z = tg[i].got, n = 0; if (z < 0) continue; for (j = z; j >= 0; j = q[j].par) { path[n++] = j; if (q[j].par < 0) break; } fprintf(out, "T %d", i); while (n--) { S *a = &q[path[n]].s; fprintf(out, " %d %d %d", a->x, a->y, a->gnd ? 1 : a->st ? 2 : 0); } fprintf(out, "\n"); }
  for (i = 0; i < nt; i++) { int z = tg[i].got, n = 0; if (z >= 0) for (j = z; q[j].par >= 0; j = q[j].par) n++; fprintf(out, "%d %d\n", z >= 0, n*5); if (i == show && z >= 0) { n = 0; for (j = z; q[j].par >= 0; j = q[j].par) path[n++] = q[j].act; fprintf(out, "P"); while (n--) fprintf(out, " %d", path[n]); fprintf(out, "\n"); } }
  if (!left) return 0; { i32 best = 0; for (i = 0; i < qn; i++) if (q[i].s.x > best) best = q[i].s.x; fprintf(stderr, "states %d, furthest column %d%s\n", qn, best >> 8, qn >= CAP ? " (gave up)" : ""); } return 1;
}
/* the tests load this as a library: many short questions, one after another */
char *live(const char *txt, int hor, int win) { static char *buf; static size_t n; FILE *in = fmemopen((void *)txt, strlen(txt), "r"), *out; if (buf) free(buf); buf = 0; out = open_memstream(&buf, &n); run(in, out, -1, 1, hor*256, win*256); fclose(in); fclose(out); return buf; }
int main(int c, char **v) { return run(stdin, stdout, c > 2 ? atoi(v[2]) : -1, getenv("LIVE") != 0, getenv("HOR") ? atoi(getenv("HOR"))*256 : 0, getenv("WIN") ? atoi(getenv("WIN"))*256 : 0); }
