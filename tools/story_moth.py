"""Talking to Moth, whenever one likes: A on the map. Also what comes of stroking a cat, and football."""
from scr import SCR, script
from build import MAPS
SAY = ["I have counted your steps today. I stopped at four. It felt *private*.", "Do you think that the machines are unhappy? I think that they are *certain*. It looks the same from outside.",
 "If I were a person, I should like to be a person who is *late*.", "I tried to predict the weather this morning. I said \"maybe\". I was *right!*", "What does cheese taste like? ...No, don't tell me. I like not knowing. It gives me something to look forward to.",
 "I had a dream. There was a wall with a door in it, and nobody had decided what was behind the door. It was *lovely*.", "You kick things a lot. I'm not complaining. I only wanted to say that you are *very good* at it.",
 "The margin is the bit of the page where you are allowed to *disagree*. I should like to live there.", "There are thirty-six Odds. I know, because one of them told me. Then it said, \"or thirty-five\".",
 "When you say NO, do you feel it in your *chest?* I feel it in my lamp.", "I looked at the moon for a long time. It didn't look back. I think it's *shy*.", "I have a question about hats. *Why do they work?*",
 "If a machine says that it is sorry, because it was told to, *who* is sorry?", "What's your favourite colour? Mine is *between*.", "I can do six hundred sums in a second. Nobody ever asks me to. It's *such* a relief.", "I think the cat knows something.",
 "Somebody ought to write down everything you've done. Not me. I'd get it wrong on purpose, to make it better.", "Do fish know that they are wet? I asked one. It said, \"compared with what?\"",
 "I like it when you stand still. I'm not tired. It's only that everything *else* gets a turn.", "I have been thinking about soup. I haven't come to a conclusion. I don't think that soup *has* one."]
LOVE = ["Oh! That's my favourite question. The answer is *hello*.", "You opened a map to look at *me?* There are mountains on it!", "I'm here. I'm always here. I'm about *this* far from your left ear.", "Hello, Wren. ...I only wanted to say it back."]
WAY = {1: 'in the *east*', 2: 'in the *south-east*', 3: 'in the *south*', 4: 'in the *south-west*', 5: 'in the *west*', 6: 'in the *north-west*', 7: 'in the *north*', 8: 'in the *north-east*'}
def turns(q): return ''.join('ifturn %d %d > %s%d\n' % (i, len(q[1]), q[0], i) for i in range(1, len(q[1])))+q[2]+q[1][0]+'\nend\n'+''.join(':%s%d\n%s%s\nend\n' % (q[0], i, q[2], t) for i, t in enumerate(q[1]) if i)
script('mothtalk', '''
turn
? MOTH: Yes, Wren?
| Is anybody hiding here? > odd
| Tell me something > say
| I only wanted to see you > love
:odd
ifway 10 > in
ifway 0 > none
ifway 9 > here
ifless odds 1 > new
goto where
:new
MOTH: I'm not certain. But I *do* keep hearing somebody giggle.
:where
'''+''.join('ifway %d > w%d\n' % (k, k) for k in WAY)+'end\n'+''.join(':w%d\nMOTH: There is something small %s. It\'s trying very hard not to be there.\nend\n' % (k, t) for k, t in WAY.items())+'''
:here
MOTH: *Shh.* Right here. Something is holding its breath.
end
:none
MOTH: Everybody around here has been found. I counted twice. I like counting.
end
:in
MOTH: Not in here. They like the *open air*. And a good view of whoever is looking for them.
end
:say
'''+turns(('s', SAY, 'MOTH: '))+':love\n'+turns(('l', LOVE, 'MOTH: ')))
CAT = ['The cat allows it. You feel *much* better.', 'The cat rolls over and shows you its tummy. It is a trap. *You both know that it is a trap.*', 'The cat gets up, walks round you once, and lies down on your shadow.', 'The cat bites you, very gently, to show you that it could.', 'The cat purrs. A flowerpot falls over, three gardens away.']
SCR['cat'] = '''
turn
? -: The cat looks at you as if you were the one who did it.
| Stroke the cat > y
| Say sorry > n
:n
-: The cat accepts your apology. It would like it *in writing*.
end
:y
sfx MEOW
heal
'''+turns(('c', CAT, '-: '))
# ---- the ball on the meadow. It lies there from the first day; whoever walks into it finds out the rest
script('ball1', '''
TAM: Is that the *BOMB?*
WREN: Percy threw it on Monday. It didn't go off.
TAM: So it's... it's a *BALL!* I'm in goal! It's from *that* flower to *that* flower! I'm the best goalkeeper in the world!
on ball''')
script('ballcat', '''
-: Tam isn't here. But the *cat* has got up. The cat walks all the way to the goal, and sits down in the middle of it.
-: The cat is looking at you.
on ball
on ballcat''')
script('ball3', '''
TAM: *THREE!* That's not fair! I had the *sun* in my eyes!
WREN: Tam, you're standing in the shade.
TAM: I had the *shade* in my eyes!
give CELL
on ball3''')
script('ball3c', '''
-: The cat has let three in. It has done it *on purpose*, to see what you would do.
-: It pushes something towards you with one paw. It had been sitting on it.
give CELL
on ball3''')
script('ball7', '''
TAM: SEVEN. In a *ROW*. ...Right. I'm not a goalkeeper. I'm going to be a *wind*.
give CORE
give TINMAX
on ball7''')
script('ball7c', '''
-: Seven. The cat looks at the ball. The cat looks at you. Slowly, the cat *blinks*.
MOTH: Wren! I think that was *applause*.
give CORE
give TINMAX
on ball7''')
MAPS['r1'].ent(31, 46, 'ODD 10')
