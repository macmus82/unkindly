"""The FILES page: every machine Wren has met and what to do about it. A name of 14 letters at most, then five lines of 18. The first 27 stand in the order of ents.FOES."""
from ents import FOES, BOSSES
FILES = [
 ('Tender', 'Walks up and tidies you away. Jump on its head.'), ('Buzzer', 'Hovers, hums, dives. Step aside, or say NO as it lands.'), ('Sentry', 'Never moves. Shoots at where you are, so be somewhere else.'),
 ('Usher', 'The shield stops shots. Get behind it, or stomp it, or tether the shield off.'), ('Roller', 'Lines up, then charges. Let it hit a wall. Stomps crack its armour.'), ('Spitter', 'Lobs a ball that bursts into four. Keep moving.'),
 ('Tick', 'Runs at you and goes off. Shoot it early. The bang hurts its friends, too.'), ('Luller', 'Sleepy smoke makes you slow. A NO blows it away.'), ('Welder', 'Comes close and breathes fire. It cannot turn while it burns.'),
 ('Nurse', 'Mends the others, and has needles. Deal with it first.'), ('Dose', 'Hops. When it breaks there are two of them.'), ('Half a Dose', 'What is left of a Dose. Quick, but one stomp will do.'),
 ('Bolter', 'Too high to stomp. It marks the ground first: do not stand on the mark.'), ('Jack', 'Nothing hurts it in its box. Wait until it comes out to sing.'), ('Double', 'Does what you do, backwards. Shoot in short bursts and it stays quiet.'),
 ('Indexer', 'Vanishes, comes back near you, throws three needles. Hit it then.'), ('Gavel', 'Leaps and slams. Jump over the ring, then stomp it while it rests.'), ('Bailiff', 'Big and armoured. Crack it with a stomp or a charge before you shoot.'),
 ('Gaze', 'Its beam sweeps round. Go the same way as the beam, or jump it.'), ('Hopper', 'Hops about. Handy for cooling a hot gun.'), ('Prickle', 'Spikes on top. The one thing you should not jump on.'),
 ('Cannon', 'Fires straight ahead, always at the same height.'), ('Piston', 'Falls when you walk under it. Wait, then run. It does not break.'), ('Leaper', 'Jumps out of the same gap every time. Count, then go.'),
 ('Gull', 'Lives up on the mail runs. Nothing personal.'), ('Dart', 'Stops. Points. Goes. Be higher or lower by then.'), ('Balloon', 'Breaks into a ring of shots. Break it from far away.'),
 ('UPDATED', 'Faster, louder at the end, mends others, or takes no shots: stomp it. More at night.'), ('Warden', 'Sits half-way down every dungeon. Each one has its own habits.'), ('Mailer Daemon', 'Returns to sender. So can you: say NO to what it throws.'),
 ('Mother Bounty', 'Hides under a lid. The tether pulls it off.'), ('Lull', 'Nothing hurts a dream. Light the lamps to wake her, and keep them lit.'), ('Foreman Ninety', 'A walking wall. A charge cracks him. One that he swallows does better.'),
 ('Doctor Mercy', 'She mends herself. Freeze the drip.'), ('The Barometer', 'Goes up out of reach and blows. The tether brings it down.'), ('Jolly', 'The box jumps on whoever is laughing. Let it have the echo.'),
 ('The Curator', 'Writes down every shot and reads it back. Give it nothing to write.'), ('Justice Even', 'Hurt him on one side only and nothing counts. Keep the scale level.'), ('KINDLY', 'It is sorry about all of this. It means that. Say no anyway.')]
assert len(FILES) == 27+3+9 and FOES[26][0] == 'MINE' and FOES[27][0] == 'GLOVE' and [b[0] for b in BOSSES[:10]] == ['BOUNTY', 'LULL', 'NINETY', 'MERCY', 'BAROM', 'JOLLY', 'CURATOR', 'EVEN', 'KINDLY', 'WARDEN']
