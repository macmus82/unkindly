# UNKINDLY

An action RPG for the ModRetro Chromatic and other Game Boy Color hardware. The AI took over a hundred years ago. It never fired a shot: it
offered to help, and people kept saying yes.

**Play it:** open [`dist/Unkindly.gbc`](dist/Unkindly.gbc) (2 MB, MBC5, battery save, Color only) in a Game Boy Color emulator, or put it on a
flash cartridge.

![Screenshots](docs/screens.png)

[Gameplay video with sound](docs/gameplay.mp4)

A test bot has played this exact version from the first night to the last question: in one go in PyBoy, and in four parts in the more accurate
SameBoy. It has **not been tried on real hardware yet**.

## The story

KINDLY may not act without consent, and it has never broken that rule. It did not need to. People signed for the harvest, then for sleep, work,
health, weather, play, memory and law, and nobody alive remembers how to say no. You are WREN, a courier from a hidden village. You were never
registered, so KINDLY cannot predict you. Take the eight Consents back from its eight Hands, then climb the Crown and withdraw them.
What you do along the way decides which of three endings you can reach.

## Kinds of play

- **Exploring**, as in the top-down Zelda games: nine regions, nine dungeons, and eight tools that open up the world. Every tool also works in a fight.
- **Running and jumping**, as in Mario: 27 side-view stages with three hidden sparks each. Jumping and stomping work everywhere, also from above.
- **Shooting**: six guns with three levels each. Your legs and your aim are separate, and guns run on heat, not ammunition.
- **Flying**: four mail runs on the kite, over the weather, over the fair, among the shelves, and one that goes much too fast. Catch letters, keep away
  from gulls, darts and balloons, and meet the MAILER DAEMON at the end.
- **The Night Shift**: a lift under Underleaf goes down to where KINDLY mends its Hands every night. Eight floors, rounds that get harder, one good
  thing to pick after each. You can go home after any round, and falling costs you nothing.

## Things that are only there because they are fun

New in version 3. Hardly any of it is needed to finish the story, and very little stops you to explain it: walk into things and see.

- **The kick.** Stomp on a machine and it sees stars. Walk into it, or stomp again with a direction held, and it skates off into all the others.
  Three in one go is a STRIKE. It bounces back, so be ready: kick it again, or tell it NO. Every hop and every kick in a row plays a higher note
  and pays more, and the eighth is worth a tin.
- **Coins, bells and stars.** Every side-view stage is a course now: coins along every jump, a button that turns bricks into coins for ten seconds, a star that
  makes Wren unstoppable, and a bell at the end.
- **Recess.** Dot draws in chalk, and you can walk into her drawings: nine small worlds with one good idea each. Every one of them ends with a hat.
  A paper hat throws you higher, bunny ears make you fast, a frog called Gerald sits on your head and has opinions. People notice what you are wearing.
- **The Odds.** Thirty-six small household machines that KINDLY forgot to write down. They hide in seven different ways, and they move in with you.
- **On a string.** A farmer gives you a turnip. Somebody else wants a turnip. Nine swaps later you have something that nobody else has.
- **Fishing.** Nine places and ten fish, and only some of the places are water.
- **Football.** There is a ball on the village green. It used to be a bomb.
- **Post.** People you have helped write to you. The letterbox is by your door.
- **Moth.** Press A on the map to talk. Moth knows where somebody is hiding, or has been thinking about soup.
- **The cat** can be stroked.

## Controls

| Input | What happens |
|---|---|
| D-pad | Walk; run in the side view |
| Hold B | Fire. The gun keeps pointing where you faced when you pressed, so you can walk one way and shoot another. Tap again to aim again. |
| Tap B at the last moment | Say **NO**: a shot goes back where it came from, a machine that charges at you is stopped |
| A | Jump, higher if you hold it. Next to a person, chest or sign: talk, open, read |
| Walk into a machine that sees stars | Kick it |
| SELECT | Use the tool in your hand. Hold it to pick another tool, or a tin to eat |
| START | Map (A there: talk to Moth), gear, chips, jobs, files on every machine, save |
| Nothing | Stand still in the open for a moment, and Moth shows you which way to go |

## Why holding B is not enough

- Firing builds heat, and a hot gun locks up. A **stomp** dumps all the heat, cracks armour and loads three cold shots that hit twice as hard. The
  rhythm is shoot, jump, stomp, shoot.
- Saying **NO** at the right moment beats shooting. It fills your nerve, and with full nerve the next NO is for everybody on the screen.
- Machines with a badge have been UPDATED: they are faster, mend others, go off at the end, or let no shots through. Expect more of them at night.
- Shields have to be passed, armour has to be cracked, and rings along the ground have to be jumped.
- Every Hand has its own answer. Bounty hides under a lid that only the tether pulls off. Lull can't be hurt while she sleeps, so keep the lamps lit.
  The Curator writes down every shot you fire and reads it back to you, unless you give it nothing to write.

## What is in it

| | |
|---|---|
| World | 9 regions, 9 towns, 9 dungeons with 184 rooms, 27 side-view stages, 9 worlds in chalk, 4 mail runs, 8 floors of the Night Shift. Day, night and rain; painted distances that move more slowly than the ground |
| Fights | 27 kinds of machines, a guard half-way through every dungeon, MAILER DAEMON, 8 Hands, KINDLY |
| Growing | 30 levels (pick health, heat or chip points each time), 33 chips, 6 guns with 3 levels, 8 tools |
| Finding | 56 cells, 61 cores, 81 sparks, 32 voices, 31 side jobs, 36 Odds, 36 stars, 10 hats, 10 fish, 40 letters |
| Talking | About 19,000 words, all in the game's own voice |
| Sound | 24 songs, 85 sound effects |
| Endings | 3. The best one needs at least 24 voices. After any of them you can begin again with what Wren has learnt, against stronger machines |

**How long is it?** It was designed for about 20 hours with everything, and about 12 to 15 for the story. That is an estimate: no person has
played it through yet. The bot does everything in about four hours, but it knows every route, can't die, and doesn't read or look around.

## Saving

There are three files. The game saves by itself when you enter a new place and once a minute, and whenever you like from START. Every file is kept
twice, so switching off in the middle of a save is safe. If you fall, you get up at the last door you came through and keep everything. For less
harm from hits, turn on GENTLE MODE on the last page of the START menu. Games saved in version 1 or 2 go on in version 3.

## Building

    ./build.sh release    everything, with the thorough optimiser, in under a minute; use this one to play
    ./build.sh            quick optimiser
    ./build.sh code       skips the pictures, maps, words and music

It needs Python with numpy and pillow, and GBDK-2020 4.5; by default it uses the copy installed by the ModRetro Chromatic plugin (`GBDK_HOME`
overrides that).

| Folder | Contents |
|---|---|
| `src/` | The game, in C |
| `tools/` | Scripts that draw all pictures, build the world, compile the words and the music, and check that everything can be reached |
| `test/` | A bot that plays the whole game, and the other tests |
| `docs/` | [The design](docs/DESIGN.md), pictures and the video |

| Test | What it does |
|---|---|
| `tools/reach.py`, `tools/prove.py`, `tools/lint.py` | Everything can be reached in some order, every stage can be crossed, every text fits |
| `test/play.py OUTDIR` | Plays the game from start to end: 656 things to do |
| `test/play_hw.py OUTDIR` | The same on the accurate SameBoy core |
| `test/fight.py REGION` | Fights a Hand with ordinary gear |
| `test/realfight.py OUTDIR 1 2 ...` | The same with exactly what the bot had collected by then in a whole playthrough. Add `again1` to `again3` for the second to fourth time round |
| `test/quick.sh` | Every short test, eight at a time, in about ten minutes |
| `test/no.py`, `x_first.py`, `x_way.py`, `x_fly.py`, `x_night.py`, `x_again.py`, `x_air.py`, `x_small.py` | Saying NO, the first night, whether Moth knows the way to every goal, the mail runs, the Night Shift, beginning again, day and night and rain, and a dozen small rules that are easy to break |
| `test/x_rings.py` | Every ring, both ways, with the timing of an ordinary person: a solver calls things possible that nobody would manage |
| `test/x_crowd.py` | Villagers on a stroll never walk into each other and never wander off, and nobody is missing because of too many machines |
| `tools/prove.py clumsy` | Every side stage once more, both ways, by a Wren who is slower than the real one and has less to stand on |
| `test/x_kick.py`, `x_coins.py`, `x_chalk.py`, `x_hats.py`, `x_odds.py`, `x_post.py`, `x_swap.py`, `x_fish.py`, `x_ball.py` | Everything that is new in version 3: the kick, the courses, the chalk worlds, the hats, every Odd, every letter, the swaps, every fish, football and Moth |
| `test/stack.py` | How much memory is left when the game is at its busiest |
| `test/menus.py`, `death.py`, `autosave.py`, `aftertalk.py`, `afterboss.py`, `endings.py` | Menus and shops, falling, saving, the talk after each great fight, switching off right after a victory, the endings |
| `test/speed.py`, `hw.py`, `profile.py` | Slow places, differences between the emulators, where the time goes |
| `test/film.py`, `test/audio.py` | Films real play with sound, records every song |

The tests run on PyBoy. Those that use SameBoy need its core as a library: `test/sameboy_core/build.sh <SameBoy checkout>` builds it and prints
the two variables to set (`SAMEBOY_LIB`, `SAMEBOY_BOOT`).

## Credits

Inspired by The Legend of Zelda, Super Mario and twin-stick shooters. The world, art, words and music were made for this game; all pictures and
music are generated by the scripts in `tools/`. Built with [GBDK-2020](https://github.com/gbdk-2020/gbdk-2020).
