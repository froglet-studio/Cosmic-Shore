# Choosing a subject, and the first look from the way in

Part of [CAVES.md](../CAVES.md). Each line was learned by drawing it wrong first; the name in brackets is the cave it came from, so
open that file in `Tools/Build/cell_kit/cells/` when you want the code. Add yours at the end, in this form.

- **Do not reuse the last cave's cast** (2026-12-26): 235 caves had been given the same four plants and creatures, because each new file was started from the one before. They were cast again from the whole roster, each by what the place is (dry, damp, sea, garden, wood, ice), with a nucleus, wall, motes and sky to suit. `cell.py casts` lists the cells that share a cast: read it before every pull request. Plants with a tall form want `scale` 0.4 to 0.6 in a cave, or one of them hides the core.
- Plants beside panes 50 units wide need a scale of 1.4 to 2.4.
- Keep a way in and out as a lane (`Q.lane(STARTS)`), not as a hole cut afterwards. Starts are picked nearest 700 from the middle, so a lane
  cleared beyond 1000 never beats one at 400.
- **Bulky small pieces come back as flat chips** when their team has the most volume, because the kit thins the heaviest team. Thicken the other
  teams' panes and they return.
- **Find the pictures by search, not by hand:** `python3 Tools/Build/cell_kit/views.py <key> <LIST> [height back aim]` tries 24 bearings
  round each thing in the list and counts the prisms in the way. Cameras turned by guess had something in front of them in half of the first
  pictures of Packed for Ever.
- **The wall itself can be the subject** (Stay Lit, 2026-12-25): a face cut in the wall, seen from inside with the sky behind it, reads
  further off than anything that stands in the room. `things.polygon` cuts any outline; leave twice the width you think a notch needs.
- **Let one thing be half way in** (The Wrong Chimney, 2026-12-25): legs that come through a hole in the wall tell a story no whole figure does,
  and the hole shows the sky behind them. Long danger beams between two lamps (After Hours) read from anywhere; give every beam its own two lamps.
- **Use the weightlessness** (Still Falling, 2026-12-25): household things turned every way and hung at four heights fill the middle of a room better
  than anything standing on the floor, and one shelf wound round the wall ties them together. Two big round windows side by side read as eyes
  from inside (Behind the Eyes); with half the dials and cables taken out they read from every start.
- **Tell the whole story in one opening** (A Lighter Touch, 2026-12-25): a hat, the sky behind it and a slab coming down say more than the rest of the
  room. Put the one thing that matters in the gap where the light comes in.
- **A moment, not a place** (Stand Back, 2026-12-25): popcorn drawn as four balls round a gold middle reads at any size, so the same shape fills the
  pan, the air and the floor. Leave some seeds unpopped among them: they carry the third colour and say what is about to happen.
- **Things stuck on the core make a clear outline** (It Started Quite Small, 2026-12-25): stand them round the core's edge as seen from the main view, turned
  to face the pilot. The same things scattered over the core, facing up, could not be read at all.
- **Check the height of anything that stands on a rim**: at 850 out, nothing above 810 fits inside the cell, and ears and tails go first, silently.
- **Keep the first sight line clear before anything else** (Everything Falls Through): two piles in the middle of the front turned a good pier into a thicket.
  Moving four piles to the corners was the whole repair. A ball in wedges shows them only when its pole is turned to the first camera.
- **Arms start at the shoulder on their own side** (Up a Bit, 2026-12-25): an arm that starts on the far side of the core runs straight through it and is
  refused. Start it at `W.unit(X * e * 0.95 + front * 0.42 - UP * 0.22) * 500`, bend it at an elbow well outside, and bring the hand back in front.
- **Tell a well-known story from the other side** (She Only Said Hello, All the Better, 2026-12-25): the gorgon is lonely and the wolf is out of its depth. The
  people come first and everybody knows the place already, so the first picture needs no explaining.
- **Keep thick things out of the first look** (One of These Is the Fridge, 2026-12-25): sixteen cables wind round the core, and every one of them is bent out of a cone round the way
  in, so that the face is clear and the tangle frames it. Without that the first thing you see is the side of a cable.
- **Cast and dress every cell for itself, in the file, before the first look.** 235 caves had been started from one another and shared four creatures and one set of parts; it took a pass over all of
  them to put right. `cell.py casts <key>` tells you.
- **When the joke sits on top of the core** (It Will Hatch When It Is Ready): the top of the picture cuts it off. Make the core itself the animal, and put what it sits on round the bottom.
- **Search a subject by its story** before drawing it: five caves in one batch turned out to be doubles because only the proper name was searched ("ice house", and not "straw" and "August"; "glow worm", and not "glow-worm").
- **Nothing big right beside the way in** (Everybody Move Up One): seven chicks spread evenly put two of them in your face. Leave a third of the ring open at the front.
- **A thing that is half finished** (Nobody Had Ever Seen the Back of It): draw the top of the core solid and the rest as thin lines, with one bright bar between them. It says that something is still arriving, and it needs no words.
- **The way in down a tube** (Mind Your Head, My Lord Bishop): rings of plates round the line of sight, a hoop of colour at every second join, and the core hanging in the middle like the end of a corridor. It has more depth than any round room, for very few prisms.
- **Lines across a ball** (She Could Do Three Stars a Minute): cut the core into fifty-four slices, leave out the slices where a line goes, and stand the lines a little proud in the darkest colour. Thick and thin, at uneven distances, or it is a beach ball.
- **An aeroplane** (I Must Have Gone the Wrong Way, He Said): bank it, so that you see it from above. Flying level across the view, its near wing comes straight at you and hides the rest. Give it a colour that the ground under it has not got.
- **A whole country from the air** (They Bought All the Curtain Material in Three Towns): lay the fields on the inside of the bottom of the cell, like a bowl, and stand small woods, villages and a fence on it. It bends up round you as the ground does from a balloon. Cheap too: under two thousand prisms for the whole cell.
- **A drill** (The Whole Lake Went Down a Hole the Size of a Dinner Plate): three cones of teeth that lean together, one team each, the front one gold.
- **What is under the grass** (Nobody Had Thought of Looking Further Down): put the ground line above the middle, so that the known half of everything is up there and small, and the half that nobody knows is as tall as the cell.
- **A note** (The Next Note Is in August): a ball with a leaning hollow drawn in it by an ellipse, gold outside, violet edge, pale inside.
- **A coal** (The Road Is Warm in Winter): seventy-four lumps in violet that stand off a ball of gold, with the gold showing in every crack. The same trick makes lava, glowing embers or a cracked glaze.
- **A ball of tins** (Five Thousand People Bring Everybody's Lunch): a hundred and eighteen big ones, not two hundred and sixty small ones, and the lid in one team with a pale mark. Small ones ran together into a speckle.
- **Things that all point away from the middle** (All of the Trees Were Lying Down and Pointing): two hundred and more trees lying flat on a ground that rises towards the edge, each one laid along its own direction from the middle. From the way in they make one great star, and the core is what made it.
- **A chain on a ball** (It Has Been Saying Its Prayers since 1560): one line that winds round it seven times, in short links that lean left and right by turns.
- **A dull sun** (It Rained All June and So She Wrote a Monster): spots in the pale team on it, and long thin bars of dust standing a little off in front, thinner at both ends.
- **A hedge** (They Grew a Hedge Right across India): two rough sides and a top in one team, thorns standing out of it in another, and a gap with a gate at the front so that the inside is seen.
- **A house that is the story** (The Whole House Went Round after the Sun): it goes in FRONT of the core and below it, small enough that its tower just touches the lower edge. Behind the core nobody sees it at all.
- **Something going up behind the core** must also lean over it towards the way in, or the core hides it.
- **A coin that leans** (They Said That a Quarter of a Mile Was Plenty): put it low and well forward, tipped back to face the way in. At the height of the core its near edge went into the core.
- **Furniture made of sticks** (They Said That a Quarter of a Mile Was Plenty): a panel is seven sticks side by side with every third one in a second team.
- **One bright side is enough**: when a big box is all one colour that colour outweighs the rest. Paint the front only, and leave the sides and the back in the plain blue.
- **A canopy** seen from below: thirteen branches with a flat puff of leaves at two places on each, and nothing between them, so the sky shows.
- **One soft thing that pretends to be hard** (Do Not Lean on the Tank): seams, a stopper, a patch, and a gun that droops.
- **What is behind the core is hidden**: from the way in, a thing shows only if it stands more than 0.62 of its distance to the side. The giants went from the back to the sides.
- **One bright line on a plain ball**: the wire in the bulb is a single gold line 40 wide with a thin violet one on it, and it reads from the way in better than any face.
- **A patchwork needs seams**: patches 0.42 across with a plain blue line between, three colours in turn. Without the seams it is a rash.
- **Things above a floor that you look up at are hidden by that floor** (That Is Where They All Fall Through): keep the floor just over eye height, cut its front away, and turn the two nearest horses side on. Nothing up there may be blue, because the sky is.
- **A mesh** (The Horse Is Two Halves of a Coconut): every other pane left out, in front only, and bars over it.
- **People at the way in** need to be 450 tall to be seen at all.
- **A long neck** (They Are Only Swans in the Daytime): take it out to the side of the core and back over the top. In front of the core it hides its own head, because the way in only sees 0.7 up.
- **Many small heads**: panes as long as three quarters of the radius. The first draft was 12,300 prisms, and the second 7,400, and from the rim they are the same.
- **Foam and froth**: about thirty balls with panes as long as half of the ball. Small panes cost three times as much and look the same.
- **Search with the finished story, before the first plate** (2026-12-26): a Roman bath was searched for as "steam, a mosaic, senators in towels", which was free. The story that was then written had a goddess and letters about gloves in it, and that cave was there already. Write the name and the whole story first, search with that, and only then draw.
- **Search for the thing by what it is made of and by what it is for** (2026-12-26): a palace of ice was drawn, and then taken out, because a hotel made of the river was there already, with the same pillars, swan and bed. The search had asked for "ice palace", and the older cell says "hotel" and "river". Ask for the house, the inn, the hall and the shop as well, and for ice, snow and water.
- **A double can be a better version** (the same day): a new drawing turned out to be a cave that we already had. The two were laid side by side, and the better inside went into the older cell, which kept its name and its story. The other one was thrown away.
- **Search with the whole story, not with its name** (2026-12-26): "the inside of a piggy bank" found nothing over 0.18, and a cave of a china pig was there all the time. Give `near` three full sentences with every thing that will be in the room, then search the files for each plain noun and its other names (piggy, money box, china pig), and read the answers before drawing.
- **A keyboard is a grin** (Everybody Has Got Hold of a Corner): 26 tall white keys bent round the core with a gold lip above and below, and two candles for eyes.
- **Rails on viaducts** (The Ten Fifteen Is Late Because of the Cat): one path for each level, and everything (sleepers, arches, trains, houses) asks the same path where it is.
- **Ribs across the way in, one behind another** (Nobody Was Supposed to See This Bit): nine oak arches 200 apart, two colours in turn, with bent braces inside them. The eye goes straight down it.
- **Leave a gap in every shelf at the way in** (Nobody Has Found the Other Side): a ledge that runs the whole way round at eye level fills the first picture. Skip the part where the sine of the angle is over 0.72.
- **One of our own can be the double** (2026-12-26): a seal on a secret beach was drawn and then taken out, because I Left Him Right Here already has the beach, the pups and the whiskered face. The search gave it only 0.15. Read the first three answers whatever they score.
- **Put something in front of the core as well as behind it** (They All Went on the Same Log): one log over the middle of the cell looked small and far off. A second one, nearer the way in, doubled it.
- **Something to find** (They All Went on the Same Log): one small gold thing in one box, and a text that says so.
- **Open a buried thing towards the way in** (You Are the Only One Who Fits): jars cut open towards the core showed a pilot at the door only their backs. The ground is cut away at the front, and each jar opens on the side that it is seen from.
- **Shelves that run away from the way in** (They Think That It Is Tuesday): five tiers down both sides, all pointing at the core, with one thin line of colour along each. It is the quickest way to make a long room.
- **A thing that is the same thing in five sizes** (You Do Not Know Until You Hit It): bells near, far, high and low, each in one team colour with bands of another, need no other scenery.
- **Turn an animal a quarter away from the way in** (You Have to Squint): a camel seen from the front is a heap, and the same camel from the side is a camel.
- **Things riding on lines** (It Breathed In and Had My Hat): draw the lines of wind first, then set hats, leaves or fish along the same lines, and they look as if they move.
- **Search for the plural.** "Snow globe" with a word end after it does not find "Snow Globes".
- **Search your own drafts too.** A cave that is drawn and not yet committed is in no branch: dominoes were drawn twice in one evening.
- **Do not paint small things in the core's own team.** The core's coat holds so much of that colour that everything else in it is thinned to a
  fifth. Change the small things to the two other teams, or put one band of the scarce team round the core.
- **Before a subject is drawn, say its story in one sentence and search for each noun in it.** A cave of people watching shadows was made twice, two
  days apart, under names with nothing in common.
- **What stands behind the core is hidden behind the core.** From the way in it covers 25 degrees up. A window meant to be seen over it has to hang from the
  roof, well forward, and tilt.
- **Search for a subject by its plain words, and read every line that comes back.** A pinata had been made already as "a paper donkey", and a cave of stone
  lace as "sandstone the wind has eaten". Both were drawn a second time before anybody noticed.
- **Turn a room to face the way in.** A row of rooms cut straight into the wall is seen edge on from the start. Mixing about 0.75 of the front into the
  way each one opens shows what is inside, and nobody notices the turn.
- **A key is a file name.** `ls cells/<key>.py` before drawing: a new cell with an old cell's key would have been written over it.
- **Look a subject up by what its text would say** (2026-12-25). A gorgon, a cyclops and a crypt of vampires were all drawn a second time, because the
  first ones never use the word in the name. Search the descriptions for the props and the event (a mirror, sheep, a lid), and read every hit.
- **Tell a well-known story from the other side** (Can We Keep Her, Has Anybody Tried Turning It, He Had Only Ever Done Rats, 2026-12-25). The bears, the
  stone and the piper each have a view of it. The player knows the scene at once, so the drawing only has to carry the joke.
- **Lay a bed side on.** Seen from the foot or the head it is only a board. Side on, with the sleeper's head on a pale pillow, it reads from across the cell.
- **Search for the plural and the plain word too.** Nesting dolls were drawn a third time, because the search was for one nested doll.
- **Search the other threads' newest branches again on the day you draw**, not from this morning's copy. A ghost train and a crypt were both drawn
  twice within hours of each other. The crypt became a cave of bats before it was built (Is Anybody Else Awake).
- **Look a subject up by what is in it, too.** A picture house was drawn twice, and a pinata too, because only names and first lines were searched. Search the
  whole DESCRIPTION of every cell, on every open branch, for each thing the new one holds.
- **Inside a loop, never write `w = Big(w, c, k)`**: each pass is larger than the last. Two thirds of the shirts in the suitcase fell outside the
  cell. Keep the cell under another name. `write` named the part that was lost, which is how it was found.
- **A cheese** (It Was Four Feet Wide and Everybody Was Asked): one bright face, holes with a dark back in another team set further in, and a wedge cut out at the bottom.
- **A hole in the core that means something** (Bed on the Second and Up on the Fourteenth): leave the front out, line the edge with torn bits in a bright team, and put another team inside.
- **A line that divides a place**: colour the whole of each side in its own team and let the line be a third colour. With every other tile in the neutral team nobody could see that there were two sides.
- **Crumpled paper** (By Half Past Three the Bottom Had Gone Soft): give each piece of the coat the facing of the nearest of seventy random directions, and push each of those patches in or out a little. The ball gets creases and flat sides.
- **Something falling all over the sky** (It Was Either Mutton or It Was Venison): two hundred flakes in one team, small ones far away and a few big ones near, and a clear space kept in front of the way in. The place has weather before you know what it is.
- **Pine trees** (The Cow Had Been Up a Ladder): a straight trunk and flat boughs to the left and right of it by turns, shorter towards the top. Seven or eight boughs are plenty.
- **The same word twice** (They Had Made the Town Up): the name on the core and again on something small below. The eye goes from one to the other and the story is told.
- **A small thing made large** (There Was Going to Be a Lamp Post): the core is the smallest thing in the story, and everything that is large in the world goes round it as traffic. Flowers on the front half turn a ball into a garden; on the top half only, nobody sees them.
- **Half of something** (You Could Keep It If You Paid): a beard on one side only, with the scissors at the line, says in one look what has just happened and what is about to.
- **Leave the walls low where the story is thin lines** (a spider's web). The same blue behind a blue web hides it; with the lockers only up to the knee, the web stands against the dark sky and both halves can be compared.
- **Two walls that lean away from the way in** (the gorge, The Bridge Began with a Boy of Fifteen). Cliffs of long loose slabs on the left and right, with the floor far below between them, make the deepest room of all the caves, and leave the whole middle free for the core.
- **A clear core can be a clear thing** (the glass coffee pot, Four Floors Down and There Is None Left). Leave it bare, fill the bottom third, and add a lid, a spout and a handle.
- **The core can be blown into a shape that is not round**. A square sheet bent over the front of it, with a yard above and below, hides the ball altogether.
- **A thing that opens towards the way in frames the heart** (book, The Library Comes on a Thursday). The covers and pages of an open book make two long walls that lead the eye to whoever is asleep in it, and the outside world still shows on both sides.
- **Let the thing in the story hold the core**. Two limbs that come up at the sides and end in hands on the front of the core turn a tree beside a moon into a tree that will not let go of it. The hands have to end near the middle line, level with the nose; lower down they are hidden by the round of the core. A face on the core wants one team for the skin and one for all its lines (example, The Same Gnome Weighs Less in Lima).

## Near frames that worked best (2026-12-27, batches 344 to 357)

The way in is at z 1120. At depth z the screen shows 1.44 times the distance (1120 - z) up and down, and about 2.5 times to each side, so at the middle of the cell there is room out to 1,000 all round. A thing behind a frame moves outwards by the ratio of the two distances.

- **Something the size of the screen that you look through.** Two spectacle rims of radius 262 at z 860, with a small mirror inside each lens (He Saw It All After It Had Gone By).
- **A tent.** Two slopes of striped canvas from (0, 850, 500) to (830, -330, 500) on each side. People beside the core must stand low, or the canvas hides their heads (Dinner Is Whenever You Like).
- **A window with somebody looking in.** Curtains at z 740 and x 480 to 690, bars at z 560, the sill at z 640, the face behind (Coo-ee, It Is Only Us).
- **The back seat of a car.** The frame of the wind screen, a mirror with two eyes at the top, two seats with the backs of two heads, wipers across the moon (We Are Not Even Half Way Yet).
- **Two gate towers** at x 600, z 690 (He Pulls It Up at Lunch), and **two staircases** with portraits that climb away (It Is Only a Rug).
- **A row seen from behind** puts you on their side of the table, and makes the core the one who is looked at (He Is Here About the Night Job).

After three or four animal faces in a row, change the use of the core: a water tank, a dish cover, a bar of soap, a stove, or an animal from the side with the core as its belly, where a wave between two colours shows how full it is.

## Rooms, rows and the odd one out (2026-12-27, batches 358 to 371)

- **A place beats a face** when it has walls that you know from the inside and that run away from you: the top deck of a bus, an empty lock, a corridor, a hall.
- **One of these is not like the others.** A long row of the same thing (coats, sitters, dancers, jars) in which one is something else is a joke that the player finds alone. Give the odd one a colour that nothing else has, with nothing of that colour behind it. In a row that runs away from you it takes the front seat, because a wide sitter hides the second. In a row across the view the second place is good.
- **A school photograph.** A crowd that should all be seen goes ACROSS the view, not down it: five or six at z 200 to 480 and x 400 to 860 on each side of the core, each turned to you. In two files down the sides the first pair hides the rest.
- **Every face turned to the door.** An audience that should look at the front looks at the player instead. Give each head its own direction to the way in.
- **Take the other side** of a scene that everybody knows: the bowling alley from behind the pins.
- **Two people in front** stand at z 610 to 650, heads at y -170 to -270, x 300 to 350 to either side. Nearer than z 700 you look down on their hats, and one helmet can hide an elephant.
- **A small important thing** (a wasp) goes against the dark, never in front of the core, and at 1.6 times its size.
- **One thing in its own colour**, near, from the top of the screen to the bottom (a rope), is found at once and can carry the title.
- **Footprints** up the middle of a carpet lead the eye from you to the thing.
- **Flat things one behind another** on ropes (clouds, a sun, waves) give more depth than any wall.

## Giants, crowds and things nobody can see (2026-12-27, batches 372 to 383)

- **The core as the head of somebody as big as the cell** was the strongest cell of these: round eyes with gold rings, a nose of rock, trees for hair, two arms of rings that come forwards, two knees like hills at the bottom of the screen and small people on one knee.
- **Two very big hands** that come in from both sides and hold one tiny thing say giant with no face at all.
- **Somebody who cannot be seen** is drawn by what is near them: a big empty collar that faces you, a lead that is taut, paw prints twice life size, and every other animal looking at the same empty place.
- **Sound** is drawn by what it moves: candles that all lean one way, dust, open rings round the bell.
- **Frames on the side walls** with somebody who leans out of each and looks at ONE point join a whole room in one look. The leaners stand 200 nearer than the wall, at 1.35 times life.
- **Somebody seen from behind** at x 95, z 690 stands where the player stands, and everybody else looks at him.
- **Two people who pull one thing** between them across the front are a whole story for a hundred prisms, and leave the core free.
- **A race that comes at you**: six side by side like a school photograph, each hopping to its own height.
- **Statues** are pale from head to foot with only the thing in their hands coloured. A bright chequered floor or dome hides everything in front of it: use pale and cyan, or wide stripes.
- **Who stands low in front is seen from above**: turn the whole head up (face along f + 0.52 up) and put the cap BEHIND the top of the head.

## Two sides of one thing, and things that wait (2026-12-27, batches 384 to 395)

- **A wall seen edge on** to the camera, with a different floor on each side of it, says there are two rooms at once; something that goes through it lies across the front from the one to the other.
- **A core in two halves**, one pale and one in a colour, with a single pair of hands or a single face across the join, says two people at one table, or two rooms, before anybody is even drawn.
- **Somebody small on a tall stand, alone, in the middle of the front**, their head against the plain middle of the core: this is the hero, found before anybody else is even looked for.
- **A crowd that must all be the same** (wax, statues, guests) is ten or twelve plain figures in a double ring round the walls; the one who is different stands a little apart from the ring, at the front, in two bright colours, holding something up.
- **Two boards, or two of anything that disagree**, placed left and right in the two colours, are read before any face: put them where the first look lands.
- **Ask who the cell is about, and make THEM the core.** Six of these were first drawn with the scene on the core (a stage, a bowl, a coat, a punch bowl, a hill) and the hero as a small figure in front, and all six were dull. Drawn again with the doll, the fish, the mint and the snowman AS the core, and the clock and the phone box standing right round it, they were among the best of the batch.
- **A frame round the core** (a phone box, a window) can leave the core bare: it becomes the lamp inside. Bars and corners in two colours, or the bars vanish.
- **Whoever does not belong** in a room full of people wants to be made of the same stuff as the core (stone, snow, wax) standing beside somebody who plainly is not.

## The hero as the core, twenty-four times (2026-12-27, batches 396 to 407)

- **The core is somebody's head, body or belly**, and the story follows: a conductor who is the biggest raindrop, an octopus, a walrus, a cat, the sun, a heron's belly with a clock in it, a chick in an egg. All of these could be named at a glance from the way in, which is the test.
- **The silhouette is what goes on the outside of the ball**: two ears, a point at the top, a hat, a ring of rays, a cross handle and a spout. A ball with only a face on it is a ball. One big thing that breaks the circle is worth more than ten small ones on it.
- **What the camera can see at the way in**: with the eye at z 1060, a thing is hidden behind the core when its distance from the middle line is under about 0.6 of its distance from the eye, and it is out of the top of the picture past about 0.85. A fireplace 575 to the side and 535 back could not be seen; at 770 and 170 it frames the cat.
- **A mouth wide open round the core** (the dragon) turns the core into what is in the throat: lips as a line on a ball of 566, teeth pointing in, a tongue that hangs out to the floor, a shell of 548 behind.
- **Left and right are turned round**: plus x is on the LEFT of the picture. A clock drawn with plus x on the right tells the wrong time.

## Twenty-four more heroes on the core (2026-12-27, batches 408 to 419)

- **Turn the whole room over.** Bats at an airport, hanging, with their faces, hats and smiles the other way up and only the board the right way round for the player, is one of the strongest pictures of the batch and cost one line, `G(x, y) = F(x, -y)`. Two tall bodies that go UP out of the frame also frame the core better than two that go down.
- **Clear the wall behind whatever breaks the outline.** Ears, tusks and eight arms with letters in them were all there and could not be seen against shelves of the same colours. Three rows of shelves in place of six, and they stood on open sky.
- **Words belong on the floor in front of the core**, tilted up to the camera. A board on the wall behind the pair in front is always hidden by one of them.
- **Search the joke, not only the subject.** An elephant tuning a piano, a sphinx who has forgotten the answer and an ostrich playing hide and seek had all been made; a hill buying a hat, a fish with a season ticket to look at the people and a mountain at the dentist's had not.
- **When the core is a thing and not a face**, give it one place where somebody is: a man fishing in the bubble of a raindrop, a stone shell in the side of an egg, a heart on the palm of a glove.

## Twenty-five more, half of them places (2026-12-27, batches 421 to 433)

- **After a run of faces, make places.** A tree of glass that branches round the core inside a dune, a boat seen from underneath with its ribs running away as a vault, and a mine whose timber frames get smaller behind the core were the strongest pictures. The core is then a THING at the heart of the place: a lamp, a bubble, a drop, a bundle.
- **Those who hold it up** (Nobody Is to Let Go): short posts with eyes and raised arms, in a ring under the core at 452 from the middle, make it heavy. Two tall ones in front, each with a lump of rock over his head, frame it without covering it.
- **What two people hold between them** goes in front of the core and below its middle, at z 690 and y -262. At z 806 the same sheet was out of the bottom of the picture.
- **The world seen in a drop is upside down.** A small bright window at the top and a row of faces the other way up under it say water at once.
- **Two of the same thing, one of them the wrong way up** (two rabbits with one plan each) is read without any words.
- **Read the finished file of a near double, not its score.** A mine for the sky's blue scored 0.26 against one about lapis, with another joke, and still had the same lump of blue in the same dark mine. It was taken out.

## Twenty-one more, nearly all places (2026-12-27, batches 434 to 447)

- **Places, not faces, are the best form so far.** The core is a THING at the heart (a plug, a millstone, the moon, a signpost, a drop, a balanced stone) in one plain team with one or two bold marks on it. Nobody in the cell needs a face.
- **One big gesture, all the way round.** Some forty flights of stairs, each with its own way up (Every Way Was Down); a ledge of children hand in hand round the stone (There Is One More Than There Was); a scaffold round the moon. If the first picture can be said in one sentence, it reads.
- **People are seen from behind.** One big one at x 340, z 725, size 1.5, looking at the core, shows where to look. Twenty small ones at size 0.6 to 0.85 show how big it is.
- **The front pair**: a person on one side and one object that explains the joke on the other (a clock, a brass ring, a hat stand, a deck chair).
- **Too much of one thing is noise.** The hats on pegs were 15,277 prisms and a carpet. Half as many, a third bigger, and one team to a row, read as hats.
- **Search again on the FINISHED files, and read each near one in full.** Three of twenty-four were doubles that the search on the first idea had let through (scores 0.17, 0.31 and 0.32), one of them the best picture of the batch. Search with the setting's own nouns (worm, tunnel, page) before drawing.
- **An ending can be a double when the cell is not.** Change what is under the hatch, and keep the cell.

## Twenty workplaces (2026-12-27, batches 448 to 459)

- **The best vein so far: where an everyday thing is kept, made or looked after.** Gravity, holes, silence, waves, dreams, fog, the axle of the world. Ask who works there, what goes wrong on a Tuesday, and what is on the shelf. The core is the thing itself, in its biggest size.
- **A flat thing must face the CAMERA (0, 0, 1060), not the middle.** Painted mountains, boards, dials and flags that face the core are seen edge on, as a line.
- **Nothing behind the core is seen.** Its outline is about 560 wide at the middle of the cell. Desks, rays and people go outside that, or in front of it at z 300 to 480.
- **Keep columns, falls and ropes out of the way in** (within 0.8 of it, not 0.6, when they run from roof to floor). One pair at the front turns the whole cell into bars.
- **A cave needs its rock.** A ribbon of river in an empty cell read as a road in space. Level courses of rock and forty stalactites made it a cave at once.
- **Search the plain noun too** (`grep -li "house of cards"` in the cells folder). Very short descriptions score low however near they are.

## Nineteen more workplaces (2026-12-27, batches 460 to 469)

- **Things nobody can touch make good stock.** Tempers, luck, sleep, excuses, promises, secrets, talents, yesterday. Give each one a container (cage, jar, vault, bolt of cloth, barrel), and the picture explains the word.
- **Small habits everybody has** (forgetting what you came upstairs for, lying down when the bell rings, glasses on your own head) read at once and need no fact.
- **One mark on the core tells what it is**: a padlock, a ribbon with a bow, two closed eyes, a pair of glasses. A plain ball with none of these stays a ball.
- **Look at the outline of the core.** A bell with two bands was a barrel. A skirt of six rings that flares from 522 to 650 with a lip at 690 made it a bell.
- **Rays, ears and hats in front of the core, not beside it.** At z 295 they start at 494 from the axis and show all round. At z 40 the core covers them up to 585.
- **Words on a wall** hide behind the core past an angle of about 1.95. Split them, half on each side.
- **A shop needs walls.** Shelves floating in the dark did not read as a room until boards stood behind them.

## Nineteen small habits (2026-12-27, batches 470 to 479)

- **The best vein so far: a small thing everybody does and nobody talks about.** Clapping too soon, the goodbye that takes two hours, looking at the numbers in a lift, the queue that is always quicker. Everyone knows the joke before the first line is read.
- **Make the habit an institution.** Packed lunches get a stock exchange, a knee gets a weather office, a bedroom gets a stadium. The scale is the joke and it also fills the cell.
- **The core is the object the habit is about** (bun, door knob, lift light, pouffe), in one plain team with one bold mark.
- **People who all look at one thing** make the whole ring of the cell point at the core. One who looks the other way (the small girl in the lift) is the detail people remember.
- **The one who does not know is the punch line, so keep them in view.** The dog in the lava lay below the frame at z 835; at z 655 he is the first thing seen.
- **Search for the object as well as the habit.** "Oh No, You Have It" was finished before "Nobody Likes to Take the Last One" turned up at 0.18: the same biscuit and the same words. Read the first three answers whatever they score.

## Twenty-two more small habits (2026-12-27, batches 480 to 490)

- **A core with one picture-book mark is read before the name is.** A smile on the bag of bags, four holes in a button, a heart on the tin, a half that is hot and a half that is cold. If the mark needs the name to explain it, draw a plainer one.
- **Wrinkles do not say cloth, a gathered edge does.** The fitted sheet was a ball with lines on it until it got a ring of elastic with folds running out from it.
- **Half a core for each side of the choice** (hot and cold, soup and spoon) is quicker to read than any mark.
- **One thing that goes all the way round** (a sheet held up by forty people, a receipt, a coat with its buttons) ties the cell together better than forty things that each stand alone.
- **Hang something from the core to the person in front** (a string of bags, a curly cord). It leads the eye from the way in to the middle.

## Twenty more small habits (2026-12-27, batches 491 to 500)

- **Put the people who make the habit happen on show.** The laces do not come undone, forty-eight men with ropes undo them. The tap does not drip, an orchestra waits for it. The joke is then something the pilot can see all the way round, and not only in the words.
- **Give two hands or two halves to a core about two people** (the two who went for the same piece of popcorn). One hand alone is only a hand.
- **A soft or lumpy thing needs its lobes in the outline.** Popcorn was a plain ball until it got round lumps that stand out past the edge.
- **Leather, quilts and padding** read as squares turned by 45 degrees with a button at each corner. Upright squares read as tiles.
- **Letters and figures are seen from the front, and +x is on the left of the screen.** Lay a figure four or a Z out on paper as the pilot sees it, then change the sign of every x.

## Eighteen more small habits (2026-12-27, batches 501 to 510)

- **A figure or a letter on the core is a block of small squares, five rows by three, each about a tenth of the core's radius.** Seven long strokes with gaps can be read offline and break up in the flight. Gold on violet reads best.
- **Blue on violet is one colour from a distance.** Every mark that has to be read goes gold on violet, violet on gold, or gold on blue. A roll of blanket striped blue and violet was a plain ball until it was gold with one violet line.
- **Look at every flight again beside its offline picture**, not only at the flight: a mark that has broken up is only seen in the pair.
- **The last search reads the first answer as a story, not as a score.** A gymnasium in January with coats on the bicycles and a room at the top of the stairs where nobody remembers were both there already, at 0.27 and 0.34, in cells with quite other names. Two flown caves went. Search for the place and the time of year as well as for the joke.
- **When a word in the story names an animal (he sounds like a mouse), put that animal on the core.** It says the joke before anybody reads it.

## Twenty-five more small habits (2026-12-27, batches 511 to 523)

- **Before you draw a mark, name its two teams out loud.** Gold on violet, violet on gold and gold on white-blue were read in every flight. White-blue dots on violet, a violet print on blue glass and a jade ribbon on a blue towel were all there in the offline picture and gone in the flight. Five cores were recoloured for this, and no shape was changed.
- **Letters and digits are drawn from the pilot's side: positive x is on the LEFT of the screen.** HAM was right the first time only because it was checked; a question mark came out backwards.
- **A word or a number on the core tells the joke fastest** when it is the wrong one (Pam's cup says HAM). Three letters is the most that reads.
- **A small thing that touches a person is crushed**: a towel round a neck, a purse in a hand, a hat brim under an arm, an iron held out. Give the front pair one big object that stands clear beside them.
- **When the three teams are out of balance, move a big quiet surface** (the floor, the curtains, the inside of a wall), never the core or its mark.

## Thirty-eight more small habits (2026-12-27, batches 524 to 542)

- **Search for the thing as well as for the story.** The story search passed a smoke alarm and an orange peeled in one piece, because each told the same joke in other words. One look through the list of cells for the plain word (alarm, orange, picnic) found both, but only after they were drawn. Do it before.
- **"TAKEN" beside your key means that somebody has made that very subject.** Open that cell and read it before you pick another key.
- **One big digit or one sign fills a core better than a drawing** (a seven, a seventy, a tick, a question mark, a per cent sign). Two digits one over the other do not fit: the lower one runs under the ball.
- **Let the thing that will not stop go right round the room**: the list that he agreed to, the spaghetti, a scarf, a queue. A ribbon that leaves a gap at the way in shows its whole length at one look.
- **Look for a face you did not mean.** Two round marks over a third one is a face, whatever they are meant to be.

## Twenty-four more small habits, and twenty-three real caves (2026-12-27, batches 543 to 566)

- **A real cave with one small human joke in it is the freshest vein so far**: the shop that you come out through, a post box a mile down, two boots in a hole, a party frozen in a lost cave. The banded stone gives a cell its depth all round for nothing, and the joke needs only one big thing at the heart and one person in front of it.
- **Search the finished draft too** (`mynear.py --fresh` in the caves' tools). The story search misses a double that uses other words. It passed a cave of stone likenesses with the very joke of one that was there already; the draft search found it, before it was flown.
- **Do not end three neighbours in the same way.** One more person than there should be, and it is a bear, is a good joke once. Read the last lines of a whole batch one after the other.
- **Keep a drawing of small squares within about 0.55 of the core's middle.** Past that the squares run round the side of the ball and the outline is lost.
- **Keep what hangs down out of the way between the way in and the core.** A cord, a drip or a curl of smoke over the face costs the whole joke. Leave the front third of any spiral out.

## Forty-one real caves (2026-12-27, batches 567 to 587)

- **Small squares on the core: make them about 24 thick, not 46.** Thick ones run into each other on the curve (two vanished from a figure nine) and their sides hide the gaps.
- **A figure on top of the core has to be about one and three quarter times life size**, with nothing hanging down round it. At life size it is a speck, and the joke goes with it.
- **Thin rods do not make a wing.** At the size of a flying thing a wing is a panel, with a rib or two in another colour.
- **A gesture that goes all the way round is worth more than another object in front**: a queue, a hose, a line of lamps, a staircase, a train.
- **Search the finished drafts in parts, and not while the list of known cells is being written**: two runs that started together read half a file and stopped.

## Forty-one more real caves (2026-12-27, batches 588 to 608)

- **A word on the core works with five letters, and no more.** Write it in tall narrow squares (0.047 of the radius wide, 1.8 times as high) in a band of one other colour, and leave a whole column between the letters.
- **+x is on the LEFT from the way in.** Lay a drawing out with `(middle - i)`, or letters come out backwards.
- **Give a collection one long shelf that winds up the cave**, not rings of shelves: it reads as one thing, and it takes the eye all the way round.
- **A curl of wire, a strap or a string on a round thing soon turns into a face.** If it does, use fewer bends and more straight pieces.
- **Two jokes with the same first line are a double, whatever the score says.** A second first wheel that nobody could see the use of was dropped here.
- **Search the finished drafts with one fresh list and then without `--fresh`**: every `--fresh` run reads GitHub again, and three at once are slower than one.
- **Fly eight cells to one start of the player.** Forty-one took seventeen minutes.

## Forty-two more real caves (2026-12-27, batches 609 to 629)

- **Draw a figure on the core in squares, not in slanted bars.** A falling man made of bars came apart; the same man in a grid of squares read at once.
- **Earlier prisms win.** Where two marks cross, draw the one that must stay whole first, or it is cut to pieces without a word.
- **Vary the big gesture round the core.** Ledges with people on them are the easy answer. Tubes coming out of it, roots gripping it, crystals pointing in, a snake or a kite's tail wound round it were each fresher.
- **One warm plain disc with one violet mark reads best in flight**, from the furthest away.
- **The word search does not know that a glove and a boot are the same joke.** Look for the object's relations by hand as well: glove, mitten, boot, sock.
- **A story ends better on what somebody does than on what somebody says about it.**

## Fifty more caves (2026-12-27, batches 630 to 654)

- **Walls that close in all round the core beat ledges.** You are inside a nose, a cello, a loaf, a telephone. Bring the wall right up to the way in, leave only the front open, and give the place one resident and one small joke.
- **Keep the wall's radius inside the shell at every height**: `min(R, sqrt(1080**2 - (abs(y) + 60)**2) - 30)`, so a tower or a tube never pokes out at the top.
- **Line a wall in a regular lattice, not a scatter.** Quilting, bales, knitting and tiles read at once. A scatter is only for what is lumpy: dough, crystals, a walnut.
- **Keep every mark on the core within six tenths of its middle.** Eyes and rays further out land on the rim and are lost in flight.
- **A number of one or two figures reads on the core. A word does not.**
- **Things that point in, squeeze or wind round the core** (crystals aimed at a cake, roots that hold a house, tubes that meet) are fresher than things that stand about it.
- **When a mark on the core has a piece missing, a start place has taken it.** `room.open_starts` clears the prisms nearest to where the vessels start, and a thick mark that stands out from the core is the nearest. Lay marks thin and close, about 18 thick at 498 from the middle, and they stay whole.
- **Read the last line of `cell.py write`.** A cell whose teams differ too much, or whose name is taken, is left out, and nothing else says so.

## Fifty more caves (2026-12-27, batches 655 to 680)

- **The inside of a small everyday thing is the richest vein so far** (a tooth paste tube, a lipstick, a lamp post, a policeman's helmet). Everybody knows it from outside and nobody has stood in it. Give it one resident who has got the wrong idea of it.
- **End the story with a kindness or a twist that somebody outside does without knowing.** The best of these turn in the last two sentences.
- **Plus x is LEFT on the screen, for marks on the core and for boards that face the viewer too.** A clock said eight for four, and MISC came out backwards. Draw the letters from +x to -x and look.
- **Two tall things in front beat anything behind the core.** The core hides nearly all that stands behind it. Put the resident at one side from behind and the thing that explains the joke at the other.
- **Draw pictures on the core as a grid of squares** (0.104 apart, 51 wide, 16 thick, 496 from the middle). Slanted plates that overlap lose pieces.
- **Walls worth using again:** a lattice net with sky through it (a veil), a slanting stair that winds up a round wall (a lipstick), a sheet of paper with slots that comes over the roof (a pianola), curling cables on flat iron sides (a lamp post), two half shells with a gap (a spectacle case), rows of leaning rods under a flat roof (a broom), rings of rooms with deep walls (an ice tray).
- **Keep (560, 0, 480) clear.** That is where the camera and the player come in, and one mint or one tower there fills the view.
- **Search the place by every plain name it has**, not only the joke: froth as well as cuckoo spit, wind sock as well as sock. Four of these were drawn twice before the search found the first one, two of them in the same week.

## Fifty more caves (2026-12-27, batches 681 to 706)

- **On the core, the third size of a mark runs along the direction it is given.** For a ring give the angle plus a quarter turn, for a line give the line's own direction. With the wrong one a ring comes out as loose dashes, like spokes. At the rim, close together, the dashes pass for a beaded edge; in the middle of the core they do not.
- **Round hollows with bright rims make the best cave wall so far** (the toffee). Pack circles of three sizes on the sphere, draw each one as rings that get deeper, and only then tile what is left between them. Colouring the squares of an even wall by the nearest hollow gives a muddle.
- **Other walls worth using again:** a tube that runs away from you along the way in (a gun, a clarinet, a trouser leg); thin wavy layers one over the other, with a thick one now and then (pastry); one wall that winds round more than twice (a swiss roll); hoops and tapes in front of folds of cloth (a skirt); tiers of small pictures (a post card rack); a net in diamonds; two shells, one on each side.
- **A round roof is easier along the way the cloth runs.** Count the rows up the curve, not by height, and there are no steps and no gaps at the top.
- **Petals and letters:** petals want to be nearly as wide as the gap between them, in rows of two colours. A word can be nineteen squares wide, no more.
- **Read the whole story of every cell in the same place, not only its name.** A stapler, a salon hair dryer, a globe, a snooker pocket, a wind sock and a duck were all given up because one was there. The search score of the worst of them was 0.21.

## Fifty more caves (2026-12-28, batches 707 to 731)

- **A real cave with one human joke in it is the best subject so far.** Take somebody who has a job or a habit (a man who feeds the cat, a troll with a new kitchen, a queue that is too polite), and put it in a cave. Rock closes in all round the core, also near the way in; the resident stands at the front left with their back to you; one thing that explains the joke stands at the front right, and one small thing between them.
- **Fill the walls with one kind of thing that belongs to the joke, repeated more than a hundred times:** portraits in gold frames, pigeon holes of letters, pies with steam, bunks, deposit boxes, the ends of rolls, scallops that a cow has licked. That is what makes the cave intricate; a plain rock wall with a few extras looks empty.
- **A picture on the core is drawn in filled squares, about seventeen across, over the middle half of the ball.** Wider and it runs off the sides, scattered strokes cannot be read, and anything above y 0.45 is cut off from the way in.
- **A word on a board is four or five letters, on a board of another team's colour.** DUCK and BEIGE can be read. Three lines of small letters cannot. The viewer sees +x on the left, so letters run from +x to -x.
- **If the three teams come out uneven, recolour a few tiles of the floor and roof, never the subject.** `cell.py write` refuses an uneven cell and writes nothing.
- **Read a finished cell against the others once more before it is written.** Painted animals that get down at night were given up at that point, because a cave had them already; the search of the idea alone had let it through.

## Fifty-one more caves (2026-12-28, batches 732 to 757)

- **Leave 134 to 160 units between the things on the ledges.** Closer than that, or smaller than about 100 units, a hundred and fifty things read as litter. At that spacing you can tell a wolf from a bridge from a parcel all the way to the back of the cave.
- **Walls need not be shelves.** Shields on hooks, notices with one short word, tracks of feet that walk right round, music on a wavy stave, flames in rows, honeycomb that grows in patches: each of these gives the cave a pattern of its own. Honeycomb with bare rock left between the patches, and shields in five patterns, were the best of the batch.
- **A wall word is curved letter by letter.** Give each letter its own direction from the middle. One flat plane wider than about 300 units cuts through the rock behind it and leaves holes.
- **A shape made of flat pieces needs a real taper.** Flames drawn as six even pieces read as bacon; at 66, 90, 82, 58, 35 and 15 wide they read as fire.
- **The things on the wall take the three team colours, never the rock's blue.** A blue wolf on blue rock is not there. The same goes for the resident: if the wall is blue, the person at the front is not.
- **A mark on the core needs the other team, not a darker shade.** Gold on violet, violet on gold and gold on cyan read from the way in. Blue on cyan does not.
- **A belt or a waistcoat drawn as a ring over a body ring is crushed and refused.** Recolour a ring of the body, or put flat plates on the front.
- **When the search gives a cave with the same place or the same animal, read its whole story.** The score says little: a double can score 0.21 and a harmless neighbour 0.36. Compare the joke and the last line.
