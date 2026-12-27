# Pictures, letters, numbers and patterns on a wall

Part of [CAVES.md](../CAVES.md). Each line was learned by drawing it wrong first; the name in brackets is the cave it came from, so
open that file in `Tools/Build/cell_kit/cells/` when you want the code. Add yours at the end, in this form.

- **Draw a picture from rows of letters, and leave its sky out** (Wet Paint, 2026-12-25): a nine by seven map of plates reads at
  once as a boat or a cat. A formula for hills and a sun with random gaps read as nothing, and the empty sky is the way through.
- **Draw the lines a thing is known by in a second colour** (Last Collection, 2026-12-25): an address in pale plates turned an
  envelope into a window. A plain sheet with the V of its flap in orange reads as a letter from across the cell.
- **Leave the stitching out** (In Here Somewhere): quilting reads better as dark gaps between panes, with a stud at the crossings, than as coloured lines.
- **A striped face is a map of letters** (One of Us Is Awake): a badger drawn as a ball with coloured sectors, then with stripes laid on it, was rubble
  both times. Seven columns by eight rows of plates on a slight curve read at once. A ball is right for a face with no pattern (the dormouse, the toad).
- **Unity is left-handed**: seen from the core, right is `np.cross(UP, d)` for a thing out at `d`. Letters laid the other way come out mirrored.
- **`things.mosaic` and `things.on_wall`** lay a picture from rows of letters on the wall, on the core or in the air, the right way round. `round_` brings
  its middle forward, so that fourteen pairs of faces (Two of Everything) are faces and not posters. Nine letters by eight is enough for any animal.
- **A picture on the wall is a mosaic, and it reads from anywhere** (Up a Bit, No, Left a Bit, 2026-12-25). Seven to twelve
  letters across at 44 to 52 units each, one team, `on_wall` at 1080. A shadow, a signature or a child's drawing costs forty prisms.
- **`picture(w, what, step)` in `things.py`** (batch 80, 2026-12-25) fills the wall with small squares from one function that says what is at x, y, and `near_line` gives how far a
  place is from a drawn line. With the two of them a new picture cave is about forty lines. Step 0.05 to 0.06 for letters and faces, 0.08 for anything else.
- **Then break the picture**: something real has to come out of it towards the player, or it is only wallpaper. The elephant's trunk with a teacup in it, the front of the train,
  three darts, the drops that run down the glass.
- **Flat things that everybody knows from the front make the best pictures**: a dartboard, a playing card, a carpet, one word out of a comic with the core for its O.
  Give the word one colour that nothing behind it has.
- **The game's camera shows about 1.25 to each side of the core and 0.7 up and down** from the way in, much less than the offline pictures do. Fit the picture into that with
  `zoom`, look at it with a field of view of 71, and leave the outside of the wall for things to find.
- **Crossing lines can be woven** (2026-12-25): the kit takes away a prism that cuts through an earlier one, so lines that cross get holes. Draw a
  curve so that it goes a little nearer while it runs out and a little further off while it runs back in, and it goes over and under itself like cane. One ring
  of loops is `middle + reach * cos(petals / turns * angle)`. Three of these at three depths fill a wall for 6,000 prisms.
- **Writing on a wall** (It Is Not Kevin): five letters of five spots each need spots of 0.04 at zoom 0.72 to stay inside the first look; a line struck through a word helps it read as a word.
- **"Up" need not be up** (They Started with the Roof): turn the building so that its roof faces the way in, and the first look is the famous picture from the air.
- **Sheets one behind another** (He Only Knows the Middles of Words, 2026-12-26): sixteen flat pages square to the way in, each with a round hole, make a tunnel that is clear from the first picture. Cut every line of print where the hole crosses it. Cost: about 6,400 of 9,700 prisms.
- **Stripes that all meet at one point, off to the side** (She Was Flat Ten Minutes Ago, 2026-12-26): 24 long stripes, every other one neutral, from a point high on the left to a mouth low on the right. The whole cell turns round that line, and it is the boldest wall of any cave. Put the meeting point where the way in can see it, never behind the core.
- **Stripes that lean** (It Has Been Holding That In, 2026-12-26): a shaft of level courses that rise and fall twice on the way round, every fourth one in a colour. From the way in they run to one point behind the core. No parts of its own, and the best first picture of the batch.
- **A picture woven into a wall** (Is There Room for One More Behind Here, 2026-12-26): bitmaps of 12 by 10, each dot two stitches by two, on a wall of 104 by 24 plates. One plate to a dot was too small to read. Three pictures, one to a side and one behind.
- **Dials** (They Had One Bar of Chocolate): a ring, a flat face and one long needle in another colour. A hundred of them on a golden spiral over the inside of a ball, with switches and small wheels between, look like a machine at any distance. 2,600 prisms.
- **Books** (The Last Page Is About Him): one plate to a book, with its width, its height and its colour from two hashed numbers, some leaning and some lying flat, and two gold bands on the wider ones. 330 books are 1,500 prisms, and it is the richest wall for the price.
- **Letters** (W Hav Run Out of That On): a five by seven alphabet, drawn as bars: first every upright of three or more squares, then what is left as level strokes. A letter costs five to eight prisms and not fifteen, so 120 of them cover the walls for 900.
- **Come in through something** (They Keep It Right with Pennies): the clock face at the front has no glass in it, so its two gold rings and its numbers stand all round the picture from the way in, and the core sits in the middle of them. Two more faces, one on each side, show what it is. The first draft had the faces at the corners, where you only saw their edges.
- **A flat dial on the front of a ball** (It Knew When the Games Were On): one ring 352 out with 56 teeth on it, a ring of marks, four little toothed wheels and two pointers, all flat at 500 to 570 in front of the core. It makes the core a machine, and nothing behind it needs explaining.
- **Half full** (It Is on the Top Shelf, Behind the Vinegar): gold below a wavy blue line and thin pale stripes above it make a ball a flask with something in it. A neck, a stopper and thirty bubbles finish it.
- **A fiddle round the core** (You Do Not Hear It, You Feel It in the Chair): a table of how far out the side is at thirteen heights gives the outline, the waist stays outside the core, and the front is one flat face in one colour with nothing on it but the holes, the bridge, the strings and the bow. Squash the body till the neck is in the picture.
- **Pictures on a rough roof** (Papa, Look, Oxen): one function that says which team, if any, a point of a flat square is, then small plates laid along the wall wherever it answers. Fifteen big bison cost under two thousand prisms and stay sharp from the way in. Give half of them a turn and a run.
- **Writing nobody can read** (The Pictures Are Good, Though): five small signs made of one to six thin plates, laid in rows on tall pages with uneven gaps. It reads as handwriting from far away and holds up close. A whole wall of it costs about four thousand prisms, so keep the rest of the cell light.
- **A page on a wall** (You Can Still Read the Walls If You Have Time): one big headline row, three columns of thin lines with every fourth line short, and one square picture that takes the place of the top of a column. It reads as a newspaper from the way in, with no letters at all.
- **Real letters and numbers** (It Was Lighter Than the Others; Somebody Rang and We Were Out): `write_()` turns a five by seven dot letter into level strokes, one plate for each run of dots. +x is on the LEFT of the picture, so the text must run along n x up, not up x n, or it is back to front. One dot is 15 units or more on the core. Leave a clear dot between letters. Under them goes one dark plain coat of another colour.
- **A name of more than 60 letters** cannot be flown from a link, and the flight says that it never started. Count them.
- **Everything looking at the core** (Very Good Cameras and Nobody Has Been Back for Them): a ring of things that all point at the middle leads the eye there from anywhere in the cell. Make them half as big again as seems right, since small things on the ground fall below the picture.
- **Letters over things** (If You Poke One Here the Other One Jumps in America): gold, on sticks above the clutter, thirteen units to a dot. Among the bowls in violet they were lost.
- **A pattern on a wall with the core as the biggest piece of it** (The Wallpaper Was a Door): the flowers on the paper are small copies of the flower in the middle, in the same two teams.
- **No ground at all** (They Had Been Bolted In from the Outside): the core hangs on a rope in the black, and the animals stand round it at every height, each one a clear shape seen from the side with something round and something long among them. Nothing is lost, because there is nothing behind them. It is the easiest good picture there is.
- **A sign that has lost its letters** (He Did Not Like to Tell the Police): the board must lie across its own normal. If the board runs along X and the normal leans, then the letters sink into it at one end, and they are taken away.
- **Words that nobody can read** (The Last Person Who Could Speak It Was a Parrot): six made-up letters out of two or three bars each, seven to a word, one team to a word, in a spiral that starts at the mouth. They look like writing at once and like no writing there is.
- **Letters the wrong way round** (Every Letter Has to Be Backwards): write them with the face turned inwards and they come out as a mirror would show them. Ninety metal blocks, each its own height, and one letter on each.
- **Washing lines of pages** (Every Letter Has to Be Backwards): four rings of thin gold line and a sheet every few steps, each turned a little, with rows of print in one team and one big letter in another.
- **Buildings on both sides of the picture** (The Postman Went Over the Roofs): give every building side walls as well as a front. Seen from the way in, a front that faces the core is only a thin line.
- **A cocoon** (There Was Something in the Walking Sticks): fifty-eight whole circles of thread in four layers, all tipped near the same way, so that it looks wound and not woven.
- **Writing as a core** (It Said the Same Thing Three Times): one dark ball with three wide bands on it, each band one kind of mark in one team. Seen from the way in the bands do the work, and close up the marks do.
- **Books as a core** (The Camels Had to Walk in Alphabetical Order): rows of backs, every one its own width and height, a few pulled out, and two thin bands across the wider ones.
- **A road sign as the core** (The Whole Country Changed Sides on a Sunday): a plain dark face with a rim, one big letter and one arrow in two teams. It is read before anything else.
- **A picture on the core** (He Only Meant to Paint the One Wall): write it as rows of letters, one letter to a tile, and leave a plain ring round it before the stripes begin. A bird out of curves was a smudge, a bird out of rows of letters was a bird.
- **A dial** (It Was Dry When They Made It): one plain bright team for the face, a star in a second, the needle standing up off it. The first one was pale on pale and nobody could have read it.
- **Tall separate pages** make a better wall than a round one: each is bent a little across and curls over at the top, and the dark shows between them.
- **A picture on the core** has to leave a wide edge of plain ground round it, and its horn and its outline have to stand up off the skin. The first one filled the ball and was only a purple ball.
- **Shaggy** (The Emus Won): long thin plates combed down and out from a parting, turned by a random bit, in one colour with a few odd ones. How high a head may stand: at the middle of the cell about 1,000 up is still in the picture, but at 500 nearer the way in only 600.
- **Pigeonholes** (She Weighed Less Than Fifty Pounds, So That Was All Right): a grid of thin orange boards down both sides of a tube, a few pale letters in most of the holes.
- **Numbers on blocks** in seven strokes cost about fifteen prisms each, and they tell the whole story of a thing that was taken apart. Work out which side is right as it is read, and look at one in the picture before you make eighty.
- **A dial needs a pale face** (It Was Five Seconds Out): put the pattern in one colour, the numbers in a second and the hands in a third, and leave the rest of the face the colour of the wall inside two bright rings.
- **Write on the core** (the soap): four letters in lines 34 wide, inside an oval of gold, read from the way in. At 44 wide they ran together.
- **One big plain sign in front of the core** (the same cell): a letter e as wide as the core, in one bright colour, with the face behind its bar. It reads from the rim in one look.
- **A picture woven into a cloth** (They Are Still Going to Want a Veil): a bitmap of sixteen by ten letters, filled plates where it is drawn and one thin slanting plate to a square everywhere else. The net stays see-through and the swan does not.
- **Something big held in front of the core, to one side** (the needle, the spoon): it gives the first picture a near thing, a middle thing and a far thing.
- **A striped roof** (It Goes Up Round the Elephant): seven rings of 48 plates from a small ring at the top to a wide edge, in stripes three plates wide, one in two neutral. 310 prisms, and it fills the whole top of the first picture.
- **One letter** (It Is Supposed to Be the Wrong Way Round): a single letter on a plain core, 46 thick, reads from anywhere.
- **A sign everybody can read** (The Cello Has Its Own Boat): a dot under an arch, 0.8 radians wide, on a plain core. Music signs, arrows and punctuation are as strong as a face and nobody else is using them.
- **Do not place things with two number series that add up to one**: 0.618 for the angle and 0.382 for the distance put every stone on the same few lines. Use 0.618 and 0.755.
- **Curves in a picture are drawn along the curve, not in squares** (There Was a Sign): `line()` lays long plates end to end the way the line goes. A thumb print in squares is noise; in lines it is a thumb print.
- **Little figures from letters** (Nobody Has Told Him How It Ends): write a horse as thirteen rows of text, one letter to a stitch, and use it nine times in three sets of colours.
- **The same small picture in every window** (There Are Four Thousand of Him): fifteen plates make a man in a jumper if he is drawn forty times. Repeating makes a small thing readable.
- **What is drawn on a wall picture must sit inside 1.7 across and 0.95 up at zoom 0.7.** Corners of a page are the first thing to be cut off, so bring the corner drawings in.
- **Strokes of a letter that cross need two depths as well** (the X and V in `tenpasttwoagain.py`).
- **What could not be read, so do not try it again:** five wallpapers torn back one under another. Small patterns next to small patterns are only noise.
- **Everybody who matters goes in the first picture.** Seen from the way in, a ring of people round the middle is two people: the others are behind
  the core or beside the camera. Put them left, right, and low on both sides.
- **Letters are cheap and read from anywhere, but left and right are swapped here.** On a face that looks along n, a line of writing runs along `cross(n, up)`, not
  `cross(up, n)`; draw an E and an N first and look (There Is a Good Seam of E). Give the sides of a letter another colour, and it is a solid thing.
- **Whole forms take one team.** Curtains striped with neutral blue fell to pieces against the blue wall, and so did tunnels lined in it. In one colour
  from end to end, with a thin trim, the same prisms became curtains and tunnels.
- **Never pick sizes with the golden ratio on points from `W.fibonacci`.** The two agree with each other, and everything big lands on one side of the
  room. Use a hash of the number instead.
- **Ask what will not fit before writing.** A ball set into the core loses the part inside it. If more than a quarter of a part goes, `cell.py write`
  refuses the cell, unless the part is named in CUT.
- **The same thing in every hole, and one that is not** (Still Nothing). Twenty-three holes with one head each are a pattern, and the odd one out is a joke
  that the player finds alone.
- **A sound can be a thing** (The Last Word, 2026-12-25): one word in block letters, laid round the wall six times and a size smaller each time, is an echo
  that everybody can read. Start it at the door, where it was said.
- **Scatter with two numbers that have nothing to do with each other.** A height from `k * 0.618` and a bearing from `k * 2.4` are the same golden angle, so
  the stalagmites stood in spiral queues. `(k * 0.7549) % 1` and `math.tau * k * 0.5698` scatter evenly.
- **Stripes on the core want to be narrow**: with six panels round the beach ball only one colour showed at a time; with twelve there are always two.
- **A picture on a wall can be pixels**: 28 by 16 panes drew a monster holding a tram, legible from across the hall. Write it as rows of letters.
- **Writing needs something plain behind it**: chalk against the open sky was lost in the glare. On the wall, in strokes 34 wide, it reads.
- **Soft is many thin rods, leaning one way** (Windows Up): 25 courses of 11 rods, each tipped half a turn off straight out, read as a spinning
  brush. Colour them in stripes that wind round it, never at random.
- **A picture made of tiles** reads at 52 units a tile on the far wall, one colour to a thing, and the text map in the cell file is easy to redraw.
- **Letters as a core** (You Take the Ones That Are Going Your Way): cards in three coats, each lying crooked, nearly all of them in the pale team, with a flap, a few lines or a small picture on each. String round it twice makes it a bundle.
- **Numbers on tiles** (Bed on the Second and Up on the Fourteenth): three small squares wide and five high reads from far away, and thin edges round the tile hold it together. Numbers and letters go from cross(n, up), or they come out as in a mirror.
- **Digits as strokes that never cross** (Everything in London Came to Number Fifty-Four): the kit takes away the second of two prisms that share a place, so a 4 made of crossing strokes loses half of itself. End every stroke where the next begins.
- **A checked cloth** (She Took One Bag and Somebody Else Went the Other Way): squares in two teams and the neutral one, where both stripes, one stripe or no stripe cross. Buttons and a collar make it a coat.
- **A portrait in squares** (Everybody Who Saw It Said That It Was an Engraving): twenty by twenty-one squares on the front of the ball, a letter for each in the file, four teams. Leave a ring of plain ground round the face, or the hair is cut off by the edge.
- **A picture made of squares on the core** (They Buried Them at Night): write the picture as rows of letters, one letter to a team, and set each square at a fixed distance from the middle. Twenty-two by fifteen squares read at once, in a rounded frame of one colour. It suits screens, stamps, cross-stitch and knitting.
- **A tree for a core**: leaves all over the ball, a short wide trunk that stands in FRONT of the ball and below it, boughs that start at the top of the trunk and spread up over the leaves, and clumps of leaves round the outline so that it is not a circle. Without the clumps it is a ball with stripes.
