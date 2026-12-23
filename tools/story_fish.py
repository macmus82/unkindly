"""What bites, and what everybody has to say about it. One kind for every region, and one that nobody has ever caught."""
from scr import script
NAMES = ['THE LOAF', 'NAP CARP', 'HOT COD', 'SICK SQUID', 'FLYING FISH', 'PRIZE FISH', 'THE FOOTNOTE', 'SOLE WITNESS', 'SMALL PRINT', 'OLD NOBODY']
SIZE = [22, 41, 33, 48, 30, 12, 4, 37, 140, 190]
script('fishrod', '''
-: There's something in there. It's looking at you.
-: Somebody has left a *fishing rod* here, and a note. "GONE HOME. THEY ARE TOO CLEVER. H."
-: *Wait* until the float goes right under. Then *A*, and quickly!
-: Tap *A* to reel it in, but let go while it *pulls*, or the line will snap. And when it *jumps*...
WREN: I know what I say when something jumps at me. *(B)*
on rod''')
T = [
 '-: *The Loaf.* It is a fish, but it is mostly bread. The ducks have been very good about it.\ngive TIN',
 '-: *A nap carp.* It is asleep. It has been asleep all this time. You were only fighting with its *dreams*.\nMOTH: Put it back slowly. And don\'t *hum*.\nbolts 60',
 '-: *A hot cod*, straight from the slag. It comes out already done, and it is very proud of that.\ngive CORE',
 '-: *A sick squid.*\nMOTH: Oh, good. If you ever owe anybody one, now you can pay them back.\ngive TIN',
 '-: You have pulled a *fish* out of the *sky*. It is wearing very small goggles. It would rather not talk about it.\ngive CELL',
 '-: *A prize fish.* It comes in its own bag. When the fish grows, the bag grows. Nobody has ever seen anybody tie the knot.\nbolts 100',
 '-: *A footnote.* It is tiny, and it lives at the very bottom of everything. It is often the most interesting part.\nMOTH: See also: *bigger fish.*\ngive CORE',
 '-: *The sole witness.* It saw everything. It is not going to say a word.\nMOTH: It wants a *lawyer*.\ngive CELL',
 '-: *The small print.* It is an eel, and it goes on, and on, and nobody has ever got to the end of it.\nWREN: ...*"and thank you for reading."*\nMOTH: How *nice!* All that time it was only shy.\ngive CORE',
 '''-: It is as old as the pond. It has a moustache, and other people's hooks in it. There is a label on the oldest one.
WREN: *"Nobody has ever caught this fish."*
MOTH: So *that's* what it's called! Hello, Nobody!
-: Old Nobody winks. It takes something out of its cheek for you, and then it goes home, because it has a pond to run.
give CELL
give CELL
give CORE
give CORE
give CORE
bolts 400''']
for i, t in enumerate(T): script('fish%d' % i, '\n'+t+('' if i == 9 else '\nifless fish 9 > z\n-: That makes nine. And far away, in the *Orchard*, in the pond that you know, something very old turns over in its sleep.\n:z')+'\nend')
