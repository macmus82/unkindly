"""The night shift: the rooms of the first eight Hands once more, with the door bricked up, and who works there after dark. src/night.c runs it."""
from build import MAPS, Map, NOFLAG, dset
from dgn import LV
from ents import E, FOES, BOSSES
from world import flag
CAST = {1: 'TENDER BUZZER HOPPER SPITTER USHER ROLLER', 2: 'BUZZER TICK HOPPER LULLER SENTRY USHER', 3: 'TICK BUZZER TENDER WELDER ROLLER SENTRY', 4: 'DOSE PRICKLE TICK NURSE SPITTER LULLER',
        5: 'BUZZER HOPPER DOSE BOLTER SPITTER SENTRY', 6: 'HOPPER TICK PRICKLE JACK DOUBLE USHER', 7: 'BUZZER TICK SPITTER INDEXER ROLLER WELDER', 8: 'USHER BUZZER SPITTER GAVEL BAILIFF GAZE'}      # three light ones, three heavy ones
SHEET = {f[0]: f[1] for f in FOES}; HANDS = {}
for n, c in CAST.items():
    B = MAPS['b%d' % n]; m = B.m.copy(); X, Y, w, h = B.exits[0][:4]
    for y in range(Y, Y+h):
        for x in range(X, X+w): m[y, x] = m[y, X-1]
    M = Map('n%d' % n, 'DUNGEON', dset(n), m, n, 'NIGHT', 'Floor %s' % 'One Two Three Four Five Six Seven Eight'.split()[n-1], lvl=LV[n], dk=2); M.start = B.start
    M.rooms = [B.rooms[0][:5]+[B.rooms[0][5] & 2, NOFLAG]]; M.ents = [list(e) for e in B.ents if e[2] == E['LAMP']]
    for t in ['TENDER']+c.split(): M.need(SHEET[t])
    HANDS[n] = next((e[0], e[1]) for e in B.ents if e[2] == E['B_'+BOSSES[n-1][0]])
def header(mids, sheet):
    a = lambda t, n, v: 'static const %s %s[] = {%s};\n' % (t, n, ','.join(map(str, v)))
    assert [mids['n%d' % (n+1)]-mids['n1'] for n in range(8)] == list(range(8)); assert [E['B_'+b[0]]-E['B_BOUNTY'] for b in BOSSES[:8]] == list(range(8))
    return ('#define N_MAP0 %d\n#define SH_TENDER %d\n#define N_TENDER 10\nstatic const uint8_t n_hand[] = {%s};\n' % (mids['n1'], sheet['tender'][0], ','.join(str(mids['b%d' % n]) for n in range(1, 9)))
        +'static const uint8_t n_cast[8][6] = {%s};\n' % ','.join('{%s}' % ','.join(str(E[t]) for t in CAST[n].split()) for n in range(1, 9))
        +a('uint8_t', 'n_bx', [HANDS[n][0] for n in range(1, 9)])+a('uint8_t', 'n_by', [HANDS[n][1] for n in range(1, 9)])+a('uint16_t', 'n_dead', [flag('dead_'+b[0]) for b in BOSSES[:8]]))
