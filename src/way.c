/* Where to next. When Wren stands still in open country for a moment, Moth flies out a little way towards it (before there is a Moth, only the specks do);
   the map in the menu has a mark at the same place. Also the memory of which machines Wren has met, for the FILES page. */
#pragma bank 14
#include "game.h"
#include "way.h"
u8 way_on, way_x, way_y; i8 way_cx, way_cy; static u8 idle;
/* the cell to head for in this region; 0 when there is nothing left to do */
u8 way_find(void) BANKED {
  u8 i; const goal_t *q = goal; for (i = 0; i < N_WAY; i++, q++) if (!flag(q->f)) break; if (i == N_WAY) return 0;
  if (q->r == g.region) { way_x = q->x; way_y = q->y; if (q->x2 != NONE && g.lastx >= q->bx && g.lastx <= q->cx && g.lasty >= q->by && g.lasty <= q->cy) { way_x = q->x2; way_y = q->y2; } }      /* out of the far end of a pipe already: the lever is on the same ledge */
  else { i = hop[g.region][q->r]; if (i == NONE) return 0; way_x = gate[g.region][i][0]; way_y = gate[g.region][i][1]; }
  return way_x != NONE;
}
void way_tick(void) BANKED {
  u8 a; if (!((u8)ticks & 127) && CHIP(CH_SCOUT)) moth_sense();
  if (joy || p_st != PS_WALK || boss_max || M.mode != M_FIELD || p_inv) { idle = way_on = 0; return; }
  if (idle < 90) { idle++; return; } if (way_on & 63) { way_on++; return; }
  way_on = 0; g.lastx = HI(p_x); g.lasty = HI(p_y); if (!way_find()) return;
  a = angle((i8)(way_x-g.lastx), (i8)(way_y-g.lasty)); way_cx = COS(a); way_cy = SIN(a); way_on = 1;
}
void met(u8 n) BANKED {
  far_t t; char b[21]; u8 *p = n < 32 ? &g.met[n >> 3] : &g.more[(n >> 3)-2], k = bit8[n & 7]; if (*p & k) return; *p |= k; if (n > 27) return;
  far_copy(BANK_TAB, &files[n], &t, sizeof(t)); memcpy(b, "ON FILE: ", 9); far_copy(t.bank, (const u8 *)t.p, b+9, 11); b[20] = 0; toast(b);
}
