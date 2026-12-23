"""Dot, who draws places. She is always there first."""
from scr import script
GO = '''
sfx TADA
warp c%d 1 9 3
end'''
def dot(n, hello, ask, yes, no, no2, gift, hat, again, coins):
    """hello: the first time. gift: when Wren has come out at the other end. again: from then on. coins: when not one coin was left behind"""
    c = 27+n
    script('dot%d' % n, '''
if hat%(n)d > old
if chalk%(n)d > gift
if dot%(n)d_met > again
%(hello)s
on dot%(n)d_met
goto ask
:again
DOT: %(no2)s
:ask
? DOT: %(ask)s
| %(yes)s > go
| %(no)s > no
:no
DOT: That's all right. It isn't going anywhere. It's a wall.
end
:gift
%(gift)s
give HAT %(h)d
if star%(c)d > coins
%(hat)s
end
:old
if dotc%(n)d > ask2
if star%(c)d > coins
:ask2
? DOT: %(again)s
| Once more > go
| Not now > no
:coins
DOT: %(coins)s
bolts 100
on dotc%(n)d
end
:go''' % dict(n=n, c=c, h=n-1, hello=hello.strip(), ask=ask, yes=yes, no=no, no2=no2, gift=gift.strip(), hat=hat.strip(), again=again, coins=coins)+GO % c)
dot(1, '''
DOT: Shh. I'm not finished. ... There. *Now* I'm finished.
DOT: I'm Dot. I draw places. All the real ones are taken.
WREN: It's a wall.
DOT: It's a wall *from there*.
DOT: It has a button in it. Everybody asks me what the button does. Nobody ever just *jumps on it*.''',
 'You can go in, if you wipe your feet.', "I'll wipe them", 'Not now', 'It is still wet in the corners, but you can go in.', '''
DOT: You came out at the *other side*! Nobody ever does that. Percy got stuck at the second jump and cried. I'm not supposed to tell.
DOT: An explorer needs a hat. I made this one out of the list of everybody who isn't on the list.''',
 'DOT: Press *START* and look at your *GEAR* if you want to take it off. But why would you?',
 'There are coins in the corners. Did you see the corners?', "You got *every* coin? Even the ones I drew by accident? Then you can keep them. They're real if you're careful.")
dot(2, '''
WREN: Weren't you in Underleaf just now?
DOT: Yes.
WREN: How did you get here before me?
DOT: I left earlier.
DOT: They're all asleep here, so I drew what they're dreaming. It's the *moon*. You weigh nothing at all. Try not to sneeze.''',
 'Do you want to be light for a bit?', 'Yes, please', 'Heavy is fine', 'The moon is still up.', '''
DOT: You were gone for ages. Did you jump very high? I drew the sky extra tall, but then the wall stopped.
DOT: This is my brother's nightcap. He can sleep *standing up*.''',
 'DOT: Put it on and *stand quite still*. The machines think that you are asleep, and they are ever so careful not to wake people.',
 'The moon has a back. Most people never look.', "All of them? From the *moon*? I'll tell my brother. When he wakes up.")
dot(3, '''
WREN: Dot?
DOT: They have a whistle here that tells you when to stop playing. I don't think they've understood whistles.
DOT: I made a castle out of springs. It isn't a good castle for being *in*. It's a very good castle for *leaving*. Hold *A* when you land.''',
 'Shall we go in? Shall we? Shall we?', 'We shall', 'My knees hurt', 'Boing.', '''
DOT: Boing! I heard you from out here. You go *boing* and then you go *aah*.
DOT: The man with the moustache gave me his lamp. He stopped work yesterday. He said, what do I do *now*? I said, you could give me your lamp.''',
 'DOT: It lights up *all* the dark. Not just some of it.',
 'Bouncy again? I put the bounce back in.', 'Every single one! You must be very tired of going up.')
dot(4, '''
DOT: A nurse took my temperature. It was *normal*. I've never been so insulted.
WREN: You could have told me that you were coming here.
DOT: You could have asked.
DOT: In this one the floor is hot. You know that game. *Everybody* knows that game. The nurses know it too, only they call it a regulation.''',
 'Ready? One, two...', 'Three!', 'Two and a half', "Don't touch the floor. Starting *now*.", '''
DOT: Not even one toe? Show me your shoes. ... Hm. They're a *bit* warm.
DOT: I drew a plaster on my knee and it stopped hurting. They said that isn't how it works. But it *is*, though.''',
 'DOT: It is a proper nurse hat. Hearts and tins make you *twice* as better.',
 'Hot again. I checked with my hand.', 'All the coins, and no plaster. You are *very* normal.')
dot(5, '''
WREN: This is the top of the *sky*. There is no way up here without a kite.
DOT: That's what I thought, too.
WREN: So how did...
DOT: Do you want to talk, or do you want to see it? It has *wind*.
DOT: It blows for a bit and then it has a rest. I had to do the noise myself. Fff. Fffffff.''',
 'Hold on to something?', 'Holding on', "I'll wait inside", 'Fffffff.', '''
DOT: Your hair's gone funny. It suits you.
DOT: This is *Gerald*. He's a frog and he's also a hat. He isn't a bit afraid of water.''',
 "DOT: If you fall in something while he's on your head, it doesn't hurt. He *likes* it. Pits as well. He's a very brave frog.",
 'Gerald wants to go again. I can tell.', 'Gerald counted them. He says that is all of them. He can only count to four, but he was very sure.')
dot(6, '''
DOT: They said, you have to have fun. I said, I'm having it *already*. They said, no, the other kind.
WREN: You shouldn't be here. It isn't safe.
DOT: *You're* here.
DOT: In this one everybody gets in your way. Then you touch the star, and then you get in *theirs*.''',
 'It goes like this: la la la LA la. Ready?', 'La la LA', 'I am too shy', 'The band is waiting.', '''
DOT: Did they all fall over? Did they go *wheee*?
DOT: You get the party hat. It's for whoever makes the most mess.''',
 'DOT: If you hop on lots of them in a row, you get *double*. And there are bits of paper. I put the bits in myself.',
 'They have all got up again. They want to know if you are coming back.', 'All of the coins *and* all of the mess! You should have two hats. You have only got one head.')
dot(7, '''
DOT: There's a book about me in here. It's two pages long. It says that I'm *eight*, and that I'm *no trouble*.
DOT: I have never been so cross in my life.
WREN: Is that why this one is...
DOT: Somebody rubs out the wall behind you while you're still in it. *Don't look back.* I drew it when I was cross.''',
 "It's a bit fast. Are you a bit fast?", 'I am very fast', 'Not today', "I'm still a little bit cross.", '''
DOT: I'm not cross any more. I watched you run and I laughed.
DOT: I took this hat out of a book. The man in it was so rich that nobody ever let him pay for anything.''',
 'DOT: Wear it when you go *shopping*. A quarter off. You have to look bored, though. ... No. *More* bored.',
 'Shall I be cross again? I can be, if you like.', "While it was all being *rubbed out*? I'm going to write that in my book. It'll be three pages.")
dot(8, '''
DOT: I have been charged with *drawing on a wall*. I said, which wall? So they all went out to look, and it wasn't a wall any more.
WREN: Dot. How do you keep getting here before me?
DOT: You keep stopping to talk to people.
DOT: Stomp on one. Then *walk into it*. That's all I'm going to say.''',
 'Do you want to knock everything over?', 'I do', 'I am very tidy', 'I stood them all up again. It took *ages*.', '''
DOT: That was SO loud. The one with the hammer said "order", and I said "ten pins, please".
DOT: He gave me his wig. I think he was crying. It might have been the wig.''',
 'DOT: It makes you very hard to argue with. When you say *NO*, it counts for *two*.',
 'They are all standing up straight. It looks awful. Go on.', "Every coin and every pin. Nobody's *ever* been this untidy. I'm so proud.")
dot(9, '''
WREN: Dot. This is the inside of its *head*. *How* are you here?
DOT: I draw places. A *door* is a place. It's only a very thin one.
WREN: ... You could have come in here the whole time.
DOT: Nobody asked. Everybody always asks what the *button* does.
MOTH: I would like it written down somewhere that we took the stairs.
DOT: It talked to me, you know. It wanted to know what the drawings are *for*. I said, they're not for anything. It has been quiet ever since.
DOT: This one's got everything in it. It is all I know so far.''',
 'Will you go in one more time?', 'One more time', 'In a minute', 'I kept the light on for you.', '''
DOT: That's the best anybody has ever done it. I only had eight, so I had to make up what *best* is.
DOT: I was going to keep these. They're the best thing I've ever made. But you're the one who has to *run*.''',
 "DOT: Go on. I'll wait here. If it goes dark, I'll draw a window.",
 'It is still all here. So am I.', "You didn't miss *anything*. That's what I'm going to draw next. Somebody who didn't miss anything.")
HATS = [('Paper Hat', 'Stomps throw you higher.'), ('Nightcap', "Stand still, and machines don't see you."), ("Miner's Lamp", 'No dark is dark.'), ("Nurse's Cap", 'Hearts and tins heal twice as much.'), ('Gerald', 'Falling into things does not hurt.'),
 ('Party Hat', 'Double pay for hops and kicks in a row.'), ('Top Hat', 'Shops take a quarter off.'), ("Judge's Wig", 'Every NO counts for two.'), ('Bunny Ears', 'You walk and run faster.'), ('The Odd One', 'All nine hats at once. It giggles.')]
for i, (n, t) in enumerate(HATS): script('i_hat%d' % i, '-: *%s.* %s' % (n, t))
