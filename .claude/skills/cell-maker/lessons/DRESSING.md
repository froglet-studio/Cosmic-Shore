# Core, wall, sky and motes, and looking at a batch together

Read before filling in PARTS. Part of [cell-maker](../SKILL.md). One lesson a point, each from a cell that was drawn, flown and looked at.
Add a new one here, not in SKILL.md, and only if none of these already says it.

- **A busy wall makes a sparse form look empty.** The Fold on a Honeycomb wall looked like scattered scraps; the same form on Veins read
  at once. When a form is made of a few separate pieces, choose the thinnest wall before you add more pieces.
- **One great round sheet behind the core reads from any distance.** All Bluff, a frilled lizard, holds the core in its open mouth with the frill
  spread behind it, and needs only about 6,000 prisms.
- **The dark sky is worn out as an answer.** `Abyss` is on more than a third of all cells. Take it when the form is made of thin lines; under big solid
  bodies choose one of the other skies, or the cells start to look like one another.
- **Keep a sky's clouds faint.** They come in the prisms' own cyan and purple: the Nursery sky hid 38 cells until its clouds were cut to a third.
- **A pattern belongs on the outer wall, facing in.** A fingerprint wrapped round the core showed one ring at a time; turned inside out it fills every view
  and leaves the middle free to fly (Only One of These). Trace such ridges as level lines of one smooth function on the sphere, and close each ring.
- **A wall in the core's own colours is a dark lump.** It Started with One had purple boxes with pale courses, fine in the offline picture; in the game they melted into each other and into the blue core. Gold boxes with one pale rim, and a wider gap between two of them, brought every room back. Give the team that stands nearest the core the colour furthest from it, which is gold.
- **Choose parts from the rare end.** Run `cell_parts.py list` first: it says who wears what, and of two that suit, take the rarer (cell parts thread; Veins and Abyss are on far too many). A mote can be a thing from the cell's own subject.
- **Quiet is a kind, not one answer.** A thin wall with gaps (Constellation, Beads, Webs, Stitches, Girders, Circuit) and a dark sky (Smoke, Beacon, Edge, Lanterns, Horizon) do what Veins and Abyss do. Hush has large bright swells: good behind a dark bold form, too strong behind a pale one.
- **When a cell will not read, quiet the wall and the motes before touching the form.** `justbeforeitrains` and `allthewaythrough` were both a jumble with a loud wall and motes in rays, and both came clear with Constellation, Dust in layers and one far light, before anything else was moved.
- **Two motes can share one field**: `"cytoplasm": ("Orchard", "streams")`, in `Docs/CELL_PARTS.md`, "Two motes in one field". The first is the weather, the second the thing to look for in it.
- **Dress a cell from Docs/CELL_PARTS.md.** `cell_parts.py list` shows every core, wall, mote and sky with how many cells wear it: take the rarer of two that suit. A core you can name (anchors, a laid table, toadstools) beats a pattern. `cell_parts.py covered` says how much of the core is hidden: over 65 percent, spend the thought on the wall, the sky and the motes instead. Never put the Tissue sky behind a wall drawn in lines, because it is a net too; walls of small solid shapes want a black sky. After a new pair of mote and layout, run `cell_parts.py write` before `cell.py write` and read its last line: on FAIL it writes nothing, and the cell flies with no wall and no error.
- **After dressing a batch, ask who else wears it.** Parts that suit one subject suit its neighbours: 252 cells had the same core, wall and sky as another one. `cell_parts.py twins` lists them (it comes with PR 3748). Change the sky and one more part.
- **A thick wall hides a sky with a thing in it.** Behind Columns or Tracery nobody sees the lamp in the sky: give such a sky a wall of small hanging things (Mobiles, Moons, Suits, Lampions).
- **Dress from measured numbers** (the cell parts thread). `cell_parts.py covered <key>` says how much of the core the subject hides. A core
  with a name and a face of its own pays only where less than about 35% is covered (their latest count); deeper in, take a plain one. After a batch is dressed run
  `cell_parts.py twins`, which lists cells wearing the same set. Behind a thick wall a sky with a thing in it is wasted.
- **A generic wall is a wall nobody chose** (the cell parts thread): ask what would hang on the walls of this place before taking strata or ripples.
- **One near thing in the sky** (a world, an eclipse) beats a pattern: it gives the pilot a direction and leaves the rest dark for the prisms.
- **The sky says how big you are.** Grass over your head makes a beetle of you; cloud tops below make you a bird.
- **Ask "where is this?" and let the answer choose the sky** (the cell parts thread). A bakery wants a street, a lullaby a bedroom. `cell_parts.py list`
  counts who wears each one: past about 60 wearers take a rarer one (Dawn, Hearth and Hush are far past it).
- **Let the count of hidden sky decide how much to care.** `cell_parts.py covered <key>` also prints how much sky the prisms hide. Under 50% the sky IS the
  place, so spend the thought there; over 80% leave it alone.
- **A room is a frame for another sky.** A room with windows (Bedroom, Chapel, Glasshouse, Office) gives a household subject its place at once: the candle
  clock came alive in the Chapel and the rocking horse in the Bedroom. Never put a Casements or Columns wall in front of one.
- **Run `cell_parts.py twins` after every merge of bleeding-edge**, not only after a batch: the other threads dress cells at the same time.
- **A sky that is a surface** (Blackboard, Blueprint, Tiles, Patchwork, Letter and their kind) suits a cell with no country. Give it a wall of a few solid
  things, never a wall of lines and never a second copy of itself (the cell parts thread).
- **Keep the plain mote as the weather and pair it with the one thing the story has in it.** Eight plain motes were drifting in 1,095 cells.
- **Name the country first, then take the rarer sky.** New cells kept arriving in the same dozen soft skies (Dawn, Afterglow, Hearth, Shafts, Moonrise,
  Upwelling), and that is what makes twins.
- **Dress a batch as one table** (cell, sky, wall, motes, nucleus; the cell parts thread). Fill the sky column first, because it names the country, and
  give each cell the rarer of two parts that suit it. `twins` should then print none of yours.
- **Peel is the kit's default nucleus.** A cell that still wears it has not been dressed.
- **A flat picture (a card, a page, a sign) faces the main camera.** Four cards stood round a table looking at its middle: from the front, two were posts.
- **A nucleus that is one named thing with its company going round it is the strongest there is** (from the cell parts
  work: a beehive and its bees, a finishing post and the horses, a maypole and its dancers). It only shows where the
  cell leaves its middle open: run `cell_parts.py covered <key>` first. Under about 35 per cent hidden, it carries the
  cell; above 65, spend nothing on it. `Docs/CELL_PARTS.md` says what each part suits.
- **A thin thing may stand right in front of the core.** The sword over the chair (`nothungryanymore`) is laid against
  the bright core from top to bottom, and it reads from any distance. A wide thing in the same place hides the core and
  itself.
- **What stands behind the core has to be a third larger than the core looks.** The first camera is near, so a door 1,100
  wide at 560 behind the middle was wholly hidden by a face 1,000 wide in front of it. Bring it level with the core and
  leave a round hole.
- **Weigh the three teams before the details.** A big smooth surface (a hand, a foot, an apple) weighs five times what its
  owner's things do. Give it plates 3 to 6 thick, or give another team a big plain thing of its own (the Monkey King's
  sleeve), before drawing the small parts.
- **Judge a wall in the real game.** `cell.py look` shows a wall far brighter than the game does, and a thin line drawing
  can all but vanish there. Fly the cell before you keep or drop its wall.
- **A mark that has to be read gets a colour of its own.** The word on the Golem's forehead and the 7 on the tailor's belt
  were lost in the colour of what they sat on. In the third team, on a large plain surface, they read at once. Then keep
  them within about 500 of the middle's height, or the game's nearer camera cuts them off.
- **Lay the batch's first pictures side by side before you ship it.** Twenty-two different stories looked like one cell,
  because `A, B, C = W.TEAMS` had been filled the same way each time: the great thing first, so teal, and the floor last,
  so orange. Give the great thing another team in each cell (`= W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]`). The volumes stay
  even, so it costs one line and one `write`.
- **A tall wall with a whole picture on it** (Theatre, Toyshop, Danse, Symphony, Castlecut, Bookstacks, Highstreet) is the best wall for a story with
  people in it: it says where we are before one prism is read. It wants a black or a one-line sky. Solid walls (Columns) fall on top of the subject.
- **A nucleus may be the very thing the story is about.** The gypsum rose is the diamond on Maupassant's necklace, cotton reels are inside Madame Defarge's
  ball of wool, the beating heart is under the floor. Ask first what the core IS, and only then look for a part.
- **Motes in a layout new to them need `cell_parts.py write` once more** after PARTS is set, or the game has no file for that pair. A mote's +z points at the crystal, so a pilot flying in sees it end on: draw the side view, and judge it from the side.
