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
