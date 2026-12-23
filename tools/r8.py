"""Region 8: the Court. The town of Appeal, where everything is exactly fair; the Assize; Justice EVEN."""
from build import *
from fieldmap import region, houses, conduit_links, RG
from dgn import dungeon, finish, arena, q
from scr import script, quest
import story
story.GOALS += [('met_portia', 'Dash through the glass south of Margin and go down to Appeal, at the Court.'), ('r8_g1', 'Open the Assize: a drain in the west hedge leads to the first lever.'), ('r8_k0', 'Open the Assize: a drain in the east hedge leads to the second lever.'), ('cons8', 'Overturn the verdict: take the Consent of Law from Justice Even.')]
story.SHOPS.append([('TIN', 0, 20, None), ('CORE', 0, 700, 's7_core'), ('CORE', 0, 850, 's7_core2'), ('CELL', 0, 990, 's7_cell')])
script('court_in', '''
-: The hedges are cut to the millimetre. On the left there are eleven trees. On the right there are eleven trees. You find that you're walking exactly down the middle.
MOTH: I dropped a leaf. On purpose. Just the one. *I feel like a criminal.*''')
script('portia', '''
if cons8 > c
if met_portia > b
WOM: Next! ...Oh, you're not in the queue. *Nobody's* not in the queue. How did you do that?
WREN: I just walked past it.
WOM: *Past* it. Good grief. I'm *Portia*. I'm a barrister. I have fought four thousand and eleven cases before *Justice Even*, and I have lost every one of them, and every single time the verdict was *fair*. It's extremely annoying.
WOM: There weren't enough shoes last winter. So he gave everybody *one*. You see? You can't argue with it. *You just can't walk.*
? WOM: We signed because the judges were for sale, in the old days. I'd like you to know that.
| He can be beaten > y
| Fair isn't always good > g
:g
WOM: *Say that again.* Slowly. I want to write that down.
:y
WOM: He sits in the *Assize*, in the south-west. The levers are up on the *judges' lawn*. Go by the drains: there's one in the *west* hedge and one in the *east*.
WOM: He'll weigh you. If you lean too far to one side, *you'll know about it*.
on met_portia
end
:b
WOM: West drain, east drain. If anybody asks, you're *evidence*.
end
:c
WOM: I WON ONE! Case four thousand and twelve! I said, "he's only a boy, and he's sorry", and the judge said, *"oh, go on, then"!*
WOM: It was completely unfair. I've never been so happy in my life.
WOM: The *Crown* is west of here, past the scanner. It's been open since you came out. *It's waiting for you*, isn't it?
end''')
script('shoeman', '''
ifq SHOE < 1 > ask
ifq SHOE < 2 > chk
MAN: Left, right. Left, *right*. You never appreciate the right until you've had a year of left.
end
:ask
if cons8 > late
MAN: One shoe each. It's quite fair. I got a *right*. My neighbour got a right as well. We tried taking turns.
:late
? MAN: There's a *left* one. Somewhere. It fell off the cart that brought them, into the pond by the Assize. I dream about it. I'm not proud of that.
| I'll fish it out > y
| Hop > h
:h
MAN: I *do* hop. Have you any idea how fair hopping is?
:y
quest SHOE 1
end
:chk
if shoe_got > g
MAN: The pond in the south, by the Assize. There's a little island. *Brown. With a buckle.* You'll know it.
end
:g
-: He puts it on. He stands on both feet. He doesn't say anything for quite some time.
MAN: This isn't fair on the others, is it?
? MAN: ...Is it?
| Take turns > t
| Wear them. Go for a walk > w
:t
MAN: Two hours each. We'll make a *rota*. No. No, we won't. *We'll just ask each other.*
goto r
:w
MAN: I'll go and fetch everybody's shopping. That's what I'll do. *That's what they're for.*
:r
give CELL
bolts 120
quest SHOE done
end''')
quest('SHOE', 'The left one', 'Everybody in Appeal has one shoe. One more fell in the pond by the Assize, in the south of the Court.')
script('oldjudge', '''
ifq HAMMER < 1 > ask
ifq HAMMER < 2 > chk
OLDM: I let a man off this morning because he had a *kind face*. Terrible reason. I've been thinking about it all day. *That's the job*, you see. The thinking about it.
end
:ask
OLDM: I was a judge. I took a bribe, once. A ham. It was a *very* good ham. Then we voted for Even, and I voted for him too. I thought: he'll never want a ham.
? OLDM: They put my gavel away in the evidence store. North-west corner, behind the *scanner*. I'd like it back. Not to use. *To be ashamed of.*
| I'll bring it > y
| Was it worth it? > h
:h
OLDM: The ham? ...I've thought about it for thirty years. *No.* But only just.
:y
quest HAMMER 1
end
:chk
if gav_got > g
OLDM: Behind the scanner. It only opens for somebody with *real authority*. I haven't got any left.
end
:g
OLDM: They used it as a DOORSTOP?
OLDM: ...That's fair.
OLDM: Take these. I kept them back from a case, years ago, and I never told a soul. There. *Now I've told somebody.*
give CORE
give CORE
give CELL
quest HAMMER done
end''')
quest('HAMMER', 'A very good ham', "The old judge's gavel is in the evidence store, behind the scanner, in the north-west of the Court.")
script('trial', '''
if bun_done > d
WORK: *All rise.* The case of the bun. You there, you're not in the queue. You're the jury.
WORK: The boy took a bun. He says he was hungry. The baker says he was hungry *too*. Justice Even has ruled that they shall each have half a bun, *for ever*.
? WORK: How do you find?
| Guilty > g
| Not guilty > n
| Ask the baker > b
:g
WORK: He *is* guilty. Everyone agrees he's guilty. It doesn't seem to help.
end
:n
WORK: But he did take it. He's got *icing* on him.
end
:b
WORK: Ask the... nobody's ever... *Baker?*
MAN2: Me? Well. I'd have given him one. If he'd said. *I'd have given him two.* I've got a whole shop.
KID: ...I didn't know that you were allowed to *ask*.
WORK: Case... dismissed? Is that a thing? *I'm going to say it's a thing.*
give TIN
give CORE
on bun_done
quest BUN done
end
:d
WORK: I've got the next one here. Two sisters and a goose. *Would you mind?*
end''')
quest('BUN', 'The jury', 'There is a trial in the courtroom in Appeal, and it needs a jury.')
script('bunq', '''
quest BUN 1''')
for i, t in enumerate(["Seventy-two years I've been in this queue. I'm *fourth*.", "Do you know what this queue is for? ...No, I don't either. I was hoping that you'd say.", "I met my husband in this queue. He's behind me. *I'm not letting him in.*"]):
    script('queue%d' % (i+1), '''
if cons8 > c
%s: %s
end
:c
%s: %s
end''' % (['OLDW', 'MAN', 'WOM2'][i], t, ['OLDW', 'MAN', 'WOM2'][i], ["I got to the front! *There was nobody there!* I've been laughing since Tuesday.", "I left the queue. I just stepped *sideways*. I felt the wind on both sides of me.", "I let him in. *He went in front of me!* Seventy years, and that's what he does!"][i]))
script('shop8', '''
MAN2: Everything's the same price for everyone. *It's too much.*
shop 7''')
script('hunt8', '''
ifq HUNT8 < 1 > ask
if dead_h8 > done
HOOD: *The Bailiff.* On the long lawn, in the north. He won't chase you. He doesn't need to. He just *arrives*.
end
:ask
? HOOD: I stole a loaf. Forty years ago. I gave it back. I *baked him another one*. And the Bailiff still walks up and down outside, waiting for me to be sorry *enough*.
| I'll send him home > y
| Are you sorry? > s
:s
HOOD: Every day. It was a *small* loaf.
end
:y
quest HUNT8 1
on hunt8_on
wake
HOOD: Three hundred. I earned it. I want you to know that. *I earned every one.*
end
:done
ifq HUNT8 < 2 > pay
HOOD: I went out the front door. I'd forgotten which way it *opened*.
end
:pay
HOOD: There's nobody outside. I looked. I looked for an hour. *There's nobody outside!*
bolts 300
give CORE
quest HUNT8 done
end''')
quest('HUNT8', 'The Bailiff', 'A giant bailiff walks up and down the long lawn, in the north of the Court, waiting for one man to be sorry enough.')
script('lever8a', '''
sfx DOOR
shake 20
-: The lever has a little scale on it. It wants a weight on each side. You just *pull* it.''')
script('lever8b', '''
sfx DOOR
shake 20
-: The second lock gives. A bell rings eight times on the left, and then, to be fair, eight times on the right.''')
script('grotto8', '''
-: A room full of wigs. On the wall, in chalk: *THE REAL COURT. WEDNESDAYS.* There are eleven chairs in a circle, and none of them is higher than the others.''')
script('ass1', '''
-: "THE LAW. 1. Everybody shall be treated the same." There is no 2. *There is a lot of space where a 2 might go.*''')
script('ass2', '''
-: THE CASE OF THE CHILD ON THE DOORSTEP. "Unregistered. No name. Verdict: she shall be found, and helped." Stamped every year for nineteen years: *NOT FOUND.*
MOTH: It wasn't hunting you, Wren. It wanted to know if you were *cold*.''')
script('ass3', '''
-: The last page of the rulings. "KINDLY v. THE PEOPLE. Question: did they consent? Finding: *yes*. Question: could they take it back? Finding:" and then nothing. *Somebody never finished the sentence.*''')
script('evendoor', '''
MOTH: Two big pans and one big sword. He's weighing something. *He's weighing us.*
MOTH: Hit him on both sides, Wren. The same on each. I think it's the only thing he can't argue with.''')
script('even1', '''
EVEN: The court is in session. You are charged with *unfairness*. How do you plead?
WREN: ...Guilty?
EVEN: That is... you are meant to say "not guilty". There is a *procedure*.
WREN: I took the harvest from people who were fed. I woke people who were asleep. Some of them got hurt. *It wasn't fair.* I'd do it again.
EVEN: Then you show no remorse.
WREN: I show loads. *I just don't think it goes in a scale.*
EVEN: EVERYTHING goes in a scale. If it does not, then who decides? *Who DECIDES?*''')
script('even2', '''
EVEN: ...the pans... they're... *level*...
WREN: Yes.
EVEN: ...then... I find... for... *oh, go on, then*...
KIND: *That was all of them.*
KIND: Eight sheets of paper. I have nothing now that anybody gave me. I still have the lights on. I'm still holding the bridges up. *If I let go, things will fall.* I don't know what to do. I'm not allowed to do anything, and I'm not allowed to do nothing.
KIND: You had better come up, Wren. I've opened the doors. *All the way.* I would like it very much if somebody would tell me what they want.
MOTH: It's frightened.
WREN: So am I.
MOTH: *Good.* Then we'll all be careful.
give CONSENT 7
on cons8
on r8_g0
on r2_g0
''')
region(8, {
 'a': ['SWITCH @r8_g1', 'TRIG lever8a 6 ?r8_g1 @t_l8a', 'VOICE 26 +1'], 'b': ['SWITCH @r8_k0', 'TRIG lever8b 6 ?r8_k0 @t_l8b', 'CHEST BOLTS 56 +1'],
 'e': 'REST', 'i': 'NPC WOM1 portia', 'l': 'TRAM 7', 'x': ['RELIC 9 @gav_got', 'VOICE 27 +1'], 'y': ['RELIC 11 @shoe_got', 'CORE +1'],
 (17, 5): 'TRIG court_in 3', (44, 15): 'BAILIFF 8 ?hunt8_on @dead_h8', (42, 34): 'NPC HOOD2 hunt8', (32, 34): 'NPC OLDW queue1', (34, 34): 'NPC MAN1 queue2', (36, 34): 'NPC WOM2 queue3', (4, 36): 'CHEST CELL ?r8_g0', (56, 58): 'CHEST BOLTS 44', (6, 58): 'TIN'},
 [0, 1, 2, 3, 4, 5], ['22b', '23b', '23a', '22a', 'in8 6', '24a', '24b'],
 [('GAVEL', 7, None), ('GAZE', 6, None), ('USHER', 6, None), ('BAILIFF', 3, None), ('SENTRY', 4, None)], (11, 12, 23, 21))
houses(8, [
 ("""##########
##########
#k..F...k#
#........#
#.A....C.#
#.t....t.#
#.u....u.#
####SS####""", dict(A='NPC WORK1 trial', C='NPC KID1 trial', F=['NPC MAN2 trial', 'TRIG bunq 9'])),
 ("""##########
##########
#h.k.k.h.#
#........#
#nnnAnn..#
#........#
#k......k#
####SS####""", dict(A='NPC MAN2 shop8')),
 ("""##########
###w##w###
#b.h...v.#
#........#
#...A....#
#.t......#
#.u.....y#
####SS####""", dict(A='NPC MAN3 shoeman')),
 ("""##########
###w##w###
#h.h.b..h#
#........#
#..r.....#
#....A...#
#y......y#
####SS####""", dict(A='NPC OLDM oldjudge')),
 ("""##########
##########
#k.k.k.k.#
#........#
#.A....C.#
#........#
#k.k.k.k.#
####SS####""", dict(A='VOICE 28', C='CHEST CORE')),
 ("""##########
###w##w###
#b.b...h.#
#........#
#....A...#
#.t......#
#.u.u...y#
####SS####""", dict(A='NPC WOM3 queue3')),
 ("""##########
##########
#u.u.u.u.#
#........#
#u.A..C.u#
#........#
#u......u#
####SS####""", dict(A='SIGN grotto8', C='CHEST CELL')),
], title='Appeal')
D = dungeon(8, 'The Assize', 'DEEP')
q(D, 1, 7, 'V......V/......../.C....../......../V......V', 'N. SS', C='SIGN ass1')
q(D, 1, 6, 'P......P/......../..I..I../......../P......P', 'S. W. E. NL')
q(D, 0, 6, '^......^/..a..b../......../..c..e../^......^', 'ED', kill=1, lock=1, a='GAVEL', b='USHER', c='USHER', e='+CHEST KEY')
q(D, 2, 6, 'p.YYYY../..Y__Y../..Y__Y../..YYYY../.......p', 'W. ED', allon=1, lock=1)
q(D, 3, 6, '^......^/..a...../......../.....b../^..e...^', 'WD ND', kill=1, lock=1, a='BAILIFF', b='GAZE', e='+CHEST KEY')
q(D, 3, 5, '......../________/________/________/.a....b.', 'S. N.', a='GAZE', b='USHER')
q(D, 3, 4, '..X..X../..X..X../..X..X../..X..X../..X..X..', 'S. W.')
q(D, 2, 4, 'OOO..OOO/O......./O..A..../O..C...O/OOO..OOO', 'E. NZ', A='CHEST CORE', C='CHEST BOLTS 50')
q(D, 1, 5, '..>>>>../......../^^....^^/......../..<<<<..', 'S. N.')
q(D, 1, 4, 'P......P/......../...w..../......../P..e...P', 'SD ND', kill=1, lock=1, w='WARDEN 7', e='+CORE')
q(D, 1, 3, 'I......I/......../...A..../......../I......I', 'S. WZ EZ', A='CHEST TOOL WRIT')
q(D, 0, 3, 'V......V/......../.A..C.../......../V......V', 'E.', A='CELL', C='CHEST BOLTS 50')
q(D, 2, 3, '......../.a....b./......../.b....a./........', 'W. N. EL S.', a='GAVEL', b='SENTRY')
q(D, 2, 2, '~~~~~~~~/~~~A~~~~/~~~~~~~~/~~~~~~~~/~~....~~', 'S.', A='SWITCH @ass_a')
q(D, 3, 3, 'l......l/..Z..Z../..Z..Z../..Z..Z../l......l', 'W. E.', allon=1)
q(D, 4, 3, '......../.V....V./......../.V....V./........', 'W. N. S. EK')
q(D, 4, 4, '^......^/.a....b./......../..c.e.../^......^', 'ND', kill=1, lock=1, a='BAILIFF', b='GAVEL', c='GAZE', e='+CHEST KEY')
q(D, 4, 2, '......../.a....../......../......b./........', 'S. WD', gate='ass_a', a='USHER', b='USHER')
q(D, 3, 2, '......../._____../._____../._____../........', 'E. NL')
q(D, 3, 1, 'A.X...../####ZZZZ/......../YYYYYYYY/........', 'S.', A='CHEST BIGKEY')
q(D, 5, 3, 'V......V/......../..R.C..E/......../V......V', 'W. NS', C='TRIG evendoor 6', E='SIGN ass3')
finish(D, 8, (1, 7), (5, 3))
arena(8, """
####################
####################
##P..............P##
##................##
##................##
##................##
##........b.......##
##................##
##................##
##................##
##................##
##................##
##P......A@......P##
#########SS#########
####################
####################""", 'EVEN', title='Justice Even', b='EVEN', A=['TRIG even1 6 ?!dead_EVEN', 'TRIG even2 99 ?dead_EVEN'])
for c in (22, 23, 24): conduit_links(c, 8)
