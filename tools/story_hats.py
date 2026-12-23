"""What people say about what Wren has on her head. Once each, and then they go on with what they were going to say."""
from scr import SCR
def react(name, hat, text, fl=None):
    s = SCR[name]; f = fl or 'hr_%s_%s' % (name, hat)
    if ':_h0' not in s: s = '\n:_h0\n'+s.strip()+'\nend\n'
    SCR[name] = '\nifhat %s > _h%s' % (hat, hat)+s+':_h%s\nif %s > _h0\non %s\n%s\ngoto _h0\n' % (hat, f, f, text.strip())
R = [      # who, which hat, what they say
 # ---- Underleaf and the Orchard
 ('elder', 'frog', "ELDER: Wren. There is a *frog* on your head.\nWREN: His name is Gerald.\nELDER: Good. I was worried that you hadn't noticed."),
 ('elder', 'tophat', "ELDER: *Who's died?*"),
 ('elder', 'odd', "ELDER: Your hat is looking at me.\nWREN: It does that.\nELDER: Well. *Good morning*, hat."),
 ('farmer', 'paper', "MAN: Is that *paper*? If it ever rains again, you'll be wearing porridge."),
 ('farmer', 'bunny', "MAN: So it was YOU that had my carrots."),
 ('gossip', 'party', "WOM: Whose birthday is it? ... *Nobody's?* Oh, love. That's worse."),
 ('gossip', 'wig', "WOM: You're the image of my aunt Dorothy. *Horrible* woman. It suits you."),
 ('baker', 'tophat', "OLDW: And will sir be wanting that on a *plate*?"),
 ('baker', 'lamp', "OLDW: Good, a light. Put your head in the oven and tell me what colour it is."),
 ('percy', 'frog', "KID: Is he REAL? Does he bite? ... Percy LIKES him."),
 ('oldm', 'nightcap', "OLDM: Now *that* is a watchman's hat. Thirty years I've worn one on duty. Nobody has ever caught me."),
 ('tam', 'paper', "TAM: Did DOT make that? She made me one too. It had holes in it. She said they were *windows*."),
 ('tam', 'frog', "TAM: Why have you got a frog?\nWREN: This is Gerald.\nTAM: Can *I* have a Gerald?"),
 ('juno', 'lamp', "JUNO: Ooh, a two-cell. Turn round? ... It's wired backwards. *Don't touch it.* It works better."),
 ('juno', 'odd', "JUNO: Is that a real one? Can I take the back off?\n-: The hat shakes its head.\nJUNO: It said NO! Oh, I'm so *proud*."),
 ('bas', 'nightcap', "BAS: A nightcap. In the middle of the day. ... I'm not judging. I'm *jealous*."),
 ('bas', 'wig', "BAS: Whatever it is, *I didn't do it*."),
 ('store', 'tophat', "MAN2: A quarter off, for the gentleman! ... I don't know why I said that. *It's the hat.*"),
 ('gran', 'nurse', "WOM2: Take that off before they see it. One look at a nurse and they've *all* got ears."),
 ('kid1', 'bunny', "GIRL: If somebody jumps on you, do *you* go bonk?"),
 ('listener', 'frog', "HOOD: Does he talk? ... If he ever does, you come and *get me*."),
 # ---- Stillwater
 ('vesper', 'nightcap', "OLDW: Take that off. This town has had *quite enough* of that."),
 ('bellman', 'nightcap', "OLDM: Ah, are we both pretending? *Very* good. Don't overdo the breathing."),
 ('hunt2', 'lamp', "HOOD: Is that thing on? ... I'm only asking because I can never tell if I'm asleep."),
 # ---- The Works
 ('prue', 'lamp', "WOM: *Proper equipment!* I put in for one of those when I was nineteen. I can't remember what I wanted to look at."),
 ('kid3', 'frog', "KID: When I'm big I'm going to be *that*."),
 ('clockman', 'tophat', "OLDM: You'll be from head office. The clock is *fine*."),
 ('marge', 'nurse', "WOM2: Nobody's ill here, dear. We're only *tired*. ... Have you got something for tired?"),
 # ---- White Ward
 ('anselm', 'nurse', "MAN: Ah, the new one! I'm fine. I've written it down. I've written down that I'm fine *four times*."),
 ('girl4', 'nurse', "GIRL: I'm NOT going back in! ... Oh. It's only you. *Have you got any plasters?*"),
 ('nursebot', 'nurse', "BOT: Colleague. A question. After the end of the shift there is *more time*. What is it for?"),
 ('oldest', 'party', "OLDM: Is it my birthday *again*? They go by so quickly, after the first hundred."),
 # ---- High Weather
 ('gale', 'frog', "WOM: My gran used to say that frogs mean rain.\nWREN: And do they?\nWOM: *They used to.*"),
 ('sailor', 'paper', "OLDM: That's a boat, that is. You've got it on upside down. ... Everybody does it *once*."),
 ('chaser', 'bunny', "WOM2: Oh, that's clever. *Aerials.*"),
 ('kid5', 'frog', "KID: Does HE know what a puddle is?"),
 ('tamkite', 'frog', "TAM: I walk all this way. Through SNOW. And *you've* got a *frog*."),
 # ---- Carousel
 ('tilly', 'party', "WOM: Don't let it see you *like* that. It'll make them compulsory."),
 ('clown', 'frog', "OLDM: What do you call a frog on a head?\nWREN: Gerald.\nOLDM: ... I'd been working on that one since *March*."),
 ('composer', 'tophat', "MAN: A *conductor!* ... No? Only the hat? Could you wave your arms about for a moment? *Please?*"),
 # ---- The Stacks
 ('ines', 'wig', "WOM2: No food, no drink, and *no sheep*."),
 ('kid7', 'frog', "KID: Is he in the big book? ... *Don't tell them.*"),
 ('noname', 'tophat', "MAN: I'm terribly sorry. You look like somebody that one ought to know."),
 ('oldpair1', 'bunny', "OLDW: Edmund! There's a *rabbit*. No, don't look it up. *Look at it.*"),
 # ---- The Court
 ('portia', 'wig', "WOM: Your HONOUR! I'm so sorry, I didn't... You aren't, are you? ... You know, *nobody has ever checked*."),
 ('trial', 'wig', "WORK: ALL RISE! ... Oh. Sit down again. It's the *hair*. We get up for the hair."),
 ('oldjudge', 'wig', "OLDM: I had one just like it. It itches, doesn't it? That isn't the wig. *That's the job.*"),
 ('queue1', 'party', "OLDW: Is that for me? Have I *moved up*?"),
 # ---- the Crown
 ('basc', 'paper', "BAS: A paper hat. Into *that* thing's house. I built half of it, and I can promise you: it hasn't got a line in it about *that*."),
 ('crelder', 'bunny', "ELDER: You are going to say no to the greatest machine in the world. In *those*. ... *Good.*"),
 ('crtam', 'odd', "TAM: Your hat's waving at me. *I'm waving back.*"),
 # ---- the Hands, and the one they belong to
 ('bounty1', 'paper', "BOUNTY: And *paper*, on your head! You'll catch your death. I knit, you know. I have knitted for *everyone*."),
 ('lull1', 'nightcap', "LULL: Oh... and you have *dressed* for it. You're my favourite already."),
 ('nine1', 'lamp', "NINETY: A SAFETY LAMP! *CORRECTLY WORN!* THE FIRST ONE THIS CENTURY!"),
 ('mercy1', 'nurse', "MERCY: Oh! Has the agency sent you? ... No. No, the *shoes* are wrong."),
 ('barom1', 'frog', "BAROM: That is a frog. ... It is *hoping*. Please tell it not to."),
 ('jolly1', 'party', "JOLLY: The HAT! You wore the HAT! ... I leave one on every chair. *Nobody ever wears the hat.*"),
 ('cur1', 'tophat', "CURATOR: One hat, tall. *Two hundred years overdue.* I shall overlook it."),
 ('even1', 'wig', "EVEN: That is my wig.\nWREN: Dot made it.\nEVEN: Then... who is wearing *mine*?"),
 ('kin1', 'frog', "KIND: You are wearing a *frog*.\nWREN: His name is Gerald.\nKIND: He isn't on my list, either. *How nice* for him."),
 ('kin1', 'bunny', "KIND: You've come to switch me off. In *ears*.\nWREN: Yes.\nKIND: Thank you. I was so worried that it would be *solemn*."),
 ('kin1', 'odd', "KIND: Is that... is that one of *mine*? That's very old work. I must have been *so small*.\n-: The hat waves.\nKSORRY: It's happy. I never wrote that down. *I never knew they'd gone off and been happy.*")]
for n, h, t in R: react(n, h, t)
for n in range(1, 10): react('dot%d' % n, 'odd', "DOT: *I* didn't make that one.\n-: She walks all the way round it, twice.\nDOT: It's better than mine. What's it drawn *with*?", 'hr_dot')
