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

- **Ask how much of the core shows** before choosing one: `cell_parts.py covered <key>`. Under 40% covered, take a rare core that fits the subject. Over 65%, a new core is wasted; think about the wall, the sky and the motes.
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

It states `KEY` (the file's name), `NAME`, `DESCRIPTION` (one or two sentences a player reads: what to do there; no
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

**The setting** (`detail.py`: `streams`, `scatter`, `falls`, `wander`, and `Room`, which says where there is space). Six cells went from bare to
rich with it in one day. What worked:

- **Ask what the subject would lie in, drop, or leave behind,** and draw that. A whale lies in rippled ooze with bone worms on it. A
  shell lies on scallops, and its last air leaves in strings. Spiders keep a tangle, funnels, young webs and wrapped prey. A thistle
  stands in grass combed by the wind that takes its seeds. That is what makes the ground belong to one cell. The other half of a life is a good
  place to look: Medusae's floor is the polyps that jellyfish bud from.
- **Never give two cells the same ground.** It is what a pilot sees most of.
- **Quiet ground, loud subject.** The first ooze was in the teams' colours and swallowed the skeleton. Four ridges in five became the neutral
  blue and the bones came forward. The other way works when the ground IS the pattern: Peacock's teardrops nest all three colours.
- **Grounds taken so far:** rippled ooze (Whale Fall), scallops (Nautilus), silk funnels (Orb Webs), combed grass (Thistledown), needle litter
  (Cones), nested teardrops (Peacock), barnacles and sea stars (Anemones), fern hearts and fallen fronds (Fiddleheads), a coat of small
  feathers (Plumes), beads on a string (Double Helix), coral rubble and feather stars (Sea Fans), cracked sea ice (Curtains), a meadow (Combwild), rings
  on water (Lotus), glass felt (Glass Sponge), frost ferns (Snowfall), drowned leaves (Frogspawn), ooze of tiny shells (Radiolaria), mirrored
  rosettes (Diatoms), bark and cocoons (Moth Court), pond threads and desmids (Volvox), sand dollars on edge (Urchins), curls of ink over a
  midden (Kraken), by-the-wind sailors (Siphonophore), beetle galleries (Bracket Wood), clover (Fairy Rings), budding polyps (Medusae), spore prints
  (Trumpets), stinkhorn eggs (Lantern Cages), curve-stitched stars (Stringwork), a creased globe of paper peaks (Paper Cranes), ripples combed by a
  wingbeat (Wingbeat), panes fallen from a wing (Glasswing), the court in small (Metamorphosis), a wall pierced by eight-sided pores (The Living Cell). Add yours.
- **A coat lies one way.** Lay small repeats along what they grew by: a wind, a current, rings, contours, strands (`wander`, `streams`). The
  same tiles placed evenly by `fibonacci` read as confetti, and so do colours dealt out in turn. Colour by region or by vein.
- **Three sizes.** Something as tall as a third of the way to the subject (turret shells, young pines, scrolls), something the size of a
  vessel, and grain that passes the wing.
- **Fill the poles.** A ring or a coil leaves two bare caps. `scatter(..., ok=lambda d: abs(d @ axis) > 0.4)` puts the middle size there.
- **The cell's own creatures eat it, the thickest place first.** In a calm cell every grazer heads for the densest mass that is not its own
  colour, so a herd opens one hole at a time. Twenty-four grazers took a sixth of Stringwork in five minutes, one whole stretch of tunnel
  within two (measured in Amoebius); Combwild, whose bees and plants build as fast, ended three minutes heavier than it began. That is the ecology working, not a fault: do not thin the cast to stop it. Look at `fly.py --grow 120`
  as well as at the first second, and see that the cell still reads with a hole in its thickest part: a line repeated eight times does.
- Lay at 430 or more from the middle: `keep` refuses a prism whose corner is under 416, and a whole floor can vanish without
  an error. A plate at 431 with a side over 25 is refused, so ground needs 416, half its diagonal and a little more. `look`, `form` and
  `write` name each part that lost prisms (`refused: crust 900 of 1,200`): read that line before you wonder where a floor went.
- **A clear animal is a net, not a skin.** Lay two sets of thin ribs that cross in diamonds, 18 units apart in depth, and put solid
  organs inside in another colour (`waterflea.py`): it reads as glass from outside and as a room from inside. Leave a real way in.
- **Cut a machine open.** The Smallest Motor was hidden by its own skin until a wedge of the skin was left out, as in a textbook drawing.
  Put the first camera in front of the cut.
- **One subject at many moments** is a cell of its own kind (`somersault.py`): the same body in eight poses round a ring, each pose leading
  into the next. Keep the ground it stands on thin and low, or it hides the movement.
- **Give the subject the empty space.** The Haul began with five small walkers among three tracks and nobody could find them. Three giants on
  one track, alone in their colour, read at once. When the subject gets lost, take things away before you enlarge it.
- **A busy wall makes a sparse form look empty.** The Fold on a Honeycomb wall looked like scattered scraps; the same form on Veins read
  at once. When a form is made of a few separate pieces, choose the thinnest wall before you add more pieces.
- **A place rather than a thing** (a cave, a forest, dunes, ice): read [PLACES.md](PLACES.md) first, and [CAVES.md](CAVES.md) for anything seen from inside. It holds what made each kind read and what failed.
- **A thick rod on the core** needs a radius of 419 plus half its diagonal.
- Count by part before trimming (`collections.Counter(w.tag)`), then cut what is many, small and far from the line.

Lessons from the pictures so far:

- **One great subject that holds the core beats six copies round it** (Pearl, World Turtle, Pitcher). When copies leave the space empty, use
  fewer and join them with one long line to fly.
- **One closed line that carries the flight beats a scene.** A knot, linked rings, a one-sided band, a rolled sheet and a chain of barrels each
  read at once from outside and give an obvious way through. Compute such a form, do not sketch it: Hopf rings, a trefoil and a Moebius band
  came out right first time, hand-placed heads took three tries.
- **Fill bare views with more of the cell's own story** (eggs, shed ice, ant ropes, vines), never with scatter. `richness.py` found 20 to 38%
  bare in cells that looked finished from outside.
- **A square prism is no butterfly wing or feather at arm's length.** Many small winged things read as confetti.
- **Colour by angle, in 6 or 9 sectors,** keeps the teams even. Colour by nearest axis can end near half.
- **Many small things with a shared grain are the richest of all.** Bait Ball scores view 28, bare 0, three 71.
- **Give each vein, petal or panel to one team, and count them in threes,** so the teams balance without thinning anything.
- **Weaving over and under:** move each strand out by A cos(pi x crossing), A near 5.4 for strands 2.8 thick.
- **A thing made of repeats is recognised by how the repeats change.** Ribs that shorten, rooms that widen, branches that
  thin. The first Nautilus widened three times over two turns and read as a pipe; ten times over 1.3 turns made a shell, but one that was a
  thread for most of its length. Five times in one turn, stout from the start, fills the cell. Spend the prisms where the pilot is.
- **Loose pieces need an order too.** 280 rungs strewn through Double Helix hid the twists. Strung into sixteen short lengths that still turn,
  the same rungs say what broke. Lay debris as pieces of the thing it came from.
- **Look down the way in.** Nautilus's best view was one no camera had been pointed at: straight into the mouth, door inside door inside door.
  For any hollow subject make that a shot, and make the inside worth it.
- **Open the subject up.** A closed shell is a wall. Cut it where a specimen would be cut, and the inside becomes the view.
- **Thin and many beats thick and few** for anything grown: twice the twigs at three quarters the width made the fans lace.
- **Rotate the three colours along a repeat** (rib by rib, room by room) when a cell has one subject; give each subject
  its own colour when it has several.
- **Flat faces are the best buy there is.** `detail.facet` fills any flat, convex face. Give it a `border`: without one every slanting edge is
  a staircase, and the same crane went from scrap to folded paper with that one change. Twelve folded sheets cost 3,500 prisms and read from
  across the cell. A face seen only edge-on vanishes, so open thin parts (a neck, a tail) into a V. Colour a creased ground by its peaks.
- **Straight threads draw curves, but only between two sticks that never meet.** In a flat sail every thread crosses every other, and `settle`
  cut half of them. Set the sticks askew and the sail is a saddle whose threads all pass clear: 97% survived. Lift each thread of a small
  flat star by its own thickness for the same reason.
- **One colour to a kind of thing.** Ten older cells striped every limb in all three teams, and nobody could find the animal. `detail.paint(w,
  scale=C, belly=A, leaf=A)`, called last in `build`, gives each part one team and keeps its pale lines. Measure the volume of each part first and share
  the parts out so the teams come out near even: `settle` thins and recolours the heaviest team, and stray tiles of the wrong colour are its mark.
  Give a wall or a body too big for one team scalloped stages (Pitcher) or bands along it (Pangolin's back, flank and belly).
- **Share out teams by weight, not by index**: biggest body first, each to the lightest team so far. Dealt by index, Banyan Court's thinnest team kept
  0.51 of its tiles; dealt by weight, 0.98.
- **Leaf walls are herringbone** with the tips standing off. Leaves tiled square read as brick. A bright sky (Hearth) behind a roof with gaps is light
  through leaves. **A change of scale is a new place**: moss as tall as trees, the inside of a trunk.
- **Strips follow the edge of an outline**, never run in rows across it: diamonds and sails keep clean edges. Toward the point of a cone use hoops of
  fewer panels, since upright gores crush each other there. Colour a maze of stairs by which of three axes a face looks along.
- **A plate near the core stands at 416 plus half its diagonal**: a floor of 90-unit keys had to go to 471.
- **Catch the subject in the middle of doing something.** A cell splitting, a spring half of which have just snapped shut, a bear in
  mid stride with its old skin behind it: the moment gives the parts their reason, the colours their sides (one half gold, the other
  purple) and the pilot a story to fly along. Two states of one body side by side (open and shut) explain it better than detail does.
- **One large animal reads best when its pose gives the core a job**: a frog's swollen throat, a scarab's ball, a hermit crab's shell, the thing
  a swan carries between its wings. Choose the pose for what the core will be, then draw the animal.
- **Short of one team's volume? Give that team its own thing to be**, not a stripe: Water Bear's purple became the moss's spore capsules
  and the shed skin. The capsules then fill the empty air between ground and wall.
- **A subject of many parts** (The Living Cell): give every kind of part its own silhouette (ball, capsule, bowl, sheet, tube) so it is known before
  its colour is. Nested shells look like one ball from outside: cut a wedge out, each layer cut further back than the one within, and aim a picture into it.
  A long case with a pleated inside needs a window at least 90 degrees wide.
- **One thing turning into another** (Metamorphosis): paving slabs, birds locked edge to edge, a flock. Give every slab the same bent line on
  its four sides, turned over, and bend it a little more each row: the slabs fit at every step. Once a piece is free of its neighbours, let it go
  on to its true shape; a shape that must tile is only ever half an animal. Then bring the end back to the start, and the cell is a cycle.
- **Lines before faces.** `settle` cuts whichever prism came later, so lay joints, leads and rims first and trim the faces to stop short of them.
- **`detail.panes` with `facet(..., fill=False)`** cuts any outline into cells that meet edge to edge and leaves some open: wings, leaded glass.
- **One body at many moments** (Wingbeat: 96 pairs of wings, eight beats) makes a still world move as the pilot does. Let the far part lag the
  near part, a hand behind its arm, or it reads as a fan.
- **Colour an animal by body part, one team a part, with neutral blue only as its border.** The Chameleon in eight bands of three colours
  vanished into its tree; hide, bough and leaves in a colour each, it reads at a glance. Thirty-four striped birds became a flock as twenty
  larger ones, one colour each, all facing one way.
- **A made thing with one clear mechanism reads at any distance**: meshing gears, dominoes mid-fall, a loom's parted threads. Derive it from an
  exact fact where there is one (Clockwork's tooth counts follow from the angles of a cube), and every tooth finds its gap.
- **Two flat faces turned to the main camera beat any amount of body.** Two Wheels, a rotifer, was a tangle while its wheels faced up; turned to
  face the way in, like two flowers, the whole animal read at once. Find the subject's round, flat part and point it at the first shot.
- **When the subject has three kinds, give each kind a team and everything else goes pale.** Where Light Lands: three kinds of cone in three
  colours among pale rods. It is the clearest use of three teams so far, and the pale ones make the colours look brighter.
- **A tunnel made of stacked rings** (disc plates flat across the way, each course turned half a plate) is the best tunnel the kit draws: every
  edge glows and the far end stays in sight.
- **A gap in the shell should show the core.** Something Sweet was a closed bud until every other leaf lost nine courses at the waist.
- **`W.resample(P, step)` takes a spacing, not a count.** Name windows, hoops and sites by course only after printing `len(P)`.
- **Draw the thing you can't see.** Due North is a small swimmer, and what fills the cell is the field round it: lines traced through a real field
  (`pull`, two poles), a rail either side to ride, and a dust of filings turned along it. An invisible force, traced step by step, gives long clean
  curves that never cross, which is hard to design by hand. Flow, heat, sound and scent are still free.
- **The seam of a tennis ball is the best closed track on a sphere.** `a cos t + b cos 3t, a sin t - b sin 3t, 2 sqrt(ab) sin 2t` (a + b = 1, b near
  0.24) goes everywhere, never meets itself and never turns sharply. A Thousand Teeth lays a whole belt along it, and one lap shows the whole cell.
- **Tall pairs that lean in and almost meet make a tunnel you can leave.** The slot overhead is the way out, and the row of tips draws the line ahead.
- **Repaint before you rebuild.** Of 200 older cells looked at together, the ten weakest all had a good form dealt out in three teams. One
  `detail.paint` line each, thing by thing (dragon gold, roofs purple, walls cyan), fixed all ten; no form was changed.
- **One great round sheet behind the core reads from any distance.** All Bluff, a frilled lizard, holds the core in its open mouth with the frill
  spread behind it, and needs only about 6,000 prisms.
- **Give the ground the team its subject uses least.** An anteater vanished on orange ground that matched its tongue, and stood out on violet.
- **The dark sky is worn out as an answer.** `Abyss` is on more than a third of all cells. Take it when the form is made of thin lines; under big solid
  bodies choose one of the other skies, or the cells start to look like one another.
- **Two sides are two colours, and the ground is the third.** Endgame's chessmen had gold collars on blue and purple bodies and read as jars; one
  colour to a side, the board in gold and pale, and they were chessmen from across the cell. Mind the Gap's two nerves did it from the first draft.
- **Colour by function**: one colour a wheel, or by the way a face points. A change of colour every few pieces is confetti.
- **A hollow animal is two cells in one**: the core sits inside the coat or the skin, and the opening is centred on the core so it shows from the
  front. Close a muzzle with `bodies.py`'s `lay` over its last quarter; `tufts` leaves a hole at the tip.
- **Judge a face alone before the whole**: only the animal built, from about 1,000 units, a 38 degree lens. Six faces in a row were wrong the first
  time, and the wide views hid it. Turn a head along the wall or over the shoulder, never at the wall: the camera has no room to step back.
- **Clear the face before drawing the body.** From the main camera, compare the angle of the head with the angle of the near arm: six first drafts
  had an arm across the face, and moving the shoulder's path cured each. A face reads best as a flat disc of rows whose markings are picked plate
  by plate (a raccoon's mask, a panda's patches) with a stepped snout in front. Animals patched or ringed by nature read at any distance.
- **Keep the cone in front of the main view empty** of branches, plants and wind. It did more for two animals than any change to the animal.
- **`cell.py muddle <key>` measures it**: how often neighbours in one part wear different teams (0 is one colour to a region, 0.67 is chance).
- **A small part on a big one needs `land.first(w, "eye", ...)` as the last line of `build`** (before `room.open_starts`). A sweep of all 348 cells
  found a fox with no eye, umbrellas with no tips and a mistletoe with no berries, twenty-six cells in all, and that one line mended most. A part
  that loses three quarters of itself now fails the cell. Parts that crush each other (petals, seeds, toes from one root) must start further out.
- **`cell.py lost <key>` finds the parts that are not there.** Of two prisms that clip, the kit shrinks and then removes the later one.
  A survey on 2026-12-24 found a woodpecker with no wings, an owl without most of its eyes and an avenue with a third of its leaves. `look`, `form` and
  `write` print a NOTE for any part that loses a quarter. The usual cures: lay the small telling part (eye, tooth, ear) BEFORE the hide it sits on, or
  lift it off the surface by half its thickness; give overlapping leaves a layer each (offset along the normal by more than their thickness);
  make nested petals and leaves patches of one bowl round a shared middle, with angles that add up to less than a full turn (3,206 prisms lost
  before, 58 after, in the Cabbage Patch).
- **`wood.sheet(w, f, us, vs, dom, skip)` lays any surface as one grid**, so nothing in it overlaps: a bract, a sail, a torn banner, a bowl. `skip` leaves out
  the windows and doors. Prefer it to scattering plates over a curve.
- **Let the subject wear the core.** The core is the brightest thing in every cell, so ask what it could BE before asking what goes round it: a record's
  label (Side Two), the spores in an earthstar's bag (One Drop of Rain). Leave two or three windows so it shows.
- **Scale the ground up until a pilot flies among it.** Nothing Sticks began with 330 small pegs and read as beads on a ball. Half as many, three
  times as tall, made towers to fly between, and the same prisms filled the cell out to the wall. Cut the road as a valley: colour alone did not show it.
- **When one part outweighs the rest, give it two teams and what you ride the third.** One team to all the spires of Rope Bridges failed the balance of
  volumes. Two for the spires and one for every bridge, ledge and pennant passed, and the bridges show from anywhere.
- **Look at a repaint beside the old picture, and undo it if it is no better.** Trees whose twigs and needles mix finely (Spruce Towers) read
  better with one team to a tree.
- **Two simple things that hold each other beat one complicated thing.** Hitching a Ride is hooks and loops and was right on the first drawing: each
  loop is also a gate to fly through, and the picture explains itself. Then pick the wall that belongs to the subject (hairs, for a fleece).
- **From forty forests** (the forest thread, 2026-12-25):
  - One familiar made thing, hollow, wrapped once round the core, reads at a glance: a snowman, a pram, a bell, a watering can. Flat stacked pages
    never read, after three redraws.
  - Subject in one team, its trim in a second, what grows round it in the third. Where several like parts stand side by side (nine reeds, the panels of
    a parachute), alternate two teams, or they melt into a wall.
  - A hole shows the core only if it lies on the straight line from the camera to the middle: work out its direction from the camera's position.
  - Balancing thins the heaviest team to a fifth at most, so give that team plates 10 to 15 thick from the start and they stay solid.
  - Turn a rod's wide face to the camera with `normal=`, or a thinned trunk vanishes edge-on. Keep trees and tall grass 330 to 560 from every shot.
- **A coil of coils gives a long flight with something to look at.** One small part repeated along a line that itself winds round the core (Two Metres:
  thread on a spool, spools in a tunnel, tunnel round the core) reads at all three sizes. Break it once: the stretch let down is what people remember.
- **A body made of different stuffs reads by its bands.** Everything It Found is one tube, but stone, reed, sand and shell each have their own team,
  size and lay, so the ride through it changes every few seconds.
- **Colour a crowd by material, not by turn.** Trees, soldiers or mills that take the three teams in rotation dissolve into confetti. One team to the
  timber, one to the rock, one to the ore: Old Workings became a mine with a vein to follow. Thirty more woods and towns were cured by one
  `detail.paint` line each on 2026-12-25, with no form changed: bark, leaf and fruit in a wood; wall, tower and roof in a town. `cell.py look` and
  `write` now print a NOTE naming every part that is shared out between all three teams. Before painting, add up each part's volume: the smallest
  team needs about a fifth of the largest, or the volumes cannot be made equal. The cure fails where the plants are thin and tangled (Bramble):
  there, one team to a whole plant reads better than one to a leaf.
- **`cell.py muddle` scores how mixed the colours are inside each part.** Over 0.2, look at the picture. Bands that are the subject may stay (Arches 0.35, Paperfold 0.60); stripes across a body may not: Moth Court's
  moths, Whale Fall's ribs and Contour Peaks' mountains all appeared once each wing, half ribcage or mountain had one colour and pale lines.
- **When one thing is the subject, let nothing else wear its team.** A lost aeroplane was a grey tube among trees until no tree had the
  metal's colour. A wall that is itself a crowd (Plumage, Ripples) hides flowers the same way; Veins does not.
- **A manufactured thing is one colour and white.** A carousel's canvas, a snow globe's base or a thread's beads in all three teams is confetti;
  in one team with pale stripes it is recognised at once, and the next ride along takes the next team.
- **Colour a machine by material**: keys, ink and brass each took one team in Carriage Return, and steel and paper stayed pale. Of many like
  things (ships, kites), each takes one team from end to end. The ground under them goes pale, with a coloured line here and there.
- **Two teams meshed on a third** (The Strainer: purple and orange fingers round a blue pipe) stay clear at any distance, because each team
  keeps to its own strip. A pipe reads from outside by what grips it, and from inside by its rings: 110 u across is the least to fly.
- **Cover a bright core that fights the subject** with a casing the subject would really have, rather than trying other cores.
- **An even step picks one kind of site.** `(A, B)[k % 2]` in a loop that steps by 8 sows only A; use `k // 8 % 2`.
- **One great hollow subject wrapped round the core** beats a crowd of small ones, and needs only 4,000 to 9,000 prisms (The Walnut, The
  Green Man, The Grown Ship). Give it a way in, a way through and a way out.
- **Pale is for what stands behind the subject or trims it** (a page, a wall, icing, steam), never for the subject itself.
- **Keep a sky's clouds faint.** They come in the prisms' own cyan and purple: the Nursery sky hid 38 cells until its clouds were cut to a third.
- **A pose that holds the core reads from everywhere**: arms round it, a pouch under it, jaws either side, necks closing round it. A standing
  animal too tall for the cell fits when its back follows the floor and its neck goes up beside the core.
- **Stripes read when a whole row changes colour**, not single plates. Rings on the floor going out from the feet point at the subject.
- **`volumes differ` after a fair-looking layout** usually means the thin team's prisms were dropped for overlapping: spread them out before
  you thicken them. Struts of a truss that cross in pairs lose one of each pair, so stand every second one a little further out.
- **`bodies.first(w, "eye", "tooth", ...)`**, called once after the subject is built and before `plots`, moves small parts to the front of the
  list, so the hide gives way to them. Parts fanned from one root (feathers, toes) still crush each other: start each a little way out.
- **A ring of moments is a flip book.** One Throw sets twelve stages of one movement round the core, so the pilot's own flight plays it.
  Give each stage the same seat and size, and change one thing.
- **One field over the whole world gives a cell a story that can be flown**: a fright that has shut half the leaves, one bearing every fan
  stands on, one wind.
- **`cell.py muddle` only points.** Three Downs scores worst of all and is right: a step there is one pilot's floor and another's wall, and the
  colour says which. Look at a picture before you recolour.
- **Parts of very different weight cannot each have a team**: the balance step thins the heavy one to a fifth. Give each whole plant, burst or
  gallery one team instead, spread by weight. Something that must be seen inside another (a seed in its husk) needs a team nothing round it wears.
- **Read the "refused: part n of m" lines of every `write`.** Each one is a hole. Thirty-four parts had gone missing this way, eleven of them whole:
  Bracket Wood had no crowns and the great bat hung from nothing. A part that loses over a quarter now fails the cell; if the ball is meant to
  slice it, name it in `CUT`. A flat tile fits from about 424 up, a leaning one needs half its length more.
- **Bend what stands behind the core round it.** A fan, a hood or an ear on the far side looks small from the main view; make it a shell that reaches
  forward past the core on both sides.
- **Rooms that open into rooms: overlapping balls, not a frame of struts.** Straps along the edges of a foam read as scaffolding, and torn panes as
  confetti (Rising, three tries). Draw each room as a ball in hoops round its widest doorway, leave out every plate inside a neighbour, and put a thick
  rim of another team round each doorway: the rims say where to fly. Then count the doorways and swell any room with fewer than two.
- **Order needs lines, not only things in rows.** A grid of balls read as a cloud until thin pale bars joined each ball to the next, and until every ball
  of a kind was the same ball turned the same way (A Pinch of Salt). Aim the main camera straight down the rows.
- **When one part is too big for one team, split it where nature does.** Pine trunks alone broke the balance; dark bark below and orange above, as real pines
  have, fixed it and looked better than either (The Crooked Wood). `paint` takes a function of (where, index).
- **A building wrapped round the core is a strong whole:** a few floors, winding walls between them, and corridors that run its full length (Rise and Sink).
  Leave it open at the end the camera sees, so that the storeys show.
- **`w.plate` takes the full width, thickness and length, never halves.** Halves turn rings, arches and wheels into dotted beads.
- **Keep the line behind each camera clear:** no tree within about 0.7 radians of the camera's bearing. One trunk near the lens hides the whole subject.
- **A pattern belongs on the outer wall, facing in.** A fingerprint wrapped round the core showed one ring at a time; turned inside out it fills every view
  and leaves the middle free to fly (Only One of These). Trace such ridges as level lines of one smooth function on the sphere, and close each ring.
- **Many copies of one long shape should all lean the same way.** Stacks of blood cells set at random angles crossed in X shapes and hid each other; all swept one
  way round the core they became a wheel (Four Minutes Later). A big flat wall wants the layers of the real thing, one colour rule for each course.
- **A folded or layered thing needs its cut edge drawn.** Cut it open on one side and run one bold line, in one colour, along the whole edge: shelves that read as
  floors became a fold at a glance (What the Breath Is For). Give the two faces of a sheet different colours, so you know which side you are on.
- **Search for the subject by every word it could go by, and read the answer before writing a line:** `cell.py names mitosis divid chromosome spindle`. It looks in
  the whole of what each cell says of itself, where the plain list shows one line. A second bacterium's motor and a second dividing cell were drawn in full because
  the search ran beside the drawing. If a double does get drawn, give the older cell whatever the new one did better (The Division's skin).
- **One everyday object, cut open, with the core as the part that is alive.** A tooth reads at first sight because of its outline, and every straw in its wall points
  at the core (This Might Pinch). Lay what runs down a tunnel in a spiral against the wall: it draws the eye along and leaves the middle to fly.
- **When a crowd turns to noise, halve the number, double the size, and lay a plain floor behind.** Seventy-four furred fingers over striped muscle were a blur; thirty-eight
  smooth ones, each going from one colour at the root to another at the tip over one pale floor, read at once (An Hour After Lunch).
- **A tree reads as a tree when each fork sends one bough in and one out.** Forks spread evenly at one distance from the core made a birdcage and crushed half the twigs;
  letting one child keep to the core and the other stray into the room gave depth, and nothing was lost (A Fair Trade).
- **One great shape with an outline of its own, on a dark sky behind a thin wall, needs very few prisms.** Someone Stirred the Sea has under 5,000 and reads from every side.
  A busy wall (Ripples) nearly lost it; an open wall with a dark sky gave it back.
- **Fur reads when it bends in waves.** Every oar leans by one sine of where it stands, so the coat shows bands from far off (Ten Thousand Oars). Oars all at one angle look like spines.
- **A rope shows its strands only while it is loose.** Ten threads wound tight are a log. Begin wide and let them close along the way (Pulled, Not Pushed), and never run it across the view of the core.
- **A curved skin is laid in rows, never on scattered points.** Plates on scattered points leave ragged holes and read as a
  heap of tiles. Trace lines along the pattern and lay plates down each line (The Horsefly's striped eyes).
- **Put the event at the edge of the cut.** A dent, a bite or a break in nested layers shows only where the cut crosses it (Something Landed). Move the cause there and every rim draws it again.
- **Make the arms of one animal uneven.** Eight equal arms read as a flower; the same eight with different lengths, girths and spacing read as something alive that is reaching (Stay for Supper).
- **Open the skin along its own pattern.** Ten wound strips with ways between them show the core from every side, give ten long lines to fly, and still read as one body (Once Every Turn). A hole cut in a skin does only one of those.
- **When `richness.py` says bare, plant the setting before touching the subject.** A finished stentor scored bare 33; nine strands of pondweed standing round it, kept out of the main view's line, brought that to 12 and gave the picture a frame (Not Today, Thank You). `cell_kit/setting.py` does this for any cell in ten lines:
  `e = setting.Empty(w, lens)` finds the empty places and keeps the main view clear, `e.places(n, gap, apart)` and `e.lines(n, way, length, gap, apart)` give points and roads through them, and there are ready things to lay there (feathers, pondweed, boughs, pages, sound, shoals, swell, gulls, eddies, graduated arcs). It halved `bare` on ten cells whose subject was good and whose sky was empty (Side Two 62 to 34, Two Winds 46 to 7, The Docks 45 to 25).
  **Three rules it taught:** the setting is what the subject itself would leave in the air (a record's sound, a typist's thrown pages), never the same for two cells; give it a team the subject does not use where they cross in the main view (purple leaves behind teal antlers hung with purple velvet hid both; gold ones did not); and stop when the subject stops being the first thing seen, which happens well before `bare` reaches 10 (forty graduated arcs buried the Observatories, twenty-four did not). Trim that small stays pale: hairs in two colours read as chips in the running game.
- **Froth is round bowls with a rim, not plates on balls.** Bubbles made of scattered plates were rubble; the same number laid as bowls (three hoops of one count, narrowing to an open foot, a pale ring at the lip) read as froth at once, and the core shines through every foot (Come a Little Closer). Straight rays standing out of them gave the best `richness` of any small-world cell: view 18, bare 3, three 53, close 9.
- **When a crown is haze, draw locks and not needles.** Windbent's thousands of single needles needed a team to a tree to be seen at all. Seven flat locks to a shelf, seven shelves to a tree,
  each lock one long rod with a ragged end, took fewer prisms, let bark, needles and heath have a team each, and showed the wind at a glance.
- **Let the hazard and the gate be the same thing at two moments.** Every open noose is a hoop to fly, and beside it the same noose has gone off round a worm's neck: the pair explains the cell with no words (One Size Fits All). Push threads off the large body with a few rounds of repel and smooth, not by hand.
- **Rooms through rooms want one bold line through all the doors.** A chain of pierced balls was only texture until four wide ribbons wound together down the middle of it: they show the way from any room and make the inside the best picture of the cell (Home by Dark). Let the same ribbons run on out of the mouth and fork over the empty side of the world, which halved `bare`.
- **A net is drawn from its edges.** Take the Voronoi cells of evenly spread points on a ball (`scipy.spatial.SphericalVoronoi`), stand one ridge on every edge, a spike on every knot and a pierced floor in every cell: the wall reads as carved from any distance, and it is the richest small-world wall so far (Bless You: view 24, bare 3, three 64, close 4). Start the spikes above the ridges, or the knots eat both.
- **Pack a crowd with the half that shows.** A whole bacterium took twelve prisms and the city took 32,000. The five that face outward (a back, two flanks, two ends) look the same in a packed wall and brought it to 11,000 (Safety in Numbers). Keep the whole body for the few that swim free.
- **Tell a change by drawing both halves of it on one body.** The old coat covered in its takers and the new one bare, meeting in a wavy line, tell the story of Wrong Coat without a word, and the new coat takes the crowd's colour, which is what a disguise is.
- **Let the shape be the clock.** The wall of Room for One stands far off the egg where it began to lift and touches it where it has not, so one picture shows a minute passing, and the lane inside narrows by itself from a hall to nothing. Look at such a cell square on to its axis, never down it.
- **Give a tangled machine one plain line through it.** The two halves of Word for Word are wound from more than a hundred small ladders and would be a heap without the pale tape of big plain letters that runs right through: the eye takes the tape first and forgives the rest. Letters the size of a ship are read at speed; small ones are texture.
- **When the subject turns out to be taken, keep the part that was new and make that the giant.** The first draft of Lodgers was an eye with mites on its lashes, and The Great Eye was already an eye. The mites were the only new thing in it, so one mite was blown up until the core fitted in its chest and the eye was thrown away. It is the better cell by far: one great animal you go inside, on a plain avenue of lashes that says how big it is.
- **Tie the core to the rest of the world with something that carries it.** Mind Your Backs has a road round the outside and a ball in the middle, and either alone would be dull. Fourteen walkers standing between the two, each at a different moment of the same step, make it a story at a glance and fill the empty middle distance where a pilot spends most time.
- **To make plates lap without losing any, give neighbours different heights.** `add` takes away prisms that cross, so wheels laid like scales on one ball come out ragged. Overdressed gives each wheel the lowest of a few levels, 46 apart, that none of its nearest neighbours has, and then draws them wide enough to overlap: nothing is lost and the suit looks closed.
- **A thing that travels keeps one colour all the way; what it arrives at gets another.** In the first draft of Tell the Next One the letters and the gates they open were both gold, and the gap was a gold heap. Letters in the colour of the bags they came out of, gates in their own, and the whole story can be read from one side to the other.
- **Judge a cell of plants by its first second.** Peacock's fans are living flora and have not opened when a pilot arrives, so in the game it began as an empty sky though its picture was full. Give such a cell something made of prisms that is there from the start (its parasols), and look at `fly.py`'s picture, not only `cell.py look`, which draws plants full grown.
- **Two sides of a wall are two places.** Breathing Room puts the core in a gap in a surface: in front, open air with small things in it, behind, a crowd of rooms. A pilot who goes through the gap has arrived somewhere, which no ball of parts can give.
- **A net over the core wants few, thick, twisted ropes.** Thirty-four of them in Don't Pick at It, two strands each and no two alike, leave windows a ship can use and still say net at a glance; each is a line from edge to edge pushed out to its own height, so they cross without cutting one another.
- **Look for a subject under its plain name AND its proper one.** On 2026-12-25 five cells were drawn a second time (a synapse, a leaf's pore, a coccolith, a walking motor, a clot) because `cell.py names synapse` found nothing: the cells are written in plain words. `cell_kit/subjects.py` now joins the two, so add your cell's proper words to it, and read the list of cells already made in the project notes as well.
- **An animal looks like itself from the front and a little above.** One Eye Is Plenty was an egg from the side and from behind; its feelers, eye and shoulders only made an animal of it once the first view stood in front of its face. Try the face before changing the body.
- **Give a cut its walls.** The slits of Exactly Half of It were gaps in two thin faces and looked like a drawing on a plate. Lined from the front face to the back they became lanes, and the deepest, with a colour to each side, is the best flight in the cell.
- **Seams close up at a distance; stripes do not.** Three Generations was a fine tiled skin in the offline picture and one flat blue slab in the game, because far prisms swell until the gaps shut. A pale row every third course, not every fifth, gave her back her roundness. Any big smooth body needs its form drawn in colour, not in gaps.
- **Look at a cell of plants after they have grown.** `fly.py` without `--grow` shows the first seconds only. Gill Hall, Fiddleheads, Lantern Cages and Frogspawn all looked empty that way, and two were rebuilt with laid mushrooms and ferns in place of living ones, against Garrett's own choice, before `--grow 100` showed what they were. They were put back. Read ORIGIN first: where it says a living plant, the plants stay, and the world's part is colour, sky and what they stand on.
- **A small plant may never grow.** The game keeps 1.5 units clear round every prism of a plant, and that does not shrink with `scale`, so a plant whose step falls below it stops at a prism or two for good. Flown for 200 s: Quill at 0.4 stood at 2 prisms, and at 0.6 it filled out. GiantKelp depends on its element, because in the game a Mass plant's steps are 0.67 of the drawn length and a Space plant's 1.35: the Space form grows from 0.45, Time and Charge from 0.6, and the Mass form only from 0.9 (flown at 0.75 it stood at 1 prism for 200 s). The kit's pictures still draw a Mass plant about twice as long as the game grows it, so judge the size of Mass plants in the game. `cell.py write` refuses a plant that stops at four prisms or fewer and names a scale that works; `--check` only notes it. Small plants that are merely slow are fine, so give them time before you judge: VeilLantern at 0.5 had 16 to 52 prisms after 200 s, Diatom at 0.35 had 18 to 20, Lotus at 0.4 had 16 to 18. `fly.py <key> --grow 200` prints the count for every plant.
- **Judge old cells in the running game, not by a number.** Of ten the measures called suspect, six were fine when flown. And a flight after a failed `write` shows the OLD cell: read for "OK" first.
- **Fill one half and leave the other open.** Signed, Sealed puts four nested shelves behind the core and only roads in front of it. The full half gives the picture its shape and close places to fly, the empty half gives somewhere to see it from and somewhere to go, and it scored among the best on the first draft. Leave at least 110 units between two shelves, or nobody can fly there.
- **Let a rule draw it, then thin it.** The ferns of Something in My Eye grow by one rule (every arm sends out arms square to itself and stops near another), and the first draft was a basket: too many, too even. What made ferns of it was fewer seeds, a pale trunk in every crystal, and half as much room again between two crystals as inside one. In the game small gaps close with distance, so anything finer than about 80 units between arms fills in.
- **Pick the first view by looking from above too.** Six Houses a Day was ordinary from the front; from above and in front its two nets, its tail and its mouth all showed at once.
- **A clear thing is drawn by its seams.** The house is a dozen thin lines from door to front, stopped short at the windows, and it still reads as a room with somebody in it.
- **`cell.py names` prints how many open pull requests it read.** It once read only the newest hundred of 254 and said nothing. If that number looks small, do not trust a "not found".
- **A wall in the core's own colours is a dark lump.** It Started with One had purple boxes with pale courses, fine in the offline picture; in the game they melted into each other and into the blue core. Gold boxes with one pale rim, and a wider gap between two of them, brought every room back. Give the team that stands nearest the core the colour furthest from it, which is gold.
- **A ribbon is a road.** Dry Days Only gives a pilot four broad straps to follow from the core to the wall, hollow down the middle with a pale kerb each side. At 205 wide they were wires; at 300 they made the cell. When a cell has one good curve in it, widen that before adding anything.
- **Show one thing at several stages.** A dozen small spores from shut to open tell what the big one is doing, with no words.
- **Fewer, longer struts make a cage; many short ones make a rash.** Down in One's great cage had 180 corners and read as litter round the core. With 60 corners (a football) and solid struts it reads at a glance in the running game, and its windows are doors. Leave out the bright hubs: a pale dot at every corner hides the lines.
- **A pot wants its coil.** Mind the Vase was a flat orange shape in the game until every fifth course went pale: the bands bend with the belly and the neck and show the curve from any side. The same goes for any hollow turned thing.
- **Give the part the story is about a colour nothing near it wears.** The fork in Anywhere but Here is why the animal is in the air, and it vanished against a leaf of its own colour. With the leaf purple and the rest of the animal gold, the one teal thing is the thing to look at.
- **Cut a hollow thing open toward the first view, with a pale ragged edge.** Whichever Way It Falls shows its pipes, core and stone rooms all at once through one long wedge, and the wedge is also the way in. Keep loose things out of the line from the camera to it.
- **Set the working part proud of its housing.** The barbs of She Left Something Behind were laid inside their groove and most were taken away as overlaps; moved out in front of it, they show from across the cell. `cell_kit/limbs.py` now holds the round bodies (`hide`, `ball`) and hollow jointed limbs (`limb`, `bend`) for any animal; look in the kit for a file of that name before adding one.
- **Outline a great part by colour, not by a pale edge on every piece.** With pale rims on all 24 cells Sixteen, Please was a grey fan; one solid colour a ring, and pale only round the windows, made a cogwheel.
- **Choose parts from the rare end.** Run `cell_parts.py list` first: it says who wears what, and of two that suit, take the rarer (cell parts thread; Veins and Abyss are on far too many). A mote can be a thing from the cell's own subject.
- **Cut nested shells back in steps.** Ten Years Old at Most first had every ring cut at the same angle, and the inmost hid the rest. With each one cut further back than the one outside it, all four show, and what lives between them does too.
- **Put the join in the colour of what pulls on it.** The hem of each sail in Heartstrings is gold like the strings, so that the eye follows a string up to what it holds.
- **Lines that fan together take the width of the room they have.** In As Old as You Are cells of one width lost four in ten to overlaps. `shell` in `clearlens.py` draws each cell as a line with a line either side, and gives every plate the distance to the nearer one; nothing is lost and the skin closes.
- **One smooth body doing one thing beats a scene.** Excuse Me, Coming Through is a single outline drawn as a line of (width, height) points and turned round an axis, with a slice left open. Squeezing, bulging and leaning all read from across the cell, because the outline does the acting. Draw it with `W.resample` and one loop, as `body` in `comingthrough.py`.
- **A tangle needs two colours along its length.** The loops of Is It Warm in Here melted into one lump in the game until the first half of the tube was teal and the second gold; now each lap crosses one of the other colour. `apart` in `warminhere.py` pushes the laps of any line off one another until a tube fits.
- **Cast every cell for itself.** Run `cell.py casts <key>`: it says how common each plant and creature is and which cells have exactly the same cast. In December 44 cells carried the same five creatures, because each file had been started from the last one. Small living ones of the subject first, then what it eats or fears; the rare end of the list is long (lineup thread).
- **A field of small things reads by its wave.** The hairs of Down the Wrong Way each lean by where they stand (`beat`), so a thousand short rods make one moving pattern that shows across the cell.
- **A crowd of one simple thing, turned by a rule, is a cell by itself.** Everybody Face This Way is only rods in sheets. Each sheet is turned 20 degrees from the one below and the colour follows the turn, so the whole cell is a spiral with a clear lane down every sheet; one place where the rule breaks (the lit figure) is the story. Try it with scales, needles, tiles, flags.
- **Half as many, twice as big.** Sixty collars in Everybody Stir were a purple and teal fog. Thirty larger ones, with the moving part in the colour nothing else wears and stopped short of the core, each read alone.
- **Cast from the story, not the size.** Heartstrings has a whale (the biggest heart), a hummingbird (the fastest), a giraffe (the highest pressure) and an octopus (three of them). Ask who in the list has something to say about the subject; the picture hardly changes and the cell becomes itself.
- **Draw the force that makes the shape.** The spikes of Hold Still, It Likes You are one dark mass until the thin gold lines they stand along loop out past them: the lines give the cell its width, a road to fly and the reason for it.
- **A small dear part cannot weigh against a wall.** Funnel walls came to ten times the face in It Saw You Coming, past what the balance may thin. Make the big team's plates 4 thick from the start and the small team's 20 or more.
- **Let a rule make the pattern and wrap the pilot in it.** The coat in Nobody Decided This is a real one: two dyes argue on 3,600 points (`argue`), and a slow lean from pole to pole turns spots into stripes into a net. As a shell seen from outside it was a mess of tiles; as the inside of the wall, laid in straight courses, it reads from anywhere in the cell.
- **Leave the subject pale when the story is what it has not got yet.** The cub sleeps in the neutral blue among three loud colours, and is the first thing seen.
- **Shade a crowd by which end faces you.** Heads in one team, tails in another, and what they stand in a third: And Behind Your Ears is three clean rings from every side.
- **If a cell made of thin sheets turns to dashes in the game, draw the thing they came from.** The first pencil line was eight open sheets of hexagons and flew as a cloud of scratches. A whole pencil round the core, with six small sheets beside its point, tells the same story at a glance.
- **Look down the length of anything built in a ring.** Everybody on the Left, Pull is nine tubes round the core. From the side it is a fence; end on it is the best first view in the set, because every line runs to the core.
- **Tie each rope to the colour of what it pulls.** In I Was Never Here the ropes of 238 colour bags were pale at first and the cell was grey string. In the bag's own colour each one became a flower.
- **Keep the way in clear by rule.** Say where the first cameras stand and leave out any hair, stem or post that comes within 260 of their lines of sight (`CLEAR` in `cells/wasthecat.py`).
- **Two moods of one shape beat two shapes.** In Three Short, One Long every flower is the same drawing, open and gold or half shut and purple, and the line between them crosses the whole cell. It reads as something happening, with nothing moving.
- **For animals (from the animals thread, after twenty-four of them).** Draw the far head 1.25 to 1.45 times too big, with the nose pointing down at the core, or it hides the face. Give head, legs and ground a team each. Keep toes further apart than they are wide, or the kit removes them. Long thin arches over a flat floor read from every side.
- **A flat picture can be a cell if it has a near side and a far side.** The frosted window and the tattoo are both discs round the core. Each works because something stands well in front of it (curtains, a needle) and something else lies behind (snow, the back of the skin).
- **Ask what in the subject IS the core, first of all.** The ball of a ballpoint pen, the marble in an X-ray, the grit in a pearl and the first ice in a hailstone needed no explaining. A subject with a ball at its middle beats a better subject that has to be arranged round one.
- **A thing made of coats is shown by a cut that widens as it goes out** (`bigasagolfball.gone`), with a bright lip on every coat. One straight cut shows the same edges, but as thin lines; the stepped cut gives each coat a floor to be seen on, and it is the way in.
- **A cage reads best in one colour with the odd things in another.** The ribs of `hesaysnot` are one team and everything that was swallowed is another, so the key and the coins are found at once through ten pairs of bones.
- **If one team is a cage or a shell and another is a few small things, the shell must be thin from the start** (ribs 8 thick, the key 60). The balance can take a team down to a fifth and no further.
- **Do not let a double helix, a rope or a tube leave the middle as one thick line of plates**: `twoofeverything` was dropped because the ladder read as a heap. A line needs a rod with `normal=` and at least three times its own width of empty air on each side.
- **Wait for the answer to `cell.py names` before you draw.** A washing machine was drawn while the search was still running, and the caves already had one (`The Odd Sock`). Run the search alone, read it, then write the file.
- **Leave the way in empty.** Loose bits scattered by `setting.Empty` can stand a hand's width in front of the first view, and one plate then fills a quarter of the picture. Skip any that lie towards the first shot (`shakewell.build`).
- **Machines read by their one odd part, so make that part half as big again as it is**: the chain of a cistern, the slotted wheel of a mouse, the wavy cage of a bearing. Drawn to scale, `jigglethehandle` was a box with a ball in it.
- **A stripe that runs unbroken along the form is the strongest pattern there is.** `stripesin` is one rope in three stripes and needs nothing else, and all three teams weigh the same without any help. Noise from one plate to the next reads as camouflage (the forests found the same).
- **Turn a flat round thing off its axis.** A roll of tape or a coil seen straight on is a target. Put the first view well to one side and turn the odd part (the lifting end, the piece that sticks out) towards it (`losttheend`, `hoorayisuppose`).
- **What stands behind the core is hidden by it.** Put wings, collars and lids out to the sides or above, and let a stream or a jet pass in front of the core and below it, with its pole tipped towards the first view.
- **Lace and threads want rods 25 wide or more**, with nothing in another colour close behind them. Boulders half in the ground push past 1176, so skip the buried rows. `T.turned` under a radius of about 20 eats its own plates: use one to three `w.plate` instead.
- **A ring round the core leaves about 600 units to hang things on.** Seven keys on a split ring came out short and fat and read as a flower, and the cell was dropped. Hang nothing long from a ring: let the ring itself be the subject.
- **Look for a thing whose working part is already a ring or a coil, and put the core in it**: the coil of a safety pin, the pin of a pocket knife, the vein in a liver. The core then explains itself and nothing has to be moved out of its way.
- **Pipes side by side become one lump.** Thirteen pipes in two colours, turn and turn about, with a pipe's width of dark between them, read as pipes; twenty-three in one colour read as a boulder (`onlyoneway`).
- **When two teams stay too heavy at the thinnest setting, paint a third of their plates `W.BLUE`** before you touch the shape. The pale plates also draw the pattern (`keepitinabottle`, a chequered shell).
- **A picture inside a cell needs one team to itself on a pale sheet, nine squares across or more.** The printed cat (`donotopen`) vanished in a colour that its frame also used, and behind twenty rays of light; gold on pale blue with eight rays reads at once.
- **A face needs eyes a quarter as wide as the head.** The chicks in `onehasgone` were orange balls until the eyes went from 46 to 74 units across and each chick was turned to look at the way in.
- **When a thing is a set of flat parts, choose the way it points so that the camera stands between them and sees both good sides.** Work out the camera in the thing's own axes (`at(...)`), never in the world's.
- **An arch, repeated, is the cheapest strong road there is**: thirteen staples are 390 prisms and read from every side (`onestapleleft`).
- **Clear the places the pictures are taken from.** Scattered things land in front of the camera: refuse any within 330 of a shot (`mindknuckles`).
- **Twelve of one thing, all facing out from the core, read from every side** and leave wide lanes between (`holdinghands`). Use the corners of a twenty-sided solid, turned so that none points at the camera.
- **A thing everybody has held reads from its outline alone.** The fire extinguisher (`pullthepin`), the stethoscope (`sorrycold`) and the clothes peg (`pegbag`) are known in one look, because each has one part that nothing else has: the squeezed handle, the two ear pieces, the coil. Draw that part first and largest.
- **A pattern on the wall must not repeat the thing in front of it.** Turn the thing round before you change its colours: the clothes peg vanished behind its own sheet until the camera went to the other side.
- **A disc is a rim of eight and a middle that does not touch them.** With the middle too wide, 44% of the paper circles (`littlecircles`) were taken away as overlaps, and they read as crosses.
- **One path through bubbles or beads: make each one bigger than the last, and further from it.** The strings in `cheers` read as rising with nothing moving.
- **A row of hoops is the best tunnel there is.** Sixty rings along an arch (`onitsown`) read from outside as one spring and from inside as a road, for 1,000 prisms.
- **Put the clear thing beside the thing that it covers.** The contact lens (`wronglens`) hid the whole eye until it was moved off to one side, still on its way.
- **From the forests: a closed slab turns into one flat block in the game** (cinnamon bark), so give it open cracks along its grain. A spiral reads only when each arm has one colour and its leaves point along the arm. A face, a pair of lips or a small person round the core reads better than any other flower.
- **Search for the subject before drawing, all its words in one call**: `cell.py names zip zipper umbrella` takes 20 seconds. A finished zip was thrown away because Undone already is one.
- **Choose a thing that goes round something.** A tuba, a hose, a hat, a puzzle cube and a turnstile (`ownseat`, `whoturneditoff`, `growintoit`, `peelthestickers`, `oneclick`) each worked on the first or second drawing, because the core sits where the thing already has a middle. A violin failed three times: it is long and thin, so it either wraps the core and stops looking like a violin, or lies beside it and is small.
- **Take something out.** The whole puzzle cube was a shut box with no core in it. With five of its little cubes missing it became a place, and the first picture looks in at the hole.
- **The brightest team goes to the part that carries the outline.** The mower's wheels were purple on a dark sky and vanished in the game; the same wheels in gold read at once.
- **When one team is far too heavy, first move a whole part to the light team, then change thicknesses.** The castanets' floor went from teal to purple in one word; thinning alone had left them three times apart.
- **Draw what a thing does to the air.** The theremin (`donottouchit`) is a rod and a box; its field lines, pressed in where the hand is, are the cell. The metronome (`youarerushing`) shows one rod in five places of its swing, four of them pale and thin.
- **A rope is three strands laid round one another**, one of them pale (`headsorheels`, `rope`). A single rod with the same length reads as a pipe.
- **Let the core do something to the thing.** The best of its batch, the trampoline (`onemorejump`), is a flat mat until the core lands in it; the sail (`holdontosomething`) is a flat cloth until the core fills it. Draw the moment when the core pushes hardest.
- **A path drawn in places needs few and big ones.** Eighteen small boomerangs were confetti; nine larger ones, eight pale and one painted (`itcomesback`), are one throw.
- **A flat thing is a room when there are three of it.** One flat tree is a drawing; three standing behind one another with straight wires through them all (`standononeleg`) is a place to fly in, along the wires.
- **A spinning thing is drawn by what it throws.** The arms look the same still or turning. Draw each drop or spark where a straight throw has taken it by now, from where the arm was when it left (`goodshoes`, `givitapoke`), and the curl comes out right by itself.
- **Try the three teams the other way round before you redraw.** The placenta (`lunchisserved`) was a purple smudge; the same prisms with the tree in gold are a coral.
- **Leave the way through open.** The drum kit (`nextdoorbangs`) has both skins off its big drum, so the first thing in view is a round gate with the core in it. A made thing with a hole in the middle needs nothing else to say where to fly.
- **Two numbers from the golden ratio are one number.** An angle of `i * W.GOLDEN` with a height or distance of `(i * 0.618) % 1` puts everything on one spiral arm; `W.fibonacci` takes its angle the same way. Use `(i * 0.7549) % 1` for the second one. The forests found it as small parts that clip each other. In seven older cells, mended as a trial, the pictures did not change, so it is a rule for new cells and no reason to rewrite old ones.
- **A face needs skin round it, eyes in it, and hair.** The diving mask (`upmynose`) was an oval ring with nobody in it until it had two eyes behind the glass, purple skin all round the window and hair of another team. The core alone is never a face.
- **Bring crossing parts in close to the core.** Whatever stands nearer than the core swings outward in the picture. The pretzel's two ends (`armsfolded`) hid its sides and read as a triangle; drawn in to 200 from the middle line they were a pretzel at once.
- **Tell the story's other half with one more object.** The sextant (`noonexactly`) had half its budget left, so it got the ship's clock from its own text. A spare 5,000 goes to the thing the words mention and the picture does not.
- **Write the whole story first, then search, then draw.** One line about the face of the sun found nothing; its finished text found Solar Flare (0.23), the same arches on the same star, after it was drawn. The full text of a cloud chamber found two cells about it before a prism was laid.
- **A lattice round the core does not read.** The inside of ice was drawn three times, with 250 small balls, 70 big ones and bold bars: the core breaks the pattern in the middle and what is near swells over what is far. Take one ring, one sheet or one knot out of the pattern instead.
- **A thing that floats needs daylight under it in the first picture.** The pucks on their track (`goesroundallnight`) looked parked until the opening camera went low, the gap went from 118 to 196 and the fog over it was cut by half.
- **Open something and look in.** The gene cutter (`onewordwrong`) from above was a purple lump; from in front, between its two shells, it was the best picture of its batch. Put the opening camera where the mouth is.
- **Cut a slice through a big thing.** One plate of the world going under another (`quietsofar`) is clear at once as a slice with the core in the bend; the same story as a whole ocean floor needs six pictures. Give the slice one small thing to love, big enough to see: the house went from 50 to 95 wide before anybody could find it.
- **Let the core be the one it is happening to.** The gate in a nerve (`coatoff`) did not read with the core below and a small ball in the hands. With the core in the hands it did.
- **Draw all four pictures, then give the first place to the strongest.** The view that was planned as the opening was the weaker one in four cells out of eight.
- **A box, a shell or a wall that shares one material takes one team to a side.** The folded box (`foldedabox`) was one teal mass with all the weight in one team; teal walls, gold ends and a purple lid show the folding and balance by themselves.
- **Look at a batch side by side before you ship it.** Forty-two of forty-three small worlds had the same wall and the same sky, one at a time each looked fine, and together they were one cell with forty-three toys in it. Put the opening pictures in one grid (four across) and ask what the wall and the sky say about THIS subject: girders for a football of atoms, tracks on a board for a machine, bunting for a roller coaster, a far galaxy for a telescope, a warm sky for a hot pan.
- **Quiet is a kind, not one answer.** A thin wall with gaps (Constellation, Beads, Webs, Stitches, Girders, Circuit) and a dark sky (Smoke, Beacon, Edge, Lanterns, Horizon) do what Veins and Abyss do. Hush has large bright swells: good behind a dark bold form, too strong behind a pale one.
- **A living plant can be the story.** The gutter (`fourthfloor`) is a rim, a water top and three dead leaves; the drifting plants that need no ground do the rest, and every visit has them somewhere else. Leave them room: 46 water sites, the made things kept to the edges.
- **Show a thing that cannot be seen by what it does to a crowd.** Sound, wind, a magnet and a wave are all drawn as many small pieces in rows, with the one place where the rows are not even as the subject: `itheardlater`, `standaside`, `badlittlemagnets`, `leftmirrorleft`. Work out the real sum (how water goes round a ball, how two waves add): the even parts then look right without being placed by hand.
- **A roll or a spiral drawn as a full-height wall is a drum.** Cut it into ribbons with gaps as tall as the ribbons, and put a camera above it.
- **A bent board is read from the outside of the bend.** The gel of `letthemgoby` was curved round the core with its stripes inward, and from any one place you saw a third of it. Turned round, with the core behind it, all its lanes are in the first picture.
- **Something that hangs in a crowd needs an outline.** The frozen smoke (`madeofholes`) is two thousand loose bits; twelve pale edge rods made them a block. The same for a bottle (ten lines and five hoops) and a jar (two hoops). Without the outline it is dust.
- **When a cell will not read, quiet the wall and the motes before touching the form.** `justbeforeitrains` and `allthewaythrough` were both a jumble with a loud wall and motes in rays, and both came clear with Constellation, Dust in layers and one far light, before anything else was moved.
- **Skins are made of plates that nearly touch.** On a ball of radius r with n plates from `W.fibonacci(n)`, neighbours stand about 3.5 r / sqrt(n) apart: make each plate four fifths of that or more. Smaller, and a surface turns into a cloud of squares.
- **Put the one small true thing beside the big strange one.** A cow under the particle shower, a chair in front of the pitch, a gate for the meteorite, a cat in the window that the light took a hundred thousand years to reach. It gives the size, it is what people remember, and it is where the last picture should go.
- **Pipes side by side in one colour are a wall.** Leave a gap as wide as a pipe between them, wind them a little, and make what stands behind them pale.
- **`P(s, y, g)` in a helper gives a place in the world, not a size.** Do sums on plain `np.array` and turn them into places last, or the thing comes out skewed.
- **A NAME has at most 58 characters.** The Toy Box looks up none over 60; `cell.py` refuses a longer one, and `fly.py` now says when the game did not take a cell instead of filming the one before it.
- **Open the thing on the side the pilot comes from.** A cut face turned away, or a picture on a wall behind the core, is not seen at all. The upside-down house in `inthroughthehole` was found only when the first picture was taken from above the core, looking at the wall.
- **A tiling must be drawn large.** The one-tile floor (`neverrepeats`) had 230 hats and looked like gravel in flight. With 106, half as big again, each with a pale raised edge pulled in from its border, the shape can be made out. Work a floor like this out once, offline, and keep the list of places in the cell's file.
- **Do not mirror a list of places by flipping one flag.** Turning every hat over without moving it broke the floor and left holes. Mirror the places too, or look for another answer.
- **Say the idea with people.** A crowd leaning at a gap, a row of chairs with one empty, two bodies holding out a hand: a switch, a solar cell and antimatter read at once, where a true diagram of each did not.
- **Put `EYES`, the places the pictures are taken from, in the cell and keep 200 to 380 clear round each.** One satellite in front of the camera spoils the first look at a cell.
- **A crowd in all directions reads as gravel; put it in a frame.** What glass is like inside was first 22,000 prisms of loose balls all round the core, and nothing could be made out. The same crowd one layer deep inside a magnifying glass, with a neat piece of rock in a second glass beside it, says it at once with a tenth of the prisms (`neverquitesolid`).
- **A picture that must be read goes below the core, tipped at the pilot.** A picture lying flat in a tray could not be made out. With its normal at about 0.6 up and 0.8 forward and its top edge just under the core, it looks at you.
- **A line that wanders needs few turns and a wide road.** Seventy thin steps of a random walk were a haze. Fewer than forty steps, 66 wide, with a ball at each corner, can be followed with a finger (`drunkardswalk`).
- **Give the crowd something that people have.** Coffee with a newspaper, a lion with his eyes shut: small plain things on a round body make a true diagram into somebody.
- **Hang a big thing from something.** The pan, its three chains and the funnel make one outline round the core (`onemoregrain`); the heap on its own was a cone in the dark.
- **Mathematics and computing make good cells, and hardly anybody had looked there.** Each has a rule that can be worked out in the file and not drawn by hand: a real four-colouring, three real orbits, a real count of needles over the gaps. The rule gives the form, and a joke gives the people. The three teams and the pale neutral are four colours, which is all a map needs (`neverneedafifth`).
- **Work the claim out, and `assert` it.** `droppedthelot` stops if the needles do not come out near two over pi, and `mineaswell` stops if there are not 253 strings. A cell that says a true thing has to go on being true when somebody moves a number.
- **Three things that stand up need not stand the same way up.** On one floor the core hid the third door. Standing on the outside of one short drum, with their feet to the core, all three face the way in, and the drum is a stage (`twogoatsandacar`).
- **Runners on a road go round the inside of it.** On the outside of a winding track they were specks at the top of the picture. On the inside of one big ring, seen from the end, everybody is in profile and as large as the ring allows (`halfofwhatsleft`).
- **A web of many strings is one pale colour, broken into dashes,** and the one string that matters is thick, solid and in a team of its own (`mineaswell`). In three colours it was a thicket.
- **Two motes can share one field**: `"cytoplasm": ("Orchard", "streams")`, in `Docs/CELL_PARTS.md`, "Two motes in one field". The first is the weather, the second the thing to look for in it.
- **Dress a cell from Docs/CELL_PARTS.md.** `cell_parts.py list` shows every core, wall, mote and sky with how many cells wear it: take the rarer of two that suit. A core you can name (anchors, a laid table, toadstools) beats a pattern. `cell_parts.py covered` says how much of the core is hidden: over 65 percent, spend the thought on the wall, the sky and the motes instead. Never put the Tissue sky behind a wall drawn in lines, because it is a net too; walls of small solid shapes want a black sky. After a new pair of mote and layout, run `cell_parts.py write` before `cell.py write` and read its last line: on FAIL it writes nothing, and the cell flies with no wall and no error.
- **Something flat, bent round the front of the core, is a page.** `thefourteenandthefifteen` (a puzzle with numbers on it) and `threebigsquares` (a square code) lie on a ball of radius 690 to 720 in front of the core. Keep the page within 45 degrees of the middle, or its edges turn away and cannot be read, and leave holes in it, so that the core lights it from behind.
- **Let the core be somebody in the story.** The nose under two eyes (`putyourthumbup`), Jupiter among its moons (`threestarsthenfour`), the middle of the ring that the snake makes (`ithadgothold`). It is the brightest thing in every picture, so give it a part.
- **Bend the ground over the core.** `betweentwohaystacks` had a flat field to show: as a hill standing on the core it puts the one who matters on the skyline, at the top of the picture, with the same thing at the same angle to each side. A story about two equal things wants a picture that is the same on both sides.
- **An empty ring of cloth or water beats a floor.** A tiled floor under five spinning tops (`ratherstandonitshead`) was all that anybody saw. Three thin rings said "floor" and left the tops alone. The same with the tablecloth of `wherethecupwas`, which became a fringe.
- **Slices face the pilot, and the cut runs across the picture.** `onebreadcut` was drawn three times: with slices side on it was sticks, and only when every slice faced the way in, on either side of the core, was it bread.
- **Give a body one team to each kind of part.** A skeleton all in one colour was a grey rope, and too heavy for its team besides. With the back in one colour, the ribs in another and the arms and legs in the third (`nobodyhaswoundit`) it was somebody.
- **Do not name a function after a module.** The top of a cell file imports `room` and `land`; a function called `room` in the same file breaks the check with "no attribute 'open_starts'". The same goes for `KEY`, which is the cell's own name.
- **A true story wants one THING, and the core goes in it.** The best of forty-nine: a crown of milk standing round the core (`itmakesacrown`), a cave wall with hands left out of it (`handsuphowmany`), a king's head cloth over it (`themanwiththejug`), a tower's lid (`whereputthemeter`). The people in the story are for finding afterwards. Tell it kindly and slightly wrong, as somebody who was told it once, and never say the name of it: that goes in SUBJECT.
- **Leave a shape out of a wall.** The hands of `handsuphowmany` are holes: test each plate of the wall against the outline (a few rounded lines and a disc), skip the ones inside, and colour the ones close by. At plates of 40 a hand of 250 still has its five fingers, and the sky lights it from behind.
- **Tilt a big flat thing towards the way in.** An aeroplane overhead was a thin line and a round nose. With its nose lifted 22 degrees (`onlytheonce`, class `Going`: draw it level, turn every plate on the way to `w.plate`) it was an aeroplane. Close its nose: rings that start at the widest part look like a pipe.
- **Keep a crowd below the way in.** People on ropes that came right round to the front were giants in the pilot's face, and four thousand prisms. Stop them at the bottom of the world (`themanwiththejug`).
- **Something that stands on the ground wants a horizon.** Foothills, Stillwater, Sierra, Fjord, Sundown and Moonring have hills, a lake or a last light in them, and they turn a cell into a place (`twotinsandastring`, `itislowerupthere`). Woodland, Redwoods and Saplings stand tree trunks all round: give those a wall of small things, never level lines.
- **After dressing a batch, ask who else wears it.** Parts that suit one subject suit its neighbours: 252 cells had the same core, wall and sky as another one. `cell_parts.py twins` lists them (it comes with PR 3748). Change the sky and one more part.
- **Let the core be somebody, or the middle of the thing** (2026-12-26, twenty-five cells). Eyes, ears and hair on the core make a face that is watching (Is Your Name Brian, It Goes Behind the Settee); a spout, a handle and a lid make it the teapot (Do Not Go On It Just After Your Dinner); a hand reaching down makes it the last marble (You Have Got to Finish in the Middle). Then nothing important is hidden behind it, because it is the subject.
- **Check the colour behind, not only the colour.** A purple face in front of a purple settee was gone; an orange settee gave it back. Teal pieces lay unseen on a teal road until the road went neutral. Look at the first view and ask what stands behind the subject there.
- **Hang fewer of them.** Forty-two pairs of candles were one orange wall. Eighteen pairs, longer, with sky between them, were candles.
- **A flat picture is a grid with a rule for each square** (It Is Two Flat Ones): ask of every plate what it shows, nearest thing first. For animals and people beyond a few hundred units this reads better than a built body: one plate for each letter of a small ASCII drawing, 14 to 26 units, upright, facing the first view (`cut` in the forests' `wildbridge.py`).
- **Toys, tools and small machines are the freest subjects left.** Of sixteen tried on 2026-12-26, eleven were new. Of the famous true stories, about half were taken already.
- **A thick wall hides a sky with a thing in it.** Behind Columns or Tracery nobody sees the lamp in the sky: give such a sky a wall of small hanging things (Mobiles, Moons, Suits, Lampions).
- **One great sheet that curls over the core is a whole world.** `thatisnotacloud` is one wave, drawn as a curve from the front, down, up the back and over the top, and swept from side to side. The boat on it is tiny and that is the story. A cliff, a page or a tent can be made the same way.
- **Put something on the thing that it would never wear.** A telescope pointing at the pilot is a tube; the same telescope in a pair of glasses (`itneededglasses`) is somebody, and it is also what happened.
- **A line that goes all the way round ties the front to the back.** The thin gold line of `onlyasthickasafinger` runs along the cliff behind and on round the open front, so that the one thing that matters is in every picture.
- **An old cell can fail `cell.py write` on a plant that you did not touch.** Plants too small ever to grow are refused now. Use the size that the message names.
- **A shape that points at the pilot is not seen.** Ys whose tails stood straight out from the core looked like Vs from everywhere. Laid over on one side, so
  that the whole letter faces outward, they read at once (We Have Met Before). The same goes for hands, flowers on stalks and anything with a stem.
- **A cell that failed `cell.py write` still flies as its last good version.** Read the OK before believing a photograph from the running game.
- **A cutaway reads when one flat cut goes through everything and its edge is one pale line.** A wedge taken out of the skin left two loose wings; cutting it
  straight across at one depth, with the pocket's own edge traced, made one body of it (Standing on End).
- **A part that loses many prisms is only worth mending if it loses them to another part.** `land.first` gives back a trim that something bigger covers (the gold edge of
  Kapok Fins, the lip of The Lamp). It does nothing for a part that overlaps itself, and nothing is missing from the picture there. Compare before and after, and keep only what shows.
- **Many colours are right when the things really differ** (books on a shelf): one team to a kind is for bodies, trees and buildings.
- **Glass is a few hoops and ribs, never panes.** Panes hide what is inside.
- **Moments of one motion, side by side.** The Pull shows one contraction as five fibres, each a little shorter: a lap of the world is the movement.
- **Never stand a post on the line the pilot flies.** Rows read as rows once the poles stand in the rows and the alleys are empty, with one team to a row.
- **When walls close all the way round, call `room.open_starts(w)` last.** `write` says "no ring has room" if you forget; it costs a dozen prisms.
- **A broad leaf with holes is one grid of cells with cells left out.** Strips along its ribs overlap, shrink and read as loose chips.
- **Hoops, windows and hollow trunks** give a pilot a line to fly better than any number of small things.
- **A recast of a cell that is already listed changes the species catalog**, which every listing also writes. Give it a small pull request of its own.
- **Put the ground to work.** Rose Windows' floor is each window's glass thrown down as light.
- **Show the making.** Four stages of one folding, in order along the line of flight, tell the origin with no words.
- **One familiar hollow made thing round the core reads at a glance** (a can, a mitten, a boot, a horn): one team for it, a second for its trim, the
  third for everything that grows. Its waist or neck may be narrower than the core as long as it sits above or below it.
- **A pattern reads as knitting or paint when it is one solid plate per grid cell**, two teams only, cells near square. Small strokes let the core shine through.
- **Cut growth back on the side the main view looks from**, and take that view from the side that shows the whole outline, not down the opening.
- **Turn the best face to the main view.** One Way Out was a muddle from the side and a flower from straight above. If the subject has a face, aim
  `whole` along it, and lay tall lips and rims down flat so they do not hide the shape behind them.
- **A flow can be a solid.** Two Winds draws the seam between two streams: one team a leaf, wound round each other, with room between the leaves to fly.
  Fewer, larger scrolls won: nine were too tight to enter, six are not.
- **Pale plates sprinkled over a team read as damage.** Put them in one line, or at one edge, or leave them out.
- **Where a creature holds or bites part of itself, give the two parts that meet different teams** (lineup thread, Hold That Thought): in one colour the join cannot be seen.
- **A plant cell that looks weak usually has a loud wall and sky, not weak plants.** Snowfall, Sea Fans and Anemones all came right with a quiet wall and sky (not always the same two: see `cell_parts.py list`).
- A subject may be small in prisms: Whale Fall has 2,064 and fills its cell, because it is all line.

Most cells need three or four rounds. Show the person the pictures, not a description.

## 6. Write it into the game

```bash
python3 Tools/Build/cell_kit/cell.py write <key>            # assets, prefab, layout, a waiting marker; prints the budget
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

New plants and creatures wait the same way: `python3 Tools/Build/author_ecology_species_catalog.py --wait` drops a marker per species
in `cell_kit/waiting/species/` and leaves the species catalog as the trunk has it. Only the listing below writes that file.

A waiting cell is in the project and in no menu. Once cells have landed, ONE small pull request lists them all:

```bash
git fetch origin && git checkout -b claude/list-cells-<date> origin/bleeding-edge
python3 Tools/Build/cell_kit/cell.py list              # every waiting cell into the four lists; removes the markers
python3 Tools/Build/cell_kit/cell.py --check           # all of it, then /ship
```

Look for an open listing pull request before you start one. Until it lands, `EcologySpeciesCatalogTests` in Unity names the waiting
plants as missing, which is true. To fly a waiting cell in Unity, run `cell.py list` in your own tree; `fly.py` needs nothing.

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
| Toy Box, Cell Selector, Arkway | `list` appends it to Menu_Main's `Cell.CellConfigs` |
| Voyages | `list` appends it to Voyage's `Cell.CellConfigs`, so the open sea can draw it. To make it a location's own world, put `"world": "<NAME>"` on the location in `Docs/Voyages/voyage_slice.json` and run `Tools/Build/author_voyage_assets.py` |
| Arena, arcade | `list` adds it to `Assets/Resources/WorldLibrary.asset` with clear starts for 1 to 9 pilots; the launch panel offers it in Broadside, Brood Rush and the duel games |

Nothing in that table needs work for a new cell. Two things to know (`Docs/WORLDS_IN_MODES.md`):
- Stay under 11,000 prisms and voyages lay the cell whole. Over that they lay a part of it, and a thinned figure reads as dots.
- `write` fails when no spawn ring has room. Open the crowded side of the world a little; do not lower the clearance. For a world
  walled all round, `room.open_starts(w)` as the last line of `build` takes out the fewest prisms that will do (`room.py`).

Unreleased story stays out of the repository: a cell's name and description say what is seen and done, nothing more.
