/* Things that are here because they are fun: numbers that jump out of what you do, notes that climb, and all that came with them. */
#pragma bank 64
#include "game.h"
u8 hop_n;      /* stomps since Wren last stood on something */
/* ---------------------------------------------------------------- numbers */
static u8 po_t, po_k, po_new, po_n; static u16 po_x, po_y;
void coins_add(u16 n) BANKED { g.bolts += n; if (g.bolts > 9999) g.bolts = 9999; hud_dirty |= 1; }
void pop(u16 x, u16 y, u8 k) BANKED { po_x = x; po_y = y; po_t = 44; po_k = k; po_new = 1; po_n = 0; }
/* once a frame. The picture of the number is sent when there is a gap; until then the old one is not shown */
void pop_draw(void) BANKED {
  i16 y; if (!po_t) return;
  if (po_new) { if (!anim_dma(R_POP_BANK, R_POP+((u16)po_k << 6), 0x8E00, 4)) return; po_new = 0; return; }
  po_t--; if (po_n < 14) po_n++; y = (i16)((po_y >> 4)-camy)-(i16)(po_n+(po_n >> 1)); if (po_t < 10 && (po_t & 1)) return;
  spr_w((i16)((po_x >> 4)-camx)-8, y, T_POP, po_k == POP_UP ? 0x0B : 0x0E); spr_w((i16)((po_x >> 4)-camx), y, T_POP+2, po_k == POP_UP ? 0x0B : 0x0E);
}
/* the n-th in a row, without a pause: worth more every time, and the eighth is worth a tin */
void combo_up(u16 x, u16 y, u8 n) BANKED {
  static const u8 pay[8] = { 0, 2, 5, 10, 20, 30, 50, 50 }; if (n > 8) n = 8; if (!n) return;
  sfx(SFX_N0+n-1); if (n < 2) return; pop(x, y, n-2);
  if (n == 8) { if (g.tins < g.tinmax) g.tins++; else coins_add(50); sfx(SFX_ONEUP); hud_dirty |= 1; return; }
  coins_add(pay[n-1]);
}
void hopped(u16 x, u16 y) BANKED { if (hop_n < 250) hop_n++; if (hop_n == 1) sfx(SFX_STOMP); else combo_up(x, y, hop_n); }
