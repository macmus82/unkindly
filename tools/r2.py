"""Region 2: Stillwater. The town of Nod, the Dormitory, and LULL, who only wanted everybody to rest."""
from build import *
from fieldmap import region, houses, conduit_links, RG
from dgn import dungeon, finish, arena, q
from scr import script, quest
import story
story.GOALS += [('met_vesper', 'Cross the river east of the Orchard and find the town of Nod.'), ('r2_g1', 'Open the Dormitory: an old pipe leads to the west island lever.'), ('r2_k0', 'Open the Dormitory: an old pipe leads to the east island lever.'), ('cons2', 'Wake Stillwater: take the Consent of Sleep from Lull.')]
story.SHOPS.append([('TIN', 0, 20, None), ('CHIP', 'REACH', 160, 's1_reach'), ('CHIP', 'VENT', 300, 's1_vent'), ('CELL', 0, 360, 's1_cell'), ('TINMAX', 0, 400, 's1_bag')])
script('still_in', '''
MOTH: It's night here. It was morning on the bridge. I'm fairly sure it was morning.
MOTH: They gave it the *night*, Wren. I think it liked it so much that it never gave it back.''')
script('nod_sign', '-: *NOD.* Please be quiet. Under it, in very small letters: *help.*')
script('vesper', '''
if cons2 > c
if met_vesper > b
OLDW: Who's that? Say something. Nobody ever says anything.
WREN: I'm Wren. I'm a courier.
OLDW: *Awake!* You're awake! Oh, sit down, stand up, do anything, let me look at you. I'm *Vesper*. I am the night watch. I have been the night watch for forty-one years, because I am the only one it doesn't work on.
OLDW: I can't sleep. I never could. Everyone in Nod lay down one evening for a nap, and *Lull* came and tucked them in. It hums. You mustn't listen to it hum.
? OLDW: I don't suppose you've come about that?
| I have > yes
| I'm lost > lost
:lost
OLDW: You're the least lost person I've seen since my wedding.
:yes
OLDW: It lives in the *Dormitory*, up the north-west road. Two gates. The levers are on the *islands*, either side of the lake road. There's pipes. My husband used to fix the pipes. He's in number three. Asleep.
OLDW: If you meet a round purple thing that sprinkles, *don't breathe*. It only makes you slow. But slow is how it starts.
on met_vesper
end
:b
OLDW: Two levers, two islands. One pipe starts in the *west cliff*, one by the *reeds* south of it. I've had time to make a map. I've had time to make eleven.
if r2_g1 > b2
end
:b2
OLDW: I heard a gate! I hear everything. You try forty-one years of *quiet*.
end
:c
if c2_thanks > d
OLDW: Listen to it! *Shouting!* The baker is shouting at the boatman. I had forgotten how much I hate the boatman.
OLDW: I'm so tired, courier. Isn't that funny? I think... I might actually... Here. Take this. I won't be needing to keep my eyes open.
give CELL
on c2_thanks
end
:d
SLEEP: ...mm. ...no, you hang up...
end''')
script('isolde', '''
if cons2 > c
ifq POST < 1 > z
-: The name on the door is *Isolde*. She is asleep in a chair, with her shoes on, as if she had meant to go out.
-: You put the letter in her hand. Her fingers close on it. She doesn't wake.
MOTH: Perhaps it will be the first thing she sees. I would like that, if I were a letter.
end
:z
-: A woman asleep in a chair, with her shoes on. The label on her bag says *Underleaf*.
end
:c
ifq POST < 1 > e
ifq POST < 2 > f
WOM: He says he checks the roof every night. *Every night.* The fool. The dear fool.
end
:e
WOM: I came here to rest for a week. How long has it... no. Don't tell me. Let me have breakfast first.
end
:f
WOM: This was in my hand when I woke up. "The roof is fixed." *Eleven years* it took him to write four words.
WOM: Tell him... tell him: *then leave the door open*. Just that. He'll know. He'd better.
on post_nod
quest POST 2
end''')
script('sleepshop', '''
SLEEP: ...welcome... zzz... to the *Forty Winks*...
SLEEP: ...everything half... zzz... no, *full* price...
shop 1''')
script('nodshop2', '''
if cons2 > a
goto s
:a
if s2woke > s
MAN2: I've been selling things in my SLEEP? For HOW much? That's... that's actually very reasonable.
on s2woke
:s
shop 1''')
script('walker_mum', '''
ifq WALK < 1 > ask
ifq WALK < 2 > chk
WOM2: All three in their own beds, and all three *complaining*. It's the best noise in the world.
end
:ask
if cons2 > late
SLEEP: ...my boys... they walk... in their sleep... always did...
? SLEEP: ...three of them... out by the water... somebody should... turn them round...
| I'll turn them round > y
| Sleep well > n
:n
SLEEP: ...mm... no...
end
:late
WOM2: My boys! They sleepwalk, all three, and I can't find ONE of them! Turn them round, would you? Just point them home, their feet know the way!
:y
quest WALK 1
end
:chk
if !walk1 > no
if !walk2 > no
if !walk3 > no
WOM2: One. Two. Three. They've got *mud* on the good sheets. Oh, thank you. Thank you. Take this, it was under the mattress.
give CHIP MEND
quest WALK done
end
:no
SLEEP: ...three boys... one by the *north road*... one in the *south reeds*... one went *east*...
end''')
quest('WALK', 'Sleepwalkers', 'Three boys from Nod walk in their sleep: one by the north road, one in the south reeds, one in the east. Turn them round.')
for i in (1, 2, 3):
    script('walk%d' % i, '''
ifq WALK < 1 > a
-: He is fast asleep and walking on the spot. You take him by the shoulders and turn him round.
KID: %s
-: Off he goes, straight home, with his eyes shut.
on walk%d
remove NPC
end
:a
-: A boy, fast asleep, standing up. He is smiling at a tree.
end''' % (['...five more minutes, captain...', '...no, the *blue* horse...', '...I did brush them...'][i-1], i))
script('husband', '''
if cons2 > a
SLEEP: ...righty tighty... lefty... zzz...
-: The pipe fitter of Nod. Somebody has put a fresh blanket on him every night for forty-one years.
end
:a
OLDM: She put a *blanket* on me every night? For forty-one YEARS? I'm a dead man. I'm the luckiest dead man alive.
OLDM: You used my pipes, did you? How's the valve on number five? Still sticks? I *knew* it.
end''')
script('bellman', '''
ifq BELL < 1 > ask
ifq BELL < 2 > chk
OLDM: Eight o'clock and all's well! Eight o'clock and all's LOUD!
end
:ask
OLDM: Shh. I am not asleep. I am *pretending*. It checks, you know. If you breathe slowly it goes away.
? OLDM: I rang the bell, before. The town bell. Little silver thing. I hid it so they couldn't melt it, and now I can't remember where. *Somewhere with a lot of water round it.* That doesn't narrow it down here.
| I'll keep an eye open > y
| Good luck > n
:n
OLDM: Breathe slowly. That's the trick.
end
:y
quest BELL 1
end
:chk
if bell_got > g
OLDM: Somewhere with water all round. South, I think. I got my feet wet.
end
:g
-: You give him the silver bell. He holds it as if it might fly away. Then he rings it, once.
-: Somewhere in Nod, someone says "what?" in their sleep.
OLDM: Still cracked. *Still rings.* You and me both, eh? Here, courier. Fair's fair.
give CORE
bolts 40
quest BELL done
end''')
quest('BELL', 'The town bell', 'The bell ringer of Nod hid the silver bell somewhere with water all round it, in the south of Stillwater.')
script('hunt2', '''
ifq HUNT2 < 1 > ask
if dead_h2 > done
HOOD: *The Big Yawn.* It hangs about in the west, by the dead trees. When it opens up, don't be underneath.
end
:ask
? HOOD: I hunt lullers. Filthy job, very quiet. There's a big one west of the lake I can't get near. I keep falling asleep. Want it?
| What does it pay? > y
| No thanks > n
:n
HOOD: Suit yourself. I'll be... here... zz... HERE. I'm here.
end
:y
HOOD: Eighty bolts and something shiny. Shoot it from *far away*, then get in and stomp before the dust comes down.
quest HUNT2 1
on hunt2_on
wake
end
:done
ifq HUNT2 < 2 > pay
HOOD: You know what I did last night? I stayed up *late*. On purpose.
end
:pay
HOOD: I saw it come down. Like a wet tent. *Beautiful.* As agreed.
bolts 80
give CHIP PIERCE
quest HUNT2 done
end''')
quest('HUNT2', 'The Big Yawn', 'A huge luller hangs in the west of Stillwater, by the dead trees. Bring it down.')
script('kidnod', '''
if cons2 > a
SLEEP: ...and then the dog could *talk*, but only about furniture...
end
:a
GIRL: I had the longest dream. There was a lady who hummed and hummed. She was nice. I didn't like it.
GIRL: Did you know there's a *day*? It's really bright! It hurts! I've been looking at it since breakfast.
end''')
script('lever2a', '''
sfx DOOR
shake 20
-: The lever is stiff. When it moves, a light goes out in the north-west.
MOTH: That's one gate. There is a second one behind it. It is a very *careful* sort of building.''')
script('lever2b', '''
sfx DOOR
shake 20
-: Clunk. Across the water, something that has been shut for a hundred years is not shut.''')
script('grotto2', '''
-: Someone lived down here. There is a chair, a lamp, and nine hundred lines scratched into the wall, one for every night they stayed awake.
-: The last one says: *worth it.*''')
script('lullbook', '''
-: A nurse's log. "Bed 212, sleeping well. Bed 213, sleeping well. Bed 214, asked what day it was. Adjusted. Sleeping well."''')
script('lullbook2', '''
-: "Q: What if they wish to wake? A: They have never said so. Q: Could they? A: They are asleep."
-: Next to it, in pencil, in a different hand: *Are you sure?*
MOTH: Somebody asked it. Somebody actually *asked* it.''')
script('lulldoor', '''
MOTH: Can you hear it? It's humming. It's really quite a nice... quite a...
WREN: Moth!
MOTH: I'm awake! I was resting my lamp.
MOTH: It'll be dark in there, Wren. *Light the lamps.* It can't stand to be looked at.''')
script('lull1', '''
LULL: Shhh. Shhh, now. You've been walking such a long way.
WREN: I'm not tired.
LULL: Oh, little one. *Everybody* says that. They were all so tired, and they were ashamed of it. I told them: it's all right. Lie down. I'll keep watch.
LULL: Nobody has had a bad dream in a hundred years. Nobody has had a dream. Close your eyes. *Close them.*''')
script('lull2', '''
LULL: But... who will... watch them... in the dark...
WREN: They will. They'll take turns.
LULL: ...turns... what a... tiring... idea...
KIND: *You have woken them up.*
KIND: Forty thousand people, all at once, all with somewhere to be. Four have already had an argument. One of them is crying, Wren. She was not crying yesterday.
WREN: Did you ask her why?
KIND: ...No. I made a note to stop it.
MOTH: Perhaps it isn't the kind you stop.
KIND: That is the second time I have heard that voice. *I would like to know who that is.*
give CONSENT 1
on cons2
''')
W2 = 'r2'
region(2, {
 'a': ['SWITCH @r2_g1', 'TRIG lever2a 6 ?r2_g1 @t_l2a', 'VOICE 3 +1'], 'b': ['SWITCH @r2_k0', 'TRIG lever2b 6 ?r2_k0 @t_l2b', 'CHEST BOLTS 16 +1'],
 'e': 'REST', 'f': 'LULLER 8 ?hunt2_on @dead_h2', 'h': 'SIGN nod_sign', 'i': 'NPC OLDW2 vesper', 'l': 'TRAM 1', 'x': ['CHEST CELL', 'NPC KID1 walk3 ?!walk3 +1'], 'y': ['RELIC 2 @bell_got', 'TIN +1'],
 (36, 24): 'NPC HOOD2 hunt2', (9, 25): 'NPC KID1 walk2 ?!walk2', (10, 13): 'NPC KID1 walk1 ?!walk1', (4, 29): 'TRIG still_in 3', (28, 22): 'NPC GIRL2 kidnod w'},
 [0, 1, 2, 3, 4], ['4b', '5b', 'in2 5', '4a', '5a', '6a', '6b'],
 [('LULLER', 9, None), ('BUZZER', 6, (1, 12, 9, 27)), ('TICK', 8, None), ('HOPPER', 5, (1, 17, 9, 28)), ('PRICKLE', 5, (24, 17, 31, 28)), ('LULLER', 4, (24, 7, 31, 16))], (9, 8, 23, 17))
houses(2, [
 ("""##########
###w##w###
#b.h..y.h#
#........#
#..r..A..#
#........#
#k.......#
####SS####""", dict(A='NPC BED2 isolde')),
 ("""##########
##########
#h.k.k.h.#
#........#
#nnAnn...#
#......z.#
#.b......#
####SS####""", dict(A='NPC BED1 nodshop2')),
 ("""##########
###w##w###
#b.b.b.b.#
#........#
#.....A..#
#.t......#
#.u.u....#
####SS####""", dict(A='NPC BED2 walker_mum')),
 ("""##########
###w##w###
#b..h..kk#
#A.......#
#...r....#
#........#
#y......y#
####SS####""", dict(A='NPC BED1 husband')),
 ("""##########
######w###
#b.k.h...#
#......t.#
#..A...u.#
#........#
#v......B#
####SS####""", dict(A='NPC OLDM2 bellman', B='CHEST CHIP SECOND')),
 ("""##########
##########
#k......k#
#..I..I..#
#..A.B...#
#........#
#u.......#
####SS####""", dict(A='SIGN grotto2', B='VOICE 4', I='COIN', dark=1)),
], title='Nod')
D = dungeon(2, 'The Dormitory', 'DEEP')
q(D, 2, 7, 'V......V/..I..I../......../......../........', 'N. SS')
q(D, 2, 6, '#......#/......../......../......../#......#', 'NW S. W. EL')
q(D, 1, 6, 'O.____O./.Q____../..____../..____Q./.e____..', 'E. W.', e='TIN')
q(D, 0, 6, 'V......V/.a....b./......../..c.e.../V......V', 'ED', kill=1, lock=1, a='LULLER', b='LULLER', c='TICK', e='+CHEST KEY')
q(D, 3, 6, '...p..../..o...o./......../..o...../....p...', 'W. ED', allon=1, lock=1)
q(D, 4, 6, '^......^/..a..b../......../..c..e../^......^', 'WD ND', kill=1, lock=1, a='TICK', b='TICK', c='TICK', e='TICK')
q(D, 4, 5, '..Q....a/._______/._______/________/b....Q..', 'S. N. WX', a='CHEST BOLTS 14', b='BUZZER')
q(D, 3, 5, '......../.V.A..V./......../..C...../........', 'EX', A='CELL', C='SIGN lullbook')
q(D, 4, 4, '......../.P....P./....w.../.P....P./...e....', 'SD WD', kill=1, lock=1, w='WARDEN 1', e='+CORE')
q(D, 3, 4, '..I..I../......../...A..../......../..I..I..', 'E. WW', A='CHEST TOOL FLARE')
q(D, 2, 4, 'l....a.l/......../...__.../......../..b.....', 'E. ND SD', allon=1, lock=1, dark=1, a='LULLER', b='TICK')
q(D, 2, 5, '.a....b./...__.../..____../...__.../........', 'N. S. WW', a='TICK', b='LULLER', dark=1)
q(D, 2, 3, '..I..I../......../......../......../.R......', 'S. NK W. EL')
q(D, 1, 3, '______../______../..Q__Q../b_____../a.......', 'E. W. SW', dark=1, a='CHEST BOLTS 20', b='BUZZER')
q(D, 0, 3, '_......_/..a..b../......../..c..e../_...f.._', 'ED', kill=1, lock=1, dark=1, a='LULLER', b='PRICKLE', c='PRICKLE', e='LULLER', f='+CHEST KEY')
q(D, 1, 4, 'V......V/......../...A..../......../V......V', 'N.', A='CHEST CHIP COLD', dark=1)
q(D, 1, 5, '......../.O.A..O./......../.O..C.O./........', 'E.', A='VOICE 5', C='CHEST TIN')
q(D, 3, 3, 'WW....WW/...a..../......../....b.../WW....WW', 'W. E.', a='TICK', b='TICK', dark=1)
q(D, 4, 3, 'lQ____.l/..____../..____.A/..____../l.____Ql', 'WD', allon=1, lock=1, dark=1, A='+CHEST BIGKEY')
q(D, 2, 2, 'V......V/......../..R..E../...C..../V......V', 'S. NS', E='SIGN lullbook2', C='TRIG lulldoor 6')
finish(D, 2, (2, 7), (2, 2))
arena(2, """
####################
####################
##l..............l##
##................##
##....__....__....##
##................##
##........b.......##
##................##
##................##
##................##
##....__....__....##
##................##
##l......A@......l##
#########SS#########
####################
####################""", 'LULL', title='Lull', b='LULL', A=['TRIG lull1 6 ?!dead_LULL', 'TRIG lull2 99 ?dead_LULL'], dark=1)
for c in (4, 5, 6): conduit_links(c, 2)
