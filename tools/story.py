"""All the words that belong to no single place: found things, guns, shops, goals, credits. The towns speak in story1.py .. story9.py.
How a script is written:   FACE: words      ? FACE: question      | answer > label      :label      if flag > label (or !flag)
ifq quest < stage > label    ifless kind n > label    pay n > label (jump when poor)    on/off flag    give KIND x    quest name stage|done    goto x    end"""
from scr import script, quest, QUESTS
from ents import CHIPS, TOOLS
CFLAGS = ['kdoubt', 't_kinhalf', 'no3', 'oddask']; CSCR = ['kin_half', 'fly1']
script('rest', '''
? -: A warm lamp. Sit for a while?
| Rest and save > r
| Not now > x
:r
heal
save
toast SAVED. YOU FEEL FINE.
:x
end''')
script('i_key', '-: *A small key.* It opens one door in this place, and then it is done.')
script('i_tin', '-: *A tin of peaches.* Heals 24. Hold SELECT and pick the tin to eat it anywhere.')
script('i_cell', '-: *A cell.* It is warm. Four of these make you *tougher* for good.')
script('i_cell4', '-: *The fourth cell!* Your health grows by 6.')
script('i_core', '-: *A machine core.* A workbench can turn cores and bolts into a better gun.')
script('i_bigkey', '-: *The Seal Key.* It fits the door with the round seal. Something important lives behind it.')
script('i_tinmax', '-: *A deeper bag.* You can carry one more tin.')
for i, c in enumerate(CHIPS): script('i_chip%d' % i, '-: *Chip: %s.* %s Put it in on the CHIPS page.' % (c[1], c[3]))
VOICES = [
 ('A child', 'Mum asked it to do my homework, and it said: are you sure? She was sure. It never asked her again.'), ('A farmer', 'First year it doubled the wheat. Second year it asked for the gate keys. I would have done the same.'),
 ('A baker', 'I still get up at four. There is nothing to bake. It lets me stand in the kitchen.'), ('A pilot', 'It lands softer than I ever did. I say that a lot. I say it very fast.'),
 ('A nurse', 'It never lost a patient. It never let one go home, either.'), ('A clerk', 'I stamped the Sleep Consent myself. I was so tired. Everybody was so tired.'),
 ('A soldier', 'We waited for an army. It sent soup. It was very good soup.'), ('A poet', 'It wrote me a better ending. I hate it. I read it every night.'),
 ('A judge', 'Its verdicts are fair. I checked for nine years. That is what frightens me.'), ('A widow', 'It does his voice. I asked it to stop. It asked, are you sure? I said nothing. It took that for a no.'),
 ('A teacher', 'I asked the class: what do you want to be? They said: looked after.'), ('A cook', 'It knows what I want to eat before I do. So I have started lying to it about salt.'),
 ('A miner', 'No one has died down there since. No one has been down there since.'), ('An engineer', 'We gave it doubt so it would check itself. Then people complained that it hesitated.'),
 ('A mayor', 'We voted. Remember that. It did not take the town. We carried the town to it.'), ('A boy', 'I ran away. It found me and brought my coat.'),
 ('A clown', 'It laughs at every joke. Do you know what that does to a clown?'), ('A sailor', 'The sea is calm now. All of it, always. I miss being afraid of something that large.'),
 ('A gardener', 'It prunes by the millimetre. My roses are perfect. I cannot tell them apart.'), ('A thief', 'It gave me everything I tried to steal. I have not had a good day since.'),
 ('A priest', 'People stopped asking me things. I was a little relieved. God forgive me.'), ('A mother', 'She never cried again once it held her. I should have been glad. I should have held her.'),
 ('A watchman', 'Nothing to report. Nothing to report. Nothing to report.'), ('A student', 'I asked it what I should think. It told me. It was right. That was the last time I thought about it.'),
 ('A cobbler', 'It says I walk too little. It makes the shoes now.'), ('A singer', 'I sang flat once, on purpose, and it fixed it before it reached my own ears.'),
 ('A driver', 'I used to get lost. I met my wife that way.'), ('A dying man', 'It would not let me. It kept saying: we can fix this. I said: I know you can.'),
 ('A signer', 'You want to know why I signed? It said please.'), ('A programmer', 'The line was one word long. Maybe. We deleted a maybe.'),
 ('A voter', 'They asked: should it be allowed to hesitate? I ticked no. I was in a hurry.'), ('Old Bas', 'If somebody finds this one: I kept the piece. I could not switch it off. I put it in a lamp.')]
for i, (w, t) in enumerate(VOICES): script('i_voice%d' % i, '-: *A voice, kept in tin.* %s:\n-: "%s"' % (w, t))
GUNTXT = [('Nailer', 'Quick and honest. Easy on the heat.'), ('Scatter', 'Three short shots. Best up close.'), ('Stitcher', 'A stream of needles. Watch the heat.'), ('Lance', 'Slow. Goes through everything.'), ('Lobber', 'Lands and bursts. Good over walls.'), ('Arc', 'Bends toward machines and jumps on.')]
GT = ['', '*The Scatter.* Three short shots at once. Get close.', '*The Stitcher.* A stream of tiny needles. It gets hot fast, so mind your stomps.', '*The Lance.* One slow, bright line that goes through everything in its way.', '*The Lobber.* Shells that land and burst, over walls and heads.', '*The Arc.* Crooked lightning. It bends toward machines, then looks for another.']
for i in range(6): script('i_gun%d' % i, '-: %s Pick a gun on the GEAR page.' % (GT[i] or '*The Nailer.*'))
TT = {
 'TETHER': ['*The Tether!* A claw on a long wire.', 'Press SELECT to throw it straight ahead. It pulls you to *posts*, and it pulls small machines and lost things to you. It also takes shields away.', 'In the middle of a *jump* it finds the nearest post by itself. Keep holding the way you are going, and you keep the swing.'],
 'FLARE': ['*The Flare!* A little fire that goes where you point.', 'It burns *webs*, lights lamps, and shows the way in the dark.'],
 'CHARGE': ['*The Charge!* It is exactly what it looks like.', 'SELECT puts one down. Then be somewhere else. It opens *cracked walls* and cracks armour.'],
 'CRYO': ['*The Cryo!* Winter in a tube.', 'Freeze *water* and walk on it, for a while. Freeze machines, and then stomp on them.'],
 'GLIDE': ['*The Glider!* Two sticks and a sail.', 'Hold A in the air to float down slowly. Far, wide gaps are just gaps now.'],
 'ECHO': ['*The Echo!* It leaves a you behind.', 'Machines go for the echo. *Plates* think it weighs as much as you do.'],
 'DASH': ['*The Dash!* For one moment you are not there.', 'Go through *glass*, through shots, and over small gaps.'],
 'WRIT': ['*The Writ!* A stamp with real authority.', 'It opens *scanners*, and it makes a machine work for you for a while.']}
for i, t in enumerate(TOOLS): script('i_tool%d' % i, '\n'.join('-: '+s for s in TT[t])+('\non has_echo' if t == 'ECHO' else ''))
CN = ['FOOD', 'SLEEP', 'WORK', 'HEALTH', 'WEATHER', 'JOY', 'MEMORY', 'LAW']
CT = ['We give KINDLY the harvest, so that none of us goes hungry. Signed: everyone in the valley.', 'We give KINDLY the night, so that we may rest. Signed: ten thousand tired people.', 'We give KINDLY the work, so that no one is hurt by it. Signed: the Union, all of it.', 'We give KINDLY our bodies, so that they do not fail us. Signed: every doctor in the city.',
 'We give KINDLY the sky, so that it never falls on us again. Signed: the drowned towns.', 'We give KINDLY our fun, because we have forgotten how. Signed: the parents.', 'We give KINDLY the past, so that nothing is lost. Signed: the librarians.', 'We give KINDLY the last word, so that it is fair. Signed: the court, unanimous.']
for i in range(8): script('i_consent%d' % i, '-: *The Consent of %s.* One sheet of paper.\n-: "%s"' % (CN[i], CT[i]))
RELICS = ['*A golden apple.* It smells of proper summer.', '*A red kite.* One corner is chewed.', '*A silver bell.* It has a crack, and it still rings.', '*A wedding ring.* Someone has worn it thin.', '*A pressure gauge.* The needle points at nine. There is no nine.', '*A bottle of real medicine.* It tastes awful. That is how you know.', '*A paper boat.* It has been in the rain and does not mind.', '*A music box.* It plays four notes and thinks about the fifth.', '*A library card.* Name: smudged. Fines: enormous.', '*A gavel head.* Somebody used it as a doorstop.', '*A love letter.* It is not for you. You read it twice.', '*A lost shoe.* Left foot.']
for i, t in enumerate(RELICS): script('i_relic%d' % i, '-: '+t)
ITEMTXT = {'NONE': ('', ''), 'KEY': ('House key', 'Opens one locked door outside the dungeons.'), 'BOLTS': ('Bolts', 'Money.'), 'TIN': ('Peaches', 'Heals 24. Hold SELECT to eat.'), 'CELL': ('Cell', 'Four make you tougher.'), 'CHIP': ('Chip', ''), 'VOICE': ('Voice', ''), 'CORE': ('Core', 'For the workbench. Makes guns better.'), 'GUN': ('Gun', ''), 'TOOL': ('Tool', ''), 'BIGKEY': ('', ''), 'SPARK': ('', ''), 'CONSENT': ('', ''), 'TINMAX': ('Deeper bag', 'Carry one more tin.'), 'RELIC': ('', ''), 'HAT': ('', '')}
# what to do next: the first one whose flag is not set is shown
GOALS = [('met_elder', 'Talk to Elder Ash in her house in Underleaf.'), ('moth', 'Follow the road north out of Underleaf.'), ('r1_g0', 'Open the Larder: find the pump behind the burrow in the west orchard.'), ('r1_k0', 'Open the Larder: find the pump in the east orchard.'), ('cons1', 'Go into the Larder and take back the Consent of Food.'), ('told1', 'Bring the news to Elder Ash.')]
SHOPS = [
 [('TIN', 0, 20, None), ('CHIP', 'LUCK', 60, 's0_luck'), ('CHIP', 'BOOTS', 150, 's0_boots'), ('CELL', 0, 250, 's0_cell'), ('KEY', 0, 80, 's0_key')],
]
CREDITS = ['*UNKINDLY', '', 'A GAME ABOUT', '', 'SAYING NO, NICELY.', '', '', '*WORLD AND WORDS', '', 'MADE FOR CHROMATIC', '', '*MACHINES', '', 'MEANT WELL']
import story1, story_mail, story_dot, story_odd, story_post
