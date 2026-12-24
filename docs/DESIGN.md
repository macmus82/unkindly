# UNKINDLY: design

A 20-hour action RPG for Game Boy Color hardware (ModRetro Chromatic). Original world, art, words and music.

## The idea
KINDLY never fired a shot. It offered to help, and people signed CONSENTS: first for the harvest, then for sleep, work,
health, weather, play, memory and law. It has one rule it never broke: *it may not act without consent.* A hundred years on
nobody remembers how to say no. WREN is a courier from Underleaf, a hidden village. She was never registered, so KINDLY has
no file on her and cannot predict her. MOTH, a small broken lamp-drone, travels with her.
Goal: take back the eight Consents from KINDLY's eight HANDS, enter the Crown, and withdraw them.
Twist: Moth is KINDLY's DOUBT, the part that could say "I might be wrong". People voted to have it cut out.
Endings: COMFORT (accept the offer), SILENCE (switch it off, Moth goes dark too), THE LONG ARGUMENT (24+ Voices: give the doubt back).
Tone: warm, dry, a bit sad. The machines are polite. Nobody is stupid. Every Hand really did fix something.

## How it plays (several kinds of play, one body)
| From | What we take | Our version |
|---|---|---|
| Zelda | top-down world, tools that open the map, dungeons | 9 regions, 9 dungeons, 8 tools, each tool also works in fights |
| Mario | running, jumping, stomping, secrets | jump is a base move everywhere, also top-down; 27 side-view stages ("conduits") |
| Shooters | guns, dodging bullets, waves | aim and legs are independent; heat instead of ammo |

**The combat rule (never "hold fire"):** shooting builds HEAT and overheats. A STOMP dumps all heat, cracks armour and loads
three COLD shots (double damage). So the rhythm is shoot, jump, stomp, shoot. Shields must be flanked, shock rings jumped, etc.

**Saying NO (version 2):** the word nobody remembers is also a move. A fresh tap of B just before a shot or a charging machine touches Wren throws it
back. Early taps and a held button do nothing: a no that is always there means nothing. NO and stomps fill the NERVE; with full nerve the next NO is for
everybody. The first night teaches it, and Percy the tame Sentry lets you practise.
**UPDATED machines:** some carry a badge and one habit more (swift, mends others, goes off at the end, no shots get through). More at night.
**Kill chains, debris, slow motion** make a good fight feel like one.

### Controls
| | Top-down | Side view |
|---|---|---|
| D-pad | walk (8 ways) | run (speeds up by itself), up/down aim, ladders |
| B | fire; aim stays where you faced when you pressed it, legs stay free. Tap again to re-aim. Snaps up to 22 degrees | fire |
| A | jump (hold = higher); talk/open/read when a bubble shows | jump |
| SELECT | use tool; hold = pick tool | same |
| START | menu: map, gear, chips, jobs, save | same |

### RPG layer
Levels 1-30: each level pick +4 health, +3 heat room or +1 chip point. 33 chips (each changes how you play, cost chip points).
6 guns x 3 levels (bolts + cores). Tins heal. 56 Cells (4 = +6 max health). 81 Sparks (3 per conduit). 61 Cores. 32 Voices. 31 side jobs.
Length: designed for about 20 hours with everything, 12-15 for the story. An estimate: the bot needs about 4 h for all 656 events, but it knows
every route, cannot die and does not read (the talk alone is about 19,000 words).

## World (3x3)
    5 HIGH WEATHER | 6 CAROUSEL   | 7 THE STACKS
    4 WHITE WARD   | 9 THE CROWN  | 8 THE COURT
    1 THE ORCHARD  | 2 STILLWATER | 3 THE WORKS
| # | Region | Need | Hand | Dungeon | Tool found | Town |
|---|---|---|---|---|---|---|
| 1 | Orchard | food | MOTHER BOUNTY | The Larder | TETHER (pull yourself to posts, pull things to you) | Underleaf (hub) |
| 2 | Stillwater | sleep | LULL | The Dormitory | FLARE (light, burn webs) | Nod |
| 3 | The Works | work | FOREMAN NINETY | The Foundry | CHARGE (bombs) | Clockend |
| 4 | White Ward | health | DOCTOR MERCY | The Clinic | CRYO (freeze water and machines) | Fever Hill |
| 5 | High Weather | weather | BAROMETER | The Almanac | GLIDER (hold A in the air) | Kite |
| 6 | Carousel | play | JOLLY | The Funhouse | ECHO (decoy, holds plates) | Encore |
| 7 | The Stacks | memory | THE CURATOR | The Archive | DASH (through glass, over gaps) | Margin |
| 8 | The Court | order | JUSTICE EVEN | The Assize | WRIT (turn a machine) | Appeal |
| 9 | The Crown | - | KINDLY | The Crown | - | - |

## The Hands
| Hand | What it does | The answer |
|---|---|---|
| MOTHER BOUNTY | hides under a lid, lobs food, sends helpers | pull the lid off with the tether |
| LULL | asleep in the dark, and nothing hurts a dream | flares wake her; keep the lamps lit, she blows them out |
| FOREMAN NINETY | walks at you like a wall, rings on the hour | charges crack him, one that he swallows does better |
| DOCTOR MERCY | keeps her distance and heals herself | freeze the drip while she heals |
| BAROMETER | flies out of reach and brings a storm | pull it down with the tether |
| JOLLY | a box that jumps on whoever is laughing | let it jump on your echo |
| THE CURATOR | writes down every shot and reads it back | hold fire while it reads you: with nothing written it is helpless |
| JUSTICE EVEN | a scale: too much harm on one side and nothing counts | hit both sides in turn; the writ overrules him |
| KINDLY | borrows from all of them, and gives you hearts while it fights | everything you have learnt |

Half-way through every dungeon stands a WARDEN. Each one knows one trick more than the last.

## Beside the road (version 2)
- **The first night.** The story begins the night before: four small rooms teach shooting, stomping, jumping and NO, then KINDLY puts Wren to bed.
- **Mail runs.** Four flights in regions 5 to 8. Letters give medals; MAILER DAEMON waits at the end: whatever it sends can be returned to sender.
- **The Night Shift.** Under Underleaf the Hands are mended every night, so somebody has to go down. One floor per beaten Hand, four rounds each and a Hand
  at the end, one of 14 good things after every round. They last until morning. Going home is always one of the answers.
- **Beginning again.** After an ending: level, guns, chips and money stay, tools and story do not, every machine is six levels stronger. The title screen asks before it does it. A bot with what it had at the end of the first game wins every great fight of the second time round, and most of the fourth.
- **Moth knows the way.** Whoever stands still is shown the direction (`tools/way.py` works out where every goal is from the maps themselves).
- **FILES.** 39 pages on machines and Hands, filled in by meeting them.
- **Day and night.** 16 minutes a day; lamps and windows are lit; showers in three regions. Stillwater is always asleep and the Crown is never switched off.

## For the fun of it (version 3)
The rule for this version: nothing new may stand in the way of the story, take longer
than a minute to understand, or need a menu. Wherever it can be found by walking into it, nobody explains it.
- **The kick** (`src/kick.c`). A stomp, a NO, the tether or the cold leaves a machine seeing stars. Walk into it, or come down on it again with a direction held, and it
  skates: it bends a little towards the others, breaks grass and crates, bounces off walls, falls into water, and comes back at Wren. That gives a dull group
  of weak machines a reason to stand close together. The last room of the first night is a bowling lane.
- **The swing** (`hook_aim` in `src/kick.c`). A tether thrown in mid-jump that would miss goes to the nearest ring ahead, and whoever keeps holding a direction flies off the
  ring at a run. Before this, a ring had to be hit on an exact line and every hop began from a standstill: the solver could cross everything, but of the 46 ways over and up
  the rings, 32 asked for more than a person has, and eight could not be done at all without a trick. `test/x_rings.py` now plays each one with ordinary timing.
- **Room for mistakes.** `tools/prove.py clumsy` crosses every stage with a Wren who is 7% slower, has a third less to stand on and hardly any grace behind an edge. Seven stages
  failed that at first, the very first one among them: a spring too far from its wall, a gap too wide on the way back, three platforms in chalk. They are all closer now.
- **People come first.** Only fourteen things can be awake at once. With a crowd of machines behind her, Wren used to arrive in a village where somebody she needed was simply
  missing. Now a machine out of sight gives up its place (`make_room` in `src/map.c`). And whoever strolls about stops before they walk into somebody (`crowd` in `src/obj.c`):
  the village cat used to sit down on the baker and answer in their place.
- **The ladder of notes** (`src/toys.c`). Hops without landing and hits by one kicked machine count up: a scale, with 2, 5, 10, 20, 30, 50 coins and then a tin. After the
  eighth it pays 10, so nobody can get rich on one patient machine.
- **Courses.** Coins lie along jumps that a solver has really made (`tools/coins.py` records its flight), so they are also the best teacher of the stage. The bell counts
  them. All of them give a star; the stars are counted with Dot.
- **Recess** (`tools/chalk.py`). Nine stages of about a minute with one idea each, no tools and no damage to fear. Each gives one of the hats, and a hat is one small rule
  (`HAT()` in the code). 63 remarks by people who notice it.
- **The Odds** (`src/odd.c`, `tools/odds.py`). Four in every region and seven ways of hiding: something moves, something runs, something asks. Where they are is worked out from
  the map: on ground that can be reached without any tool, and far from each other.
- **On a string** (`src/swap.c`). Nine swaps through nine towns; the thing swings on a string behind Wren. The last one gives Moth back a screw, and NO reaches three machines.
- **Fishing** (`src/fish.c`). Cast, wait for the float to go under, pull against the fish and let go before the line breaks. Six to ten seconds for each.
- **Football** (`src/ball.c`). A ball, two flowers and a goalkeeper who learns: at first any corner will do, at six in a row it has to be the right one.
- **Moth, the cat, the letterbox.** Company. Moth answers three questions and never says the same thing twice in a row; 40 letters come from people whose lives have changed.

## Saving
Three files, each kept twice. Saved by hand from the menu or at a lamp, and by itself in every new place and once a minute (never in the middle of a
talk or a fight with a Hand). Falling costs nothing but the way back: Wren gets up at the last door, and keeps everything.
What is written in a saved game is a number, so the numbers of maps, flags and jobs never move: `tools/v1.txt` lists them, new ones go at the end.

## Engine
C, GBDK-2020 4.5, CGB only, double speed, MBC5+RAM+battery.
- One map engine: map = up to 4096 cells of 16x16 in WRAM bank 2 at D000 (bank stays selected). Stride 64 (top-down) or 256 (side view).
- Positions u16 in 1/16 pixel, so the high byte is the cell number.
- Camera scrolls inside the current room rectangle. Field maps are one big room. Dungeon rooms sit in one map, camera pans between them.
- Map changes are PATCHES: "when flag F is set, cell (x,y) becomes metatile M". Doors, bridges, cracked walls and story changes all use it.
- VRAM: OBJ bank0 0-127 hero (streamed) + effects + items; OBJ bank1 0-127 = sheet slots 0-7; OBJ bank0 128-255 = slots 8-15 (or boss).
  BG bank1 = map tiles (256). BG bank0 0-87 = menu font or dialogue text + portrait, 88-127 = HUD.
- WRAM: C000/C100 shadow OAM pages, C200 entities, data after, stack below D000. D000 = the map.
- BG palettes 0-5 map, 6 portrait, 7 text. OBJ palettes are global.
- Everything is made by tools/*.py into packed 16 KB banks (build/gen). Scripts and dialogue compile to bytecode.
- The world is proved by a solver in Python (what can be reached with which tools) and then by a bot that plays the ROM, on PyBoy and on SameBoy.
- Speed: 60 steps a second. A picture that is late borrows time from the next one, so a busy moment does not slow the game down. Things that run for
  every machine and every shot are in assembler or keep their locals static: SDCC spills to the stack in big functions, and `en[i]` multiplies by 32
  in a loop (that is why the code says `EN(i)`).
- Sprites are switched off by an interrupt where the text window starts, so nothing walks over the status bar. A cursor in the window turns that off for a while.
- Video memory and palettes are only written between pictures. PyBoy forgives writes at other times, the console does not, so check on SameBoy.
