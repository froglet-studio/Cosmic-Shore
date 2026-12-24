# Shapeshifters: the fauna ladder and the mesh genome as one class of fauna

**Status, 2026-12-12: the lab model (sections 1 to 11) and its port into the Unity game (section 12).** The port
compiles against Unity's reference assemblies and its decoder is held to the lab by a harness; **nothing has been
opened in the Unity editor**, and the hand tests are in `Docs/UNITY_VERIFICATION_CHECKLIST.md`. The Fauna Lab has
none of it. Code: `Tools/Build/fauna_kit/shapeshifter/` (its `README.md` has the commands); skills `/shapeshifter`
and `/shapeshifter-sync`.
Page: the "Shapeshifters" artifact (link in section 9). It builds on `Docs/Studios/FAUNA_LADDER.md` and the mesh
genome tools in `Tools/Build/fauna_kit/eigen/`.

**Decisions for the owner** (section 8 spells each out; nothing below was decided for you):

1. **The reading.** What a shapeshifter does (drift, step, steer, convert) and what "just the right state" means
   (the species' prism count and 90% of its genome) are my reading of the brief. Confirm or correct.
2. **The galaxy's two chosen numbers.** 1 fauna in 100 is a shapeshifter at Sol's distance, and the share goes as
   heavy elements to the power of minus 3.4. Both are yours to tune; the slope of heavy elements is measured.
3. **Extinction.** Its scope (a cell, a sea, the galaxy), how many converted fauna restore a species, and what an
   artifact is tied to. Section 6 proposes; none of it is built.
4. **Giants above the Whale.** Only the Whale and the Volvox have swarm outlines. Say which Giant or Kaiju is next.
5. **A better skin for woven bodies.** The genome's ribbons and tubes fit limbs well and barrels of membrane badly
   (section 7). Accept it, or ask for a sheet strand in the genome template.
6. **Unity and the Fauna Lab.** Garrett, 2026-12-12: "lets get it fully fleshed out and into cosmic shore". Section 12
   is what was built, and it leaves four of its own for you: the kaiju circles OUTSIDE the membrane; conversion is
   code with no trigger; a conversion leaves a loose heart; the Space form is the Space size but is not thinned.

## 1. The brief (Garrett, 2026-12-12)

> "the fauna ladder and the mesh genomes are both amazing. this need to be hybridized into a single robust solution
> that becomes a special class of shapeshifting fauna that populate the outer reaches of the galaxy and become
> increasingly rare toward the center. the tadpoles swarm and the swarms form into giants e.g. going from a NCA whale
> swarm to a giant whale fauna. eventually we will have mechanics where fauna can go extinct but players can go on
> missions with special vessels and artifacts to find a shapeshifter in just the right state and convert it to a
> normal fauna and restore the species."

How this work reads it:

| the brief | the reading | built or proposed |
|---|---|---|
| hybridized into a single robust solution | one body model: the ladder says WHICH body a prism count has, the genome says HOW the skin gets there | built, measured |
| a special class of shapeshifting fauna | a crystal, its prisms and a skin with no fixed form; the designed kit bodies are the normal fauna | built |
| populate the outer reaches, rarer toward the center | a share of fauna by distance from the centre, from the Milky Way's measured heavy-element slope | built as a rule and a table; not in the game's spawner |
| tadpoles swarm and the swarms form into giants | tadpoles are the cells of a learned automaton that draws the giant's outline; they fuse one tadpole a prism | built for the Whale and the Volvox; the Volvox is slow (section 7) |
| a shapeshifter in just the right state | the species' prism count, and a genome that matches the species by 90% or more; no state reads 90% for two species | built, measured |
| convert it to a normal fauna | the skin sets and the species' own designed body takes its place, prisms already in their designed places | built on the page |
| fauna can go extinct ... missions with special vessels and artifacts | section 6 | proposed only |

## 2. What a shapeshifter is

A shapeshifter is three things: a **crystal**, its **prisms** (1 to 20 a crystal, the ladder's rule), and a **skin**.
The skin is one mesh genome: 16 ribbons and 16 three-sided tubes, 2,880 vertices, 1,567 numbers. Every body on the
ladder, from the Tadpole to a whale's rib, has been fitted with that same genome, so every body is a point in one
space and a change of body is a path between two points. The same 2,880 vertices are there through every change:
nothing pops in or out.

Its state is its prism count, its genome, and where its crystal is. It does four things.

| move | what happens | who causes it |
|---|---|---|
| **drift** | left alone it turns toward one of the three nearest bodies of its own prism count whose line passes the bar, rests, and turns again | nobody |
| **step** | a prism dies and it turns toward the nearest passing body with one prism fewer; it takes a prism and turns toward the nearest with one more. At 1 prism it is a Tadpole; losing that prism ends it. At 20 it takes no more: more prisms need more crystals, which is the swarm | the sea, a vessel |
| **steer** | it is walked along passing lines to a chosen species, one change at a time | an artifact |
| **convert** | in the right state its skin sets and it becomes that species: a normal fauna with one fixed form, which from then on lives and dies as the ladder says | an artifact |

A prism's seat is the skin vertex nearest its designed place. Through a change each prism rides the skin from its
old seat to the nearest free seat of the new body (an assignment that minimises total travel), so prisms are carried,
never teleported. Held at a body, every prism is at its designed place exactly.

### The turning line (why not the genome's own blend)

The mesh genome page blends two bodies by moving every number straight from one value to the other. Measured on every
line the ladder needs, that blend never lets a strand leave the body, but it crumples limbs: a limb that points one
way in body A and another way in body B is shortest half way. Only 28% of the lines pass the bar below.

A shapeshifter therefore changes along a **turning line** (`shapeshifter.shift`). Each strand is taken as its
segments. Each segment's length changes evenly and its direction turns the short way round (two opposite directions
make a half turn about a fixed axis). Widths, rolls and where a limb joins the trunk change evenly, and size changes
evenly in its logarithm. Both ends are exact, and no segment is ever shorter than at its shorter end. 95% of the
lines pass.

A change takes as long as its longest stride needs: the page measures each line before it starts and gives it enough
time that no skin vertex crosses more than 6% of the body's length in a thirtieth of a second.

### Which lines may be used

A line is **viable** when, at a quarter, half and three quarters of the way: no strand has left the body, no strand
is under half the length it has at its shorter end, and the body's reach is at least 0.8 of the smaller end's (the
ladder's starburst-at-the-crystal fault, as a number). Only viable lines are used, with one stated exception: if a
body had no viable line down or up, the nearest would be used and the page would say so. No body needs it.

### The right state

`match = 1 - distance / D`, where distance is between the shapeshifter's genome and a species' genome and D is the
median distance from a body to its nearest body of the same count. A shapeshifter is in the right state for species
S when it has S's prism count and matches S by 90% or more. Every pair of same-count species is far enough apart
that no state can read 90% for two of them (the closest pair, Albatross and Gull, stands 0.58 D apart; 0.2 D would
be the limit).

## 3. Sizes: tadpole, one crystal, swarm, giant

| size | what it is | how it changes |
|---|---|---|
| Tadpole | one prism, one crystal: the smallest shapeshifter | takes a prism and becomes the 2-prism body |
| one crystal | 1 to 20 prisms, 102 bodies to be | drift, step, steer, convert |
| swarm | many tadpoles, each still its own prism and crystal, drawing a giant's outline | grows from one tadpole, heals, re-forms into another giant's outline |
| giant shapeshifter | the swarm fused: each member of the colony is a skin, each prism was a tadpole, crystals merged twenty to one | breaks back into the same tadpoles, or converts |
| normal giant | the ladder's colony (the Whale: 10 members, 200 prisms, 10 crystals) | the ladder's rules |

## 4. The swarm that becomes a giant

The swarm runs one Growing Neural Cellular Automaton (Mordvintsev and others, 2020; the model class the ladder
calibrated on the textbook lizard). The grid is 32 by 48 cells and **a living cell is a tadpole**: the outline of a
200-prism Whale is 200 cells. The automaton is told which giant to draw. Its targets are made from the colony's own
stations and member wire seen from above, at the scale where the outline covers one cell a prism, so a change to the
colony changes its swarm.

- **Grows** from one tadpole, a cell at a time. A cell that comes alive calls the nearest loose tadpole.
- **Heals.** A bite kills the tadpoles in it; their neighbours regrow the cells and loose tadpoles fill them.
- **Re-forms.** Told to be the other giant, the same tadpoles redraw.
- **Fuses.** When the swarm has the colony's prism count and holds 90% of the outline, each prism of each member
  takes the nearest tadpole (one tadpole, one prism: nothing is made or lost), the members' skins grow from tadpole
  skins along turning lines, and crystals merge twenty to one. Tadpoles beyond the count stay alongside.
- **Breaks back** into exactly the tadpoles it was made of, or **converts** into the normal colony.
- The cells' colours say which member each tadpole will become, head warm to tail cool.

Two things were found and are stated on the page. The automaton has no sense of place: an earlier training of it
crept about one cell in 3,000 steps. The final one holds still, and the page moves a body back one cell if it has
crept most of one. And the Volvox's daughter cannot be drawn floating in the hollow by a swarm that grows from one
cell, so the swarm carries it as a bud on the rear wall, where a real Volvox's daughters begin, and lets it go
inward on fusing. The Volvox's wall is three cells thick for the same reason: signals travel only through living
cells.

The automaton was trained for 8,604 steps on one processor core (under two hours).

## 5. Where they live

Shapeshifters fill the outer reaches and thin out toward the centre.

```
heavy(R) = 10 ^ ( -0.071 * (R_kpc - Sol_kpc) )        heavy elements against Sol's       measured
share(R) = min( 1, 0.01 * heavy(R) ^ -3.4 )            shapeshifters among fauna          chosen
```

The first line is the Milky Way's own: iron falls by 0.071 dex per kiloparsec (plus or minus 0.003), measured from
Cepheid stars between 5 and 20 kpc (Trentin and others 2024, C-MetaLL VI, arXiv 2404.17299); nearer the centre the
line is extended. The second line is the game's: heavy elements are what fix a form, so where they are scarce life
stays unfixed. Sol's radius (26,000 ly) and the rim where the disc thins (45,000 ly) are the game's own
(`HyperSea.cs`).

| place | from the centre | heavy elements, Sol = 1 | shapeshifters among fauna |
|---|---|---|---|
| the centre | 0 ly | 3.68 | 1 in 8,401 |
| Tumult | 2,300 ly | 3.28 | 1 in 5,677 |
| | 10,000 ly | 2.23 | 1 in 1,528 |
| Sol | 26,000 ly | 1.00 | 1 in 100 |
| | 35,000 ly | 0.64 | 1 in 22 |
| the rim | 45,000 ly | 0.39 | 1 in 3.9 (22% to 29% with the slope's own error) |
| | 50,000 ly | 0.30 | 1 in 1.7 |
| | 53,500 ly and beyond | | every fauna |

`galaxy.py` holds the rule and checks it (it only rises outward, Sol reads 1 in 100, the rim is over 1,000 times
the centre). It is a rule and a table: the game's spawner does not read it.

## 6. Extinction and restoration (a proposal, not built)

**The premise.** A species with one fixed form can die out. A shapeshifter cannot, because it is every species in
turn. So the rim is the galaxy's seed bank: a lost species is still a state that shapeshifters pass through, and the
page measures that every one of the 102 one-crystal species can be reached.

**Going extinct.** When the last normal fauna of a species dies, cells stop spawning it. What ate it and what it ate
feel the gap, by the ecology's own rules.

**The mission**, in the order a player meets it:

1. **Travel.** Shapeshifters are 1 in 100 at Sol and 1 in 4 at the rim. The nearer the centre the lost species
   lived, the longer the trip there and back.
2. **Find and read.** The vessel's instrument is the page's meter: the nearest species, the match, the prism count.
3. **Bring it to the right state.** Two dials. The prism count: kill prisms, or let it feed. The form: wait for its
   drift, or steer it. A species 19 changes from where the shapeshifter is (the longest way on the ladder) is a
   long job; a neighbour is one change.
4. **Fix it.** At 90% or more the artifact converts it. Before that it does nothing.
5. **Bring it home** and release it. A species returns when enough have been released (the number is open).

**Artifacts.** Three verbs, each a button on the page today: **hold** (still the skin where it is), **steer** (walk
it toward one species), **fix** (convert). One artifact with three uses or three artifacts is open. A natural tie:
steering needs something of the lost species to steer toward, so the mission for a species starts with finding its
relic.

**Vessels.** A vessel that can carry a living one-crystal fauna home. A giant is not carried: its swarm is found,
fed until it has the colony's count, guarded while it holds the outline (a bite sets it back), fused and fixed,
then escorted.

**What can go wrong**, all already true on the page: killing its last prism ends the shapeshifter; a bite to a swarm
kills tadpoles; a held shapeshifter still answers to prisms; let go, it drifts out of the state.

**What the page gives a designer today:** a drifting shapeshifter spent 53% of its time in some species' state and
met 20 species in four and a half minutes from three starts, so waiting works for common neighbours and steering is
for the rest. The five species the test steers to and converts took 3 to 18 seconds of changes from a Shark.

## 7. What was measured

Every bar was written in its file before the run, except two that were added after the first run and are marked:
the half-hour hold and the second giant's fusing. The page shows the same table, built from the same files.

| what is measured | the bar | measured | |
|---|---|---|---|
| Every form has a skin | all 136; the median body vertex within 1% of the body's length of its skin | all 136; median 0.98%, worst Nettle at 4.8% | Pass |
| The fit, by kind of body | reported: a skin of ribbons and tubes fits limbs better than woven barrels | 102 one-crystal bodies: median 0.91%, 2 over 3%, skin standing off the body 2.2%; 34 colony members: median 1.29%, 3 over 3%, skin standing off the body 6.2% | Reported |
| One prism down, one prism up | every one-crystal body has a line that passes to a body one prism fewer and one more | all 102 | Pass |
| The nearest body is the one it turns into | for 90% of steps the nearest body's line passes (stretch) | 98% | Pass |
| Lines that pass, turning | no strand leaves the body, none under half its length, the body never draws in under 0.8 of its reach | 95% of 1,247 lines; worst strand keeps 62%, worst reach 66% | Reported |
| The same lines, straight (the mesh genome's own blend) | the same bar | 28% pass; the worst strand keeps a median 51% of its length | Reported |
| Every species can be reached | from the Tadpole, on passing lines only, all 102 | 102 of 102 | Pass |
| The right state names one species | no state reads 90% for two species: every pair of one count is over 0.2 apart | closest pair Albatross and Gull, 0.58 apart | Pass |
| Prisms have seats on the skin | the median prism within 2.5 u of its seat | median 0.83 u over 1,476 prisms; 95% within 5.9 u; worst Weaver at 22.5 u | Pass |
| Swarm automaton, whale | grown in 96 steps 0.85, held to 480 steps 0.85, regrown in 96 steps after 32% is cut 0.8, re-formed from the other giant in 144 steps 0.8; cells within 10% | grown 0.99 (0.99 given 192 steps), held 0.99, regrown 0.99, re-formed 0.92; cells at 96 steps 198, 198, 198 of 200 | Pass |
| Swarm automaton, volvox | grown in 96 steps 0.85, held to 480 steps 0.85, regrown in 96 steps after 36% is cut 0.8, re-formed from the other giant in 144 steps 0.8; cells within 10% | grown 0.72 (0.78 given 192 steps), held 0.92, regrown 0.63, re-formed 0.69; cells at 96 steps 157, 161, 166 of 200 | Fail |
| The page turns a body as Python does | skin vertices within 0.002 body lengths on three lines | largest difference 2.3e-4 over 3 lines | Pass |
| Held at a body, it is that body | skin exact, every prism within 0.001 u of its designed place | 942 prisms over every one-crystal body: worst 4.4e-16 u; skin difference 0.0e+0 | Pass |
| Prisms are kept through every change | from 20 prisms down to 1 and back to 20: the count is the body's at every arrival, no NaN | 38 changes, down to 1 and up to 20; 0 wrong counts, 0 NaN | Pass |
| Nothing jumps | at 30 frames a second no skin vertex moves over 10% of the body's length in a frame, no prism over 15% | largest skin move 7.0% (Turtle to Crab); largest prism move 7.8% | Pass |
| Every species can be steered to | the page's own lines join every one-crystal body to the Tadpole | 102 of 102; the longest way is 19 changes | Pass |
| A shapeshifter can be made into a chosen species | steered to five species it arrives in each one's state, converts, and shows the species' wire | Seahorse yes (3 s), Squid yes (10 s), Hammerhead yes (18 s), Plume yes (18 s), Clawfish yes (8 s) | Pass |
| The right state is one species | drifting for 90 seconds from three starts, no moment reads 90% or more for two species | 8,100 frames: 4,273 in some species' state (20 species met), 0 in two at once | Pass |
| A swarm draws the whale | in 25 seconds: cells within 10% of the outline's, 90% of them held by a tadpole | 198 cells of 200, 198 held; overlap with the outline 0.97 | Pass |
| A bitten swarm heals | a bite is regrown to 90% of the outline in 20 seconds | the bite killed 22 tadpoles and left 176 cells; 20 seconds later 198 cells, 198 held, overlap 0.97 | Pass |
| A swarm becomes one giant and back | fusing uses one tadpole a prism and leaves the colony's crystals; breaking back returns every tadpole | 200 tadpoles became 200 prisms in 10 crystals, 48 tadpoles left over; broken back: 248 tadpoles of 248; converted: normal | Pass |
| A swarm holds its giant for half an hour | after 20,000 more steps (33 minutes at the page's pace) its cells still match the outline by 0.85 and number within 10% | overlap 0.97 (it was 0.97), 198 cells of 200, 198 held; moved back a cell 0 times | Pass |
| A swarm re-forms into the other giant | told to be the other giant, its cells match that outline by 0.80 within 30 seconds, and back | whale 0.97, then volvox 0.84, then whale again 0.97 | Pass |
| The other giant fuses too | the Volvox swarm, grown from one tadpole, fuses one tadpole a prism into the colony's crystals, breaks back whole, and converts | 194 tadpoles became 194 prisms in 10 crystals; broken back: 270 tadpoles of 270; converted: normal | Pass |
| Reduced motion | with reduced motion asked for, changes complete at once and nothing shimmers | a kill arrived within a second; convert completed | Pass |
| Phone width | at 390 px wide the page does not scroll sideways | page 390 px wide in a 390 px window | Pass |
| Speed in this headless browser | frames a second with the top tank drawing (reported: software drawing is not a phone or a laptop) | 60 frames a second | Reported |
| No errors | no page error and no console error through every check | none | Pass |

**Read this honestly:**

- **The Volvox's automaton fails its own speed bars.** A ring takes about 250 steps to close, where a body fills in
  under 96. Its bars at 96 and 144 steps fail (grown 0.72, regrown 0.63, re-formed 0.69) and its long hold passes
  (0.92). On the page, where it has 30 seconds, it re-forms to 0.84 and fuses. The bars were not moved.
- **Two bars were added after the first run** and say so: the half-hour hold and the second giant's fusing.
- **Three fixes came from the first runs, none by lowering a bar.** The genome's straight blend failed the line bar
  (28%), which is why the turning line exists. The first training of the automaton never grew the Volvox, for
  three reasons found one at a time: its target was in pieces, the trainer always restarted the harder giant's
  bodies before they grew old, and a ring wall two cells thick was too thin a path for the automaton's signals (it
  is three now). And the first Whale crept a cell in 3,000 steps; the final training holds still for 24,000 steps,
  and the page would move a body back a cell if it crept.
- **The fit is worst on woven bodies.** Colony members: median 1.29% against 0.91% for one-crystal bodies, with
  6.2% of the skin standing off the body against 2.2%. Worst of all: Nettle 4.8%, Tardigrade 4.3%, the Kraken's
  mantle 3.3%, the Whale's brow and rib 3.1%. The Whale's rib skin stands off its barrel by 37%.
- **Worst cases over every line:** a strand at 62% of its length; a body at 66% of its reach, on a line that fails
  the bar and is not used. The worst prism seat is 22.5 u from its skin (Weaver); the median is 0.83 u.
- **Not measured:** how a shapeshifter looks to a person (nobody has judged it), strands passing through each other,
  anything in Unity, any play.

## 8. Decisions for the owner, spelled out

1. **The reading** (section 1's table). The parts most likely to differ from what you meant: that an unheld
   shapeshifter drifts by itself; that a step goes to the NEAREST body of the new count, where the ladder page let
   the rung's leader win; that the right state needs the prism count as well as the form.
2. **The galaxy.** `AT_SOL` 0.01 and `FIXING` 3.4 in `galaxy.py`. With them Tumult's neighbourhood has almost none
   (1 in 5,677). If shapeshifters should be seen near Tumult at all, raise `AT_SOL` or lower `FIXING`.
3. **Extinction.** Scope, the number released to restore, one artifact or three, whether an artifact is tied to a
   species or an element, which vessels carry.
4. **The next giant.** A Giant or Kaiju outline is 400 to 2,000 cells, which needs a larger grid and a longer
   training than this one's two hours on one core. Say which, or say swarms stop at Big and larger colonies are
   reached by the ladder's growth.
5. **Woven bodies.** See the fit rows above.
6. **Unity and the Fauna Lab.** Section 10.

## 9. Where things are

- Page: https://claude.ai/artifact/PxRMdiMBCvCnuEeByNbL3D (the "Shapeshifters" artifact; rebuild with `build.js` and publish to the same artifact)
- Code: `Tools/Build/fauna_kit/shapeshifter/` (README there). No law file and no tracked kit file was changed.
- Saved outside the repo, under the project's files `shapeshifters/`: the new genome fits (`fits/`; with
  `mesh-genomes/fits_v4/` they are the full set for `GENOME_OUT`), the automaton's checkpoints (`swarm/`), the
  page and its data.
- Everything ran on one four-core machine's CPU. No Froglet Compute job was queued.

## 10. What a port would need (written before the port; section 12 is what was built)

- **The skin** is decoded from its genome every frame (32 strands, 10 control points each, 2,880 vertices). The page
  does this on the CPU in JavaScript at 60 frames a second in software drawing. Baked keyframes are not enough:
  with 16 keys a line still misses the turning line by 2.8% of the body's length half way between keys.
- **Prisms** need a seat (a skin vertex) and an offset; they are colliders, so they move on the CPU as in
  `GrownLimbDriver`.
- **Convert** is a swap to the species' own prefab at the moment the skin equals the species' genome; prisms are
  already at their designed places.
- **The swarm** is a 32 by 48 automaton, about a millisecond a step in JavaScript, ten steps a second.
- A colony has no Unity path yet (`FAUNA_LADDER.md`), so a fused giant has none either.
- Where shapeshifters spawn would read `galaxy.py`'s rule from a cell's distance; that changes spawn profiles and
  is `/ecology`'s.

## 11. Limits

- Half way along a line the body is a tangle, not a creature. Strands are paired by nearness, not by symmetry, so
  left and right are not kept alike through a turn.
- The bar does not measure strands passing through each other or through the crystal during a turn.
- Older genomes were fitted to a species' Time form where it has one, the newest to the body as its spec grows it.
  A converted body shows the form its genome was fitted to.
- The swarm's outline is flat with a thickness. Only the Whale and the Volvox have one.
- The galaxy rule, extinction and restoration are design. The numbers in section 6 come from the page, not from
  play.

## 12. In the game (2026-12-12)

Garrett: "lets get it fully fleshed out and into cosmic shore. along with all the skills that will be useful in
getting this fauna updated to contain all other fauna forms as new fauna are introduced ... I want a new cell in the
cell selector that is 100% shapeshifters including a random kaiju the swims around the cell."

### What was built

- **The library** (`Assets/_SO_Assets/Shapeshifters/ShapeshifterLibrary.bytes`, 879 KB, generated by
  `unity_export.py`): 136 forms (102 one-crystal bodies, 34 colony parts) as half-float genomes, each prism's seat
  (the skin vertex it rides, its place, facing, size, whether it is a sting), each form's size in each element, the
  lines that passed the lab's bar with the least seconds each may take, and 7 colonies with a layout for every crystal
  count they can hold.
- **The corpus** (`Tools/Build/fauna_kit/shapeshifter/corpus/`): every form's matched genome, now in the repository
  (it was in `/tmp`). Adding a form never moves another.
- **Nine C# classes** (`Assets/_Scripts/Controller/Environment/FloraAndFauna/Shapeshifter/`). Four are pure C# (the
  reader, the decoder and the turning line, the colony pose, the orbit) so the harness can compile them as they ship.
  `ShapeshifterFauna` is a `LightFauna` whose body is built from the library; `ShapeshifterColony` and
  `ShapeshifterMember` are a kaiju on the worm colony's pattern.
- **Three prefabs, ten configs, one cell**, all generated by `Tools/Build/author_shapeshifter_cell.py`, and the cell's
  entry in the Cell Selector (Menu_Main's `Cell.CellConfigs`).
- **Skills**: `/shapeshifter` (working on the class in the game) and `/shapeshifter-sync` (a new or reshaped fauna
  becomes a form: `sync.py run`); pointers from `/fauna-maker`, `/fauna-ladder` and `/fauna`.

### How the lab's four moves became the game's

| lab | game |
|---|---|
| drift | after 20 to 47 s at rest (Garrett, 2026-12-13: "about 30% as often"; was 6 to 14 s), a change to a random same-count neighbour (the form's `Side` lines) |
| school | every frame, free shapeshifters swim together by their size: small ones school tight and quick, large ones pod loose and slow, each pair keeps the larger body's room (`ShapeshifterSchool`, harness bar B12) |
| step down (kill a prism) | `OnBodyPrismExploded` removes the prism; when the body next rests it changes to `BodyOfCount` |
| step up (feed) | trail eaten is banked (`OnFed`); 16 volume grows a prism at the heart and the body goes one rung up |
| steer and convert (artifact) | `TryConvert()`: at rest on a form that is a real species, match at least 0.9; no trigger yet |

The game eases every change with smoothstep, which is what the lab's pace rule assumes (its 1.5 is smoothstep's peak
speed). A change's seconds are the largest of a floor (0.8 s), the library's pace for that line, and the same rule
applied to the change of SIZE between the two forms (a Mass Tadpole is 7.5 times the body one rung up: 1.7 s).

### Bars (the harness, `bash Tools/Build/shapeshifter_harness/run.sh`): 11 of 11 pass

| bar | result |
|---|---|
| B1 library shape | 102 bodies, 34 parts, 464 lines; 0 seats off the skin, 0 lines to the wrong count |
| B2 the ladder is whole | 20 of 20 prism counts have a body |
| B3 the skin is the lab's | worst vertex 0.0012 u, 0.002% of the body (bar 0.5%) |
| B4 a line ends on its forms | exact |
| B5 the pace is the lab's | within 0.04% (bar 1%) |
| B6 colony stations are the lab's | 110 members, worst place 0.0006 u |
| B7 colony layouts | 7 colonies, 3 kaiju, 0 bad layouts |
| B8 mesh topology | 8,960 triangles, 0 bad indices |
| B9 a shifting body's frame | 0.14 to 0.20 ms a shift and decode on one core here (bar 1 ms) |
| B10 the orbit | 0 stations inside the membrane's clearance; a kaiju covers at most 59% of its circle |
| B11 element sizes | 0 bad sizes; the largest change of size along one line is x7.5 |

Also: the reference compile reports 0 errors in the changed files in the player and the editor configurations (each
proven to read the new files with a planted error), and the sync was run end to end on a throwaway species (added,
then removed; see the PR). `ShapeshifterTests` (12 edit-mode tests) compile and **have not run**: no Unity is here.

### Readings I chose (yours to change)

1. **"Swims around the cell" = circles it outside the membrane**, at 1.15 times its radius. Inside, a kaiju (3 cells
   long) cannot fit without crossing the nucleus, and it would add millions of volume to the cell's ladder.
   `orbitClearance` is exposed; under 1 it swims inside and the ladder must be authored again.
2. **Conversion is the fixing artifact** (2026-12-13, below). Missions, hold and steer are yours to design (section 6).
3. **A conversion passes its heart into the species** (Garrett, 2026-12-13, decision 3B; it used to leave a loose heart).
4. **A Space shapeshifter is thinned in the decoder** (Garrett, 2026-12-13, decision 4B): its strands are 0.6 as wide
   (`Shapeshifter Shapes.asset` `spaceStrandWidth`; harness bar B14). The game's prefab-mesh Space erosion still has
   nothing to read, so the prefabs keep `spindleAuthoredEroded`.
5. **A kaiju is not sized by element** (its members are the size their stations give them); its element shows in its
   hearts and its armour. A Mass kaiju's shields may crowd its hearts: for the editor to show.
6. **Free shapeshifters neither breed nor starve.** They grow on trail and shrink when shot. Six of each element.
7. **The skills are in the repository** (`.claude/skills/`), so every collaborator's session has them.

### The fix and the lifecycle (2026-12-13)

Garrett: "make a conversion in game artifact now so that conversion is not a stub. when shapeshifters starve they should
only loos one prism at a time while starving, and grow prisms while consuming. both of these triggering a shift to a new
form. shape shifter grow instead of breeding. they can split and merge as well. when their count is too high they merge,
too low and they split. this is why the big and giant fauna are useful. new crystals are only minted after consuming
prisms. otherwise mergers and splits should result in the same or fewer crystals on the new form which results in excess
crystals becoming active lime crystals."

- **The fixing artifact** (`ShapeshifterFixer`): one loose `ArtifactPickup` with id `shapeshifter-fix` per cell, spilled
  where the shapeshifters swim when none stands. Any vessel can use it on any shapeshifter (Garrett, 2026-12-13, item 17; it only converts, hold and steer will be vessel abilities, item 16C). A player takes it with RB (the payload system's own rules: RB
  again lets it go, a dying vessel drops it). Carried within 60 u of a shapeshifter at rest on a real species' form for
  2.5 s, it converts it. Section 6's "hold" and "steer" verbs are not built; its look is the payload's placeholder.
- **The tour** (`ShapeshifterTour`, item 21: "trim down the fauna into just the right number of prisms and know that it
  will morph and spend some time with each of the different fauna with the same prism count"): a drift goes toward the
  body of its count it has been longest away from, by the fewest changes along same-count lines walked either way (a
  turning line is the same body read backwards). Held at a count, it visits every body of it, every round (bar B15:
  99 starts, none missed a body; at most 55 drifts between two visits to one body, the largest count has 27 bodies).
- **Starve**: 45 s without a meal sheds one prism as a skeleton (its mass stays in the cell) and the body steps down; it
  never sheds its last. **Grow**: unchanged, 16 volume eaten is a prism and a step up.
- **Mint**: every 64 volume EATEN mints a crystal (at most 4 held). Mass gained by a merge mints nothing.
- **Merge and split** (`ShapeshifterKin`): "count" is read as the school's: like-sized companions within sight, against
  the company its size keeps (ten small, two large). Over 1.5 x: it devours the nearest like-sized companion at rest
  (prisms together at most 20); the companion's heart drops as an active lime crystal, its prisms are banked and regrow
  here one rung at a time, its unspent minted crystals come along. Under 0.5 x, holding a minted crystal and 2+ prisms:
  half its prisms leave and are the body of a new shapeshifter beside it, whose heart is the minted crystal. A split
  never makes a crystal; a merge always frees one. Only free shapeshifters; kaiju colonies neither merge nor split yet.
- **Population**: the seeder only restores a species from nothing (floor 1); the cap is 12 of each element.

- **The dragon swims along its own S** (Garrett, 2026-12-13: "a 3d hierarchical sinusoidal pattern ... the dragon
  traces through its own path"). A serpent colony's S is its path's, not its stations': circle, a slow 3D swell, the
  body's own S, and the limbs' and whiskers' small waves on top (`ShapeshifterSerpent`,
  `fauna_kit/shapeshifter/serpent.py`). Every member is where the head was. Other colonies still bend their stations
  round the circle.

### Limits of the port

- Not replicated: for worlds one simulation owns.
- The skin uses the shared spindle material; nothing about the lab page's look was ported.
- Decodes are budgeted (8 a frame across all shapeshifters): with many changing at once each updates less often.
- A body with no viable line at its new count changes by the nearest body, which the lab's bar did not pass.
- The swarm that fuses into a giant and the galaxy rule are still lab only.

## 13. Large, Giant and Kaiju: one form each, made of many crystals (2026-12-13)

Garrett, decision sheet item 5: "only one form for large, giant, and Kaiju fauna. Lets have them be multidomain and
multielement. Lets try to balance the domains and elements across all of them, but each one is an expression of its
domains and elements. lets have merger require the larger form as a subset of the swarm. and splits only form into
what they can as well. if flora are consumed then they can grow toward large, giant, or kaiju. kaiju leaving a cell is
how a cell can deal with too many shifters. we will need many more forms." Item 12: "we can have swarms converge
before merging ... so the form they converge to has a connection to the form they merge to." Later the same day:
"Giant fauna should have an omni crystal as their heart, where a small fauna would have a crystal. the ark is
mimicking giant fauna. kaiju should have a little cell with its own omnicrystal in place of their heartcrystal", and
"the real volvox should reproduce like a real volvox".

### The model

- **A crystal is a token**: one element (Charge, Mass, Space, Time) and one domain (Jade, Ruby, Blue, Gold), 16 in
  all. Every colony member is one crystal, so every station of every colony carries one token: its RECIPE (in the
  colony file, `ladder/recipes.py` checks it). A colony's lead element and domain (`EXPRESSES`) are the ones it shows.
- **The roster** is 24 colonies, 8 per tier; in each tier every element and every domain leads exactly two
  (`recipes.py check`, `table --md`; renders `recipes.py sheet`).
- **Converge**: a swarm holding tokens `have` becomes the colony and count whose recipe is a subset of `have`, the
  largest count first, then the recipe whose element and domain shares are nearest the swarm's. Recipes nest
  (`layout(c - 1)` is `layout(c)` less one station), so the largest count that fits is found from the top.
- **Split**: converge repeatedly on what is left; what fits nothing goes free. No crystal is ever made.

### In the game

| rule | how | where |
|---|---|---|
| a crystal minted by eating | the shapeshifter's element, the domain of the prism it ate | `ShapeshifterFauna.OnFed`, `Fauna.LastBiteDomain` |
| converge, then merge | a crowded shapeshifter counts the crystals within 600 u; if they converge to a colony, the nearest who hold its recipe swim together 6 s, then merge; used hearts pass in (3B), spare hearts drop | `TryConverge`, `MergeIntoColony` |
| where a merged colony lives | Big and Giant: a circle round the cell's centre through where the swarm met, inside the membrane; Kaiju: the same, then it spirals out and leaves with every crystal | `ShapeshifterColony.Prepare`, `ShapeshifterOrbit.Through`, `Depart` |
| which colony a crowd becomes (2026-12-18, Garrett's "yes" to the transitions study's recommendation 4) | not only the largest recipe it holds: every colony and count it can make by its crystals (recipe holders nearest first, then fillers that bring the prisms nearer) or by its prisms (bodies nearest first summing exactly to the form's), the lowest change winning; a Big needs at least 6 bodies (`leastBigSwarm`, Garrett's card: "Wait for about 6 bodies"). Twin of the model, bar B25 | `ShapeshifterRecipes.Choose`, `ShapeshifterFauna.ChooseFrom` |
| a merged colony grows in (2026-12-18) | it is born at the size its swarm was (its mimic's scale, or the crowd's spread without one) and grows to its own over `growSeconds` (10 s), its circle widening only as the body needs; a Kaiju's swarm mimics it at about 0.13-0.16 of its length, so without this it appeared six times larger than the swarm that made it | `Prepare(fromScale)`, `Grown`, `Widen` |
| a merged colony grows into its size by eating (2026-12-19, Garrett: "new forms can grow into their size by eating") | a Big or Giant is weighed at its own size once its members are born; it shows the size its swarm's mass pays for (the cube root of brought over full volume) and, while short, grazes the nearest flora prism within `biteReach` of each member in turn every `biteSeconds`, the meal counted by the cell's ecology, until it is full; then it stops eating. A colony that breaks before it is full frees its members with that share of their prisms. A Kaiju owes the cell nothing (it leaves) and grows over `growSeconds` | `Prepare(broughtVolume)`, `GrowIntoSize`, `Graze`, `PaidShare` |
| a thin-spined mimic rolls its members (2026-12-19, thin-parts thread) | a recipe with `roll` > 0 (lionfish, mantis shrimp, seadragon) rolls each member about its heading, at most roll x its turn cap a step, so its thin axis follows the field's surface normal: flat bodies lie in a fin. Drawing only (places unchanged). Lab: held-out loss 2-15% lower. Twin of school.js "ROLL TO SHEET", bar B27 | `ShapeshifterMurmuration.RollToSheet`, `ShapeshifterMimic.Up`, `ShapeshifterFauna.SwimUp` |
| grow | a colony takes in the free shapeshifter whose crystal its next count asks for | `ShapeshifterColony.TryAbsorb` |
| hurt, split | a member's death: the largest count of its own colony its members hold, else the largest colony they make; members with no station go free as shapeshifters | `CloseRanks`, `GoFree` |
| bud (the Volvox) | at its full count it ripens 90 s, then becomes two of its kind | `Bud`, the table's `@buds` line |
| hearts of the largest | a Giant carries a sealed omni crystal, a Kaiju a little cell round one; freed when it dies | `KeepHeart`, `FreeColonyHeart` |

The solver (`ShapeshifterRecipes`, pure C#) is held to `recipes.py` case by case by harness bar B18 (every colony's
floor and top, seeded random swarms, a one-domain swarm), and the merged colony's circle by B19.

### Readings taken (Garrett's to change)

- Free shapeshifters are born in any of the four domains (`bornInAnyDomain`, set by the generator). Without it a
  one-domain cell can never hold a many-domain recipe; it departs from "fauna spawn in one colour" for this cell only.
- A minted crystal takes the shapeshifter's own element and the domain of what it ate.
- A minted crystal the merge has no room for drops as an active lime crystal beside the body that carried it (Garrett,
  2026-12-19: "yes spare crystals drop as lime"), as does every minted crystal of a shapeshifter that dies, that a
  colony takes in, or that a pairwise merge cannot carry past four (`LifeFormCrystal.FreeLoose`). A spare heart drops
  as a lime crystal as before.
- A Giant's omni heart costs no crystals. Garrett (2026-12-13): "it should be inactive (blue) and activate upon death
  consistent with other fauna": it is a living heart (blue, sealed) and activates when the colony dies.
- The shipped random kaiju also uses its recipe: hurt, it sheds free shapeshifters outside the membrane, which swim
  home.

### Not built

- A real fauna for each new form (item 17): the colonies have no species configs, so none converts.
- Two colonies merging with each other, and a colony absorbing a minted crystal (only hearts are taken in).
- A split's second-largest form as a colony of its own (only budding makes two colonies; other splits keep the
  largest and free the rest).


## 14. Shifting Sea: the showcase cell (2026-12-18)

Garrett, 2026-12-17: "the learned field balanced is perfect for the fauna and the ragdoll chain is perfect for the
shapeshifters. the ecology test was great. now get everything into the game and make me a new cell in the cell selector
that lets me feel the full potential of everything we have done." What came in, each held to its lab by a harness bar:

| piece | code | lab | bar |
|---|---|---|---|
| ragdoll chain turns (shapeshifter skins) | `ShapeshifterRagdoll`, `ShapeshifterBody.Turn` | vertex-turns bench drag chain | B20 |
| mimic murmuration (a converging swarm schools as its colony, then merges) | `ShapeshifterMurmuration`, `ShapeshifterMimic`, baked bank `ShapeshifterMurmurationFields.bytes` (`fauna_kit/shapeshifter/murmuration/bake_fields.py`; `fields.py` builds, checks and trains one colony's field from the repo alone) | field-boids mimic page, school.js | B21, B22 |
| ecology (graze, grow gate, split, merge, break to meet the cell's demand) | `ShapeshifterEcology`, `ShapeshifterFauna.TickEcology`, `ShapeshifterColony.BreakApart` | shapeshifter-eco eco.js | B23 |
| learned turn field (grown fauna) | `FaunaTurnField`, `GrownLimbDriver`, `SpindleGrownSway.hlsl`, basis baked by `fauna_kit/unity_port.py` (`turn_field/basis.py`) | vertex-turns balanced field r1m8 | B24 |

The ecology runs only in a cell whose spawn profile has flora, so the Shapeshifters cell is unchanged. In Shifting Sea
(`Tools/Build/author_showcase_cell.py`) shapeshifters eat flora; they still do not breed by feeds and do not starve: the
split is their birth and the ecology's merge and break keep their number at the food (rule 9, decided again for this
cell). Jitter (Garrett, same day): the learned field reads its turn history through a 0.1 s low-pass
(`GrownLimbDriver.turnSmoothing`); a retrained smoother field ships in the bank too (`turnField`, spec `unity.turn_field`).
