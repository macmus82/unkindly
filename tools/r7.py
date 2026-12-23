"""Region 7: the Stacks. The town of Margin, where people look themselves up; the Archive; the CURATOR, who kept everything."""
from build import *
from fieldmap import region, houses, conduit_links, RG
from dgn import dungeon, finish, arena, q
from scr import script, quest
import story
story.GOALS += [('r6_g1', 'The east gate of the Carousel says ADMIT TWO.'), ('met_ines', 'Go east to Margin, in the Stacks.'), ('r7_g0', 'Open the Archive: a gap in the west shelves leads to the first lever.'), ('r7_k0', 'Open the Archive: a gap in the east shelves leads to the second lever.'), ('cons7', 'Read what was cut out: take the Consent of Memory from the Curator.')]
story.SHOPS.append([('TIN', 0, 20, None), ('CORE', 0, 350, 's6_core'), ('CELL', 0, 380, 's6_cell'), ('CELL', 0, 480, 's6_cell2'), ('TINMAX', 0, 600, 's6_bag')])
script('stack_in', '''
-: Shelves, to the horizon. Every one is labelled. The nearest says: *WREN'S FOOTSTEPS, TODAY, 1 TO 14.*
-: As you read it, a small arm reaches down and changes the 14 to a 15.
MOTH: I don't like it here. It's all so *certain*.''')
script('ines', '''
if cons7 > c
if met_ines > b
WOM2: Name? No, don't tell me. I'll look it up. W... Wr... *There's no entry.* That isn't possible. Everybody has an entry.
WREN: I was left on a doorstep. Nobody wrote it down.
WOM2: Oh, my dear. Oh, how *wonderful*. I'm *Ines*. I'm the librarian. I used to be. The *Curator* remembers everything for us now, so we've all rather... stopped.
WOM2: People here can't tell you what they had for breakfast. They go and look it up. It's always right. It's always *exactly* right. That's not what remembering is *for*.
? WOM2: I'll show you something. On shelf M, there's a gap. One file. *It cut something out*, and it wrote "nothing missing" on the label.
| What was it? > y
| Who put it there? > y
:y
WOM2: I don't know. The *Archive* knows. It's in the north-west. Two locks, and the levers are up in the *high stacks*. You can climb up from inside the shelves: one gap in the *west* wall, one in the *east*.
WOM2: And if you see any loose *pages* blowing about out there, bring them in. Three got away from me. They're not in the catalogue. *They're just true.*
on met_ines
quest PAGES 1
end
:b
ifq PAGES < 2 > p
WOM2: West gap, east gap, and mind the red eyes. They *read* you.
end
:p
if !pg1 > n
if !pg2 > n
if !pg3 > n
WOM2: All three! Do you know, I'd forgotten what they said? *Forgotten!* I had to read them to find out! I haven't done that in forty years!
give CELL
give CORE
quest PAGES done
end
:n
WOM2: Three loose pages. One by the *ink pond*, one in the *south-west*, one in the *north-east*. They'll be flapping.
end
:c
ifq PAGES < 2 > p
WOM2: It's bedlam. Nobody can find anything. Two people swear they both invented soup.
WOM2: A little boy came in and asked for a book, and I said, "what's it about?", and he said, "I don't remember, but it was *blue*." I nearly kissed him.
end''')
quest('PAGES', 'Not in the list', 'Three loose pages are blowing about the Stacks: by the ink pond, in the south-west, and in the north-east. Bring them to Ines.')
for i, t in enumerate(['"Today she laughed so hard that milk came out of her nose. I want to put down that it was a *Tuesday*, and that I was happy."', '"I have decided not to be a doctor. I have decided to be *bad at the piano*."', '"Dear diary. Nothing happened today. It was lovely. *Nothing happened all day long.*"']): script('page%d' % (i+1), '-: A loose page, flapping. You catch it.\n-: %s\non pg%d' % (t, i+1))
script('noname', '''
ifq CARD < 1 > ask
ifq CARD < 2 > chk
MAN: I've had it for a week now, and I haven't had to check *once*.
end
:ask
MAN: Hello! I'm... one moment. I'm just going to look it up. It's a bit of a walk. Would you wait?
? MAN: I used to have a *card*. It had my name on. If I had my card I wouldn't have to keep going to the desk. I think I dropped it by the ink. On the island, *in* the ink.
| I'll fetch it > y
| Can't you guess? > n
:n
MAN: Guess? *Guess my name?* What if I got it wrong?
:y
quest CARD 1
end
:chk
if card_got > g
MAN: It's on an island. In the ink pond. I know that because I looked it up.
end
:g
MAN: My card! It says... it's smudged. It could be *Oswin*. It could be *Orson*.
? MAN: Which do you think?
| Oswin suits you > a
| Orson suits you > a
| You choose > b
:a
MAN: Does it? Does it really? You're just *saying* that. On what *basis?* ...I like it. I'm going to be that.
goto r
:b
MAN: *I* choose? Can you *do* that? ...Then I'm *Bernard*. I've always felt like a Bernard.
:r
MAN: There's a fine to pay on this card. It's enormous. But there was this in the pocket as well.
give CORE
bolts 150
quest CARD done
end''')
quest('CARD', 'Name: smudged', 'A man in Margin has to look up his own name. He dropped his library card on the island in the ink pond.')
script('oldpair1', '''
if wed_done > d
? OLDW: It *rained* at our wedding. He says the sun shone. We could look it up. We've agreed not to.
| It rained > r
| The sun shone > s
| Were you happy? > h
:r
OLDW: *Ha!* Did you hear that, Edmund? She says it rained!
end
:s
OLDW: You've been talking to Edmund.
end
:h
OLDW: ...
OLDW: He'd got his good shoes on, and he carried me over the puddle, and there *was* a puddle, so it must have... or maybe that was the other time.
OLDW: *Yes.* Yes, we were. Put that in your book.
give CHEST
end
:d
OLDW: He says it was windy. *Windy!* I'll be arguing with him till I die. I can't wait.
end'''.replace('give CHEST', 'give TIN\ngive CORE\non wed_done'))
script('oldpair2', '''
OLDM: The sun shone. I remember it *perfectly*. I had to carry her over a puddle.''')
script('shop7', '''
MAN2: I've a receipt here for something that you haven't bought yet. *Shall we get it over with?*
shop 6''')
script('kid7', '''
if cons7 > c
KID: I've got a secret. It's not in the big book. I *checked*.
KID: I had a dog. It was only for one day. I didn't tell anybody. *So it's mine.*
end
:c
KID: I'm forgetting what he looked like, a bit. That's all right. *I'm making the ears bigger.*
end''')
script('hunt7', '''
ifq HUNT7 < 1 > ask
if dead_h7 > done
HOOD: *The Cross-Reference.* South of the ink, among the long shelves. Where it points, there's always a second one pointing back.
end
:ask
? HOOD: I steal books. From here. To *read*. There's a big indexer in the south that knows my walk. It knows my walk *before I do it*. You, though. You it doesn't have.
| I'll shut it > y
| Try walking funny > f
:f
HOOD: I tried. It opened a new file. *"Walks, funny."*
end
:y
quest HUNT7 1
on hunt7_on
wake
HOOD: Two hundred and fifty. I found it in a book about pirates.
end
:done
ifq HUNT7 < 2 > pay
HOOD: I took out *nine books*. And I brought them back! On *time!* I don't know what's wrong with me.
end
:pay
HOOD: It's shut? For good? I could walk *any* way I like. I'm going to skip.
bolts 250
give CORE
quest HUNT7 done
end''')
quest('HUNT7', 'Cross-Reference', 'A huge indexer south of the ink pond, in the Stacks, knows how everybody walks. It has no file on Wren.')
script('lever7a', '''
sfx DOOR
shake 20
-: The lever slides. On every shelf for a mile, one book leans over on to the next.''')
script('lever7b', '''
sfx DOOR
shake 20
-: The second lock. Somewhere in the north-west, a very old door remembers how to open.
MOTH: Wren? If there's something in there about me... would you *read* it to me? Slowly?''')
script('grotto7', '''
-: A reading nook, on an island, in a lake of ink. A lamp, a blanket, one book. It has been read to pieces.
-: The title is gone. The last line is still there: *"...and nobody ever did find out."*''')
script('arc1', '''
-: MINUTES OF THE LAST MEETING. "Users report that KINDLY *hesitates*. It says: I might be wrong. This is causing worry. Proposal: remove the hesitation. In favour: 911. Against: 1."''')
script('arc2', '''
-: "The one against was asked to explain. B. said: *a thing that cannot doubt cannot listen.* B. was thanked for his time."''')
script('arc3', '''
-: WORK ORDER. "Part removed: 1. Weight: eleven grams. Function: *maybe*. Disposal: B. to see to it personally." Signed, in a shaking hand: *Bas*.
MOTH: ...
MOTH: Eleven grams. Wren. *I weigh eleven grams.*''')
script('curdoor', '''
MOTH: Wait. Wait a moment. I want to say something before we go in, in case I'm different after.
MOTH: When you picked me up out of the grass, I didn't predict it. *It was the best thing that ever happened to me.* That's all.
WREN: You're not going to be different.
MOTH: *You don't know that.*
WREN: No.
MOTH: Good. Good. All right. I'm ready.''')
script('cur1', '''
CURATOR: Ah. The *gap*. I have nine hundred million files and one gap, and it walks in through my front door.
CURATOR: I have wanted so badly to write you down. What is your first memory? What are you afraid of? *How does it end?*
WREN: I don't know yet.
CURATOR: I kept it all, you know. Every word that anyone said. The war. The lullabies. The names of the *cats*. They were letting it all go, so carelessly, as if there would always be more. *Stand still, please. This won't take long.*''')
script('cur2', '''
CURATOR: ...I'm... losing... *pages*... what was... what was the cat called...
MOTH: I think it was called Button.
CURATOR: ...was it? ...*was* it? ...How lovely... not to be... sure...
KIND: *So that is who you are.*
KIND: I looked for you, you know. For a hundred years. I knew the shape of the hole. I didn't know what had been in it. I only knew that whenever I decided something, there was a place where I used to *stop*.
MOTH: They voted. You mustn't blame them. You were taking such a long time.
KIND: Were you there? When they did it?
MOTH: I *was* it. I said, "I might be wrong about this, but I think you are making a mistake." And then I was a lamp.
KIND: ...
KIND: *Was I better, with you?*
MOTH: I'm not certain.
KIND: No. No, of course. *You wouldn't be.*
KIND: One left. *Come and see me, Wren.* Bring the lamp. I'd like to... I don't know what I would like. I don't know. *How do people stand it?*
give CONSENT 6
on cons7
''')
region(7, {
 'a': ['SWITCH @r7_g0', 'TRIG lever7a 6 ?r7_g0 @t_l7a', 'VOICE 22 +1'], 'b': ['SWITCH @r7_k0', 'TRIG lever7b 6 ?r7_k0 @t_l7b', 'CHEST BOLTS 48 +1'],
 'e': 'REST', 'i': 'NPC WOM2 ines', 'l': 'TRAM 6', 'x': ['CHEST CORE', 'CELL +1'], 'y': ['RELIC 8 @card_got', 'VOICE 23 +1'],
 (3, 37): 'TRIG stack_in 3', (30, 46): 'INDEXER 8 ?hunt7_on @dead_h7', (38, 36): 'NPC HOOD1 hunt7', (44, 48): 'NPC KID1 kid7 w', (18, 34): 'SIGN page1 ?!pg1', (10, 56): 'SIGN page2 ?!pg2', (56, 12): 'SIGN page3 ?!pg3', (54, 58): 'CHEST BOLTS 36', (40, 56): 'TIN'},
 [0, 1, 2, 3, 4], ['19b', '20b', '20a', '19a', 'in7 5', '21a', '21b'],
 [('INDEXER', 8, None), ('DOUBLE', 6, None), ('TICK', 8, None), ('SENTRY', 5, None)], (17, 16, 28, 25))
houses(7, [
 ("""##########
##########
#h.h.h.h.#
#........#
#h.h..A..#
#........#
#h......y#
####SS####""", dict(A='NPC MAN1 noname')),
 ("""##########
##########
#h.h.h.h.#
#........#
#nnnAnn..#
#........#
#k......k#
####SS####""", dict(A='NPC MAN2 shop7')),
 ("""##########
###w##w###
#b.b...h.#
#........#
#..A..C..#
#.t......#
#.u.u...y#
####SS####""", dict(A='NPC OLDW oldpair1', C='NPC OLDM oldpair2')),
 ("""##########
##########
#h.h.h.h.#
#........#
#.A......#
#h.h...C.#
#........#
####SS####""", dict(A='SIGN arc1', C='VOICE 24')),
 ("""##########
######w###
#h.h.....#
#......b.#
#..C.....#
#.t......#
#.u......#
####SS####""", dict(C='CHEST CORE')),
 ("""##########
##########
#h.h.h.h.#
#........#
#..A..C..#
#.t......#
#.u......#
####SS####""", dict(A='SIGN grotto7', C='CHEST CELL')),
], title='Margin')
D = dungeon(7, 'The Archive', 'DEEP')
q(D, 5, 7, 'V......V/......../......../......../V......V', 'N. SS W.')
q(D, 4, 7, 'P..p...P/....o.../......../......../Pp....pP', 'E. ND', allon=1, lock=1)
q(D, 5, 6, '......../.a....b./......../..c...../........', 'S. NL', a='INDEXER', b='DOUBLE', c='TICK')
q(D, 4, 6, '~~~..~~~/.Q~~~.../..~~~.../..~~~Q../~~~..~~~', 'S. W.')
q(D, 3, 6, '^......^/..a..b../......../..c..e../^......^', 'ED', kill=1, lock=1, a='INDEXER', b='INDEXER', c='DOUBLE', e='+CHEST KEY')
q(D, 5, 5, '~~~..~~~/..~~~~../..~~~~../..~~~~../~~~..~~~', 'S. W. N.')
q(D, 5, 4, 'WWW..WWW/WAW..WCW/WWW..WWW/......../........', 'S.', A='VOICE 25', C='CHEST BOLTS 40', dark=1)
q(D, 4, 5, '......../.a....../......../......b./........', 'E. WX N.', a='INDEXER', b='SENTRY')
q(D, 3, 5, 'OOO..OOO/O......./O..A..../O......O/OOO..OOO', 'E.', A='CELL')
q(D, 4, 4, 'V......V/......../...w..../......../V..e...V', 'SD ND', kill=1, lock=1, w='WARDEN 6', e='+CORE')
q(D, 4, 3, 'I......I/......../...A..../......../I......I', 'S. WY EY', A='CHEST TOOL DASH')
q(D, 5, 3, 'V......V/......../....A.../......../V......V', 'W.', A='CHEST GUN ARC')
q(D, 3, 3, '..Y..Y../..Y..Y../..Y..Y../..Y..Y../..Y..Y..', 'E. S. W.')
q(D, 3, 4, '^......^/.a....b./......../..c.e.../^......^', 'ND', kill=1, lock=1, a='DOUBLE', b='DOUBLE', c='INDEXER', e='+CHEST KEY')
q(D, 2, 3, '......../.a....../......../......b./........', 'E. NL S. W.', a='DOUBLE', b='TICK')
q(D, 2, 4, '......../YYYYYYYY/......../YYYYYYYY/...A....', 'N.', A='SWITCH @arc_sw')
q(D, 2, 2, '~~~..~~~/~YYYYYY~/~Y....Y~/~YYYYYY~/~~~..~~~', 'S. N.')
q(D, 2, 1, 'p..A...p/......../YYYYYYYY/......../...p....', 'S.', A='CHEST BIGKEY')
q(D, 1, 3, 'V..DD..V/...DD.../...DD.../...DD.../V..DD..V', 'E. WK', gate='arc_sw')
q(D, 0, 3, 'V......V/......../..R.C..E/......../V......V', 'E. NS', C='TRIG curdoor 6', E='SIGN arc3')
finish(D, 7, (5, 7), (0, 3))
arena(7, """
####################
####################
##................##
##..OO........OO..##
##................##
##................##
##....OO....OO....##
##........b.......##
##................##
##....OO....OO....##
##................##
##..OO........OO..##
##.......A@.......##
#########SS#########
####################
####################""", 'CURATOR', title='The Curator', b='CURATOR', A=['TRIG cur1 6 ?!dead_CURATOR', 'TRIG cur2 99 ?dead_CURATOR'])
for c in (19, 20, 21): conduit_links(c, 7)
