"""The mail runs: what the old letterboxes say."""
from scr import script
T = {1: ('''BOT: Good morning. I am a *letterbox*. Nobody has put anything in me for a hundred years, and then yesterday: *nineteen letters*. I cried. It was mostly rust.
BOT: They need to go *over the weather*. The gulls take anything that flies slowly. You have a kite. You look like somebody who drops very little.''', 'The wind is with you today. The gulls also.', 'You flew all of it. I have told the other boxes. They want one of you.'),
 2: ('''BOT: Psst. Letterbox. The *real* one, not the one with the clown in it.
BOT: These are for everybody who was told to have fun and stayed. The only way in is over the *roof of the fair*. Keep your knees up.''', 'They have put balloons up there. Do not touch the balloons. They are a trial version.', 'Forty years I stood here being cheerful. Today I meant it.'),
 3: ('''BOT: Quietly, please. I was the Archive's *returns box*.
BOT: Somebody has been answering old letters. All of them. The readers sit *between the shelves*, and the shelves are close together. Mind your elbows.''', 'Straight on, then up, then down, then straight on. It is alphabetical.', 'Every one of them arrived. I have filed you under W, for wonderful.'),
 4: ('''BOT: *EXPRESS.* You will know the word from history. It meant that somebody could not wait.
BOT: These go to the Crown's own staff. Their mothers wrote. It is *fast* up there, and nothing about it is safe. That is how you can tell it matters.''', 'Fast in, fast through, no reading them on the way.', 'All of them. In that wind. The Post is a real thing again, because of you.')}
for k, (first, again, best) in T.items():
    script('mail%d' % k, '''
ifless kite 1 > nokite
ifless mail%d 1 > new
ifless mail%d 3 > more
BOT: %s
? BOT: Fly it again anyway?
| Fly > go
| Not now > no
:more
BOT: %s
? BOT: There are still letters left. *More letters, better medal.* Will you fly?
| Fly > go
| Not now > no
:new
%s
? BOT: The kite flies itself forward. *Steer* with the pad, hold *B* to shoot the way you were flying, *A* to roll out of the way. *NO* works up there, too. Ready?
| Ready > go
| Not yet > no
:go
BOT: Mind the *sorting machine* at the end. It is very attached to returning things.
warp f%d 3 6 3
end
:nokite
BOT: I am a *letterbox*, and I am full. Come back when you can fly. I will be here. I am bolted down.
:no
end''' % (k, k, best, again, first, k))
script('fly1', '-: The letters are down, a little crumpled. *Bronze.* Somebody is already reading one out loud to the whole street.')
script('fly2', '-: You land in a cloud of paper. *Silver!* People run out of their houses. Running. Nobody told them to.')
script('fly3', '-: Not a corner bent. *GOLD!* A whole town stands about reading, and laughing, and writing back.')
# ---- the night shift, under Underleaf
script('night', '''
if night_met > again
WORK: You're the one who goes about saying *no* to things. Good. I'm *Hobb*. I run the lift.
WORK: They're *down there*, you know. The Hands. KINDLY mends them every night, out of habit, and every night somebody has to go down and unmend them. It used to take twelve of us. Now it's me, and I've got a knee.
WORK: *Three rounds to a floor*, and then the Hand. After every round you may keep one good thing. *None of it comes home with you.* You come home. That's the main thing.
on night_met
:again
ifless deeper 1 > plain
? WORK: The lift goes as deep as you have been. *Where to?*
| From the top > top
| As deep as I got > deep
| Bed > no
:plain
? WORK: The lift goes as deep as you have been. *Going down?*
| Going down > top
| Going to bed > no
:top
WORK: Mind your head. Mind everything.
night 0
end
:deep
WORK: Straight to the deep end, and with empty pockets. I like you.
night 1
end
:no
WORK: Somebody should.
end''')
