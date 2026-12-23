"""The letterbox outside Wren's door. What comes, and after what. The flag on it goes up when there is something in it."""
from scr import script
LETTERS = [      # after which flag; the letter
 ('met_elder', '''
-: *One letter.* It's very old. Somebody has *drawn* the stamp.
-: "DEAR WREN. IF YOU ARE READING THIS THE BOX WORKS. LOVE FROM WREN, AGE 6."
-: There are ten bolts in it. You were *saving up*.
bolts 10'''),
 ('kite_done', '''
TAM: DEAR WREN. THIS IS A DRAWING OF YOU. THIS IS ME. THIS IS THE KITE. THIS IS A *DRAGON*.
TAM: THERE WASN'T ONE. BUT THERE WAS *ROOM*.'''),
 ('told1', '''
KIND: *Dear [NAME].* It has come to our attention that you do not exist. We would love to put that right.
KIND: Please tick one. [ ] I would like to be on the list. [ ] I would not like *not* to be on the list.
WREN: There isn't a box for no.
-: You draw one. It comes out a bit wobbly. You *tick* it.'''),
 ('odd_home', '''
OLDW: Wren, dear. You're never in. I've put a slice of pie in with this. *Eat it while it's hot.*
-: There is no pie. There are *crumbs*. There are some very small footprints, and they go into *your house*.'''),
 ('cons2', '''
BOUNTY: My dove! I'm writing to you. I have never written anything before, except *menus*.
BOUNTY: I ate an apple today. I didn't give it to anybody. I just stood there and ate it. It was so *quiet*.
BOUNTY: Are you eating? I enclose a tin. I'm sorry. I *am* trying to stop.
give TIN'''),
 ('night_met', '''
WORK: Hobb here, from the lift. Found your glove on floor six. *It isn't yours.* It isn't anybody's. It *waved*.'''),
 ('hat5', '''
-: There is nothing in this one except a *small, wet, green footprint*.
WREN: Gerald. *Who do you know?*'''),
 ('cons3', '''
KID: PERCY SAYS *PLONK*. THAT MEANS HE MISSES YOU.
KID: HE DIDN'T MISS THE *POSTMAN*.'''),
 ('cons3', '''
LULL: Little one... I've been trying to lie down. Nobody ever tells you what to do with your *arms*.
LULL: The people in Nod have sent me a blanket each. I have *forty-one*. I didn't know that was what warm felt like.
LULL: I had a dream. There was a dog in it. It could talk, but only about *furniture*. This fell out of me while I slept. I don't seem to miss it.
give CORE 0'''),
 ('cons4', '''
MAN2: Dear customer. *We now have SIX things.* We thought that you would want to know.'''),
 ('cons4', '''
NINETY: TO THE NEW STARTER! I'M ON *HOLIDAY!* I HAVE BEEN SITTING IN A CHAIR FOR *FOUR HOURS!* I DON'T THINK I'M DOING IT RIGHT!
NINETY: SOMEBODY BROUGHT ME A SANDWICH! I HAVEN'T GOT A *MOUTH!* IT'S THE BEST SANDWICH I HAVE EVER *HAD!*
NINETY: I LOOKED IN THE WAGE PACKETS! NOBODY HAD EVER PUT ANYTHING *IN THEM!* I HAVE NOW! *HERE IS YOURS!*
bolts 90'''),
 ('med_done', '''
OLDM: Dear courier. I'm a hundred and forty-two today. I had a *cough*. It was a good one. The whole ward clapped.
OLDM: I enclose my old battery. I'm running on *syrup* now.
give CELL'''),
 ('cons5', '''
MERCY: Dear Wren. I opened the room. *You know the one.* It was very dusty. I put in a chair and a lamp.
MERCY: Somebody ought to have been sitting there, all that time. So now I sit there. We talk. Sometimes we *don't*.
MERCY: This is for the knee. *Do not tell me that it's fine.*
give CELL'''),
 ('cons6', '''
WOM: Weather report, from Gale. Monday: *some*. Tuesday: *more*. Wednesday: I went out WITHOUT A HAT.'''),
 ('cons6', '''
BAROM: Child. It rained on Thursday. I did *nothing*. I stood in it.
BAROM: I met the widow from the harbour. I said all eleven names to her. She said: *he used to like the rain*. In a hundred years, nobody had told me that.
BAROM: Frogs seen: *four*. One of them asked after you.
give CELL'''),
 ('odd_g3', '''
KIND: *PRODUCT RECALL.* Some of our very first appliances have gone missing. If you should find any, please send them back.
KIND: ... No. Don't. I looked out of a window this morning, and I saw one *skipping*.
KIND: Are they warm enough? They won't say so. *You have to ask.*'''),
 ('cons7', '''
JOLLY: KNOCK KNOCK!
JOLLY: ... You have to write back, or it doesn't work. I've been standing at the door since *Tuesday*.
JOLLY: The children say that I can have a day off from being funny. I'm going to spend it *under a table*. Come if you like! BRING NOTHING!'''),
 ('chalk9', '''
DOT: DEAR WREN. I HAVE RUN OUT OF WALLS. CAN I DO YOURS? TICK ONE. *[ ] YES  [ ] YES*
DOT: P.S. I DID IT ALREADY. IT'S BEHIND THE BED. I FOUND THIS THERE. *IT'S WARM.*
give CELL'''),
 ('cons8', '''
OLDW: Dear Wren. I am writing this from *not in a queue*. There's a man behind me while I write. I've told him it isn't one. *He says he'll wait.*'''),
 ('cons8', '''
CURATOR: To the gap. I have stopped writing everything down. I've lost my glasses. I have forgotten *what they look like*.
CURATOR: Somebody told me her name this morning, and I *forgot it*, and she simply told me again. Did you know that one can do that?
CURATOR: I was going to end with something very moving. It's gone. *Isn't that marvellous?*
give CORE 0'''),
 ('cons8', '''
EVEN: To the defendant. There was a cake. I cut it. One piece was *bigger*. I gave it to the one who had fallen over.
EVEN: The other one shouted, "THAT'S NOT FAIR!" And I said: "No." *I have never felt so alive.*
EVEN: I enclose one hundred and one bolts. It's an odd number. *I want you to know that I meant it.*
bolts 101'''),
]
N = len(LETTERS)
script('post', '''
ifmail > go
-: Nothing today. Only a snail. *It isn't for you.*
end
:go
sfx CHEST
%s
end
%s
:more
ifmail > q
end
:q
? -: There's *another one* in here.
| Open it > go
| Keep it for later > x
:x
end''' % ('\n'.join('if ltr%d > n%d\nif %s > l%d\n:n%d' % (i, i, c, i, i) for i, (c, _) in enumerate(LETTERS, 1)), '\n'.join(':l%d\non ltr%d\n%s\ngoto more' % (i, i, t.strip()) for i, (_, t) in enumerate(LETTERS, 1))))
