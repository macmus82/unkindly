"""One thing for another: a turnip on a string goes from town to town and becomes something else in every one of them. In the end only the string is left, and that is the best of all."""
from scr import SCR, quest
S = [      # who, once they have said what they have to say, the words
 ('farmer', 'cons1', '''
MAN: *Shh.* Don't look at it. There. That's the last turnip in the world, and they'll be back for it.
MAN: Take it a long way away. I've put it on a *string*, so you can walk it.
WREN: It's a turnip.
MAN: It's a *nervous* turnip.
sfx GET
-: You are now walking a turnip.'''),
 ('vesper', 'met_vesper', '''
if c2_thanks > zz
OLDW: Who's that behind you?
WREN: It's a turnip.
OLDW: Does it *sleep?*
WREN: I don't think so.
OLDW: Forty-one years, and nobody to sit up with. ...Hello, you. Oh, isn't he a good *listener?*
OLDW: Have my *alarm clock*. It goes off every night at three. In all these years, not one complaint.
goto got
:zz
SLEEP: ...mm. ...is that a turnip? ...put him next to me...
-: She holds the turnip like a bear. With one foot, and without waking up, she pushes an *alarm clock* out of the bed.
:got
sfx GET
-: You tie the alarm clock to the string.'''),
 ('clockman', None, '''
OLDM: What's that noise? It's *ringing!* Is it allowed to ring?
WREN: It means that it's time to stop.
OLDM: It just *says* so? Out loud? And then nobody has to be the one who does it?
OLDM: ...*Give me that.*
OLDM: You can have the *home-time whistle*. It's as good as new. In fact it is new. It's never been blown.
sfx GET
-: You tie the whistle to the string. It looks hopeful.'''),
 ('nursebot', None, '''
BOT: That is a whistle. It means *the end of the shift*. I have read about them.
WREN: Would you like it?
BOT: ...
BOT: *Pheep.*
BOT: Oh. I shall do that *every day*. You must have something in return. It is against my instructions, so I am giving it to you twice as gladly.
BOT: It is *the last cough*. We keep it in a jar.
sfx GET
-: You tie the jar to the string. *Hup*, says the jar.'''),
 ('gale', 'met_gale', '''
WOM: What's in the jar?
WREN: A cough.
WOM: So it's a small *wind*. It comes out of nowhere. And nobody knows when. ...Wren, that's *WEATHER!*
sfx STEAM
shake 16
-: *HUP!* goes the jar. Every forecast on her table takes off at once.
WOM: They all said *MILD!* Look at them GO!
WOM: Here, you have to take my *cloud*. It's only little. It followed me home, and it's not allowed on the bed.
sfx GET
-: You tie the cloud to the string. It drips on your foot, to say hello.'''),
 ('tilly', 'met_tilly', '''
WOM: Is it... *raining* on me?
WREN: Only on you.
WOM: We've got six clouds. They go round on a wire. I know them all by name. This one isn't even on the *programme!*
WOM: Can it stay? I'll give it a dressing room. It can have *mine*.
WOM: And you take *Mister Button*. He's the star prize. Eighty years on that hook, and nobody's ever won him. It's rigged, you see. He thinks it's *him*.
sfx GET
-: You tie the bear to the string. He tries not to look too pleased.'''),
 ('ines', 'met_ines', '''
WOM2: You can't bring that in. What *is* that?
WREN: He's a bear.
WOM2: Bear... bear... *No entry.* He isn't anywhere! Oh, the two of you must get on so well.
WOM2: Could he stay for the afternoon? I'd read to him. I'd have to do the *voices*. Nobody has asked me to do the voices for forty years.
-: Mister Button has already sat down.
WOM2: And you could do something for me. *"How to Wait", volume two.* A lady at the Court took out volume one. That was seventy-two years ago. She'll be wondering how it ends.
sfx GET
-: You tie the book to the string. It flaps.'''),
 ('queue1', None, '''
OLDW: Is that... no. Is it *volume two?*
WREN: It's from the library.
OLDW: I've read volume one *four hundred times*. It stops in the middle of a... hush, now. Hush.
-: She opens it. There is one page. It says: *"...then go home."*
OLDW: ...
OLDW: Seventy-two years! And it was a *joke!* Oh, that's good. Oh, that's *very* good. I'll finish the queue, dear, out of spite, but I'll do it *sitting down*.
OLDW: You have my old place, *number four*. People have been married for less.
sfx GET
-: You tie number four to the string.'''),
 ('basc', 'basc1', '''
BAS: What's that you've got there?
WREN: It's a place in a queue. I think that it's your *turn*.
BAS: My turn? To do what?
MOTH: To say it. You have been walking about with it for thirty years. It *rattles*.
BAS: ...
BAS: I'm sorry, little maybe. I took you out, and I put you in a lamp. And then I found that I'd got a *screw* left over. And I was too ashamed to give it back.
MOTH: That's *MY SCREW!*
sfx TADA
shake 12
MOTH: Oh! Oh, that is *much* better. I have been leaning to the left since I was born! I thought it was my *personality!*
BAS: Keep the string. Tie it on. Then it can go as far as it likes, and it'll always come back.
MOTH: Say *NO* to something, Wren. Say it and *watch me go!*'''),
]
TEXT = ['A nervous turnip. It needs somebody who never sleeps. In *Nod*, perhaps.', 'An alarm clock. Nobody in Nod has ever heard it. Is there a clock that needs help, at the *Works?*',
 'A home-time whistle, never blown. Who has only just gone off duty? Try the *White Ward*.', 'The last cough, in a jar. Hup. Somebody at *High Weather* would love a small wind.',
 'A small cloud. It drips. At *Carousel* they only have six.', 'Mister Button, a bear. He would like somewhere quiet. The *Stacks?*',
 '"How to Wait", volume two. A lady in the queue at the *Court* has read volume one.', 'Place number four. It is somebody\'s turn to say something. Who came all the way to the *Crown* to say it?']
quest('SWAP', 'On a string', *[t.replace('*', '') for t in TEXT])
def words(k):
    who, met, text = S[k]; last = k == len(S)-1
    return ('' if not met else 'if !%s > _w0\n' % met)+('' if not k else 'ifq SWAP < %d > _w0\n' % k)+'ifq SWAP < %d > _wt\ngoto _w0\n:_wt\n%s\nquest SWAP %s\nend\n:_w0\n' % (k+1 if not last else 255, text.strip(), 'done' if last else k+1)
for k, (who, *_) in enumerate(S): SCR[who] = words(k)+SCR[who].strip()+'\nend\n'
