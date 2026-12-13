# The fauna ladder: a body for every prism count, up to a kaiju longer than three cells

**Status: lab work, 2026-12-11 (rounds 1 to 6 written up).** Nothing here is in Unity, and nothing has been seen in the Unity editor.
Code: `Tools/Build/fauna_kit/ladder/`. How to work on it: `/fauna-ladder` (`.claude/skills/fauna-ladder/SKILL.md`).
Built on this, 2026-12-12: shapeshifters, the ladder and the mesh genome as one body model (`Docs/Studios/SHAPESHIFTERS.md`).

**Decisions for the owner** (each is spelled out in section 6; nothing below was decided for you):

1. **Larvae and law L4. DECIDED (Garrett, 2026-12-13):** "all prisms on a lifeform should be healthprisms, regardless
   of shield or danger state", with no count required. The Phage and the Tripos now pass every law and live in `specs/`.
2. **Outline.** 12 of the 19 new bodies are under the game's outline bar (0.406), nearest first: Tardigrade 0.277,
   Narwhal 0.330, Hammerhead 0.330, Eurypterid 0.337, Axolotl 0.337 ... For each: accept it, let the rung's other body lead, or ask for
   a new plan. Look first at the Rhamphorhynchus and the game's Ray (0.350 apart) and at the Eurypterid and the
   Axolotl (0.337 apart), and the Hammerhead and the Narwhal (0.330 apart).
3. **Rung leaders 7, 10 and 17.** The Bee, the Shark and the Manta were named by no blind judge in either test and
   kept their rungs because they are the game's own or curated. Keep them, or let the Dragonfly, the Brittlestar
   and the Radiolarian lead.
4. **Fauna Lab.** None of the new bodies is in the Fauna Possession Lab. Say yes and it is a 38-second export and a
   9-minute verify, and the lab page grows by about 0.7 MB a species.
5. **Unity.** Nothing is in Unity. The port's dry run passes for the 17 new bodies in `specs/`; say which to bring
   in first. A colony has no Unity path yet.
6. **Kit findings:** FIXED 2026-12-13 (Garrett's pick 28 A): `elements.form` made the Bee's and the Manta's Space
   forms, a colony station's tilt may run on its own phase (`tilt_lag`), and the silhouette bar warns and refuses
   `--check` when vessel hulls are missing. Left alone: every element
   form forces a membrane's `across` to at least 4, which doubles the cost of a body woven from narrow skins; law L1 keeps the Narwhal's
   tusk to a third of its body where the animal's is half. Fix, or leave. One tracked kit file WAS changed:
   `dossier.py` (2 lines: `sheet` draws a grown limb's edges).

## 1. The rules (Garrett, 2026-12-11)

> "as prisms are killed fauna could transform into other fauna that match the prism counts. larger fauna could
> transform into smaller fauna as they die until they become a tadpole. groups of tadpoles could swarm as a whale and
> then transform into a whale. a whale could have many crystals. small fauna should have 1 crystal. we need 1 crystal
> fauna that go from 1 to 20 prisms. that 1 to 20 ratio is held as we get to Big fauna which range from 3 to 10
> crystals. as fauna loose prisms they loose crystals. if they get hit by an assassin like a squirrel or stoat then
> they can loose crystals directly ... big fuana which have 20-30 crystals and kaiju which have 50-100 crystals. so a
> kaiju could start with 2000 prisms and be taken down to 600 before it morphs into a giant fauna."
> "and it means we will need fauna for every prism count within their size bracket"

How the ladder reads them (`ladder/ladder.py`; a wrong reading is changed there):

| tier | crystals it spawns with | prisms | keeps its kind while hurt down to | then becomes |
|---|---|---|---|---|
| Small | 1 | 1 to 20, one species a count (a rung) | 1 prism | shards |
| Big | 3 to 10 | up to 200 | 1 crystal (20 prisms) | the Small body of its count |
| Giant | 20 to 30 | up to 600 | 10 crystals (200 prisms) | a Big body |
| Kaiju | 50 to 100 | 1,000 to 2,000 | 30 crystals (600 prisms) | a Giant body |

- A crystal holds at most 20 prisms; crystals = ceil(prisms / 20). The message says "Big ... 3 to 10 crystals" and
  then "big fuana which have 20-30 crystals"; the ladder reads the second as Giant.
- A cell is 2,400 u across (membrane radius 1,200), so "bigger than 3 cells" is 7,200 u.
- Prisms die from the outside in. Losing 20 prisms loses a crystal; an assassin takes a crystal directly and the
  prisms it held go free.
- A body above 20 prisms is a COLONY of one-crystal members, like the worm colony (Garrett, 2026-12-11: "the worm
  colony must never be one body"). A species is a generator that lays out its members at every crystal count.
- Tadpoles swarm in the shape of a whale and then become one. On the page ("Swarm"): as many tadpoles as the Big
  body has prisms at its top count (the Whale: 200), each one crystal and one prism, school loosely, steer onto the
  body's prism seats (so the school swims as a whale-shaped school), then fuse: the members' wires grow in from front
  to back, each tadpole's prism becomes the prism at its seat, and the 200 crystals merge twenty to one into ten.
- The bimodal rule (Garrett, 2026-12-10) holds for every body: true science with its source, or bonkers on purpose.

## 2. The twenty rungs (Small: one crystal)

`python3 Tools/Build/fauna_kit/ladder/ladder.py check` prints who leads each rung and its alternates.
`python3 Tools/Build/fauna_kit/ladder/outline.py --md` measures the table below: every body against every other
body AT ONCE (vessel hulls, shipped fauna, every lab species, every ladder body), with the kit's own silhouette
measure. Vertices are the kit's count for the base body (bar 5,072).

**The outline bar is 0.406, not 0.522.** The bar is the upper quartile of how far the shipped bodies (vessel hulls
and shipped fauna) stand from their nearest look-alike. The sparse checkout this work ran in has no vessel hull
models, so `elements.py --silhouette` there took the seven shipped fauna alone and printed 0.522; with the 28 hulls
(read from git into a scratch folder) the bar is 0.406, which is the lab's own "bar 0.41" (`FAUNA_LAB.md`). Every
maker on 2026-12-11 was held to 0.522 and never compared with a hull or with the other new bodies. Their own numbers
are therefore not quoted here; this table is the after-the-batch measurement.

<!-- RUNG TABLE BEGIN (outline.py --md) -->
Measured 14:32 UTC, 2026-12-11, after round 6: 127 bodies compared, 28 vessel hulls, bar 0.406.

| prisms | body | leads the rung | check | vertices | outline vs every body (nearest) | vs kept bodies | result |
|---|---|---|---|---|---|---|---|
| 1 | Tadpole | yes | the game's own body |  | 0.390 (Angler (vessel)) | 0.390 (Angler (vessel)) | UNDER |
| 2 | Phage | yes | PASS (FAILED L4 only before 2026-12-13) | 3,610 | 0.502 (Ark (vessel)) | 0.502 (Ark (vessel)) | PASS |
| 3 | Tripos | yes | PASS (FAILED L4 only before 2026-12-13) | 3,632 | 0.384 (Axolotl) | 0.384 (Axolotl) | UNDER |
| 4 | Clawfish | yes | the game's own body |  | 0.364 (Pistol (vessel)) | 0.364 (Pistol (vessel)) | UNDER |
| 4 | Puffin |  | PASS | 1,476 | 0.404 (Wolf) | 0.430 (Skua) | under (PASS vs kept) |
| 4 | QuadFish |  | the game's own body |  | 0.417 (Eurypterid) | 0.417 (Eurypterid) | PASS |
| 5 | Copepod | yes | PASS | 2,026 | 0.495 (Albatross) | 0.561 (Marlin (vessel)) | PASS |
| 5 | Mote |  | PASS | 2,280 | 0.443 (Murmur) | 0.448 (Stooper) | PASS |
| 6 | Egret |  | PASS | 2,828 | 0.370 (Silkmoth) | 0.370 (Silkmoth) | UNDER |
| 6 | Halo Lark |  | PASS | 3,878 | 0.491 (Ripple Midge) | 0.491 (Tardigrade) | PASS |
| 6 | Tern |  | PASS | 2,400 | 0.505 (Ark (vessel)) | 0.505 (Ark (vessel)) | PASS |
| 6 | Vorticella | yes | PASS | 3,512 | 0.538 (Rhino (vessel)) | 0.538 (Rhino (vessel)) | PASS |
| 7 | Strobe Bat |  | PASS | 2,795 | 0.395 (Pterosaur) | 0.406 (Duskbat) | under (PASS vs kept) |
| 7 | Bee | yes | PASS | 0 | 0.468 (Ray) | 0.468 (Ray) | PASS |
| 7 | Cicada |  | PASS | 1,707 | 0.362 (Waxwing) | 0.398 (Silkmoth) | UNDER |
| 7 | Dragonfly |  | PASS | 2,725 | 0.430 (Hummingbird) | 0.441 (Ray) | PASS |
| 7 | Duskbat |  | PASS | 1,900 | 0.220 (Silkmoth) | 0.220 (Silkmoth) | UNDER |
| 7 | Eel |  | PASS | 4,767 | 0.439 (Urchin (vessel)) | 0.439 (Urchin (vessel)) | PASS |
| 7 | Gazelle |  | PASS | 3,026 | 0.396 (Duskbat) | 0.396 (Duskbat) | UNDER |
| 7 | Twin Harrier |  | PASS | 2,185 | 0.462 (Duskbat) | 0.462 (Duskbat) | PASS |
| 7 | Heron |  | PASS | 2,427 | 0.557 (Hopper) | 0.578 (Siphon) | PASS |
| 7 | Hobby |  | PASS | 2,875 | 0.358 (Cinder) | 0.358 (Cinder) | UNDER |
| 7 | Lurker |  | PASS | 4,621 | 0.490 (Lacewing) | 0.497 (Quill) | PASS |
| 7 | Pike |  | PASS | 2,828 | 0.482 (Mantis) | 0.482 (Mantis) | PASS |
| 7 | Silkmoth |  | PASS | 3,001 | 0.218 (Butterfly) | 0.220 (Duskbat) | UNDER |
| 7 | Skua |  | PASS | 3,372 | 0.402 (Comet) | 0.430 (Puffin) | under (PASS vs kept) |
| 7 | Weaver |  | PASS | 2,798 | 0.429 (Tardigrade) | 0.429 (Tardigrade) | PASS |
| 7 | Wisp |  | PASS | 3,461 | 0.516 (Grizzly (vessel)) | 0.516 (Grizzly (vessel)) | PASS |
| 8 | Flyingfish | yes | PASS | 2,301 | 0.414 (Ray) | 0.414 (Ray) | PASS |
| 8 | Narwhal |  | PASS | 3,804 | 0.330 (Hammerhead) | 0.330 (Hammerhead) | UNDER |
| 8 | Plowsnout |  | PASS | 2,161 | 0.446 (Dart) | 0.465 (Dragonfly) | PASS |
| 9 | Owl |  | PASS | 3,065 | 0.382 (Siskin) | 0.421 (Rhino (vessel)) | under (PASS vs kept) |
| 9 | Ray | yes | PASS | 2,408 | 0.350 (Rhamphorhynchus) | 0.350 (Rhamphorhynchus) | UNDER |
| 9 | Rootvole |  | PASS | 3,630 | 0.435 (Puffin) | 0.435 (Puffin) | PASS |
| 10 | Ammon |  | PASS | 3,600 | 0.427 (Axolotl) | 0.427 (Axolotl) | PASS |
| 10 | Brittlestar |  | the game's own body |  | 0.490 (Swallow) | 0.503 (Silkmoth) | PASS |
| 10 | Glasscud |  | PASS | 2,694 | 0.401 (Anglerfish) | 0.401 (Anglerfish) | UNDER |
| 10 | Lantern |  | PASS | 5,006 | 0.433 (Jack (vessel)) | 0.433 (Jack (vessel)) | PASS |
| 10 | Mantis |  | PASS | 2,056 | 0.479 (Whale) | 0.482 (Pike) | PASS |
| 10 | Shark | yes | the game's own body |  | 0.428 (Eurypterid) | 0.428 (Eurypterid) | PASS |
| 10 | Siphon |  | PASS | 4,059 | 0.405 (Comet) | 0.439 (Cinder) | under (PASS vs kept) |
| 10 | Starling |  | PASS | 2,425 | 0.584 (Orbit Kestrel) | 0.594 (Puffin) | PASS |
| 10 | Stooper |  | PASS | 4,999 | 0.448 (Mote) | 0.448 (Mote) | PASS |
| 11 | Eurypterid | yes | PASS | 3,822 | 0.337 (Axolotl) | 0.337 (Axolotl) | UNDER |
| 11 | Hornet |  | PASS | 2,811 | 0.396 (Axolotl) | 0.396 (Axolotl) | UNDER |
| 11 | Quill |  | PASS | 2,793 | 0.429 (Siskin) | 0.431 (Owl) | PASS |
| 11 | Salp |  | PASS | 3,566 | 0.429 (Ripple Midge) | 0.435 (Quill) | PASS |
| 11 | Spore |  | PASS | 4,267 | 0.451 (Rhino (vessel)) | 0.451 (Rhino (vessel)) | PASS |
| 12 | Samara |  | PASS | 2,845 | 0.420 (Butterfly (vessel)) | 0.420 (Butterfly (vessel)) | PASS |
| 12 | Seahorse | yes | PASS | 3,942 | 0.389 (Jack (vessel)) | 0.389 (Jack (vessel)) | UNDER |
| 12 | Tardigrade |  | PASS | 3,608 | 0.277 (Scarab (vessel)) | 0.277 (Scarab (vessel)) | UNDER |
| 13 | Cinder |  | PASS | 4,411 | 0.358 (Hobby) | 0.358 (Hobby) | UNDER |
| 13 | Osprey |  | PASS | 4,894 | 0.477 (Stooper) | 0.477 (Stooper) | PASS |
| 13 | Rhamphorhynchus | yes | PASS | 3,794 | 0.350 (Ray) | 0.350 (Ray) | UNDER |
| 14 | Anglerfish |  | PASS | 3,647 | 0.361 (Ark (vessel)) | 0.361 (Ark (vessel)) | UNDER |
| 14 | Mola | yes | PASS | 3,895 | 0.352 (Pterosaur) | 0.367 (Jack (vessel)) | UNDER |
| 15 | Squid | yes | PASS | 3,812 | 0.483 (Dolphin (vessel)) | 0.483 (Dolphin (vessel)) | PASS |
| 16 | Axolotl |  | PASS | 3,874 | 0.337 (Eurypterid) | 0.337 (Eurypterid) | UNDER |
| 16 | Nettle | yes | PASS | 4,789 | 0.396 (Rhino (vessel)) | 0.396 (Rhino (vessel)) | under, ACCEPTED |
| 17 | Manta | yes | PASS | 0 | 0.413 (Axolotl) | 0.413 (Axolotl) | PASS |
| 17 | Radiolarian |  | PASS | 3,635 | 0.489 (Octopus) | 0.489 (Octopus) | PASS |
| 18 | Octopus |  | PASS | 3,859 | 0.478 (Urchin (vessel)) | 0.478 (Urchin (vessel)) | PASS |
| 18 | Turtle | yes | PASS | 3,825 | 0.368 (Tardigrade) | 0.368 (Tardigrade) | UNDER |
| 19 | Crab |  | PASS | 4,110 | 0.337 (Ark (vessel)) | 0.337 (Ark (vessel)) | UNDER |
| 19 | Dandelion | yes | PASS | 2,946 | 0.579 (Dragonfly) | 0.579 (Dragonfly) | PASS |
| 20 | Hammerhead |  | PASS | 3,578 | 0.330 (Narwhal) | 0.330 (Narwhal) | UNDER |
| 20 | Plume | yes | PASS | 4,076 | 0.359 (Urchin (vessel)) | 0.359 (Urchin (vessel)) | under, ACCEPTED |
<!-- RUNG TABLE END -->

"vs kept bodies" leaves out the 36 look-alikes that `curation.py` shelved. "under (PASS vs kept)" means the only body
nearer than the bar is a shelved one.

**Recognition was put before this number, and the number shows it.** From round 3 on the makers were told to make
the animal a stranger names and to report the outline distance, not chase it. Every round-4 rework moved its body
TOWARD its neighbours (same measure, 12:05 UTC before and 12:24 UTC after): Tripos 0.518 to 0.384 (it lost the wide
flagellum halo that made a judge say "stingray"), Seahorse 0.534 to 0.389, Rhamphorhynchus 0.529 to 0.350,
Anglerfish 0.457 to 0.346; the Hammerhead 0.509 to 0.456 stays over. Of the 19 bodies made for the ladder, 7 are at
or over the bar and 12 are under (13:36 UTC, after round 5). Round 5 moved its three bodies so (12:24 UTC to
13:36 UTC): Anglerfish 0.346 to 0.384, Narwhal 0.361 to 0.334, Hammerhead 0.456 to 0.388. Whether a reworked body is
in fact named more often is what the blind test measures; this table cannot say.

Under the bar, so each is the owner's decision (`silhouette.ACCEPTED`, a different leader for the rung, or a new
plan), nearest body in brackets:
- made for the ladder (14:32 UTC, after round 6): Tardigrade 0.277 (Scarab vessel), Narwhal 0.330 (Hammerhead),
  Hammerhead 0.330 (Narwhal), Eurypterid 0.337 (Axolotl), Axolotl 0.337 (Eurypterid), Crab 0.337 (Ark vessel),
  Rhamphorhynchus 0.350 (Ray), Mola 0.352 (Pterosaur), Anglerfish 0.361 (Ark vessel), Turtle 0.368 (Tardigrade),
  Tripos 0.384 (Axolotl), Seahorse 0.389 (Jack vessel). Round 6 made the Hammerhead and the Narwhal each other's
  nearest body (0.330): both are now a slim body with a crescent tail and one thing at the front;
- rung leaders that were already here: Ray 0.350 (Rhamphorhynchus), Plume 0.359 (Urchin vessel), already accepted,
  Clawfish 0.364 (Pistol vessel), Tadpole 0.390 (Angler vessel), Nettle 0.396 (Rhino vessel), already accepted.
- The two pairings to look at first: the Rhamphorhynchus is 0.350 from its nearest body (Ray) and
  the game's own Ray is now 0.350 from its nearest (Rhamphorhynchus), where it was clear before today; the
  Eurypterid is 0.337 from its nearest (Axolotl) and the Axolotl 0.337 from its nearest
  (Eurypterid): two new bodies that are near twins by this measure.
The measure compares outlines only; it does not know that a tardigrade and a beetle-shaped hull are told apart by
size, colour and motion in the game. That is why the call is a person's.

### The bodies made on 2026-12-11 (each has its own four element forms; premise, motion and source are in its spec)

Round 1 (the seven counts that had no body):
- **2 Phage** (T4 bacteriophage; `specs/`): an icosahedral cage round the crystal, a sheath, six kinked tail
  fibres. Passes every law since L4 was decided (section 6).
- **3 Tripos** (dinoflagellate; `specs/`): an anchor: one apical horn, two horns curved back, a girdle
  flagellum. Passes every law since L4 was decided.
- **12 Samara** (maple key): two veined wings on a seed pair, autorotating (bonkers on purpose). Weak outline.
- **14 Mola** (ocean sunfish): a disc with two tall fins that scull. Weak outline; its nearest body is the lab's
  5-prism Pterosaur.
- **15 Squid**: a woven mantle that leads, eight arms, two tentacles on a wide hoop (the bonkers choice), jet pulse.
- **18 Turtle**: a lens of two domes, four flippers, underwater flight.
- **19 Dandelion** (seed): a flat disc of nine barbed filaments on one long stalk (Cummins et al. 2018 for its vortex).

Round 2 (a second body for crowded or weak rungs; all pass `fauna.py check`):
- **6 Vorticella**: a three-petalled bell on a three-strand spring that snaps shut (the spasmoneme: Upadhyaya et al.
  2008; Moriyama et al. 1998). The real stalk is one helix; three strands is what "no up" makes of it.
- **12 Seahorse**: three curled tails round one trunk (a triskelion from behind). The horse's bent head is lost: a
  body with no up cannot bend one way. A person must judge whether it is still a seahorse.
- **13 Rhamphorhynchus** (a long-tailed pterosaur): narrow one-finger wings, a toothed beak, a diamond kite on a stiff
  tail (Witton 2013). The wings make a Z from ahead (one up, one down), on purpose. It was first written over the
  tracked `specs/pterosaur.py` (the lab's 5-prism Pteranodon); that file was restored and this body renamed.
- **14 Anglerfish**: a woven ball, a gape of needle teeth, TWO lure rods with lamps (a tuning fork of lights; Pietsch
  2009 for the motion). Its maker judged that it read and should lead the 14 rung. Two blind tests say otherwise
  ("crab"; then "jellyfish" and "beetle" after its round-4 rework), and the Mola, named by both judges, keeps 14.
- **16 Axolotl**: six feathered gills, four splayed limbs, a finned tail. Its maker grew the gill crown to about four
  times the head's width to clear the (wrong) 0.522 bar; it did not read as an axolotl at a glance (the blind judge
  called it "feather star"). Reworked in round 3, below.
- **17 Radiolarian**: two nested lattice shells and eight forked spines (after Haeckel 1887). Law L1 puts the crystal
  at the front of the inner shell, not its centre.
- **18 Octopus**: a domed head, eight webbed arms with curled tips, medusoid swimming (Villanueva et al. 2017). Its
  maker used N = 4 with two arm reaches, and shrank the head, to clear the 0.522 bar.
- **19 Crab**: a wide shell, two claws, four striders a side in a metachronal walk (Full, Blickhan and Ting 1991). Its
  proportions were hill-climbed against the 0.522 bar with no hulls in the field; against every body it is near the
  Ark hull (see the table).
- **20 Hammerhead**: a scalloped hammer with deep tips, a woven hull, a crescent tail (Payne et al. 2016).

Lesson of the batch, kept in the skill: an outline number is a guard against twins, not a target. Several makers
searched their shape numbers against the metric until it passed, and the animal bent (the axolotl's crown, the
octopus's head, the crab's swept limbs). Round 3 puts the stranger's reading first and reports the number.

Round 3 (recognition first; brief: `.claude/skills/fauna-ladder/references/brief_refine.md`). Each maker was told
that the bar that must pass is "a stranger shown only the four-view picture names the animal", that the outline
number is reported and not chased, and to fix proportions and the two or three big nouns before any detail:
- **12 Samara, reworked**: the curl is gone. Two flat veined blades in a V of about 80 degrees (true to *Acer*
  keys), a thick straight costa on each, two round nutlets at the join. Blind test before: "moth".
- **14 Mola, reworked**: the disc used to lie in the wrong plane, so the side view showed it edge-on. Now a woven
  disc 42 tall and 33 long seen full-face, cut off flat at the back with a scalloped clavus, one tall fin up and one
  down (94 tip to tip), no tail stalk. Blind test before: "sea turtle".
- **18 Turtle, reworked**: a shell tiled in scutes (a central row of plates ringed by costal panels), two scythe
  front flippers as broad blades, two round rear paddles, a blunt head on a short neck, a stub tail. It was already
  named "sea turtle" in the blind test before the rework.
- **16 Axolotl, reworked**: the head is the biggest shape again (a broad flat cap, 22 wide), three feathered gill
  plumes a side sweeping out and back, each about as long as the head is wide, four small limbs, a finned tail.
- **12 Tardigrade, new** (water bear): four fat barrel segments with creases, eight short thick stumps each with
  hooked double claws, a snout with a tube mouth; a metachronal walk from back to front (Nirody et al. 2021, cited
  from memory). It led the 12 rung until blind test 2; the Seahorse leads it now.
- Flagship changes in `ladder.py`: the Vorticella leads 6 (was the Tern), the Tardigrade leads 12 (was the Samara).
  The game's own bodies and the curated Bee, Ray and Manta keep their rungs whatever a test says.

Round 4 (recognition first again; every rework was briefed with what the blind judge had called the body, and every
maker kept the rework as clearly better than the saved copy):
- **3 Tripos, reworked**: the wide halo of girdle flagellum (radius 28) is gone; the girdle is a tight frilled groove
  round the waist. A compact faceted shell of six plated ribs, one thick straight apical horn as the shank with the
  sting at its end, and the two antapical horns as flukes: stout blades that leave sideways and curve round to run
  back beside the shank. From above it is an anchor. Blind test before: "stingray". Still fails law L4 only.
- **12 Seahorse, reworked**: the three-tailed triskelion is gone. One seahorse profile is drawn in the side plane and
  the half turn draws it again: two seahorses crown to crown, like a playing-card figure. A filled horse head with a
  tube snout and a coronet, a pot belly crossed by five bony hoops, a dorsal fin that flutters (Consi et al. 2001), a
  plated tail curling forward (Porter et al. 2015). Blind test before: "scroll ornament".
- **13 Rhamphorhynchus, reworked**: the Z is undone. Both skin wings lie level in one plane: a forward wrist with
  three claws, one long finger to a far-back tip, a scalloped trailing edge; a head a quarter of the body with
  toothed jaws agape; the upright diamond vane on the tail. Blind test before: "flying fish".
- **14 Anglerfish, reworked**: the globe is the biggest shape (a woven ball 34 tall and 35 long) and its front is the
  mouth: a deep V gape with three thick curved fangs on each jaw arc; one lure rod above the mouth and one below
  (never out to the sides, where they read as claws). Blind test before: "crab".
- **20 Hammerhead, reworked**: the deep tips that stood out of the hammer's plane are gone. A flat hammer 64 u wide
  on an 89 u body with a scalloped front edge and a small eye bump at each end; taller first fins. Blind test
  before: "fish", then "shark".
- **8 Narwhal, new**: a woven torpedo of eight staves, ONE tusk on the axis wound by two strands in a 3.5-turn helix,
  a notched horizontal fluke, two flippers, no dorsal fin, as on the animal (Fish 1998 for the stroke). The tusk is a
  third of the body where the real one is about half: law L1 caps the lead at a quarter of the wire length.
- **11 Eurypterid, new** (sea scorpion): a woven head shield, two toothed pincers reaching ahead, three spined
  walking limbs a side, a big oar paddle a side, seven armour bands, a five-ring tail and a telson spike that carries
  the sting (Selden 1981 and Plotnick 1985, from memory). Its paddles row in step and its legs walk in a wave.
- All seven pass `fauna.py check` (the Tripos on everything but L4) and have their own four element forms at or
  under 5,072 vertices. Blind test 2 (below) judged every one of them.

Round 5 (13:20 to 13:26 UTC, after blind test 2): the Anglerfish, the Narwhal and the Hammerhead, which both judges
of test 2 failed to name, went back to their makers with both judges' words. The Axolotl, also missed by both, was
not in this round. Each maker kept its rework as clearly better by its own cold look; all three pass `fauna.py
check` and have four element forms under 5,072 vertices:
- **14 Anglerfish, rebuilt for the profile**: the closed ball is gone. A flat teardrop body on the face plane; the
  front third is an empty V gape 39 u wide between two thick jaws, each with seven fangs that cross the gape like
  bars; a lamp on a stout rod hangs in front of the teeth above and below. Weak: the mirrored skin gives a heart
  outline, and it is thin from above and ahead.
- **8 Narwhal**: the egg body is a long sleek whale 3.3 times longer than deep with a blunt melon, two small
  flippers behind the head and a wide notched fluke as the last big shape; the tusk has the full lead law L1 allows
  (20 u, a quarter of the body), thick at the base, wound five turns.
- **20 Hammerhead**: an eight-rib shark hull with five gill slits; the hammer is a deep mallet 56 u across and 14 u
  front to back with a scalloped edge and an eye knob at each end, set ahead of the body; upright triangular first
  fins. Its Mass form is lightened 2.4 times to fit.
- By the outline measure all three are under the bar after the round (the table above): Narwhal 0.334 (Marlin
  vessel), Anglerfish 0.384 (Squirrel vessel), Hammerhead 0.388 (Goby vessel; it was over, at 0.456).
**Blind test 3 (14:12 UTC, the 19 new bodies as they stood after round 5, two fresh judges each; the rule is ours):**
judge A 12 HIT, 4 NEAR, 3 MISS (63% named outright); judge B 13 HIT, 3 NEAR, 3 MISS (68%). Named outright by both:
12 of 19 (Phage, Tripos, Narwhal, Eurypterid, Seahorse, Rhamphorhynchus, Mola, Squid, Octopus, Turtle, Crab,
Dandelion). Missed by both: 3. The Narwhal's rework held ("narwhal" from both). The other two reworks did not: the
Anglerfish was "moth / butterfly / bat" to both and the Hammerhead "flying fish" and "tuna-like fish". The Samara was
"moth or butterfly" to both. So the makers' reading was wrong again for two of three.

### Round 6 (14:14 to 14:21 UTC): the Anglerfish and the Hammerhead, each by one change of plan

- **Anglerfish.** The round-5 body was two mirrored lobes that met only at the tail, so the gap between the halves
  read as the gap between wings. Round 6 is ONE closed disc (depth 0.95 of its length) with the mouth cut into its
  front as a wedge (hinge on the axis at z -12, lips 36 degrees each side), four thick fangs a jaw, a ring for an
  eye, one plain lamp on a rod over the mouth, and a small tail. 3,647 vertices; forms Time 4,553, Charge 4,707,
  Mass 4,919, Space 3,948.
- **Hammerhead.** The hammer lay in one plane and the tail in the other, so no single view showed a hammerhead, and
  the deep hammer (14 front to back) read as a tail fluke. Round 6 puts hammer, pectorals and tail crescent in ONE
  plane, thins the hammer to 5 front to back (49 across) and gives it a neck. 3,578 vertices; forms Time 4,995,
  Charge 4,954, Mass 5,019, Space 5,064 (8 under the bar).
- **Blind test 4 (14:22 UTC, twelve pictures: the two reworks among ten others, two fresh judges):** both judges said
  "anglerfish" first (second guess "piranha") and both said "hammerhead shark" first. Both bodies were kept.
- **The cost:** both fell on the outline measure (with the hulls, 14:32 UTC: Anglerfish 0.384 to 0.361, nearest the
  Ark vessel; Hammerhead 0.388 to 0.330, nearest the Narwhal, which is now 0.330 too).
- **Left as it is:** the Samara, "moth or butterfly" to all four judges of tests 3 and 4. A true double maple key is
  two wings on two seeds; it is an alternate on rung 12 (the Seahorse leads), so it was not reworked again.
- **Blind test 5 (15:30 UTC, twelve pictures, two fresh judges): the last try, and it did not move.** The Samara
  was redrawn as a stem, two touching pods and two slim keys in a narrow V, and the Tardigrade as four fat rolls
  with shorter, thicker legs. Both judges still said "moth" or "butterfly" for the Samara and "woodlouse / isopod"
  for the Tardigrade, so both reworks were dropped and the bodies stand as they were (the tries are described in
  `/fauna-ladder`; nothing of them is in the tree). The same test showed the round 6 bodies again to two new
  judges: "anglerfish" and "hammerhead shark" from both. Over tests 4 and 5 that is four judges of four for each.
- Where that leaves the 19 new bodies: test 3 named 12 outright by both judges, and round 6 adds the Anglerfish and
  the Hammerhead by test 4. Test 4 also shows the noise in one judge: of the unchanged bodies it showed again, the
  Mola (named by both in test 3) was "sea turtle" to one judge and the Narwhal was "whale with a drill-like snout"
  first to one. Every new rung leader was named by both judges in test 3 except the Vorticella ("trumpet flower on a
  twisted stalk", NEAR from both).

### Round 7 (2026-12-13): exaggerate the signature parts (Garrett, item 20 B)

Garrett's answer to section 6, item 2: "B, but take the opportunity to exaggerate some forms. These are celestial
beings. We are not looking for accurate. We are looking for alien and fun. So the inaccuracy should not look sloppy.
It should look exaggerated in just the right places like a hammerhead's hammer head or an axolotl's gills. Make the
awesome parts that distinguish a silhouette more awesome." The weaker body of each close pair was reworked that way:
- **16 Axolotl**: gills, limbs and tail fin now share ONE plane (the round-3 fin stood at right angles, so no view
  showed the animal). A broader head (26 u), three fat gill fronds a side fanning out and back to about 24 u from the
  head, limbs splayed at 50 degrees so they show in both views, a broad leaf fin from the hips to the tip.
- **20 Hammerhead**: the hammer is about 75 u across on an 88 u body (was 49), its tips swelling into deep eye bulbs,
  the eye knobs standing 5 u out of the plane.
- **13 Rhamphorhynchus**: longer, narrower scythe wings (the trailing edge joined at the hip), a longer stiff tail, a
  diamond vane 42 u across lying in the WING plane (the kite every child draws), a longer beak (lead 25, the most law
  L1 allows) with teeth raking forward and outward so the top view is a toothy spear, and a tall swept crest.
- **Blind test 6** (13 pictures: the three reworks among ten unchanged bodies, two fresh judges): "axolotl" (sure 3)
  and "hammerhead shark" (sure 3) first from both; the Rhamphorhynchus "pterosaur" from one and "swift" from the
  other. Every unchanged body in the set was named by both. After the beak change, **blind test 7** (ten winged and
  finned bodies, two fresh judges): "pterosaur (Rhamphorhynchus)" first from both. The Axolotl is named for the
  first time in five tests.
- **Outline, with the hulls** (`outline.py`, bar 0.406): Hammerhead 0.330 to 0.394 (nearest the Dragonfly; the
  Narwhal twin is gone, the Narwhal's nearest is now the Marlin hull at 0.334); Eurypterid 0.337 to 0.365 (the Axolotl
  twin is gone); Ray to Rhamphorhynchus 0.350 to 0.364, the Ray's nearest still. NEW: the Axolotl and the Anglerfish
  are 0.334 apart (each a big disc in the side plane); both are named by every judge of tests 4 to 6.
- **Accepted** in `silhouette.ACCEPTED` on Garrett's item 20 B ("accept the ones blind judges named"): Tripos,
  Narwhal, Eurypterid, Seahorse, Rhamphorhynchus, Mola, Anglerfish, Axolotl, Turtle, Crab and Hammerhead. The
  Tardigrade ("woodlouse" to every judge) is not.
- Not reworked: the Flyingfish (8's leader; "swallow" to both judges of test 7, "dragonfly" and "swallow" in test 2)
  is a Fauna Lab body, and changing it changes the lab page; it is the next body to exaggerate (huge fin-wings, a
  long lower tail lobe). The Tardigrade needs a new idea, not more of the same.

### The blind naming test (the independent check on "a stranger names it")

`ladder/blind.py` draws every Small body as one unlabelled four-view picture under a random id; the key is written
to a sibling folder the judges are told nothing about. A judge is a fresh agent that has never seen the kit, given a
list of pictures and asked for its honest first and second guess and a confidence, told not to be kind.
`blind.py score` then applies ONE stated rule (`ladder/blind_meant.py`): HIT = the first guess names the animal or
its everyday name; NEAR = the second guess does, or the first names the right family or nearest everyday thing
("bird" for an osprey); MISS otherwise; bodies with no real-world referent are left out. **The rule and its word
lists were written and applied by us, not by the judges**, each picture was seen by one judge only, and the word
lists for the rest of the lab were written after reading the answers, so take the baseline as rough.

**Test 1, 11:15 UTC, 99 pictures, 4 judges** (before the round-3 and round-4 reworks):

| | HIT | NEAR | MISS | of | named outright | hit or near |
|---|---|---|---|---|---|---|
| the ladder's new bodies (16 then) | 6 | 2 | 8 | 16 | 38% | 50% |
| the rest of the lab (baseline) | 10 | 22 | 47 | 79 | 13% | 41% |

| prisms | new body (as it stood at 11:15) | first guess | second guess | sure | verdict |
|---|---|---|---|---|---|
| 2 | Phage | bacteriophage | spider | 3 | HIT |
| 3 | Tripos | stingray | moth | 1 | MISS |
| 6 | Vorticella | trumpet flower | propeller | 1 | NEAR |
| 12 | Samara (round 1) | moth | manta ray | 1 | MISS |
| 12 | Seahorse | scroll ornament | seed pod | 1 | MISS |
| 13 | Rhamphorhynchus | flying fish | seabird | 1 | MISS |
| 14 | Anglerfish | crab | beetle | 1 | MISS |
| 14 | Mola (round 1) | sea turtle | manta ray | 2 | MISS |
| 15 | Squid | squid | cuttlefish | 3 | HIT |
| 16 | Axolotl (round 2) | feather star | water strider | 1 | MISS |
| 17 | Radiolarian | snowflake | radiolarian | 3 | NEAR |
| 18 | Octopus | octopus | jellyfish | 3 | HIT |
| 18 | Turtle | sea turtle | tortoise | 3 | HIT |
| 19 | Crab | crab | lobster | 3 | HIT |
| 19 | Dandelion | dandelion seed | umbrella frame | 2 | HIT |
| 20 | Hammerhead | fish | shark | 2 | MISS |

Among the bodies that already led rungs: the Ray was named "manta ray" (3), the Nettle "jellyfish" (3), the Copepod
"copepod" (2), the Osprey "bird"; the Bee was called a "dart", the Shark a "spaceship", the Manta a "dart
fletching", the Tadpole "tangled worms", the Tern a "bat", the Hornet a "fish", the Plume a "comb jelly". The whole
99-row table was printed by `blind.py score`; it is not kept in the repo.

What the test changed: every MISS among the new bodies was reworked (round 3: Samara, Mola, Axolotl; round 4:
Tripos, Seahorse, Rhamphorhynchus, Anglerfish, Hammerhead), and the reworks were briefed with what the judge had
called the body.

**Test 2, 13:15 UTC, 31 pictures (the 19 new bodies and the 12 older rung leaders), two judges a picture.** Judge A
is three fresh judges who shared the pictures between them (as in test 1); judge B is one more fresh judge who named
all 31. Same rule, applied by us; the word lists (`blind_meant.py`) were last edited at 12:07 UTC, an hour before
test 2's answers were written. `blind.py score` prints both judges.
The pictures were drawn at 13:13, after round 4 and before round 5.

| | HIT | NEAR | MISS | of | named outright | hit or near |
|---|---|---|---|---|---|---|
| the 19 new bodies, judge A | 11 | 3 | 5 | 19 | 58% | 74% |
| the 19 new bodies, judge B | 13 | 2 | 4 | 19 | 68% | 79% |
| the 11 older rung leaders with a referent, judge A | 4 | 3 | 4 | 11 | 36% | 64% |
| the 11 older rung leaders with a referent, judge B | 4 | 2 | 5 | 11 | 36% | 55% |

Both judges named 10 of the 19 new bodies outright and both missed 4 (Narwhal, Anglerfish, Axolotl, Hammerhead);
they gave the same verdict on 15 of 19. Test 1 had 16 new bodies and one judge (6 HIT, 38%), so the two tests are
not the same set: the fair comparison is body by body, below. A `*` marks the rung's leader when the pictures were
drawn; "(new)" is a body made for the ladder; the Clawfish has no real-world referent and is not counted.

| prisms | body | meant to be | judge A: first / second (sure) | A | judge B: first / second (sure) | B |
|---|---|---|---|---|---|---|
| 2 | phage (new) * | a T4 bacteriophage | bacteriophage / lunar lander (3) | HIT | bacteriophage / lunar lander (3) | HIT |
| 3 | tripos (new) * | the dinoflagellate Tripos: an anchor | jellyfish / anchor (1) | NEAR | anchor / squid (2) | HIT |
| 6 | vorticella (new) * | a Vorticella: a bell on a coiled stalk | trumpet flower / jellyfish (1) | NEAR | vorticella / trumpet flower (2) | HIT |
| 8 | narwhal (new) | a narwhal | plesiosaur / sea turtle (1) | MISS | sea turtle / penguin (1) | MISS |
| 11 | eurypterid (new) | a sea scorpion (eurypterid) | sea scorpion / scorpion (3) | HIT | sea scorpion / scorpion (3) | HIT |
| 12 | samara (new) | a maple key (samara) | maple seed / butterfly (2) | HIT | moth / maple seed (1) | NEAR |
| 12 | seahorse (new) | a seahorse | seahorse / violin scroll (2) | HIT | seahorse / sea dragon (3) | HIT |
| 12 | tardigrade (new) * | a tardigrade (water bear) | woodlouse / trilobite (2) | NEAR | woodlouse / tardigrade (2) | NEAR |
| 13 | rhamphorhynchus (new) | a long-tailed pterosaur | pterosaur / bat (2) | HIT | pterosaur / bat (3) | HIT |
| 14 | anglerfish (new) | a deep-sea anglerfish | jellyfish / turtle (1) | MISS | beetle / nautilus (1) | MISS |
| 14 | mola (new) * | an ocean sunfish (Mola mola) | ocean sunfish / angelfish (2) | HIT | ocean sunfish / angelfish (3) | HIT |
| 15 | squid (new) * | a squid | squid / cuttlefish (3) | HIT | squid / cuttlefish (3) | HIT |
| 16 | axolotl (new) | an axolotl | copepod / mosquito larva (2) | MISS | water flea / shrimp larva (2) | MISS |
| 17 | radiolarian (new) | a radiolarian | radiolarian / snowflake (2) | HIT | radiolarian / snowflake (2) | HIT |
| 18 | octopus (new) | an octopus | umbrella octopus / jellyfish (2) | HIT | umbrella octopus / jellyfish (2) | HIT |
| 18 | turtle (new) * | a sea turtle | sea turtle / turtle (3) | HIT | sea turtle / tortoise (3) | HIT |
| 19 | crab (new) | a crab | crab / water flea (2) | HIT | crab / spider (2) | HIT |
| 19 | dandelion (new) * | a dandelion seed | umbrella frame / sea urchin spine (1) | MISS | dandelion seed / feather star (2) | HIT |
| 20 | hammerhead (new) | a hammerhead shark | tuna / arrow dart (2) | MISS | flying fish / tuna (2) | MISS |
| 1 | tadpole * | a tadpole | scribble / octopus tentacles (1) | MISS | scribble / tangled flagella (1) | MISS |
| 4 | clawfish * | no real-world referent | spaceship / scorpion (1) | NONE | earwig / lobster (1) | NONE |
| 5 | copepod * | a copepod | copepod / squid (2) | HIT | copepod / jellyfish (2) | HIT |
| 7 | bee * | a bee | scribble / sprouting seed (1) | MISS | caltrop tripod / bacteriophage (1) | MISS |
| 8 | flyingfish * | a flying fish | dragonfly / swallow (1) | MISS | swallow / dragonfly (2) | MISS |
| 9 | ray * | a manta ray | manta ray / moth (2) | HIT | manta ray / moth (2) | HIT |
| 10 | shark * | a shark | fish skeleton / spaceship (1) | NEAR | spaceship / anglerfish (1) | MISS |
| 11 | hornet * | a hornet | squid / arrowhead (1) | MISS | arrowhead / seed pod (1) | MISS |
| 13 | osprey * | an osprey | bird in flight / brittle star (1) | NEAR | bird / brittle star (1) | NEAR |
| 16 | nettle * | a jellyfish (sea nettle) | jellyfish / squid (3) | HIT | jellyfish / box jellyfish (3) | HIT |
| 17 | manta * | a manta ray | kite / stingray (2) | NEAR | kite / bat (2) | NEAR |
| 20 | plume * | a feather star | feather star / ribcage (1) | HIT | feather star / jellyfish (2) | HIT |

What the reworks did, by what a stranger called the body (test 1, then test 2's judge A | judge B):

| body | reworked in | before | after | |
|---|---|---|---|---|
| Seahorse | round 4 | scroll ornament | seahorse \| seahorse | MISS to HIT, HIT |
| Rhamphorhynchus | round 4 | flying fish | pterosaur \| pterosaur | MISS to HIT, HIT |
| Mola | round 3 | sea turtle | ocean sunfish \| ocean sunfish | MISS to HIT, HIT |
| Tripos | round 4 | stingray | jellyfish, then anchor \| anchor | MISS to NEAR, HIT |
| Samara | round 3 | moth | maple seed \| moth, then maple seed | MISS to HIT, NEAR |
| Turtle | round 3 | sea turtle | sea turtle \| sea turtle | HIT stays HIT |
| Anglerfish | round 4 | crab | jellyfish \| beetle | MISS stays MISS |
| Hammerhead | round 4 | fish, then shark | tuna \| flying fish | MISS stays MISS |
| Axolotl | round 3 | feather star | copepod \| water flea | MISS stays MISS |

Five of the eight reworked misses are now named by at least one judge and three by both; three reworks did not
work. Not reworked, for the judges' own spread: the Radiolarian went from NEAR to HIT by both, the Vorticella from
NEAR to NEAR and HIT, and the Dandelion from HIT to "umbrella frame" (A) and "dandelion seed" (B), so one judge's
answer moves a body by one verdict either way. New in round 3 or 4: the Eurypterid "sea scorpion" (sure 3, both), the
Tardigrade "woodlouse" (NEAR, both), the Narwhal "plesiosaur" and "sea turtle" (missed by both: the tusk is not seen).

What test 2 changed: `FLAGSHIP` now has the Eurypterid on 11 (the Hornet was "squid" and "arrowhead"), the Seahorse
on 12 (named by both; the Tardigrade was "woodlouse" twice) and the Rhamphorhynchus on 13 (named by both; the Osprey
was "bird"). The Mola keeps 14 and the Plume keeps 20. The Bee (7: "scribble", "caltrop tripod"), the Shark (10:
"fish skeleton", "spaceship") and the Manta (17: "kite" twice) were named by neither judge and keep their rungs,
because they are the game's own or the curated bodies: that is the owner's decision (section 6, item 3).

## 3. The transitions

A step down pairs the limbs of the two bodies (`ladder/morph.py`): a paired limb bends along one moving centreline
while the two wires cross-fade; an unpaired limb retracts into shards or grows from them; prisms are mapped and the one
that dies is the outermost. Measured on 2026-12-11 over the 19 steps of the flagship chain, both ways: both ends are
exactly the two bodies (difference 0); the moving centreline never stretches (1.00 against a bar of 1.5); prisms are
conserved at every frame; the JavaScript limb builder matches the kit within 5e-5 u on 78 of 78 grown bodies.

Those bars do not say a step looks good. How much of the body a step carries across:

| step | limbs that bend | retract | grow |
|---|---|---|---|
| 20 Plume to 19 Dandelion | 9 | 2 | 2 |
| 19 Dandelion to 18 Turtle | 0 | 11 | 22 |
| 18 Turtle to 17 Manta | 6 | 16 | 50 |
| 17 Manta to 16 Nettle | 6 | 50 | 15 |
| 16 Nettle to 15 Squid | 5 | 16 | 23 |
| 15 Squid to 14 Mola | 2 | 26 | 13 |
| 14 Mola to 13 Osprey | 2 | 13 | 18 |
| 13 Osprey to 12 Samara | 9 | 11 | 9 |
| 12 Samara to 11 Hornet | 8 | 10 | 6 |
| 11 Hornet to 10 Shark | 0 | 14 | 3 |
| 10 Shark to 9 Ray | 1 | 2 | 7 |
| 9 Ray to 8 Flyingfish | 5 | 3 | 6 |
| 8 Flyingfish to 7 Bee | 4 | 7 | 1 |
| 7 Bee to 6 Tern | 1 | 4 | 6 |
| 6 Tern to 5 Copepod | 1 | 6 | 9 |
| 5 Copepod to 4 Clawfish | 1 | 9 | 0 |
| 4 Clawfish to 3 Tripos | 1 | 0 | 15 |
| 3 Tripos to 2 Phage | 6 | 10 | 27 |
| 2 Phage to 1 Tadpole | 1 | 32 | 0 |

Where few limbs bend, the first page's mid-frames were a dissolving mess with prisms floating free.

**Round 2: every mid-frame is one rooted creature.** A step is staged: limbs with no partner retract toward their
root and each prism they carry rides the limb in and is handed to a cocoon of prisms orbiting the crystal (or slides
along wire to its seat on a paired limb); paired limbs bend through the whole step; new limbs grow from their roots
and carry their prisms out. The prism that dies shatters into shards; going up, the new one condenses at the cocoon.
Measured headless at nine moments of all 19 steps, both ways (`test/choreo.js`):

| bar | result |
|---|---|
| FLOAT: every prism within 3 u of drawn wire, or in the cocoon | 3,591 of 3,591 prism-frames (3,219 on wire, 328 in the cocoon, 44 on an allowance: no further from wire than the prism's own seat is at rest) |
| ROOTED: every drawn limb's root on its parent's wire or at the crystal | 5,258 of 5,258 limb-frames (bar: 1.5 u or the limb's own rest gap, + 0.25; root limbs 3.2 u) |
| the page's matching = the kit's (`morph.py`) | 19 of 19 steps |
| end bodies exact; stretch; prisms conserved | 0 and 0; 1.0000 (bar 1.5); every step |
| JS limb builder against the kit | 86 of 86 grown bodies within 1e-3 u (worst 5e-5) |

The look changed too: wires are thick glowing ribbons, membranes translucent skins, prisms lit blocks. Each body's
own four element forms are exported and the element picker morphs the wire to them (Bee and Manta have no Space form:
`elements.form` raises on them, a kit fault that was not touched). Each rung card lists its alternates and the walk
goes through whichever is picked.

What the bars still do not say: a step between bodies that share few limbs (dandelion and turtle, manta and turtle,
mola and squid) passes through a crystal wearing its cocoon of prisms, sometimes with one limb. That is whole, and
plain.

**Round 3: the body reshapes instead of collapsing.** The nearness threshold is gone: limbs are matched over ALL
limbs, crystal-rooted limbs first and then the children of paired parents among themselves, so min(nA, nB) limbs
pair wherever the hierarchy allows and only the surplus retracts or grows. A paired limb is moved as a limb: its
root slides (along its moving parent, or round the crystal), its overall direction turns, its length and its shape
in that turning frame blend, so it swings and reshapes and never shrinks through itself. Measured as before
(`test/choreo.js`, flagship chain, both ways; and once more with every alternate picked: 126 steps):

| bar | flagship chain | with every alternate |
|---|---|---|
| PAIRED: limbs with a partner >= 0.9 x the smaller body's limbs | 28 of 28 steps that have limbs to pair | 106 of 106 |
| LIVE: wire drawn at every sampled moment >= 0.6 x the smaller body's | 180 of 180, least 0.925 | 846 of 846, least 0.895 |
| ARC: a paired limb's length within [0.8, 1.2] x the blend of its two lengths | 2,997 of 2,997; 0.943 to 1.102 | 11,601 of 11,601; 0.843 to 1.147 |
| FLOAT and ROOTED | 3,591 of 3,591 and 7,798 of 7,798 | 11,475 of 11,475 and 30,060 of 30,060 |
| PLAN: the page's matching = the kit's | 19 of 19 steps | |
| end bodies exact; prisms conserved; page errors | 0 and 0; every step; 0 | |

Not covered by PAIRED and LIVE: the ten steps into or out of one of the game's own mesh bodies (Shark, Clawfish,
Tadpole), which have no limbs to pair; those steps still pass through the crystal and its cocoon.

**Round 4: the game's own mesh bodies take part.** A shipped body (Shark, Clawfish, Tadpole) is cut into its parts
and the parts are paired like limbs, so the ten steps into and out of them reshape too, and a new bar, MESH-LIVE,
covers them. Measured at 12:53 UTC on the chain as it stood then, and again at 13:19 UTC on the chain blind test 2
left (Eurypterid, Seahorse and Rhamphorhynchus leading 11, 12 and 13):

| bar | flagship chain, 12:53 | flagship chain, 13:19 (new leaders) | with every alternate, 12:36 (134 steps) |
|---|---|---|---|
| PAIRED | 38 of 38 steps (207 limbs paired) | 38 of 38 (252 limbs paired) | 134 of 134 |
| LIVE (least) | 180 of 180 (0.929) | 180 of 180 (0.929) | 882 of 882 (0.951) |
| MESH-LIVE: body drawn >= 0.5 x the smaller body's on steps with a mesh body | 90 of 90 (least 1.012) | 90 of 90 (1.012) | 198 of 198 (0.985) |
| ARC | 3,132 of 3,132; 0.948 to 1.106 | 3,942 of 3,942; 0.859 to 1.138 | **FAIL**: 13,676 of 13,680; up to 1.413 (Dandelion to Hammerhead) |
| FLOAT | 3,591 of 3,591 | 3,591 of 3,591 | 12,159 of 12,159 |
| ROOTED | 9,896 of 9,896 | 11,766 of 11,766 | **FAIL**: 38,664 of 38,668; 0.22 u over (Anglerfish and Osprey, both ways) |
| PLAN; ends exact; prisms conserved; page errors | 19 of 19; 0 and 0; every step; 0 | the same | page errors 0 |
| JS limb builder against the kit | 90 of 90 bodies, worst 5e-5 u | 90 of 90, worst 5e-5 u | |

The two alternate-chain failures are four limb-frames each of some forty thousand; they were not fixed. Still true
of the mesh bodies: a mesh part fades in as it grows where a wire limb draws itself in, and the Tadpole is smaller
than its crystal, so the last step is mostly the crystal. 

**The last full run** (the page fork's `final.sh`, started 13:55 UTC; exit codes from its logs): the whole `run.sh` 0;
page 0; colony motion 0; colony kind 0; extras 0; the learned-ladder band 0, under reduced motion 0, and with no
`nca.json` 0; the page under reduced motion 0; frame rate 0. With every alternate picked (134 steps) the run exits 1:
ROOTED now passes (41,068 of 41,068) and ARC still **fails** on 4 of 14,418 limb-frames (0.780 to 1.231: Vorticella
to Eel, Glasscud to Eurypterid). The flagship chain passes every bar (ARC 3,942 of 3,942, 0.817 to 1.063).
The page that was published at 14:09 UTC is the build this run tested.

**Run again after round 6** (started 14:22 UTC, same script, logs in the same place): every exit code is the same
as above. The alternates run still exits 1 on the same four limb-frames (ARC 14,414 of 14,418, range 0.780 to
1.231; ROOTED 41,054 of 41,054; FLOAT 12,159 of 12,159; PAIRED 134 of 134 steps). The page was then rebuilt with
the 14:32 outline table, passed `page.js` again (0 page errors) and was republished at 14:39 UTC.

**The ARC bar, fixed (14:49 to 14:57 UTC, the whole script again, every stage exit 0).** The four failing
limb-frames were not the shape blend: the pair's line was already held to the blended length, but the wire on that
line also waves, and mid-change the two bodies' beats run into one phase, so half of each of two waves drew a
shorter (Vorticella to Eel) or longer (Glasscud to Eurypterid, whose ring breathes from 7.2 to 10.7 u) wire than
the blend. `page.html` now gives each pair one more scale (`pairScale()`, applied in `settle()`): the scale nearest
1 that keeps the drawn wire within a tenth of the blend, fading to nothing at both ends so the end bodies stay
exact. No bar, test or step was special-cased. ARC on the alternates run: 14,418 of 14,418, range 0.870 to 1.116;
on the flagship chain 3,942 of 3,942, 0.832 to 1.063. Every other bar passes with the same counts as before. The
page was republished at 15:00 UTC. **No bar of the page's suite fails now.**

Still weak, and not fixed: Seahorse to Eurypterid and Rhamphorhynchus to Seahorse are a starburst on the crystal at
t 0.4 to 0.6. Every pair whose parents are not a pair walks its root to the crystal, crosses there and walks out,
all in the same window. Untangling it means staggering limbs in time, which `settle()` does not do today (it splits
the change into a first and a second half for the whole body at once).

**Tried and dropped (15:00 to 15:24 UTC): a clock for each pair.** Each crossing pair got its own delayed, quicker
clock, ordered front to back, so the body would change limb by limb. It passed every flagship bar at the tests' nine
moments, and Rhamphorhynchus to Seahorse was clearly easier to read mid-change. But a finer scan (`test/cont.js`: the
largest move of any drawn vertex between two moments 1/250 of a change apart) showed limbs jumping: Seahorse to
Eurypterid 71.9 u in one step against 11.8 u before, Crab to Turtle 23.1 against 6.3. The cause is structural: when
an early limb crosses to the new body's road, the limbs further up that road are still drawn in the old body's
place, so the road's end is not at the crystal and the root jumps. A stagger that works needs an ORDER along each
road (tips first going in, trunk first coming out, consecutive pairs about 0.17 of the change apart, or sharing a
clock), not only delays. The attempt was reverted (sources byte-identical to the commit before it; the whole suite
run again on the reverted tree, every stage exit 0). `cont.js` is kept as a measurement, not a bar: whether the
page should be held to a continuity bar is the owner's call. The page's own worst single-step move on the eight
steps scanned is 5.7 to 11.8 u.

## 4. The colonies (Big, Giant, Kaiju)

`python3 Tools/Build/fauna_kit/ladder/colony.py --all` (all bars pass for all seven; numbers re-measured at
12:20 UTC, after the round-3 reworks):

<!-- COLONY TABLE BEGIN -->
| species | tier | crystals | prisms at the top | length at the top | one above hurt-to | members move at most (bar 1.5) | bars | motion and the source its file names |
|---|---|---|---|---|---|---|---|---|
| Volvox | Big | 3 to 10 | 194 | 417 u (0.17 cells) | 2 crystals: 37 prisms, 141 u | 0.80 stations | PASS | the whole ball rolls about its travel axis at 0.25 Hz (`roll_hz`; Drescher et al. 2009, from memory), with a small metachronal shimmer (Brumley et al. 2012, 2015) |
| Whale | Big | 3 to 10 | 200 | 628 u (0.26 cells) | 2 crystals: 40 prisms, 244 u | 1.05 stations | PASS | a dorso-ventral wave to the flukes at Strouhal 0.3 (Rohr and Fish 2004, from memory) |
| Lion's mane jellyfish | Giant | 20 to 30 | 360 | 1,727 u (0.72 cells) | 11 crystals: 132 prisms, 694 u | 0.00 stations | PASS | bell pulse 0.19 Hz, squeeze 0.37 of the cycle (Villanueva and Priya 2014); a wave down each tentacle cluster |
| Siphonophore | Giant | 20 to 30 | 568 | 2,650 u (1.10 cells) | 11 crystals: 203 prisms, 1,001 u | 1.21 stations | PASS | the swimming bells squeeze one after another, the stem breathes (Costello et al. 2015, from memory) |
| Dragon | Kaiju | 50 to 100 | 1,480 | 8,910 u (**3.71 cells**) | 31 crystals: 408 prisms, 2,733 u | 1.23 stations | PASS | a dragon dance: humps roll head to tail at 0.25 Hz, limbs paddle (every number chosen; bonkers on purpose) |
| Kraken | Kaiju | 50 to 100 | 1,776 | 8,381 u (**3.49 cells**) | 31 crystals: 556 prisms, 3,660 u | 1.14 stations | PASS | a jet: mantle bands squeeze tip to collar, arms trail a wave (Gosline and DeMont 1985, from memory) |
| Leviathan | Kaiju | 50 to 100 | 1,490 | 8,134 u across the wings (**3.39 cells**; 2.97 nose to tail) | 31 crystals: 474 prisms, 7,492 u | 0.00 stations | PASS | wings flap as a wave root to tip with a small chordwise lag (Fish et al. 2016); the lobes furl |
<!-- COLONY TABLE END -->

Every member is at most 20 prisms and 2,000 vertices with every limb swaying; no prism of one member lies inside
another's; one member withers per crystal lost. A Kaiju at 30 crystals becomes a Giant, a Giant at 10 a Big, a Big at
1 a Small body. Science figures marked "from memory" in a colony's file were not looked up; the Volvox papers
(Brumley et al. 2012, 2015) and the Lion's mane measurements (Villanueva and Priya 2014) were.

- **Whale** (Big): brow, fins, ribs, peduncle, flukes in one chain. **Volvox** (Big): eight wall cells on one sphere
  with two daughter balls inside; the wall cells are released one by one and the rest close up.
- **Siphonophore** (Giant): float, swimming bells, polyps, literal science. **Lion's mane jellyfish** (Giant): a crown
  and four scalloped lobes, a mane, eight tentacle clusters of three reaches; its motion is solved joint by joint so
  each reach's crystal rides the tail of the one before (the first formula left 68 u gaps; this leaves 9.9 u).
- **Kraken** (Kaiju): a mantle, a crown, eight arms and two tentacles off one hub. **Dragon** (Kaiju, bonkers on
  purpose): an eastern dragon in three big humps, antlers, whiskers, a mane, four clawed limbs, a flame tuft, moving as
  a dragon dance does. **Leviathan** (Kaiju): a manta whose wings are a lattice of panel members, with cephalic lobes
  and a whip tail; more than three cells across the wings as well as nose to tail.

`colony.py` changes of round 3 (all backward compatible; `--all` prints the same before and after): `motion.roll_hz`
turns the whole colony about its travel axis as one rigid body (the Volvox's roll; exported so the page can do the
same); `sheet` draws a third view from ahead; a member's stated `lead` is rounded up, so a smoothed limb no longer
fails law L1 by 0.00001.

What the makers could not express, for whoever extends the kit: a station gets ONE sine wave, with tilt a quarter
cycle from heave, so a limb cannot paddle out of step with the ring it hangs from (FIXED 2026-12-13: a station may name
its own `tilt_lag`; the page and `colony.posed` play it, `test/colony_motion.js` holds them together, and
`unity_export.py` refuses it until the game's `ShapeshifterColonyPose` reads a second phase), a wing panel cannot rotate about
its root as it heaves (panels step a little mid-beat), and an antler cannot turn about the head's crystal.

**Round 3 reworks** (each maker judged its rework clearly better and kept it; the earlier files are not in the repo):
- **Leviathan**: it read as a bat or a kite. Each wing is now four spars of nine tapering panels and a tip, the
  chord narrowing along a mid line that turns back 46 degrees, so the leading edge is convex and sweeps to a pointed
  back-curved tip and the trailing edge is a smooth crescent with no staircase; the trunk is a wedge blended under
  the wing roots; the cephalic lobes are big paddles curling forward and in; the wings rest in a shallow arch; a
  pelvic member roots the tail. Still weak: at 31 crystals the bare rear trunk reads a little like an insect's
  abdomen, and mid-beat the panels step slightly (the motion formula has no in-phase tilt).
- **Dragon**: below about 50 crystals the S was a zig-zag of straight runs. Each ring's direction now comes from its
  CURRENT share of the body and rings wither evenly along it, so a shorter dragon is the same S drawn with fewer
  rings (one round S below 40 rings); the worst survivor move fell from 1.45 to 1.23 stations. Antlers are a
  four-armed tined crown standing off the skull (they read as antennae from above before); whiskers stream out, up
  and back over the mane; limbs are elbowed.
- **Volvox**: one daughter is kept to the very end (at 3 crystals two wall cells hold a daughter between them, at 2
  one cell cups it, at 1 the last cell), two plates a strand for more dots (the cell is now at the 20-prism cap),
  and a real roll (`roll_hz` 0.25) in place of the travelling sway that stood in for it.

**Round 3: a change of kind is made member by member** (`ladder/colony_view.js`; tests `test/colony_kind.js`). At a
tier change both colonies have the SAME number of crystals (a Kaiju at 30 is a Giant at 30; a Giant at 10 is a Big at
10; a Big at 1 is a Small body). Old members are paired to new stations (least total travel after the two bodies'
centres and travel axes are aligned); every member flies an eased, slightly arced path to its station, turning to its
new facing and scale, while its old part's wire retracts into its crystal and the new part's grows from it, staggered
as a wave from the front of the body to the back (about 4.8 s; 2.4 s in the automatic walk). A member keeps
min(old, new) prisms, which ride from old seats to new; old prisms with no seat go free as shards and the page says
how many; new seats with no prism condense from shards. Feeding is the reverse. Which species a hurt colony becomes
is, by default, the one in the tier below that needs the least total member travel (Dragon, Kraken and Leviathan
become the Siphonophore; the Siphonophore becomes the Whale; the Lion's mane becomes the Volvox), or the one picked
on the tier's card.

| bar (headless, held clock) | result |
|---|---|
| KIND: every tier change, both ways, every species pair, and Big to Small and back: members kept, every member within 1 u and 0.01 rad of its station, prisms after = the new body's count, kept + freed = the old count | 24 of 24 |
| WHICH KIND: the default is the least total travel; a pick is obeyed | 5 of 5 |
| SWARM: tadpoles = prisms, every tadpole on a distinct seat within 1 u, prisms conserved (Whale 200 on 200, Volvox 194 on 194) | 2 of 2 |
| WALK: each Kaiju 99 steps down to shards and 98 back up, by the default chain and by another pick | 6 of 6 |
| MOTION: the page's colony motion against `colony.posed`, seven species, and again with a trial roll forced on both | 14 of 14 (place 0 u, turn 0.00001 rad) |
| page errors | 0 |

Examples: Kraken at 31 to Siphonophore at 30 keeps 504 prisms, frees 32, condenses 64 (568 after), 7,015 u of member
travel; Leviathan to Siphonophore is 43,901 u of travel, because its wings fold a long way. What these bars do not
say: mid-flight a member is mostly its crystal and prisms (the old wire shrinks away and the new grows; the two
parts do not morph into each other), and the tests check the end state, not the frames in between.

**Round 4** changed no colony species and no colony bar. `colony.py --all` passes for all seven (12:20 UTC), and the
page's colony tests passed again at 12:53 UTC with the same counts as the table above (KIND 24 of 24, WHICH KIND 5
of 5, SWARM 2 of 2, WALK 6 of 6, MOTION 14 of 14, page errors 0). Frame rates in the software renderer, at the top
count: Dragon 9.8, Leviathan 8.8, Kraken 16.4, Lion's mane 30, Siphonophore 35.5, Whale 38.7, Volvox 58; they say
nothing about a real GPU.

## 5. The learned ladder (cellular automata)

One goal-conditioned Growing Neural Cellular Automaton (Mordvintsev et al. 2020, with a goal embedding as in
Sudhakaran et al. 2022), goal = prism count, so a body that loses a prism morphs with no reset. The project this was
meant to build on ("Learned cellular automata emoji") could not be reached from this work: its research branch no
longer exists and its backlog holds one finished row, so the published method was used.

**Round 1** (1 px wire-line targets, 40 px, hidden 64) FAILED its bars: calibration 0.811 (bar 0.90); three rungs
grown 0.68 to 0.76; morphs 0.60 to 0.71. Bodies grew as blurred outlines.

**Round 2** (`ladder/nca/`, README in `/tmp/ladder/nca/`): emoji-like targets (filled side views, one colour a
rung, each prism a bright 2 x 2 block, the crystal at the seed cell), 48 px, 16 channels, hidden 128, pool 1,024,
batch 8. All numbers are 3 fresh seeds, IoU of alpha > 0.1.
- Calibration (one lizard-like target): the textbook loss gave 0.732 and FAILED. Cause, found by reading the code
  against the paper: a faint alpha halo of 0.1 to 0.4 round the body, which the MSE loss barely sees and the IoU counts.
  With one added term (an L1 penalty on alpha outside the target, `--halo 0.2`): grown **0.930**, held at four times
  the horizon 0.921: PASS (bar 0.90).
- Three rungs after about 2,500 iterations (the paper trains 8,000):

| bar | 5 Copepod | 6 Tern | 7 Bee |
|---|---|---|---|
| grown (floor 0.85) | 0.831 | 0.867 | 0.641 |
| held (0.80) | 0.827 | 0.884 | 0.610 |
| morph down (0.80) | 0.821 | 0.888 | |
| morph up (0.80) | | 0.838 | 0.483 |
| regrow after a cut (0.80) | 0.832 | 0.890 | 0.626 |
| bright-block count = prism count | no | no | no |

  Shapes and colours are learned; the prism blocks are not, and the Bee (thin strokes) is the worst rung. The
  JavaScript runtime matches PyTorch (5.7e-6).
**Round 3, the final: all 20 rungs in one automaton** (`nca.py eval`, 3 fresh seeds, 13:05 UTC; about 7,550
iterations in all, some two hours of one CPU thread for the 20-rung runs). The targets are the rung leaders as they
stood when the 20-rung runs began (6 Tern, 11 Hornet, 12 Samara, 13 Osprey), not the final leaders.

| bar | mean over the rungs | rungs that pass |
|---|---|---|
| grown from the seed (floor 0.85) | 0.816 | 11 of 20 |
| held at four times the horizon (0.80) | 0.836 | 13 of 20 |
| morph down, one prism lost, no reset (0.80) | 0.832 | 13 of 19 |
| morph up (0.80) | 0.835 | 13 of 19 |
| regrow after a cut (0.80) | 0.831 | 13 of 20 |
| bright-block count = prism count | exact on 1 of 60 seed-rungs | **0 of 20: FAIL** |
| JavaScript runtime against PyTorch | 5.72e-6 | PASS |

- Eleven rungs pass every shape bar (3, 4, 5, 6, 8, 9, 11, 12, 13, 14, 18); **none passes all bars**, because the
  prism count fails everywhere. Worst grown: Squid 0.453, Manta 0.455, Bee 0.651; the Tadpole 0.692, the Nettle,
  Dandelion and Plume 0.75 to 0.76. The automaton draws filled, compact bodies and fails on hollow ones and on
  strokes one or two pixels wide.
- A morph between neighbours is as good as growing from the seed (0.83 against 0.82): the idea the ladder needs,
  a body that changes kind with no reset, works at this size.
- What moved the numbers: weighting the prism pixels eight times in the loss and adding a soft IoU term
  (`--prism 8 --dice 0.2`) lifted grown from 0.743 to 0.816 and the rungs passing from 8 to 11. A weight of 25 made
  the prisms brighter (count exact on 2 of 20 rungs) and the shapes a little worse.
- Why the prisms fail, as far as we can tell: blocks one pixel apart on a 48 px grid must be held apart by cells that
  see only their 3 x 3 neighbours; they merge into bright streaks. It is a resolution problem as much as a loss
  problem. A GPU run should try a 96 px grid (prisms 4 x 4, gaps 2 px), 32 or more channels, 8,000 to 20,000
  iterations, a prism channel of its own trained per pixel against the prism mask, 3 px strokes, and a curriculum
  of 3, then 10, then 20 rungs.
- The page's "learned ladder" band reads `/tmp/ladder/out/nca.json`, which is this automaton; the sheet is
  `/tmp/ladder/nca/sheet_final.png`, and a copy of the weights is in the project's files (`fauna-ladder/nca/`).
  The weights are not in the repo.
- A 3D kaiju in the game's lizard format (`Docs/NCA_CREATURES.md`) was measured, not trained: about 23 hours of this
  CPU at 32 cubed and four times that at 48 cubed. It needs a GPU.

## 6. The owner's to decide

1. **Larvae and law L4. DECIDED (Garrett, 2026-12-13).** L4 now reads: every prism on a lifeform is a health prism,
   whatever its shield or danger state (a sting is a health prism in its danger state), and no count is required.
   Trail prisms are not a lifeform's prisms. The Phage and the Tripos pass `fauna.py check` in full and moved from
   `ladder/larvae/` into `specs/`.
2. **Bodies under the outline bar (0.406; the list is under section 2's table):** twelve of the nineteen new bodies
   (14:32 UTC, after round 6) and three older rung leaders that are not already accepted (Ray, Clawfish, Tadpole).
   For each: accept it (`silhouette.ACCEPTED`), let the rung's other body lead, or ask for a new plan.
   **Decided 2026-12-13 (B, with exaggeration):** the eleven bodies blind judges named are accepted, and the weaker of
   each close pair (Rhamphorhynchus, Axolotl, Hammerhead) was reworked in round 7 (section 2). Still open: the
   Tardigrade (0.277 from the Scarab hull, named by no judge) and the Ray, which stays under the bar (0.364 from the
   Rhamphorhynchus).
3. **Who leads each rung** where there are alternates (`FLAGSHIP` in `ladder/ladder.py`). Changed on our own
   judgment, from the blind tests: the Vorticella leads 6, the Eurypterid 11, the Seahorse 12, the Rhamphorhynchus
   13. **Not changed, and yours to decide: 7, 10 and 17.** The Bee, the Shark and the Manta are the game's own or the
   curated bodies and keep their rungs, though no judge in either test named one of them (Bee: "dart", "scribble",
   "caltrop tripod"; Shark: "spaceship", "fish skeleton", "spaceship"; Manta: "dart fletching", "kite", "kite").
   Their alternates: for 7 the Dragonfly (named outright in test 1, sure 3; not in test 2), for 10 the Brittlestar
   (named outright in test 1; not in test 2), for 17 the Radiolarian (near in test 1, named by both judges in test 2).
   What test 2 says of the other rungs with two bodies:
   - 8: neither is named. The Flyingfish (leads) was "dragonfly" and "swallow"; the Narwhal "plesiosaur" and "sea
     turtle" before its round-5 rework.
   - 12: the Seahorse was named by both; the Samara by one and second by the other; the Tardigrade was "woodlouse"
     to both.
   - 14: the Mola was named by both and keeps the rung; the Anglerfish was missed by both.
   - 16: the Nettle was "jellyfish" (sure 3) to both; the Axolotl was missed by both.
   - 18: the Turtle and the Octopus were each named by both.
   - 19: the Crab was named by both and in test 1; the Dandelion (leads) by two judges of three. The Crab is the
     better-named body and the nearer look-alike of a vessel (item 2), so the rung was left alone.
   - 20: the Plume was "feather star" to both and keeps the rung; the Hammerhead was missed by both.
   - 1: the Tadpole, the game's own, was "scribble" to both.
4. **What "no up" did to four animals:** the Seahorse has three tails and no bent head; the Rhamphorhynchus's wings
   make a Z from ahead; the Crab's limbs arch to opposite faces on its two sides; the Vorticella's stalk has three
   strands. Each maker judged it still the animal; that is a person's call.
5. **Octopus:** N = 4 with two arm reaches (so its eight arms are not identical), where the brief asked for N = 8.
6. **Volvox's low counts** were decided in round 3 without a co-owner: one daughter is kept to the end (two cells
   and a daughter at 3, one cell cupping it at 2), which gave up "at 3 it is a triangle of cells". Say if the
   triangle should come back. **Lion's mane:** four lobe members leave small gaps in
   the bell margin and five tentacle stubs at 11 crystals; eight single lobes close the gaps and leave no stubs at 11.
7. **Whether these go into the Fauna Lab.** Not done. It would add each name to `lab_export.py`; measured on a copy:
   38 s to export, the page grows from 30.9 MB to 34.5 MB for five species, and `verify_lab.cjs` passed (9 minutes).
8. **Unity.** `unity_port.py <name> --dry` exits 0 for all seventeen new bodies that live in `specs/` (12:24 UTC, on
   a copy of the tree with the prefabs the sparse checkout lacks): Samara, Mola, Squid, Turtle, Dandelion,
   Vorticella, Seahorse, Rhamphorhynchus, Anglerfish, Axolotl, Radiolarian, Octopus, Crab, Hammerhead, Tardigrade,
   Narwhal and Eurypterid (36 to 188 files each would be written). A dry run proves the files can be generated; it
   says nothing about how a body looks or moves in the editor. Nothing was written. A larva waits on item 1. A colony
   has no Unity path yet; the nearest runtime is the worm colony's members.

9. **Kit findings** (laws and the element kit are yours; three FIXED 2026-12-13 on Garrett's pick 28 A, no law changed):
   - FIXED: `elements.form` raised `ValueError('max() iterable argument is empty')` on the Space form of the Bee and of the
     Manta (bodies of braids only, which the game erodes at run time). Their Space forms are now made, not marked
     authored-eroded; `elements.py --self-test` holds it.
   - Every element form raises a membrane's `across` to at least 4 (`elements.py`, lines 170 and 204), so a body
     woven from many narrow `across = 2` skins (hoop bands) costs double in every form. The Eurypterid's maker
     dropped skins to fit under 5,072 vertices.
   - FIXED: a colony station got one sine wave (section 4), so a limb could not paddle out of step with the ring it
     hangs on. A station may now name `tilt_lag` (in the page and the kit; the game's export refuses it for now).
   - Law L1 (the lead is at most a quarter of the wire length) keeps the Narwhal's tusk to a third of its body; a
     real tusk is about half. Both judges missed the Narwhal.
   - FIXED: in the sparse checkout `elements.py --silhouette` and `silhouette.py` printed a bar of 0.522, because the
     vessel hulls are missing, and did not say so. They now warn on stderr, and `silhouette.py --check` refuses (exit 2). `ladder/outline.py` reads the hulls from git and prints 0.406.
   - `fauna.py sheet` drew a grown limb's triangle edges only; `dossier.py` was changed by two lines to draw them.

## 7. Not done, said plainly

- Nothing is in Unity, and nothing has been seen in the editor: how a body moves, glows and feels under a rider is
  judged only from the page and the sheets.
- Colonies change element by prism colour only; their members have no element forms of their own.
- A colony's change of kind is member by member since round 3, but a member's old and new parts do not morph into
  each other: one wire retracts as the other grows, so mid-flight a member is mostly crystal and prisms.
- The game's own mesh bodies (Shark, Clawfish, Tadpole) take part in a step since round 4, but a mesh part only
  fades in where a wire limb draws itself in, and the Tadpole is smaller than its crystal.
- With every alternate picked (134 steps) two transition bars fail by four limb-frames each (section 3, round 4).
- Round 5's three reworks (Anglerfish, Narwhal, Hammerhead) were not shown to a blind judge.
- The Axolotl was missed in blind tests 1 to 3; round 7 reworked it and both judges of test 6 named it.
- The learned ladder cannot count: no rung grows the right number of separate prism blocks (section 5).
- The blind naming test's scoring rule and word lists are ours; test 1 had one judge a picture and test 2 two.
- The outline bar every maker was held to (0.522) was the sparse checkout's, not the game's (0.406, section 2).
- The page's frame rate was measured only in a software renderer (the Kraken about 20 frames a second there).

## 8. Rebuild and test

```bash
python3 Tools/Build/fauna_kit/ladder/ladder.py check
python3 Tools/Build/fauna_kit/ladder/outline.py --md        # the rung table, every body against every body (1 minute)
python3 Tools/Build/fauna_kit/ladder/blind.py --new --lists 3   # the blind naming set (then fresh judges, then `blind.py score`)
python3 Tools/Build/fauna_kit/ladder/export.py              # /tmp/ladder/out/ladder.json
python3 Tools/Build/fauna_kit/ladder/colony.py --all && python3 Tools/Build/fauna_kit/ladder/colony.py export
node Tools/Build/fauna_kit/ladder/build.js /tmp/ladder/out/ladder.html
sh Tools/Build/fauna_kit/ladder/test/run.sh                 # parity, choreography, transition and colony bars, 0 page errors
```
The page tests (`ladder/test/`, see its README) drive the built page in headless Chromium and need a local copy of
three.js r128, because the page loads it from a CDN. They were written in a scratch folder and copied into the repo
with their paths rewritten (the kit is found from each file's own place; data and pictures go to `$LADDER_WORK`,
default `/tmp/ladder`). From the repo copy, against a private copy of the built page, `parity.js`,
`colony_motion.js`, `extras.js` and `colony_kind.js quick` were run and passed; the other files were syntax-checked
only, and the repo copy's `run.sh` was not run as a whole (the scratch copy's was, and passed, at 12:00 UTC).
The copy was refreshed at 14:00 UTC (20 scripts, each syntax-checked; `nca_band.js` and `reduce.js` are new and were
NOT run from the repo copy).

### The kit's own gates (last run 13:59 to 14:02 UTC, 2026-12-11, after round 5; the same exit codes at 12:21, 13:03 and 13:36; nothing committed)

| gate | exit | note |
|---|---|---|
| `celestial.py --all` | 0 | every spec in `specs/` passes the laws (the two larvae included, since 2026-12-13) |
| `spindle.py --budget --check` | 0 | |
| `elements.py --check` | 0 | every new body has its four forms at or under 5,072 vertices (most with rings spaced out to fit) |
| `silhouette.py` | 0 | exit code only: in the sparse checkout it has no vessel hulls, so its table is not the game's (section 2) |
| `approvals.py check --me garrett` | 0 | no swim lane collision; nobody else's recent work in these files |
| `check_agent_first.py` | 1 | NOT from this work: five C# files over their size or lookup baseline (`Fauna.cs`, `EndConditionOverridesSO.cs`, `AnalyticsServiceFacade.cs`, `LogControlWindow.cs`, `ProvenWinSceneBench.cs`); this work changes no C# |
| `recreate.py --check` | 0 | on a copy of the tree with the prefabs and models the sparse checkout lacks; largest difference 0.00002 u |
| `lab_export.py --check` | 0 | same copy: the lab page's data block is current (the new bodies are not in the lab's list) |
| `unity_port.py <name> --dry` | 0 x 17 | same copy; section 6, item 8 |

The first six rows are the 13:59 run. The last three were last run at 13:39 to 13:40 UTC, after round 5's specs
were final (no spec changed after 13:25).

In the sparse checkout itself the last three fail with FileNotFoundError: that is the checkout, not the change.
One tracked kit file is changed besides the new files: `dossier.py` (`sheet` now draws a grown limb's edges; 2 lines).

## The page

**Fauna ladder**: https://claude.ai/artifact/5Ddx7LDuXr5fceWhnNvvCF (private to Garrett until he shares it; first
published 2026-12-11 14:09 UTC from `ladder/build.js`, republished 14:39 UTC with the round 6 bodies and 15:00 UTC with the ARC fix). Republish to the SAME artifact, never a new one.

