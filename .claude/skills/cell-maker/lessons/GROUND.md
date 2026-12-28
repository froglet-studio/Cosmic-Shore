# Floors, settings, plants and creatures that live there

Read when the cell has ground, grows anything, or measures bare. Part of [cell-maker](../SKILL.md). One lesson a point, each from a cell that was drawn, flown and looked at.
Add a new one here, not in SKILL.md, and only if none of these already says it.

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
- **Three sizes.** Something as tall as a third of the way to the subject (turret shells, young pines, scrolls), something the size of a
  vessel, and grain that passes the wing.
- **Fill the poles.** A ring or a coil leaves two bare caps. `scatter(..., ok=lambda d: abs(d @ axis) > 0.4)` puts the middle size there.
- **The cell's own creatures eat it, the thickest place first.** In a calm cell every grazer heads for the densest mass that is not its own
  colour, so a herd opens one hole at a time. Twenty-four grazers took a sixth of Stringwork in five minutes, one whole stretch of tunnel
  within two (measured in Amoebius); Combwild, whose bees and plants build as fast, ended three minutes heavier than it began. That is the ecology working, not a fault: do not thin the cast to stop it. Look at `fly.py --grow 120`
  as well as at the first second, and see that the cell still reads with a hole in its thickest part: a line repeated eight times does.
- **Scale the ground up until a pilot flies among it.** Nothing Sticks began with 330 small pegs and read as beads on a ball. Half as many, three
  times as tall, made towers to fly between, and the same prisms filled the cell out to the wall. Cut the road as a valley: colour alone did not show it.
- **From forty forests** (the forest thread, 2026-12-25):
  - One familiar made thing, hollow, wrapped once round the core, reads at a glance: a snowman, a pram, a bell, a watering can. Flat stacked pages
    never read, after three redraws.
  - Subject in one team, its trim in a second, what grows round it in the third. Where several like parts stand side by side (nine reeds, the panels of
    a parachute), alternate two teams, or they melt into a wall.
  - A hole shows the core only if it lies on the straight line from the camera to the middle: work out its direction from the camera's position.
  - Balancing thins the heaviest team to a fifth at most, so give that team plates 10 to 15 thick from the start and they stay solid.
  - Turn a rod's wide face to the camera with `normal=`, or a thinned trunk vanishes edge-on. Keep trees and tall grass 330 to 560 from every shot.
- **Leaf walls are herringbone** with the tips standing off. Leaves tiled square read as brick. A bright sky (Hearth) behind a roof with gaps is light
  through leaves. **A change of scale is a new place**: moss as tall as trees, the inside of a trunk.
- **A tree reads as a tree when each fork sends one bough in and one out.** Forks spread evenly at one distance from the core made a birdcage and crushed half the twigs;
  letting one child keep to the core and the other stray into the room gave depth, and nothing was lost (A Fair Trade).
- **When `richness.py` says bare, plant the setting before touching the subject.** A finished stentor scored bare 33; nine strands of pondweed standing round it, kept out of the main view's line, brought that to 12 and gave the picture a frame (Not Today, Thank You). `cell_kit/setting.py` does this for any cell in ten lines:
  `e = setting.Empty(w, lens)` finds the empty places and keeps the main view clear, `e.places(n, gap, apart)` and `e.lines(n, way, length, gap, apart)` give points and roads through them, and there are ready things to lay there (feathers, pondweed, boughs, pages, sound, shoals, swell, gulls, eddies, graduated arcs). It halved `bare` on ten cells whose subject was good and whose sky was empty (Side Two 62 to 34, Two Winds 46 to 7, The Docks 45 to 25).
  **Three rules it taught:** the setting is what the subject itself would leave in the air (a record's sound, a typist's thrown pages), never the same for two cells; give it a team the subject does not use where they cross in the main view (purple leaves behind teal antlers hung with purple velvet hid both; gold ones did not); and stop when the subject stops being the first thing seen, which happens well before `bare` reaches 10 (forty graduated arcs buried the Observatories, twenty-four did not). Trim that small stays pale: hairs in two colours read as chips in the running game.
- **When a crown is haze, draw locks and not needles.** Windbent's thousands of single needles needed a team to a tree to be seen at all. Seven flat locks to a shelf, seven shelves to a tree,
  each lock one long rod with a ragged end, took fewer prisms, let bark, needles and heath have a team each, and showed the wind at a glance.
- **Judge a cell of plants by its first second.** Peacock's fans are living flora and have not opened when a pilot arrives, so in the game it began as an empty sky though its picture was full. Give such a cell something made of prisms that is there from the start (its parasols), and look at `fly.py`'s picture, not only `cell.py look`, which draws plants full grown.
- **Look at a cell of plants after they have grown.** `fly.py` without `--grow` shows the first seconds only. Gill Hall, Fiddleheads, Lantern Cages and Frogspawn all looked empty that way, and two were rebuilt with laid mushrooms and ferns in place of living ones, against Garrett's own choice, before `--grow 100` showed what they were. They were put back. Read ORIGIN first: where it says a living plant, the plants stay, and the world's part is colour, sky and what they stand on.
- **A small plant may never grow.** The game keeps 1.5 units clear round every prism of a plant, and that does not shrink with `scale`, so a plant whose step falls below it stops at a prism or two for good. Flown for 200 s: Quill at 0.4 stood at 2 prisms, and at 0.6 it filled out. GiantKelp depends on its element, because in the game a Mass plant's steps are 0.67 of the drawn length and a Space plant's 1.35: the Space form grows from 0.45, Time and Charge from 0.6, and the Mass form only from 0.9 (flown at 0.75 it stood at 1 prism for 200 s). The kit's pictures still draw a Mass plant about twice as long as the game grows it, so judge the size of Mass plants in the game. `cell.py write` refuses a plant that stops at four prisms or fewer and names a scale that works; `--check` only notes it. Small plants that are merely slow are fine, so give them time before you judge: VeilLantern at 0.5 had 16 to 52 prisms after 200 s, Diatom at 0.35 had 18 to 20, Lotus at 0.4 had 16 to 18. `fly.py <key> --grow 200` prints the count for every plant.
- **Cast every cell for itself.** Run `cell.py casts <key>`: it says how common each plant and creature is and which cells have exactly the same cast. In December 44 cells carried the same five creatures, because each file had been started from the last one. Small living ones of the subject first, then what it eats or fears; the rare end of the list is long (lineup thread).
- **Start no cell from the last one's FLORA, FAUNA or floor.** On 2026-12-28 over a thousand small worlds turned out to hold star moss, horsetail, moth and swift, and 187 of them stood on one chequered floor. `casting.py --write <key>` picks plants and creatures by the story, the rarest first; `floors.py` has twenty floors (planks, bricks, scales, a rug, furrows, a street). Give a new cell both before its first picture.
- **Cast from the story, not the size.** Heartstrings has a whale (the biggest heart), a hummingbird (the fastest), a giraffe (the highest pressure) and an octopus (three of them). Ask who in the list has something to say about the subject; the picture hardly changes and the cell becomes itself.
- **From the forests: a closed slab turns into one flat block in the game** (cinnamon bark), so give it open cracks along its grain. A spiral reads only when each arm has one colour and its leaves point along the arm. A face, a pair of lips or a small person round the core reads better than any other flower.
- **Do not mirror a list of places by flipping one flag.** Turning every hat over without moving it broke the floor and left holes. Mirror the places too, or look for another answer.
- **Bend the ground over the core.** `betweentwohaystacks` had a flat field to show: as a hill standing on the core it puts the one who matters on the skyline, at the top of the picture, with the same thing at the same angle to each side. A story about two equal things wants a picture that is the same on both sides.
- **An empty ring of cloth or water beats a floor.** A tiled floor under five spinning tops (`ratherstandonitshead`) was all that anybody saw. Three thin rings said "floor" and left the tops alone. The same with the tablecloth of `wherethecupwas`, which became a fringe.
- **Something that stands on the ground wants a horizon.** Foothills, Stillwater, Sierra, Fjord, Sundown and Moonring have hills, a lake or a last light in them, and they turn a cell into a place (`twotinsandastring`, `itislowerupthere`). Woodland, Redwoods and Saplings stand tree trunks all round: give those a wall of small things, never level lines.
- **An old cell can fail `cell.py write` on a plant that you did not touch.** Plants too small ever to grow are refused now. Use the size that the message names.
- **A broad leaf with holes is one grid of cells with cells left out.** Strips along its ribs overlap, shrink and read as loose chips.
- **A recast of a cell that is already listed changes the species catalog**, which every listing also writes. Give it a small pull request of its own.
- **Put the ground to work.** Rose Windows' floor is each window's glass thrown down as light.
- **Cut growth back on the side the main view looks from**, and take that view from the side that shows the whole outline, not down the opening.
- **A flow can be a solid.** Two Winds draws the seam between two streams: one team a leaf, wound round each other, with room between the leaves to fly.
  Fewer, larger scrolls won: nine were too tight to enter, six are not.
- **A plant cell that looks weak usually has a loud wall and sky, not weak plants.** Snowfall, Sea Fans and Anemones all came right with a quiet wall and sky (not always the same two: see `cell_parts.py list`).
- **One colour to a floor that figures stand on** (the forests). Two or more turn the figures to camouflage.
- **Things laid high above a round ground fan apart.** At a height h over a ground of radius r a plate must be (r + h) / r times as wide as it is at the ground, or a roof, a cloud or a rainbow opens into slots.
  Walls that stand up from the globe need the same widening a course at a time.
- **Keep the ground at 460 or more from the middle.** Below that the core swallows it. To dig a hole or a canyon, raise the ground first and cut down into it.
- **A road or a river in a team's colour wants nothing under it.** Leave the ground out along its line, or the overlap takes half of its plates and it reads as crumbs.
- **Cut the world in two colours along the line that is flown.** Purple country to the left, teal to the right and an orange road between them reads from outside and from the cockpit,
  where the same three teams scattered evenly are confetti.
- **Flat water hides whatever is in it.** Level with the core it is a line in the first view (`heonlywantedtogiveitacuddle`, the moon in a river).
  Let the half nearest the camera slope down by 0.4 and stop the rings at 900: it still reads as level, and you see the surface, the moon in it and the hands that reach for it.
- **Put the pilot inside the subject, and the core at its heart.** An onion, a telescope, a pie, a quilt, a loaf: the subject is a wall at 850 to 1,050 u that goes
  right round, and the street stands on the core. Bare views fell to 5 to 14 in 100 with nothing scattered in the air (a subject on top of the core left 28 to 62).
  Twenty-four were made in a day (`onionskies`, `raincathedral`, `piedish`, `daybasket`). Leave one real way out (the slits of a pie, the crack of an egg): it gives the eye a direction.
- **Such a wall wears team colours, in large fields.** An egg and a flour sack in pale blue were grey rooms; the same walls in broad bands or ticking stripes read at once.
  Keep one field of it for the story (the hot end of the pipes, the clean half of the moon).
- **`air.py` fills what is still bare**: `air.fill(w, "thing", "way", hues, SHOTS, SEED)`, last in `build`, after the core. Choose the thing from the story, never the same pair for two cells.
- **Never fill the ground of every cell from one helper with fixed places.** Two hundred cells had the same hundred houses and trees, so the first picture of
  each was the same picture, with a roof across the view. Give each cell two kinds of thing from its own story (a teapot and a bucket in the porridge, ladders
  behind the curtain), turn the pattern by the cell's own key, and skip any place nearer than 165 u to a camera in SHOTS, or 300 u in front of it.
  `insideatickle`, `pillowvalley` and `linounrolled` are the models.
- **One plain great object against a dark sky is as strong as an inside.** `thinendofthewedge` (one spiral of courses), `eathishat` (a hat on a plate) and
  `roundthebend` (one road) read at once from every side. Leave the rest of the room dark.
- **Never start a cell from the last one without changing its ground and its cast.** On 2026-12-28, 414 waiting cells stood on one ground, with one kind of tree, one kind of house and the same seven plants and animals, and 1,442 merged cells held those seven too. Each had its own subject and passed every check. Give a new cell a `terrain.Ground` (eighteen grounds, eighteen things, ten homes) that fits its story, run `casting.py --write <key>` for its plants and creatures, and look at the first picture of the last thirty cells side by side before making more.
- **One colour to each KIND of small thing, all over the cell.** Trees that took the three teams in turn, beside houses that did the same, were confetti from afar in the game's own pictures. `terrain.Ground` gives all of a cell's things one team and all of its homes another.
- **Change the shape of the world, and not only what stands on it.** The strongest first pictures come from a second great surface: a country hung upside down over the first with its houses pointing down (`countryupstairs`), a round table over the core with the land laid flat on it and a stair up each leg (`landontable`), a wall of pleats drawn back from a gap (`mountainscurtain`). Ask of every new cell, what is it that is not a hill with somebody on it?
