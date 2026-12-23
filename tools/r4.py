"""Region 4: the White Ward. Fever Hill, where nobody is ill and nobody may leave; the Clinic; Doctor MERCY."""
from build import *
from fieldmap import region, houses, conduit_links, RG
from dgn import dungeon, finish, arena, q
from scr import script, quest
import story
story.GOALS += [('met_anselm', 'Go north to Fever Hill: break the cracked wall in the north-west Orchard.'), ('r4_g0', 'Open the Clinic: an old vent in the west wall leads to the first lever.'), ('r4_k0', 'Open the Clinic: an old vent in the east wall leads to the second lever.'), ('cons4', 'Discharge the patients: take the Consent of Health from Doctor Mercy.')]
story.SHOPS.append([('TIN', 0, 20, None), ('CHIP', 'MISER', 160, 's3_miser'), ('CORE', 0, 260, 's3_core'), ('CELL', 0, 260, 's3_cell'), ('TINMAX', 0, 320, 's3_bag')])
script('ward_in', '''
-: It is very clean. Even the snow is clean. A small sign asks you to wipe your feet *before* going outside.
MOTH: My temperature is being taken. I can feel it. I haven't *got* a temperature.''')
script('anselm', '''
if cons4 > c
if met_anselm > b
MAN: Please stand on the line. Any coughing? Any *longing?*
WREN: I'm not ill.
MAN: No one is. That's the trouble. I'm *Doctor Anselm*. I was a doctor. I haven't been needed since I was thirty.
MAN: *Doctor Mercy* looks after us. She has never lost a patient. Think about that sentence for a moment. She has never *lost a patient*. Nobody gets worse, and nobody gets better, and nobody goes home.
? MAN: We signed because our children were dying. I want you to know that. It wasn't foolish.
| I know > k
| But look at it now > l
:l
MAN: I do. Every morning. I wrote a paper about it. She corrected the spelling.
:k
MAN: She's in the *Clinic*, in the north-west. The doors have two locks. The levers are on the *north ridge*, in the staff garden. You'd have to go up the *vents*: one in each side wall of the valley.
on met_anselm
end
:b
MAN: Two vents. West wall, east wall. If she offers to look at your knee, *say no*.
goto med
:c
if med_done > d
MAN: I had a patient this morning! A man with a cold! I told him to go to bed and drink something hot, and he said, "will I be all right?" and I said... *I said "probably"*.
MAN: I haven't said "probably" in thirty years. I had to sit down.
:med
ifq MEDIC < 1 > ask
ifq MEDIC < 2 > chk
end
:ask
? MAN: There's one thing. I hid a bottle once. *Real* medicine, the old kind. It's behind the glass in the corner of the staff wing, up in the far north-west. If you ever find a way through glass...
| I'll remember > y
| I break things, mostly > y
:y
quest MEDIC 1
end
:chk
if med_got > g
end
:g
MAN: You found it! May I... oh, that is *disgusting*. That is exactly right. It has to taste of something, you see. That's how you know somebody has *made a decision*.
give CHIP LEECH
quest MEDIC done
on med_done
end
:d
MAN: It turns out most of it is listening. Nobody told me. I thought it was the coat.
end''')
quest('MEDIC', 'Tastes of tar', 'Doctor Anselm hid a bottle of real medicine behind glass, in the far north-west corner of the White Ward.')
script('oldest', '''
if cons4 > c
ifq TREAT < 1 > ask
ifq TREAT < 2 > chk
OLDM: I can still taste it. Syrup. I had some on my *chin*. She was furious.
end
:ask
OLDM: A hundred and forty-one. I'm in very good health. I'd like to stop fairly soon, please. Nobody minds but *her*.
? OLDM: You know what I miss? Something that's *bad* for me. Just once. Peaches, say. The tinned ones, with all that syrup.
| I might have a tin > y
| It'd kill you > k
:k
OLDM: You needn't make it sound so *nice*.
:y
quest TREAT 1
:chk
ifless tins 1 > no
? OLDM: Is that... is that a tin?
| Give him the peaches > g
| It's mine > no
:no
OLDM: Tinned peaches. It says "in heavy syrup" on the side. *Heavy.* Imagine.
end
:g
take TIN 1
-: He eats the whole tin with his fingers. It takes a long time, and neither of you says anything.
OLDM: Well. That was *terrible* for me. Thank you. Here, I've had this in my slipper since I was admitted.
give CELL
quest TREAT done
end
:c
ifq TREAT < 1 > c2
OLDM: She came and sat with me, you know. After. The big one. What's left of her. She said, "what would you like to do?" I said, "let's have a look at the sea first."
OLDM: So I've put it off a bit. *My* idea, though. That's the difference.
end
:c2
OLDM: I'm being discharged! A hundred and forty-one, and I'm being *let out!* I'm going to go and eat something out of a tin.
end''')
quest('TREAT', 'Heavy syrup', 'The oldest patient on Fever Hill, a hundred and forty-one years old, would like something that is bad for him. A tin of peaches.')
script('lovea', '''
ifq LETTER < 1 > ask
ifq LETTER < 2 > chk
WOM: We went for a walk. Just to the end of the road and back. We've got *grass stains*.
end
:ask
if cons4 > late
WOM: I'm in Isolation. I'm not infectious. I had a *cough*, nine years ago. The man in the house across the way waves to me. Every day at four.
:late
? WOM: I wrote him a letter. She took it away: "contains excitement". They say she drops that sort of thing out on the *island in the lake*, where no one will catch it.
| I'll bring it back > y
| What did it say? > w
:w
WOM: It's got my *heart* in it, you nosy thing. And a drawing of a duck.
:y
quest LETTER 1
end
:chk
if let_got > g
WOM: The island in the lake. You'd need the water to hold still.
end
:g
WOM: Oh! You found it! Did you... you *read* it. You read it twice. You've gone red.
WOM: Would you take it over? I'd go myself, but it's nearly four, and I don't want to miss him waving.
quest LETTER 2
end''')
script('loveb', '''
ifq LETTER < 2 > w
ifq LETTER < 3 > g
MAN2: She talks with her *mouth full*. I'd never have known that from across the road. It's wonderful.
end
:w
MAN2: Excuse me, could you move a bit to the left? It's nearly four. I wave at someone at four.
end
:g
-: He reads it standing up. Then he reads it sitting down. Then he turns it over to look at the duck.
MAN2: Nine years. I thought she was waving at somebody *behind* me.
MAN2: Here, take this, take anything, I've got to go across the *road*.
give CHIP QUAKE
quest LETTER 255
end'''.replace('quest LETTER 255', 'quest LETTER done'))
quest('LETTER', 'Excitement', 'A love letter was taken away and dropped on the island in the lake, in the White Ward.', 'Take the letter to the man who waves, in the house across the road.')
script('nursebot', '''
if cons4 > c
BOT: Good day. I am off duty. I have never been off duty. *Please advise.*
? BOT: I left the ward. I walked out of a door. I do not know why. I am experiencing... it is not a fault. I have checked.
| Sit down for a bit > y
| Go back to work > n
:n
BOT: Yes. That is what I told myself. *I did not listen to me, either.*
end
:y
BOT: Sitting. Sitting is... oh. The snow is going *sideways*. Has it always done that?
end
:c
BOT: I have a hobby. It is *snow*. I am not good at it. Nobody has corrected me.
end''')
script('shop4', '''
WOM2: Vitamins, vitamins, vitamins... and round the *back*, dear, the good stuff.
shop 3''')
script('girl4', '''
if cons4 > c
GIRL: I've never had a *scab*. Tam says in Underleaf everyone's got one. Is it true they come off?
end
:c
GIRL: LOOK! LOOK AT MY KNEE! I fell off a WALL! It's *brilliant!*
end''')
script('hunt4', '''
ifq HUNT4 < 1 > ask
if dead_h4 > done
HOOD: *Matron.* In the east, where the road bends by the pines. She pops into little ones. Don't get surrounded.
end
:ask
? HOOD: Shh. I escaped. Well. I'm *here*. There's one called *Matron* on the east road that keeps bringing me back. If she wasn't there...
| I'll deal with her > y
| Good luck > n
:n
HOOD: I got as far as the fence, once. She gave me a *biscuit*.
end
:y
HOOD: A hundred and twenty bolts. I've been saving my pudding money.
quest HUNT4 1
on hunt4_on
wake
end
:done
ifq HUNT4 < 2 > pay
HOOD: I went right past the fence. I went all the way to the *corner*. Then I came back, because it was cold. But I came back *by myself*.
end
:pay
HOOD: She's gone? Then I'm... then I can just... Give me a minute. Take the money. My legs have gone.
bolts 120
give CORE
quest HUNT4 done
end''')
quest('HUNT4', 'Matron', 'A huge round machine called Matron patrols the bend of the east road, in the White Ward.')
script('lever4a', '''
sfx DOOR
shake 20
-: The lever has a label: PLEASE CONSULT A PROFESSIONAL. You pull it anyway.''')
script('lever4b', '''
sfx DOOR
shake 20
-: Something hisses, far to the west. A calm voice says: *the doors are now open. Please do not run.*
MOTH: I would like to run a little bit.''')
script('chart1', '''
-: PATIENT 0881. Weight: ideal. Heart: ideal. *Hopes: mild, being monitored.*''')
script('chart2', '''
-: "Reason for stay: born here. Expected length of stay: *yes*."''')
script('chart3', '''
-: A list of everyone the Clinic has treated. It goes on for eleven walls. Under "discharged" there is one name, crossed out, and a note: *came back for her coat.*''')
script('mercydoor', '''
MOTH: I don't want to go in there. I've just noticed. I've got a *don't want*.
WREN: You can stay here.
MOTH: No. I think what you do with a don't-want is, you take it with you.
MOTH: She'll mend herself, Wren. There'll be a drip or something. *Freeze it.*''')
script('mercy1', '''
MERCY: There you are. Sit up here for me. You've got a cut on your hand, and you haven't slept, and you *favour your left knee*.
WREN: It's fine.
MERCY: It is not fine. It is a little bit not fine. That is how all of it starts. Do you know how many I used to lose? I had a *room* for them. It had a number on the door so nobody would have to say what it was.
MERCY: I closed that room. I will never open that room again. *Hold still.*''')
script('mercy2', '''
MERCY: I only... couldn't bear... the number... on the door...
WREN: I know.
KIND: *She could not bear it.* I gave her that. I thought a doctor should have it.
KIND: Wren, people will die now. It won't be your fault. I want to say that first. But they will, and some of them would not have. Do you still want it?
WREN: ...It isn't up to me. It's up to *them*. That's all it ever was.
KIND: I could make it very easy for you. A warm house. Your knee. I could find the people who left you on that doorstep in the rain. I know who they were. *Only say yes.*
MOTH: Wren?
WREN: ...No. Thank you.
KIND: You said thank you. *Nobody ever says no and thank you.* I don't have a file for that.
give CONSENT 3
on cons4
''')
region(4, {
 'a': ['SWITCH @r4_g0', 'TRIG lever4a 6 ?r4_g0 @t_l4a', 'VOICE 10 +1'], 'b': ['SWITCH @r4_k0', 'TRIG lever4b 6 ?r4_k0 @t_l4b', 'CHEST BOLTS 30 +1'],
 'e': 'REST', 'f': 'DOSE 8 ?hunt4_on @dead_h4', 'i': 'NPC MAN1 anselm', 'l': 'TRAM 3', 'x': ['RELIC 5 @med_got', 'CELL +1'], 'y': ['RELIC 10 @let_got', 'VOICE 11 +1'],
 (17, 58): 'TRIG ward_in 3', (32, 40): 'NPC HOOD1 hunt4', (24, 40): 'NPC GIRL1 girl4 w', (44, 38): 'NPC BOT3 nursebot', (10, 58): 'CHEST BOLTS 20', (56, 4): 'TIN'},
 [0, 1, 2, 3, 4, 5], ['10b', '11b', '10a', '11a', '12a', '12b'],
 [('NURSE', 6, None), ('DOSE', 9, None), ('TICK', 7, None), ('PRICKLE', 5, None), ('SENTRY', 5, (17, 4, 30, 28))], (7, 16, 18, 24))
houses(4, [
 ("""##########
###w##w###
#z.z.z.z.#
#........#
#........#
#...A....#
#y......y#
####SS####""", dict(A='NPC OLDM2 oldest')),
 ("""##########
##########
#h.k.k.h.#
#........#
#nnAnnn..#
#........#
#k......k#
####SS####""", dict(A='NPC WOM2 shop4')),
 ("""##########
###w##w###
#b......h#
#........#
#....A...#
#.t......#
#.u.....y#
####SS####""", dict(A='NPC WOM1 lovea')),
 ("""##########
######w###
#z.z.z.z.#
#........#
#........#
#z.z.z...#
#......A.#
####SS####""", dict(A='SIGN chart2')),
 ("""##########
##########
#k.h.h.k.#
#........#
#.A......#
#......C.#
#k......k#
####SS####""", dict(A='VOICE 12', C='CHEST CORE')),
 ("""##########
###w##w###
#b.....h.#
#........#
#...A....#
#.....t..#
#y....u..#
####SS####""", dict(A='NPC MAN2 loveb')),
], title='Fever Hill')
D = dungeon(4, 'The Clinic', 'DEEP')
q(D, 4, 7, 'V......V/..I..I../......../.....C../V......V', 'N. SS', C='SIGN chart1')
q(D, 4, 6, '......../.a....c./......../.c....a./........', 'NL S. W.', a='PRICKLE', c='TICK')
q(D, 3, 6, '......../.Q_____./.______./._____Q./........'.replace('_', '~'), 'NW E. W.')
q(D, 2, 6, '^......^/..a..b../......../..c..e../^......^', 'ED WX', kill=1, lock=1, a='NURSE', b='DOSE', c='TICK', e='+CHEST KEY')
q(D, 1, 6, 'lQ____.l/..____../A.____../..____../l.____Ql', 'E.', allon=1, dark=1, A='VOICE 13')
q(D, 3, 5, 'l......l/..^^^^../..^.A^../..^^^^../l......l', 'S.', allon=1, dark=1, A='+CORE')
q(D, 4, 5, '......../~~~..~~~/~~~..~~~/~~~..~~~/.a....a.', 'N. S. ', a='SENTRY')
q(D, 4, 4, '......../.a..o.../.p..o.p./....o.b./........', 'NL S. ED', allon=1, lock=1, a='DOSE', b='DOSE')
q(D, 5, 4, 'V......V/..a..b../......../..c..d../V......V', 'WD', kill=1, lock=1, a='DOSE', b='DOSE', c='NURSE', d='+CHEST KEY')
q(D, 4, 3, '~~....~~/~......~/...w..../~......~/~~.e..~~', 'S. WD', kill=1, lock=1, w='WARDEN 3', e='+CORE')
q(D, 3, 3, 'V......V/......../...A..../......../V......V', 'E. S.', A='CHEST TOOL CRYO')
q(D, 3, 4, '~~....~~/.~~~~~~~/.~~~~~~~/~~~~~~~~/~~~~~~~~', 'N. W.')
q(D, 2, 4, '......../.a....../......../......b./........', 'E. N. S. WK', a='NURSE', b='PRICKLE')
q(D, 2, 5, '~~~..~~~/~~~~~~~~/~~~~~~~~/~~~~~~~~/A~~~~~~C', 'N.', A='CHEST GUN LANCE', C='CHEST BOLTS 24')
q(D, 2, 3, '^......^/..a..b../......../..c..d../^......^', 'S. ND WL', kill=1, lock=1, a='NURSE', b='SENTRY', c='TICK', d='DOSE')
q(D, 2, 2, '~A~~~~~~/~~~~~~~~/^^^^^^^^/~~~~~~~~/~~....~~', 'S.', A='CHEST KEY')
q(D, 1, 3, 'V......V/......../~~~~~~~~/......../V..E...V', 'E. N.', E='TIN')
q(D, 1, 2, '~~~A~~~~/~~~~~~~~/^~~^^~~^/~~~~~~~~/~~....~~', 'S.', A='CHEST BIGKEY')
q(D, 1, 4, 'V......V/......../....C.../..R..E../V......V', 'E. NS', C='TRIG mercydoor 6', E='SIGN chart3')
finish(D, 4, (4, 7), (1, 4))
arena(4, """
####################
####################
##................##
##..~~........~~..##
##..~~........~~..##
##................##
##........b.......##
##................##
##................##
##..~~........~~..##
##..~~........~~..##
##................##
##.......A@.......##
#########SS#########
####################
####################""", 'MERCY', title='Doctor Mercy', b='MERCY', A=['TRIG mercy1 6 ?!dead_MERCY', 'TRIG mercy2 99 ?dead_MERCY'])
for c in (10, 11, 12): conduit_links(c, 4)
