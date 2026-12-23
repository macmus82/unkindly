"""Every kind of thing that lives on a map: numbers for the engine, names for the level files."""
ARMOR, FLY, NOHIT, OBJ, BOSS, ALLY, NOSTOMP, SHIELD = 1, 2, 4, 8, 16, 32, 64, 128
# OBJ palettes: 0 Wren (coat), 1 Wren (skin, scarf), 2 red, 3 green, 4 steel, 5 purple, 6 gold, 7 white flash
#  name      sheet      frame pal hp dmg flags          w  xp bolts
FOES = [
 ('TENDER',  'tender',  0, 3, 10, 2, 0,                 7, 3, 3),
 ('BUZZER',  'buzzer',  0, 6,  6, 2, FLY,               6, 3, 2),
 ('SENTRY',  'sentry',  0, 4, 14, 2, NOSTOMP,           7, 5, 4),
 ('USHER',   'usher',   0, 2, 16, 3, SHIELD,            7, 6, 5),
 ('ROLLER',  'roller',  0, 6, 16, 4, ARMOR,             7, 6, 5),
 ('SPITTER', 'spitter', 0, 3, 14, 3, 0,                 7, 5, 4),
 ('TICK',    'tick',    0, 2,  5, 4, 0,                 6, 3, 2),
 ('LULLER',  'luller',  0, 5, 12, 1, FLY,               7, 5, 4),
 ('WELDER',  'welder',  0, 6, 22, 3, 0,                 7, 8, 6),
 ('NURSE',   'nurse',   0, 2, 16, 2, 0,                 6, 9, 7),
 ('DOSE',    'dose',    0, 3, 14, 2, 0,                 7, 4, 3),
 ('DROP',    'dose',    2, 3,  5, 1, 0,                 5, 2, 1),
 ('BOLTER',  'bolter',  0, 4, 16, 4, FLY | NOSTOMP,     7, 8, 6),
 ('JACK',    'jack',    0, 5, 18, 3, 0,                 7, 8, 6),
 ('DOUBLE',  'double',  0, 5, 20, 3, 0,                 6, 9, 7),
 ('INDEXER', 'indexer', 0, 5, 18, 3, 0,                 7, 9, 7),
 ('GAVEL',   'gavel',   0, 6, 26, 4, ARMOR,             7, 10, 8),
 ('BAILIFF', 'bailiff', 0, 4, 40, 4, ARMOR,             7, 16, 12),
 ('GAZE',    'gaze',    0, 2, 24, 4, NOSTOMP,           7, 10, 8),
 ('HOPPER',  'hopper',  0, 3, 10, 2, 0,                 6, 4, 3),
 ('PRICKLE', 'prickle', 0, 2, 10, 3, NOSTOMP,           7, 5, 4),
 ('CANNON',  'cannon',  0, 4, 18, 2, NOSTOMP,           7, 5, 4),
 ('PISTON',  'piston',  0, 4, 99, 5, NOSTOMP,           8, 5, 0),
 ('LEAPER',  'leaper',  0, 4,  8, 3, 0,                 6, 4, 3),
 ('GULL',    'gull',    0, 4,  5, 3, FLY | NOSTOMP,     7, 4, 2),      # these three live on the mail runs
 ('DART',    'dart',    0, 2,  9, 4, FLY | NOSTOMP,     7, 6, 3),
 ('MINE',    'mine',    0, 5,  6, 3, FLY | NOSTOMP,     7, 3, 2),
 ('GLOVE',   'glove',   0, 4, 250, 3, BOSS,             8, 0, 0),      # the white gloves of KINDLY's Hands
]
BOSSES = [
 ('BOUNTY', 'b_bounty', 2, 0), ('LULL', 'b_lull', 5, 0), ('NINETY', 'b_ninety', 6, 0), ('MERCY', 'b_mercy', 2, 0),
 ('BAROM', 'b_barom', 4, 1), ('JOLLY', 'b_jolly', 5, 1), ('CURATOR', 'b_curator', 5, 1), ('EVEN', 'b_even', 6, 1), ('KINDLY', 'b_kindly', 4, 1),
 ('WARDEN', 'b_warden', 4, 0),      # the half-way guard in every dungeon; 'a' picks its habits
 ('DAEMON', 'b_daemon', 6, 2),      # MAILER DAEMON, at the end of every mail run
]
SKY = ('GULL', 'DART', 'MINE')
# objects: name, sheet ('' = always loaded, first tile given), tile or frame, palette, flags, half width
OBJS = [
 ('BOMB', '', 'T_BOMB', 4, OBJ), ('ECHO', '', 'T_ECHOS', 4, OBJ | ALLY), ('SLIDER', '', 'T_BLOCK', 4, OBJ), ('PLAT', '', 'T_PLAT', 4, OBJ), ('SHOCK', '', 'T_RING', 6, OBJ),
 ('TRIG', '', 'T_BLANKS', 4, OBJ), ('NPC', '', 'T_BLANKS', 4, OBJ), ('SIGN', '', 'T_SIGN', 6, OBJ), ('MARK', '', 'T_MARK', 2, OBJ), ('BOLT', '', 'T_BOLT', 6, OBJ),
 ('BLADE', '', 'T_BLADE', 4, OBJ), ('JET', '', 'T_BLANKS', 4, OBJ), ('DOOR', '', 'T_BLANKS', 4, OBJ), ('ZONE', '', 'T_BLANKS', 4, OBJ),
 # picked up by walking into them
 ('HEART', '', 'T_HEART', 2, OBJ), ('COIN', '', 'T_BOLTS', 6, OBJ), ('TIN', '', 'T_TIN', 4, OBJ), ('KEY', '', 'T_KEY', 6, OBJ), ('SPARK', '', 'T_SPARKI', 6, OBJ), ('CELL', '', 'T_CELL', 2, OBJ),
 ('VOICE', '', 'T_VOICE', 5, OBJ), ('CHIPI', '', 'T_CHIP', 3, OBJ), ('CORE', '', 'T_CORE', 5, OBJ), ('CONSENT', '', 'T_CONSENT', 7, OBJ), ('RELIC', '', 'T_RELIC', 6, OBJ),
 ('LETTER', 'letter', '0', 6, OBJ),
 # the toys of the side stages (video bank 1, so 8 more)
 ('JOY', '', 'T_JOY', 14, OBJ), ('PSW', '', 'T_PSW', 10, OBJ), ('BELL', '', 'T_BELL', 14, OBJ), ('ODD', '', 'T_ODD', 14, OBJ),
]
STAYS = [('CHEST', '', 'T_CHEST', 6, OBJ), ('SWITCH', '', 'T_SWITCH', 2, OBJ), ('LAMP', '', 'T_LAMP', 6, OBJ), ('PLATE', '', 'T_PLATE', 4, OBJ), ('REST', '', 'T_REST', 6, OBJ), ('TRAM', '', 'T_TRAM', 4, OBJ), ('GOAL', '', 'T_BLANKS', 4, OBJ)]
ITEM0, ITEMZ = 'HEART', 'RELIC'
NAMES = ['NONE']+[f[0] for f in FOES]+['B_'+b[0] for b in BOSSES]+[o[0] for o in OBJS]+[o[0] for o in STAYS]
E = {n: i for i, n in enumerate(NAMES)}
FIRST_STAY = E[STAYS[0][0]]
# what a chest or a script can hand over
ITEMS = ['NONE', 'KEY', 'BOLTS', 'TIN', 'CELL', 'CHIP', 'VOICE', 'CORE', 'GUN', 'TOOL', 'BIGKEY', 'SPARK', 'CONSENT', 'TINMAX', 'RELIC', 'HAT']
I = {n: i for i, n in enumerate(ITEMS)}
TOOLS = ['TETHER', 'FLARE', 'CHARGE', 'CRYO', 'GLIDE', 'ECHO', 'DASH', 'WRIT']
GUNS = ['NAIL', 'SCATTER', 'STITCH', 'LANCE', 'LOBBER', 'ARC']
# chips: id, name, cost, what it does
CHIPS = [
 ('SHARP', 'Whetstone', 2, 'Every shot hits harder.'), ('QUICK', 'Itchy Finger', 3, 'Guns fire faster.'), ('VENT', 'Tin Lungs', 2, 'Shots make less heat.'), ('COOL', 'Snowmelt', 2, 'Heat fades twice as fast.'),
 ('COLD', 'Cold Snap', 2, 'A stomp loads five cold shots, not three.'), ('BOOTS', 'Hobnails', 2, 'Stomps hit much harder.'), ('QUAKE', 'Heavy Heels', 3, 'Every stomp sends out a blast.'), ('PIERCE', 'Long Nail', 3, 'Plain shots go through.'),
 ('BURST', 'Boiling Point', 1, 'Overheating sprays hot shot all round.'), ('GLASS', 'Glass Heart', 3, 'You hit twice as hard. So does everything else.'), ('EDGE', 'Last Straw', 2, 'Much stronger when you are nearly done.'), ('SECOND', 'Second Wind', 3, 'Once per map, survive the last hit.'),
 ('PLATE', 'Kettle Lid', 2, 'Take a quarter less harm.'), ('CALM', 'Deep Breath', 1, 'Longer safety after a hit.'), ('MEND', 'Slow Mend', 3, 'You heal a little, always.'), ('LEECH', 'Fair Trade', 3, 'Stomping a machine down heals you.'),
 ('BOOTSP', 'Loose Laces', 2, 'Walk and run faster.'), ('REACH', 'Long Line', 1, 'The tether reaches further.'), ('STRIDE', 'Long Stride', 1, 'The dash goes further.'), ('BLAST', 'Big Match', 2, 'Charges have a wider blast.'),
 ('LUCK', 'Four Leaf', 1, 'More hearts and bolts turn up.'), ('MAGNET', 'Magpie', 1, 'Hearts and bolts fly to you.'), ('SCHOLAR', 'Dog Ears', 2, 'Learn more from every fight.'), ('MISER', 'Penny Jar', 1, 'Bolts are worth half as much again.'),
 ('FEAST', 'Second Helping', 1, 'Tins and hearts heal more.'), ('SCOUT', 'Moth Sense', 1, 'Moth hums near hidden things.'),
 ('BACK', 'Back Talk', 2, 'More time to say NO.'), ('VOICE', 'Raised Voice', 2, 'Every NO gives you more nerve.'),
 ('GRAZE', 'Close Shave', 1, 'Shots that only just miss you give you nerve.'), ('STEADY', 'Thick Skin', 2, 'Being hurt no longer costs you nerve.'),
 ('BEHIND', 'Second Thought', 3, 'Your gun fires backwards, too.'), ('SPLINT', 'Short Fuse', 3, 'Beaten machines go off like fireworks.'), ('OWL', 'Night Owl', 2, 'Every NO heals you a little.'),
]
NCHIPS = len(CHIPS)
