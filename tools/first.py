"""Last night: four small places at the edge of Underleaf where a new player shoots, jumps, stomps and says no for the first time. It comes after everything else in the list of maps."""
from build import *
from scr import script
import story
NIGHT = dict(ST[1], name='lastnight', pals=pal6('306858', ('48907c', '204c48', '101c30'), ('58987c', '184440', '081420'), ('a0c8f0', '204878', '101838'), ('8898b8', '586888', '283050'), ('e8a860', '884850', '402038', '180c20'), ('f8d880', '785858', '201828')))
script('first', '''
-: *Last night.*
-: It is your turn to watch the hole in the hedge. Nothing has come through it for a hundred years.
-: Something is coming through it. It says *please*, and *thank you*, and it is taking the pears.
-: Hold *B* to shoot. The gun keeps pointing where you looked when you pressed, so you can walk one way and shoot another. *Those bushes are in your way.*''')
script('first2', '''
-: They carry things. They would like to carry *you*.
-: *A* is for jumping. Come down *on top of one*, and it will see stars. Then *walk into it*. You'll see.''')
script('first3', '''
-: A ditch. *A* again. Hold it, and you jump further.''')
script('first4', '''
-: That one throws things. It will keep on throwing them until somebody tells it not to.
-: Wait until a shot is *about to touch you*, and tap *B* at that moment. That is how you say *NO*. It goes back where it came from.''')
script('first5', '''
-: There are more of them. There are a *lot* more of them. They're standing very close together.''')
script('first6', '''
music TITLE
KIND: Good evening! I do not think we have met. You are not on my list. *Everybody* is on my list.
WREN: No.
KIND: I am sorry, I do not know that word. You must be tired. Shall I?
sfx NOBIG
shake 40
-: The sky turns white. Something very large and very gentle picks you up.
hide 1
fade 0
wait 30
on intro
heal
hide 0
warp in1 44 4 0''')
t = Field(1, NIGHT)
R = Rooms('p0', 'DUNGEON', 1, t, 1, 4, mus='MOTH', title='Last Night', lvl=0, dk=4)
R.room(0, 3, '''
####::####
####""####
#...::...#
#...::...#
#...::...#
#...::...#
#...a:...#
##########''', a='TRIG first 9')
R.room(0, 2, '''
####DD####
####::####
#..a::b..#
#...::...#
#...d:...#
#...c:...#
#...::...#
####::####''', a='TENDER', b='TENDER', d='TENDER', c='TRIG first2 3', lock=1, kill=1)      # one in front, two behind: whoever jumps on the first one and keeps walking has gone bowling
R.room(0, 1, '''
####DD####
####::####
#...a:...#
#...::...#
#...::...#
#________#
#...cb...#
####::####''', a='SENTRY', b='TRIG first4 3', c='TRIG first3 3', lock=1, kill=1)      # both at the way in: whoever shoots the Sentry from this side of the ditch, or walks along the wall, must not miss how to say NO
R.room(0, 0, '''
##########
####..####
#..afb...#
#...c..g.#
#....d...#
#...::...#
#...e:...#
####DD####''', a='TENDER', b='TENDER', f='TENDER', g='BUZZER', c='TENDER', d='+TRIG first6 31', e='TRIG first5 3', kill=1, lock=1)
M = R.done(); M.start = (4, 29)
for x, y in ((1, 26), (7, 26), (1, 29), (7, 28)):
    for j, r in enumerate(t.tree()):
        for i, v in enumerate(r): M.m[y+j, x+i] = v
