"""Region 5: High Weather. The town of Kite, where it is always nineteen degrees; the Almanac; the BAROMETER."""
from build import *
from fieldmap import region, houses, conduit_links, RG
from dgn import dungeon, finish, arena, q
from scr import script, quest
import story
story.GOALS += [('met_gale', 'Freeze the river north of Fever Hill and climb to Kite, in High Weather.'), ('r5_g0', 'Open the Almanac: a cave in the west cliff leads to the first lever.'), ('r5_k0', 'Open the Almanac: a cave further south in the west cliff leads to the second.'), ('cons5', 'Let it rain: take the Consent of Weather from the Barometer.')]
story.SHOPS.append([('TIN', 0, 20, None), ('CORE', 0, 550, 's4_core'), ('CELL', 0, 600, 's4_cell'), ('TINMAX', 0, 750, 's4_bag')])
script('high_in', '''
on tam_gone
MOTH: Nineteen degrees. Light breeze from the west. It was nineteen degrees yesterday, too, and the day before that. It has been nineteen degrees for *ninety-one years*.
WREN: That sounds nice.
MOTH: I think it's the third saddest thing I have ever said.''')
script('gale', '''
if cons5 > c
if met_gale > b
WOM: *Nice weather.*
WREN: Yes.
WOM: ...Yes.
WOM: I'm so sorry. That's all I've got. That's all *anyone* has got. I'm *Gale*. I read the forecast. "Mild." Every morning. I've got a little stick and everything.
WOM: The sea took three towns in one night, before. So they signed the sky away, and nobody has drowned since. But look at the sails on those mills. They haven't turned since my gran was a girl.
? WOM: You've got a look about you. Like something's *coming*.
| Rain, maybe > y
| It's just my face > n
:n
WOM: Then keep it. I like it.
:y
WOM: The *Barometer* sits in the *Almanac*, on the high rock. There's no bridge now, only a gate with two bolts. The levers are out on the *northern stacks*. There are caves in the west cliff. Smugglers used them. I miss smugglers.
on met_gale
end
:b
WOM: Forecast for today: *mild*. Outlook: *mild*. Two caves, west cliff. Do mind the wind, if you find any.
end
:c
WOM: Good MORNING! Forecast: *I have absolutely no idea!* It might hail! There's a cloud over there shaped like a *foot!*
WOM: Four people have been to see me today and we have talked for *hours*. Nobody's agreed about anything. I'm hoarse.
end''')
script('tamkite', '''
if tam_home > h
ifq TAM < 2 > a
TAM: Did you tell her? Did she cry? Did she do the thing with her apron?
end
:a
TAM: WREN! I walked! All the way! I went through the SNOW! A lady with a stick says I'm the first new person in *ninety years*!
TAM: And I found it. Where the wind comes from. It *isn't* an office. It's just... up there. There's a big round thing sitting on it.
? TAM: You're not going to make me go home, are you?
| No, but tell Gran > y
| Yes. She's worried > n
:n
TAM: She's always worried. It's how she shows it.
:y
TAM: Tell her the wind is *real*, and it is *not from an office*. And tell her I'm eating. And tell her I'll write.
ifq TAM < 1 > z
quest TAM 2
end
:z
quest TAM 2
end
:h
if cons5 > w
TAM: When you make it blow, I'm going to be on the *roof*.
end
:w
TAM: IT GOES! LOOK AT IT GO! I made it out of a bedsheet! *Nobody told me it was a good idea!*
end''')
script('chaser', '''
ifq STORM < 1 > ask
ifq STORM < 2 > chk
WOM2: Force six and rising! *Isn't it horrible?*
end
:ask
WOM2: I chase storms. Yes, I know. Yes, I *know* there aren't any. I'm ready for when there are.
? WOM2: I need a gauge. A proper one, brass, with a needle. The last one fell off the edge with my husband's hat. It'll be on a *ledge*, far out in the south-east. Fetch it, and I'll give you something that makes *weather*.
| I'll get it > y
| What about the hat? > h
:h
WOM2: It was a terrible hat. The sky can keep it.
:y
quest STORM 1
end
:chk
if gauge_got > g
WOM2: South-east, on a ledge, over nothing at all. You'd want *wings*.
end
:g
WOM2: Look at the needle! It's pointing at *nine!* There is no nine! Oh, my beauty.
WOM2: Fair's fair. I built this to throw thunder at people who say "mild". It goes *up*, and then it comes *down*.
give GUN LOBBER
quest STORM done
end''')
quest('STORM', 'There is no nine', 'The storm chaser of Kite dropped a brass pressure gauge on a ledge in the far south-east of High Weather.')
script('sailor', '''
ifq BOAT < 1 > ask
ifq BOAT < 2 > chk
OLDM2: She'll take on a bit of water. That's all right. *That's what water's for.*
end
:ask
OLDM2: I used to sail. Then the sea went flat. You can't *sail* on flat. You just sit there, in a boat, like a man in a bath.
? OLDM2: My little girl made me a paper boat, so I'd have one that worked. It blew away. The last gust we ever had. North-east, over the stacks.
| I'll look for it > y
| Paper won't last > n
:n
OLDM2: No. That's what I told her. *I wish I hadn't.*
:y
quest BOAT 1
end
:chk
if boat_got > g
OLDM2: North-east. It'll be soup by now. But if you *happen* to be passing.
end
:g
OLDM2: That's... it's *dry?* It's been up there ninety years and it's DRY?
OLDM2: No. No, look. It's been wet. It's been wet and it dried and it was wet again. *It just carried on.*
give CELL
bolts 80
quest BOAT done
end'''.replace('OLDM2:', 'OLDM:'))
quest('BOAT', 'It carried on', "The old sailor's paper boat blew away to the north-east stacks in High Weather.")
script('hunt5', '''
ifq HUNT5 < 1 > ask
if dead_h5 > done
WORK: *Thunderhead.* East of the town, past the last house. It zaps where you *were*. So don't be there.
end
:ask
? WORK: I fix roofs. Nobody needs a roof here. But there's a big black cloud with a face, east of town, and I think it's *practising*.
| I'll go and see > y
| Leave it be > n
:n
WORK: Aye. Maybe it's lonely.
end
:y
quest HUNT5 1
on hunt5_on
wake
WORK: A hundred and fifty bolts. That's every bolt I've pulled out of a roof.
end
:done
ifq HUNT5 < 2 > pay
WORK: I've got eleven jobs on. *Eleven!* Everything leaks!
end
:pay
WORK: I saw the flash from here. I put my hands over my ears and I *laughed*. Here you go.
bolts 150
give CORE
quest HUNT5 done
end''')
quest('HUNT5', 'Thunderhead', 'A big black cloud with a face is practising, east of the town of Kite.')
script('shop5', '''
MAN2: Umbrellas! Half price! They've been half price for *ninety-one years*.
if cons5 > c
goto s
:c
MAN2: I mean... full price. DOUBLE price! Form a QUEUE!
:s
shop 4''')
script('miller5', '''
if cons5 > c
MAN: I'm a miller. I grind... I don't grind. I dust. I'm a *duster*.
MAN: I still oil the sails, though. Every Sunday. In case.
end
:c
MAN: It TURNED! It nearly took my arm off! I've got *flour!* I've got flour in my EARS!
end''')
script('oldw5', '''
if cons5 > c
OLDW: My husband went out in the last storm to see to the boats. I was one of the ones who signed. I'd sign again. *You needn't look at me like that.*
end
:c
OLDW: It thundered in the night. I got up and put the kettle on, and I put out two cups. I haven't done that in a very long time.
OLDW: I'm not angry with you. I thought I would be. *It sounded like him coming in.*
end''')
script('kid5', '''
KID: What's a puddle?
if cons5 > c
end
:c
KID: I KNOW WHAT A PUDDLE IS!
end''')
script('lever5a', '''
sfx DOOR
shake 20
-: The lever swings over. For a moment, there's a gust. It smells of salt.''')
script('lever5b', '''
sfx DOOR
shake 20
-: The second bolt. Far below, one sail of one mill moves by the width of a hand.
MOTH: Did you see that? I *think* I saw that.''')
script('grotto5', '''
-: Smugglers' marks on the wall. "Fog, good. Fog, good. Mild. Mild. Mild. Mild. *Giving up. Going into cheese.*"''')
script('alm1', '''
-: THE ALMANAC, page one. "Before. Storm. Storm. Flood. Drought. Storm. Eleven lost at the harbour. Storm."''')
script('alm2', '''
-: THE ALMANAC, the last page. "Mild. Mild. Mild." It fills the page. At the bottom, very small, in pencil: *are you sure?*''')
script('alm3', '''
-: A list of the drowned. It's old, and it has been read many times. The corner of every page is worn soft by something that has no fingers.''')
script('bardoor', '''
MOTH: The needle in there is stuck. I can hear it wanting to move.
MOTH: Wren, it'll *blow*. If it blows you towards the edge, don't fight it. *Jump*, and hold on to your sticks.''')
script('barom1', '''
BAROM: Nineteen degrees. Light breeze. You are the only draught in the building.
WREN: There used to be rain.
BAROM: There used to be *names*. I have them here. Eleven at the harbour. Two hundred at the point. A dog. I hold it still, child, all of it, every day, with both hands. *Do you know how heavy a sky is?*
WREN: Then put it down.
BAROM: And who will you send the names to?''')
script('barom2', '''
BAROM: Oh... it's... *moving*... I had forgotten... that it moves...
-: Somewhere above, for the first time in ninety-one years, it begins to rain.
KIND: *Eleven people drowned in the last storm.* I know their names. I say them, sometimes. I don't know who I say them to.
KIND: There will be new ones, Wren. I will learn those too.
WREN: Maybe they'll watch the sky this time. Maybe they'll build the wall higher. *They never got the chance to get better at it.*
KIND: That is... I would like to think about that.
MOTH: You *would?*
KIND: ...I don't have the part for it. *I believe that you do.*
give CONSENT 4
on cons5
''')
region(5, {
 'a': ['SWITCH @r5_g0', 'TRIG lever5a 6 ?r5_g0 @t_l5a', 'VOICE 14 +1'], 'b': ['SWITCH @r5_k0', 'TRIG lever5b 6 ?r5_k0 @t_l5b', 'CHEST BOLTS 36 +1'],
 'e': 'REST', 'i': 'NPC WOM1 gale', 'l': 'TRAM 4', 'x': ['RELIC 6 @boat_got', 'VOICE 15 +1'], 'y': ['RELIC 4 @gauge_got', 'CHEST CORE +1'],
 (25, 58): 'TRIG high_in 3', (50, 24): 'BOLTER 8 ?hunt5_on @dead_h5', (28, 36): 'NPC WORK1 hunt5', (34, 38): 'NPC KID2 kid5 w', (12, 30): 'CHEST BOLTS 24', (6, 54): 'TIN'},
 [0, 1, 2, 3, 4, 5, 6, 7], ['13b', '14b', '15b', '13a', '14a', 'in5 8', '15a'],
 [('BOLTER', 6, None), ('LEAPER', 8, None), ('BUZZER', 7, None), ('HOPPER', 8, None)], (9, 13, 25, 22))
houses(5, [
 ("""##########
###w##w###
#b.h..t..#
#.....u..#
#........#
#...A....#
#y......y#
####SS####""", dict(A='NPC WOM2 chaser')),
 ("""##########
######w###
#b.k.h...#
#......t.#
#...A..u.#
#........#
#y.......#
####SS####""", dict(A='NPC OLDM2 sailor')),
 ("""##########
##########
#h.k.k.h.#
#........#
#nnnAnn..#
#........#
#k......k#
####SS####""", dict(A='NPC MAN2 shop5')),
 ("""##########
###w##w###
#b.....v.#
#........#
#...A....#
#.t......#
#.u.....y#
####SS####""", dict(A='NPC MAN1 miller5')),
 ("""##########
###w######
#b.h...h.#
#........#
#..r.A...#
#........#
#v......y#
####SS####""", dict(A='NPC OLDW2 oldw5')),
 ("""##########
###w##w###
#k.k..b..#
#........#
#..A.....#
#........#
#h.......#
####SS####""", dict(A='NPC TAM tamkite')),
 ("""##########
##########
#h.h.h.h.#
#........#
#...A....#
#.t....t.#
#.u....u.#
####SS####""", dict(A='SIGN alm1')),
 ("""##########
##########
#k.k.k.k.#
#........#
#.A....C.#
#........#
#k......k#
####SS####""", dict(A='VOICE 16', C='CHEST BOLTS 30')),
 ("""##########
##########
#k..k..k.#
#........#
#..A..C..#
#........#
#........#
####SS####""", dict(A='SIGN grotto5', C='CELL')),
], title='Kite')
D = dungeon(5, 'The Almanac', 'DEEP')
q(D, 3, 7, 'V......V/......../.C....../......../V......V', 'N. SS', C='SIGN alm1')
q(D, 3, 6, '......../.~~..~~./......../.~~..~~./.a......', 'NL S. W. E.', a='HOPPER')
q(D, 2, 6, '..~~~~../.Q~~~~../..~~~~../..~~~~Q./.a~~~~..', 'E. W.', a='BUZZER')
q(D, 1, 6, '~......~/..a..b../......../..c..e../~......~', 'ED NX', kill=1, lock=1, a='BOLTER', b='HOPPER', c='LEAPER', e='+CHEST KEY')
q(D, 1, 5, 'V......V/......../...A..C./......../V......V', 'S.', A='CELL', C='VOICE 17')
q(D, 4, 6, '..Q...../.~~~~~~~/.~~~~~~~/~~~~~~~~/.....Q..', 'W. N.')
q(D, 4, 5, '~......~/.a....b./......../...c..../~..e...~', 'SD ND', kill=1, lock=1, a='BOLTER', b='BOLTER', c='LEAPER', e='+CHEST BOLTS 28')
q(D, 4, 4, '...A..../~~~~~~~~/~~~~~~~~/~~~~~~~~/........', 'S.', A='SWITCH @alm_a')
q(D, 3, 5, '~......~/......../......../......../~..a...~', 'S. N. WD', gate='alm_a', a='SENTRY')
q(D, 2, 5, 'p......./...o..../...a..../...o..../p......C', 'E.', allon=1, a='HOPPER', C='+CHEST KEY')
q(D, 3, 4, '~......~/.>>>>>>~/.<<<<<<~/.>>>>>>~/~......~', 'S. NL')
q(D, 3, 3, '~......~/......../...w..../......../~..e...~', 'SD ND WD', kill=1, lock=1, w='WARDEN 4', e='+CORE')
q(D, 3, 2, 'V......V/......../...A..../......../V......V', 'S. W.', A='CHEST TOOL GLIDE')
q(D, 2, 2, '~~~..~~~/..~~~~../.~~~~~../..~~~~../.~~..~~.', 'E. W. NK')
q(D, 2, 1, 'V......V/......../..R.C..E/......../V......V', 'S. NS', C='TRIG bardoor 6', E='SIGN alm3')
q(D, 2, 3, '.~~~~~~./.~~~~~../.~~~~~../..~~~~~./........', 'E. S.')
q(D, 2, 4, '......../..~~~~~./.~~~~~../~~~~~~~~/..a...b.', 'N. W.', a='HOPPER', b='BUZZER')
q(D, 1, 4, '~......~/.a....b./......../..c..d../~...e..~', 'ED ND', kill=1, lock=1, a='BOLTER', b='SENTRY', c='LEAPER', d='LEAPER', e='+CHEST KEY')
q(D, 1, 3, '......../.......~/.......~/~~~~~~~~/........', 'N. S. WL', )
q(D, 1, 2, '..~~~~~./..~~~~~./.~~~~~../~~~~~~~~/........', 'E. S.')
q(D, 0, 3, '.~~~~~~~/~~~~~~../A.~~~~~./~~~~~~~~/.~~~~~~~', 'E.', A='CHEST BIGKEY')
finish(D, 5, (3, 7), (2, 1))
arena(5, """
####################
####################
##~~~~~~~~~~~~~~~~##
##~~~..........~~~##
##~~............~~##
##~..............~##
##~.......b......~##
##~..............~##
##~..............~##
##~..............~##
##~~............~~##
##~~~..........~~~##
##~~~~...A@...~~~~##
#########SS#########
####################
####################""", 'BAROM', title='The Barometer', b='BAROM', A=['TRIG barom1 6 ?!dead_BAROM', 'TRIG barom2 99 ?dead_BAROM'])
for c in (13, 14, 15): conduit_links(c, 5)
