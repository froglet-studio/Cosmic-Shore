# Walls, rock and things that repeat

Part of [CAVES.md](../CAVES.md). Each line was learned by drawing it wrong first; the name in brackets is the cave it came from, so
open that file in `Tools/Build/cell_kit/cells/` when you want the code. Add yours at the end, in this form.

- **A cave is one continuous wall seen from inside, and it fills the ball.** Separate tubes read as a model of an atom.
- Lay the wall in rows that follow the thing itself (a lava tube's flow lines, a burrow's turns), worked out exactly. `quilt.py` is for walls
  that have no rows of their own.
- **A picture on a wall works, and it carries.** The Painted Cave draws beasts 800 units long as a raised outline in one team, the
  back filled in and the belly left bare, on a wall of plain blue courses. They stay readable at any distance in the real game.
- **Things everybody knows the shape of** (a goblet, a crown, a sword, a key) read at a glance where a rock form needs a second look.
- A cave that looks jumbled usually changes colour on every small piece. Make the pieces two or three times bigger, give the
  wall one colour, and let only one kind of thing carry the rest (Geode, Glow-worm Grotto).
- Stripes over a quilted wall (folded marble) broke into loose slabs in three tries: the rows cannot follow the stripe and the
  curve of a tunnel at once.
- What hangs or stands in a cave differs in colour from the wall behind it, or it is not there.
- **A cupboard is a cave too.** Everyday insides (a bread oven, a wardrobe) read faster than rock, because every shape is known: a pretzel, a
  frock, a top hat, a keyhole for a way in. Hang things from the roof and stand things on the core, and leave each one hollow or holed.
- **A plait needs its strands a full width apart where they cross.** Strands 82 across with 80 between them lost two pieces in five; 76 across
  with 107 between, over fewer turns, lost one in seven.
- **Colour by the way a face looks, or by which cut made the wall.** It still reads when far panes merge into flat colour.
- **Big quiet shapes beat accurate ones** (Packed for Ever): a coffin in thirteen even courses reads from anywhere; a jackal needed a body a third larger, and ears larger still, before it stopped being a box on a box.
- **Turn the thing to its clear view, not only the camera** (Nobody Looking, 2026-12-25): once `views.py` names an open bearing,
  give a thing with a face that same bearing. A brown animal goes orange: a violet bear sank into the blue wall in the game.
- **Give the wall one row that repeats** (Swallowed, 2026-12-25): ribs hung round the whole room in one colour say "inside a whale" from every
  start, whatever the small things in front of them are doing. Turn a face to a bearing `views.py` finds clear before you judge the face.
- **Eyes are rings laid before the sheet they look out of** (Nobody Home, 2026-12-25): put them a little proud of the surface, leave the panes out
  round them, and call `Q.first(w, "eye")`. A cell of one long row (teeth) flies empty in the middle: 34% of its views were bare until small busy
  figures stood on the core and one ribbon ran right round the room.
- **Wrap one long body round the core** (Any Day Now, 2026-12-25): a creature that goes once round and a bit over is its own cave, and is seen from
  every start. Give the belly a second colour or the coils merge, and make the head half as big again as looks right.
- **A round body needs level courses** (Nearly Had It, 2026-12-25): balls tiled from a spiral of points looked smashed; the same balls laid in rows look
  sewn. Limbs as short rings, not blocks. Eight toys at 1.6 times the size read where fifteen did not.
- **Say what the wall is made of** (All the Way Down to the Toe, 2026-12-25): every pane is half of a knitted stitch, two leaning plates to a V, with
  three rounds of pattern in colour. A plain tiled wall says only that it is a room; this one says wool from any distance.
- **Let the wall sag** (What Is the Password, 2026-12-25): the radius of the blankets drops by up to 130 between the four chairs that hold them, and
  each pane turns with the cloth's own slope. Plants meant for a wall must be sown at the same radius, or they stand outside it.
- **Give the wall a waist** (Any Minute Now, 2026-12-25): a wall need not be a ball. An hourglass pinched round the core makes two rooms out of one cell,
  with the way between them past the core on every side. Any turned shape works if one function says how far out it is at a height.
- **Coil a tube round the core** (Try Turning It Off First): one wire wound 46 times is a tunnel you can see out of all the way along. It needs 460 prisms.
- **A wall of bands** (There Goes the Cow, 2026-12-25): eight bands of panes wound up a funnel, with as much night between them as band. It reads as wind, and
  everything carried in it can be seen against sky. Fewer turns make wider gaps: 1.15 turns closed the wall, 0.72 opened it.
- **Tear the wall open round the middle** (You Keep the Hat): a ragged gap with a coloured edge says what has just happened, and lets the sky in where the
  small things are.
- **Count a wall's prisms by height before judging it**: this funnel was first drawn as a flat disc, by a missing term, and looked almost right from above.
- **Show the cut side** (Wait for the Music, 2026-12-25): take a slice out of a layered wall and draw the two faces the knife left. The layers explain
  the whole wall, the gap lets the sky in, and somebody can look through it.
- **Leave out the backs of the folds** (The Real One): a hanging sheet goes flat blue at a distance until the inner side of each fold is a strip of sky.
- **A wall of hot wire** (Somebody Likes It Burnt): zigzag rods on thin racks close a room with 800 prisms and hide nothing behind them.
- **A net is the lightest wall there is** (He Went the Other Way): 11 unit rods in a grid of 27 by 17. It bulges where the core is, so it says the
  ball has just gone in, and the whole sky comes through.
- **Tangled strands must lie down**: spaghetti wound over the core hid it. Flattened below the rim of the bowl, it is a nest with the core in the middle.
- **An ear is a stack of slabs** (Thursdays, 2026-12-25): a fox's ears drawn as tapering rods were clipped away by the head. Four plates, each narrower
  than the one below, read at once. A nose is two solid plates; a small ball for a nose falls to pieces.
- **Pleats need plates narrower than their spacing** (Everybody Squeeze In): with plates half as wide again as the pitch a curtain lost 237 of 476
  prisms; at nine tenths of the pitch it lost none.
- **Straight rows on a flat grid** give a depth that no ring round the core can: look down an aisle, not across it. Put the first camera in an aisle.
- **A lit patch is a wall of one colour with a ragged edge** (That One's a Horse, 2026-12-25): paint the wall itself, orange where the fire reaches and
  violet where something is in the way, and leave the rest plain blue. It reads from everywhere and needs no light in the engine.
- **A wall can be a net** (Come In, Come In, 2026-12-25): two sets of leaning cords and a few hoops, 1,700 prisms, make a round room that is open on every
  side. With a bright sky behind it (River) it is the clearest change from the usual brick wall. Give the hoops a colour that nothing inside has.
- **Something that grows must branch at every size** (Please Do Not Breathe, 2026-12-25). A straight stem with short needles is a bottle brush. Side branches half as long as the stem, each
  with needles of its own, made it a tree of stone. Keep all of it out of the first 30 degrees round the way in.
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
- **Tricks for the eye work, because the player moves**: tiles that lean one way in one ring and the other way in the next (It Goes Round If You Come In), squares squeezed as
  if on a ball (It Is Perfectly Flat, Go and Feel It), crooked bricks in rings (They Are Only Circles). Two colours to a trick, the brightest contrast there is.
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
- **Go back to real caves** (batch 88, 2026-12-26): opal, a church cut down into rock, a cliff town, stromatolites, marble worn by a lake, a jungle under a fallen roof, a drowned passage. Real places
  that people travel to see fill the whole room with form, and need no face on the core. After sixty rooms with a joke in the middle these look the freshest of all.
- **Colour that changes as you fly** (It Is Only the Way You Are Standing): thin blades standing out from the wall in rows, each made of two leaves back to back in two colours. From the left the patch is
  one colour, from the right the other. Give every patch its own direction and leave a rough seam between them.
- **Stacks of rings** (They Did the Air): a cushion of 4 to 9 rings, narrow in the foot, is 80 prisms, and a hundred of them on the wall never look alike if the height and the banding vary.
- **The same small thing a thousand times** (a round tank of glass eyes, 2026-12-26, taken out again as a double of Ten Thousand Eyes and Nothing Yet): eleven hundred glass eyes in rows on the wall of a round tank, six plates to an eye. A test on the place (`lit`) turns
  one ring of them another colour, and that ring is the whole story.
- **Rows that lean one way and then the other** (Nobody Wrote It Down): nothing on the wall but thin slanting bars in bands, the slant turning over from band to band, with whole blocks in one colour. It is
  the cheapest wall there is and one of the best.
- **A bare rock wall is dull in one blue.** Give it a seam or two: a colour where a slow wave of the height passes a mark.
- **Bands that wobble together** (an agate, 2026-12-26): put a few eyes on the wall, give each a wobbly edge, draw the same edge again and again further out, and leave out every plate
  that is nearer to another eye. The bands then meet by themselves, like a map with hills on it.
- **Stirred paint** (He Drove Straight Through It, 2026-12-26): start from plain level layers, turn every place on the wall round a few centres before asking which layer it is in, and turn it more the nearer
  it is to the centre. Lay each plate along its layer. `stir` and `layer` in `straightthrough.py` are ten lines.
- **A yard of colour pits** (Hold This Under Your Nose, 2026-12-26): seventy round pits side by side, each with one colour low down in it and a pale rim, fill a whole wall with colour and still look tidy.
- **Rope that reads as rope** (It Has a Rude Name, 2026-12-26): three strands round one line, each a row of flat plates that lean with the twist, one team to a strand. A pitch of about eight times the radius looks right, and one rope five times round the cave makes the whole picture.
- **A cave made of a pile of one thing** (He Was Only Sweeping Up, 2026-12-26): five hundred rolled scrolls with their round ends showing, in bundles of one colour, are the whole wall. Set every third one back a little, so that the pile has shadows.
- **A living wall** (They Have Come for the Rest, 2026-12-26): each folded moth is two narrow plates that lean together and a small head, in level rows, and the few that are awake make bands of colour that run away behind the core.
- **A half moon hung from the wall** (They Are Only Cross for a Day): a half circle of bricks with three bands of colour, as tall as a third of the wall, reads as honeycomb from the way in. At two thirds of that size it was only a patch.
- **Cubes** (He Does Them Square): five plates make a neat cube, and stacks of three colours stay clear at any size.
- **Rings one under another** (There Is a Man in a Hole Outside the Bank): each thing under a street is a ring round the core at its own height, cut open on the side towards you. Tubes cut open like this show who is inside.
- **Look at the wall from the middle of a ring** (She Has Only Fallen Off Twice, 2026-12-26): a drum of upright planks with a rail and a crowd round its top reads at once, because the rail, the painted line and the floor are three rings that all point at the core.
- **Figures on a wall need a calm wall and a joined-up body** (They Were Only Putting In a Bench): on rough stones the people came apart. Level courses behind them, and a robe built of rows that touch, made each one read from across the cave.
- **Let something of the core reach right across** (What Is That and Can You Turn It Off): eight legs that bend from the core to the wall make the whole cave one animal, and give a flyer gates to go through.
- **One line that branches fills a wall better than many things** (It Came Out in the Vicar's Tea, 2026-12-26): green water that splits again and again, with a ring at every fork, takes the eye round the whole cave. The first try was half as wide and looked like string.
- **A thing strung across a cave wants to go all the way round** (Mr Pritchard Is Still on the Top Net): eleven square nets at every angle were a tangle. Three round ones, one under another, made floors to fly between.
- **Grow a wall by one rule** (It Was Gold When I Found It): one shape in two sizes, kept a set distance apart, covers a wall without a muddle, and the plain wall still shows between.
- **Boxes that meet in threes** (There Is Something in One of Them, 2026-12-26): spread points over a ball, take the edges between them (`SphericalVoronoi`) and stand one thin blade on every edge. Two thousand blades fill the whole wall with real boxes, coloured in big patches. `cracks` and `blades` in `inoneofthem.py` are thirty lines. One of the best walls so far.
- **One wall, two halves** (They Have Never Been Introduced, 2026-12-26): the same trumpet seventy times over, gold on one side of a wavy line and red on the other, with the line drawn in green and carried on across the core. The clearest first look of the week.
- **Folds, not layers** (It Is Coming, but Not Today, 2026-12-26): nine rolls of three plates each, on a line that goes up and down three and five times round the world, one colour to a roll and neutral gaps between. 1,700 prisms, and the whole cave moves. The best rock wall so far.
- **A net over the finds** (Do Not Sneeze on Square Nine, 2026-12-26): three rings of string and 22 cross pieces laid over jars that lie anyhow. The even lines make the untidy things under them look meant.
- **Rings of sound** (You Get Used to Stopping in the Middle of a, 2026-12-26): eight rings round the line of sight, each wider than the last, on an open sky. They need 330 prisms, they lead the eye to the core, and the whole cell is one shape.
- **A trumpet for a core** (You Get Used to Stopping in the Middle of a, 2026-12-26): level rings round the line of sight in four colours, tilted a little inwards, with two thick lips further out.
- **Rows of things with round ends that face the pilot** (The Angels Have Had Some of This): three rows of barrels, 60 in all, with the end of each one drawn as a ring and three bars. The ends run away on both sides like a street.
- **A crowd hanging from three wavy branches** (They Are Having an Argument About a Branch): 70 bats at 75 prisms each, one in eleven with both wings out. A dark sky behind and no wall.
- **A row that climbs** (Eight Hundred Horses and One Bucket, 2026-12-26): one ramp of 2.6 turns with an arch and a horse every few steps. The arches must be one bright colour. In the colour of the wall they were lost.
- **A ghost needs a colour** (There Used to Be a Door There): in neutral blue he was not there at all. Three folds in four in one colour, with rings of another for eyes.
- **Honeycomb in curved sheets** (There Are Bees in the General): six-sided cells 47 across, in eight tongue-shaped sheets round the core, neutral at the top and one team below, a gold plate in one cell in four. It costs 6,600 prisms, and the rest of the cell has to be small. A bronze face needs green in half of its plates or it is only a blue ball.
- **Prints in mud** (It Was the Best Puddle): a floor of plates with holes left where a big foot went, a ring of plates for its edge, rings of water in it, and little feet running to it from all sides.
- **Hills inside out** (They Hit It and It Rang, 2026-12-26): 27 stacks of four rings standing in from the wall, each stack in one colour, on a wall of small neutral plates. The best first picture of its batch, for 1,300 prisms.
- **Beams from wall to wall** (You Have Got Ten Minutes and a Suit Full of Ice, 2026-12-26): thirteen straight crystals with six flat sides and pointed ends, 60 to 96 wide, each from one wall to another and past the core at 560 or more. They cut the room into deep spaces with only 490 prisms.
- **Hang one thing up two hundred times** (Never Open One in Here, 2026-12-26): folded umbrellas on five rails of rock, each a hook and three thin leaves, in all sizes and with half of them neutral. Hanging things in rows on several levels fill the top of a cave without closing it, and a few open ones in the air show what they are.
- **Rings of stones that lean in** (Only for Eleven Minutes, drawn again on 2026-12-26): fifteen rings of flat stones, each a little smaller than the one below, with every stone sticking out by a different amount. Lying flat, they show their ends as a deep pattern of lines, and the roof closes by itself. 390 prisms.
- **Point at the player** (He Only Scratched His Nose): one arm with a finger that comes out towards the way in, and everybody else looking the same way. The first picture is a joke about you.
- **A rope round the core**: give the core a plain neutral coat. Gold on a gold coat was a muddle, and one bright rope over plain blue is a knot at once.
- **A map round the walls** (He Has Left That Bit Blank): a grid of flat plates, and one small function that says how far inside a coast each plate is. Raised plates for land in two colours, thin plates for sea, three stacked bars for a mountain. The first try had the land a third smaller and read as patches; land wants about half of the wall.
- **Flat walls that lean** (She Is the Only One Having a Good Holiday): a tent is two sloping sheets in broad stripes, and they must pass at least 130 units outside the core. The first try had them 20 outside it, and the cow had no room to be in.
- **Big bricks** (The Fourth Panel from the Left): lay the core in courses by hand, panes 40 thick and as long as a hand, each pushed out a little more or less than the next. It is 200 prisms in place of 1,400, and it is plainly a wall.
- **A crowd with nobody in it** (The Clothes Go Up and the Men Go Down): thirty empty suits of clothes on hooks, all turned to look at the way in. At one size and facing the middle they were scraps; at 1.25 to 1.75 the size, hung lower towards the wall and turned to the front, you can count the buttons.
- **An everyday thing, enormous and dead level** (Nobody Spilt Any Coffee): a cup turned on a lathe, that is rings of plates whose radius follows a curve, reads from anywhere, and a saucer under it gives the room its middle.
- **A heart, a leaf, a star for a core** (The Cat Went First): take the outline as points, fill it with a grid, and give each plate a height from how far it is from the edge. It is a cushion, front and back, and it is still at least 492 from the middle, so the core hides inside it.
- **A spiral shell** (Helix Desertorum, Egypt, Dead): colour the coat by an angle that grows with the root of the distance from the middle, leave a thin seam out, and lay one bright rod along it. With a foot under it and two eyes on stalks beside it, it is a snail from anywhere.
- **Flames, leaves or ribbons round the core** (The Beavers Carry Their Babies in Their Arms): rows of flat rods that start on the ball, sway as they climb and lift off it at the tip. The core shows between them, and the outline is no longer a ball.
- **Something coming through a wall** (It Was Only a Train on a Sheet): a flat sheet across the whole cell a little behind the middle, a torn hole in it with its edges bent towards you in another colour, and the core half way out. Lines on the floor that come straight at the way in do the rest.
- **A crowd of balloons** (He Had Only Wanted to Go Up about Thirty Feet): walk down a spiral of points, give each a ball, and take it only if it clears all the ones before it. Three distances let the later ones sit behind the first. The strings run round the core and meet under it, and that is what makes it a bunch.
- **A bell, a vase or a pot round the core** (They Sent the Bell to Siberia): write how far out the side is at nine heights, lay level courses to it, and lean every plate with the slope. Wide at the bottom, it is much bigger than the core and still clear of the way in. Keep the plates thin, or one colour outweighs the rest.
- **Real chain** (It Lurched at an Officer): each link an oval of ten small plates, and every second link turned a quarter. About 116 units from link to link. Three of them round a thing say prisoner before anybody reads a word. Leave them out where the padlock is.
- **A drum round the core** (Then They Hired a Band): a plain barrel in one colour, two hoops in another, and one rope in a zigzag in the third. Three things, three colours, and it can be read from the far wall. The best new shapes are this simple.
- **A cup round the core** (The Dog Found It): how far out the side is at twelve heights, wide at the rim, narrow at the stem, and wide again at the foot. Two handles outside of the ball say cup from any side.
- **Twice** (Please Do Not Tell the Ones Who Are Still Outside): a small class in the way of `plate` that puts every plate down a second time, upside down, under one level. Everything above still water is then under it as well, people too, for no work at all. A few broken rings lie exactly on the level. Put it a little below the way in, or it is only a line.
- **A thing far bigger than the core** (It Is Still Good, You Just Can Not See It): a stone wheel twice as wide as the ball, with the core showing in the hole. Its faces are rings of plates on a flat cone that just clears the ball, so nothing is lost. Paint only the side you see and leave the back and the rim plain, or one team outweighs the others.
- **A tilted disc round the core** (To Whoever Finds This, Hello from Everybody): rings of plates with the core as the label in the middle, leaned towards you so that you see its whole top. Small people standing on it all lean with it. The dark round it may stay almost empty, with one clear thing at a time.
- **A flower for a core** (You May Look but There Is Nothing to Smell): seven rings of petals, each petal a patch of plates that lifts at its root and lies down on the ring behind it, with a pale edge. The middle is a spiral of little gold studs. Every ring has another number of petals, so nothing lines up.
- **A cave that somebody has cut** (If You Speak Low the Whole Hill Hums): two posts and a beam, with a smaller pair inside them, is the whole alphabet. Three rings of them, one above the other, with the posts of each floor in a team of its own, and a roof whose rows step in, and it is a temple.
- **A sound** (If You Speak Low the Whole Hill Hums): thin broken rings round the core that get wider and paler as they come towards you, and a spiral on the core itself.
- **A football** (Somebody Had Brought a Ball): choose the panel by the largest of three axes, three strips to a panel, seams in a second team at least two plates wide, and laces that stand off it on the side you see first.
- **Broken plates** (He Had in Mind to Do Something Big): forty-six dinner plates on the core, each three rings of tiles in three teams, and no tile that would lie on the next plate.
- **Honeycomb** (There Was Honey Coming Out of the Light Switch): only three walls to a cell, the next cell has the other three. Hang it in curtains with a round bottom, some cells shut, some full, one in twelve with a face in it.
- **Parachutes** (They Had Gone About It the Quick Way): twelve strips of four plates in two teams, six strings, and an open box with a face in it, each one tilted its own way. Fifteen of them at different heights fill the air without hiding the core. Keep clouds away from above the core on the way in, or it is wearing a wig.
- **Knotted strings** (It Was All Written Down in Knots): two rings of thick rope with strings hanging from them in all the teams, and the knots always in another team than their string. A knot is a small ring for every turn.
- **A ball of string** (It Was All Written Down in Knots): five bands, each going round its own way, each a little further out than the one before.
- **A ball as a screw** (Nobody in the Hotel Noticed): a plain coat, and one ridge that goes round it seven and a half times from pole to pole, thirty units thick and in its own team. Four bars through the bottom of it, and a whole building standing on the top, which is seen because the building is narrower than the ball.
- **A tube cut open** (There Was Something in the Walking Sticks): leave out the third of the plates that faces the way in, put the joints in another team, and lay small things in rows inside.
- **A sound** (He Thought That It Was a Ship Firing Its Guns): seven rings round the core, each on its own slant, and each one wavy like a line on a chart, more in one half than in the other. Leave out the piece that would cross right in front of the way in.
- **Salt** (They Grew a Hedge Right across India): square plates in steps, three to a crystal, each crystal turned its own way, with small cubes on the shoulders of the big ones.
- **A heap of things** (They Would Not Pay for It so We Drove It In): throw each one down at random, but keep every one clear of all the others by its own length. A heap that touches is one lump.
- **A cloth over a ball** (The Bats Look after the Books): let its lower edge wander up and down, and tilt the plates to and fro near the edge for folds.
- **Icicles** in the rock's own colour are lost. Give most of them a team.
- **One long string** (One Long String Knows When the Sea Is Coming In): wheels above and below by turns, and a thin pale line laid over each and down to the next. It ties the whole room together.
- **Layers of rock** (At Twelve Kilometres It Went Soft): colour the wall by height plus a slow wave, and let one in three layers have a colour. The bands then sweep down both sides of the view and point at the core, which a plain level band does not.
- **A blue ball on a blue wall is lost**, also in a cave. The middle needs its own colour.
- **Stone straws**: three hundred thin rods of very different lengths, most short and a few very long, each with one drop of another colour on the end. They make a cave more than any wall does.
- **Curtains of stone**: eight narrow strips side by side that wave, longer towards the wall, striped across.
- **Pictures on a round wall**: a gold frame of four plates and six patches of two colours inside is enough for a picture. Four rows of thirteen fill a gallery, and one empty place is seen at once.
- **A curled wig** (Nobody Is to Open a Window): short open barrels, 96 long, two rows down each side and one row over the top, every second one in the wall's own blue.
- **Pleats**: seventy long thin plates laid out from the middle, every second one tipped the other way.
- **A handle, a halo or a crown behind the rim**: from the way in the front rim of a wide thing hides whatever stands behind it. The handle of a bucket had to go up to 1,080 at the middle before it showed at all.
- **Birch trees**: small pale rings up a pole with dark ticks at uneven heights, no wall behind them at all. Thirty of them are a forest and you can fly between any two.
- **A turban or any wound cloth** (It Was a Machine, and It Had a Cold): nine courses in two colours, each tilted the other way from the last, widest at the middle and standing out past the ears.
- **A shiny thing** (He Has Been Up There Since the Middle of June): plain blue plates, two thin pale bands that bend round it, one bright spot, and a dab of another colour low down on the far side. It needs its dish under it to be a lid and not a ball.
- **The skin of the core has a limit**: past about 2,500 plates of the usual size they touch along the middle, and the kit takes a whole band out of the face. Stay at 2,450.
- **A hole with something going on at the top** (He Has Buried the Cheese): dark plain walls below, a lit ring of small houses above, and the flames leaning in over the middle. Keep the top edge low, about 210 up, or the houses go out of the picture.
- **Points on a crown** (It Is Only the Head So Far): start them at the FRONT rim and lean them out like a fan. From the middle of the crown they stand behind its own front edge and nobody sees them.
- **A wall of drawers** is a grid with a knob and a label on each, one in eight pulled out, and a glass case here and there with something small in it. It is the most detail that a wall can have for four prisms a square.
- **Layers in a wall tell the time** (There Was a Letter R on the Ground): one thin row in another colour for each age, tiles, bricks, roots, and the way down through them is the story.
- **The hero is never the colour of the wall** (He Would Like to Know Who Did That Button Up): a blue penguin in a blue rock pool was lost; in cyan it is the first thing that you see, and nobody minds what colour penguins are.
- **A palace of one arch** (It Started When He Tripped Over It): an arch with a ledge and one of six stone animals in it, eighteen round and three high, never the same twice in a row. Keep the walls blue and let only the animals have a colour.
- **A wall of small round things** (It Started When He Tripped Over It): a rack forty wide and ten high, a ring and a bar, then two lamps and a bar, in turns, with a bundle of three coloured wires every fifth. It looks like a machine from any distance, for 1,500 prisms.
- **Rings of blocks that get smaller** (It Is Not Him, but It Is Very Like): a stone beehive is twenty rings, each block 58 thick, with the front left open and one long row of stones over the gap. It reads as a tomb before you have seen what is in it.
- **Sound you can see** (It Has Not Played That One Before): rings that grow as they come out of a hole. Only at the sides. In front of the core they turn everything into a muddle.
- **Curling petals** (It Grows from the Wrong End): a strip that turns tighter and tighter. The first draft was a muddle, with flowers in four colours on a rough wall. Then the core had the two warm colours to itself, the wall flowers had one cold one, and the wall was plain and smooth.
- **A spiral shell** (You Can Hear a Person if You Hold It Up): colour the coat by how far across the turn each pane is, run a ridge along the seam, stand knobs on the ridge and smaller and smaller rings on the point. Turn the mouth to the side, or it hides the spiral.
- **A dome** (One of the Angels Owes Him Money): rows of broad plates that lean in to the top, a rib every thirty degrees, and a chequered floor far below. Leave out the ribs that cross the way in, or they stand in front of the core like bars.
- **Hanging cloth** (She Puts a Peppermint in Every One): a parachute is four rings of fourteen thin plates in two colours and seven lines to one point. Fifty of them at four heights are 3,700 prisms, and the room is full and can still be flown through.
- **Things in stacks** (It Has Started Playing the Tune Again): give each one its own squash, tilt and depth from one hashed number, and leave some out of the upper rows. Straight rows of cars look like a car park.
- **A stage** (The Back Half of the Donkey Is Not Speaking to the Front): heavy curtains in folds on both sides of the way in, a painted wall behind, a ring of floor with a hole in it. The curtains frame the core from the first second.
- **Hanging things by the hundred** (The Cat Is Friends with the Ladder): four kinds of bunch, each with its own outline, on five beams and round the edge. Small drawers with one gold knob and one gold label make a whole wall for two plates more each.
- **Waves as walls** (It Only Wanted to Ask the Way): one surface that starts under the core and rises towards the rim, steeper all the time, with three crests round it. The player is at the bottom of a wave. A ship lying on its side on the slope tells how high it is.
- **Fish in rows by colour** (He Only Scratched His Nose): four plates and a two-pronged tail, six of a kind side by side on a sloping bed of ice. Two hundred of them read as a market.
- **A dust sheet** (There Is a Moth in the Bear): four rings of plates that lean in, plain, with two coloured feet below. What is hidden is funnier than what is shown, and it is cheap.
- **Rows of heads** (There Is Somebody Living in the Tall One): a plain oval, a cap of 22 thick plates and a few curls at each side. Fewer and larger is better: 51 small ones were 10,000 prisms and only looked busy.
- **Rows of cups want colour in them** (It Is Mostly in the Noise): two hundred plain cups were a grey step. A flat disc of tea in each, wider than the inside of the cup, made them cups.
- **A rack of rockets** (Please Put the Lid Back on the Blue): six plates and a stick, a hundred and ten of them in three rows, with the colours in bands of five.
- **Hops, and anything with scales** (He Is Only Resting His Eyes): five rings of 5, 6, 7, 6 and 4 leaning plates make a cone that reads at any size. Fifty of them are 1,500 prisms.
- **Rivets** (Everybody in Town Has Drunk This): nine rows of small gold blocks on large plain plates. The rows bend with the wall and show how round and how large the tank is.
- **A wall of one bent bone** (The Door Is a Tusk and So Is the Other Side of the Door): the same U drawn 240 times in nine rings, each ring moved by half. It locks like egg boxes and looks nothing like bricks. The roof is 22 tusks that lean in and cross over.
- **Bosses of dust** (That One Has Come Out with a Ring On): 60 half balls standing in from the wall, 90 to 150 across, plain neutral, with everything in colour in front of them.
- **Fruit in a spiral** (She Only Got On to Have a Look): a stem with five hands of seven, each finger two prisms at different tilts. It reads from 40 across upwards; at 24 it was grass.
- **One thin line round a plain wall** (The Lift Goes Down for Four Minutes): 230 prisms in one bright colour, up a bit and down a bit, on a wall with nothing else in that colour. The eye follows it without being asked.
- **Layers** (They Were Only Putting In a Lift): thin bright bands between thick neutral ones, and one kind of thing in each. The ribs of a ship all the way round are the best band of the five.
- **Seams in the wall** (They Walked Here for Six Thousand Years for the Blue): three wavy bands in the courses of the rock, in one colour, set back a little, with small gold flecks along them. No part of its own, 0 prisms more, and it carries the whole cell.
- **Curved furrows on a round face** (Nobody Has Told Him It Is Round): fourteen rods that turn as they go out, two colours in turn. A wheel, a millstone or a turbine reads at once, where the same pattern in small plates did not.
- **A wall of skulls in squares** (It Looks Just Like Water): six rows of nineteen, one plate and one short rod to a skull, a coloured square behind every other one, and the sky showing through the rest. Put it behind the core, as the thing to find.
- **A white bird on a blue wall has to be another colour** (The Swan Is Bigger Than He Is): the swan could not be seen until it was gold.
- **The inside of a hull** (He Will Want His Spoons): nine rows of planks with one gold nail to a plank. The rows of nails draw the whole shape, and one thing on a long chain at the side gives the size.
- **Cubes** (They Were All Rich Until Lunch): six faces of long plates, combed one way on one face and at right angles on the next, every other line neutral. Leave out the face towards the wall. The core can be a cube with half a side of 432.
- **Frills** (The Skirt Is Still Going): rows of plates round the core, each row pushed in and out by a sine and each plate leaning with it, one team to a row. The rows are offset, so the whole thing looks as if it is turning.
- **One wave through the whole wall** (The Last One Was a Raven, 2026-12-26): courses round the way in, with height and team both taken from `sin(2a + 8.5r)`. Two spiral arms run round the entire cell and the wall looks shaken. Colour by height, never by row.
- **Four fingers at once** (Hold Still, She Is Not Finished, 2026-12-26): one path, drawn as four rods side by side in one team, reads at once as a hand along a soft wall, and at 40 apart it is the strongest wall in any cave so far. Six of them in different teams go right round and meet behind the core. The same four lines make the face on the core.
- **A lit hole with one thing in it** (Nobody Has Ever Got Hungry Enough): seven round holes with a thick gold rim, one known thing in each, on a plain wall. The rims are what the eye finds from the way in.
- **Shelves packed with one plate each** (I Have Sent My Man Four Times): 300 letters of one plate with six small marks. The same shape over and over in one team with one in four in another is a wall of letters, and it costs little.
- **A wall made of boulders** (The Wind Goes Straight Through It, 2026-12-26): no courses at all. 60 rounded stones in six rows, each a ball with its corners pushed out (`sign(d) * abs(d) ** 0.72`), 90 plates a stone, neutral blue with one in five in a colour, small ones wedged between, and a bright sky in the gaps. `boulder()` in its file. 5,600 prisms, and it is the first cave wall with real depth.
- **A football** (It Went Behind the Drill): the 12 corners of an icosahedron and its 20 faces are the middles of the patches. Give each plate to the nearest one, leave a gap where two are as near, and turn it so that a dark patch faces the way in.
- **A pitch, a field or a carpet can bend with the bottom of the world**: 23 by 19 plates on a ball of radius 985, each lying flat on it.
- **A wall you can see out through** (They Got In When They Were Small): threads up, hoops across and one spiral ridge, with no rock behind them. The sky does the rest. Use a sky with something in it.
- **Tall jars in five rows on ledges** (He Only Threw a Stone): four or five rings each and a lid. A hundred of them cost 5,000 prisms and make a wall that is worth flying along.
- **A sewer is hoops on one line** (As Long as Two Buses): 22 hoops along the way in, every third one coloured, make the deepest first view of any cave so far.
- **Neutral blue wool on a blue wall is nothing** (How Did You Get Down There): the thing that the cave is about always wears a team colour.
- **Roots as levels** (It Is Only Weather): place a cage of roots ring by ring, by latitude. Roots grown freely run into the core or the wall and stop.
- **A trumpet** is four rings, each smaller and further back, and nine bent rods.
- **Scallops** (That Stripe Was the Shed): rows of half rings, each row lower and half a step along, with two colours by turns in every scallop and a colour pair picked by the scallop. Reads as wasp paper, scales or roof tiles.
- **One long animal instead of a ring** (She Forgot to Change for Winter): a stoat two thirds of the way round the room, crossing low in front of the way in, in the one colour that nothing else has.
- **A round pool in rings** (The Boy Nodded Off): rows of narrow tiles round the core, coloured by how far they are from the nearest floating thing, make ripples round every one of them.
- **A wall of ends** (A Mammoth Breathed That Last): two rings, one inside the other, make a tube seen from its end. Four hundred of them on racks look like a store, and one in eleven pulled out shows what they are.
- **An animal by the wall is cut off at the edge** (Mind the Snake on Your Way In): stand it level with the middle of the core or behind, and make it bigger.
- **Tide lines** (The Lake Was Here Yesterday): every fourth course of the rock tipped up and coloured makes rings that run away from you all round the cell.
- **Bands of living things** (Everybody Hold On to Something): four kinds of creature in four levels round the wall, each kind in one colour. It is a pattern first and a sea cave second, and both work.
- **Scoops** (It Gives Everything Back): share a wall out between a hundred places, sink the middle of each share and colour only the edges. Lay the plates in level courses and tip them only a little. With loose plates it looked like rubble.
- **A crop in rows** (You Can Hear It Growing): thin bent stalks in one colour with a small leaf in a second one, and plain walls.
- **The two halves that do not meet** (It Only Did It Once): draw everything once as a function of height or length, then add half a step on the one side and take half a step away on the other. Rock, road, fence and trees all break in the same place.
- **Rock in level courses, not at random angles.** Plates tipped every way look like rubble, and the picture in front of them is lost.
- **Rings from two sides that meet** (Say It to the Wall): colour the rings round one place on the wall in one team and round another place in a second team, and stop each where the other is nearer.
- **An animal in wall colour is lost.** The pony was only seen once it had a colour that nothing round it had.
- **Stars cut in a dome** (There Is No Hurry at All): leave a real hole in the wall round each star, so that it stands in the dark.
- **Loose tilted plates look like rubble when they are coloured.** Tilt plain rock as much as you like, and keep coloured plates nearly flat.
- **Holes with a rim make a wall** (Somebody Has to Go Down and Look): thirty round shafts in rings over the whole roof, each with one bright course at its mouth, need no other pattern.
- **Thorny stems** (She Did Ask Not to Be Woken): long plates for the stem and thorns at every other place are enough. Thorns everywhere hide the roses and cost four thousand prisms.
- **Puffed squares** (There Is Something Down at the Bottom): nine plates to a square, the middle one nearest and the edges leaning away, look soft.
- **A thing that floats in front of a wall picture must be drawn half way to the eye** to be seen from the way in: take the place on the wall and bring it closer
  (`lost` in `whathaseaten.py`). It looks twice the size and parts from the picture as soon as you move.
- **Combed colours, rims round pools, and sprays that fork** (Do Not Breathe on It Yet, In No Particular Hurry, It Is Not a Fern) all come from bending or growing one line on
  the flat sheet first and then rolling it up.
- **A cloth wants a wave, a border, a middle and a fringe** (It Is Not That Sort of Cushion). Flat tiles in seven by eleven, bent along a
  sine, read as a carpet at once, and sixteen of them going round is a crowd.
- **A tooth is an outline first.** Rounded bumps in many small plates read as fruit. Fewer, bigger plates, with the feet in the same team, read as a tooth.
- **A spiral on a lance is a solid cone with a thin ridge wound on it,** not a cone built out of slanted plates, which overlap and drop out.
- **Keep the front clear of long things.** A ribbon, a thread or a rope that goes right round the room will cross the player's first view of the face.
  Start it at one side of the front, take it round the back, and stop it at the other side.
- **Find the scarce team before you thin the others.** The team with the least prisms sets the size for all three, so a wall strap or the back of the
  core's coat in that team brings back more of the face than any other change.
- **Paintings on a cave wall are rows of letters** (It Has Got Six Legs). `mosaic` with `on_wall` hangs a picture written as text, and the rock yields to
  it. Bold beasts of twenty letters across read from the far side of the room; finer drawing does not.
- **One long thing can tie a cave together** (Nobody Shake Hands With It, That Is Not How Rainbows Work, 2026-12-25). A tongue, a rainbow or a scarf that
  comes in at the door, goes all the way round behind the core and ends at the joke gives the player a line to fly, and every view has a piece of it.
- **A shadow is a good character** (It Was Only His Shadow). Flat plates of one team on the wall, with eyes of another, read from everywhere and cost little.
- **A blade is flat and one colour** (Has Anybody Tried Turning It). A ring of narrow plates in two colours looked like a stick. Three wide plates abreast
  look like a sword.
- **Balance the teams with the back of the core.** The colour of the plates that the player sees last moves the volumes more than anything else does. Four
  cells went from the thinnest plates allowed to nearly full ones by giving the back half to the team that had least.
- **A pattern on the wall must line up from row to row** (It Is Meant to Sound Like That, 2026-12-25). Give every row a whole number of plates to each
  repeat, and colour by row and column. Colouring by angle leaves every stripe with a torn edge.
- **Lettering on the outside of a glass wall** is seen back to front from inside, and people see at once where they are (It Was Only Strawberry).
- **A row of the same picture gone wrong in different ways** (It Came Out Blurred, That One Moved) costs little and gives a reason to fly the whole wall.
- **Weather makes a good cave** (Only Moving the Furniture): soft balls for walls and no shell behind them let the sky in everywhere. Keep them away from
  the first camera, or it starts inside one.
- **Pale things may stay the colour of the wall** (He Does the Half Past As Well): a ghost in wall blue reads by its red eyes and mouth, its scalloped hem
  and its arms. The empty wall round it does the rest.
- **A net is knots and single sticks** (Called It): rods run from knot to knot lost 1,118 of 1,352 prisms where they met. One prism between each two
  knots, 46 shorter than the gap, loses none.
- **Hang the wall in rows** (One More Swing): fringe that leans in and overlaps, with one row in five coloured, reads as paper and leaves the middle
  of the room to the sweets.
- **Fold the wall** (Hold Still): rings of plates that step 60 units in and out make bellows, and a plain neutral wall becomes the room's own.
- **A coil is a cave** (Exact Change): one rod wound at half size 100 with a pitch of 104 is a tunnel you can see out of, for 180 prisms.
- **Lay a slanting fin in level courses** (Master Plan): slanting rods stacked by height sit closer than they look, and half of them were cut.
- **A cave can be a tube in the open** (One More Lap): bars for a wall let the whole sky in, and the enclosure is the run of pipe, half size 94,
  with a pane left out here and there so nobody is lost inside.
- **Build a rounded thing in even courses, never from scattered points** (Bath Night, Nearly Gold): a duck and a skull made of evenly spread
  points came out as rubble; the same shapes in courses read at once. `things.py` has `turned()` for anything off a wheel, `hull()` for a
  longer body, and `choose()` to place things clear of each other.
- **A file of small walkers does not rescue a busy maze** (Formicary, tried and dropped): forty ants among spiral floors only added clutter. Give a moving crowd one plain surface.
- **A ball with fins** (They Are Still Finding Them in the River): fourteen rows of plates that stand out from the ball and curve, dark near it and bright at the tip, and a door in the front with letters packed in it. The fins give it a shape from every side.
- **Two halves of a ball in two materials** (It Has Been a Very Good Year for the Spaghetti): leaves on the top half only, and long upright lines from the middle down past the bottom of the ball to the ground. Leaves over the whole of it hid the strands and it was only a blue ball.
- **A mark on a round face stands on the ball, not on a flat plate in front of it** (A Lot of Footprints). Put each stroke at a fixed distance from the middle (`W.unit(p) * 526`): laid flat, the marks near the rim sink into the coat and the kit removes them.
- **A core of rings on one rod** (He Had Only Gone to Hear Somebody Play the Glasses): nineteen hoops across the ball, every second one in a colour. It is the simplest way to say glass.
- **A crowd of things that leave in a curl** (They Remembered It for About a Day): seventy birds along one spiral that widens and climbs, the first ones beside the door and the last ones high up behind you. The eye runs along it and the story has a direction.
- **An eye made of rings beats an eye made of small plates** (a cat that came by tube). Two gold rings inside a cyan one, with a single tall pupil, read from the way in; sixty small plates in the same place looked like a rash.
- **Let the far wall be the thing** (a glass world that you walk into). Plates at 1,100 all round, each asked which country it is in, make a map the size of the cell, and the core is only the lamp. Nothing else gives such a feeling of being inside. Leave the way in open (direction z over 0.60).
- **Dimples are rings, not dots** (a golf ball on the moon). Three hundred small pale rings standing out, each with a cyan plate set deeper inside it, say golf ball at once; flat dots only said ball.
- **Bring the answer to the visitor's feet**. The sheet of paper comes off its drum toward the way in with one gold line drawn on it, so that the eye goes from the line to the pen, up the chain and round every wheel.
- **A row of the same thing falling is a sentence** (the bales, It Had Never Come from Up There Before). Six bales one under the other from the door of the aeroplane to the snow say who dropped what on whom, with no need for words.
- **Boughs that come up past the core on both sides** hold it like two hands. Draw them as rings along a smooth line, with the plates turned a little so that the bark twists, and leave the leaves outside so that whoever stands on the bough is seen against the sky.
- **A spiral has to be laid along itself** (the favourite, Ready, Steady, Slow). Plates scattered evenly over the core and coloured by a spiral formula look like spots. Lay them one after another along the winding instead, three rows to a turn with the groove in its own team, and the shell reads at once.
- **Put the player inside something and let the core look in** (Nobody Locks Their Car in Churchill; They Cannot Agree Whose Nose It Is). A frame near the way in, 600 to 800 out, a car window or the hood of a pram, fills the edges of the picture and makes the core huge, because everything else in the frame is the size you know. Hang the story on the frame: a mirror, a string of beads, a wiper, your own two feet at the bottom. It reads faster than any landscape round a core, and it is a cave.

- **Level courses that run away** (a dock's stone steps, a canyon's beds, the tide lines of an empty harbour) lead the eye to the core better than scattered plates. Leave the wall open within 0.55 to 0.6 of the way in, so that the camera does not start inside it.
- **Tilted plates by `W.fibonacci(620 to 760)`** make a rock cave quickly. Give each side of the cave its own team (green for spring, pale for winter), not a pattern.
- **No floor at all** under a ledge, with cloud lying at y -745 and a thin spire under the core, gives height at once.
