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
- **Read the `refused:` line of `cell.py write`.** It still says OK. Five caves had lost a floor, a rim or a roof that way: 691 of 691 pieces in one.
- Plants beside panes 50 units wide need a scale of 1.4 to 2.4.
- Keep a way in and out as a lane (`Q.lane(STARTS)`), not as a hole cut afterwards. Starts are picked nearest 700 from the middle, so a lane
  cleared beyond 1000 never beats one at 400.
- **Colour by the way a face looks, or by which cut made the wall.** It still reads when far panes merge into flat colour.
- **Bulky small pieces come back as flat chips** when their team has the most volume, because the kit thins the heaviest team. Thicken the other
  teams' panes and they return.
- Two sets of crossing rods need about 24 units between them, or the overlap check takes most of the second set and leaves loose bits.

## Forests

- Grow a crown toward goal points and let the twigs carried set a branch's thickness (`wood.py`). A drawn crown looks drawn.
- Turn the forest round: roots at the rim, holes in the bark as the lanes, a reflection above a water surface.
- Failed: jittered nets (broken blocks), fat smooth trunks, cloud laid in rows (hoops; `fibonacci` points tilted by the slope read as cloud),
  leaves that curl toward their axis (they close into buds).
- If size and team both come from `k % 3` the teams come out uneven. Take the size from `(k // 3) % 3`.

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
- A pale or fine subject wants a dark sky (Starfield, Abyss). Lotus only showed its flowers once the clouds of Murk were gone.
- The core is now the brightest thing in the view. Put the subject beside it or across it, so that it shows as a shape against the light.

## Before you merge

A cell branch that is green alone can break `cell.py --check` once another branch is in. Run `merge_trunk.py`, then `cell.py --check` on
the merged tree, just before merging. One cell merge at a time. With 81 cells `merge_trunk.py` takes about 7 minutes: give it 10. If it is
cut off after the lists are written, the merge is still staged, so run only the checks that are left.
Rebuild the player (`dotnet build Port/src/CosmicShore.Player -c Release`) after a merge, or `fly.py` films only the ship's own camera.
