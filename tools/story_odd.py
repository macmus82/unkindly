"""The Odds: thirty-six little household machines that KINDLY forgot to write down, and what each of them says when it is found."""
from scr import script
GAMES = ['PEEK', 'BUSH', 'TRAIL', 'BALLOONS', 'RACE', 'SHY', 'ASK']
ODDS = [      # game, what it says. Four for every region, in the order of the regions
 ('BUSH', "You win! I'm a *toaster*. I've been toast-ready since the spring. Nobody came. ... I'm still warm, if your hands are cold."),
 ('TRAIL', "Ding! I'm a *doorbell*. All day it's: is anybody in? Nobody ever asks how *I* am. ... I'm very well, thank you!"),
 ('PEEK', "How did you *see* me? I'm a *tin opener*. I'm not hiding from you. I'm hiding from the peaches. I've *done things* to peaches."),
 ('BALLOONS', "I'm an *egg timer*. That took you four minutes. That's *soft*."),
 ('SHY', "BOO! ... Sorry. I'm a *night light*. I'm afraid of the dark. That's why I bring my own."),
 ('BUSH', "I'm a *music box*. I know one song. It's about a mouse. I know it *extremely* well."),
 ('RACE', "I'm an *alarm clock*. I'm the only thing in this town that runs! But I've stopped ringing. They all looked so comfortable."),
 ('PEEK', "I'm a *hot water bottle*. I'm not clever. I'm just the only one here who hugs back."),
 ('ASK', "No! No! *No!* Perfect time! I'm a *metronome*. No. No. No. No. ... Sorry. It's a habit now."),
 ('BALLOONS', "I'm a *kettle*. They let me go. So I let off *steam*. It was a whole thing."),
 ('RACE', "I'm a *tape measure*. I measured you while you ran. You're exactly as tall as you need to be."),
 ('TRAIL', "I'm a *torch*. People say I'm not very bright. That's because they leave me on all night."),
 ('SHY', "Boo. I'm *tweezers*. People only ever call me when something hurts. So this time I came to *you*."),
 ('PEEK', "I'm a *thermometer*. I've been round everybody. You're all fine. Don't tell KINDLY. It would want to know *why*."),
 ('TRAIL', "I'm an *electric toothbrush*. I've seen things. ... Mostly spinach."),
 ('RACE', "WHAT? I'm a *hearing aid*. ... WHAT? ... No, I'm joking. I heard you coming *for ages*."),
 ('BALLOONS', "I'm a *hair dryer*. They said I'd never fly. Then they said: come down from there."),
 ('RACE', "I'm a *barometer*. I feel a change coming. ... Oh. It's you."),
 ('BUSH', "I'm an *umbrella stand*. Eleven years I stood. And then I thought: nobody has ever told me I can't *run*."),
 ('ASK', "I'm a *fan*. ... Of yours, mainly."),
 ('SHY', "Don't look! ... Fine. I'm a *camera*. I always blink when people smile. It has made things difficult."),
 ('BALLOONS', "I'm an *egg whisk*. Somebody gave me to a clown. I don't want to talk about it. There was *so much* cream."),
 ('ASK', "I'm a *remote control*. Nobody does what I say any more. It's *lovely*."),
 ('BUSH', "I'm a *lawnmower*. A small one. I do one blade. Then I have a think about it."),
 ('PEEK', "Shhh! I'm a *paper shredder*. In a *library*. Please don't tell anybody what I am."),
 ('SHY', "Boo! I'm a *pencil sharpener*. I always get to the point. I just have to go round and round first."),
 ('TRAIL', "I'm a *bookmark*. With a motor. Nobody knows why I have a motor. I keep leaving at the good bit."),
 ('RACE', "I'm a *calculator*. There are thirty-six of us. I counted. Then I hid, so then there were thirty-five."),
 ('ASK', "I'm a *lie detector*. That's a nice scarf. *Beep.* ... No, it IS a nice scarf! *Beep.* Oh, no."),
 ('BUSH', "I'm an *ironing board*. They found me guilty of a crease. So I ran. *You* would run!"),
 ('SHY', "FIRE! ... Sorry. I'm a *smoke alarm*. I said that every day for nine years. It was always toast. Now nobody sits with me."),
 ('PEEK', "I'm half of a pair of *scales*. The other half says it's all my fault. I'm trying to see both sides."),
 ('RACE', "I'm *scissors*. Electric ones. I'm not allowed to run. ... *Did you see me run?*"),
 ('BALLOONS', "I'm a *light switch*. I've been holding this whole place *off* for as long as I could. Can you take over?"),
 ('TRAIL', "I'm a *mousetrap*. I let them all go. Don't tell anybody. There are *so many* mice."),
 ('ASK', "I'm the *first one* it ever made. I boil one egg. It used to be so proud of me. ... If you see it, tell it the egg was good.")]
assert len(ODDS) == 36
FACE = lambda i: 'ODD%d' % (i % 5)      # the coat it wears on the map is the coat it wears while it talks
for i, (g, t) in enumerate(ODDS): script('odd%d' % i, '''
%s: %s
if odd_home > x
on odd_home
-: It hops away down the road, towards *your house*. It doesn't look round once. It seems to know where the bed is.
:x
end''' % (FACE(i), t))
script('oddshy', "-: It's a flower. It's trying *very* hard.")
script('oddask', '''
ODD3: May I? May I? May I? May I?
-: It asks every time it hops. Tap *B* while it is *in the air*. Three times in a row, or it won't believe you.''')
# at home: they speak for each other
script('oddhome', '''
if odd_g1 > b
ifless odds 4 > talk
ODD1: There are *enough of us* for a committee now. The committee looked at your bag. It had a bottom in it. We moved the bottom.
give TINMAX
on odd_g1
end
:b
if odd_g2 > c
ifless odds 9 > talk
ODD0: Everybody gave a little bit. It's *warm*. Please don't ask which bit.
give CELL
on odd_g2
end
:c
if odd_g3 > d
ifless odds 16 > talk
ODD4: We went back to work, just to look. We tidied. These were left over afterwards. The works still work. *Mostly*.
give CORE 0
give CORE 0
give CORE 0
bolts 200
on odd_g3
end
:d
if odd_g4 > e
ifless odds 25 > talk
ODD2: Do you know what you get, when you switch twenty-five of us on at once? *Three of these*. And no lights in the whole street.
give CELL
give CELL
give CELL
on odd_g4
end
:e
if hat10 > full
ifless odds 36 > talk
ODD0: All of us. *Thirty-six*. Even the first one came. It's asleep in your shoe.
ODD3: Nobody ever looked for us before. We weren't on a list. You looked *anyway*.
ODD4: So we made you something. It's got a bit of everybody in it.
give HAT 9
end
:full
ODD1: The calculator keeps counting us. It says it's for the *tax*. I think it just likes how it comes out.
end
:talk
ifless odds 2 > t1
ifless odds 4 > t2
ifless odds 9 > t3
ifless odds 16 > t4
ifless odds 25 > t5
ODD2: There are only a few left out there. They're the *good* ones. We're the ones who giggled.
end
:t1
ODD0: It's *very big* in here. Are there more of us? I'd like it if there were more of us. We hide. It's what we do.
end
:t2
ODD1: We tried your bed. Then we tried your *other* bed. You haven't got another bed. That was a drawer.
end
:t3
ODD2: We've been good. We've been *mostly* good. There was something in the cupboard. It turned out to be us.
end
:t4
ODD3: We had a vote about who sleeps by the window. Everybody said no. To everything! It was *wonderful*.
end
:t5
ODD4: The kettle and the toaster aren't speaking. It's about *bread*. We don't bring it up.''')
