# Caves, forests, landscapes: what made each read as a place

Read this before a cell that should feel like somewhere (SKILL.md section 1) rather than like a thing. Every line was learned by drawing
it wrong first, in the cave, forest, landscape and lineup work of 2026-12-24. Add yours: what worked, what failed, and what fixed it.

## Every place

- **Look from sixteen angles, not one.** A place has no front. Then fly it in the real game (`fly.py`).
- **Tell one thing by how it changes.** A wave from smooth to foam along its crest; one splash at six moments. A row of equal copies says nothing.
- **One line that winds round the whole world** beats many short pieces. Icefall's cliff follows the seam of a ball, so the gallery behind it
  never ends; the 24 shelves before it read as scattered stacks.
- **One field for the whole cell.** A swell, a wind or a level that the ground and everything on it obeys makes one place of many parts.
- **One colour a region.** A colour for each pane is noise. A region under a sixth of the view does not read. Noise-dealt colour on a big
  roof is confetti; bands along its edge are not.
- **Overlapping scales** read only when neighbours never share a team: three-colour the staggered grid, and keep the neutral blue for the tips.
- **Test the start rings before you polish.** `arenas.starts` needs clear rings for 1 to 9 pilots, and a full cell may have none.
  `room.open_starts(w)` opens them by removing the fewest prisms, and stops if that would take more than 3% (in the trunk once the lineup
  thread's fifth set lands).
- **Draw a form as unbroken strands that follow its own flow.** The same tiles scattered read as confetti. Few large forms beat many
  small ones. Keep a band narrower than the radius of its bend.
- **Start check early**, not last. If one team size has no clear start, turn the whole world a little before you cut anything.
- **Put the team colour where the eye must go.** Neutral blue is the backdrop's own colour: the blue tops of the smoke in Black Smokers vanished
  in the game, and a team colour on top brought them back.

## Caves

- **A cave is one continuous wall seen from inside, and it fills the ball.** Separate tubes read as a model of an atom.
- Lay the wall in rows that follow the thing itself (a lava tube's flow lines, a burrow's turns), worked out exactly. `quilt.py` is for walls
  that have no rows of their own.
- Neutral blue works as an outline round windows and mouths when what lies on the other side is a team colour.
- **A picture on a wall works, and it carries.** The Painted Cave draws beasts 800 units long as a raised outline in one team, the
  back filled in and the belly left bare, on a wall of plain blue courses. They stay readable at any distance in the real game.
- **Things everybody knows the shape of** (a goblet, a crown, a sword, a key) read at a glance where a rock form needs a second look.
- A cave that looks jumbled usually changes colour on every small piece. Make the pieces two or three times bigger, give the
  wall one colour, and let only one kind of thing carry the rest (Geode, Glow-worm Grotto).
- Stripes over a quilted wall (folded marble) broke into loose slabs in three tries: the rows cannot follow the stripe and the
  curve of a tunnel at once.
- What hangs or stands in a cave differs in colour from the wall behind it, or it is not there.
- **A built hall is a cave too, and the easiest to read.** An underground railway (Last Train) and an opera house (House Lights) were
  recognised in the first picture: rails, carriages, balconies and a drawn curtain need no explaining. Give each kind of thing one colour.
- Make the famous thing hollow and let the pilot through it: a carriage open at both ends, a barrel, a crown.
- **A flat cut-out must face the traffic.** Hung facing the core it is seen edge-on by everyone flying round it; turn it along the way they fly.
- **A crowd of one animal**: one colour to each animal, wings and all. Two colours to a bat turned a flock into confetti past 300 units.
- **A cupboard is a cave too.** Everyday insides (a bread oven, a wardrobe) read faster than rock, because every shape is known: a pretzel, a
  frock, a top hat, a keyhole for a way in. Hang things from the roof and stand things on the core, and leave each one hollow or holed.
- **Give a known thing its outline in one team colour.** A bicycle with pale tyres was not there; with coloured tyres and a frame laid first it
  read at once, and so did a guitar once its sides were coloured as well as its front. Keep the pale colour for strings, spokes and hands.
- **A plait needs its strands a full width apart where they cross.** Strands 82 across with 80 between them lost two pieces in five; 76 across
  with 107 between, over fewer turns, lost one in seven.
- **Lay the thin telling part first.** Where two prisms clip, the later one goes, so rims and ribs laid after their wall vanish: Cenotes kept
  169 of 758 edge pieces. `Q.first(w, "rim")` at the end of `build` puts a part ahead of the rest. Make a small crystal one solid prism:
  plates on a thing under 30 wide clip each other away.
- **Read the `refused:` line of `cell.py write`.** It still says OK. Five caves had lost a floor, a rim or a roof that way: 691 of 691 pieces in one.
- **Do not reuse the last cave's cast** (2026-12-26): 235 caves had been given the same four plants and creatures, because each new file was started from the one before. They were cast again from the whole roster, each by what the place is (dry, damp, sea, garden, wood, ice), with a nucleus, wall, motes and sky to suit. `cell.py casts` lists the cells that share a cast: read it before every pull request. Plants with a tall form want `scale` 0.4 to 0.6 in a cave, or one of them hides the core.
- Plants beside panes 50 units wide need a scale of 1.4 to 2.4.
- Keep a way in and out as a lane (`Q.lane(STARTS)`), not as a hole cut afterwards. Starts are picked nearest 700 from the middle, so a lane
  cleared beyond 1000 never beats one at 400.
- **Colour by the way a face looks, or by which cut made the wall.** It still reads when far panes merge into flat colour.
- **Bulky small pieces come back as flat chips** when their team has the most volume, because the kit thins the heaviest team. Thicken the other
  teams' panes and they return.
- Two sets of crossing rods need about 24 units between them, or the overlap check takes most of the second set and leaves loose bits.
- **Give each thing its own colour in life where the three teams allow it** (Midnight Snack, 2026-12-25): eggs, carrots, sausages and melon flesh in orange, grapes and cake in violet, glass and rind in cyan. The first draft had orange grapes and violet carrots, and both had to be looked at twice.
- **Big quiet shapes beat accurate ones** (Packed for Ever): a coffin in thirteen even courses reads from anywhere; a jackal needed a body a third larger, and ears larger still, before it stopped being a box on a box.
- **Find the pictures by search, not by hand:** `python3 Tools/Build/cell_kit/views.py <key> <LIST> [height back aim]` tries 24 bearings
  round each thing in the list and counts the prisms in the way. Cameras turned by guess had something in front of them in half of the first
  pictures of Packed for Ever.
- **Turn the thing to its clear view, not only the camera** (Nobody Looking, 2026-12-25): once `views.py` names an open bearing,
  give a thing with a face that same bearing. A brown animal goes orange: a violet bear sank into the blue wall in the game.
- **Hang loose things the right way up** (The Odd Sock, 2026-12-25): shirts and trousers thrown in at any angle were a heap of
  coloured tubes. With the collar outwards and a third of a turn of lean at most they read as clothes. `things.tube` makes a hollow sleeve, leg or sock along a path.
- **Draw a picture from rows of letters, and leave its sky out** (Wet Paint, 2026-12-25): a nine by seven map of plates reads at
  once as a boat or a cat. A formula for hills and a sun with random gaps read as nothing, and the empty sky is the way through.
- **Leave a gap at every joint** (No Strings, 2026-12-25): a puppet of separate fat limbs reads as a person at once, each limb a
  colour block with air on both ends. Openings of any shape: write `hole(x, y, more)` and let `things.rim` walk its edge and `things.local` cut the wall.
- **Draw the lines a thing is known by in a second colour** (Last Collection, 2026-12-25): an address in pale plates turned an
  envelope into a window. A plain sheet with the V of its flap in orange reads as a letter from across the cell.
- **The wall itself can be the subject** (Stay Lit, 2026-12-25): a face cut in the wall, seen from inside with the sky behind it, reads
  further off than anything that stands in the room. `things.polygon` cuts any outline; leave twice the width you think a notch needs.
- **Give the wall one row that repeats** (Swallowed, 2026-12-25): ribs hung round the whole room in one colour say "inside a whale" from every
  start, whatever the small things in front of them are doing. Turn a face to a bearing `views.py` finds clear before you judge the face.
- **Let one thing be half way in** (The Wrong Chimney, 2026-12-25): legs that come through a hole in the wall tell a story no whole figure does,
  and the hole shows the sky behind them. Long danger beams between two lamps (After Hours) read from anywhere; give every beam its own two lamps.
- **Eyes are rings laid before the sheet they look out of** (Nobody Home, 2026-12-25): put them a little proud of the surface, leave the panes out
  round them, and call `Q.first(w, "eye")`. A cell of one long row (teeth) flies empty in the middle: 34% of its views were bare until small busy
  figures stood on the core and one ribbon ran right round the room.
- **Use the weightlessness** (Still Falling, 2026-12-25): household things turned every way and hung at four heights fill the middle of a room better
  than anything standing on the floor, and one shelf wound round the wall ties them together. Two big round windows side by side read as eyes
  from inside (Behind the Eyes); with half the dials and cables taken out they read from every start.
- **Fewer and larger, once more** (Window Seat, 2026-12-25): twenty-seven seats were a litter of small parts; nineteen of them a third larger
  read as seats with people in them. Skeletons (Out of Reach) read when the skull is panes, the ribs are whole hoops and one stands with its arms up.
  Never call a shot "game" in SHOTS: `fly.py` uses that name for its own sheet.
- **Put the giant outside** (Through the Glass, 2026-12-25): a face as wide as the room, drawn on the wall in one colour with the sky behind its
  eyes, is seen from most starts and gives the room a scale nothing inside it can. Keep weed and bubbles off the line to it.
- **Wrap one long body round the core** (Any Day Now, 2026-12-25): a creature that goes once round and a bit over is its own cave, and is seen from
  every start. Give the belly a second colour or the coils merge, and make the head half as big again as looks right.
- **Let the motes be the weather** (It Lives, Not Like That, 2026-12-25): `("Drop", "clumps")` reads as rain through a broken roof and `("Drop", "even")`
  as a spray, for no prisms at all. Pick the mote for what the room is doing, not only for its colour.
- **A round body needs level courses** (Nearly Had It, 2026-12-25): balls tiled from a spiral of points looked smashed; the same balls laid in rows look
  sewn. Limbs as short rings, not blocks. Eight toys at 1.6 times the size read where fifteen did not.
- **Tell the whole story in one opening** (A Lighter Touch, 2026-12-25): a hat, the sky behind it and a slab coming down say more than the rest of the
  room. Put the one thing that matters in the gap where the light comes in.
- **Let something too big look in** (Shut the Door, 2026-12-25): a bear that fills the doorway at 1.28 times the first guess gives a small room its scale
  and its joke. The arch behind it, two courses in two colours, is what makes it read as a doorway.
- **Hang a tunnel across a bare room** (Somebody Flushed It, 2026-12-25): three broken pipes at half size 98, 830 units out, cut the bare views from 48 to
  27 in a hundred and gave the room a run to fly. Leave out two rings in seven so nobody is shut in.
- **Make the long thing hollow** (Nobody Told the Parrot, 2026-12-25): an arm built of rings from half size 93 down to 15 is a creature from
  outside and a tunnel from inside, for the same prisms. Its suckers are rings on the side that faces the core, where the pilot is.
- **A moment, not a place** (Stand Back, 2026-12-25): popcorn drawn as four balls round a gold middle reads at any size, so the same shape fills the
  pan, the air and the floor. Leave some seeds unpopped among them: they carry the third colour and say what is about to happen.
- **Colour by which way it faces** (And Again From the Top, 2026-12-25): eleven folds with one flank edged violet and the other cyan. The same room is
  violet flown up and cyan flown down, for no more prisms, and the pilot always knows which way they are going.
- **Say what the wall is made of** (All the Way Down to the Toe, 2026-12-25): every pane is half of a knitted stitch, two leaning plates to a V, with
  three rounds of pattern in colour. A plain tiled wall says only that it is a room; this one says wool from any distance.
- **Let the wall sag** (What Is the Password, 2026-12-25): the radius of the blankets drops by up to 130 between the four chairs that hold them, and
  each pane turns with the cloth's own slope. Plants meant for a wall must be sown at the same radius, or they stand outside it.
- **Draw glass as the light on it** (How Did That Get in There, 2026-12-25): bands of panes only where a shine would fall, and nothing between. The
  room is still closed to the eye, and everything in it stands against dark sky, where thin gold lines and pale things read that a blue wall eats.
- **Give the wall a waist** (Any Minute Now, 2026-12-25): a wall need not be a ball. An hourglass pinched round the core makes two rooms out of one cell,
  with the way between them past the core on every side. Any turned shape works if one function says how far out it is at a height.
- **Coil a tube round the core** (Try Turning It Off First): one wire wound 46 times is a tunnel you can see out of all the way along. It needs 460 prisms.
- **Clear the glass in front of whoever is outside** (Try Turning It Off First, Cross My Palm): leave no panes between the room and the moth, or the face.
- **A face in closed lines a street wide** (Cross My Palm) reads from the far side of the cell; keep mist, letters and people out of the cone before it.
- **A square room fights a round floor**: a lift with four passengers was dropped, because people who stand on the core stand at every angle to the walls.
- **A wall of bands** (There Goes the Cow, 2026-12-25): eight bands of panes wound up a funnel, with as much night between them as band. It reads as wind, and
  everything carried in it can be seen against sky. Fewer turns make wider gaps: 1.15 turns closed the wall, 0.72 opened it.
- **Tear the wall open round the middle** (You Keep the Hat): a ragged gap with a coloured edge says what has just happened, and lets the sky in where the
  small things are.
- **Count a wall's prisms by height before judging it**: this funnel was first drawn as a flat disc, by a missing term, and looked almost right from above.
- **Show the cut side** (Wait for the Music, 2026-12-25): take a slice out of a layered wall and draw the two faces the knife left. The layers explain
  the whole wall, the gap lets the sky in, and somebody can look through it.
- **Stand one person on the pole of the core**, up through a hole in the roof: they are seen from every start, the right way up.
- **Leave the stitching out** (In Here Somewhere): quilting reads better as dark gaps between panes, with a stud at the crossings, than as coloured lines.
- **Leave out the backs of the folds** (The Real One): a hanging sheet goes flat blue at a distance until the inner side of each fold is a strip of sky.
- **A wall of hot wire** (Somebody Likes It Burnt): zigzag rods on thin racks close a room with 800 prisms and hide nothing behind them.
- **Ask what the core could be** (She Felt It, 2026-12-25): here it is the pea. Five floors bend over and under it, so the whole cell explains the ball in
  the middle, and the rooms are the low spaces between the floors, open to the sky all the way round.
- **Springs are pillars you can see through**: a coil of 36 prisms from floor to roof, nipped at the waist, with thirty of them to weave between.
- **Move the ribbon behind the people** (Nothing Up My Sleeve): a long streamer at 640 crossed in front of everything; at 790 it framed it.
- **Put a face on the core** (A Little off the Top, 2026-12-25): two ringed eyes, brows, a nose, a mouth and ears make it a head at any distance, and hair on
  one side only tells the whole story. The core was also the yolk (Send in the Soldiers) and the mirror ball (Holding the Coats).
- **Hang eyes and mouths clear of the head**: a ring laid at a round head's own radius clips it and is dropped without a word. At the radius plus
  a fifth it stays, and it throws a better outline. Put a hat's brim above the eyes, or it hides them from every pilot who flies higher.
- **Light on a wall is a patch of coloured panes**, with a few thin dashes from the lamp to its edge. No beam needs to be solid.
- **Two people and one thing between them** tell a story from across a room. A crowd does not.
- **Let the pilot out of the building** (It Was Going In, 2026-12-25): a tower at 780 leaves room round the outside for its sails, its garden and the
  people looking in. The same place is a cave from inside and a landmark from outside, with a door at each end.
- **A net is the lightest wall there is** (He Went the Other Way): 11 unit rods in a grid of 27 by 17. It bulges where the core is, so it says the
  ball has just gone in, and the whole sky comes through.
- **A mark on the core goes in the floor itself**: patches laid on top clipped each other and came out as loose squares. Colour the floor's own panes
  inside the shape and raise them by 14, and the patch is whole.
- **Tangled strands must lie down**: spaghetti wound over the core hid it. Flattened below the rim of the bowl, it is a nest with the core in the middle.
- **Things stuck on the core make a clear outline** (It Started Quite Small, 2026-12-25): stand them round the core's edge as seen from the main view, turned
  to face the pilot. The same things scattered over the core, facing up, could not be read at all.
- **Give the core one thing that sticks out and it becomes somebody** (The Good Earring, Could You Take Your Hat Off, Nobody Touch Anything, 2026-12-25):
  ears, a brim, or horns change its outline, and that is read long before any marking on it.
- **A small round thing seen from close by must be solid** (One More Ladle, 2026-12-25): stones made as shells of small panes looked hollow as soon as
  panes clipped each other. Three slabs of four prisms, each turned an eighth of a turn on the one below, make a rock, lose nothing and cost 12.
- **An ear is a stack of slabs** (Thursdays, 2026-12-25): a fox's ears drawn as tapering rods were clipped away by the head. Four plates, each narrower
  than the one below, read at once. A nose is two solid plates; a small ball for a nose falls to pieces.
- **Check the height of anything that stands on a rim**: at 850 out, nothing above 810 fits inside the cell, and ears and tails go first, silently.
- **A tunnel wants frames** (Eleven Years with a Spoon): square props in one bright colour every few lengths make a tube read as a tunnel and give the
  eye something to fly through. Leave out the tube's inner side for a third of the way, so the core shows.
- **Pleats need plates narrower than their spacing** (Everybody Squeeze In): with plates half as wide again as the pitch a curtain lost 237 of 476
  prisms; at nine tenths of the pitch it lost none.
- **Give each level its own colour** (Fish from the Kitchen Floor, 2026-12-25): the same columns are orange in the air and cyan under the water, and the vaults
  above are violet. One change of colour at one height draws a surface that needs almost no prisms of its own, and every pilot knows which level they are in.
- **Straight rows on a flat grid** give a depth that no ring round the core can: look down an aisle, not across it. Put the first camera in an aisle.
- **Turn a face to a gap between the columns**, not to the core, or there is nowhere to stand back and see it.
- **Repeat a thing with a hole in it, close together** (B Seventeen): forty records on edge, 126 apart, with holes 180 wide, are a ribbed tunnel right round
  the cell for 32 prisms a record. Rings that shrink toward the core (Better With, or Better Without) make the same thing point at something.
- **A striped face is a map of letters** (One of Us Is Awake): a badger drawn as a ball with coloured sectors, then with stripes laid on it, was rubble
  both times. Seven columns by eight rows of plates on a slight curve read at once. A ball is right for a face with no pattern (the dormouse, the toad).
- **A lid between two weathers**: a flat roof at 640 with the sky above it makes a room and a landscape in one cell, joined by one stalk through one hole.
- **Unity is left-handed**: seen from the core, right is `np.cross(UP, d)` for a thing out at `d`. Letters laid the other way come out mirrored.
- **A lit patch is a wall of one colour with a ragged edge** (That One's a Horse, 2026-12-25): paint the wall itself, orange where the fire reaches and
  violet where something is in the way, and leave the rest plain blue. It reads from everywhere and needs no light in the engine.
- **`things.mosaic` and `things.on_wall`** lay a picture from rows of letters on the wall, on the core or in the air, the right way round. `round_` brings
  its middle forward, so that fourteen pairs of faces (Two of Everything) are faces and not posters. Nine letters by eight is enough for any animal.
- **A core with a face goes under the thing that is happening** (Please Use the Bell): the key passes over his head, so one picture has the whole story.
  Put the words he has written on the wall beside the face, not behind it, where the core hides them.
- **Keep the first sight line clear before anything else** (Everything Falls Through): two piles in the middle of the front turned a good pier into a thicket.
  Moving four piles to the corners was the whole repair. A ball in wedges shows them only when its pole is turned to the first camera.
- **A core can stand in something** (Worth Their Salt, 2026-12-25): a turned cup round the lower half of the core, from its waist to the floor, makes a ball
  into a boiled egg and joins it to the room. The same trick would give it a saucer, a nest or a pair of trousers.
- **Arms start at the shoulder on their own side** (Up a Bit, 2026-12-25): an arm that starts on the far side of the core runs straight through it and is
  refused. Start it at `W.unit(X * e * 0.95 + front * 0.42 - UP * 0.22) * 500`, bend it at an elbow well outside, and bring the hand back in front.
- **A skeleton makes the best tunnel** (Do Not Tell the Museum, 2026-12-25): a spine laid as one wavy line round the wall, with a pair of hooped ribs at
  every second bone, is a road that everybody recognises at once. Leave a gap between nose and tail and put the first camera in it.
- **A wall can be a net** (Come In, Come In, 2026-12-25): two sets of leaning cords and a few hoops, 1,700 prisms, make a round room that is open on every
  side. With a bright sky behind it (River) it is the clearest change from the usual brick wall. Give the hoops a colour that nothing inside has.
- **One big eye beats two small ones** (Nobody Did It): five rings, dished forward, under a single brow. Keep it under 150 across, or it swallows the nose.
- **Folded arms** (More Wishes Is Not Allowed): each arm goes shoulder, elbow well outside, hand past the middle, and the lower one 70 below the other.
- **Eyes on a neutral face** vanish in the game when they are neutral too: give the ring a team colour (the genie's are gold).
- **Tell a well-known story from the other side** (She Only Said Hello, All the Better, 2026-12-25): the gorgon is lonely and the wolf is out of its depth. The
  people come first and everybody knows the place already, so the first picture needs no explaining.
- **Arms change an outline more than anything** (Could Somebody Do My Nose, 2026-12-25). Two thick arms from the core up to the roof turn a ball into a
  giant, and give the player two arches to fly through.
- **A picture on the wall is a mosaic, and it reads from anywhere** (Up a Bit, No, Left a Bit, 2026-12-25). Seven to twelve
  letters across at 44 to 52 units each, one team, `on_wall` at 1080. A shadow, a signature or a child's drawing costs forty prisms.
- **A cave does not have to have a face in it** (It Has Never Heard of Down and the seven after it, 2026-12-25). After a long run of cores with eyes, a set
  with none reads as new at once. What carries it is one form, repeated at many sizes and all in motion: curtains, tunnels, petals, twigs, ladders.
  The words still have somebody in them.
- **Something that grows must branch at every size** (Please Do Not Breathe, 2026-12-25). A straight stem with short needles is a bottle brush. Side branches half as long as the stem, each
  with needles of its own, made it a tree of stone. Keep all of it out of the first 30 degrees round the way in.
- **A spiral wound round the line of sight frames the core** (Small, but It Is All Paid For, 2026-12-25). A winding stair about the upright axis was hidden by the core
  and read as scraps on both sides. The same stair wound about the way in is a snail shell at a glance, with the snail in the middle of it.
- **A row of thin things stood on a spiral is a wheel of spokes** (Nobody Let the Cat In, 2026-12-25). A hundred and fifty dominoes, each standing on the wall and pointing in,
  make rings of colour round the core. Change the team every second one, so that the line is counted and not smeared.
- **Rings inside rings are a whole cave by themselves** (One Drop, and Then Another, 2026-12-25). Twenty-odd centres on the wall, each with
  rings going out from it, cut off where the next one has already been and raised where two meet. One team to a centre, every second ring neutral.
- **One wandering outline, used again and again, is a cave with no face in it** (There Was a Bump Once, 2026-12-25). Take a ring round the line of
  sight, let its radius wander with the angle, and draw it at every size in an uneven run of colours, stepped back three to a stair.
  Four or five small round eyes that cut across the bands are what make it an agate and not a target.
- **Any wallpaper can be the wall of a cave, and it frames the core by itself** (It Might Be the Same One and This One Is Round, 2026-12-25). Think of the
  pattern on a flat sheet of squares, so many to a turn, and roll it up round the line of sight with
  `a = 2 * atan(exp(start + side * y))` as the angle from the middle of the back wall. Squares stay square and get smaller towards the back, so it reads as a deep
  round tunnel, and nothing is stretched. `roll()` in `things.py` does it.
  - Tiles with two bends, put on at random, always join into loops: give each loop one team, found by joining up the ends.
  - A shape that fits itself: take a square of small squares, cut bits from the bottom and put them back on the top (that is how the cats
    got ears), and it will cover a wall. Teams by `(i + j) % 3`, so no two neighbours match.
- **One creature of the crowd as the core, and different from it in one way**, is a whole story in one picture.
- **Patterns that make a good cave wall, rolled up with `roll()`** (batch of 2026-12-25). What worked, and what it needs:
  - Herringbone (Slow, Slow, Quick Quick, Sorry): planks along in one team and planks up in another; it turns into a whirlpool by itself. The best of them.
  - Waves like fish scales (It Was Much Bigger Than That): draw every arc and leave out what lies inside a circle further forward. Leave the gaps open.
  - Knitting (Arms Up): two leaning halves to a stitch, no wider than 0.40 of it, or the kit takes half of them out as clipping. Pictures go in as letters in a grid.
  - Stripes with animals that show only where the stripes turn (He Keeps Losing Count): the animal's stripes half as wide as the others, and a thin line of nothing round it.
  - Figures the right way up with the same figure upside down in the gaps (He Was Told It Was Straight On): the widths at any height and at the same height from the top have to come to the same sum.
  - Houndstooth (With Just a Hint of Pocket): eight to a turn, dark in front and light set back. Smaller than that it turns to mud.
  - A line of people on a slope of the sheet, so many to a turn, is a spiral (Is This the Queue for the Other Queue).
- **One short rule, and nobody in it, can carry a cave by itself** (batch of 2026-12-25). Each of these is one loop of code and looks like weeks of work:
  - Brush strokes along a wind that turns round a few stars (He Could Only Do Skies): colour by how near the star is, not by chance.
  - A line that visits every square once (It Has Been Everywhere, the Hilbert curve): a square at each place and a joint between two, never one long plate, or the corners go missing as clipping.
  - Straight threads between two hoops, tied a little way round (Not One of Them Is Bent). Keep the turn under 90 degrees or they run into the core.
  - Rooms in a world with too many neighbours (There Is Always Room at the Edge): turn each room over its own walls. The back of the cave is the middle, so put something there.
  - Linked rings, leaning one way and then the other (It Stopped Everything but the Rain), and boxes from three slanted tiles, a team to each side (Is It Six or Is It Seven).
  - Keep the core plain here, with a few bands on it.
- **A picture on the wall of a cave, drawn for whoever stands at the door** (It Starts at the End of the Nose, 2026-12-25). One spiral line winds out from the core, and it
  is thick where there is light and thin where there is not, so the core is the nose and the whole cave is a face. Work out where each place on the wall looks from the
  way in (`her(x, y)` in `endofthenose.py` says how bright and what colour), and any picture can go there. Make it big: the core hides the middle third.
- **`seen(x, y)` in `things.py` puts any picture on the wall of a cave** (batch 79, 2026-12-25): say where a thing is in the picture from the way in and it gives the place on
  the wall, how large it is there, and which way right and up go. Lay plates along `W.unit(right * a + up * b)` and never along a made up right angle, or circles come out as
  bent crosses towards the corners. Sort the picture by a small function of x and y that answers "what is here" (`tiger`, `owl`, `animal`), and one loop over a grid does the rest.
- **The best pictures use the core as a part of the face**: the owl's beak, the tiger's nose, the eye that belongs to a duck and a rabbit. Two bright eyes just above the core
  and a dark shape between them read at once, at any size, whatever they are made of.
- **Tricks for the eye work, because the player moves**: tiles that lean one way in one ring and the other way in the next (It Goes Round If You Come In), squares squeezed as
  if on a ball (It Is Perfectly Flat, Go and Feel It), crooked bricks in rings (They Are Only Circles). Two colours to a trick, the brightest contrast there is.
- **`picture(w, what, step)` in `things.py`** (batch 80, 2026-12-25) fills the wall with small squares from one function that says what is at x, y, and `near_line` gives how far a
  place is from a drawn line. With the two of them a new picture cave is about forty lines. Step 0.05 to 0.06 for letters and faces, 0.08 for anything else.
- **Then break the picture**: something real has to come out of it towards the player, or it is only wallpaper. The elephant's trunk with a teacup in it, the front of the train,
  three darts, the drops that run down the glass.
- **Flat things that everybody knows from the front make the best pictures**: a dartboard, a playing card, a carpet, one word out of a comic with the core for its O.
  Give the word one colour that nothing behind it has.
- **The game's camera shows about 1.25 to each side of the core and 0.7 up and down** from the way in, much less than the offline pictures do. Fit the picture into that with
  `zoom`, look at it with a field of view of 71, and leave the outside of the wall for things to find.
- **Keep thick things out of the first look** (One of These Is the Fridge, 2026-12-25): sixteen cables wind round the core, and every one of them is bent out of a cone round the way
  in, so that the face is clear and the tangle frames it. Without that the first thing you see is the side of a cable.
- **Crossing lines can be woven** (2026-12-25): the kit takes away a prism that cuts through an earlier one, so lines that cross get holes. Draw a
  curve so that it goes a little nearer while it runs out and a little further off while it runs back in, and it goes over and under itself like cane. One ring
  of loops is `middle + reach * cos(petals / turns * angle)`. Three of these at three depths fill a wall for 6,000 prisms.
- **Rings of glass** (One of Them Flashed Its Lights Once, 2026-12-25): plates in rings, every ring tilted a little more than the last, look like cut glass and are dark enough to
  see past. Three of these, one round the core and one to each side, fill the first look with 3,600 prisms.
- **Speed** (It Is All Right as Long as It Is Busy, 2026-12-25): cut every course of the wall into dashes of uneven length, half of them wall colour, each one thin at its tail and thick at its
  head, all the same way round. Nothing moves and the whole room rushes.
- **Two sets of rings that cross** (They Are Both Humming, 2026-12-25): one wave has to be at least eight plates long. At four plates to a wave the bright and quiet places turn into scattered
  dots; at eight they stand up as clear bands.
- **One line of small plates that changes along its way** (He Has Been at It Since March, 2026-12-25): dominoes standing in plain wall colour below, fallen and bright above. The story is where the
  one turns into the other, so the eye goes there by itself.
- **An X-ray** (2026-12-25): all the bones in plain wall colour, one pair of ribs to a joint, and only what was swallowed in colour. Rings of ribs round the way in make
  a tunnel of their own.
- **Writing on a wall** (It Is Not Kevin): five letters of five spots each need spots of 0.04 at zoom 0.72 to stay inside the first look; a line struck through a word helps it read as a word.
- **A core in two halves** (There Are Ten Differences): `floor` may colour the left and the right apart, with a pale seam between them. It is two people at once.
- **Fields of pins** (Nobody Touch It): 1,700 thin plates with a coloured head on each, their height from one smooth wave. The heads draw the wave; the stalks give the depth.
- **Something small in every gap** (They Only Get You on the Lines): leave the joints of a paved wall wide and dark, and put a pair of eyes in them. People find the first one, and then all of them.
- **Go back to real caves** (batch 88, 2026-12-26): opal, a church cut down into rock, a cliff town, stromatolites, marble worn by a lake, a jungle under a fallen roof, a drowned passage. Real places
  that people travel to see fill the whole room with form, and need no face on the core. After sixty rooms with a joke in the middle these look the freshest of all.
- **Colour that changes as you fly** (It Is Only the Way You Are Standing): thin blades standing out from the wall in rows, each made of two leaves back to back in two colours. From the left the patch is
  one colour, from the right the other. Give every patch its own direction and leave a rough seam between them.
- **"Up" need not be up** (They Started with the Roof): turn the building so that its roof faces the way in, and the first look is the famous picture from the air.
- **One field for the colour of everything** (It Only Ever Leaned on It): `grain(p)` gives the band at any place in space, and pillars, roof and floor all ask it, so that the stripes run through from one to
  the next as they do in real stone.
- **Stacks of rings** (They Did the Air): a cushion of 4 to 9 rings, narrow in the foot, is 80 prisms, and a hundred of them on the wall never look alike if the height and the banding vary.
- **Cast and dress every cell for itself, in the file, before the first look.** 235 caves had been started from one another and shared four creatures and one set of parts; it took a pass over all of
  them to put right. `cell.py casts <key>` tells you.
- **The same small thing a thousand times** (a round tank of glass eyes, 2026-12-26, taken out again as a double of Ten Thousand Eyes and Nothing Yet): eleven hundred glass eyes in rows on the wall of a round tank, six plates to an eye. A test on the place (`lit`) turns
  one ring of them another colour, and that ring is the whole story.
- **Rows that lean one way and then the other** (Nobody Wrote It Down): nothing on the wall but thin slanting bars in bands, the slant turning over from band to band, with whole blocks in one colour. It is
  the cheapest wall there is and one of the best.
- **A long hall needs a line of sight** (It Was Made to Look Like Wood): run the hall along the way in, so that all the ribs are seen one inside another from the door.
- **Show an animal from the side.** Elephants close to the way in and walking away are only backs. Start the line at about one radian round from the door.
- **A bare rock wall is dull in one blue.** Give it a seam or two: a colour where a slow wave of the height passes a mark.
- **Compare a batch with itself, and again before it lands** (2026-12-26): eight of 157 caves were doubles. Three pairs were drawn twice within the batch, and five were places that another thread had landed since. Run `cell.py near` over every file of the branch just before the merge.
- **Bands that wobble together** (an agate, 2026-12-26): put a few eyes on the wall, give each a wobbly edge, draw the same edge again and again further out, and leave out every plate
  that is nearer to another eye. The bands then meet by themselves, like a map with hills on it.
- **Stirred paint** (He Drove Straight Through It, 2026-12-26): start from plain level layers, turn every place on the wall round a few centres before asking which layer it is in, and turn it more the nearer
  it is to the centre. Lay each plate along its layer. `stir` and `layer` in `straightthrough.py` are ten lines.
- **Frames one inside another** (He Knows When It Is Four O'Clock, 2026-12-26): a square wooden frame every 150 units down the line of sight, in two colours by turns, makes a tunnel out of twenty rods.
- **A yard of colour pits** (Hold This Under Your Nose, 2026-12-26): seventy round pits side by side, each with one colour low down in it and a pale rim, fill a whole wall with colour and still look tidy.
- **Look up at it from below** (She Has Never Been Wrong Yet, 2026-12-26): one very large thing coming in through a hole in the roof, in a colour that nothing else has, is read before anything else in the cell.
- **Rope that reads as rope** (It Has a Rude Name, 2026-12-26): three strands round one line, each a row of flat plates that lean with the twist, one team to a strand. A pitch of about eight times the radius looks right, and one rope five times round the cave makes the whole picture.
- **A cave made of a pile of one thing** (He Was Only Sweeping Up, 2026-12-26): five hundred rolled scrolls with their round ends showing, in bundles of one colour, are the whole wall. Set every third one back a little, so that the pile has shadows.
- **A living wall** (They Have Come for the Rest, 2026-12-26): each folded moth is two narrow plates that lean together and a small head, in level rows, and the few that are awake make bands of colour that run away behind the core.
- **When the joke sits on top of the core** (It Will Hatch When It Is Ready): the top of the picture cuts it off. Make the core itself the animal, and put what it sits on round the bottom.
- **A half moon hung from the wall** (They Are Only Cross for a Day): a half circle of bricks with three bands of colour, as tall as a third of the wall, reads as honeycomb from the way in. At two thirds of that size it was only a patch.
- **Cubes** (He Does Them Square): five plates make a neat cube, and stacks of three colours stay clear at any size.
- **Search a subject by its story** before drawing it: five caves in one batch turned out to be doubles because only the proper name was searched ("ice house", and not "straw" and "August"; "glow worm", and not "glow-worm").
- **A thing the core is the head of** (It Is Your Turn to Be the Door): two big front teeth and three wrinkles make the core a mole rat with no body at all.
- **Two floors and a forest of short pillars** (Somebody Has to Stoke It, 2026-12-26): cut the cell with a floor below the core and one above it, and the slot between them feels low, however big it is.
- **The core as a sleeping animal** (She Slept Through the Whole Thing): two round ears, a muzzle that stands out, two closed eyes and a band of coat round the edge. Nothing else is needed.
- **Nothing big right beside the way in** (Everybody Move Up One): seven chicks spread evenly put two of them in your face. Leave a third of the ring open at the front.
- **A skeleton lying round the room** (Its Eye Was Still Round, 2026-12-26): make the core the eye, with a ring of small plates like a daisy, bring the beak out to one side, and lay the backbone round the back. It reads from the way in and gives a road to fly.
- **A hundred small rooms, each with one thing in it** (Twenty Thousand of Us, So Keep It Down, 2026-12-26): the same arch eight floors high in three team colours, and seven kinds of business inside, taken in turn. It is the busiest wall of all the caves and it still reads, because the arch never changes.
- **A room with a lid and no walls** (Somebody Has Walked Across the Ceiling, 2026-12-26): a low roof over a low floor, with the sky all the way round between them, feels like a wide cave and not a ball. The roof has to carry the story, because it is what you look at.
- **Rings one under another** (There Is a Man in a Hole Outside the Bank): each thing under a street is a ring round the core at its own height, cut open on the side towards you. Tubes cut open like this show who is inside.
- **A tube seen from its end** (The Soup Is On and We Are Not Here): ribs in two colours every two hundred units, and round doors one behind the other at the far end, give more depth than any wall.
- **Look at the wall from the middle of a ring** (She Has Only Fallen Off Twice, 2026-12-26): a drum of upright planks with a rail and a crowd round its top reads at once, because the rail, the painted line and the floor are three rings that all point at the core.
- **Figures on a wall need a calm wall and a joined-up body** (They Were Only Putting In a Bench): on rough stones the people came apart. Level courses behind them, and a robe built of rows that touch, made each one read from across the cave.
- **`cell.py near` says READ for a reason**: a stone wearing a pothole was drawn before anyone read The Stone Did All the Work, which came second in its answer at 0.20 and is the same story in other words.
- **Let something of the core reach right across** (What Is That and Can You Turn It Off): eight legs that bend from the core to the wall make the whole cave one animal, and give a flyer gates to go through.
- **One line that branches fills a wall better than many things** (It Came Out in the Vicar's Tea, 2026-12-26): green water that splits again and again, with a ring at every fork, takes the eye round the whole cave. The first try was half as wide and looked like string.
- **A thing strung across a cave wants to go all the way round** (Mr Pritchard Is Still on the Top Net): eleven square nets at every angle were a tangle. Three round ones, one under another, made floors to fly between.
- **Grow a wall by one rule** (It Was Gold When I Found It): one shape in two sizes, kept a set distance apart, covers a wall without a muddle, and the plain wall still shows between.
- **Give the core a wheel to sit in** (Doris Is Not Lost, 2026-12-26): a big flat ring with eight spokes round the core, square to the way in, makes the first look a target and the first flight a choice of gates.
- **A gallery round the core** (The Curve Was Too Tight, 2026-12-26): an arched tunnel that runs right round the middle, with its arches in two colours, a platform and a track. From the way in you see it cut open on both sides, and the flight round it is the best part.
- **Boxes that meet in threes** (There Is Something in One of Them, 2026-12-26): spread points over a ball, take the edges between them (`SphericalVoronoi`) and stand one thin blade on every edge. Two thousand blades fill the whole wall with real boxes, coloured in big patches. `cracks` and `blades` in `inoneofthem.py` are thirty lines. One of the best walls so far.
- **One wall, two halves** (They Have Never Been Introduced, 2026-12-26): the same trumpet seventy times over, gold on one side of a wavy line and red on the other, with the line drawn in green and carried on across the core. The clearest first look of the week.
- **Sheets one behind another** (He Only Knows the Middles of Words, 2026-12-26): sixteen flat pages square to the way in, each with a round hole, make a tunnel that is clear from the first picture. Cut every line of print where the hole crosses it. Cost: about 6,400 of 9,700 prisms.
- **A broad river falling round the core** (Ninety Yellow Ducks, 2026-12-26): six strands side by side on one slow spiral, three turns, crossing the way in above and below eye height. It shows the size of the cell at once, and gives small things something to ride on.
- **Change one half of a face** (If the Cat Goes Green, 2026-12-26): the same head in two colours with a wavy line down the middle tells the story without a word, and it balances two teams at the same time.
- **Pipes made of hoops** (an underground river, 2026-12-26): rings 62 apart and 27 long can be seen through and flown through. Keep the middle of the way in clear by pushing every pipe up or down as it passes in front.
- **A car is seen from above** (All Eight Were Very Clean): from below or end on it is a heap of plates. Put it under eye level with its roof turned to the way in, dark glass, and one stripe.
- **An animal in neutral blue is not there**: a giant deer could not be seen until its body was one team's colour.
- **Hanging crystals want one colour and few arms** (Take Your Boots Off, Please): seven arms each in three colours were a muddle. Five long ones, all in one colour, read as antlers.
- **A wheel round the core, facing the pilot, is a frame** (He Has Walked as Far as Spain, 2026-12-26): two rims at 760 and 812 on either side of the core, and the face inside. Keep the boards of the wheel neutral, or the ears are lost against them.
- **Folds, not layers** (It Is Coming, but Not Today, 2026-12-26): nine rolls of three plates each, on a line that goes up and down three and five times round the world, one colour to a roll and neutral gaps between. 1,700 prisms, and the whole cave moves. The best rock wall so far.
- **Pipes in ranks** (The Mice Are in the Low Notes, 2026-12-26): 60 round pipes on two circles, their height and width both following cos(4a), so that they go big, small, big. 45 prisms a pipe. The heights make the picture, so keep a run of pipes in one colour.
- **Stripes that all meet at one point, off to the side** (She Was Flat Ten Minutes Ago, 2026-12-26): 24 long stripes, every other one neutral, from a point high on the left to a mouth low on the right. The whole cell turns round that line, and it is the boldest wall of any cave. Put the meeting point where the way in can see it, never behind the core.
- **A roof of poles** (The Lamb Comes In When It Is Minus Thirty, 2026-12-26): 44 thin poles from the wall to a wheel over the core, every fourth one a second colour, with plain felt behind and a crossed lattice below. It fills the top half of the first picture for 480 prisms.
- **A net over the finds** (Do Not Sneeze on Square Nine, 2026-12-26): three rings of string and 22 cross pieces laid over jars that lie anyhow. The even lines make the untidy things under them look meant.
- **A hall of pillars** (Everybody's Bath for a Week, 2026-12-26): a grid of 262 with every place left out that is under 640 or over 1000 from the middle, or in the way in. Banded in two teams, one gold ring at the top and bottom, an arch to each neighbour, and one cyan tide mark at the same height on every pillar and on the wall.
- **Rings of sound** (You Get Used to Stopping in the Middle of a, 2026-12-26): eight rings round the line of sight, each wider than the last, on an open sky. They need 330 prisms, they lead the eye to the core, and the whole cell is one shape.
- **A trumpet for a core** (the same cave): level rings round the line of sight in four colours, tilted a little inwards, with two thick lips further out.
- **Rows of things with round ends that face the pilot** (The Angels Have Had Some of This): three rows of barrels, 60 in all, with the end of each one drawn as a ring and three bars. The ends run away on both sides like a street.
- **A crowd hanging from three wavy branches** (They Are Having an Argument About a Branch): 70 bats at 75 prisms each, one in eleven with both wings out. A dark sky behind and no wall.
- **A row that climbs** (Eight Hundred Horses and One Bucket, 2026-12-26): one ramp of 2.6 turns with an arch and a horse every few steps. The arches must be one bright colour. In the colour of the wall they were lost.
- **A thing seen in a spoon** (You Can Sit on It but Do Not Drink It, 2026-12-26): level rings round the line of sight for a core, a red roof and a pool bent round its edge, and one small gold person in the middle with their arms up. The pilot sees themselves.
- **A collar under a face** (This Is Doing You Good, 2026-12-26): five flat rings of mud, wider and wider, just under the chin. The core stops being a ball and becomes a head that is in something.
- **Stripes that lean** (It Has Been Holding That In, 2026-12-26): a shaft of level courses that rise and fall twice on the way round, every fourth one in a colour. From the way in they run to one point behind the core. No parts of its own, and the best first picture of the batch.
- **A ghost needs a colour** (There Used to Be a Door There): in neutral blue he was not there at all. Three folds in four in one colour, with rings of another for eyes.
- **Honeycomb in curved sheets** (There Are Bees in the General): six-sided cells 47 across, in eight tongue-shaped sheets round the core, neutral at the top and one team below, a gold plate in one cell in four. It costs 6,600 prisms, and the rest of the cell has to be small. A bronze face needs green in half of its plates or it is only a blue ball.
- **A picture woven into a wall** (Is There Room for One More Behind Here, 2026-12-26): bitmaps of 12 by 10, each dot two stitches by two, on a wall of 104 by 24 plates. One plate to a dot was too small to read. Three pictures, one to a side and one behind.
- **Prints in mud** (It Was the Best Puddle): a floor of plates with holes left where a big foot went, a ring of plates for its edge, rings of water in it, and little feet running to it from all sides.
- **Hills inside out** (They Hit It and It Rang, 2026-12-26): 27 stacks of four rings standing in from the wall, each stack in one colour, on a wall of small neutral plates. The best first picture of its batch, for 1,300 prisms.
- **Shelves of eggs** (One of Them Is Tapping, 2026-12-26): cups in level rows on the inside of a ball, 150 apart, with a thin ledge between two rows. From the way in the ledges run to one point like the petals of a flower. The best first picture of its batch, and the fullest cell of the day at 10,900 prisms.
- **A pipe that you look along** (There Is a Ferret in the Palace, 2026-12-26): rings of plates round the line of sight and not round the up line, every fifth ring closer in and in two colours turn about. It is 1,060 prisms and it is the deepest first picture we have made. Cables that sag from hook to hook along both sides lead the eye in.
- **A hole in the shape of somebody** (They Get Down When Everybody Has Gone, 2026-12-26): a wall of 3,300 small plates with drawings of 16 by 10 on it, and for two of the animals the plates are left out and not coloured. The dark comes through in the shape of a bull. Some of the others stand 34 in front of the rock.
- **Foam spikes, laid like a basket** (He Can Hear His Own Elbows, 2026-12-26): each spike is two long plates that meet in an edge, three to a square, and every other square is turned by a right angle. 1,900 plates cover the wall, the roof and the dark under the floor. Seen along the wall they make a deep pattern of lines that no flat wall has.
- **Beams from wall to wall** (You Have Got Ten Minutes and a Suit Full of Ice, 2026-12-26): thirteen straight crystals with six flat sides and pointed ends, 60 to 96 wide, each from one wall to another and past the core at 560 or more. They cut the room into deep spaces with only 490 prisms.
- **Hang one thing up two hundred times** (Never Open One in Here, 2026-12-26): folded umbrellas on five rails of rock, each a hook and three thin leaves, in all sizes and with half of them neutral. Hanging things in rows on several levels fill the top of a cave without closing it, and a few open ones in the air show what they are.
- **Rings of stones that lean in** (Only for Eleven Minutes, drawn again on 2026-12-26): fifteen rings of flat stones, each a little smaller than the one below, with every stone sticking out by a different amount. Lying flat, they show their ends as a deep pattern of lines, and the roof closes by itself. 390 prisms.
- **Bottles by the hundred** (It Needs Something and It Is Not Lemon): nine shelves that step back as they rise, like seats in a theatre, with 330 bottles of four plates each. Four shapes and one stopper are enough, when the colours come in bands and not one by one.
- **A whole town upside down** (There Is a Duck on the Church): houses, a church and trees hang from a street at 430, with their roofs at the height of the core. The core hangs the same way, so nobody in the picture is the right way up but the visitors. Hung at 520 the houses were above the picture from the way in, and only the empty wall showed.
- **Dials** (They Had One Bar of Chocolate): a ring, a flat face and one long needle in another colour. A hundred of them on a golden spiral over the inside of a ball, with switches and small wheels between, look like a machine at any distance. 2,600 prisms.
- **Point at the player** (He Only Scratched His Nose): one arm with a finger that comes out towards the way in, and everybody else looking the same way. The first picture is a joke about you.
- **Books** (The Last Page Is About Him): one plate to a book, with its width, its height and its colour from two hashed numbers, some leaning and some lying flat, and two gold bands on the wider ones. 330 books are 1,500 prisms, and it is the richest wall for the price.
- **A rope round the core**: give the core a plain neutral coat. Gold on a gold coat was a muddle, and one bright rope over plain blue is a knot at once.
- **A map round the walls** (He Has Left That Bit Blank): a grid of flat plates, and one small function that says how far inside a coast each plate is. Raised plates for land in two colours, thin plates for sea, three stacked bars for a mountain. The first try had the land a third smaller and read as patches; land wants about half of the wall.
- **Flat walls that lean** (She Is the Only One Having a Good Holiday): a tent is two sloping sheets in broad stripes, and they must pass at least 130 units outside the core. The first try had them 20 outside it, and the cow had no room to be in.
- **Letters** (W Hav Run Out of That On): a five by seven alphabet, drawn as bars: first every upright of three or more squares, then what is left as level strokes. A letter costs five to eight prisms and not fifteen, so 120 of them cover the walls for 900.
- **Wood grain** (It Has Got to Go Over the Ears): bands that follow the height and bend round the two eyes, in two colours. A plain ball becomes a turned block of wood, and the eyes become knots.
- **A core that is a thing, not a face** (four of them in this batch): a beach ball in stripes, a brass case with a small door, a sea snail shell, a swan with its neck out to one side. We had drawn faces for weeks, and these look fresh next to them.
- **Fat pipes** (The King Is Coming Round by the Left): eight long sides and a collar every 150, bent with round corners, in three colours. Six vertical ones with the core between them make a hall of pillars that nobody has to explain.
- **Big bricks** (The Fourth Panel from the Left): lay the core in courses by hand, panes 40 thick and as long as a hand, each pushed out a little more or less than the next. It is 200 prisms in place of 1,400, and it is plainly a wall.
- **Come in through something** (They Keep It Right with Pennies): the clock face at the front has no glass in it, so its two gold rings and its numbers stand all round the picture from the way in, and the core sits in the middle of them. Two more faces, one on each side, show what it is. The first draft had the faces at the corners, where you only saw their edges.
- **A crowd with nobody in it** (The Clothes Go Up and the Men Go Down): thirty empty suits of clothes on hooks, all turned to look at the way in. At one size and facing the middle they were scraps; at 1.25 to 1.75 the size, hung lower towards the wall and turned to the front, you can count the buttons.
- **True stories are fresh ground** (The Sheep Was Not Asked, He Lives in the Left Leg): of thirteen jokes about places, twelve were already in the game; of twelve true stories, ten were free. Take a real day and tell what the people in it were worried about.
- **Hang the core from something** (Nobody Knows Where the Switch Is, He Only Went for a Cup of Tea): nine brass rings on top make a ball a light bulb, and a thin neck and a funnel make it a drop. The outline tells you what it is before the coat does. Leave the way over the core empty for it.
- **A flat dial on the front of a ball** (It Knew When the Games Were On): one ring 352 out with 56 teeth on it, a ring of marks, four little toothed wheels and two pointers, all flat at 500 to 570 in front of the core. It makes the core a machine, and nothing behind it needs explaining.
- **Something sitting on the core** (There Really Was a Moth): a moth with wings 330 across in rows of scales, gold with two violet bands, 560 out on the front of a plain ball. Fly round it and you see that it is sitting on something.
- **Half full** (It Is on the Top Shelf, Behind the Vinegar): gold below a wavy blue line and thin pale stripes above it make a ball a flask with something in it. A neck, a stopper and thirty bubbles finish it.
- **A crowd of one small animal** (They Thought That He Had the Carrots): a rabbit in twelve prisms, a hundred and fifty times, in four colours, every one turned a little differently and one ear in three bent. Put them on every ledge that the room already has.
- **A thing that is half finished** (Nobody Had Ever Seen the Back of It): draw the top of the core solid and the rest as thin lines, with one bright bar between them. It says that something is still arriving, and it needs no words.
- **The way in down a tube** (Mind Your Head, My Lord Bishop): rings of plates round the line of sight, a hoop of colour at every second join, and the core hanging in the middle like the end of a corridor. It has more depth than any round room, for very few prisms.
- **An everyday thing, enormous and dead level** (Nobody Spilt Any Coffee): a cup turned on a lathe, that is rings of plates whose radius follows a curve, reads from anywhere, and a saucer under it gives the room its middle.
- **Be inside a real ball** (They Had to Lick the Walls): when the thing in the story is round, let the wall of the cell be the thing itself, plate by plate, with round windows on the sky and one side of it different from the other. No floor plan, no corners, and it reads at once.
- **A lit room inside the core** (He Thinks That It Is the Twentieth of August): leave a door out of the coat, line the hole with a second, smaller coat, and put somebody in it. The core stops being a ball and becomes the only warm place in the cell.
- **A face needs its hat, its cloth or its hair at both sides** (They Put a Number on His Ear): a gold ball with eyes is a moon. Striped flaps that stand out past the ball, flat to the way in, make it a king.
- **A heart, a leaf, a star for a core** (The Cat Went First): take the outline as points, fill it with a grid, and give each plate a height from how far it is from the edge. It is a cushion, front and back, and it is still at least 492 from the middle, so the core hides inside it.
- **A spiral shell** (Helix Desertorum, Egypt, Dead): colour the coat by an angle that grows with the root of the distance from the middle, leave a thin seam out, and lay one bright rod along it. With a foot under it and two eyes on stalks beside it, it is a snail from anywhere.
- **Flames, leaves or ribbons round the core** (The Beavers Carry Their Babies in Their Arms): rows of flat rods that start on the ball, sway as they climb and lift off it at the tip. The core shows between them, and the outline is no longer a ball.
- **Something coming through a wall** (It Was Only a Train on a Sheet): a flat sheet across the whole cell a little behind the middle, a torn hole in it with its edges bent towards you in another colour, and the core half way out. Lines on the floor that come straight at the way in do the rest.
- **A horse from the front** (He Was Looking at Your Eyebrows): a ball alone never reads as a long face. Put a second ball, less than half as wide, low on the front of the core for the muzzle, carry the stripe down over both, and set the eyes right out at the sides.
- **A hat with a wide brim** (You May Come Out When You Have Chosen Somebody): courses of thin plates out to 720 units, dipping a little at the edge, with a rim in another colour. The whole core changes its outline, and thin plates keep one team from outweighing the others.
- **A crowd of balloons** (He Had Only Wanted to Go Up about Thirty Feet): walk down a spiral of points, give each a ball, and take it only if it clears all the ones before it. Three distances let the later ones sit behind the first. The strings run round the core and meet under it, and that is what makes it a bunch.
- **Lines across a ball** (She Could Do Three Stars a Minute): cut the core into fifty-four slices, leave out the slices where a line goes, and stand the lines a little proud in the darkest colour. Thick and thin, at uneven distances, or it is a beach ball.
- **A creature that is carrying something** (He Had to Be a Soldier or He Could Not Get on the Boat): bring both arms round the front as big plain rings and put a flat box across them, low and close to the way in. A face alone looks at you; a face with its arms full is doing something.
- **A face everybody knows** (There Is Nothing in There but Shoes): a tall oval, hair in long waves down both sides, lids, no eyebrows, a very small mouth, and the landscape on the core behind it. Put the frame round it a little behind the ball, and people say the name at once.
- **Ironwork** (It Is the Only Place Where You Cannot See It): one helper, two long bars and the crosses between them, bent along any two curves. Legs in the strong colour, everything behind them in plain blue, and leave the wall out altogether: the sky through the holes is what makes it iron.
- **A creature that is all shell** (There Was Always Another Lettuce): seventeen middles on the ball, each plate takes the nearest, and a violet line where two are nearly as close. Do not put rings inside the plates as well: with three colours on one shell it is noise. Turn the animal side on, or its head hides everything.
- **Something stuck in a face** (The Moon Has Asked for Five Minutes): run it out from the ball at a slant, a third as wide as the face and as long as the face is high, with a torn collar round its foot. Leave the other eye very round. The rest of the room can be plain.
- **A bell, a vase or a pot round the core** (They Sent the Bell to Siberia): write how far out the side is at nine heights, lay level courses to it, and lean every plate with the slope. Wide at the bottom, it is much bigger than the core and still clear of the way in. Keep the plates thin, or one colour outweighs the rest.
- **A tabby that reads as a cat** (They Would Have Come, but for the Cat): stripes only on the forehead and the cheeks, wide enough for three plates, and the middle of the face left in one colour. Stripes all over are noise.
- **Real chain** (It Lurched at an Officer): each link an oval of ten small plates, and every second link turned a quarter. About 116 units from link to link. Three of them round a thing say prisoner before anybody reads a word. Leave them out where the padlock is.
- **A drum round the core** (Then They Hired a Band): a plain barrel in one colour, two hoops in another, and one rope in a zigzag in the third. Three things, three colours, and it can be read from the far wall. The best new shapes are this simple.
- **A fiddle round the core** (You Do Not Hear It, You Feel It in the Chair): a table of how far out the side is at thirteen heights gives the outline, the waist stays outside the core, and the front is one flat face in one colour with nothing on it but the holes, the bridge, the strings and the bow. Squash the body till the neck is in the picture.
- **A cloud** (It Always Rains Fish in June): fifteen balls round the core, each keeping only the plates that are outside of all the others. Eyes and full cheeks go on the front one. Leave the balls at the back in plain blue.
- **An old car from the front** (It Was Not There on Saturday): a tall radiator with an arch on top, two lamps bigger than they should be on each side of it, a bumper, and mudguards. The lamps do the work of eyes, so leave everything else plain. A box round the core needs its floor let down in the middle, or it lies too near.
- **A cup round the core** (The Dog Found It): how far out the side is at twelve heights, wide at the rim, narrow at the stem, and wide again at the foot. Two handles outside of the ball say cup from any side.
- **A very famous face** (They Came to Look at the Four Hooks): what is left out matters as much. No eyebrows, heavy lids above and below the eye, a high forehead, hair parted in the middle in long ropes that stand clear of the ball, and a mouth that turns up only at the ends.
- **A stone column in frills** (They Did Not Tell Anybody for Fourteen Years): fourteen rows of short hanging plates, each row as wide as the column is at that height, every second plate turned the other way, with the bottom edge going up and down. One colour to a row. It holds the core inside it from the floor to the roof, and nobody has to be a face.
- **Twice** (Please Do Not Tell the Ones Who Are Still Outside): a small class in the way of `plate` that puts every plate down a second time, upside down, under one level. Everything above still water is then under it as well, people too, for no work at all. A few broken rings lie exactly on the level. Put it a little below the way in, or it is only a line.
- **Upside down** (The General Had Left His Car There): a sleeper that hangs from a beam. Its face is the low part of the core and its ears stick out below it, and nothing else in the room is turned over, so it is read at once.
- **Pictures on a rough roof** (Papa, Look, Oxen): one function that says which team, if any, a point of a flat square is, then small plates laid along the wall wherever it answers. Fifteen big bison cost under two thousand prisms and stay sharp from the way in. Give half of them a turn and a run.
- **A thing far bigger than the core** (It Is Still Good, You Just Can Not See It): a stone wheel twice as wide as the ball, with the core showing in the hole. Its faces are rings of plates on a flat cone that just clears the ball, so nothing is lost. Paint only the side you see and leave the back and the rim plain, or one team outweighs the others.
- **Something half full** (The Country Has Sprung a Leak): leave the skin of the core off above a wavy line and put thick ribs and bands round the whole ball. The ribs say glass and the filled half says water, and you can see right through the top of it.
- **A tilted disc round the core** (To Whoever Finds This, Hello from Everybody): rings of plates with the core as the label in the middle, leaned towards you so that you see its whole top. Small people standing on it all lean with it. The dark round it may stay almost empty, with one clear thing at a time.
- **Writing nobody can read** (The Pictures Are Good, Though): five small signs made of one to six thin plates, laid in rows on tall pages with uneven gaps. It reads as handwriting from far away and holds up close. A whole wall of it costs about four thousand prisms, so keep the rest of the cell light.
- **Turn an animal side on** (Every Half an Hour He Hits It on the Head): a head that comes towards the way in is only a wall of plates, and hides everything. A small class turns every plate a quarter round, so that the animal is drawn looking out of the picture and stands looking to the left. Its back stays free for whatever it carries.
- **A flower for a core** (You May Look but There Is Nothing to Smell): seven rings of petals, each petal a patch of plates that lifts at its root and lies down on the ring behind it, with a pale edge. The middle is a spiral of little gold studs. Every ring has another number of petals, so nothing lines up.
- **An aeroplane** (I Must Have Gone the Wrong Way, He Said): bank it, so that you see it from above. Flying level across the view, its near wing comes straight at you and hides the rest. Give it a colour that the ground under it has not got.
- **A page on a wall** (You Can Still Read the Walls If You Have Time): one big headline row, three columns of thin lines with every fourth line short, and one square picture that takes the place of the top of a column. It reads as a newspaper from the way in, with no letters at all.
- **Real letters and numbers** (It Was Lighter Than the Others; Somebody Rang and We Were Out): `write_()` turns a five by seven dot letter into level strokes, one plate for each run of dots. +x is on the LEFT of the picture, so the text must run along n x up, not up x n, or it is back to front. One dot is 15 units or more on the core. Leave a clear dot between letters. Under them goes one dark plain coat of another colour.
- **A whole country from the air** (They Bought All the Curtain Material in Three Towns): lay the fields on the inside of the bottom of the cell, like a bowl, and stand small woods, villages and a fence on it. It bends up round you as the ground does from a balloon. Cheap too: under two thousand prisms for the whole cell.
- **A bath duck** (Twenty Eight Thousand of Them Went Overboard): make the core the HEAD. Eyes high and wide apart, a broad beak straight at the way in, and the body a wider bowl below it. With the core for the body and a second ball on top it was a snowman, and the beak was out of sight. The same goes for any animal with a large round face.
- **A stuffed animal** (Nobody Had Told Them about the Wrinkles): two round cheeks side by side low on the front of the core, tusks out of the gap between, and very small eyes high up with worried brows. The joke is the smoothness, so nothing else goes on the skin.
- **Old stones** (He Had Only Gone In for Some Chairs): leave them plain neutral blue and give the ROOM a colour, a violet theatre with one cyan band. Cyan stones in a blue room looked like pipes. Two or three tall ones either side of the way in do more than a whole ring further off.
- **A name of more than 60 letters** cannot be flown from a link, and the flight says that it never started. Count them.
- **Everything looking at the core** (Very Good Cameras and Nobody Has Been Back for Them): a ring of things that all point at the middle leads the eye there from anywhere in the cell. Make them half as big again as seems right, since small things on the ground fall below the picture.
- **Somebody made of glass** (Please Do Not Bump into the King): only the edges of the panes, thin lines laid like bricks, so that you see right through to the nucleus. The eyes, nose and beard are solid and hang in the air in front. One jagged line of a third team is the crack.
- **A snail with the core for its shell** (If You Poke One Here the Other One Jumps in America): one band that winds in and gets thinner, on a plain dark coat, and a head on a real neck well clear of the frame in front of it. The head needs to be a quarter as wide as the shell or nobody finds it.
- **Letters over things** (the same): gold, on sticks above the clutter, thirteen units to a dot. Among the bowls in violet they were lost.
- **A thing in flight** (He Threw Fresh Cherries at Them): the core is one of the things that is being thrown, the same small things hang in arcs all round it, and the people who are throwing and the people who are ducking are at the two ends. The story is told with nobody saying anything.
- **A row of houses on a cliff** (the same): one `block()` with its own width, height and roof, a dozen times round the wall, and three of them far taller than the rest. All of one height it is a street.
- **Half of one place and half of another** (The Wallpaper Was a Door): change the wall, the floor and the ceiling at the same line behind the core, and stand the thing that joins them edge on in front of it, so that both its sides belong to somebody.
- **A pattern on a wall with the core as the biggest piece of it** (the same): the flowers on the paper are small copies of the flower in the middle, in the same two teams.
- **A pointed ear** (It Was Mostly Togo): as wide at the bottom as it is tall, in two teams, dark round the edge and orange inside, and well forward on the head. A thin one is a horn. One ear up and one ear turned says that he is listening.
- **A nose that sticks out** (the same): give it a team of its own. In the colour of the face it goes away.
- **A line that joins everybody** (Everybody Was on the Line, and So Was the Cow): one wire that goes round the whole cell from house to house, with one gap in it, and the core standing next to the gap. A person who follows the wire gets the joke.
- **No ground at all** (They Had Been Bolted In from the Outside): the core hangs on a rope in the black, and the animals stand round it at every height, each one a clear shape seen from the side with something round and something long among them. Nothing is lost, because there is nothing behind them. It is the easiest good picture there is.
- **A window with somebody at it** (the same): a short pipe that sticks out of the core, with the face half way down it. The rim keeps the face in the dark until you are straight in front.
- **A machine that comes at you** (They Had Worked It Out in Pounds): nose in front of the core in rings that get smaller, two windows with a head in each, wings in a team of their own that climb towards the tips. Wings in the team of the body are not there.
- **A famous building over the core** (He Did Not Like to Tell the Police): bend it. A real tower goes to a point far too soon and runs into the core, so its four legs follow a curve that stays outside 500 and only closes above it, with one flat floor in a second team just over the top. It is still the tower.
- **A sign that has lost its letters** (the same): the board must lie across its own normal. If the board runs along X and the normal leans, then the letters sink into it at one end, and they are taken away.
- **A sleeping face** (He Had Been a Giant for a Year): two lines that curve down for the eyes, a heavy brow, a long nose that goes all the way, and a grey-blue skin with nothing on it. Take away the part of a roof that is in front of the face.
- **A cave that somebody has cut** (If You Speak Low the Whole Hill Hums): two posts and a beam, with a smaller pair inside them, is the whole alphabet. Three rings of them, one above the other, with the posts of each floor in a team of its own, and a roof whose rows step in, and it is a temple.
- **A sound** (the same): thin broken rings round the core that get wider and paler as they come towards you, and a spiral on the core itself.
- **A great glass hall** (There Were Seven Slides and a Polar Bear): the same gold arch six times, one behind the other, with glass only at the back and three long balconies of tiny people. The rows of small things make it big.
- **A buried town** (There Is a Ship under the Bank): the newest thing at the top and the oldest at the bottom. A few big hulls that come out of the wall towards the core, each one something else now, and a sign in letters with nothing behind them.
- **An elephant** (An Elephant Went Across to See If It Would Hold): the core is only its face. Two ears as wide as the core with a violet middle, two gold tusks that come at you and a trunk of rings that ends at the ice. The people and tents round its feet make it big.
- **A hundred and thirty of one thing, no two alike** (He Took Five Thousand of Them and They Were All of Snow): a small function with a throw of the dice in it (arms, branches, plates, hub) in a frame on a pale plate, on curved shelves. A crystal reads at every distance because it is six bars.
- **A football** (Somebody Had Brought a Ball): choose the panel by the largest of three axes, three strips to a panel, seams in a second team at least two plates wide, and laces that stand off it on the side you see first.
- **Two sides of a field** (the same): a curved wall of sandbags on the left and on the right with little trees along the top, each side with its own coat colour, and all of the people in the middle mixed up.
- **Words that nobody can read** (The Last Person Who Could Speak It Was a Parrot): six made-up letters out of two or three bars each, seven to a word, one team to a word, in a spiral that starts at the mouth. They look like writing at once and like no writing there is.
- **People who are not there** (the same): the outline of a person in thin pale rods beside one real person in full colour.
- **A cloud** (He Said That He Could Make It Rain, and Then He Could): thirty balls of plates stuck to the core with the hidden plates left out, pale above and violet below, and rain in one slant all the way round. Leave the middle of the way in clear of rain.
- **Lace towers** (He Had in Mind to Do Something Big): a hoop every sixty units, ten thin pale legs, spokes in every third hoop, narrowing on a curve that swells a little. Seven of them round a bright core make it the best picture of a tower the caves have. Wire frames beat solid walls.
- **Broken plates** (the same): forty-six dinner plates on the core, each three rings of tiles in three teams, and no tile that would lie on the next plate.
- **A skeleton** (They Put the Head on the Wrong End): a chain of vertebrae with a spine on top and a bar to each side, ribs that swell in the middle, paddles of four fingers, all one team, bent round a pale core. Turn it until the ribs and the head are both on the side that you see first.
- **A whirlpool** (The Whole Lake Went Down a Hole the Size of a Dinner Plate): five arms of flat plates, one plate wide in time and three wide across, that tip inwards more the closer they get. Put it over the core as a roof with a town's worth of things caught in it, and something square and quiet underneath.
- **A drill** (the same): three cones of teeth that lean together, one team each, the front one gold.
- **Honeycomb** (There Was Honey Coming Out of the Light Switch): only three walls to a cell, the next cell has the other three. Hang it in curtains with a round bottom, some cells shut, some full, one in twelve with a face in it.
- **A stone face** (Nobody Had Thought of Looking Further Down): one gold T, a brow right across and a long nose that gets wider, on a pale ball, is a face from any distance. Violet hollows for eyes, lips pushed out, a step for a chin.
- **What is under the grass** (the same): put the ground line above the middle, so that the known half of everything is up there and small, and the half that nobody knows is as tall as the cell.
- **A church** (The Next Note Is in August): three floors of round arches, twelve to a floor, each arch nine stones with one keystone in a team, and nothing between them. The dark between the arches does the work.
- **A note** (the same): a ball with a leaning hollow drawn in it by an ellipse, gold outside, violet edge, pale inside.
- **Parachutes** (They Had Gone About It the Quick Way): twelve strips of four plates in two teams, six strings, and an open box with a face in it, each one tilted its own way. Fifteen of them at different heights fill the air without hiding the core. Keep clouds away from above the core on the way in, or it is wearing a wig.
- **A coal** (The Road Is Warm in Winter): seventy-four lumps in violet that stand off a ball of gold, with the gold showing in every crack. The same trick makes lava, glowing embers or a cracked glaze.
- **Seams in the ground** (the same): rows round the wall, thick and thin, and the rows of coal take fire here and there by a slow wave, not by chance, so that it looks as if it is spreading.
- **Streets one above another** (It Had a Barber and a Cinema and It Was Getting Smaller): three rings round the core, each a floor with a row of steel ribs over it like the inside of a whale and small bright huts under them. Give the lowest one a floor right across, or the people in front stand on nothing.
- **A dog** (He Was There to Meet the Three O'Clock): the ears make it. One stands up, wide, with violet inside, and one folds over in a row of plates that turn down. White cheeks and a white line up the nose on gold, a muzzle of rings and a nose in a team of its own.
- **A railway on arches** (the same): piers with five stones between them, and a train that is one bend after another round the same ring.
- **A tower round the core** (They Built It Straighter on the Way Up): eight rows of arches, twenty-two to a row, each row with its own middle and its own tilt, so that it leans and bends. Leave the arches out only where the way in looks through them. One straight string down the middle shows the lean.
- **Letters the wrong way round** (Every Letter Has to Be Backwards): write them with the face turned inwards and they come out as a mirror would show them. Ninety metal blocks, each its own height, and one letter on each.
- **Washing lines of pages** (the same): four rings of thin gold line and a sheet every few steps, each turned a little, with rows of print in one team and one big letter in another.
- **Drawings on the inside of a ball** (You Could Only See It If You Could Fly): each figure is a list of points on a flat page, laid down on the desert by its direction from the middle, in one team on a plain wall. Three hundred units across is the least that reads from the way in. Leave out the ground in front of the way in.
- **Knotted strings** (It Was All Written Down in Knots): two rings of thick rope with strings hanging from them in all the teams, and the knots always in another team than their string. A knot is a small ring for every turn.
- **A ball of string** (the same): five bands, each going round its own way, each a little further out than the one before.
- **A core of small rooms** (The Postman Went Over the Roofs): two hundred and fifty open boxes facing outwards, each with a frame in its own team, a plain back wall and somebody or a lamp inside. It reads from the way in and gets better the closer you come.
- **Buildings on both sides of the picture** (the same): give every building side walls as well as a front. Seen from the way in, a front that faces the core is only a thin line.
- **A cut through the ground** (They Took the Sand Out in Their Trousers): put the surface a little below the eye, not above it, so that what stands on it is seen, and leave the ground open from the core's side with the tunnel going round in it. Nothing in front of the core at all.
- **Wires on poles all the way round** (It Went On Working after They Had Switched It Off): four wires on the top arm and two below, each sagging between the poles, with a glass ring at every pole. Sparks belong on about one piece of wire in sixteen; with more than that the wires are lost.
- **Loops of fire on a sun** (the same): each is an arch from one place on the ball to another, thick in one team with a thinner one inside it in another.
- **A ball of tins** (Five Thousand People Bring Everybody's Lunch): a hundred and eighteen big ones, not two hundred and sixty small ones, and the lid in one team with a pale mark. Small ones ran together into a speckle.
- **Two ramps that cross** (the same): one goes round to the left and one to the right, with a kerb each in its own team, and people walking on both.
- **A ball made of wheels** (He Had Not Built Anything Before): no coat under it at all. Fifty-eight big wheels with spokes, and sixty-six small ones a little further out and more tilted, and you look right through it.
- **Pillars of oil drums** (the same): nine rings of ten plates on each other, each drum moved a few units, with a thin rim between in another team.
- **A dome with only its ribs** (the same): sixteen ribs over the core, open to the front, so that it is a roof and hides nothing.
- **A mouth half sewn** (She Made One for Everybody Who Had Left): eight of twelve stitches are done and the needle comes out where the ninth would be. A feature on a face wants to be thirty units thick and in a team that is not next to it.
- **A ball as a screw** (Nobody in the Hotel Noticed): a plain coat, and one ridge that goes round it seven and a half times from pole to pole, thirty units thick and in its own team. Four bars through the bottom of it, and a whole building standing on the top, which is seen because the building is narrower than the ball.
- **Windows** (the same): seventeen units out from a wall that is eighteen thick. Any closer and nearly every one is taken away as an overlap.
- **A cocoon** (There Was Something in the Walking Sticks): fifty-eight whole circles of thread in four layers, all tipped near the same way, so that it looks wound and not woven.
- **A tube cut open** (the same): leave out the third of the plates that faces the way in, put the joints in another team, and lay small things in rows inside.
- **A road over the ball** (The Ships Came Down the Hill): send it slantwise across the side that faces the way in, not over the top. Over the top all that is seen is a row of teeth on the edge. Across the front the ships are seen from above, with their decks and all of their oars.
- **One team for a ship, one for its oars** (the same): hulls in violet, oars in orange, and a plain road and a plain hill under them.
- **Creatures climbing down a jar** (Nobody Had Felt Anything): bend each back a little to the left and right as it comes down, and let the head stand well out from the jar. One of the eight in another team is the one that the story is about.
- **Things that all point away from the middle** (All of the Trees Were Lying Down and Pointing): two hundred and more trees lying flat on a ground that rises towards the edge, each one laid along its own direction from the middle. From the way in they make one great star, and the core is what made it.
- **A road that twists** (The Bridge Was Dancing and There Was a Dog on It): give the road one function for how far it is rolled over at each place, and hang everything on it, kerbs, lamps, cars and people, from the same function. Choose where the twist falls so that the road tips towards the way in at the front.
- **Cables** (the same): one thick sagging line from tower to tower, and a thin one down from it every few steps to the edge of the road.
- **The inside of a machine** (It Has Been Saying Its Prayers since 1560): the drum with the spring is the core, toothed wheels stand to both sides of it, each in its own team with spokes in another, and two long levers cross in front low down. Between the wheels leave it empty, or it is only a heap.
- **A chain on a ball** (the same): one line that winds round it seven times, in short links that lean left and right by turns.
- **A sound** (He Thought That It Was a Ship Firing Its Guns): seven rings round the core, each on its own slant, and each one wavy like a line on a chart, more in one half than in the other. Leave out the piece that would cross right in front of the way in.
- **Waves that go outwards** (the same): the sea is laid in rings and not in rows, and every fourth ring stands up in another team.
- **The hold of a ship** (There Was Nobody on It at All): eight rows of barrels with their ends towards you all the way round, and in front of them the ribs, one long bent line each in another team. The ribs make it a ship, without them it is a cellar.
- **A barrel as the core** (the same): thirty-four staves that are widest in the middle, hoops of their own team, and one stave left out so that you can look in.
- **A dull sun** (It Rained All June and So She Wrote a Monster): spots in the pale team on it, and long thin bars of dust standing a little off in front, thinner at both ends.
- **Writing as a core** (It Said the Same Thing Three Times): one dark ball with three wide bands on it, each band one kind of mark in one team. Seen from the way in the bands do the work, and close up the marks do.
- **Books as a core** (The Camels Had to Walk in Alphabetical Order): rows of backs, every one its own width and height, a few pulled out, and two thin bands across the wider ones.
- **A line of animals round a core** (the same): let the road cross once in front, just under the core, or the animals are only ever seen at the edges.
- **Salt** (They Grew a Hedge Right across India): square plates in steps, three to a crystal, each crystal turned its own way, with small cubes on the shoulders of the big ones.
- **A hedge** (the same): two rough sides and a top in one team, thorns standing out of it in another, and a gap with a gate at the front so that the inside is seen.
- **A road sign as the core** (The Whole Country Changed Sides on a Sunday): a plain dark face with a rim, one big letter and one arrow in two teams. It is read before anything else.
- **Two roads that cross in front** (the same): the same wave on both, one going round each way.
- **A house that is the story** (The Whole House Went Round after the Sun): it goes in FRONT of the core and below it, small enough that its tower just touches the lower edge. Behind the core nobody sees it at all.
- **A picture on the core** (He Only Meant to Paint the One Wall): write it as rows of letters, one letter to a tile, and leave a plain ring round it before the stripes begin. A bird out of curves was a smudge, a bird out of rows of letters was a bird.
- **Painted houses** (the same): one pattern to a house (stripes, dots, squares) and all three teams in it, with plain sides and roofs between.
- **A jug as the core** (One Man Is Only There to Pour the Water): the ball is the belly, with a neck, a lip and two handles on it and one painted band. The water comes out of the top and falls in front in one long bend, five thin lines in two teams.
- **A crowd that pulls** (the same): one flat plate for a back, one for a head and two for legs, all leaning the same way. Forty of them read as a crowd, and one alone would not read at all.
- **A sea as the core** (Every Day He Put a Few More Stones round It): rows of plates that lean one over the other, darker below and brighter above, with a white top only where the wave is high and a few loose drops.
- **A house seen from above** (the same): the way in looks down on it, so the roof has to be in the brightest team and the walls in another.
- **A crack** (the same): short plates that zigzag, in one team, across a floor that is otherwise one pale colour. It goes under everything that people have put there.
- **A white animal on a blue wall** (the same): it needs something on its head and round its eyes, or it is a hill.
- **The Earth** (the same): turn the land so that a good half of what faces the way in is land. Our first one showed the way in nothing but sea.
- **A working bird** (There Are Three in Case One Is Looking Out of the Window): a body that slants at forty degrees with stripes round it for a jacket, a short thick neck, and a beak nearly on the glass. Two of them side on, either side of the core, make a picture with a middle and two halves.
- **A round window** (It Took the Church Two Days to Go Three Miles): a thick ring of one team, thin bars across it, and the core for the light behind. A whole building can then stand round the core and still be flown into.
- **Three roofs one above the other** (the same): work out how far each slope passes from the middle before you draw it. Each one needs 560 or more.
- **A crowd** (the same): two wedges either side of the way in, the front ones smaller, and the middle left clear.
- **A steering wheel** (They Would Not Pay for It so We Drove It In): one thick ring a little wider than half the core and three spokes, stood off the core and tipped back. It says what the heap is before you can make out one jeep.
- **A heap of things** (the same): throw each one down at random, but keep every one clear of all the others by its own length. A heap that touches is one lump.
- **A bird with the core for its body** (There Have Got to Be Six) lost its head off the top of the picture in the real game, where the view is narrower than in ours. Hang the head in front of the core, side on, with the beak across the view.
- `draft.py` draws the copy in the checkout before the one in /tmp/next, so copy a changed cell over before you look at it again.
- **A room of books** (The Bats Look after the Books): every shelf one team, the books in the three others, a few leaning, and a ring round the globe that goes across the whole picture. A gallery half way up and pillars that get thinner towards the floor make it one particular old library.
- **A cloth over a ball** (the same): let its lower edge wander up and down, and tilt the plates to and fro near the edge for folds.
- **A light that goes looking** (the same): three thin lines that open out. Five wide plates round made a brick wall in the sky.
- **An animal with the core for its middle** (They Said That a Quarter of a Mile Was Plenty): the body on both sides must be nearly as fat as the core, or it is a ball with a tube through it. Put the thin end of it on the side that the pilot flies in from.
- **Something going up behind the core** must also lean over it towards the way in, or the core hides it.
- **A coin that leans** (the same): put it low and well forward, tipped back to face the way in. At the height of the core its near edge went into the core.
- **Furniture made of sticks** (the same): a panel is seven sticks side by side with every third one in a second team.
- **A bar of light** (It Was Dry When They Made It): wide thin plates round a slanting line, with gaps, all one team, and nothing else of that team near it. Drawn thin it was taken for more roots.
- **Icicles** in the rock's own colour are lost. Give most of them a team.
- **A dial** (the same): one plain bright team for the face, a star in a second, the needle standing up off it. The first one was pale on pale and nobody could have read it.
- **Swimmers and other long things** go well back from the way in. A leg that points at you from close by is only a spike across the picture.
- **A bottle round the core** (It Tasted of Cheese and Then It Was Lovely): a table of heights and widths that passes just outside the ball, with a pale label across the front.
- **A shelf of small things** (the same): five kinds of flower, five plates to ten each, chosen by chance, one team for the stem and one for the bloom. Two hundred and fifty of them cost about four thousand prisms.
- **One long string** (One Long String Knows When the Sea Is Coming In): wheels above and below by turns, and a thin pale line laid over each and down to the next. It ties the whole room together.
- **Shelves of boxes** (In Case We Need Them Later): four boxes to a shelf, of uneven height, each with one of four plain marks on the front. A tenth of the places are empty. It looks like a great many different things and is only one loop.
- **Tall separate pages** make a better wall than a round one: each is bent a little across and curls over at the top, and the dark shows between them.
- **Something being lifted** (He Would Only Do It When You Had Gone): three poles, a chain and a very small man. The weight is told by how small he is.

- **Layers of rock** (At Twelve Kilometres It Went Soft): colour the wall by height plus a slow wave, and let one in three layers have a colour. The bands then sweep down both sides of the view and point at the core, which a plain level band does not.

- **Stairs** (She Said Not to Stop): one function lays flat treads along any line of points and a banister down both sides. Straight flights that lean across the view are seen as stairs. Flights that wind round the core are only seen from close by, so have some of each. Where a line of points has a gap, leave the tread out, or one board goes across the whole room.

- **A ball that goes sideways** (He Told Them That It Was for the Post): a round carriage in a round pipe that runs left and right, with the front of the pipe cut away and the fan standing at one end where you see its blades. Windows are gaps in the skin with a gold frame top and bottom and a head in each.

- **A picture on the core** has to leave a wide edge of plain ground round it, and its horn and its outline have to stand up off the skin. The first one filled the ball and was only a purple ball.
- **A machine in the ceiling** (We Could Have Just Had a Lamp): cut the ceiling into rings with gaps between, hang one planet through each gap, and stand the wheels above it where they show through.

- **Stained glass on a ball** (What Did You Think That All the Buckets Were For): a flower of eight petals, one flat colour to a petal, with thick pale lines along the edges. Twelve petals with a second colour inside each came out as speckles.
- **Pillars round a core** stand on the arc away from the way in. Two of eight stood in the door and hid the room.

- **Crystal branches** (The Floor Was Roaring): one function that forks into three, then two, each time shorter and thinner, bending down and then up at the last. Hang them from the roof, stand them on the floor, and let the biggest go out from the core on every side.
- **A blue ball on a blue wall is lost**, also in a cave. The middle needs its own colour.

- **Stone straws**: three hundred thin rods of very different lengths, most short and a few very long, each with one drop of another colour on the end. They make a cave more than any wall does.
- **Curtains of stone**: eight narrow strips side by side that wave, longer towards the wall, striped across.

- **Pictures on a round wall**: a gold frame of four plates and six patches of two colours inside is enough for a picture. Four rows of thirteen fill a gallery, and one empty place is seen at once.
- **A curled wig** (Nobody Is to Open a Window): short open barrels, 96 long, two rows down each side and one row over the top, every second one in the wall's own blue.

- **A hedge from the inside**: do not throw leaves at random, because most of them fall on each other and are lost. Two loose lattices, 44 round and 14 up, each leaf moved a little, with some windy gaps for the lamps to show through.
- **A black bird** (There Have Got to Be Six): there is no black, so violet in front and cyan behind, a head nearly half as wide as the body and turned to the side, or the beak can not be seen. What it is holding needs another colour from the beak.

- **A bear** (There Was Nothing in the Rules about a Bear): one colour all over, a small muzzle in the second colour with fine plates, a wide nose on top of it, and round ears set out at the sides so that no hat can hide them.
- **A flat square hat**: ten by ten plates turned a little, and the string hanging over the front edge.

- **Things that frame a face** (She Has a Paper to Say That She Is Normal): a hat brim as wide as the way in shows, a collar in pleats under the chin, and one long beam over the top with something hanging at each end. The face can stay simple.
- **Pleats**: seventy long thin plates laid out from the middle, every second one tipped the other way.

- **One bright side is enough**: when a big box is all one colour that colour outweighs the rest. Paint the front only, and leave the sides and the back in the plain blue.
- **A face doing something hard** (He Ran Out of Water over the Sea): eyes as wide as they go, brows up in the middle, two rows of teeth shut inside a wide lip, and drops flying off.

- **An elephant from the front** (Nobody Had Told Him about Snow): two bumps for the forehead, eyes far out at the sides, a trunk made of rings that comes at you and turns up at the end, and ears with a different colour inside, or the mountains swallow them.
- **A crowd that is dancing**: the same small figure thirty times, each turned a random way, with one arm straight up and every second one off the ground.

- **A canopy** seen from below: thirteen branches with a flat puff of leaves at two places on each, and nothing between them, so the sky shows.
- **An arch over the core** (There Was One Stone Left Over): one big arch, 596 across from the middle, frames the core like a picture, and the bridge can stop where the cell stops.

- **A handle, a halo or a crown behind the rim**: from the way in the front rim of a wide thing hides whatever stands behind it. The handle of a bucket had to go up to 1,080 at the middle before it showed at all.

- **Birch trees**: small pale rings up a pole with dark ticks at uneven heights, no wall behind them at all. Thirty of them are a forest and you can fly between any two.
- **Shaggy** (The Emus Won): long thin plates combed down and out from a parting, turned by a random bit, in one colour with a few odd ones. How high a head may stand: at the middle of the cell about 1,000 up is still in the picture, but at 500 nearer the way in only 600.

- **A turban or any wound cloth** (It Was a Machine, and It Had a Cold): nine courses in two colours, each tilted the other way from the last, widest at the middle and standing out past the ears.
- **A board for a floor**: squares of 118 in violet and blue, with chess men as tall as people, and one of them lying down.

- **Something to sit on** (He Has Been Up There Since the Middle of June): a pole that gets thinner on its way down, and a crowd of specks under it, says how high up you are better than any cloud.
- **Growing one figure**: a small class that hands plates, rings and rods on, k times as big about a point, so a person drawn at the usual size can be the hero.

- **A shiny thing** (the same cave): plain blue plates, two thin pale bands that bend round it, one bright spot, and a dab of another colour low down on the far side. It needs its dish under it to be a lid and not a ball.
- **An instrument with the core for its body** (One of Them Blew Out His Candle and Left): holes in the skin with a pale edge, strings standing off on a bridge, a neck going right out at the top and a bow across everything.

- **The skin of the core has a limit**: past about 2,500 plates of the usual size they touch along the middle, and the kit takes a whole band out of the face. Stay at 2,450.
- **Pigeonholes** (She Weighed Less Than Fifty Pounds, So That Was All Right): a grid of thin orange boards down both sides of a tube, a few pale letters in most of the holes.

- **Hands coming down through a roof** (Please Do Not Guard Them Too Well): a violet sleeve, a cyan hand with a flat palm and four fingers a little apart, one and three quarter times as big as you think. Small hands read as roots.

- **Shelves all round** (the same cave): a blue back, a violet board and thin upright plates with some missing. It is the cheapest rich wall we have.
- **Hundreds of people who are watching** (Nobody Is to Say a Word): one ring and one small ball each, on three steps. Orange heads in rows read as a crowd from right across the cell.

- **A hole with something going on at the top** (He Has Buried the Cheese): dark plain walls below, a lit ring of small houses above, and the flames leaning in over the middle. Keep the top edge low, about 210 up, or the houses go out of the picture.

- **A boot, a shoe or a foot** (He Was the Only One Who Stood Still): the core is only the toe. Straight on it looks like a flask. Turn it until the leg stands clear beside the ball, and let the sole run under both.
- **People who are not there**: thin blue rings, three deep, each a step behind the last.

- **Points on a crown** (It Is Only the Head So Far): start them at the FRONT rim and lean them out like a fan. From the middle of the crown they stand behind its own front edge and nobody sees them.

- **Patches on an animal** (She Had a Raincoat Made): thirty points on the ball, every plate takes the nearest, and the plates that are nearly as close to a second one are the pale line between. With sixty points the patches turn into noise.

- **Crystals as six flat sides and six leaning ones** are cheap, and a group of them, one in three very tall, makes a wall into a place.
- **People who are turning away** (They Said That They Would Rather Not Look): everybody in a room looks at the core, so a room where nobody will is a story before a word is read.

- **A wall of drawers** is a grid with a knob and a label on each, one in eight pulled out, and a glass case here and there with something small in it. It is the most detail that a wall can have for four prisms a square.
- **One soft thing that pretends to be hard** (Do Not Lean on the Tank): seams, a stopper, a patch, and a gun that droops.

- **Layers in a wall tell the time** (There Was a Letter R on the Ground): one thin row in another colour for each age, tiles, bricks, roots, and the way down through them is the story.
- **Things seen from underneath** (cars, boats, tables) are a cheap surprise: a chassis, four wheels and a pipe.

- **Numbers on blocks** in seven strokes cost about fifteen prisms each, and they tell the whole story of a thing that was taken apart. Work out which side is right as it is read, and look at one in the picture before you make eighty.
- **A beast with feet** (Would You Pass the Salt, Please, Over His Tail): the core is the whole animal when it has two feet under it, a horn, a wide beak and a tail going round behind. The guests sit on both sides, small, and they make it large.

- **Ice from planes** is good for walls too: 74 planes, the plates near a join left out for the cracks, and one plane in five in cyan.
- **A machine that is an animal** (It Ate the Corn and Everybody Waited): the outline is the animal and the hole in its side is the machine. Neck, beak and wing go outside the ball, so the shape is there from the door.

- **A disaster at its first second** (It Was Only One Hoop): a split down the front of the core and a low wave that already carries a table, a chair and a cat. The wave stays under the line of sight so that the core is still whole behind it.

- **Cut the floor away at the front** when the story is underneath it: take the floor out where sin(a) is over 0.3, and the way in looks at both storeys at once.
- **A lump with flat sides** (It Would Not Melt in the Bath): give each plate of the core the direction of the nearest of 46 planes, and colour the plates where two planes meet. It is ice at once, and it costs nothing.

- **A dial needs a pale face** (It Was Five Seconds Out): put the pattern in one colour, the numbers in a second and the hands in a third, and leave the rest of the face the colour of the wall inside two bright rings.

- **The hero is never the colour of the wall** (He Would Like to Know Who Did That Button Up): a blue penguin in a blue rock pool was lost; in cyan it is the first thing that you see, and nobody minds what colour penguins are.

- **A ceiling made of a ship** (It Went Very Well for the First Twenty Minutes): twenty-one rows of planks bent round the way in, with pairs of ropes under them, are both a wall and a story. The ropes hide nothing, because they go round the picture and not across it.
- **A big hat on the core** is two bent sheets with a gold line along the top; leave the eyes under it and nothing else on the face.

- **Drawers that somebody has been through**: one drawer in seven pulled out 150 with papers over the edge tells the whole story of a wall.
- **A palace of one arch** (It Started When He Tripped Over It): an arch with a ledge and one of six stone animals in it, eighteen round and three high, never the same twice in a row. Keep the walls blue and let only the animals have a colour.
- **What is behind the core is hidden**: from the way in, a thing shows only if it stands more than 0.62 of its distance to the side. The giants went from the back to the sides.

- **A wall of small round things** (the same): a rack forty wide and ten high, a ring and a bar, then two lamps and a bar, in turns, with a bundle of three coloured wires every fifth. It looks like a machine from any distance, for 1,500 prisms.
- **Fur** (She Asked for One That Had Gone Off): thin plates that stand up from the skin, leaning all ways, longest in the middle of the patch. Flat patches of the same gold looked painted on.

- **A reflection** (Please Do Not Breathe on It): a ball is a mirror if it has a window on it that is bent the way the ball is, a bent line for the edge of a table, and somebody with a very big nose.
- **Ropes and pipes tie a scene together**: two divers a long way apart belong to the same boat because their air pipes meet under it.

- **One bright line on a plain ball**: the wire in the bulb is a single gold line 40 wide with a thin violet one on it, and it reads from the way in better than any face.
- **A flat side in panels** (`pan` in mk229): six calls draw a fire engine that looks like one.
- **Shine is a window**: six pale panes high up on one side of a dark ball make it wet.

- **The inside of a statue is a ribcage**: hoops in three colours that get smaller towards the back, on plain blue plaster, with a few holes where the moon comes in. It frames the core better than any wall we have made.
- **A patchwork needs seams**: patches 0.42 across with a plain blue line between, three colours in turn. Without the seams it is a rash.
- **A palace is one window, many times**: two panes, a gold line above, a sill, and in two of every three somebody leaning out with an arm up.

- **Write on the core** (the soap): four letters in lines 34 wide, inside an oval of gold, read from the way in. At 44 wide they ran together.
- **Things above a floor that you look up at are hidden by that floor** (That Is Where They All Fall Through): keep the floor just over eye height, cut its front away, and turn the two nearest horses side on. Nothing up there may be blue, because the sky is.

- **Rings of blocks that get smaller** (It Is Not Him, but It Is Very Like): a stone beehive is twenty rings, each block 58 thick, with the front left open and one long row of stones over the gap. It reads as a tomb before you have seen what is in it.
- **A face that is not a cartoon**: shut eyes, a long straight nose, a thin mouth and a beard in lines, all gold on gold with violet between. It looks nothing like our other faces.

- **A small door with a light round it** says more than a face. So do shoes outside it.
- **A mesh** (The Horse Is Two Halves of a Coconut): every other pane left out, in front only, and bars over it.
- **Sound you can see** (It Has Not Played That One Before): rings that grow as they come out of a hole. Only at the sides. In front of the core they turn everything into a muddle.
- **People at the way in** need to be 450 tall to be seen at all.

- **Curling petals** (It Grows from the Wrong End): a strip that turns tighter and tighter. The first draft was a muddle, with flowers in four colours on a rough wall. Then the core had the two warm colours to itself, the wall flowers had one cold one, and the wall was plain and smooth.
- **Roots** (It Was Here Before Any of Them): wide flat rods round the core at four heights that cross over and under, and thinner ones that come in through the roof. Keep them away from the way in.
- **Paintings** (Nobody Has Looked to See What Is in It): a gold frame, two flat panes for the sky and the land, and one simple thing in front. Seven kinds, a hundred frames, under 6,000 prisms.
- **Pillars in front**: leave out the two beside the way in, or they hide everything that stands between them.
- Gold frames on everything put one team far ahead. The rope and the shelves took the other two colours, and it was fair again.

- **A spiral shell** (You Can Hear a Person if You Hold It Up): colour the coat by how far across the turn each pane is, run a ridge along the seam, stand knobs on the ridge and smaller and smaller rings on the point. Turn the mouth to the side, or it hides the spiral.
- **A door ajar** (They Did Not Ask Who Was Inside It): a hole in the coat with a frame, the door on a hinge at an angle to you, and two gold rings a little way inside.
- **A long neck** (They Are Only Swans in the Daytime): take it out to the side of the core and back over the top. In front of the core it hides its own head, because the way in only sees 0.7 up.
- **Somebody in a costume**: six rings in two colours for a stout body, with legs, arms and a head. The thin person of the kit cannot be seen from the way in at that size.

- **A dome** (One of the Angels Owes Him Money): rows of broad plates that lean in to the top, a rib every thirty degrees, and a chequered floor far below. Leave out the ribs that cross the way in, or they stand in front of the core like bars.
- **Half finished** (the same cell): one half of a face in full and the other in short dashes says somebody is still working on it.
- **A lean** (Excuse Me, I Think That Is My Foot): everything that hangs leans the same way by the same amount, and the room is moving.
- **Many small heads**: panes as long as three quarters of the radius. The first draft was 12,300 prisms, and the second 7,400, and from the rim they are the same.

- **One big plain sign in front of the core** (the same cell): a letter e as wide as the core, in one bright colour, with the face behind its bar. It reads from the rim in one look.
- **Hanging cloth** (She Puts a Peppermint in Every One): a parachute is four rings of fourteen thin plates in two colours and seven lines to one point. Fifty of them at four heights are 3,700 prisms, and the room is full and can still be flown through.
- **Things in stacks** (It Has Started Playing the Tune Again): give each one its own squash, tilt and depth from one hashed number, and leave some out of the upper rows. Straight rows of cars look like a car park.
- **One lit lamp** out of two makes a wink, and sixteen gold rods round it make it light up.

- **A stage** (The Back Half of the Donkey Is Not Speaking to the Front): heavy curtains in folds on both sides of the way in, a painted wall behind, a ring of floor with a hole in it. The curtains frame the core from the first second.
- **Shelves all round** (They Are Saving It for Something Nice): seven rings of shelf, and nine kinds of goods chosen by one hashed number. The first draft was 13,800 prisms, because an egg was a ball. An egg is two crossed plates, and at that size nobody can tell.
- **Foam and froth**: about thirty balls with panes as long as half of the ball. Small panes cost three times as much and look the same.
- **Look for the core as well as for the place.** The larder was free and its trifle was not, because a glass bowl of trifle is already a cell.

- **A picture woven into a cloth** (They Are Still Going to Want a Veil): a bitmap of sixteen by ten letters, filled plates where it is drawn and one thin slanting plate to a square everywhere else. The net stays see-through and the swan does not.
- **Threads that fan out from under the core** with something on each end make a skirt of light, and lead the eye to the middle.
- **An object for a face** (There Are Sixty-Three of Them and One Blinked): a lens of six rings looks at the player as hard as two eyes do.
- **A crowd** (the same cell): one person drawn sixty-three times, with its size, coat and hat each from a different remainder, so no two next to each other match.

- **A shelf in a cliff**: people on a ledge need the rock behind them pushed back 130 units, or the rock buries the ledge.
- **Hanging things by the hundred** (The Cat Is Friends with the Ladder): four kinds of bunch, each with its own outline, on five beams and round the edge. Small drawers with one gold knob and one gold label make a whole wall for two plates more each.
- **A bed as big as the cell** (Nobody Wants to Be the One to Say It): the quilt pours down towards the way in, four posts frame the face, and the canopy closes the top. It is a stage with a front.
- **Ears** (They Would Like Their Shed Back): make them more than half as wide as the head, because the core hides their roots.

- **Waves as walls** (It Only Wanted to Ask the Way): one surface that starts under the core and rises towards the rim, steeper all the time, with three crests round it. The player is at the bottom of a wave. A ship lying on its side on the slope tells how high it is.
- **A machine in eight states** (It Has Always Made That Noise): the same engine eight times round the room, with its piston and its crank at a different place each time. It looks as if it is moving.
- **Floors with railings** (It Is Mummy Who Is Lost): five rings with a thin gold rail in front of each, a different kind of goods on each floor, and stairs that cross from one to the next. 8,000 prisms, and all of it can be flown through.
- **An object for a face** (The Last Page Is About Him): a book with a lock for a mouth and two eyes that look to one side. It is a rest after a row of people.

- **A roof that hangs down in a bulge** (Did You Leave Anything Running): rings of plates on a curve that drops 250 over the core, wet ones in another colour, with cracks going out. It fills the sky and stays open at the sides.
- **Fish in rows by colour** (He Only Scratched His Nose): four plates and a two-pronged tail, six of a kind side by side on a sloping bed of ice. Two hundred of them read as a market.
- **A dust sheet** (There Is a Moth in the Bear): four rings of plates that lean in, plain, with two coloured feet below. What is hidden is funnier than what is shown, and it is cheap.
- **A skeleton overhead** (the same cave): forty-six small rings along a curve with ribs from the fifth to the twenty-first. It leads the eye all the way round the room.
- **Search with the finished story, before the first plate** (2026-12-26): a Roman bath was searched for as "steam, a mosaic, senators in towels", which was free. The story that was then written had a goddess and letters about gloves in it, and that cave was there already. Write the name and the whole story first, search with that, and only then draw.

- **A face that is not even** (the same cave): both eyes on one side and a crooked mouth. A flat fish is known at once, and it is funnier than a face that is the same on both sides.
- **Rows of heads** (There Is Somebody Living in the Tall One): a plain oval, a cap of 22 thick plates and a few curls at each side. Fewer and larger is better: 51 small ones were 10,000 prisms and only looked busy.
- **A shop is its shelves** (Do Not Sit Down, It Is Only Pinned): rolls of cloth are three square ends in two or three colours, and every sixth one is plain.
- **Search for the thing by what it is made of and by what it is for** (2026-12-26): a palace of ice was drawn, and then taken out, because a hotel made of the river was there already, with the same pillars, swan and bed. The search had asked for "ice palace", and the older cell says "hotel" and "river". Ask for the house, the inn, the hall and the shop as well, and for ice, snow and water.

- **Cloth that falls in hills** (He Nearly Got It Then): one surface of 13 by 17 plates with a wave that grows towards the floor, and small gold stitches along every fourth seam. Five of them are 1,100 prisms and fill a room.
- **Rows of cups want colour in them** (It Is Mostly in the Noise): two hundred plain cups were a grey step. A flat disc of tea in each, wider than the inside of the cup, made them cups.
- **A rack of rockets** (Please Put the Lid Back on the Blue): six plates and a stick, a hundred and ten of them in three rows, with the colours in bands of five.
- **Something big held in front of the core, to one side** (the needle, the spoon): it gives the first picture a near thing, a middle thing and a far thing.

- **Feet from above** (He Has Been Told That It Is Quite an Honour): a bare foot, a leg and a rolled trouser come down past the rim, ten times. A giant is only ever seen as far as the knee. Keep every leg away from (560, 0, 480), where the flight goes in.
- **Tunnels that wind round one another** (There Is Nothing Wrong with This Boat): a smooth curve through five points, with plain rings on it and a coloured ring now and then. The worm at the end of each one has the same hat as the core.
- **Hops, and anything with scales** (He Is Only Resting His Eyes): five rings of 5, 6, 7, 6 and 4 leaning plates make a cone that reads at any size. Fifty of them are 1,500 prisms.
- **A nose hides a face** (It Needs Something and It Is Not Lemon): at the way in, a thing that stands out 280 from the core covers all of it. 150 is enough to be enormous.

- **Two spirals are eyes** (the same cave): one curl to the left and one to the right, three turns each, in one colour on plain neutral. It is the simplest face that we have, and it reads from the way in.
- **A big wheel over the head** (Everybody Lift Your Bottoms): a flat ring of 800 with spokes at 545 above the core, seen from below. It fills the top of the first picture and leaves the sky in between.
- **Rivets** (Everybody in Town Has Drunk This): nine rows of small gold blocks on large plain plates. The rows bend with the wall and show how round and how large the tank is.
- **A double can be a better version** (the same day): a new drawing turned out to be a cave that we already had. The two were laid side by side, and the better inside went into the older cell, which kept its name and its story. The other one was thrown away.

- **Coloured glass** (He Used the Cat for the Face): tall pointed windows of small panes, each pane turned a little from the next, with stone round the edge and the same colours lying on the floor in front. Keep one colour in two neutral, or the figure in the middle is lost.
- **Horns that come at you** (They Are Still on the First Note): two long pipes of rings from the back of the hall to the door, wider at the end. They point the eye at the core.
- **Shelves of beds** (She Will Not Ask How It Came Off): one bed with four kinds of patient, sixty times, reads as a ward from far away and has something to find in each one.

- **A wall of one bent bone** (The Door Is a Tusk and So Is the Other Side of the Door): the same U drawn 240 times in nine rings, each ring moved by half. It locks like egg boxes and looks nothing like bricks. The roof is 22 tusks that lean in and cross over.
- **Bellows** (It Only Knows Nine Songs): nine square frames of plates that tilt out and then in, in two colours, under one gold board.
- **Search with the whole story, not with its name** (2026-12-26): "the inside of a piggy bank" found nothing over 0.18, and a cave of a china pig was there all the time. Give `near` three full sentences with every thing that will be in the room, then search the files for each plain noun and its other names (piggy, money box, china pig), and read the answers before drawing.

- **A floor of wires** (the same cave): thin bars 84 apart in two colours, one way and then the other, 9 units lower. You see through it to what is below, and it shows how far away things are.
- **Leaning people** (It Is Thirty-Four Degrees and the King Is Going): one figure drawn from a lean, a colour and a hat, with drips, a pool and a box. Nineteen of them read as a crowd of different people. Keep the last one away from where the inside view starts.
- **Read the two best answers of `near`, also under 0.3** (Number Four Is Humming a Different Tune): it was first drawn as the turbine hall of a dam, and one older cave had the same dam, wheel and kettle at 0.27. The same wheel went into a cavern of fans over a road tunnel.

- **A striped roof** (It Goes Up Round the Elephant): seven rings of 48 plates from a small ring at the top to a wide edge, in stripes three plates wide, one in two neutral. 310 prisms, and it fills the whole top of the first picture.
- **Grain that goes down the middle** (She Has Been Told That There Is One Rat): nine arms, each turning by 3.4 on the way in, with plates laid along the way that it flows.
- **A keyboard is a grin** (Everybody Has Got Hold of a Corner): 26 tall white keys bent round the core with a gold lip above and below, and two candles for eyes.

- **Bosses of dust** (That One Has Come Out with a Ring On): 60 half balls standing in from the wall, 90 to 150 across, plain neutral, with everything in colour in front of them.
- **People as pillars** (She Has Been Looking at the Back of His Head): a skirt of 15 flat folds, one in five in a colour, eight rows high, then a belt, a body and a small head. 260 prisms each, and they read from across the cell.
- **Rails on viaducts** (The Ten Fifteen Is Late Because of the Cat): one path for each level, and everything (sleepers, arches, trains, houses) asks the same path where it is.

- **Belts that cross** (He Is Only Between Flights): five closed rings, each going up and down and in and out by a wave of its own, with rollers across and a rail on both sides. Bags of 5 to 8 prisms ride on them.
- **A cage round the core** (the same cave): 14 bars at 640 with a gap for the door. It holds a face together and costs 300 prisms.
- **Sticks to one point** (Do Not Light It Yet): 180 branches in three lays, each leaning a little to one side, up to a ring at the top. It is a tent from the inside, at once.

- **A shaft with flutes** (Do Not Turn Over in the Night): 64 columns of plates, each turned by the slope of a wave with 16 crests. Keep the corners inside 1,130, or the top and the bottom of the shaft are taken away and it is only a fence.
- **Shelves are seen from the side** (They Only Do It When You Are Not Looking): a board along the front hid every mushroom. Few and big, with the colours in the caps, and no board.
- **Fruit in a spiral** (She Only Got On to Have a Look): a stem with five hands of seven, each finger two prisms at different tilts. It reads from 40 across upwards; at 24 it was grass.

- **Washing that goes round** (The Sheets Come Down at Half Past Nine): five arms of plates in three colours, curling out from the middle, on the core's face. Lay them outside 470, as prisms nearer the middle than 416 are taken away without a word.
- **Do not colour a face like its body** (No, That Is Not the Rain): rolls in gold all over hid the eyes. Gold rolls behind, neutral in front.


- **One thin line round a plain wall** (The Lift Goes Down for Four Minutes): 230 prisms in one bright colour, up a bit and down a bit, on a wall with nothing else in that colour. The eye follows it without being asked.
- **Layers** (They Were Only Putting In a Lift): thin bright bands between thick neutral ones, and one kind of thing in each. The ribs of a ship all the way round are the best band of the five.
- **An audience** (Nobody Can Whistle Down Here): sixty fish on four ledges, all turned to the core. When everybody looks at the core, so does the pilot.

- **Drops that run** (the same cave): half drops of two rings and a cap, 13 prisms each, growing on the way down. Whole balls cost 13,000 prisms.
- **Seventeen tall windows on a dark sky** (The Band Is Still on at Eleven): the wall is only what is between them. Weed in each one, and a gold arch.
- **The top of the water, from below** (There Is a Pike in the Post Office): seven flat rings with a small wave in them, high up, in two colours. A boat's bottom among them tells the pilot which way up they are.
- **A big thing that has come through the roof** (It Was Fine Until the Bus Fell In) needs its long side to the way in, a torn hole behind it, and wheels.

- **Seams in the wall** (They Walked Here for Six Thousand Years for the Blue): three wavy bands in the courses of the rock, in one colour, set back a little, with small gold flecks along them. No part of its own, 0 prisms more, and it carries the whole cell.
- **A roof of shallow cups** (The Mountain Is Breathing Out): 62 cups of three rings each on an open sky read as melted ice.
- **A light in a door** (Brother Fintan Has Gone Down for the Milk): a round hut for a core with one hole and one gold lamp in it. Leave the hole wider than the frame, or the frame breaks up.


- **Curved furrows on a round face** (Nobody Has Told Him It Is Round): fourteen rods that turn as they go out, two colours in turn. A wheel, a millstone or a turbine reads at once, where the same pattern in small plates did not.
- **Wax, ice or cloth hanging down a wall** (There Is a Door Behind That Somewhere): 84 rods from the roof, each with its own length and a ball at the end, every fifth one coloured. It makes the way in look like the mouth of something.
- **A wheel on a shaft that points at the pilot** (She Likes to Look at It): eight gold spokes laid on the core, teeth round its edge and a shaft that comes towards the way in. The best machine so far.

- **A wall of skulls in squares** (It Looks Just Like Water): six rows of nineteen, one plate and one short rod to a skull, a coloured square behind every other one, and the sky showing through the rest. Put it behind the core, as the thing to find.
- **An oily bubble** (the same cave): level courses all round the core, coloured by one slow wave in three bands side by side, and half of it plain. The same bands on scattered plates were only speckles.
- **A white bird on a blue wall has to be another colour** (The Swan Is Bigger Than He Is): the swan could not be seen until it was gold.

- **Two lines of footprints** (They Both Went Round It): a child's in gold and a dog's in cyan, side by side, all the way round a plain stone floor. A trail with two colours tells a story and shows the way round.
- **The inside of a hull** (He Will Want His Spoons): nine rows of planks with one gold nail to a plank. The rows of nails draw the whole shape, and one thing on a long chain at the side gives the size.

- **Cubes** (They Were All Rich Until Lunch): six faces of long plates, combed one way on one face and at right angles on the next, every other line neutral. Leave out the face towards the wall. The core can be a cube with half a side of 432.
- **One letter** (It Is Supposed to Be the Wrong Way Round): a single letter on a plain core, 46 thick, reads from anywhere.

- **A machine face on** (Nobody Is Flying Until June, 2026-12-26): 22 fan blades in two teams, each of five plates that twist a little more the further out they are, inside a plain round lip, with a white swirl in the middle. It fills the core and reads from the first second.
- **Frills** (The Skirt Is Still Going): rows of plates round the core, each row pushed in and out by a sine and each plate leaning with it, one team to a row. The rows are offset, so the whole thing looks as if it is turning.
- **A crystal with flat faces** (It Has Kept a Diary): twelve five sided faces of nested stripes, drawn from the twelve directions of a dodecahedron. A core does not have to be round.
- **One big face, not a heap of small ones** (No, That One's Mine): 64 small faces on the core were a muddle and so were 34. One face, the wrong way up, reads.

- **One wave through the whole wall** (The Last One Was a Raven, 2026-12-26): courses round the way in, with height and team both taken from `sin(2a + 8.5r)`. Two spiral arms run round the entire cell and the wall looks shaken. Colour by height, never by row.
- **A sign everybody can read** (The Cello Has Its Own Boat): a dot under an arch, 0.8 radians wide, on a plain core. Music signs, arrows and punctuation are as strong as a face and nobody else is using them.
- **Lights in water** (same): under every lamp, one long thin plate at the mirrored height, a little below the lake. It costs one plate a lamp.

- **Four fingers at once** (Hold Still, She Is Not Finished, 2026-12-26): one path, drawn as four rods side by side in one team, reads at once as a hand along a soft wall, and at 40 apart it is the strongest wall in any cave so far. Six of them in different teams go right round and meet behind the core. The same four lines make the face on the core.
- **A lit hole with one thing in it** (Nobody Has Ever Got Hungry Enough): seven round holes with a thick gold rim, one known thing in each, on a plain wall. The rims are what the eye finds from the way in.
- **Shelves packed with one plate each** (I Have Sent My Man Four Times): 300 letters of one plate with six small marks. The same shape over and over in one team with one in four in another is a wall of letters, and it costs little.

- **A wall made of boulders** (The Wind Goes Straight Through It, 2026-12-26): no courses at all. 60 rounded stones in six rows, each a ball with its corners pushed out (`sign(d) * abs(d) ** 0.72`), 90 plates a stone, neutral blue with one in five in a colour, small ones wedged between, and a bright sky in the gaps. `boulder()` in its file. 5,600 prisms, and it is the first cave wall with real depth.
- **Ribs across the way in, one behind another** (Nobody Was Supposed to See This Bit): nine oak arches 200 apart, two colours in turn, with bent braces inside them. The eye goes straight down it.
- **Thin the shelves, not the things on them** (a cheese cave that was drawn, and then taken out because Big Cheese was there first): 150 cheeses of 24 plates in runs of three of one colour.

- **A football** (It Went Behind the Drill): the 12 corners of an icosahedron and its 20 faces are the middles of the patches. Give each plate to the nearest one, leave a gap where two are as near, and turn it so that a dark patch faces the way in.
- **A pitch, a field or a carpet can bend with the bottom of the world**: 23 by 19 plates on a ball of radius 985, each lying flat on it.
- **Creatures roosting one over the next** (Eleven Thousand and One): six prisms a bird on the wall, and three winding files of the same bird with its wings open. The flying ones tell the pilot what the sitting ones are.

- **A wall you can see out through** (They Got In When They Were Small): threads up, hoops across and one spiral ridge, with no rock behind them. The sky does the rest. Use a sky with something in it.
- **One big hand on the core and many small ones on the wall** (Everybody Comes Out Red): the big one tells the pilot what the small ones are.

- **Leave a gap in every shelf at the way in** (Nobody Has Found the Other Side): a ledge that runs the whole way round at eye level fills the first picture. Skip the part where the sine of the angle is over 0.72.
- **One of our own can be the double** (2026-12-26): a seal on a secret beach was drawn and then taken out, because I Left Him Right Here already has the beach, the pups and the whiskered face. The search gave it only 0.15. Read the first three answers whatever they score.


- **Tall jars in five rows on ledges** (He Only Threw a Stone): four or five rings each and a lid. A hundred of them cost 5,000 prisms and make a wall that is worth flying along.

- **A sewer is hoops on one line** (As Long as Two Buses): 22 hoops along the way in, every third one coloured, make the deepest first view of any cave so far.
- **Neutral blue wool on a blue wall is nothing** (How Did You Get Down There): the thing that the cave is about always wears a team colour.

- **A curtain of water** (You Just Fly Through It): about 120 columns of broken upright strips at 955 from the middle, with a clear gap at the way in, and round holes with a ring of splash where something has come through. It makes a room inside the room for about 1,000 prisms.
- **Make small things bigger and fewer** (a sea bed under ice): seventy small starfish on the sea bed looked like litter. Thirty that were half as big again read as starfish.

- **A skull is the easiest face there is** (It Looked Like Ground): plain gold courses with two round holes, a nose hole and teeth. The holes do the work, so put nothing in them but dark rings.
- **Anything hung in front of the core goes well above it** (It Might Be Breakfast): a washing line 640 out and 270 up lay right across the face. At 540 up it frames it.

- **Roots as levels** (It Is Only Weather): place a cage of roots ring by ring, by latitude. Roots grown freely run into the core or the wall and stop.
- **Birds on ledges** (It Only Rolls in a Circle): give the ledge edges the three teams in turn, because white birds on a blue cliff leave the teams uneven.
- **A trumpet** is four rings, each smaller and further back, and nine bent rods.
- **Light as broken lines** (It Gets Eleven Minutes a Day): thin gold plates in rows along the beam, with gaps, read as sunlight and never get in the way.
- **Put something in front of the core as well as behind it** (They All Went on the Same Log): one log over the middle of the cell looked small and far off. A second one, nearer the way in, doubled it.
- **Something to find** (the same cave): one small gold thing in one box, and a text that says so.
- **Scallops** (That Stripe Was the Shed): rows of half rings, each row lower and half a step along, with two colours by turns in every scallop and a colour pair picked by the scallop. Reads as wasp paper, scales or roof tiles.
- **A skin of water with something above it** (One Tin of Peaches): a flat ring of narrow tiles high up in the room makes two worlds, and flying up through it is the surprise.
- **Bands that run round the whole room** (He Knows Where He Put It): colour every fourth or fifth level course of the wall, and nothing else, and the ground reads as layers from any side.
- **Do not write the hiding place wrong**: the hand test says where the hidden thing is, so work it out from the numbers.
- **One long animal instead of a ring** (She Forgot to Change for Winter): a stoat two thirds of the way round the room, crossing low in front of the way in, in the one colour that nothing else has.
- **A round pool in rings** (The Boy Nodded Off): rows of narrow tiles round the core, coloured by how far they are from the nearest floating thing, make ripples round every one of them.
- **Name creatures that live there** (2026-12-26): the snow has root voles and star-nosed moles, the bird cave has bats, the pool has koi, pond skaters and backswimmers. Read the whole list of creatures before taking Mouse, Beetle and Moth again.
- **Hang a crowd from the roof and leave the floor clear** (Do Not Touch Your Eyes): a hundred strings in five kinds are thick overhead and never in the way, because each stops well above the pilot's line.
- **Open a buried thing towards the way in** (You Are the Only One Who Fits): jars cut open towards the core showed a pilot at the door only their backs. The ground is cut away at the front, and each jar opens on the side that it is seen from.
- **Shelves in blocks of one colour** (Let Us Hope Not): twelve boxes to a block, with a post between the blocks. Boxes coloured one by one are only noise.
- **A straight tube in a round room** (We All Said No): a stem with a floor, a ceiling and dark sky on both sides looks like no other cave. Leave the front of the tube open.
- **A pipe that winds once round the core** (It Was Only Going Downhill Anyway): start it beside the core and not in front, or its widest part is in your face.
- **Shelves that run away from the way in** (They Think That It Is Tuesday): five tiers down both sides, all pointing at the core, with one thin line of colour along each. It is the quickest way to make a long room.
- **A wall of ends** (A Mammoth Breathed That Last): two rings, one inside the other, make a tube seen from its end. Four hundred of them on racks look like a store, and one in eleven pulled out shows what they are.
- **A thing that is the same thing in five sizes** (You Do Not Know Until You Hit It): bells near, far, high and low, each in one team colour with bands of another, need no other scenery.
- **Turn an animal a quarter away from the way in** (You Have to Squint): a camel seen from the front is a heap, and the same camel from the side is a camel.
- **An animal by the wall is cut off at the edge** (Mind the Snake on Your Way In): stand it level with the middle of the core or behind, and make it bigger.
- **A pit of steps** (It Was About as Big as a Pea): one height for each square of a grid, with a wall wherever two neighbours differ, is a mine, a quarry or a town for 1,500 prisms. Ladders leaning in on both sides frame the core.
- **A shaft seen from inside** (It Has Been Nice and Quiet Since): when a round shaft stops short of the door, half the picture is sky. Make it wide enough that the door is in it.
- **Things riding on lines** (It Breathed In and Had My Hat): draw the lines of wind first, then set hats, leaves or fish along the same lines, and they look as if they move.
- **People as big as the place** (They Do the Tunnel with Their Feet): four people drawn four times the usual size, lying across the way in with their boots on both walls, show the joke in the first second. Small people beside the core show nothing.
- **A tunnel seen from its mouth** (They Do the Tunnel with Their Feet, Mind Whose Feet Those Are): rings of brick with one bright rib in four run away behind the core. Start them close to the door, or the picture is half sky.
- **Two halves in two colours** (An Inch Further Apart Every Year): stepped blocks on the left and on the right, a floor between them, and the core reaching for both.
- **A dome of ribs with nothing in between** (There Is Dancing under the Lake): twenty ribs and four rings in one bright colour are a whole ballroom, and the sky shows through.
- **Tide lines** (The Lake Was Here Yesterday): every fourth course of the rock tipped up and coloured makes rings that run away from you all round the cell.
- **Do not place things with two number series that add up to one**: 0.618 for the angle and 0.382 for the distance put every stone on the same few lines. Use 0.618 and 0.755.
- **Bands of living things** (Everybody Hold On to Something): four kinds of creature in four levels round the wall, each kind in one colour. It is a pattern first and a sea cave second, and both work.
- **Scoops** (It Gives Everything Back): share a wall out between a hundred places, sink the middle of each share and colour only the edges. Lay the plates in level courses and tip them only a little. With loose plates it looked like rubble.
- **Something on top of a roof cannot be seen from under it.** For a sea over a mine, put the roof at the height of the eye, with a hole round the core, so that the upper half of the picture is the sea and the lower half is the mine.
- **A crop in rows** (You Can Hear It Growing): thin bent stalks in one colour with a small leaf in a second one, and plain walls.
- **The two halves that do not meet** (It Only Did It Once): draw everything once as a function of height or length, then add half a step on the one side and take half a step away on the other. Rock, road, fence and trees all break in the same place.
- **Light in sticks** (There Is No Hurry at All): thin rods from each hole in the roof, all slanting the same way.
- **Rock in level courses, not at random angles.** Plates tipped every way look like rubble, and the picture in front of them is lost.
- **Rings from two sides that meet** (Say It to the Wall): colour the rings round one place on the wall in one team and round another place in a second team, and stop each where the other is nearer.
- **A thousand small people** (One of Them Is Nearly Laughing): three plates to a body and one behind the head are enough. Colour them by row and number so that the colours run in slanting lines.
- **An animal in wall colour is lost.** The pony was only seen once it had a colour that nothing round it had.
- **A square hall in a round cell** (It Is for If It Rains): two flat rows of huge pillars and a flat roof, with one stripe at the same height on everything. The stripe makes the depth.
- **Stars cut in a dome** (There Is No Hurry at All): leave a real hole in the wall round each star, so that it stands in the dark.
- **Loose tilted plates look like rubble when they are coloured.** Tilt plain rock as much as you like, and keep coloured plates nearly flat.
- **Holes with a rim make a wall** (Somebody Has to Go Down and Look): thirty round shafts in rings over the whole roof, each with one bright course at its mouth, need no other pattern.
- **Put the one bright thing beside the core, not behind it.** The hole with the sun in it (It Went Out by the Back Door) was hidden from the door until it was moved forward.
- **Draw houses and animals larger than they ought to be.** Halls and lemurs that were right on paper were specks from the door, and good at half as big again.
- **Curves in a picture are drawn along the curve, not in squares** (There Was a Sign): `line()` lays long plates end to end the way the line goes. A thumb print in squares is noise; in lines it is a thumb print.
- **Little figures from letters** (Nobody Has Told Him How It Ends): write a horse as thirteen rows of text, one letter to a stitch, and use it nine times in three sets of colours.
- **Three hundred of one small odd shape** (You Are Not to Look Straight at It): a sun with a bite out of it is seven plates. All of them bitten on the same side is what makes people look twice.
- **A frame round the core stands level with its middle, not in front of it.** Nearer the eye it covers what stands at both sides.
- **A flight as one dashed line** (It Has Gone Quiet, Which Is Worse): draw it thicker and in another colour where it comes near, and the ear can be read by the eye.
- **Thorny stems** (She Did Ask Not to Be Woken): long plates for the stem and thorns at every other place are enough. Thorns everywhere hide the roses and cost four thousand prisms.
- **An ink blot** (There Is No Wrong Answer): add up a few soft round hills, take a few away, wobble the edge, and use the size of x so both sides match. A thin light border makes it look wet.
- **The same small picture in every window** (There Are Four Thousand of Him): fifteen plates make a man in a jumper if he is drawn forty times. Repeating makes a small thing readable.
- **Puffed squares** (There Is Something Down at the Bottom): nine plates to a square, the middle one nearest and the edges leaning away, look soft.
- **What is drawn on a wall picture must sit inside 1.7 across and 0.95 up at zoom 0.7.** Corners of a page are the first thing to be cut off, so bring the corner drawings in.
- **Rays round the core** (He Will Be Out of the Way in a Minute): 116 thin rays that get narrower outwards, long ones to the sides and short ones up and down, look like light. Even
  lengths look like a wheel.
- **A flat thing pressed against something must be turned half way to the eye** (the feet in Her Feet Are Like Ice): from the side it is only a line. Leave the hollow of the foot in wall
  colour and make the toes too big, or it reads as a carrot.
- **Strokes of a letter that cross need two depths as well** (the X and V in `tenpasttwoagain.py`).
- **The core can be a part of a bigger face**: the bubble in front of a girl whose face is the whole wall. Her eyes go to the sides of the core, not over it, or the camera cuts them off.
- **A thing that floats in front of a wall picture must be drawn half way to the eye** to be seen from the way in: take the place on the wall and bring it closer
  (`lost` in `whathaseaten.py`). It looks twice the size and parts from the picture as soon as you move.
- **What could not be read, so do not try it again:** five wallpapers torn back one under another. Small patterns next to small patterns are only noise.
- **What did not work, so do not try it again:** shapes made of small squares that turn into birds as they go up the wall. Up close they are only squares, and from the way in
  next door hides them. A shape has to be one simple thing with a big face on it (the cats) to be found in a pattern.
- **Combed colours, rims round pools, and sprays that fork** (Do Not Breathe on It Yet, In No Particular Hurry, It Is Not a Fern) all come from bending or growing one line on
  the flat sheet first and then rolling it up.
- **A flight that loops and comes back is another** (It Is Not the Moon). The curves of a small wheel rolling inside a ring, laid on the wall from the far side
  to the way in, one team to a line. Raise a line a little where it goes over an earlier one.
- **A cloth wants a wave, a border, a middle and a fringe** (It Is Not That Sort of Cushion). Flat tiles in seven by eleven, bent along a
  sine, read as a carpet at once, and sixteen of them going round is a crowd.
- **Search for the plural.** "Snow globe" with a word end after it does not find "Snow Globes".
- **Everybody who matters goes in the first picture.** Seen from the way in, a ring of people round the middle is two people: the others are behind
  the core or beside the camera. Put them left, right, and low on both sides.
- **Search your own drafts too.** A cave that is drawn and not yet committed is in no branch: dominoes were drawn twice in one evening.
- **Do not stand the prop in front of the actor.** Draw the first sight line from the way in to each figure and keep it clear; put what the figure
  is looking at to one side of it.
- **Letters are cheap and read from anywhere, but left and right are swapped here.** On a face that looks along n, a line of writing runs along `cross(n, up)`, not
  `cross(up, n)`; draw an E and an N first and look (There Is a Good Seam of E). Give the sides of a letter another colour, and it is a solid thing.
- **One thing at five sizes, crowded, with gaps that shrink with the size** (One of Them Is the Broom Cupboard, You Only Let Go for a Second). Seat the
  biggest first, then fill between them. A hundred doors or balloons made this way need no figure at all.
- **Do not paint small things in the core's own team.** The core's coat holds so much of that colour that everything else in it is thinned to a
  fifth. Change the small things to the two other teams, or put one band of the scarce team round the core.
- **Before a subject is drawn, say its story in one sentence and search for each noun in it.** A cave of people watching shadows was made twice, two
  days apart, under names with nothing in common.
- **Painted figures want the thing they are painted in.** Swimmers alone on a big wall were scraps; four wavy lines right round it made them a picture.
- **A tooth is an outline first.** Rounded bumps in many small plates read as fruit. Fewer, bigger plates, with the feet in the same team, read as a tooth.
- **A spiral on a lance is a solid cone with a thin ridge wound on it,** not a cone built out of slanted plates, which overlap and drop out.
- **What stands behind the core is hidden behind the core.** From the way in it covers 25 degrees up. A window meant to be seen over it has to hang from the
  roof, well forward, and tilt.
- **A bat's wing is three wide plates from finger to finger,** not thin struts with small skin between them, which reads as sticks.
- **Search for a subject by its plain words, and read every line that comes back.** A pinata had been made already as "a paper donkey", and a cave of stone
  lace as "sandstone the wind has eaten". Both were drawn a second time before anybody noticed.
- **Whole forms take one team.** Curtains striped with neutral blue fell to pieces against the blue wall, and so did tunnels lined in it. In one colour
  from end to end, with a thin trim, the same prisms became curtains and tunnels.
- **Turn a room to face the way in.** A row of rooms cut straight into the wall is seen edge on from the start. Mixing about 0.75 of the front into the
  way each one opens shows what is inside, and nobody notices the turn.
- **Never pick sizes with the golden ratio on points from `W.fibonacci`.** The two agree with each other, and everything big lands on one side of the
  room. Use a hash of the number instead.
- **A key is a file name.** `ls cells/<key>.py` before drawing: a new cell with an old cell's key would have been written over it.
- **Keep the front clear of long things.** A ribbon, a thread or a rope that goes right round the room will cross the player's first view of the face.
  Start it at one side of the front, take it round the back, and stop it at the other side.
- **Find the scarce team before you thin the others.** The team with the least prisms sets the size for all three, so a wall strap or the back of the
  core's coat in that team brings back more of the face than any other change.
- **Paint an open mouth on the core coat** (It Is Catching). A ring round a mouth of the face's own colour is only a circle. Colour the core inside the ring
  another team, and add a tongue and four teeth, and it is wide open.
- **A hole in the roof is a stage** (Every Ninety Minutes, He Never Asked for Any of It). Rows of small heads round the rim, looking down, tell the player
  that somebody is waiting. Start the player low, looking a little up.
- **A small ball needs its face set well out.** Its shell is about fifteen deep, so plates for eyes and mouth go eighteen or more outside the radius, or
  they clip and are taken away without a word.
- **Hang the core upside down** (Is Anybody Else Awake, 2026-12-25): one face the wrong way up, with its feet on the roof, tells you at once which way
  the whole cave hangs. Give the sleepers one colour and her another.
- **Give the cave its own people** (Another Ninety Years, 2026-12-25). A stalactite and a stalagmite with a face and two arms each make a limestone
  cave that nobody has seen before, out of the plainest parts there are.
- **One person among a crowd who are all busy** (Four Hundred and Eleven, 2026-12-25). An orchestra pit full of instruments is a pattern; it becomes a story
  when the core is the one player with nothing to do. Keep the crowd in two colours and give the third to the core.
- **Paintings on a cave wall are rows of letters** (It Has Got Six Legs). `mosaic` with `on_wall` hangs a picture written as text, and the rock yields to
  it. Bold beasts of twenty letters across read from the far side of the room; finer drawing does not.
- **A bent beak or trunk opens at the bend** (As Far As Anybody Knows, 2026-12-25). The outside of a sharp bend has gaps that you can see through. Put a
  `ball` of the same team inside the bend, before the `limb`.
- **Look a subject up by what its text would say** (2026-12-25). A gorgon, a cyclops and a crypt of vampires were all drawn a second time, because the
  first ones never use the word in the name. Search the descriptions for the props and the event (a mirror, sheep, a lid), and read every hit.
- **In a square room, stand in a corner** (Has Everybody Gone, It Is Always the Same Note). The core fills a box, so a view along a wall has no room. Turn
  the core to face a corner, start the player there, and put the best things on the two far walls.
- **A head can leave the core** (There Is No Such Thing as Tourists). With the core as a body and a long neck to a small head up in the light, the whole
  outline changes, and the player has somewhere to climb.
- **One long thing can tie a cave together** (Nobody Shake Hands With It, That Is Not How Rainbows Work, 2026-12-25). A tongue, a rainbow or a scarf that
  comes in at the door, goes all the way round behind the core and ends at the joke gives the player a line to fly, and every view has a piece of it.
- **Turn a ribbon to face the first view.** Lay its plates flat on to the place where the player starts, not to the middle of the cell, or the last
  stretch is seen edge on. Carry the side from one plate to the next, so it never flips where it hangs straight down.
- **A shadow is a good character** (It Was Only His Shadow). Flat plates of one team on the wall, with eyes of another, read from everywhere and cost little.
- **Ask what will not fit before writing.** A ball set into the core loses the part inside it. If more than a quarter of a part goes, `cell.py write`
  refuses the cell, unless the part is named in CUT.
- **Tell a well-known story from the other side** (Can We Keep Her, Has Anybody Tried Turning It, He Had Only Ever Done Rats, 2026-12-25). The bears, the
  stone and the piper each have a view of it. The player knows the scene at once, so the drawing only has to carry the joke.
- **Lay a bed side on.** Seen from the foot or the head it is only a board. Side on, with the sleeper's head on a pale pillow, it reads from across the cell.
- **A blade is flat and one colour** (Has Anybody Tried Turning It). A ring of narrow plates in two colours looked like a stick. Three wide plates abreast
  look like a sword.
- **Search for the plural and the plain word too.** Nesting dolls were drawn a third time, because the search was for one nested doll.
- **Balance the teams with the back of the core.** The colour of the plates that the player sees last moves the volumes more than anything else does. Four
  cells went from the thinnest plates allowed to nearly full ones by giving the back half to the team that had least.
- **The same thing in every hole, and one that is not** (Still Nothing). Twenty-three holes with one head each are a pattern, and the odd one out is a joke
  that the player finds alone.
- **One long thing all the way round the room** (the beard in That Was Not the Word) is a road for the player. Put what it picked up on top of it, and
  work out where each lap passes before placing anybody, or the cat ends up inside the sleeve.
- **Small faces sit on the skin, not in it.** On a ball of radius r, eyes and noses go at r + 6 or more, or the ball's own plates remove them.
- **A pattern on the wall must line up from row to row** (It Is Meant to Sound Like That, 2026-12-25). Give every row a whole number of plates to each
  repeat, and colour by row and column. Colouring by angle leaves every stripe with a torn edge.
- **Lettering on the outside of a glass wall** is seen back to front from inside, and people see at once where they are (It Was Only Strawberry).
- **Glass** is a wall of thin neutral plates in straight columns with every fifth column left out, under a sky with some colour in it.
- **The same face ten times is a room** (That One Moved, 2026-12-25). Draw one mosaic, stretch it, squash it, turn one upside down, and change
  one thing in one of them. Players find the odd one by themselves.
- **A curved frame of plates wants even steps along its rim**, not even steps of angle: a squarish oval comes apart at its corners otherwise.
- **`things.stare` and `things.arc`** draw an eye, a lid and a mouth on the core. Use them instead of writing the rings again.
- **A sound can be a thing** (The Last Word, 2026-12-25): one word in block letters, laid round the wall six times and a size smaller each time, is an echo
  that everybody can read. Start it at the door, where it was said.
- **A row of the same picture gone wrong in different ways** (It Came Out Blurred, That One Moved) costs little and gives a reason to fly the whole wall.
- **A muzzle hides its own face.** Bring its end no farther than 610 out and 130 down, or the first picture is all nose (the minotaur, the goat).
- **`cell.py write` answers `FAIL - 1 of 4 cells` when one cell passed**, not when one failed, and writes nothing for the rest. Read each cell's own line.
  `fly.py` now ends with an error when the selector does not offer a cell; before, a cell that was never written looked flown.
- **Scatter with two numbers that have nothing to do with each other.** A height from `k * 0.618` and a bearing from `k * 2.4` are the same golden angle, so
  the stalagmites stood in spiral queues. `(k * 0.7549) % 1` and `math.tau * k * 0.5698` scatter evenly.
- **Weather makes a good cave** (Only Moving the Furniture): soft balls for walls and no shell behind them let the sky in everywhere. Keep them away from
  the first camera, or it starts inside one.
- **Search the other threads' newest branches again on the day you draw**, not from this morning's copy. A ghost train and a crypt were both drawn
  twice within hours of each other. The crypt became a cave of bats before it was built (Is Anybody Else Awake).
- **Things carried under other things** (the men beneath the sheep) are only seen from low down. Put one camera there, and say so in the hand test.
- **Pale things may stay the colour of the wall** (He Does the Half Past As Well): a ghost in wall blue reads by its red eyes and mouth, its scalloped hem
  and its arms. The empty wall round it does the rest.
- **Somebody looking in from above** (Can You Guess): a face laid flat as tiles in the mouth of a sack, lit by the sky behind it, needs a hundred prisms.
  Keep the farthest corner of it inside 1,176, or its hat is refused.
- **Something looking in** (Up a Bit): a big round window with an eye in the space behind it gives a closed room an outside. Rings behind a round
  hole are enough for an eye, and need no wall round them.
- **Machines make good faces out of their own parts** (It Always Does That): two pressure dials for eyes, a furnace door for the mouth with its leaves
  standing open, a flue for a hat and hot pipes for arms. Nothing was added that a boiler does not have.
- **Look a subject up by what is in it, too.** A picture house was drawn twice, and a pinata too, because only names and first lines were searched. Search the
  whole DESCRIPTION of every cell, on every open branch, for each thing the new one holds.
- **Limbs make a core a person faster than a face does** (Nobody Knows I Am Here): arms with bent elbows and something in the hands read from any side,
  and a face only from the front. Keep the nose small, or it hides the eyes from the one view that matters.
- **Shutters, lids and doors standing open at different angles** (Twenty-Three Already) break up a round wall better than anything fixed to it, and each
  one frames a small picture. Twenty-three of them cost 1,400 prisms.
- **Leave room for the cameras in anything strewn about** (Second Class): falling letters keep clear of three directions, listed at the top of the file.
- **A net is knots and single sticks** (Called It): rods run from knot to knot lost 1,118 of 1,352 prisms where they met. One prism between each two
  knots, 46 shorter than the gap, loses none.
- **Let the core lie across the edge of two rooms** (Called It): half above the table in the open, half below it in the net. Both sides belong to it.
- **Stripes on the core want to be narrow**: with six panels round the beach ball only one colour showed at a time; with twelve there are always two.
- **A picture on a wall can be pixels**: 28 by 16 panes drew a monster holding a tram, legible from across the hall. Write it as rows of letters.
- **Inside a loop, never write `w = Big(w, c, k)`**: each pass is larger than the last. Two thirds of the shirts in the suitcase fell outside the
  cell. Keep the cell under another name. `write` named the part that was lost, which is how it was found.
- **A globe is the cheapest core with a meaning** (Eyes in the Back of Her Head): colour the floor's own panes by a rule for land and sea.
- **Writing needs something plain behind it**: chalk against the open sky was lost in the glare. On the wall, in strokes 34 wide, it reads.
- **When one team's volume is too large, thin its edges first**: `write` refused the snowball cell until its cyan rims went from 15 thick to 11.
- **Put somebody outside** (the same cell): one eye as wide as a street, looking in through the glass, gives the scale of everything at once.
- **Hang the wall in rows** (One More Swing): fringe that leans in and overlaps, with one row in five coloured, reads as paper and leaves the middle
  of the room to the sweets.
- **Padding is a tunnel** (Shoes Off): tubes at half size 108 with two rings of one colour, then two of the next, and two rings left out as a window,
  are the best thing to fly in that room. Give each mouth a gold collar so it is found from across the cell.
- **Draw figures as outlines on the wall** (Not There This Morning): stars joined by cyan rods 34 wide read across the whole cell. The stars must be
  small next to the lines, and the outline must close: an open one of the same frog read as scribble.
- **Animals want to be half as big again** (Who Shut the Gate): drawn to the scale of the room they were lost in it. A small wrapper that draws the
  same thing `k` times the size about its feet (`Big`) fixes that without touching the drawing. Pale wool sank into the wall, so it has a colour.
- **Glass is two rims** (Five More Minutes): a glass tiled all the way up hid the teeth inside it. A solid foot and two hoops read as a glass and
  show what is in it.
- **Soft is many thin rods, leaning one way** (Windows Up): 25 courses of 11 rods, each tipped half a turn off straight out, read as a spinning
  brush. Colour them in stripes that wind round it, never at random.
- **Nothing on the floor** (Which Way Is Up): a room with everything let go of has no ground line at all. Put things at four heights, turn each its own
  way, and make them half as big again as they would be on a table.
- **Hoops say how long a room is** (Nobody Sneeze): seven slim ribs round one axis turn a ball into the inside of a body. Thick ribs took most of the
  orange and thinned every helmet, so keep them near 30 by 26.
- **Fold the wall** (Hold Still): rings of plates that step 60 units in and out make bellows, and a plain neutral wall becomes the room's own.
- **A picture made of tiles** reads at 52 units a tile on the far wall, one colour to a thing, and the text map in the cell file is easy to redraw.
- **A coil is a cave** (Exact Change): one rod wound at half size 100 with a pitch of 104 is a tunnel you can see out of, for 180 prisms.
- **Clear glass is bars** (It Lives): twelve pale staves with every third left out make a jar that shows what is in it and can be flown into.
- **Lay a slanting fin in level courses** (Master Plan): slanting rods stacked by height sit closer than they look, and half of them were cut.
- **A cave can be a tube in the open** (One More Lap): bars for a wall let the whole sky in, and the enclosure is the run of pipe, half size 94,
  with a pane left out here and there so nobody is lost inside.
- **Build a rounded thing in even courses, never from scattered points** (Bath Night, Nearly Gold): a duck and a skull made of evenly spread
  points came out as rubble; the same shapes in courses read at once. `things.py` has `turned()` for anything off a wheel, `hull()` for a
  longer body, and `choose()` to place things clear of each other.
- **An eye hole needs something of another colour behind it.** A skull's eyes vanished against the inside of its own back wall until the holes
  went right through and wore a pale rim.
- **A file of small walkers does not rescue a busy maze** (Formicary, tried and dropped): forty ants among spiral floors only added clutter. Give a moving crowd one plain surface.

## Forests

- Grow a crown toward goal points and let the twigs carried set a branch's thickness (`wood.py`). A drawn crown looks drawn.
- Turn the forest round: roots at the rim, holes in the bark as the lanes, a reflection above a water surface.
- Failed: jittered nets (broken blocks), fat smooth trunks, cloud laid in rows (hoops; `fibonacci` points tilted by the slope read as cloud),
  leaves that curl toward their axis (they close into buds).
- If size and team both come from `k % 3` the teams come out uneven. Take the size from `(k // 3) % 3`.
- One flower or fruit opened round the core is the strongest forest subject of all, better than household objects (raspberry, bleeding heart, eucalyptus flower, columbine, nutmeg). Pick a silhouette nobody else has, and put the core where the plant has its own middle: the hollow, the cup, the throat, the nut.
- Give a hollow shell a lining in a second team at about 0.92 of its size: a pale inside with a rim of the subject's colour, and the teams' volumes balance without heavy thinning.
- An edge rod laid on a sheet's rim loses half its pieces to overlap and turns into dots. Push it 40 units clear of the edge.
- Turn a ring of petals so that a gap, not a petal, faces the main camera.

## Landscapes

- `land.py`: `lines()` draws the level lines of any field on the sphere, for cliffs, ridges and strata. `ferns()` grows branching figures that
  share the ground out between them.
- **Billows** (cloud, smoke, foam): overlapping domes drawn as rings, without the panes that fall inside a neighbour, coloured by which way they face.
- Failed: closed shells (stacked pots), waves as rings of latitude, smoke as stacked rings (spinning tops), smooth branching bolts (tree roots;
  sharp corners made them lightning).
- **Spirals and tides**: a true simulation came out as a hairball. Lay lines straight from point to point, then turn the space round each
  point (`land.wind`, in the trunk once the fourth landscape set lands): clean spirals that never cross.
- **A flat subject fills the room** when each nested ring leans a little further than the last (Shepherd Moons).
- Grounds taken: rippled sand, ripple rings that meet, lightning ferns, pillow lava, banded glacier ridges.

## Made things and machines

Pianos, gyroscopes, fountains, magnets, a skate park: the landscape work of 2026-12-25, all seen in the real game.

- **Work it out from the law that makes it**, and it reads at once: magnet lines walked step by step along a field, a flower drawn by two
  toothed wheels, a skate ramp that is a quarter of a circle. Drawn by eye, the same things look like tangles.
- **Bigger and fewer.** Eighteen bicycles were a knot of tubes; eight, a third larger and spaced out, were bicycles. Two cabins to a cable
  span hid the mountain, one showed both.
- **Give the line to fly the shape of the thing's own work**: down a half pipe, along a cable, in at a snake's jaws, round a disc with the flow.
- **Show it at several moments.** Four bowling lanes before, at and after the hit tell more than four alike.
- **One colour to a machine, a second for its trim.** Colour that changes from tile to tile hides the outline.
- A head or a face in tiles: a half pipe for each jaw and a ring for an eye. Flat boards set at angles read as splinters.
- Crossing strands need height between them: let a line climb about 19 units each time it goes round.
- Panels round a waist or a bend overlap and are trimmed. Make them 0.86 to 0.90 of the gap wide and long, and check `cell.py lost`.
- All three teams need volume. A two-colour subject fails `write`; put the third colour where the two meet.
- When the picture of the whole is blocked by something near the camera, turn the camera before you change the cell.
- **A flat cut-out is the cheapest way to an animal, a ship or a castle.** Write its outline as points, and `land.slices(outline, n)` gives the
  upright strips to lay. About 25 strips read well (weathervanes, pop-up books). Give each layer one colour.
- Too small once it is seen in place? `land.grow(w, start, pivot, f)` enlarges everything laid since `start` about its foot. Things on the
  ground usually wanted 1.3 to 1.4.
- **A crack or a seam is a line, so lay it as one.** Tiles recoloured along it came out as scattered dashes; a rod run through the points where
  two pieces are equally near, laid first so the tiles are trimmed to it, came out as gold.
- For something natural and worn, move the whole surface with slow noise and let the colour fade in from the end the light is on. Fast noise
  moves single tiles, and the shape turns to rubble.
- **Strokes that cross trim each other to crumbs.** Lay a drawing (crop circles) stroke by stroke and stop each one a few units short of any
  already laid. The gap reads as one line passing under the other.
- **Clear the ground round the drawing.** Corn cut low inside the figure showed the rings from the cockpit; tall corn between them hid it.
- Put the maker beside its work, not above it. Ships moved about 25 degrees off, each with one narrow beam, uncovered what they were drawing.
- **Lay a flat face as a wall, in courses, one face at a time.** Nine Tenths' icebergs, sown evenly in all directions and then pressed on
  to their flat faces, were a heap of loose tiles. Laid in rows on each plane, keeping a tile only where it is inside all the other planes, they were
  cut ice, and with one colour to a face the edges drew themselves.
- **Ask a real law for the shape.** Electron clouds, strange attractors and curves made of themselves needed no taste to look right: work the
  rule out, resample the path or the surface evenly, and give each half of it a colour. The ground can show the same law in a second way.
- **Give a cell of ground things one form in the air.** Stone circles, wheels and town roofs left the upper half of the sky bare until a second
  ring of stones hung there, one wheel went round the world, a moon sat over the roofs.
- **Look for the name in every open branch, not only in trunk.** Two threads made a gold-mended bowl called Mended on the same night.
- **From the landscapes thread, 2026-12-25** (cells in its open pull requests):
  - A form worked out from a real law reads as real with no explanation: curls in a magnetic field, equal-pressure lines, flow round a ball, balances tipped by their loads, Penrose tiles.
  - Two layers of thin bars a little apart and nearly alike make bands that shift as the pilot moves (`moire`).
  - Show a moving person as six large copies along one arc, the body in one colour and the head in another. Guide lines beside them hid them.
  - Lay a floor or lawn in rings round an axis. A scattered floor in team colours reads as confetti.
  - Slabs over a lower floor give cracks deep enough to fly in: from each seed, walk out to the nearest bisector and stop short (`drylake`).
  - Draw mountains as columns that run straight up, with a seam kept on every ridge. Rows offset like bricks turned them into cones.
  - Following a contour, skip any stretch already drawn, or lines are laid twice and taken away as overlaps.
  - A big area in one team is thinned hard to balance the three, so give most of it to neutral blue.
  - Clouds and dust read when plates cover the joined surface of several balls in courses. Light is ribs down a cone; sound is whole hoops widening down a cone; wind is threads that part round a thing.
  - Hanks of parallel strands that share one wave never tangle, so noodles or cables can lie close.
  - Room starts 416 units out: raise the ground before digging into it, and give a square pit on a ball a sloping bank round its rim.
  - A path up a mountain reads as one winding line, not as tight zigzags. People read at about 100 units tall, with their props a third larger than life.
  - A word search misses twins. Read the names and descriptions by meaning as well.
  - The game's space is left-handed. Looking along `f` with up `u`, right is `cross(u, f)`. Letters, dials and pictures laid out the usual way come out mirrored, and nothing in the kit catches it.

## The core, the wall, the air and the sky

Choose the nucleus, the membrane and the motes last (`Docs/CELL_PARTS.md`), from the subject's own life: what it grows in,
what it sheds, what holds it. The wall is a backdrop and the nucleus must stay see-through. `look` shows all four as the game does.

- **Give the cell a sky** (`"sky"` in `PARTS`). It changes a cell more than any other part, and an open wall lets it through.
- A wall of thick pieces in the subject's own colour buries it: Curtains lost its purple curtains against a wall of crystal teeth. Thick walls
  (Fangs, Scales, Ripples, Columns, Honeycomb) go behind bold, separate subjects, and act as a lid on a cell seen from outside. Lacy subjects
  want an open wall of thin lines (Veins, Roots, Foam). Cilia is open too, but its hairs streak behind anything fine.
- **Never dress a cell in its subject's own shape.** Peacock's fans were lost beside a spiky seed-head core and came back beside plain rings;
  Diatoms were lost against a six-sided wall; Thistledown's seed heads were lost against leaves. A wall the subject would
  build itself is no exception: Combwild on a wall of comb was blue holes behind blue holes, and came forward against bare roots.
- A pale or fine subject wants a dark sky (Starfield, Smoke, Beacon, Abyss; take the rarer). Lotus only showed its flowers once the clouds of Murk were gone.
- The core is now the brightest thing in the view. Put the subject beside it or across it, so that it shows as a shape against the light.

## Before you merge

A cell branch that is green alone can break `cell.py --check` once another branch is in. Run `merge_trunk.py`, then `cell.py --check` on
the merged tree, just before merging. One cell merge at a time. With 81 cells `merge_trunk.py` takes about 7 minutes: give it 10. If it is
cut off after the lists are written, the merge is still staged, so run only the checks that are left.
Rebuild the player (`dotnet build Port/src/CosmicShore.Player -c Release`) after a merge, or `fly.py` films only the ship's own camera.
