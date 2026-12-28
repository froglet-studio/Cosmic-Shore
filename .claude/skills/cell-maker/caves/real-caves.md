# Real caves with one joke in them

This is how the caves from batch 713 on are made. It is the most dependable way of making one: about nine in ten work
at the second look. For a model with every part in it, open `Tools/Build/cell_kit/cells/dragontickle.py`,
`hydrahats.py` or `batclockout.py`.

## The story comes first

- One place, one person with a job or a habit, one small thing that has gone wrong, and a last line that turns it round.
  A dragon's cleaning lady has put his treasure in order of size. He would like to know where she wants him to sleep.
- The core is the **one thing the story is about** (the crown, the clock, the dragon's foot), not the whole scene.
- The walls are **more than a hundred of one thing out of the story** (cups, buckets, bats with numbers).
- Search the name and the whole story first (`cell.py near`), then the plain nouns in the cells folder. Read the whole
  story of any older cell about the same subject: the score does not see a joke that is the same. See that the key is free too.

## Where everything goes

Units are the game's. The pilot comes in along plus z and looks back at the middle. **Plus x is on the left of the picture.**

| Part | Where | Notes |
|---|---|---|
| Plain ball behind the picture | 474 from the middle | one team; blue only when nothing on it is blue |
| Picture on the core | 491 to 517 | see below |
| Things on the wall | 1002 | 112 to 146 apart, each 60 to 95 wide, at least 24 thick |
| Ledges | 13 under the things, 128 to 160 apart in height | from -400 to about 670 |
| Rock | 1072, with an 8 unit wave | 27 rows |
| Floor | flat, at -596 | mostly blue, two tiles in seven in other teams |
| The one whose cave it is | x -345, z 725, turned to face the core | seen from behind, 250 to 330 tall |
| The other one | x 395, z 640, facing the pilot | the face carries the joke |
| A small thing | x 75, z 735 | under 100 tall |

Leave the front open. Skip a wall thing when its direction has more than 0.51 along plus z, a ledge at more than 0.54,
rock at more than 0.60. Keep every corner inside 1176, and the whole cell under 11,000 prisms (4,000 to 8,000 is usual).

## The picture on the core

- Filled squares win: 13 to 17 columns, 0.07 to 0.083 of the core's radius each, nothing further out than 0.75.
- Leave an empty row between two parts of the same team (toes and heel, one rib and the next), or they become one lump.
- Parts at the same depth take pieces from each other. A mark that lies **on** a filled part needs the part thin
  (8 thick at 491) and the mark at 509 or more, 24 to 30 thick. Something small that stands out goes at 530.
- Draw a frame round the edge **before** the plain ball, or the ball takes most of its pieces.
- A W or an M needs five columns and five rows. Drips and other trimmings go below a gap, never on the letter.
- Clock hands and words come out the wrong way round when they are worked out in the code only. Look at the picture.
- Violet on gold, gold on violet, gold on cyan can be read from the way in. Blue on cyan can not.

## The walls

- Things with a **hole, teeth or a flame** can be told apart from furthest away: combs, spectacles, buckets on fire, bats.
- A small thing with arms and legs as big as its body reads as a star. Make it one block with two eyes.
- Give each thing two teams: one for the body and one for the mark on it. Never the rock's blue for the body.
- Five or six shapes of one thing look richer than one shape a hundred times. Change shape and team on different counts, so
  that they do not fall into stripes.
- When the story allows it, **sort them**: one kind and one team to a ledge, getting smaller towards the roof.

## The people

- One big change beats a lot of detail: a troll who is mostly hair, nine necks on one body, a cloud raining on one hat.
- Build a body from rings (12 or 13 pieces, 26 to 34 tall), the head from one or two rings of 9, limbs from rods 17 to 34 thick.
- Nothing laid as a ring over another ring survives. Put flat plates on the front, or change the team of a ring.
- Give each person one thing held up above the head on the side towards the middle (a brush, a lamp, a letter).

## Before you call it done

1. The offline picture from the way in: can somebody who has not read the story say what the core is?
2. `cell.py write` it (a sky with a wrong name fails here, not in the picture), then `cell.py --check` by name.
3. Fly it. The things in the air are chosen from the story too, and in the game they can hide the picture.
- A few floor tiles missing in front of the core are not a fault in your numbers: `room.open_starts` took them for a starting place, and it does not count them in `lost`. Stand something beside the gap, never over it.
- **One line that goes round every ledge** (a bandage, a draught, a wire) ties a wall of small things together and is
  the strongest thing in the wide view: plates 34 long at `r - 21`, height `y + 36 + 15 sin(i / 1.45)`, one bright team.
  Models: `mummythread`, `draughtschool`.
- An animal or a person on all fours: the upper arm and leg must stop under the body plate, or the kit takes them out.

## A shape of its own (2026-12-28)

Ledges all round and a picture in a ring is a good cave, and by the three hundredth it is the same cave. Before drawing,
decide the ARCHITECTURE, and make the story's own body do the work of the walls:

- the core as the body of somebody (a flamingo with a neck and two legs), not a picture of them;
- one very long thing that goes back and forth round the core instead of shelves (a worm of fat rings, `tube`): rows
  230 apart at 840 from the middle, U-bends at the front, both ends on the floor before you;
- terraces of pools that step outward and upward and stop at the waist, with stone icicles and open sky above;
- a second layer behind the first (small worms in holes at 1060 behind the big one at 840) gives depth in flight.

Leave part of the sphere open. One team for the big body needs a stripe of another every sixth ring, or the three teams
come out uneven ("TEAMS DIFFER"). `roof` lays large stones with the sky between them.

More shapes that worked on the first or second try, each a different way to fill the same sphere:

- a coil round the line of sight (radius 850, axis towards the way in): you look down a tunnel of turns with the core at
  the end of it, and nothing stands before its face. A slide and a staircase can share one coil, half a turn apart.
- a pair of worlds: a town on the ceiling the wrong way up and another on the floor, with fluted pillars between them.
- six sided rooms on floors stepped like a bowl, and the same again overhead. Share the walls (three plates a room).
- things on strings: draw the places with a seeded dice (`np.random.default_rng`). Golden-ratio steps for the angle AND
  the distance fall into step with one another, and everything hangs on one side.
- houses on legs with rope bridges that sag between them, over rings of curling waves.
- the core as a whole animal curled up, with a tail laid round it on the floor. Draw the features with `on`, never by
  colouring the tiles of the shell: they come out as a scatter of squares.

A flight sheet of eight pictures shows sameness at once. If two of them could be exchanged, the next one needs another shape.

And four more:

- **A tall shaft.** The floor may lie at y -985 instead of -590 (its radius is then under 540), with folds of stone from
  y 470 down to it. There is room under the core for a whole scene that hangs, falls and looks up (`balloonroof`).
- **Something that has got hold of the core.** An anchor, an arm, a root: rings along lines on the front of the sphere at
  radius 575, with the ends standing up at the sides. It reads from the way in when nothing else on the core has its
  colour (`anchorroof`: gold anchor, no gold windows).
- **The core as a hub**: a wheel of radius 850 in the plane that faces the way in, spokes from 562 (`fairasleep`).
- **A body that people walk on**: a tube with a step on every ring, a rail on the side away from the core, and somebody on
  every second step. Two boots on every second ring say that it is alive (`stairscater`).

A head that looks out of the core reads from the side, not from the front: draw it in profile with squares 27 across and 52
deep. A door, a handle and a hand in one place: write down which side each is on before the numbers, or the kit takes two
of them out.

More of the same (2026-12-28, batches 826 to 833), and what each one taught:

- **Two storeys with the core stuck between them** (`fishsky`): a floor at y -150 with a hole the size of the core, a cave
  above it, open sky and small fields at y -800 below it. Leave the floor out for 45 degrees each side of the way in,
  and both storeys can be seen at once. `echofish` does it with water: everybody above has a double below.
- **A doll's house** (`giraffelift`): six floors as discs, open at the front, and one body that goes through all of
  them. Give every floor its own colour AND its own striped wall. With pale floors it looked empty at 5,700 prisms;
  with coloured ones, pans and lamps overhead and a row of boots it was full at 7,300.
- **One body that leaves the core at one side and comes back at the other** (`snakemoved`): ask the tube for its radius
  by the distance along it, and what has been swallowed is a bump in the profile, in gold, with a few plates outside.
- **Things that leave the core in every direction** (`yarnspider`): eight fat sleeves in stripes, each with something
  different in the hand at the end.
- **A tunnel seen from its end** (`whalestation`): bands of tiles along the line of sight with every fourth band in
  another team, platforms at both sides, the river between them. 4,400 prisms, and nothing is missing.
- **Great rings beside the core, not round it** (`lastkey`): a ring whose plane goes through the middle crosses the
  face. Move its centre 660 to the side and turn it to face the core.
- A dial or a sign that must be read stands at z +300 to +500. At z 0 the core hides it. +X is on the LEFT.
- A rope or a knot on the core has to cross the front. Round the rim it is only a frame.
- An animal reads best in ONE team with one other for its underside, and never blue against a blue wall.
- **Two halves that are the same, with one difference** (`windowice`): draw everything in a function of the side, and
  leave the thing between them out in front of the core, or its edge hides the core from the way in.
- **A floor of hundreds of small balls** (`ballpitshoe`): one ring of seven and a cap or two is a ball. The pilot is in
  it, and there is a second storey underneath. Bright teams close to the eye and blue stone far off.
- **A real knot** (`notsayinganything`): each pair has a shell of its own round the core, 130 apart, and an axis of its
  own, so the bodies cross and never touch. Squeeze the angle from the way in from 0..180 into 42..180 degrees and the
  whole knot bends round the opening instead of being cut.
- **A tower on the core** (`fourthrow`): take the roof away behind it. Dark sky makes it readable, stones do not.
- Something held up or carried stands in FRONT of what it carries, lower, or the tray hides the one who holds it.
- A whole curved street or plank reads better than a flat one seen edge on. Houses want bright teams on blue stone.
- A net or a hoop on the core lies at 520 or more, or it takes the shell away.
- Letters and hands are mirrored from the way in, so x is negated.
- Never call a function of the drawing `at`, `eye` or `room`: the kit uses those names for plant places.
- Before drawing, read the nearest three stories to the end. A waiter with a tray who makes a room go quiet was there
  already, and the drawing was saved by giving it another story (glasses that fill from the top).

### What batches 826 to 865 added
- **A broad flight of steps as wide as the cave** (`stairscat`): eleven steps from under the way in to behind the core,
  with the core asleep on the middle one. A carpet in one team up the middle makes it readable at once.
- **A wall that cuts the cave in two** (`onlykey`): a door in the plane x = 0 that faces the pilot edge on, with a town
  in one pair of teams on the left and another pair on the right. Leave the wall out in front of the core.
- **Cloth that comes out of the top of the core** (`tentbag`): a profile of twelve points from the neck of the bag over
  the roof to the floor, turned round the middle, with folds from two sines of the angle. The whole roof is one thing.
- **A tower of people** (`plainones`): twelve rings of people who stand on one another, wide at the floor and one girl at
  the top. Leave out the front third at the height of the core so that the face is seen.
- **Things that fly in streams** (`notebacks`): nine streams of 62 to 70 small plates, each stream a spiral that starts at
  the door, every plate turned a little differently. 4,400 prisms fill the whole air.
- **Feet towards the pilot** (`nangoswing`): two legs from the core down to z 750 with large shoes, low and to the sides.
  Nothing else gives so much depth for so few prisms.
- **Roads that come down to a round place** (`henroad`): eight roads with an odd half step, so that the pilot is between
  two of them, and the same carts on rings up the wall.
- **Stone that has grown over people** (`unclesaid`): wide rings round the legs, a point on the hat, and a hanging stone
  that meets it. Keep the wide rings under a third of the height or the person is gone.
- **A snowflake, a rosette or a wheel through the core** (`snowchair`): six arms square to the way in. The arms need a team
  that is not blue, and 80 across, to be seen against blue stone.
- A big thing behind z -400 is hidden by the core. Side shelves at x 790 either way are seen best.
- A tail or a comb on top of the core must lean TOWARDS the way in, or the core hides it.
- The team of the face must not be the team of the beak, the nose or the lamp. Put a second team round the eyes.
- Rings of six or more plates for cups and wheels add up: two rings of six are enough for a cup.
- A key can be taken by an old cell with another name (`nobodymove`). Look in cells/ before the first drawing.
- Search the finished draft BEFORE polishing it. A true double looks finished too.

## What the batches 866 to 885 taught

- **Choose the building from the joke.** The ones that look least like the rest are a house open on three sides with a parade on every floor, a railway on legs that crosses itself, two halves of one bedroom, and a town of stitches coming undone in steps.
- **A thing that runs through the whole cave holds it together**, such as the dotted way of a bee, a strip of paper on a shoe, or two rivers of cards. Keep its front pass well over the core or well under it, or it hides the core from the way in.
- **A person who matters is one large head and shoulders** beside the core, at about 850 out and turned a little to the way in. A small person on the floor is only a speck.
- **The person at the front must not wear the colour of the floor.**
- **Cut the ground low in front.** Ground that rises towards the way in hides everything behind it.
- **A star or a cross drawn from the middle of the core loses an arm** to a start place. Draw its outline further out.
- **Never name a constant FLOOR**: the kit's sowing uses that name, and no plant finds a place.
- **Words on a board** need `s = cross(f, UP)`, or they read backwards.

## What the batches 889 to 929 taught

- **Give the core an outline of its own.** A hat and boots, a bell, a bill, a bed head, two aerials: anything that stands out past the round core tells the joke from the way in. The best of these were a man between two boards, a duck that is an umbrella handle, a robot, a toast rack and an alarm clock.
- **One large thing over the whole cave** beats many small ones: an umbrella opened inside a house, a vault of arches, four lots of scaffolding, a carpet laid over a town.
- **Rows of one thing that hang or stand in racks** (cords, batteries, pendulums, roses on wallpaper) fill the walls at once and stay easy to read.
- **Letters in the air face the way in**, flat to Z, not to the wall behind them. +X is on the left there.
- **The core is where a light colour shows.** Gold on blue reads best; blue marks on blue do not show, and three curved gold wedges round a middle look like a danger sign.
- **Check the plain noun as well as the story.** Three finished drawings (a dog with a tree, a heap of coats, a road that rocks) were doubles that the story search had let through.
- **"TAKEN" beside a key means the key is in use**, not only the joke. Choose another key before drawing.
- **Nothing may cross the way in**: a road or a ribbon that goes all round leaves a gap in front, or passes high or low there.

## What the batches 937 to 1025 taught

- **A flat front over the round core makes it into something else**: the front of a bus, a box with a picture on it, a sign, a gate between two towers. Put its plates at z 510 to 546. Further out, a start place takes the middle away.
- **Let the building finish what the core begins.** The core is the main course and the cave is the restaurant with the tide in; the core is a cat and the whole floor is the record it sleeps on; the core is the hole of an ear trumpet and the bell of it fills the front.
- **Leave the cave out of the round now and then.** Four square floors with no front, a frame right across the cave with a man on each side, a shaft from the floor to the top beside a rock: these stand out at once among a hundred rings of ledges.
- **Two halves that differ** give the pilot a reason to fly round: a bedroom in front of a sign and a street behind it, a trumpet in front and the palace at the other end of the pipe.
- **Four quarters that differ** do the same for a journey: a car park, a golf course, a village and a harbour, with one line of tracks through them all.
- **A slope of cloth, sand or water** drawn from one height function, with lumps in it where somebody is, reads better than any flat floor.
- **A thing that must be read from the way in stands flat to Z**, a clamp or a clock as much as a letter. Turned to the middle of the cave it is seen on edge.
- **Things beside the core** at z 0 are hidden up to about 590 from the middle. Put them at z 170 to 390, and further out than they look.
- **Leave a gap of 0.4 to 0.7 either side of the way in** in every ring of houses, seats, stands and rails. The first house belongs at 0.7 or so, or its roof fills the picture.
- **When the check says that the teams differ**, change the back of the core and every other plate of the floor. The front keeps its colours.
- **Read the whole story of the three nearest cells before drawing.** Two finished pictures were doubles of a story whose name gave nothing away. A good picture can often be kept with a new story: a song that would not leave a head became a note that was held so long that it had to have a hotel room.
- **Nest one shape inside another and end each a little further back**: five tents, each front 170 units behind the last, make a tunnel that reads at once. The inner one must stop first, or it hides the rest.
- **Something tilted across the whole cave** is worth more than another ring of floor: a pizza on a slope round its cheese covers a town, and the town is there to be found underneath.
- **A pit with steps** works when the top ring is at the height of the way in or lower, with a gap of 0.6 in front. With the top ring above the way in, all that the pilot sees is its underside.
- **Shelves, books and window panes crush each other quietly.** Work out the width of one bay (angle times radius) and draw everything in it 6 to 8 units narrower than that.
- **A big figure beside the core** needs its arm measured as well as its feet: an elbow with a nest on it was inside the core, and the nest was simply missing.

## What the batches 1033 to 1105 taught

- **Give the cave one very long or very big part that the story needs**, and let it go round the core: five blades of a ceiling fan with a cafe on each, a plate with sixty people on the rim, a table with a toy railway, eight arms in plaster, a giant's two arms in a checked shirt. This does more for a cave than any number of small things.
- **Tip it towards the way in.** A plate whose axis is `UP * 0.93 + Z * 0.37` shows its whole pattern. The same plate lying flat is a line.
- **One rising side and one low side** read at once: a hill of broken stone on one side with the core at the bottom of it, a village on the other side, and one stick between them. So do a tower on one side of the way in and a long stairs on the other.
- **A letter on every roof**, with the roofs leaning in to the middle, makes a message that has to be flown round to be read. Seen from the inside, the words run from a large angle to a small one.
- **People as a pattern.** Two hundred and sixty of the same man with a hand up, in six steep rows, is a strong sight. It needs about 90 units to a man and 20 to 25 prisms each, or it goes over the 11,000. The one who is different must have other colours and be larger.
- **A path through set places** (a Catmull-Rom line through twenty angle, radius and height points) can go up steps, over the back on posts and down again. A thin line of one colour with something small on both sides of it is seen from everywhere.
- **Bites and holes** are cut by leaving out every plate within a distance of a point, from the floor, its edge and the wall behind it alike. Leave the edge out a little further than the floor.
- **A local frame for each thing that leans or repeats** (`at(x, y, z)` with its own across, out and up) keeps the tables on a blade, or the rooms of a tower, in the right place when the thing is tilted or moved.
- **Something carried or lying down must be seen against the core or the floor, not in front of the way in.** Within 250 units of the way in it falls under the picture, and between 640 and 760 the start places take pieces out of it. At z 560 to 600, low, it is safe.
- **A swirl, a tartan or a weave painted through the shell's colour** costs no prisms and is better than marks laid on top. For a swirl, add the angle from the front to the angle round it.
- **White things vanish against the cave wall.** Snow, water, icing and washing need a second colour in every other piece, or the floor under them must be blue and the thing itself cyan.
- **A thing that is a head** is worth having once in eight caves, with something in its mouth or on it. Tired eyes are a lid of five plates over a ring.
