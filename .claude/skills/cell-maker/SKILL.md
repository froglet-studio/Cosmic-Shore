---
name: cell-maker
description: Make a NEW Cosmic Shore cell - a distinct world with its own form, plants and creatures - from an idea to a playable entry in the Toy Box Cell Selector, seen in pictures before Unity. Beauty first, then work backwards to how it could come to be. Use on "/cell-maker", "make a new cell", "make a <thing> cell", "build <name> from the lineup", "more cells", "add a biome / world / environment", or to change how a cell-kit cell looks, is planted or is stocked. One Python file per cell, no new C#. For the ecology rules use /ecology, for a missing plant /flora, for a missing creature /fauna-maker.
---

# Cell maker

A cell is a world a pilot recognises in one glance and wants to fly through in the next. Garrett's order: quality first,
then breadth. The cells made to this bar are in `Tools/Build/cell_kit/cells/`; open `medusae.py` and `whalefall.py` first. Load `/ecology` before you start; its laws hold here and are not repeated.

**The order of work is beauty first, then backwards** (Garrett, 2026-12-22): "starting with what looks beautiful and then
working backwards from that to how it could come to be using the existing fundamentals or changing them or making new
ones to accommodate a beautiful cell."

1. **Beauty** (sections 1, 2 and 5). Make the picture. Do not let what the game can grow or build today shrink it.
2. **Origin** (section 3). Only when the picture holds, ask what in this ecology would leave that behind.
3. **Back to the picture.** The origin tells you what is still wrong with it; change the form until both are true.
4. **Fundamentals.** What the origin needs and the game lacks is the list of what to build next.

Working the other way round, from the rules to a shape, gives cells that are correct and look like each other.

## 1. Pick the idea

**First `python3 Tools/Build/cell_kit/cell.py names`** (under a minute): every cell on bleeding-edge and in the open pull requests, a line each.
Several people make cells at once, and four were made twice in one day by looking at the trunk alone.
Run it again each time, just before the first line of a new cell: never read a saved copy. A black hole was drawn twice within half an hour from a copy
an hour old. The later one is dropped, unless the two can be made plainly different (a gramophone became a record player: same core, no shared shape).

**Then write only the opening line, NAME and DESCRIPTION, and run `python3 Tools/Build/cell_kit/cell.py near <that file>`** (half a minute) before you draw. It takes several files at once: give it the whole batch in one run, because runs side by side slow each other down. A search by
word misses a double whose text never names its subject. `near` compares what each cell says of itself, rare words counting for more: at 0.28 or over it is very likely the same
subject, from 0.20 read that cell and look at its picture, and under that the subject is nearly always free. It found ten doubles that word searches had passed in one thread, and a brass orrery here that was drawn, flown and thrown away
(Give or Take a Moon already is one). Run it once more on the finished file, before `write`: a strange attractor passed on its opening line and was found on its full text, where the words weather and butterfly were (They Set Off Together, 0.33). It also says `TAKEN` when the key or the name is gone already, and names any cell called after a rare word of yours, however low the score. Its score is about words, not looks: a planet covered in small
paper windmills (0.22) and one great windmill with the core for its pin are two places, and both stay.

**Say in textbook words what it is, too.** A line `SUBJECT = "..."` after DESCRIPTION ("A protein folding: a long chain of amino acids, coils called helices, flat arrows in a sheet"). Our stories go round their subject and never
name it, so two stories about one thing share no words: a string that folds into a key scored 0.18 against The Fold and was drawn, flown and written; its textbook line scored 0.39. Two hundred oars scored 0.16 against The Pull, and 0.57 in plain
words. `near` lists under "in plain words" the six cells whose own first line or SUBJECT shares the most, and the rarest, of its words. **Read all six, whatever their place**:
"Inside a lithium battery" scored 0.13 against "The inside of a phone's battery" and a second battery was drawn. Put every name the thing goes by in the line (water bear, tardigrade; hay fever, pollen allergy): later stories are held against it. Nobody plays it: it is for the next session. The science cells from before these lines have theirs in `Tools/Build/cell_kit/subjects.txt`: a search for kinesin scored 0.12 against The Haul until
its textbook words were there (0.46 now). When `near` misses a cell you find by hand, add its words there.

`Tools/Build/cell_kit/lineup_next.py` holds concepts that are drawn but not built (`lineup.py` had the first 24, all built), each with what a pilot does there, the
plants and creatures the game has for it, and what it lacks. Take one, or add one. An idea is ready when you can say:

- **One subject.** A living thing or something it makes, at a size nobody has met it. "Six jellyfish in procession", not
  "an ocean theme".
- **One line to fly.** What the subject gives a vessel: a loop, a lane, a tube, a window, a rail to skim.
- **A silhouette no other cell has.** Compare with the shipped worlds: Yggdra (tree), Daedala (maze), Orrery (rings),
  Zephyr (wind), Caldera (forge), Geode (crystals), Ourobor (serpent), Garland (knotted boughs), Hesperides (terraces).
- **Or a place.** A cave, a room, the inside of something: [CAVES.md](CAVES.md). A wood, a dune sea: [PLACES.md](PLACES.md).
- **No up.** Seat the subject on a figure with no top: the octahedron's or cube's corners, a tetrahedron,
  `world.fibonacci(n)`. A subject whose nature is one body (a nautilus, a kraken) may have an axis.

A cell has a core, wall, motes and sky of its own (`PARTS`, `Docs/CELL_PARTS.md`), but form, colour blocks and cast must carry the difference.

**Dress it to be seen** (what the cell-parts thread learned dressing 630 cells):

- **Ask how much of the core shows** before choosing one: `cell_parts.py covered <key>`. Under 35% covered, take a rare core that fits the subject: it will be read. From there to 65%, take a bold plain one. Over 65%, a new core is wasted; think about the wall, the sky and the motes.
- **Walls.** Made things take the thin dark ones (Rails, Telegraph, PaperChains, Rigging, Score, Tracery, Trellis), wild things take Fronds, Brambles or Geese. A wall drawn in lines needs lines 6 to 10 wide. A wall of small solid shapes needs a black sky.
- **Never put a sky made of lines (Currents, Marbling) behind a wall made of lines** (Strata, Contours, Swirl, Filings, Labyrinths, Orbits, Score, Ripples). The two tangle.
- **Skies.** One feature, at under half strength. A sky with a thing in it (Elder, Colony) needs a thin wall you can see through: Colony suits microbes, Elder one great creature. A closed-in cell shows no sky, so spend nothing there.
- **Motes** read best when they are a known thing (Key, Spoon, Note, Boat, Snowflake).
- **Not one more pale ball with dark blue round it.** Lay the first pictures of a batch side by side: twenty-four good stories of 2026-12-26 were
  one picture (a glowing ball in the middle, a dish of dark blue plates under it). The core, the motes and the plankton are pale blue whatever you do,
  so the world must bring the colour. Measured over 150 flights, seven tenths of all that was lit was blue. Three cures, all of them together:
  give the LARGEST surface to a team and keep neutral for lines and linings (`write` notes a world that is over half neutral); choose a warm or a green
  sky; and give the batch different outlines (a corridor, a curtain, a crowd, one great thing to the side, a ceiling), with the core in the
  middle of no more than half of them, hidden, worn or seen from below in the rest.
- `write` warns when more than twelve cells share a wall and a sky. Take the warning.
- **Dress a batch in one go, side by side.** Eleven of one afternoon's thirty cells had been given Contours and six had Ripples, one at a time and each for a good reason. Print the `PARTS` line of the whole batch, then give no two the same wall and take a wall out of the story (Rails for the man on the railway, Telegraph for the crystal radio, Geese for the first flight, Rigging for the submarine).
- **Let the core wear the subject, or live in it.** Headphones on it, a barrel or a tin box round it, a horn opening behind it, a hose arching over it: these read at the first look. A table with small people round it needs a second look, so give it one very large thing as well.
- **Little machines go on a thin rail, half as big again as you think.** On a solid shelf the parts were cut away by the shelf or hidden behind it.

## 2. Write the world: `cells/<key>.py`

It states `KEY` (the file's name), `NAME` (58 characters at most; letters, digits and `_-'.,&!()` only, because it becomes a path on Windows and a word the Toy Box looks up: no question mark, no colon), `DESCRIPTION` (one or two sentences a player reads: what to do there; no
colon), `ORIGIN` (section 3), `SEED`, `build(w)`, `SHOTS`, `FLORA`, `FAUNA`, `HIVES`, and `COLONIES` if giants live there (section 4). Copy `medusae.py`. The builder is `world.World`:
`rod` (a line of prisms), `ring`, `plate`, `add`, `sow`; `lineup.surface` lays panes over any f(u, v).

- **Room**: prisms stand from 416 to 1176 units out. `add` drops what falls outside and counts it in `w.outside`; a
  subject that loses more than a few prisms is badly placed.
- **Size**: 2,000 to 12,000 prisms. Spend them on length and silhouette. A vessel needs gaps of 100 units or more.
- **Colour**: whole subjects or large parts in one team's colour, the neutral blue as the accent that explains the form
  (a stripe, a rim, a heart). Give each team the same parts so volumes match; the kit then thins the heavier team to
  equal. A thinning factor under 0.8 means the layout itself is unfair.
- **Gaps**: `fill` 0.80 to 0.90 along a line. Lay the important parts first, because in a clash the later prism yields.
- **Danger** only where the subject would really hurt (a sting, a spine) and where a pilot can see it coming.
- **Shielded** prisms are drawn as an octahedron three times the box: small ones make drops and jewels, big ones clash.
- **Randomness** only from `w.rng`. Prefer none.
- **Planting ground**: `w.sow(at, up, kind)` where a plant belongs, up being the way it grows: `BED` on a face, `WATER`
  hanging, `BASKET` inside, `CLIMB` for a centrepiece, `LEDGE` on a rim. Leave the plant's height free above each site.

## 3. Work backwards: how did it come to be?

Ask of every large part: **who or what laid this mass?** Mass here is never scenery. It is a body, something built,
something grown, something left. Look for the answer in this order and stop at the first that holds:

| Origin | What the game does today | Cells that lean on it |
|---|---|---|
| **A body left standing.** A creature whose crystal is jousted out loses its limbs and leaves its body prisms, food for grazers | `Docs/ECOSYSTEM.md` 26.2, and 26.11 for a giant: its whole body stands, stings and all, once every crystal is taken | Medusae, Whale Fall, Nautilus |
| **Something built.** Animals carry mass home and lay it | Bee hives lay comb (66); builder colonies lay walls from stolen prisms (`Docs/BUILDERS_AND_THIEVES.md`). Both stop at a set size | Combwild, Orb Webs |
| **Something grown.** A plant that was never eaten | Flora grow, wither and seed; `PlantScale` sets size, and each plant has a last prism | Sea Fans, Peacock, Thistledown, Anemones, Plumes, Fiddleheads, Snowfall, Lotus, Cones, Radiolaria, Diatoms, Frogspawn, Gill Hall, Fairy Rings, Lantern Cages, Bracket Wood, Trumpets, Glass Sponge, Double Helix, Curtains |
| **Something a vessel did.** Trails, thefts, stolen and shielded prisms | Trails are mass and stay | Wingbeat |

**Try the plant first.** Of the 24 drawn forms, 16 are living flora (agreed with Garrett, 2026-12-23), the peacock's fans
and the glass sponges among them. A plant here need not look like a plant: it is a form that grows outward from its
crystal. Fallen fauna is for a body that plainly once swam or flew (Nautilus, Whale Fall, Moth Court, Kraken,
Siphonophore), or whose stings are the point (Urchins). A form a creature would make is built by it (Orb Webs), and one
that lives and divides is living fauna (Volvox).

**Two ways to grow it.** A form made of shoots and leaves is a phyllotactic plant (the steps below). Any other form (a cap, a cage,
a funnel) is a figure plant: draw it as in `Tools/Build/fungi_figures.py` or `bloom_figures.py`, look at it there, and `author_figure_flora_assets.py`
ships it with its four elements. `cells/gillhall.py` plants them; `ground.py` has the husks and cords that lie under them.

**Grow the subject, do not lay it.** When the subject is living flora, make it a species and plant it, as `cells/peacock.py`
does; the world then holds only what lies under it. The steps:

1. Add a row to `Tools/Build/author_drawn_flora_assets.py`. The form is where the shoots stand (`shootLayout`: 0 cone,
   1 fan, 2 ball, 3 dome, `layoutStretch` for a body longer than wide, with `rootStandoff` far enough out that neighbouring roots are 0.4 of a segment apart), how they rise
   (`tropism`, `wander`) and what they end in (`terminalWhorlScale`, `terminalWhorlInPlane` for a fan; a negative
   `leafPitchDegrees` opens a cup outward, and a tip leaf under 3.4 long is refused by its own stalk). Keep it garden
   sized: a prism may be 7.4 units long at most. Leaves in pairs (`leafArrangement` 1 across the plane of the curl, 2 in it;
   4 or 6 leaves make barbs two or three prisms long), `whorlBelly` for a vane's outline and `curlDegrees` for a coil make
   feathers, ferns, petals and crystals. A blade (petal, scale, feather) is a pair of leaves thin in x and near a
   segment in y (`leafScale` 0.16, 1.15); a leaf wide in x claims so much ground that its own stalk refuses it. A flat star
   of leaves where a stalk passes makes a globe of struts. Keep every segment over 2.4 long at the tip, or the small Mass form chokes on its own coil. The cell's `scale` (6 or 7) makes it the subject.
2. Give `maxTotalSpawnedObjects` 1.6 times the prisms of the full form: Space gets 0.7 of it, and a plant that runs out
   stops with bare stalks.
3. Plant several of one species at one seat, in different elements and scales, on a site kind no other plant uses. Each
   plant is one team's colour, so nesting them is how a living subject gets more than one.
4. Add it to `author_spawn_matrix_roster.py`, then run `measure_flora_heart_clearance.py --check` (it needs .NET 10), which
   grows it with the game's own code, and `check_flora_live_growth.py <species>`, which lets it live: grow, rest, be bitten
   and mend. A picture shows a plant only at the moment its shoots stop.
5. Plant the big ones as Time. Space thins a leaf's blade and Mass is armoured (an octahedron three times the box), so a
   form made of blades reads as a fern or a haystack in them. A form made of struts is best as Space.

**When shoots and leaves cannot make it** (a woven basket, a twist with rungs, a curtain), draw it prism by prism as a figure
in `Tools/Build/subject_figures.py` (`FigureFlora`, ECOSYSTEM 73) and add nothing in C#:

1. Sketch it in cell units as chains that start at the crystal, and look at it from the side and from above before anything
   else. A form that hugs the ground must bend with the core: 424 out from the middle.
2. Leave 33 units round the crystal (6.6 as drawn). Use the hole: a gate in a curtain, the foot of a basket.
3. `faces = True` when the form has a front or leans one way. It then stands with that way level and pointing east, so a ring of
   sites makes a ring of curtains. Without it every plant is turned at random, and a picture that looks right is luck.
4. `pace` under 1 for a long thin form: it lays one ring a tick, and forty rings at five seconds is a long wait.
5. Pass `foot=` when the lowest point is not where it stands, or the plant is lifted by its own droop.
6. **A new plant touches no shared list.** Put it in a `*_figures.py` (yours, or a new one): its row in `SPECIES` is `(drawing, one line,
   "what the player reads in the Spawn Matrix")`. The asset writer, the Spawn Matrix and the heart check find it by themselves.
7. **Find room by search, not by eye.** Try a few hundred sets of sites, keep the one whose plants stay furthest apart,
   write those directions into the cell file as numbers, then count crossings between plants and with the world's own prisms.

Then write it in the cell's file, one sentence each. `cell.py` refuses a cell without it:

- `ORIGIN["maker"]`: what made it, in the game's own terms.
- `ORIGIN["today"]`: which rule already does this at some size, with its section. Read the code or section; do not guess.
- `ORIGIN["needs"]`: the smallest change that would let the game make this cell by itself. Say it as a rule about all
  creatures or plants, never as a special case for this cell.

**Let the origin correct the picture.** It answers questions the picture leaves open:

- *What is missing?* A dead drifter has no crystal, so its crown is an open hole, and that hole became the line to fly.
  An empty shell has no tentacles at its mouth. A web has one sector its maker left open, and that is the door.
- *What is bone and what is flesh?* Only what stays goes in the world; what withers does not.
- *What lives here because of it?* Cast the maker where it can still be alive (bees in the comb, spiders in the webs),
  then what feeds on the plant or the remains, then what shelters in them.
- *Why this many, and why there?* Six drifters that followed one another died in that order, so the arms of one lead to
  the next. If no reason can be found for a placement, the placement is decoration: move it.

If nothing on the list fits, first extend a rule, then propose a new one. **A new or changed fundamental is Garrett's
decision** and goes through `/ecology`; ship the authored cell meanwhile, as a world that already happened.
`cell.py origins` prints every cell's three lines: where two cells need the same thing, build that first.

## 4. Cast it

Read the choices: `ls Assets/_SO_Assets/Lifeforms`, one line each in `Tools/Build/author_spawn_matrix_roster.py`.

- **Plants**: 7 or 8 species, each with a job (a carpet, a hanging fringe, a centrepiece, tall marks on the rim), in
  mixed elements. Mass plants are armoured and Charge plants are all danger, so Time and Space must feed the grazers.
- **One row for each species and element.** A cell's plant config is named by the two, so a second row with the same pair
  overwrites the first. For three sizes of one plant, use three elements.
- **`scale` matters more than count.** Shipped plants are 15 to 100 units tall beside a world 2,400 across: at their own
  size most vanish. `lifeforms.plant(species, element)` gives the true size; aim for 60 to 150 units where a pilot passes.
  Only phyllotactic and figure plants take a scale (`write` refuses others). A Mass or Space figure plant is already
  about twice the size of its Time form, so halve its scale. List a species and element once: a cell has one config for each.
- **Creatures**: 6 to 8 species that belong to the subject. Their configs are referenced, never copied, so they start
  at 4 and stop at 8. Mix sizes and ways of moving. The five oldest (Tadpole, Clawfish, QuadFish, Shark, Brittlestar)
  have one body for all four elements and are drawn from their prefabs. Bees come from a hive, a plant: list it in `HIVES`.
- **A living giant** (a shapeshifter colony that is always the same animal) is a row of `COLONIES`: `{"colony": <library key>}`,
  one of `NAMED` in `author_shapeshifter_cell.py` (add yours there, then `/shapeshifter-sync`). With a seat radius up to six
  swim inside the cell and never meet: keep the world to the eight cube-corner directions (`volvox.py`). Without one it
  circles outside: give `head` and `axis` for the pictures (`moths.py`). Its crystals are hearts, two colliders each.
- **A gap** you find goes in the lineup row's last field and, when it is wanted now, to `/flora` or `/fauna-maker`. Ship the
  cell without it; add it when it has a config for each of its four elements.

## 5. Look, and look again

```bash
python3 Tools/Build/cell_kit/cell.py look <key>             # every shot, plants and creatures in place, and a sheet
python3 Tools/Build/cell_kit/cell.py look <key> near,whole  # only some shots, for a quick turn
python3 Tools/Build/cell_kit/cell.py form <key>             # the same shots, every prism bright and outlined
```

`look` draws as the game does, in about 20 seconds a cell: faces that darken and slide apart with distance, the game's glow, the cell's own
core, wall, shards and sky. Laid beside `fly.py`'s photographs of Lantern Cages (2026-12-24) the two differ only in which team each part
got and how far the plants had grown. Judge a cell by `look`. Use `form` while you build a shape, to see how its prisms sit.

Open the sheet yourself. Take at least one shot of the whole cell, one along the flying line, and one from 100 units.
Do not run two at once: they share a build folder. Pass only when all of these are true:

1. A stranger could name the subject from the whole shot.
2. You can point to the line a pilot would fly, and it is open.
3. No part reads as a solid slab or a haystack. (Combwild's first draft was slabs: bigger cells, thinner walls and one
   sheet in place of two made it a comb. A ruffle of plates turning 24 degrees a step was a haystack; 10 made a ribbon.)
4. Plants and creatures can be seen from the flying line.
5. It looks like none of the shipped worlds and none of the other cells made here.

6. Its origin can be read from the picture, or at least nothing in the picture contradicts it.
7. **It is rich to fly, measured:** `python3 Tools/Build/cell_kit/richness.py <key>`. The picture from outside flatters a cell: twelve
   big things round a ball fill it, and a pilot between them sees the void. This flies 240 places and looks along the way.

   | | What it says | Good | The best |
   |---|---|---|---|
   | view | how much of the middle view holds something within 600 units | 15 | 25 or more |
   | bare | views that are nearly empty | 25 | 10 or fewer |
   | three | views with something near, in the middle and far, which is what depth is | 40 | 45 or more |
   | close | prisms that pass within 90 units of the wing | 4 | 10 or more |

   When it was first run (2026-12-24) the middle cell of 35 had view 14, bare 28, three 20 and close 0. Brain Coral, Rose, Gill Hall and
   Medusae came out best. What moves the numbers is the setting: ground on the core that belongs to this cell alone, something
   between the big things, and something small along the line to fly. Adding more of the subject moves them little. These are
   a floor and not a score. A cell that is all line (Whale Fall) may stay under `view` if `three` and `close` hold.
8. **It fits everywhere:** the world under 11,000 prisms, or a voyage lays only part of it, and `crowd` plus the hearts under 1,200.

### See it in the real game (what `look` cannot show: growth, creatures living, what the spawner really does)

```bash
dotnet build Port/src/CosmicShore.Player -c Release      # once, a minute or two; again after C# changes
python3 Tools/Build/cell_kit/fly.py <key>                # the real game, the cell's own SHOTS, on the right of look's pictures
python3 Tools/Build/cell_kit/fly.py <key> --grow 150     # the plants after two and a half minutes
```

It plays the game's own code in Amoebius, offline, and takes about a minute a cell. Run one at a time. What it showed the first time:

- **A prism is only itself close by.** The prism shader (`DistanceSpreadAndColors`) darkens the bright edge and pushes the faces apart with
  distance, fully at the root of the materials' `_SqrDistance`: 316 units while that is 100,000. Past it a prism is a dark swollen block, so
  gaps of a few units close and a tiled skin becomes one plain surface. A cell is 1,200 in radius: most of what you see is past it. **Say what must
  be read from afar with outline and blocks of colour, and keep fine work for the places a pilot passes within 300 units.**
- **The wall and the sky must be quieter than the subject.** They are the cheapest thing to change and often the whole fault: nine finished
  cells that looked cluttered needed no new prism, only these (2026-12-24). Three rules held every time. An open wall in thin dark lines
  (Veins, Roots, Foam) beats a coat of small pieces (Canopy, Scales, Cilia) whenever the subject is itself made of small pieces. A wall, core
  or sky with the subject's own pattern hides it: combs on Honeycomb, a lattice sponge between a lattice core and a woven wall, twists of
  thread on a sky of fine mesh. A lacy subject wants a SOLID core to stand against. Draw four choices of the `whole` shot side by side before
  touching the form. `cell.py try` does it.
  `cell.py atlas` puts every cell on one page: look there first, so that a new cell resembles none of them.
- **Neutral blue is the backdrop's own colour.** Near, its pale edge shows; far off it sinks into the wall. A subject drawn in it disappears.
- **Creatures glow.** Their limbs are the brightest thing in the cell, so where they gather is where the eye goes.
- **Living plants start from nothing.** A big one can take minutes to stand, so the cell must hold up before it does. A Space plant grows
  slowest: Thistledown's seed heads, the subject of their cell, took five and a half minutes. Put `"pace": 0.25` on the plant to grow it
  in a quarter of the time in this cell only. Aim for a subject that stands in about a minute and a half.
- **A living plant can stand at the wrong size and no count will say so.** The game sized every scaled stem-and-leaf plant as chips, at 4% of
  its drawn mass, for as long as these cells existed. After adding or changing a plant run `python3 Tools/Build/check_flora_live_growth.py
  <species>`: it now compares the mass that stands with the mass drawn. A plant in a cell states its scale, 1 included; without one it keeps the
  old garden look, chips and all.

### What the cells so far have taught (read the page you need, not all of them)

Nearly three hundred lessons, each from a cell that was drawn, flown and looked at. These ten decide most cells:

1. **Let the core be somebody, or the middle of the thing.** The core is the brightest thing in every cell: ask first what in the subject it is.
2. **One great subject that holds the core beats six copies round it.** A thing everybody has held reads from its outline alone.
3. **Not one more pale ball in the dark.** Give the largest surface to a team, keep the pale blue for lines and edges, and change the outline.
4. **One team to a kind of thing or body part**, never the three in turn. The subject alone wears its team.
5. **Search with the whole story before drawing** (`cell.py near`, `cell.py names`, plain words and proper ones). 0.20 or more: read that cell.
6. **Half as many, twice as big.** When a crowd turns to noise this cures it more often than anything else.
7. **Quiet the wall, the sky and the motes before touching the form.** They are the cheapest things to change and often the whole fault.
8. **Cut it open toward the pilot**, with a pale edge on the cut, and turn flat faces to the first view.
9. **What stands behind the core is hidden by it**: put wings, collars and pictures out to the sides, above or below.
10. **Cast and dress every cell for itself.** Never copy PARTS, FLORA or FAUNA from the last one.

| When | Read | Size |
|---|---|---|
| Choosing a subject; making sure it is new | [lessons/SUBJECTS.md](lessons/SUBJECTS.md) | 14 KB |
| Shaping what stands round the core | [lessons/OPENINGS.md](lessons/OPENINGS.md) | 14 KB |
| Many of one thing; ropes, nets, pipes, hoops | [lessons/PATTERNS.md](lessons/PATTERNS.md) | 14 KB |
| Animals, people, faces | [lessons/BODIES.md](lessons/BODIES.md) | 6 KB |
| Teams; `volumes differ`; muddle | [lessons/COLOUR.md](lessons/COLOUR.md) | 13 KB |
| Floors, plants, creatures, bare places | [lessons/GROUND.md](lessons/GROUND.md) | 12 KB |
| Core, wall, sky, motes; a batch side by side | [lessons/DRESSING.md](lessons/DRESSING.md) | 4 KB |
| SHOTS and a clear way in | [lessons/VIEWS.md](lessons/VIEWS.md) | 3 KB |
| `write` refuses something; sizes and traps | [lessons/KIT.md](lessons/KIT.md) | 5 KB |
| A forest, dunes, ice, a storm, any place | [PLACES.md](PLACES.md) | 12 KB |
| A cave | [CAVES.md](CAVES.md), then its own index of topics | 4 KB |

A new lesson goes in its page under `lessons/`, never here. First look whether the page already says it: sharpen that one instead.

## 6. Write it into the game

```bash
python3 Tools/Build/cell_kit/cell.py write <key>            # assets, prefab, layout (in Parked/), a waiting marker; prints the budget
python3 Tools/Build/cell_kit/cell.py --check                # the ship gate: every cell equals its Python and is flush
```

`write` refuses a world that clips, enters the nucleus, favours a team, or overspends the collider budget, and works the
phase ladder out from the measured world and its grown cast. Never edit what it wrote; edit the Python and write again.
In Unity the world is `SpawnableAuthoredWorld`, which reads the layout file its prefab names.

When a cell's cast changes, delete the old species' `... Flora Config Data.asset` and if the cell was listed on this branch, rebuild `EcologySpeciesCatalog.asset` from the trunk's copy,
or its row stays in the list unused.

**Several people make cells at once, so a new cell WAITS.** `write` leaves the lists every cell shares alone (the Cell Selector and
voyage lists in two scenes, the world library, the species catalog) and drops a marker, `cell_kit/waiting/<key>`; commit it. Two cell
branches then share no file: neither has to rebuild when the other lands, and `git merge` is enough to take the trunk in. `write`
refuses a KEY or a NAME that bleeding-edge has for another cell, so `git fetch` first.

**A waiting cell's files are in `Parked/`, not `Assets/`** (`Parked/README.md`, `cell_kit/parked.py`). Unity imports every file
under `Assets/` on every collaborator's machine, reached or not; on 2026-12-28 waiting cells were half of them and every pull cost
ten to twenty minutes in the editor. `write` puts a waiting cell under `Parked/_SO_Assets/Cell Configs/<NAME> Cell/` and
`Parked/_Prefabs/Spawnables/`, with its `.meta` files; commit them there. Never move a cell by hand, and never spell a cell's path
in kit code: ask `cell.layout_path(m)` or `parked.find(...)` (a path spelled with `Assets/` reads nothing for a waiting cell and
says nothing; `parked.py --check` fails on one).

**A branch cut before 2026-12-30 has its cells under `Assets/`, and a plain `git merge` of the trunk is no longer enough for it.**
Git merges such a branch without a conflict, and its checks were green before the change, so nothing stops it landing waiting cells
back under `Assets/`; the guard's "Check every waiting cell is parked outside Assets" then turns the trunk red. Before the branch
is merged: take the trunk in, then

```bash
python3 Tools/Build/cell_kit/cell.py park            # moves the cells and stages the moves; then commit
python3 Tools/Build/cell_kit/cell.py park --resolve  # only if the merge left unmerged paths in the cells' folders
```

`park --resolve` is for a branch that added or deleted files INSIDE cells that already waited (a recast): git reports each added
file as a conflict of location and each deleted one as rename/delete, and leaves the deleted files on disk. **Never `git add -A`
those**: it commits back every file the branch deleted, each with its `.meta`, and no check but `cell.py --check <key>` sees them.
`--resolve` keeps what the branch added and removes what it deleted; `merge_trunk.py` runs it for you. Then `cell.py --check` a
cell or two of the branch.

New plants and creatures wait the same way: `python3 Tools/Build/author_ecology_species_catalog.py --wait` drops a marker per species
in `cell_kit/waiting/species/` and leaves the species catalog as the trunk has it. Only the listing below writes that file.

A waiting cell is in the repository, outside the Unity project, and in no menu. Listing a cell moves its files into `Assets/`, so
from then on every collaborator's Unity imports them and the build takes them: **list the cells a person wants played, by key.**
Which cells, and how many, is a person's decision, never a session's.

```bash
git fetch origin && git checkout -b claude/list-cells-<date> origin/bleeding-edge
python3 Tools/Build/cell_kit/cell.py list <key> ...    # these cells: into Assets/ and the four lists; removes their markers
python3 Tools/Build/cell_kit/cell.py --check <key> ... # each still equals its Python (if not: cell.py write <key>), then /ship
```

A keyed listing also lists the waiting species its cells name (a listed cell with a creature the species catalog cannot name
releases it on a guest's own machine only). `cell.py list --species` lists every waiting species and moves nothing.
`cell.py list --all` lists every waiting cell: thousands of worlds into every editor's import and into the build, so only when a
person asked for exactly that, said in the pull request. A bare `cell.py list` is refused.

**What a listing pull request looks like**, per cell: about fifteen renames `Parked/` to `Assets/` with no change of content, one
marker deleted, one handle added under `Assets/Resources/OnDemand`, one row in `Menu Cell Catalog.asset`, `Voyage Cell Catalog.asset`
and `WorldLibrary.asset`, and its plants (and any waiting species it names) appended to the species catalog. For each waiting
species the cell names, also one marker deleted under `cell_kit/waiting/species/`, and for a creature its handle added under
`Assets/Resources/OnDemand`. No scene changes. Anything else in the diff is not the listing.

Look for an open listing pull request before you start one. Unity sees a waiting cell for the first time when it is listed:
`SpawnableAuthoredWorldTests` and the baseline measurer do not cover it before. `fly.py` needs nothing: it moves the cell in,
flies it and moves it back. To fly a waiting cell in Unity, run `cell.py list <key>` in your own tree and do not commit it. Taking
that back is four steps, in this order, because `list` also deletes the marker and writes a handle, and either one left behind
keeps the cell under `Assets/`:

```bash
git restore --staged --worktree -- Tools/Build/cell_kit/waiting "Assets/_SO_Assets/Cell Catalogs" Assets/Resources/WorldLibrary.asset Assets/_SO_Assets/Lifeforms/EcologySpeciesCatalog.asset
python3 Tools/Build/on_demand.py              # removes the handle no list names now
python3 Tools/Build/cell_kit/cell.py park     # the cell goes back to Parked/
git status                                    # must be clean
```

That is for a cell that is committed. One you wrote in this session and have not committed has no marker in git to restore:
after the first two steps run `cell.py write <key>` in place of `park` (it puts the cell back in `Parked/` and writes its marker).
`park --resolve` settles only the move's own conflicts, under `Parked/`; a conflict on a hand-made cell or prefab under `Assets/`
is left for you, and `park` waits until it is settled.

**A new species still writes one shared list**, the Spawn Matrix, so two species branches take turns; a cell branch never meets it. For such
a branch, and for one that listed its cells the old way, never resolve a list by hand:

```bash
python3 Tools/Build/cell_kit/merge_trunk.py            # merge bleeding-edge, take its lists, write yours into them again, check
python3 Tools/Build/cell_kit/merge_trunk.py --rebuild  # the same without the merge, after you resolved what it left to you
```

Then run `/ship`. No Unity runs here, so say so, and give the person these hand tests: open Menu_Main, Toy Box, Cell
Selector, pick the cell; watch it build, fly the line, see plants stand on their ground and grow, see each creature,
watch the frame rate in the densest place.

## 7. Where a cell can be used

| Place | How it gets there |
|---|---|
| Toy Box, Cell Selector, Arkway | `list <key>` appends it to `Menu Cell Catalog.asset`, which Menu_Main's Cell reads (the scene does not change) |
| Voyages | `list` appends it to `Voyage Cell Catalog.asset`, so the open sea can draw it. To make it a location's own world, put `"world": "<NAME>"` on the location in `Docs/Voyages/voyage_slice.json` and run `Tools/Build/author_voyage_assets.py` |
| Arena, arcade | `list` adds it to `Assets/Resources/WorldLibrary.asset` with clear starts for 1 to 9 pilots; the launch panel offers it in Broadside, Brood Rush and the duel games |

Nothing in that table needs work for a new cell. Two things to know (`Docs/WORLDS_IN_MODES.md`):
- Stay under 11,000 prisms and voyages lay the cell whole. Over that they lay a part of it, and a thinned figure reads as dots.
- `write` fails when no spawn ring has room. Open the crowded side of the world a little; do not lower the clearance. For a world
  walled all round, `room.open_starts(w)` as the last line of `build` takes out the fewest prisms that will do (`room.py`).

Unreleased story stays out of the repository: a cell's name and description say what is seen and done, nothing more.
