"""Region 1: Underleaf, the Orchard, the Larder."""
from build import *
from fieldmap import region, houses, conduit_links, RG
from dgn import dungeon, finish, arena
import conds
region(1, {
 'a': ['SWITCH @r1_g0', 'TRIG pump1 6 ?r1_g0 @t_pumpa', 'RELIC 1 @kite_got +1'], 'b': ['SWITCH @r1_k0', 'TRIG pump2 6 ?r1_k0 @t_pumpb', 'RELIC 0 @apple2 +1'],
 'e': 'REST', 'f': 'ROLLER 8 ?hunt1_on @dead_h1', 'h': 'SIGN riverman', 'i': 'NPC MAN1 farmer w', 'j': 'NPC WOM1 gossip w', 'l': 'TRAM 0', 'm': 'NPC OLDW baker', 'n': 'NPC WORK1 hunt1', 'o': 'REST',
 'x': ['RELIC 0 @apple3', 'CELL +1'], 'y': ['CHEST CHIP MAGNET', 'VOICE 2 +1'],
 (33, 26): 'RELIC 0 @apple1', (18, 32): 'SENTRY 3', (24, 33): 'NPC KID1 percy', (33, 34): ['TRIG mothfind 5 ?met_elder', 'MARK 1 ?!moth'], (34, 40): 'NPC OLDM oldm', (24, 43): 'NPC TAM tam w ?!tam_gone', (29, 40): 'SIGN sign_gate', (37, 14): 'SIGN sign_larder', (27, 47): 'NPC CAT cat w',
 (29, 5): 'CHEST CELL', (56, 45): 'TIN', (12, 33): 'VOICE 1', (21, 51): 'NPC WORK2 night ?cons1', (3, 14): 'CHEST BOLTS 8'},
 [0, 1, 2, 3, 4, 5, 6, 7, 8], ['1b', '2b', '1a', '2a', '3b', '3a'],
 [('TENDER', 12, (1, 6, 30, 18)), ('BUZZER', 7, (1, 6, 30, 18)), ('HOPPER', 5, (1, 8, 14, 18)), ('TENDER', 3, (11, 1, 19, 6)), ('SPITTER', 3, (20, 6, 28, 13)), ('ROLLER', 2, (2, 12, 13, 17))], (5, 18, 25, 28),
 bars=[(30, 36, 2, 1, 'met_elder', 'fence')], calm=[(10, 25, 36, 36)])
houses(1, [
 ("""##########
###w##w###
#h.v.t..h#
#........#
#..r..A..#
#........#
#y......y#
####SS####""", dict(A='NPC ELDER elder ?!basc1')),
 ("""##########
##########
#h.k.k.h.#
#........#
#..nAnnnn#
#........#
#k.....k.#
####SS####""", dict(A='NPC MAN2 store')),
 ("""##########
####ww####
#k.t.k.k.#
#....A...#
#nnn.....#
#.....u..#
#k......k#
####SS####""", dict(A='NPC JUNO juno')),
 ("""##########
######w###
#b.h.h...#
#......t.#
#....A.u.#
#........#
#k......y#
####SS####""", dict(A='NPC BAS bas ?!cons8')),
 ("""##########
###w##w###
#b.h....v#
#......t.#
#..r...uA#
#........#
#y.......#
####SS####""", dict(A=['TRIG intro 9 ?!intro', 'TRIG wake 9 ?intro'])),
 ("""##########
###w##w###
#b.b.b.vv#
#.......A#
#.t......#
#.u.u.B..#
#........#
####SS####""", dict(A='NPC WOM2 gran', B='NPC GIRL1 kid1 w')),
 ("""##########
##########
#h.h.h.h.#
#........#
#k..A...k#
#k..r...k#
#........#
####SS####""", dict(A='NPC HOOD1 listener')),
 ("""##########
###w##w###
#b.b..b.b#
#........#
#....A...#
#.t.....B#
#.u......#
####SS####""", dict(A='NPC MAN3 post1', B='REST')),
 ("""##########
######w###
#k.k#.h..#
#A..L....#
#k.k#..t.#
#####..u.#
#.B......#
####SS####""", dict(A='CHEST CORE', B='NPC CAT2 cat')),
], title='Underleaf')
D = dungeon(1, 'The Larder', 'DEEP')
D.room(2, 7, """
####..####
####..####
#V......V#
#........#
#..I..I..#
#........#
#........#
####SS####""")
D.room(2, 6, """
####..####
####LL####
#..V..V..#
..........
..........
#..I..I..#
#........#
####..####""")
D.room(1, 6, """
##########
##########
#O..e...B#
...a....bD
.........D
#..c..d..#
#O......B#
##########""", kill=1, lock=1, a='TENDER', b='TENDER', c='TENDER', d='BUZZER', e='+CHEST KEY')
D.room(0, 6, """
##########
##########
#...____.#
#.A.Q___..
#.b.____..
#...____Q#
#...____.#
##########""", A='VOICE 0', b='CHEST BOLTS 10')
D.room(3, 6, """
##########
##########
#.....p..#
..o......D
.........D
#..o.....#
#.....p..#
##########""", allon=1, lock=1)
D.room(4, 6, """
##########
##########
#.BB..a..#
D...__...#
D.e.__..b#
#.BB.....#
#.....c..#
##########""", kill=1, lock=1, a='SPITTER', b='SENTRY', c='SPITTER', e='+CHEST KEY')
D.room(2, 5, """
####..####
####LL####
#..>>>>__#
...a......
......b...
#__<<<<..#
#........#
####..####""", a='BUZZER', b='TENDER')
D.room(1, 5, """
####..####
####--####
#k......k#
X.........
X...R.....
#........#
#V......V#
##########""", k='SIGN shelf1')
D.room(0, 5, """
##########
##########
#OO...OO.#
#O.A.....X
#O.......X
#OO...OO.#
#OOOOOOO.#
##########""", A='CELL')
D.room(2, 4, """
####..####
####DD####
#........#
#.B....B.#
#...w....#
#.B....B.#
#...e....#
####DD####""", kill=1, lock=1, w='WARDEN 0', e='+CORE')
D.room(2, 3, """
####..####
####KK####
...Q......
#________#
#________#
#________#
#...A..Q.#
####..####""", A='CHEST TOOL TETHER')
D.room(1, 3, """
##########
##########
#A.___....
#..___.a.#
#_____...#
#___....##
#___.b.###
####DD####""", gate='larder_sw', A='SWITCH @larder_sw', a='BUZZER', b='TENDER')
D.room(1, 4, """
####..####
####..####
#O......O#
#.a....b.#
#........#
#...A....#
#O......O#
####..####""", a='USHER', b='USHER', A='CHEST CHIP SHARP')
D.room(3, 5, """
##########
##########
#.____...#
..____Q...
..____....
#Q____.a.#
#.____...#
##########""", a='SPITTER')
D.room(4, 5, """
####..####
####DD####
#........#
D.a....d.#
D........#
#.b....c.#
#...e....#
##########""", kill=1, lock=1, a='USHER', b='TENDER', c='USHER', d='BUZZER', e='+CHEST BOLTS 12')
D.room(4, 4, """
####..####
####..####
#........#
#.P.a..P.#
#........#
#.P..b.P.#
#........#
####..####""", a='ROLLER', b='ROLLER')
D.room(4, 3, """
##########
##########
...Q.A.s.#
#________#
#________#
#________#
#......Q.#
####..####""", A='CHEST BIGKEY', s='SENTRY 1')
D.room(3, 3, """
##########
##########
...D......
##.D.A...#
##.#...BB#
####.B.BB#
##########
##########""", gate='larder_sc', A='SWITCH @larder_sc')
D.room(2, 2, """
##########
####SS####
#........#
#.R....V.#
#...A....#
#........#
#V......V#
####..####""", A='TRIG bountydoor 6')
finish(D, 1, (2, 7), (2, 2))
arena(1, """
####################
####################
##....O......O....##
##................##
##....___..___....##
##....___..___....##
##........b.......##
##................##
##................##
##....___..___....##
##....___..___....##
##................##
##O......A@......O##
#########SS#########
####################
####################""", 'BOUNTY', title='Mother Bounty', b='BOUNTY', A=['TRIG bounty1 6 ?!dead_BOUNTY', 'TRIG bounty2 99 ?dead_BOUNTY'])
for c in (1, 2, 3): conduit_links(c, 1)
