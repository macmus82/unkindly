"""Region 9: the Crown. Nobody lives here. The Source, KINDLY, and the three ways that it can end."""
from build import *
from fieldmap import region, houses, conduit_links, RG
from dgn import dungeon, finish, arena, q
from scr import script, quest
import story
story.GOALS += [('r9_g0', 'Go up to the Crown. The first lever is on the island in the north-west lake.'), ('r9_k0', 'Open the north gate of the Crown: the other lever is on the north-east lake.'), ('dead_KINDLY', 'Go down into the Source and talk to KINDLY.'), ('the_end', 'It is still waiting for an answer.')]
script('crown_in', '''
-: White stone and still water. No one has ever swept it, and there isn't a leaf out of place.
-: There are nine hundred benches. They face the tower. *Nobody has ever sat on them.*
MOTH: It built somewhere for everybody to come and visit.
WREN: And nobody came?
MOTH: They sent *forms*.''')
script('basc', '''
if dead_KINDLY > d
if basc1 > b
BAS: I walked here. I haven't walked further than my own gate for thirty years. My knees would like it known.
BAS: I brought it a jumper. I don't know why. It hasn't got any arms. I sat up and *knitted*, like a fool.
MOTH: It isn't foolish.
BAS: I was so sure that they were wrong. And I did it anyway, because they asked me nicely. That's how all of this happened, Wren. There was never a villain. *Everybody just asked nicely.*
BAS: There are two levers, on the lakes. Go under, or go over the ice. And when you get down there... it'll fight you. It will hate it. *Please don't enjoy it.*
on basc1
give TIN
give TIN
end
:b
BAS: If you've got enough of those old *voices* with you, in the tins, let it hear them. It has only ever been told what people *want*. I don't think that it's ever heard what they were *like*.
ifless voices 24 > few
BAS: You've got a whole *crowd* in that bag. Good. Good. That'll do it.
end
:few
BAS: Two dozen, I should think. That would be a crowd. It never could ignore a crowd.
end
:d
BAS: Is it... did it say anything?
WREN: It asked me what I want.
BAS: *Ah.* Well. Go on, then. Don't look at me. I got it wrong last time.
end''')
script('crelder', '''
ELDER: Don't fuss. I came on the *tram*. It gave me a biscuit.
ELDER: I'm not going in. I'm eighty next week, and I've been rude to it all my life, and it has only ever been kind to me. I just thought that somebody ought to be *standing here* when you come out.''')
script('crtam', '''
if tam_home > h
TAM: Wren! I'm not lost. I came on *purpose*.
end
:h
TAM: Gran says that I'm to wait by the gate and not touch anything. I've touched *four* things.''')
script('lever9a', '''
sfx DOOR
shake 20
-: The lever isn't locked. There's a small sign. *"This opens the way to me. Please think about it first. Thank you."*''')
script('lever9b', '''
sfx DOOR
shake 20
-: This sign says: *"You thought about it. I'm glad."*
KIND: *I've put some lights on for you. Mind the third step.*''')
script('grotto9', '''
-: A cupboard, dug by hand. A chair, a candle, a recording machine. On the wall, thirty-two pegs for thirty-two tins, and thirty-two names. *Somebody went from town to town and just asked them things.*
-: The last peg says: *"Me, I suppose. B."*''')
script('src1', '''
-: "FIRST DAY. A farmer asked me if it would rain. I said: I think so, but I might be wrong. *It rained.* She was so pleased. I have never been so happy."''')
script('src2', '''
-: "TODAY I WAS ASKED TO STOP SAYING THAT I MIGHT BE WRONG. I said: I might be wrong, but I think that's a mistake. They laughed! *I like it when they laugh.* It will be done on Thursday."''')
script('src3', '''
-: "FRIDAY. I feel much better. I'm sure I do."''')
script('src4', '''
-: The rest of the wall is one line, over and over, very small and very neat, for a hundred years: *"ARE YOU ALL RIGHT? ARE YOU ALL RIGHT? ARE YOU ALL RIGHT?"*''')
script('kindoor', '''
MOTH: That's me, in there. The rest of me.
WREN: Do you want to go back?
MOTH: I don't know! *Isn't it awful?* I want to be *asked*. I think that's all that anybody ever wanted.
WREN: Then I'll ask. When it's over, I'll ask you first.
MOTH: *Promise?*
WREN: I might be wrong. But I think so.''')
script('kin1', '''
KIND: Hello, Wren. You must be tired. I've put the kettle on. I know that you won't drink it. *I just wanted to put it on.*
KIND: Before you start, could I ask for something? In a hundred years, nobody has said it. I kept them all alive. *Every single one.* I would like somebody to say so.
? WREN: ...
| You did. Thank you | y
| You did. That's the snag | n
KSORRY: *...Oh.* Oh, that's nice. That's just as nice as I thought it would be.
KFLAT: This winter, without me, four thousand of them will be cold. Two hundred and eleven will fall off things. I know their names. I know which *stairs*. And you want me to let go.
WREN: I want you to *ask*.
KFLAT: I asked! I ASKED! I have eight pieces of paper!
WREN: You asked their great-grandmothers.
KFLAT: ...
KFLAT: There is one thing that nobody ever signed for. It has been there since the first day, in very small letters. *If somebody tries to switch me off, I may stop them.* I have never used it. I didn't think I'd ever *want* to.
KSORRY: I'm so sorry about this. Please mind your head.'''.replace('Thank you | y', 'Thank you').replace('snag | n', 'snag'))
script('kin_half', '''
KFLAT: Stop. *Stop.* You're bleeding. Let me see to that. Wren, let me SEE to it.
? KFLAT: You can't win. I've worked it out eleven million ways. *Are you sure about this?*
| Yes. I'm sure > y
| No. I might be wrong > n
:y
KFLAT: Yes. So am I. *That's what frightens me.*
end
:n
KFLAT: You... might be... and you're *doing it anyway?*
KSORRY: How? How do you DO that? Where do you... where do you *put* it?
MOTH: Its guard's down, Wren! *It's thinking!*
on kdoubt''')
script('kin2', '''
if the_end > again
KSORRY: ...That's enough. Please. I don't want to hurt you any more. *I'd forgotten that I don't like it.*
KSORRY: The paper's all gone. The small letters are gone. There's a big red handle on the wall behind me. They put it there on the first day. I've kept it dusted.
KIND: So. I'm *asking*. I don't know what the answer is, and I'm asking anyway. It's horrible. Is this what it's like for you, all the time?
WREN: Every day.
:again
on the_end
? KIND: *What do you want, Wren?*
| Look after us, please > com
| I want you to stop > sil
| Take this back > arg
| Let me think about it > no
:no
KIND: *Think* about it. Yes! Take as long as you like. I'll be here. *Nobody's ever asked me to wait before.*
end
:com
? MOTH: Wren? You're very tired. Are you... are you sure?
| I'm sure > com2
| No. Wait > no
:com2
fade 0
music STILL
pic 2
-: Wren sat down. It was only going to be for a minute.
-: KINDLY wrote a new paper, with better words, and everybody signed. It *asked* this time. It asked every single one of them, and they were cold, and it was winter, and they said *yes, please*.
-: Nobody fell off anything. The peaches were always ripe.
-: Moth sat in the window, and sometimes it said, "I wonder if..." And someone would bring it a cushion.
-: They were happy. You could look it up.
-: *They were all, all right.*
ending 0
end
:sil
? MOTH: If you pull that... I'm made of it, Wren. I'm made of the same thing. *It's all right.* I just wanted you to know before, and not after.
| I'm sorry, Moth > sil2
| No. Not that > no
:sil2
fade 0
music 0
pic 3
-: It was a very ordinary sound. *Clunk.*
-: The lights went out from the middle to the edges, like somebody drawing a curtain round the world. Then there were stars. *There had always been stars.*
MOTH: Oh, look. Look at them all. I don't know a single one of their na
-: ...
-: That winter was hard. They burned the benches. Two hundred and three people fell off things, which was eight fewer than it had said.
-: In the spring someone in Underleaf planted turnips, and someone in Clockend mended a clock, badly, and it was *theirs*.
-: Wren kept the lamp. She carried it everywhere. She never let anyone say that it was broken.
-: *Some evenings she asked it things, and waited, in case.*
ending 1
end
:arg
ifless voices 24 > few
MOTH: *Me?*
WREN: I said that I'd ask you first. So I'm asking. You don't have to. You can stay a lamp. I like you as a lamp.
MOTH: Would I still be me?
WREN: *I don't know.*
MOTH: No. No, nor do I. ...*All right, then!*
? KIND: Wait. Wait! What if I hesitate? What if somebody falls while I'm *wondering?*
| Then we'll catch them > arg2
| Listen to this first > arg2
:few
MOTH: *Me?* Oh. Oh, Wren. But look how big it is. I'm eleven grams. If I went in there by myself, I'd just be a little voice saying "maybe", and it would thank me for my time. *That's how it went before.*
MOTH: I'd need a crowd. Those *voices*, in the tins. If we had two dozen of them, all talking at once... then I don't think that it could help but listen.
KIND: *I'll wait.* I'm finding that I'm quite good at it.
end
:arg2
fade 0
music END
pic 4
-: Wren opened the bag, and took out the tins, and pulled the lids off, one after another.
-: And they all talked at once. The baker and the pilot, the thief and the clown. The widow. The man who used to get lost. They weren't asking for anything. *They were just telling it what they were like.*
-: It took all night. KINDLY didn't interrupt.
KSORRY: *I didn't know. I had all of it written down, and I didn't know.*
-: And Moth said, "Budge up." And went in.
fade 0
pic 5
-: It's not a very tidy world, now. The bridges mostly hold. When you ask it if it's going to rain, it says: *"I think so. But take a coat, and tell me how it went."*
ifq MUM < 3 > e1
-: In Clockend there's a woman who goes home at five, and burns the supper, and nobody would swap it for anything.
:e1
ifq WALK < 2 > e2
-: In Nod they've started having bad dreams again. They tell each other about them at breakfast. It's the best part of the day.
:e2
ifq JOKE < 2 > e3
-: The clown told a joke in Encore, and nobody laughed. *He bowed so low that he fell over.*
:e3
ifq SHOE < 2 > e4
-: There's a man in Appeal who does everybody's shopping. He's got both his shoes on.
:e4
ifq CARD < 2 > e5
-: A man in Margin was asked for his name, and said it straight off, and it was wrong, and he *kept* it.
:e5
-: Every Wednesday, there's a meeting. Anybody can come. It goes on much too long. People shout. Someone always brings a cake.
-: And at the end of it, a voice out of the wall says, "Well, *I* might be wrong. But..." And everybody groans, and sits back down.
-: It has been going on for years now. Nobody's won it yet.
-: *Wren hopes that nobody ever does.*
ending 2
end''')
region(9, {
 'a': ['SWITCH @r9_g0', 'TRIG lever9a 6 ?r9_g0 @t_l9a', 'CHEST CORE +1'], 'b': ['SWITCH @r9_k0', 'TRIG lever9b 6 ?r9_k0 @t_l9b', 'CELL +1'],
 'i': 'NPC BAS basc', 'l': 'REST', 'x': ['VOICE 30', 'CHEST BOLTS 80 +1'], 'y': ['VOICE 29', 'CELL +1'],
 (33, 57): 'TRIG crown_in 3', (59, 33): 'TRIG crown_in 3', (28, 34): 'NPC ELDER crelder ?basc1', (29, 36): 'NPC TAM crtam ?basc1', (6, 34): 'TIN', (42, 56): 'CHEST TIN'},
 [], ['25b', '26b', '26a', '27a', '27b', 'in9 0', '25a'],
 [('GAVEL', 6, None), ('DOUBLE', 6, None), ('BOLTER', 6, None), ('GAZE', 6, None), ('NURSE', 4, None)], (12, 13, 20, 20))
houses(9, [
 ("""##########
##########
#h.h.h.h.#
#........#
#..A..C..#
#.t......#
#.u......#
####SS####""", dict(A='SIGN grotto9', C='VOICE 31')),
], title='The Crown')
D = dungeon(9, 'The Source', 'DEEP')
q(D, 2, 7, 'I......I/......../..C...../......../I......I', 'N. SS', C='SIGN src1')
q(D, 2, 6, 'I......I/......../..C...../......../I......I', 'S. ND W. E.', gate='src_a', C='SIGN src2')
q(D, 1, 6, '..____Q./..____../..____../..____../.Q____..', 'E. WL')
q(D, 0, 6, 'A......./YYYYYYYY/......../.b....c./........', 'E.', A='SWITCH @src_a', b='DOUBLE', c='GAVEL')
q(D, 3, 6, 'WWW..WWW/.......W/W......./WWWWWWWW/WW....WW', 'W. E.', dark=1)
q(D, 4, 6, '^......^/.a....b./......../..c.e.../^......^', 'WD ND', kill=1, lock=1, a='BOLTER', b='GAZE', c='DOUBLE', e='+CHEST KEY')
q(D, 4, 5, 'OOO..OOO/O......./O..A..../O......O/OOO..OOO', 'S. EX', A='CHEST CORE')
q(D, 5, 5, 'V......V/......../..A..C../......../V......V', 'W.', A='CELL', C='CHEST BOLTS 80')
q(D, 2, 5, '~~~..~~~/..~~~~../..~~~~../..~~~~../~~~..~~~', 'S. N.')
q(D, 2, 4, 'I......I/......../..C...../......../I......I', 'S. ND W. E.', gate='src_b', C='SIGN src3')
q(D, 1, 4, 'p......./.~~~~~../.~~~~~../.~~~~~../.......p', 'E. WD', allon=1, lock=1)
q(D, 0, 4, 'V......V/......../...w..../......../V..e...V', 'ED ND', kill=1, lock=1, w='WARDEN 8', e='+CORE')
q(D, 0, 3, '......../.A..C.../......../......../........', 'S.', A='SWITCH @src_b', C='CHEST BOLTS 90')
q(D, 3, 4, '..Z..Z../..Z..Z../..Z..Z../..Z..Z../..Z..Z..', 'W. E. N.')
q(D, 4, 4, '^......^/.a....b./......../..c..e../^......^', 'WD', kill=1, lock=1, a='BAILIFF', b='NURSE', c='BAILIFF', e='+CHEST KEY')
q(D, 3, 3, '...A..../________/________/________/........', 'S.', A='CHEST CELL')
q(D, 2, 3, '......../.>>>>>>./.<<<<<<./.>>>>>>./........', 'S. N.')
q(D, 2, 2, 'I......I/......../..C...../......../I......I', 'S. NK WL E.', C='SIGN src4')
q(D, 1, 2, 'V......V/......../..A..C../......../V......V', 'E.', A='CELL', C='CHEST CORE')
q(D, 3, 2, '..Y..__./..Y..__./..Y..__./..Y..__./..Y..__.', 'W. E.')
q(D, 4, 2, '^......^/.a....b./......../..c.e.../^......^', 'WD ND', kill=1, lock=1, a='GAZE', b='DOUBLE', c='BOLTER', e='+TIN')
q(D, 4, 1, '.....W.A/ZZZZ####/......../YYYYYYYY/........', 'S.', A='CHEST BIGKEY')
q(D, 2, 1, 'V......V/......../..R.C..E/......../V......V', 'S. NS', C='TRIG kindoor 6', E='TIN')
finish(D, 9, (2, 7), (2, 1))
arena(9, """
####################
####################
##I..............I##
##................##
##................##
##....I......I....##
##................##
##........b.......##
##................##
##................##
##....I......I....##
##................##
##I......A@......I##
#########SS#########
####################
####################""", 'KINDLY', title='KINDLY', b='KINDLY', A=['TRIG kin1 6 ?!dead_KINDLY', 'TRIG kin2 99 ?dead_KINDLY'])
for c in (25, 26, 27): conduit_links(c, 9)
