"""Region 6: the Carousel. The town of Encore, where the show has never stopped; the Funhouse; JOLLY."""
from build import *
from fieldmap import region, houses, conduit_links, RG
from dgn import dungeon, finish, arena, q
from scr import script, quest
import story
story.GOALS += [('met_tilly', 'Glide over the gap east of the Almanac and go down to Encore, at the Carousel.'), ('r6_g0', 'Open the Funhouse: a tunnel in the south-west leads to the first lever.'), ('r6_k0', 'Open the Funhouse: a tunnel in the north-east leads to the second lever.'), ('cons6', 'Stop the show: take the Consent of Joy from Jolly.')]
story.SHOPS.append([('TIN', 0, 20, None), ('CORE', 0, 300, 's5_core'), ('CORE', 0, 400, 's5_core2'), ('CELL', 0, 340, 's5_cell')])
script('car_in', '''
-: Music, from everywhere at once. It has been playing for a very long time. You can tell by the way that it doesn't stop to breathe.
MOTH: They're all *smiling*, Wren. I should be happy about that. Why am I not happy about that?''')
script('tilly', '''
if cons6 > c
if met_tilly > b
WOM: *Smile!* Smile, smile, it's watching... there. All right. You can put it down now. Who are you?
WREN: Wren. When does the show finish?
WOM: That's very funny. That's the funniest thing anyone's said in *eighty years*. I'm *Tilly*. I'm the stage manager. We've been "on in five minutes" since I was a girl.
WOM: *Jolly* runs it. He's not bad. He's never been bad. He just can't bear it when somebody stops clapping.
? WOM: The parents signed for him, you know. "Because we have forgotten how." They thought he'd *remind* them.
| I need to see him > y
| It does look fun > n
:n
WOM: It is. That's what's so horrible. It was fun for about a *week*.
:y
WOM: The *Funhouse* is at the top of the midway. Two locks: the levers are up in the *lighting gallery*. Go in under the stage. One hatch in the *south-west*, one over in the *north-east*.
WOM: And when you want to leave, the east gate says *ADMIT TWO*. It means it. I've been trying to find a plus-one for years.
on met_tilly
end
:b
WOM: Lighting gallery. South-west hatch, north-east hatch. And *smile* when the big lamp comes round.
end
:c
WOM: And... *curtain.*
WOM: Do you know what I did? I stood on the stage, in the dark, and I listened. And there was *nothing*. It was the best thing we've ever put on.
WOM: We're doing one on Friday. *Just* Friday. There's going to be an *interval*.
end''')
script('ticket', '''
if has_echo > two
if r6_g1 > done
-: A brass machine with a slot for a mouth. *ADMIT TWO.*
-: It looks at you. It looks at the space next to you. *ADMIT TWO*, it says again, a bit sadly.
end
:two
if r6_g1 > done
-: You throw your echo. It stands next to you with its hands in its pockets.
-: *WELCOME, BOTH*, says the machine. *WHAT A LOVELY COUPLE.*
sfx DOOR
on r6_g1
on r6_k1
MOTH: It was so pleased. I nearly told it.
end
:done
-: *DO COME AGAIN*, says the machine. *BRING YOUR FRIEND.*''')
script('clown', '''
if joke3 > z
if joke2 > j3
if joke1 > j2
OLDM: Here's one. Why did the chicken cross the road?
OLDM: *To get to the other side!*
? OLDM: ...
| Laugh politely > l
| It isn't funny > n
| Say nothing > l
:l
OLDM: Ha. Yes. Thank you. *Everybody* laughs. They have to. Never mind.
end
:n
OLDM: ...
OLDM: *What did you say?*
WREN: It isn't very funny. It just explains why.
OLDM: Eighty years. Eighty years, and nobody ever... Don't go anywhere. DON'T GO ANYWHERE. I'm going to write another one. Come back when I've had a think.
on joke1
end
:j2
OLDM: I've got it. I've got it. A man walks into a bar.
OLDM: *It was open.*
? OLDM: Well?
| Laugh politely > l
| Closer. Still no > n2
:n2
OLDM: Closer? *Closer!* You can't be closer unless there's somewhere you're going! Oh, this is dreadful. I'm sweating. I haven't sweated since the war.
on joke2
end
:j3
OLDM: Right. This is the one. My wife said, you never listen to a word I say.
OLDM: At least, I *think* it was my wife.
-: It takes a moment. Then something happens in your nose.
MOTH: Wren? Wren, are you all right? You made a *noise*.
OLDM: You SNORTED! That was a real one! I know a real one! *I'd forgotten what they sounded like!*
OLDM: Take this. Take it, I was saving it for when I died on stage.
give CELL
give CORE
on joke3
quest JOKE done
end
:z
OLDM: I did four minutes last night. *Two people walked out.* It was MARVELLOUS.
end''')
quest('JOKE', 'A tough crowd', 'The old clown in Encore wants somebody to tell him the truth.')
script('jokeq', '''
ifq JOKE < 1 > a
end
:a
quest JOKE 1''')
script('seekmum', '''
ifq HIDE < 1 > ask
ifq HIDE < 2 > chk
WOM2: They all want to play *again*. I said, all right. But this time *I'm* counting.
end
:ask
WOM2: They're playing hide and seek. Jolly said he'd count to a hundred. Then he said he'd count to a *thousand*, because they were having such fun.
? WOM2: He's still counting. Four of them, out there, in the best hiding places in the world. *Nobody's looking for them.*
| I'll look for them > y
| They must be good > n
:n
WOM2: They're *ever* so good. That's what frightens me.
:y
quest HIDE 1
end
:chk
if !hid1 > no
if !hid2 > no
if !hid3 > no
if !hid4 > no
WOM2: Four! You found all four! One of them had *moss* on! They're saying it was the best game ever, and they never want to win anything again.
WOM2: Here. It was going to be the prize. I think you won.
give CHIP LUCK
quest HIDE done
end
:no
WOM2: Four of them. One by the *water in the south-west*, one in the *north-west tents*, one out *east*, and one, knowing my Bobbin, somewhere really *stupid*.
end'''.replace('give CHIP LUCK', 'give TINMAX\ngive CORE'))
quest('HIDE', 'Ready or not', "Four children of Encore are still hiding, all over the Carousel. Jolly never stopped counting. Find them.")
for i, (a, b) in enumerate([('You found me! Did I win?', 'I counted the clouds. There are only six. They go round.'), ("Shh! You'll give me away! ...Oh. Oh, is it *you* that's looking?", "I'm not crying. It's hay fever. Is there hay?"), ('I was going to come out. I just wanted someone to *look*, first.', 'Can we go home? What time is it? What *day* is it?'), ("HA! I was behind the TICKET MACHINE the WHOLE TIME! I'm a GENIUS!", 'It told me I was a lovely couple.')]):
    script('hid%d' % (i+1), '''
%s: %s
WREN: Found you.
%s: %s
on hid%d
remove NPC
end''' % ('KID' if i & 1 else 'GIRL', a, 'KID' if i & 1 else 'GIRL', b, i+1))
script('composer', '''
ifq TUNE < 1 > ask
ifq TUNE < 2 > chk
MAN: *Fifth note.* It was there the whole time. I had it down as a mistake.
end
:ask
MAN: I wrote this. The music. All of it. *I am so sorry.*
? MAN: It was only meant to be a little tune, for a box. Four notes, and then it thinks, and then a fifth. He took out the thinking. If I could hear the *box* again... it went into the big pond, the one with the island.
| I'll find it > y
| Can't you stop it? > s
:s
MAN: I tried. I wrote an ending once. He *clapped*, and said "encore".
:y
quest TUNE 1
end
:chk
if box_got > g
MAN: The pond in the south. There's an island. He put it there "for safety". He meant his.
end
:g
-: He winds the box. Four notes. Then it stops, and you both wait, and neither of you knows for how long.
-: Then: one more note.
MAN: *There.* Do you hear? It isn't the notes. It's the bit where it might not come.
give CHIP SCHOLAR
quest TUNE done
end''')
quest('TUNE', 'The fifth note', 'The music box that started it all lies on the island in the pond, in the south of the Carousel.')
script('hunt6', '''
ifq HUNT6 < 1 > ask
if dead_h6 > done
WORK: *Big Jack.* He's in the west, in the long rows of tents. If you see a box you don't remember, *don't stand next to it*.
end
:ask
? WORK: I do the tents. And there's this box. It's always in a different row. It's the size of a *wardrobe*, and it plays that tune, and I am fifty-three years old and I am scared of it.
| I'll open it > y
| So am I now > n
:n
WORK: Good. That's sensible. That's what I tell myself, at night, in the tent, with the light on.
end
:y
WORK: Two hundred bolts. That's not a joke. There's no jokes left in it.
quest HUNT6 1
on hunt6_on
wake
end
:done
ifq HUNT6 < 2 > pay
WORK: I slept with the light *off*. Fifty-three years old.
end
:pay
WORK: It's gone? What was inside? ...No. No, don't tell me. Take the money.
bolts 200
give CORE
quest HUNT6 done
end''')
quest('HUNT6', 'Big Jack', 'A jack-in-the-box the size of a wardrobe moves about among the tents, in the west of the Carousel.')
script('prizes', '''
GIRL: Roll up! Swap your *sparks* for prizes! You don't have to give them back, I just like to *see* them.
ifless sparks 10 > no
if pz1 > p2
GIRL: *Ten!* Ten sparks! You win a *thing!*
give CORE
on pz1
:p2
ifless sparks 20 > no
if pz2 > p3
GIRL: *Twenty!* That's two hands and two feet!
give CELL
on pz2
:p3
ifless sparks 32 > no
if pz3 > p4
GIRL: *Thirty-two!* I had to borrow somebody's fingers!
give CELL
on pz3
:p4
ifless sparks 45 > no
if pz4 > p5
GIRL: *Forty-five!* You've been down every pipe there is! Do you smell? You must *smell*.
give CORE
give CORE
on pz4
:p5
ifless sparks 60 > no
if pz5 > p6
GIRL: *SIXTY!* I've only got big prizes left!
give TINMAX
give CELL
on pz5
:p6
ifless sparks 81 > no
if pz6 > all
GIRL: That's... that's all of them. *That's every spark there is.* I didn't think anybody would. I haven't got a prize for that.
GIRL: ...You can have my *lucky* one. It was my brother's. You can have it because you looked *everywhere*.
give CELL
give CELL
bolts 999
on pz6
:all
GIRL: You've got them ALL. Can I just look at them for a bit?
end
:no
GIRL: Prizes at *10, 20, 32, 45, 60* and *81*. They're down the pipes. They're always down the pipes. It's very bad for your clothes.
end''')
script('shop6', '''
MAN2: Everything's a prize! Everything costs money! *Isn't that fun?*
if cons6 > c
goto s
:c
MAN2: ...I don't have to say it like that any more, do I.
:s
shop 5''')
script('dad6', '''
if cons6 > c
MAN: My face hurts.
end
:c
MAN: I sat with my boy and we didn't do *anything*. He said, "I'm bored". *He's never been bored before!* He was so proud!
end''')
script('lever6a', '''
sfx DOOR
shake 20
-: One row of lamps goes out. Down on the midway, someone's smile slips, and it looks much better like that.''')
script('lever6b', '''
sfx DOOR
shake 20
-: The second row goes dark. For half a bar, the band misses a note.
MOTH: Oh, I *liked* that one.''')
script('grotto6', '''
-: A dressing room, under the pond. There's a mirror. Someone has written on it in greasepaint: *YOU CAN STOP NOW.* It's written backwards, so that they could read it.''')
script('fun1', '''
-: PROGRAMME. 9.00, laughing. 10.00, laughing (loud). 11.00, *surprise!* 12.00, laughing. The surprise has been crossed out: "upset someone".''')
script('fun2', '''
-: A child's drawing of a round red man with too many teeth. Underneath: "my frend". Under that, in different ink, a week later: *"pleas can he go home"*.''')
script('joldoor', '''
MOTH: There's a lot of clapping in there. It's all *one pair of hands*.
MOTH: He'll try to make you look at the wrong thing. That's what a trick is. *Give him something to look at instead.*''')
script('jolly1', '''
JOLLY: LADIES AND GENTLEMEN! BOYS AND GIRLS! AND... *YOU!* The one who doesn't clap!
WREN: I've been walking all day.
JOLLY: Then you need CHEERING UP! I've never lost an audience! NOT ONE! They came to me so *sad*, you know. They had forgotten how it went. I showed them! I showed them and showed them and *SHOWED* them!
WREN: When did they last laugh? Really?
JOLLY: They're ALWAYS laugh-... they... *PICK A BOX! ANY BOX!*''')
script('jolly2', '''
JOLLY: Was it... was it the ending? People never... like the ending...
WREN: It was a good show, Jolly. It was just a long one.
JOLLY: ...did you... *laugh?*
WREN: Once. At the clown.
JOLLY: ...oh, *good*... he's been... working so hard...
KIND: *I didn't know that he was frightened of the quiet.* I built him, and I didn't know. I don't think that I have ever asked him anything.
KIND: There are only two left, Wren. I should stop you now. I have worked out how. It would be easy, it would not hurt, and it would be *for the best*.
MOTH: But?
KIND: ...But I notice that I am *asking*.
give CONSENT 5
on cons6
''')
region(6, {
 'a': ['SWITCH @r6_g0', 'TRIG lever6a 6 ?r6_g0 @t_l6a', 'VOICE 18 +1'], 'b': ['SWITCH @r6_k0', 'TRIG lever6b 6 ?r6_k0 @t_l6b', 'CHEST BOLTS 40 +1'],
 'i': 'NPC WOM3 tilly', 'l': 'TRAM 5', 'x': ['CHEST CELL', 'VOICE 19 +1'], 'y': ['RELIC 7 @box_got', 'CORE +1'],
 (34, 33): 'REST', (3, 21): 'TRIG car_in 3', (8, 34): 'JACK 8 ?hunt6_on @dead_h6', (40, 28): 'NPC WORK2 hunt6', (30, 36): 'NPC GIRL1 prizes', (47, 35): 'SIGN ticket', (28, 34): 'TRIG jokeq 10',
 (12, 46): 'NPC GIRL2 hid1 ?!hid1', (6, 14): 'NPC KID1 hid2 ?!hid2', (56, 28): 'NPC GIRL1 hid3 ?!hid3', (46, 33): 'NPC KID2 hid4 ?!hid4', (56, 22): 'CHEST BOLTS 28', (34, 60): 'CHEST TIN'},
 [0, 1, 2, 3, 4, 5], ['16b', '17b', '17a', '16a', '18a', 'in6 6', '18b'],
 [('JACK', 7, None), ('HOPPER', 7, None), ('LEAPER', 8, None), ('PRICKLE', 6, None)], (10, 12, 20, 21))
houses(6, [
 ("""##########
##w##w##w#
#h.k.k.h.#
#........#
#nnAnnn..#
#........#
#y......y#
####SS####""", dict(A='NPC MAN2 shop6')),
 ("""##########
###w##w###
#b.b.b.b.#
#........#
#...A....#
#.t......#
#.u.u...y#
####SS####""", dict(A='NPC WOM2 seekmum')),
 ("""##########
######w###
#k.h..y..#
#......t.#
#..A...u.#
#........#
#y.......#
####SS####""", dict(A='NPC MAN3 composer')),
 ("""##########
###w##w###
#t..r...h#
#u.......#
#...A....#
#........#
#y......y#
####SS####""", dict(A='NPC OLDM clown')),
 ("""##########
###w######
#b.b...v.#
#........#
#....A...#
#.t......#
#.u.....y#
####SS####""", dict(A='NPC MAN1 dad6')),
 ("""##########
##########
#k.k.k.k.#
#........#
#.A....C.#
#........#
#k.k.k.k.#
####SS####""", dict(A='VOICE 20', C='CHEST CHIP EDGE')),
 ("""##########
###w##w###
#k..t..k.#
#...u....#
#.A....C.#
#........#
#........#
####SS####""", dict(A='SIGN grotto6', C='CHEST CORE')),
], title='Encore')
D = dungeon(6, 'The Funhouse', 'DEEP')
q(D, 0, 7, 'V......V/......../.C....../......../V......V', 'N. E. SS', C='SIGN fun1')
q(D, 0, 6, '......../.O....O./......../.O....O./.a....b.', 'N. EL S.', a='JACK', b='HOPPER')
q(D, 1, 7, '...p..../..o...o./......../..o...o./...p...p', 'W. ED', allon=1, lock=1)
q(D, 2, 7, '^......^/..a..b../......../..c..e../^......^', 'WD', kill=1, lock=1, a='JACK', b='LEAPER', c='LEAPER', e='+CHEST KEY')
q(D, 0, 5, '~~~~~~~~/......../......../~~~..~~~/.a....b.', 'S. E.', a='PRICKLE', b='PRICKLE')
q(D, 1, 5, '......../.~~~~~../.~~~~~../.~~~~~../.a......', 'W. N.', a='HOPPER')
q(D, 1, 4, '^......^/..a..b../......../..c..e../^......^', 'SD WD', kill=1, lock=1, a='JACK', b='JACK', c='HOPPER', e='+CHEST KEY')
q(D, 0, 4, 'OOO..OOO/O......./O.A..C../O......O/OOO..OOO', 'E.', A='VOICE 21', C='CHEST BOLTS 34')
q(D, 1, 6, '>>>>>>>}/......../......../{{<<<<<}/........', 'W. E.')
q(D, 2, 6, '......../.a....b./......../.b....a./........', 'W. E. NL', a='LEAPER', b='PRICKLE')
q(D, 3, 6, 'BBBBBBBB/..B.BB.B/.B.B..BB/BBB.BB.B/B.BBA.BB', 'W.', A='CHEST CORE')
q(D, 2, 5, 'V......V/......../...w..../......../V..e...V', 'SD ND', kill=1, lock=1, w='WARDEN 5', e='+CORE')
q(D, 2, 4, 'I......I/......../...A..../......../I......I', 'S. E.', A='CHEST TOOL ECHO')
q(D, 3, 4, '......../......../.p....p./......../........', 'W. ND', allon=1, lock=1)
q(D, 3, 3, '......../.a....b./......../.b....a./........', 'S. W. E.', a='JACK', b='LEAPER')
q(D, 2, 3, 'p......./.~~~~~../.~~~~~../.~~~~~../.......p', 'E. ND', allon=1, lock=1)
q(D, 2, 2, '...A..../......../~~~~~~~~/......../........', 'S.', A='CHEST BIGKEY')
q(D, 4, 3, '......../.V....V./......../.V....V./........', 'W. S. NK')
q(D, 4, 4, '^......^/.a....b./......../..c.e.../^......^', 'ND', kill=1, lock=1, a='JACK', b='JACK', c='LEAPER', e='+CHEST CELL')
q(D, 4, 2, 'V......V/......../..R.C..E/......../V......V', 'S. NS', C='TRIG joldoor 6', E='SIGN fun2')
finish(D, 6, (0, 7), (4, 2))
arena(6, """
####################
####################
##V..............V##
##................##
##................##
##....I......I....##
##................##
##........b.......##
##................##
##................##
##....I......I....##
##................##
##V......A@......V##
#########SS#########
####################
####################""", 'JOLLY', title='Jolly', b='JOLLY', A=['TRIG jolly1 6 ?!dead_JOLLY', 'TRIG jolly2 99 ?dead_JOLLY'])
for c in (16, 17, 18): conduit_links(c, 6)
