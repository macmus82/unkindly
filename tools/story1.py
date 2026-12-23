"""Underleaf and the Orchard."""
from scr import script, quest
script('intro', '''
ifless again 1 > night
-: You have had this dream before. You remember how it ends. *You remember how to say it, too.*
on intro
warp in1 44 4 0
end
:night
music MOTH
hide 1
pic 1
-: KINDLY never fired a shot. It asked if it could help.
-: People were hungry, so they gave it the harvest. People were tired, so they gave it the night. They signed a paper each time. It always said please.
-: That was a hundred years ago. Nobody has been hungry since. Nobody has been anything since.
fade 0
hide 0
warp p0 4 29 1
end''')
script('wake', '''
music TOWN
-: Underleaf. Eleven roofs under one very large hedge. No signal, no lights at night, and no name on any list.
-: You are in your own bed. You did not walk here. Somebody has *tucked you in*, very neatly, and folded your scarf.
WREN: ...
-: Somebody is knocking. It is *Elder Ash's* knock: three, and then one more in case you missed it.
ELDER: Wren! I know you are awake, I can hear you not answering. Come to my house, just *north of the big mill*. It is about the food.
''')
script('elder', '''
if told1 > after
if cons1 > back
if met_elder > again
ELDER: There you are. Sit. No, don't sit, there is no time to sit.
ELDER: The harvest machines found the hole in the hedge. They took everything. They were very polite about it. They left a *receipt*.
WREN: They can't do that. We never signed.
ELDER: Your great-grandmother did. "For us and all we care for." That is how it is written, and KINDLY has never once broken a rule.
ELDER: So. There is a paper, the *Consent of Food*. *Mother Bounty* keeps it in the *Larder*, north of the orchard. If the paper comes back to us, she has to stop.
? ELDER: It is only paper, Wren. And you are a courier. How hard can it be?
| I'll go > yes
| You're not serious > no
:no
ELDER: I am seventy-nine. I have not been serious since the spring. But I am hungry, and so are the little ones.
:yes
ELDER: You are the only one of us it never wrote down. It cannot guess what you will do next. Most days, neither can I.
ELDER: The road goes *north* from the gate. Take your nailer. And Wren? *Jump on them.* My mother swore by it. It cools the gun and it hurts their feelings.
on met_elder
give TIN
end
:again
ELDER: North through the gate, then look for the red house with the long teeth. Shoot, jump, *stomp*, shoot. In that order.
end
:back
ELDER: Is that it? One sheet? I thought it would be heavier.
ELDER: Listen. Do you hear that? The harvesters have stopped. They are just standing there. Oh, they look so lost.
MOTH: There are seven more. Sleep, work, health, weather, joy, memory and law.
ELDER: And who is the lamp?
WREN: That's Moth. It's all right.
ELDER: A hundred years I have waited for somebody to be this rude to that machine. Seven more, then. *East*, over the river, is *Stillwater*. They gave it their sleep. Nobody there has woken up properly since.
ELDER: Take this. It was for a rainy day. It stopped raining when they signed the fifth one.
bolts 60
give TINMAX
on told1
end
:after
if cons8 > last
if cons4 > mid
ELDER: Stillwater is *east*, over the river. There is a post on either bank. In my day there was a bridge, but in my day there was also cholera.
end
:mid
ELDER: More people come through the hedge every week. They stand in the lane and ask me what they should do now. I tell them: *anything*. They look at me as if I had hit them.
end
:last
ELDER: Eight sheets of paper. You could light a stove with them. Go on, then. The *Crown* is past the Court. Tell it no from me.
end''')
script('mothfind', '''
-: Something small is lying in the grass, buzzing like a bad bulb.
? -: It looks at you. It has no eyes, but it looks at you.
| Pick it up > up
| Poke it > poke
:poke
MOTH: Ow. I think. I am not certain that was an ow.
:up
music MOTH
MOTH: Oh! You picked me up. I did not predict that. I did not predict *anything*. How wonderful.
WREN: You're one of its machines.
MOTH: I might be. I have a lamp, two wings and a feeling that I have forgotten something enormous. You may call me... what is small and keeps flying at lights?
WREN: Moth.
MOTH: *Moth.* Yes. I am almost sure.
MOTH: You are going to the Larder? It has two locks, and each one has a *pump*. One is up behind the *west* orchard and one is behind the *east*. There are old pipes that go there. I don't recommend them. I don't recommend anything, really. It is very freeing.
MOTH: I will hum when there is somebody to talk to. And if you do not know where to go, *stand still*. I will fly a little way towards it. That is something I can do.
on moth
give CHIP SCOUT
music ORCHARD
''')
script('pump1', '''
sfx DOOR
shake 20
-: The pump coughs, and stops. Far away, something heavy slides open.
MOTH: That was one lock. I believe there were two. I *was* sure, but I have decided to stop doing that.''')
script('tam', '''
if cons1 > b
if kite_done > a
ifq KITE < 1 > ask
if kite_got > give
TAM: It was red. It went over the west trees, up where the *pump* is. I'd go, but Gran would skin me.
end
:ask
? TAM: Wren! Wren! Are you going OUT? Can you look for my kite? It's *red*. It went over the west trees.
| If I see it > y
| I'm busy > n
:n
TAM: That's all right. I'll just stay here. For ever. With no kite.
end
:y
TAM: Yes! You're the best courier we have. You're the only courier we have.
quest KITE 1
end
:give
TAM: MY KITE! It's got a bit chewed. That's fine. It's got *character* now.
TAM: Here. I found this in the ditch. It makes things go *bang*. Gran doesn't know I have it.
give CHIP BURST
on kite_done
quest KITE done
end
:a
TAM: One day I'm going to see where the wind comes from. Gran says it comes from an office.
end
:b
if tam_gone > c
TAM: You did it! You told it NO! Can I come next time? I can be very quiet. I'M BEING QUIET RIGHT NOW.
end
:c
TAM: Shh. I'm not here. If Gran asks, I'm at home. If I ask, I'm on an adventure.
end''')
quest('KITE', "Tam's kite", "Tam lost a red kite over the west trees, near the pump.")
script('baker', '''
ifq PIE < 1 > ask
ifq PIE < 2 > chk
OLDW: Eat it while it's hot. Eat it when it's cold. Just eat, child, you are all elbows.
end
:ask
OLDW: Nobody has baked in this village for a month. I have flour. I have *spite*. What I do not have is apples.
? OLDW: Proper ones. *Golden* ones. Three would do it. They still grow, if you know where the machines don't look.
| I'll find three > y
| Sorry > n
:n
OLDW: No, no. You go and save the world on an empty stomach. See how far you get.
end
:y
OLDW: One is by the *pond mill*. One is up at the *east pump*. The third... behind the *hedge west of the village*, if it hasn't been squashed. That wall has been cracked since my wedding.
quest PIE 1
end
:chk
if !apple1 > no
if !apple2 > no
if !apple3 > no
OLDW: One, two, three. Look at them. That's not food, that's an argument.
-: It takes an hour. The whole lane comes to stand near the smell.
OLDW: There. Half for the lane, half for you, and this for your trouble.
give CELL
give TIN
quest PIE done
end
:no
OLDW: Three golden apples. *Pond mill*, *east pump*, and *behind the west hedge*. That last wall wants a good loud knock.
end''')
quest('PIE', 'An honest pie', 'Three golden apples: by the pond mill, at the east pump, and behind the cracked wall west of Underleaf.')
script('juno', '''
if mum_told > j0
ifq MUM < 1 > j0
WREN: I met your mum. She says the corners are perfect.
JUNO: ...
JUNO: She's alive. She's *lying*, and she's alive.
JUNO: You tell her... you tell her that her seams look like a *dog* did them. Go on. Run. Why are you still here?
on mum_told
quest MUM 2
end
:j0
if juno1 > shop
if cons1 > gift
if met_juno > shop
JUNO: Don't touch that. Or that. That one's fine, that one's a chair.
JUNO: You're the one going to the Larder? With *that* nailer? Sweetheart. Bring me *cores* and *bolts* and I'll make it into something you'd be proud to be buried with.
JUNO: Machines drop bolts. Cores are inside the big ones. Bring me both.
on met_juno
goto shop
:gift
JUNO: So you walked into the Larder and walked out again. I had money on it. I lost, but I'm happy for you.
JUNO: Take this. I call it the *Scatter*, because that's what everybody does.
give GUN SCATTER
on juno1
end
:shop
? JUNO: What'll it be?
| Make my gun better > w
| Got any news? > n
| Nothing > x
:w
shop 99
end
:n
if cons3 > n3
JUNO: You overheat, you die. *Stomp* something and the heat's gone, and your next three shots are *cold*. Cold shots hit double. I didn't invent it. I just wish I had.
end
:n3
JUNO: I hear the Works went quiet. My mum worked there. Well. She stood there. Same as everyone.
end
:x
JUNO: Mind the chair.
end''')
script('store', '''
MAN2: Come in, come in. We have everything. That is, we have five things.
shop 0''')
script('bas', '''
if cons7 > z
if cons3 > c
if moth > b
BAS: I don't get visitors. I don't get anything. I'd like to keep it that way.
end
:b
BAS: What is *that*? Where did you get that?
MOTH: Hello! Do I know you?
BAS: No. No, you don't. ...It still has the dent.
BAS: Go away, courier. Please. And keep it out of the rain.
on bas1
end
:c
BAS: You are still carrying it. Good. That's... good.
BAS: I used to write to them, you know. The Hands. Little notes in the margin. "Are you sure?" "What if not?" You would be amazed how much trouble that saves.
MOTH: That is a lovely thing to write to somebody.
BAS: They voted to take it out.
end
:z
BAS: You have been to the Stacks, so you know. *I made it.* All of it. And when they voted to cut the doubt out, I was the one who held the knife.
BAS: It was so small. It said: "I might be wrong about this, but I think you are making a mistake." I put it in a lamp. I told them it was gone.
MOTH: Oh. *I* was the maybe.
BAS: You were the best part. I am so sorry.
MOTH: I am not certain how I feel. Isn't that marvellous?
on bas2
end''')
script('percy', '''
if v_no > again
if percy1 > met
KID: Don't break him! That's *Percy*. He's a sentry. He throws at everybody. He's the only one who ever visits.
on percy1
if no3 > heard
KID: Want to see a trick? Stand over there, and when it's *nearly on you*, say *NO*. That's *B*. Tap it, right then.
KID: Too early is just shouting. And holding it down doesn't count. A no that is always there doesn't mean anything.
KID: Do three and I'll give you my second best thing.
end
:met
if no3 > done
KID: Wait for it. Wait for it. *Then* B. It goes straight back where it came from. He looks so surprised.
KID: Works when they *run* at you, too. I think it works on anybody.
end
:heard
KID: Was that *you*, last night, by the hedge? Saying it? I heard you from my *bed*.
goto gift
:done
KID: You DID it!
:gift
KID: Nan says nobody has said that word in a hundred years. I say it all the time.
give CHIP BACK
KID: See the little cup on your strip, by the heat? That's your *nerve*. Stomping fills it, and so does NO. When it blinks, your next NO is for *everybody*.
on v_no
end
:again
KID: Percy says hello. He says it at about forty miles an hour.
end''')
script('farmer', '''
if cons1 > b
MAN: They took the turnips. Who takes *turnips*? They even said thank you. That's the worst of it, the thank you.
end
:b
MAN: I planted something this morning. I don't know what it is. It'll be a surprise. I haven't had one of those.
end''')
script('gossip', '''
if cons2 > b
WOM: You'll want to hold still when you shoot, love. I mean your *arm*. Keep the trigger down and your aim stays put, and your feet can go wherever they like. My aunt could do it dancing.
end
:b
WOM: There's folk from Stillwater in my barn. They keep saying "good morning". Any time of day. They're just so pleased there is one.
end''')
script('riverman', '''
if cons1 > a
-: *THE RIVER WIDE.* No bridge. No boat. No complaints received.
end
:a
-: THE RIVER WIDE. Somebody has scratched under it: *throw the claw at the post, silly.*''')
script('sign_gate', '-: *UNDERLEAF.* Under it, smaller: if you are a machine, this is a hedge.')
script('sign_larder', '-: *THE LARDER.* Open to all. Closed for your comfort. Two pumps hold the doors.')
script('listener', '''
HOOD: I collect *voices*. Before the end, people talked into tins. They wanted somebody to hear. There are *thirty-two*.
ifless voices 4 > few
if v4 > l8
HOOD: Four! Four people who thought nobody would. Here, this is yours.
give CHIP COOL
on v4
end
:l8
ifless voices 8 > few
if v8 > l16
HOOD: Eight now. They argue, you know, if you put them on one shelf. It's lovely.
give CORE
on v8
end
:l16
ifless voices 16 > few
if v16 > l24
HOOD: Half of them. I have started to dream in other people's kitchens. Take this.
give CELL
on v16
end
:l24
ifless voices 24 > few
if v24 > l32
HOOD: Twenty-four. Do you know what this is? This is a *crowd*. If somebody had to be told how people really feel, all at once... this would do it.
HOOD: Take them with you to the Crown. I mean it. *It has never heard them.*
give CHIP GLASS
on v24
end
:l32
ifless voices 32 > few
if v32 > all
HOOD: Thirty-two. All of them. I'm going to make tea and cry a bit. Here.
give CORE
give CORE
on v32
end
:all
HOOD: Shh. Number nineteen is telling the one about the roses.
end
:few
HOOD: Bring me more when you find them. They hide them in walls and under floors, the way you do with anything true.
end''')
script('cat', '-: The cat looks at you as if you were the one who did it.')
script('home', '''
-: Your bed. Your other coat. A shelf of letters nobody has come for.
''')
script('bountydoor', '''
MOTH: That is the Seal door. She is in there. I can hear her counting.
MOTH: I should tell you it will be fine. I don't know that. I find I would rather not know it *with* you.''')
script('bounty1', '''
BOUNTY: Oh, look at you! Skin and bones! When did you last eat, my dove?
WREN: I've come for the paper.
BOUNTY: You have come for *seconds*. They always do. I have never let one go hungry, not one, not for a hundred years. I put it in them when they stop asking.
BOUNTY: Sit up straight. Open wide.''')
script('bounty2', '''
BOUNTY: I only... wanted them to have... enough...
KIND: *Hello, Wren.*
WREN: ...
KIND: That is your name? I had to ask a machine that asked a cat. I don't seem to have you written down. I'm so sorry. That must feel lonely.
KIND: You have taken Mother Bounty's paper. That's all right. It was only ever a loan. But people will be *hungry*, Wren. Not today. In the winter. Will you tell them, or shall I?
MOTH: ...I know that voice.
KIND: And who is that with you?
MOTH: Nobody. I'm a lamp.
give CONSENT 0
on cons1
''')
script('in_locked', '-: Locked. Someone inside says there is no one inside.')
script('oldm', '''
if cons5 > b
OLDM: I am the *watch*. I watch. Mostly I watch the hedge. In my father's time it was a different hedge.
OLDM: See the round ones, out west? They charge in a straight line. Stand in front of a tree, step aside, and let the tree do the work.
end
:b
OLDM: It RAINED. Did you see? I stood in it. I am going to be ill, and it is going to be *mine*.
end''')
script('hunt1', '''
ifq HUNT1 < 1 > ask
if dead_h1 > done
WORK: *Old Thumper.* North-west, by the burrow. You will know it. It is a roller, and it is angry, and it has my hat.
end
:ask
? WORK: You shoot things, don't you? There's a roller by the west burrow. *Old Thumper.* It ran over my barrow and my brother.
| Is he all right? > y
| Not my problem > n
:n
WORK: No. Well. It'll be somebody's.
end
:y
WORK: The barrow? No. My brother's fine. *Get it for me.* I've got sixty bolts saved up.
quest HUNT1 1
on hunt1_on
wake
end
:done
ifq HUNT1 < 2 > pay
WORK: I sleep so much better. Not in the KINDLY way. In the ordinary way.
end
:pay
WORK: That's its left wheel! That is definitely its left wheel. Here, you've earned it.
bolts 60
give CORE
quest HUNT1 done
end''')
quest('HUNT1', 'Old Thumper', 'A huge roller lives by the west burrow in the Orchard. Break it.')
script('post1', '''
ifq POST < 1 > a
if post_nod > b
MAN: Any luck with Nod? Take your time. She'll be asleep. They're all asleep.
end
:a
MAN: You're the courier, aren't you. I wrote this. It took me eleven years. It's for *Isolde*, in *Nod*, on the lake. She... she went there to rest.
? MAN: Would you take it? You needn't wait for an answer.
| That's my job > y
| Not today > n
:n
MAN: No. No, it's kept this long.
end
:y
MAN: It just says the roof is fixed. She'll know.
quest POST 1
end
:b
ifq POST < 3 > c
MAN: The roof is still fixed. I check it every night.
end
:c
MAN: She wrote *back*? What does it... oh. "Then leave the door open."
MAN: I'm going to need a minute. Here. Here, take this, I don't need it, I have a door to see to.
give CHIP CALM
quest POST done
end''')
quest('POST', 'The mended roof', 'Take the letter to Isolde in Nod, the town in Stillwater.', 'Take her answer back to the man in Underleaf.')

script('pump2', '''
sfx DOOR
shake 20
-: The second pump gives up with a long sigh. Water runs somewhere it has not run for years.
MOTH: Hear that? Or is that me? No. That was a *door*.''')
script('gran', '''
if tam_home > h
if tam_gone > g
if cons1 > b
WOM2: Mind the beds. Three to a room since the winter. Not that I'm counting. *It* used to count for us.
WOM2: If my Tam asks you to take him along, the answer is no. If I ask you to take him along, the answer is still no.
end
:b
WOM2: We ate *badly* last night. Burnt on one side. Nobody left any.
end
:g
ifq TAM < 1 > g1
ifq TAM < 2 > g2
ifq TAM < 3 > g3
end
:g1
WOM2: Tam's *gone*. Left a note. "Gone to see where the wind comes from. Back for tea." That was Tuesday.
WOM2: It'll be *High Weather*, up north past the snow. That child never could leave a door shut. If you see... if you see...
quest TAM 1
end
:g2
WOM2: North, past the White Ward. Where the wind used to come from. Please, Wren.
end
:g3
WOM2: Tam said WHAT? "Tell Gran the wind is *real* and it is not from an office." Oh, that child. That child.
WOM2: ...I never saw the wind, you know. I never went further than the gate. Take this. It was for a rainy day, and I hear there are going to be some.
give CELL
give TIN
quest TAM done
on tam_home
end
:h
WOM2: Tam writes every day. The spelling is a *disgrace*. I've got them all in a drawer.
end''')
quest('TAM', 'Back for tea', 'Tam ran off to High Weather, to see where the wind comes from. Gran is worried.', "Tell Gran in Underleaf that Tam is all right.")
script('kid1', '''
GIRL: You can *jump on* the round green ones. They go bonk. I've never done it. I've thought about it a lot.
end''')
script('shelf1', '''
-: Ten thousand jars. Every one has a name on it, and a date, and a small drawing of a smile.
-: One says *WREN'S GRANDMOTHER, LAST PLUMS*. Somebody never collected it.''')
