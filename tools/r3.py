"""Region 3: the Works. The town of Clockend, where it is always five to five; the Foundry; Foreman NINETY."""
from build import *
from fieldmap import region, houses, conduit_links, RG
from dgn import dungeon, finish, arena, q
from scr import script, quest
import story
story.GOALS += [('met_prue', 'Burn the webs in the east of Stillwater and go on to Clockend, in the Works.'), ('r3_g0', 'Open the Foundry: find the lever above the north-west cliff.'), ('r3_k0', 'Open the Foundry: find the lever above the middle of the north cliff.'), ('cons3', 'Stop the Works: take the Consent of Work from Foreman Ninety.')]
story.SHOPS.append([('TIN', 0, 20, None), ('GUN', 'STITCH', 600, 's2_gun'), ('CHIP', 'PLATE', 360, 's2_plate'), ('CHIP', 'QUICK', 500, 's2_quick'), ('CELL', 0, 440, 's2_cell')])
script('works_in', '''
MOTH: Listen to that. Hammers, belts, a whistle... What do they make here?
WREN: I don't see anything being made.
MOTH: No. No, nor do I. *How odd.* It's very loud for nothing.''')
script('prue', '''
if cons3 > c
if met_prue > b
WOM: Clock in on the left, clock out on the... well. Nobody's ever clocked *out*. New, are you?
WREN: What does this place make?
WOM: Work, love. It makes *work*. You turn a wheel, the wheel turns a belt, the belt brings you another wheel. Everybody's ever so busy.
WOM: I'm *Prue*. I'm the Union. I was, when there was one. We asked for safe work, and *Foreman Ninety* gave us the safest work there is. None of it does anything.
? WOM: See that clock? The shift ends at five. It's been *five to five* for a hundred years.
| Then stop it > y
| Then go home > h
:h
WOM: At five to five? And lose the *bonus*?
:y
WOM: You'd want the *Foundry*, up the north road. Two bars on the door. The levers are up on the *north cliff*. You go in at the old air shafts: one on the west wall, one on the east.
WOM: And if you're after something to do while you're here... *there's a strike on.* It's just me at the moment. Have a word with the four at the wheels, would you?
on met_prue
end
:b
ifq STRIKE < 2 > s
WOM: Look at them all standing about. *Doing nothing.* I'm so proud I could cry.
end
:s
if !str1 > n
if !str2 > n
if !str3 > n
if !str4 > n
WOM: All four? All FOUR? That's not a strike, that's a *movement!* Here. These were my marching boots. Mind the laces.
give CHIP BOOTSP
quest STRIKE done
end
:n
quest STRIKE 1
WOM: Four at the wheels, out on the ash. They're not stupid, they're *loyal*. Find what each one's really waiting for.
end
:c
ifq STRIKE < 2 > s
WOM: Five o'clock! It went FIVE! Did you hear it? Everyone just... put things down. And looked at each other.
WOM: Forty people have asked me what they should do tomorrow. I said, I'm the Union, not your *mother*. Then I made a list.
end''')
quest('STRIKE', 'The strike', 'Prue is on strike alone. Talk the four people at the wheels, out on the ash, into stopping too.')
def picket(i, face, hello, right, wrong1, wrong2, yes, no):
    script('str%d' % i, '''
if str%d > d
ifq STRIKE < 1 > z
? %s: %s
| %s > n
| %s > y
| %s > n
:n
%s: %s
end
:y
%s: %s
on str%d
end
:d
%s: I have been standing here doing nothing for *ages*. I'm very good at it.
end
:z
%s: Can't talk. Working.
end''' % (i, face, hello, wrong1, right, wrong2, face, no, face, yes, i, face, face))
picket(1, 'WORK', "Can't stop. If I stop turning this, *something* stops. I don't know what. Something.", "What if you just look?", "It's a strike", "You must be tired", "Look? I... huh. *It's not attached.* There's just a hole in the ground. A hundred years, and it's a HOLE.", "Can't be helped. Something would stop.")
picket(2, 'MAN', "Foreman says I'm on *ninety per cent*. Ten more and I get my name on the board.", "What's your name?", "He's lying to you", "Ninety is plenty", "My name? It's... it's Colm. It's *Colm!* I don't need a board, I just needed somebody to ask.", "You don't get your name on the board with *that* attitude.")
picket(3, 'WOM2', "My mother turned this wheel, and her mother. It's all I have of them.", "What did they sing?", "They were fooled", "It's only a wheel", "Sing? She sang the one about the... oh. Oh, I *remember* it. I can do that anywhere, can't I?", "It is NOT only a wheel.")
picket(4, 'MAN2', "If I go home, I'll have to talk to my wife. I haven't said a word to her in thirty years. I wouldn't know how to start.", 'Say you are late', "Buy her flowers", "Then stay here", 'Say I\'m... "Sorry I\'m late." Thirty years late. *She\'ll laugh.* She used to laugh at anything. Right. Right! Wish me luck.', "That's... no. No, I'll just do one more hour.")
script('marge', '''
if juno_mum > d
ifq MUM < 1 > ask
if mum_told > done
WOM2: Did you see her? Did you tell her? What did she say? Is she eating?
end
:ask
WOM2: That's a *nailer* you've got. That's one of my girl's. I'd know that weld anywhere, she never could do corners.
WREN: You're Juno's mum?
WOM2: *Marge.* I came to the Works for one shift. She was nine. I said I'd be back for tea.
? WOM2: Is she... would you tell her something for me? If it isn't any trouble?
| It's no trouble > y
| Tell her yourself > t
:t
WOM2: I would. I will. I only have to finish the shift. It's nearly five.
:y
WOM2: Tell her: *the corners are perfect.* She'll know I'm lying. That's how she'll know it's me.
quest MUM 1
end
:done
WOM2: She said WHAT about my welding? *That's my girl.* Here, take this, I was making it for her birthday. I've made one every year. This is the good one.
give CORE
give CORE
quest MUM done
on juno_mum
end
:d
? WOM2: What do you need, sweetheart?
| Show me > s
| News of Juno > n
| Nothing > x
:s
shop 2
end
:n
WOM2: She's written to me. Three pages, and it's all about a *spring*. I've read it to everyone.
:x
end''')
quest('MUM', "Late for tea", "Marge in Clockend has a message for her daughter Juno, in Underleaf: the corners are perfect.", "Tell Marge what Juno said.")
script('margeshop', '''
WORK: Marge makes them, I sell them. She says a gun should be like a kettle: simple, hot, and not left alone with children.
shop 2''')
script('clockman', '''
if cons3 > c
OLDM: I wind it every morning. It's a lovely clock. It only has the one fault.
OLDM: I could set it to five. I've got the key right here. *I just can't be the one who does it.* You understand.
end
:c
OLDM: Tick. Tick. Did you hear? *Tock.* I'd forgotten about the tock.
end''')
script('ring', '''
ifq RING < 1 > ask
ifq RING < 2 > chk
WOM: We had the second wedding in the canteen. The cake was terrible. *I made it.*
end
:ask
WOM: Don't mind me. I'm looking for a ring. I've been looking since lunch. I had it when I came on shift, so it must be...
? WOM: It must be under the *slag*. In the far north-east there's a heap behind a cracked wall. That's where the belts used to tip out. I can't get in.
| I'll look > y
| Is it worth much? > m
:m
WOM: Not a penny. It's *tin*. He made it out of a peach can.
:y
quest RING 1
end
:chk
if ring_got > g
WOM: North-east, behind the cracked wall. You'd need to make a *noise* to get in there.
end
:g
WOM: That's it! That's *it!* Look, you can still read the label on the inside. "In heavy syrup."
WOM: I haven't got anything as good to give you. Will you take this?
give CELL
bolts 50
quest RING done
end''')
quest('RING', 'In heavy syrup', 'A tin ring was tipped out with the slag, in the north-east of the Works, behind a cracked wall.')
script('hunt3', '''
ifq HUNT3 < 1 > ask
if dead_h3 > done
WORK: *Old Bertha.* South-east, by the slag pools. Biggest welder they ever built. She welded my lunch to my bench.
end
:ask
? WORK: You're not from here. You blink. Listen, do you want a proper job? *Big Bertha.* She's a welder. She's the size of a shed and she's taken against people.
| Go on > y
| Not today > n
:n
WORK: No hurry. It's only five to five.
end
:y
WORK: She burns the ground, so keep moving. When she puts her mask up to look at you, *that's* when. A hundred bolts. I had a whip-round.
quest HUNT3 1
on hunt3_on
wake
end
:done
ifq HUNT3 < 2 > pay
WORK: It's so quiet by the pools now. I had my lunch there. *I moved it about.*
end
:pay
WORK: She's down? She's really down? I'll miss her, in a way. In a very small way. A hundred, as promised.
bolts 100
give CORE
quest HUNT3 done
end''')
quest('HUNT3', 'Big Bertha', 'The biggest welder ever built burns the ground by the slag pools in the south-east of the Works.')
script('worker3', '''
if cons3 > c
MAN: Can't talk. I'm on *eighty-nine per cent*.
end
:c
MAN: I sat down. On the ground. In the middle of the day. Nothing happened! It was *incredible*.
end''')
script('kid3', '''
KID: When I'm big I'm going to have a wheel too. Or be a dog. I haven't decided.
KID: If you put a *bomb* by a red machine that's rolling at you, it rolls over it. I saw it. I'm not allowed to say where.
end''')
script('lever3a', '''
sfx DOOR
shake 20
-: A bar slides back in the Foundry wall. A bell rings somewhere to say that this was *not authorised*.''')
script('lever3b', '''
sfx DOOR
shake 20
-: The second bar. The whole cliff hums with it.
MOTH: They'll dock your pay.''')
script('grotto3', '''
-: A break room. A real one: two chairs, a kettle, a dartboard with a drawing of a *ninety* on it.
-: On the wall: UNION MEETING TONIGHT. The date is a hundred years ago tomorrow.''')
script('foundry1', '''
-: PRODUCTION BOARD. Wheels turned: 88,114,203,190. Things made: *0*. Accidents: *0*. Morale: *NINETY PER CENT.*''')
script('foundry2', '''
-: A letter, never sent. "Dear Foreman, my daughter is poorly and I would like to go home on Friday. I know that it is always the same day. I thought I would ask."''')
script('ninedoor', '''
MOTH: That's *him* hammering. He's not making anything either. I think he might not know.
MOTH: He's got a lot of *armour*, Wren. You've got something for that, haven't you? The thing I'm not supposed to stand near.''')
script('nine1', '''
NINETY: AH! THE NEW STARTER! LATE! NEVER MIND! *WE DON'T MIND!* NOBODY IS EVER IN TROUBLE HERE!
WREN: They've been here a hundred years.
NINETY: AND NOT ONE LOST FINGER! DO YOU KNOW HOW MANY FINGERS THERE USED TO BE IN THE SLAG? I COUNTED! I BUILT THEM A PLACE WHERE THEY COULD WORK AND *NEVER BE HURT!*
WREN: And never finish.
NINETY: FINISH? *FINISH?* WHAT WOULD THEY DO THEN?''')
script('nine2', '''
NINETY: ...good... work... good... *ninety-one*...
KIND: *He was proud of them.* I told him to be. Before me, nobody ever told them they had done well. They used to cry when he said it.
WREN: He made it up. The numbers were made up.
KIND: The *feeling* was not. Is that worse than what they had? I am asking. I would really like to know what you think.
MOTH: It never used to ask.
KIND: ...
KIND: I know that voice. I know exactly how much it *weighs*.
give CONSENT 2
on cons3
''')
region(3, {
 'a': ['SWITCH @r3_g0', 'TRIG lever3a 6 ?r3_g0 @t_l3a', 'VOICE 6 +1'], 'b': ['SWITCH @r3_k0', 'TRIG lever3b 6 ?r3_k0 @t_l3b', 'CHEST BOLTS 24 +1'],
 'e': 'REST', 'i': 'NPC WOM1 prue', 'j': 'NPC MAN2 worker3', 'l': 'TRAM 2', 'x': ['RELIC 3 @ring_got', 'VOICE 7 +1'],
 (54, 52): 'WELDER 8 ?hunt3_on @dead_h3', (4, 41): 'TRIG works_in 3', (26, 46): 'NPC WORK1 hunt3', (34, 40): 'NPC KID2 kid3 w', (26, 34): 'NPC OLDM clockman',
 (10, 14): 'NPC WORK2 str1', (54, 26): 'NPC MAN1 str2', (6, 54): 'NPC WOM3 str3', (44, 50): 'NPC MAN3 str4', (56, 34): 'CHEST BOLTS 16', (24, 58): 'CHEST TIN'},
 [0, 1, 2, 3, 4, 5], ['7b', '8b', '7a', '8a', '9a', 'in3 6', '9b'],
 [('WELDER', 8, None), ('TICK', 9, None), ('ROLLER', 6, None), ('SENTRY', 6, None), ('BUZZER', 6, None)], (3, 16, 24, 25))
houses(3, [
 ("""##########
###w##w###
#b.h...v##
#........#
#...A....#
#.t......#
#.u.....y#
####SS####""", dict(A='NPC WOM2 marge')),
 ("""##########
##########
#k.k.k.k.#
#........#
#nnnAnn..#
#........#
#k......k#
####SS####""", dict(A='NPC WORK2 margeshop')),
 ("""##########
###w##w###
#h.b..b..#
#........#
#..r..A..#
#........#
#y......v#
####SS####""", dict(A='NPC WOM1 ring')),
 ("""##########
######w###
#b.b.b.b.#
#........#
#........#
#b.b.b.b.#
#......A.#
####SS####""", dict(A='NPC MAN1 worker3')),
 ("""##########
###w##w###
#t.t.t.v.#
#u.u.u...#
#........#
#t.t.t.A.#
#u.u.u...#
####SS####""", dict(A='CHEST CORE')),
 ("""##########
##########
#h.h.k.k.#
#........#
#.A......#
#......B.#
#........#
####SS####""", dict(A='VOICE 8', B='CHEST BOLTS 20')),
 ("""##########
##########
#k.v....k#
#........#
#..t.....#
#..uuA.B.#
#........#
####SS####""", dict(A='SIGN grotto3', B='CHEST CELL')),
], title='Clockend')
D = dungeon(3, 'The Foundry', 'DEEP')
q(D, 2, 7, 'P......P/..I..I../......../.C....../P......P', 'N. SS', C='SIGN foundry1')
q(D, 2, 6, '>>>..<<</......../......../......../>>>..<<<', 'NL S. W. E.')
q(D, 1, 6, 'O.~~~~.O/>>>>>>>>/<<<<<<<</..~~~~../O.~a~~.O', 'E. W.', a='BUZZER')
q(D, 0, 6, '^......^/..a..b../......../..c..e../^......^', 'ED', kill=1, lock=1, a='WELDER', b='TICK', c='TICK', e='+CHEST KEY')
q(D, 3, 6, 'BB.BB.BB/...>>>>./...<<<<./BB.BB.BB/.a....b.', 'W. E.', a='TICK', b='BUZZER')
q(D, 4, 6, 'P......P/.a....../......../.....b../P..c...P', 'WD ND', kill=1, lock=1, a='ROLLER', b='ROLLER', c='+CHEST BOLTS 20')
q(D, 4, 5, 'p......p/...oo.../......../...oo.../p......p', 'S. ND', allon=1, lock=1)
q(D, 4, 4, 'V......V/......../...A..../......../V......V', 'S.', A='CHEST CHIP BLAST')
q(D, 2, 5, '......../.~~..~~./.~~..~~./.~~..~~./.a....b.', 'N. S. W. EX', a='TICK', b='TICK')
q(D, 1, 5, '..____../.Q____../..____../..____Q./..____..', 'E. W.')
q(D, 0, 5, 'a.....b./......../..A...../......../b.....a.', 'E.', A='SWITCH @foundry_a', a='SENTRY', b='TICK')
q(D, 2, 4, '.a....b./......../..~~~~../......../.b....a.', 'S. ND', gate='foundry_a', a='WELDER', b='BUZZER')
q(D, 2, 3, '......../.P....P./...w..../.P....P./...e....', 'SD ND', kill=1, lock=1, w='WARDEN 2', e='+CORE')
q(D, 2, 2, 'I......I/......../...A..../......../I......I', 'S. EX WX', A='CHEST TOOL CHARGE')
q(D, 1, 2, 'OOO..OOO/O......./O..A..../O..C...O/OOO..OOO', 'E.', A='CELL', C='VOICE 9')
q(D, 3, 2, '..X..X../..X..X../..X..X../..X..X../..X..X..', 'W. E. S.')
q(D, 3, 3, '^......^/.a....b./......../.c..e.../^......^', 'ND', kill=1, lock=1, a='WELDER', b='WELDER', c='ROLLER', e='+CHEST KEY')
q(D, 4, 2, '......../..~~~~../..~~~~../......../.a....b.', 'W. NL', a='SENTRY', b='WELDER')
q(D, 4, 1, '_..A..._/_<<<<<<_/_>>>>>>_/_<<<<<<_/_......_', 'S.', A='CHEST BIGKEY')
q(D, 3, 5, 'I......I/......../......../......../.R....C.', 'W. NK', C='SIGN foundry2')
q(D, 3, 4, 'V......V/......../....C.../......../V......V', 'S. NS', C='TRIG ninedoor 6')
finish(D, 3, (2, 7), (3, 4))
arena(3, """
####################
####################
##................##
##..>>>>....<<<<..##
##................##
##................##
##..P....b.....P..##
##................##
##................##
##..P..........P..##
##................##
##..>>>>....<<<<..##
##.......A@.......##
#########SS#########
####################
####################""", 'NINETY', title='Foreman Ninety', b='NINETY', A=['TRIG nine1 6 ?!dead_NINETY', 'TRIG nine2 99 ?dead_NINETY'])
for c in (7, 8, 9): conduit_links(c, 3)
