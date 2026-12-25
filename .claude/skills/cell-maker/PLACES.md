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
- A pale or fine subject wants a dark sky (Starfield, Abyss). Lotus only showed its flowers once the clouds of Murk were gone.
- The core is now the brightest thing in the view. Put the subject beside it or across it, so that it shows as a shape against the light.

## Before you merge

A cell branch that is green alone can break `cell.py --check` once another branch is in. Run `merge_trunk.py`, then `cell.py --check` on
the merged tree, just before merging. One cell merge at a time. With 81 cells `merge_trunk.py` takes about 7 minutes: give it 10. If it is
cut off after the lists are written, the merge is still staged, so run only the checks that are left.
Rebuild the player (`dotnet build Port/src/CosmicShore.Player -c Release`) after a merge, or `fly.py` films only the ship's own camera.
