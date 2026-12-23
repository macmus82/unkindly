/* Layout of the packed data made by tools/. Every pointer points into the bank named beside it. */
#ifndef FMT_H
#define FMT_H
#include <stdint.h>
enum { M_FIELD, M_SIDE, M_DUNGEON, M_INSIDE };
typedef struct { uint8_t mode, w, h, tset, mus, dk, bank; uint16_t cells, ents, rooms, exits, patches; uint8_t ne, nr, nx; uint16_t np; uint8_t region, dng, cond, lvl; uint16_t script; uint8_t sheets[16]; char name[18]; } map_t;
/* cond: which conduit this is, or 255 */
typedef struct { uint8_t x, y, type, a; uint16_t flag, arg, cond; } rec_t;
typedef struct { uint8_t x, y, w, h, cond, fl; uint16_t flag; } room_t;
enum { RC_NONE, RC_KILL, RC_ALLON, RC_FLAG };
#define RF_LOCK 1
#define RF_DARK 2
#define RF_BOSS 4
typedef struct { uint8_t x, y, w, h, map, tx, ty, dir; } exit_t;
typedef struct { uint16_t flag; uint8_t x, y, m, m2; } patch_t;      /* flag 0x4000|room: shut while that room is locked */
typedef struct { uint8_t bank; uint16_t tiles; uint8_t nt; uint16_t mt, kinds, under, pals, anim; uint8_t sky; } tset_t;     /* nt in blocks of 16 tiles. sky: the bank with what lies far below, or 0 */
typedef struct { uint8_t bank; uint16_t p; uint8_t n; } sheet_t;
typedef struct { uint8_t ai, sheet, tile, att, hp, dmg, fl, w, xp, bolts; } etype_t;
typedef struct { uint8_t bank; uint16_t p; } far_t;
typedef struct { uint8_t k, v; uint16_t p, f; } shop_t;
typedef struct { uint8_t sheet, pal; } npc_t;
#endif
