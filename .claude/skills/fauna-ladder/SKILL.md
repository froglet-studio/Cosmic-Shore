---
name: fauna-ladder
description: Work on the FAUNA LADDER - one body for every prism count from 1 to 20 (a rung), colonies of one-crystal members above that (Big, Giant, Kaiju longer than three cells), and the transitions a fauna makes as it loses prisms and becomes the smaller fauna that matches its count. Use to add or improve a rung body, a colony species or member part, a transition, a learned-ladder (cellular automata) rung, or to rebuild and check the ladder page. Use on "/fauna-ladder", "the size ladder", "a fauna for N prisms", "morph down", "a new kaiju / giant / big fauna", "tadpoles into a whale". For the body of one creature load /fauna-maker first; for a limb's wire /spindle; for anything that changes a law /fauna-creation.
---

# The fauna ladder: a body for every prism count, and the sizes above it

Code: `Tools/Build/fauna_kit/ladder/`. This is the lab; the game reads what it makes (next paragraph).
Record: `Docs/Studios/FAUNA_LADDER.md` (the rung table, the bars, what is the owner's to decide).

**The ladder is in the game as the SHAPESHIFTERS** (`/shapeshifter`): every rung body and colony part is a form a
shapeshifter takes, and the kaiju colonies circle the Shapeshifters cell. After ANY new or reshaped rung body, colony
or member part, run `/shapeshifter-sync` (`python3 Tools/Build/fauna_kit/shapeshifter/sync.py run`), or the game's
library is stale and its `--check` fails.

## 0. From an idea to a creature of the shapeshifters' standard

Every creature Garrett called the best went through all of these. Skipping one is how a rushed body happens.

| step | do | done when |
|---|---|---|
| 1 pick the size | 1 to 20 prisms: one body (section 3). Over 20: a colony of one-crystal members (section 6). A crowd that moves as one: the murmuration flocks (`Docs/MURMURATION_FAUNA.md`) | |
| 2 pick the animal | something none of the kit's bodies does: list what it is, how it MOVES, and its one signature. Check the name is free | the signature fits in one sentence |
| 3 body | `/fauna-maker` steps 1 to 5, or `references/brief_colony.md`. Whole icon in one plane, signature exaggerated, surfaces not sticks | the check passes and you have looked at four or more rounds |
| 4 does it read | the blind naming test, two fresh judges (section 7) | both name it, or you say plainly that they did not |
| 5 is it a star | the look pass, `references/brief_look.md`; a redesign must win a blind A/B (`ab.py`) | every judge picks the new one |
| 6 elements | one body: four forms (`/fauna-maker` 6.5). Colony: `RECIPE` and `EXPRESSES` (`recipes.py check`) | the four differ in outline; the roster stays balanced |
| 7 motion | `/fauna-motion`: its family, a rendered clip looked at, how it turns | the clip shows the animal's own movement |
| 8 game | one body: `unity_port.py` (`/fauna-maker`, Into Unity). Every body: `/shapeshifter-sync`, which also gives a colony its mimic field | `sync.py --check` passes |
| 9 hand back | pictures and a clip, both judges' words, what only Unity can show, and how much better it could get for how much more time | |

**Worked example, made by following only these skills (2026-12-21): `specs/spanish_dancer.py`**, a sea slug that swims
by a wave down its skirt. Round 1 was a wide skirt with a gap down the middle and read as a butterfly or a ray. It
became a slug when the skirt was made a long oval joined to the body, the horns thick and ringed, and the gills a flower
beyond the hem: proportions, not detail. The outline check named a hull it resembled (0.33); exaggerating the
three signature parts, not tuning numbers, took it to 0.41. Two blind judges both said "sea slug (nudibranch)" first
and gave the skirt, the horns and the gills as their reasons.

## 1. The rules (Garrett, 2026-12-11; do not re-derive, do not soften)

> "as prisms are killed fauna could transform into other fauna that match the prism counts. larger fauna could
> transform into smaller fauna as they die until they become a tadpole. groups of tadpoles could swarm as a whale and
> then transform into a whale. a whale could have many crystals. small fauna should have 1 crystal. we need 1 crystal
> fauna that go from 1 to 20 prisms. that 1 to 20 ratio is held as we get to Big fauna which range from 3 to 10
> crystals. as fauna loose prisms they loose crystals. if they get hit by an assassin like a squirrel or stoat then
> they can loose crystals directly ... big fuana which have 20-30 crystals and kaiju which have 50-100 crystals. so a
> kaiju could start with 2000 prisms and be taken down to 600 before it morphs into a giant fauna."
> "and it means we will need fauna for every prism count within their size bracket"
> "fill in the needed fauna to make all the transitions. but don't do it lazily. each one is an opportunity. go all
> the way up to our kaiju that are bigger than 3 cells ... i don't want proof of concept."

As read (in `ladder/ladder.py`; if a reading is wrong, change it THERE and say so):

| tier | crystals it spawns with | prisms | it keeps its kind while hurt down to | then becomes |
|---|---|---|---|---|
| Small | 1 | 1 to 20, ONE species a count (a rung) | 1 prism (the tadpole) | shards |
| Big | 3 to 10 | 41 to 200 | 1 crystal (20 prisms) | the Small body of its count |
| Giant | 20 to 30 | 381 to 600 | 10 crystals | a Big body |
| Kaiju | 50 to 100 | 981 to 2,000 | 30 crystals (600 prisms) | a Giant body |

- A crystal holds at most 20 prisms; crystals = ceil(prisms / 20). A cell is 2,400 u across; a Kaiju is longer than
  three cells (7,200 u) at 100 crystals.
- Prisms die from the outside in (rank 0 first). Losing 20 prisms loses a crystal. An assassin (squirrel, stoat) takes
  a crystal directly and the prisms it held go free.
- Tadpoles (1 prism each) swarm in the shape of a whale, then become one.
- The studio's bimodal rule holds at every level: each choice is true science (the real mechanism, with its source) or
  deliberately bonkers and striking. Never almost-real.

## 2. What exists and how to run it (all from the repo root; each takes seconds)

```bash
python3 Tools/Build/fauna_kit/ladder/ladder.py check          # the 20 rungs: which body leads each, its alternates
python3 Tools/Build/fauna_kit/ladder/view.py <name> out.png   # a body as the wire it is: side, above, ahead, 3/4
python3 Tools/Build/fauna_kit/ladder/view.py <name> out.png --form Charge
python3 Tools/Build/fauna_kit/ladder/view.py <name> out.png --in-game   # strands as thin as the game shows them from 200 u
python3 Tools/Build/fauna_kit/ladder/morph.py                 # plan every step of the flagship chain; prints its bars
python3 Tools/Build/fauna_kit/ladder/colony.py --all          # every member part and colony species against its bars
python3 Tools/Build/fauna_kit/ladder/colony.py sheet <species> <c> out.png [t]
python3 Tools/Build/fauna_kit/ladder/export.py                # ladder.json (bodies, rungs, transitions, parity vectors)
python3 Tools/Build/fauna_kit/ladder/colony.py export         # colony.json
node   Tools/Build/fauna_kit/ladder/build.js out.html         # the page: inlines ladder.json, colony.json, nca.json
python3 Tools/Build/fauna_kit/ladder/blind.py --new --lists 2 # the blind naming set; then `blind.py score` (section 7)
python3 Tools/Build/fauna_kit/ladder/outline.py --md          # AFTER a batch: every body against every body (1 min)
sh     Tools/Build/fauna_kit/ladder/test/run.sh               # rebuild the page and run every page bar
```

| file | what it is |
|---|---|
| `ladder/ladder.py` | tiers, rules, `FLAGSHIP` (who leads each rung), `load(key)` (specs and shipped bodies) |
| `ladder/morph.py` | which limb becomes which between two bodies (section 5) |
| `ladder/wire.js` | the kit's limb builder in JavaScript; held to the kit within 1e-3 u on every grown body |
| `ladder/colony.py`, `parts/`, `colonies/` | colonies of one-crystal members: `layout(c)` for EVERY crystal count |
| `ladder/nca/` | the learned ladder: one goal-conditioned Growing NCA, goal = prism count (section 8) |
| `ladder/page.html`, `colony_view.js`, `build.js` | the page: rail of 20 rungs, Kill / Feed / Assassin, colonies, cell-ring ruler |
| `ladder/ab.py` | the blind before-and-after a redesign must win (`references/brief_look.md`) |
| `ladder/outline.py` | the after-the-batch outline table, with the vessel hulls (section 3, step 4) |
| `ladder/test/` | the page's headless tests; its README says what they need (three.js r128 at `$THREE_JS`, scratch in `$LADDER_WORK`) |

The page is the artifact "Fauna ladder" (the link is in `FAUNA_LADDER.md`). Republish to the SAME artifact, never a new one.

## 3. Add or improve a RUNG body (one crystal, exactly N prisms)

It is a normal creature: follow **/fauna-maker** steps 1 to 5 and 6.5 exactly, with these additions. To hand one to
another maker, send `references/brief_small.md` (a new body) or `references/brief_refine.md` (a body readers could
not name), filled in; the briefs are in the repo beside this skill (`.claude/skills/fauna-ladder/references/`).

1. **The count is fixed.** health prisms + stings = N. State the arithmetic at the top of the spec.
2. **Check the name is free first:** `git ls-files Tools/Build/fauna_kit/specs | grep -i <name>`, `ls` the same
   folder, and `grep -n <name> lab_export.py`. The kit has about ninety bodies (a Pterosaur, a Whale, a Krill ...).
   On 2026-12-11 a maker wrote a new 13-prism "pterosaur" over the tracked 5-prism one; it was restored and the new
   body renamed `rhamphorhynchus`. The brief's writer checks the name and the maker checks again. Never write over
   a tracked spec, even one with the "wrong" prism count: it is someone's lab creature.
3. **Recognition first.** Draw with `ladder/view.py` and LOOK every round (at least four look-and-improve rounds
   after the first PASS): look at the picture cold, write the first three things a stranger would call it, and change
   PROPORTIONS and the two or three big nouns until the animal is first. Only then detail. Decide which VIEW shows
   the animal's face (the Mola's disc lay edge-on to the side view until it was turned a quarter). Your own cold
   look is not the test: the blind naming test is (section 7), and a MISS there is reworked with what the reader
   CALLED it. Of sixteen new bodies their makers could all name, fresh readers named six. After the reworks, five of
   eight misses were named. What worked: draw the animal's PROFILE and let the symmetry double it (the Seahorse was a
   three-tailed "scroll ornament"; two seahorses crown to crown were named by both readers); undo any trick done for
   the outline number (the Rhamphorhynchus's Z wings, the Tripos's halo); turn the face to a view (the Mola); put
   the WHOLE icon in one plane (the Hammerhead's hammer lay in one plane and its tail in the other: "tuna", "flying
   fish"; with hammer, fins and tail in one plane both readers said hammerhead); draw ONE closed body and cut the
   mouth into it (the Anglerfish as two mirrored lobes was "moth"; as one disc with a wedge mouth, thick fangs and
   a ring eye both readers said anglerfish). What did not: a defining noun that is one thin limb (the Narwhal's tusk
   read "plesiosaur" until the body was a long whale with flukes), small feathery detail, which reads as a
   crustacean's limbs (the Axolotl: "copepod"), and a thing whose true shape IS another thing's (a double maple key
   is two wings: "moth" to four readers of four). Every body readers named shows its whole icon in a single view.
   **Exaggerate the signature part (Garrett, 2026-12-13): "celestial beings ... alien and fun ... exaggerated in just
   the right places like a hammerhead's hammer head or an axolotl's gills."** Round 7: a hammer 75 u wide on an 88 u
   body, axolotl gill fronds fanning to twice the head's width WITH the fin in their plane, a pterosaur's kite vane
   laid in the wing plane and a toothy beak seen from above. All three were named by both judges, sure 2 to 3. Grow
   the noun a child draws; never the thin detail around it (a bigger crown of thin barbs read "feather star").
4. **The outline number is a guard against twins, not a target. Report it; do not chase it.**
   - **Is your bar the game's bar?** The bar is computed from the shipped bodies, vessel hulls included. A sparse
     checkout without `Assets/_Models/Vessel Models/*.fbx` silently computes it from seven shipped fauna and prints
     0.522; the real bar is 0.406 (`FAUNA_LAB.md`: "bar 0.41"), and in the sparse tree no body is ever compared with a
     hull. On 2026-12-11 sixteen makers were held to 0.522 for three hours before this was noticed. Check first:
     `ls "Assets/_Models/Vessel Models"/*.fbx | wc -l` (37 in a full tree). If it is 0:
     `mkdir -p /tmp/ladder/hulls && git archive HEAD "Assets/_Models/Vessel Models" | tar -x -C /tmp/ladder/hulls`,
     and measure with `ladder/outline.py`, which reads the hulls from there and says which bar it used.
   - While shaping, `elements.py --silhouette <name>` (about 10 s) is a quick look at who you resemble. Under about
     0.40 against a body that is not shelved means change the PLAN, not the detail.
   - **The hill-climb trap.** Do not search your shape numbers against the metric until it passes. Makers who did got
     an axolotl whose gill crown is four times its head, an octopus with a shrunken head and a crab swept like a
     spider: each passed the (wrong) bar and stopped being the animal, and the crab then sat 0.34 from the Ark hull,
     which the sparse check never showed it. fauna-maker: "A body that passes every check and is not the animal is a
     failure."
   - After a batch, ALWAYS run `ladder/outline.py`: it compares every body with every body at once, and with the kept
     (not shelved) bodies alone. A maker's own number was taken while the field was changing. Two NEW bodies can be
     each other's twin (Eurypterid and Axolotl, 0.337; after round 6 the Hammerhead and the Narwhal, 0.330), and a new
     body can pull one of the game's own under the bar (the reworked Rhamphorhynchus put the Ray at 0.350): only this
     table shows either.
   - An animal whose true outline cannot clear the bar is kept as itself and reported: accepting it under the bar is
     the owner's (`silhouette.ACCEPTED`). The number can reward the wrong thing: the Tripos cleared it (0.542) only by
     a wide halo of flagellum that made readers say "stingray"; without the halo it is an anchor at 0.415. And a
     rework that gets a body NAMED can lower its number (the Anglerfish 0.384 to 0.361, the Hammerhead 0.388 to 0.330).
5. **Leave the Mass form room:** a base body over about 3,700 kit vertices leaves the Mass form at the 5,072 bar with
   rings spaced x1.5 or more. Use `step=2.0` on long straight limbs and fewer barbs before you cut structure.
6. **Rules that cost time:** the sting rides a limb NOTHING grows from and nothing reaches further back than it (so
   Time and Space forms cannot trail behind the body: spread sideways or forward); `"lead"` is at most a quarter of
   the body's length (so a mantle or head ahead of the crystal is short); three or more children on one limb makes
   the attack `"whip"` (law L11); an off-axis one-sided feature exists N times, so decide what that looks like first.
7. **Every limb has `sway`,** and the spec's docstring says the real motion and its source, or says "bonkers on purpose".
8. Make it the rung's leader by editing `FLAGSHIP` in `ladder/ladder.py`; otherwise it is an alternate automatically.
9. Then: `ladder.py check`, `export.py`, `morph.py` (its two neighbours' steps must still pass), rebuild the page.

## 4. Larvae: the 2- and 3-prism rungs and law L4

Law L4 (Garrett, 2026-12-13): **every prism on a lifeform is a health prism**, whatever its shield or danger state,
and no count is required. A sting is a health prism in its danger state. So the two larvae (`phage`, `tripos`, each
with `"larva": N` in SPEC) pass every law and live in `specs/` like any species; `ladder.LARVAE` only names them.
Trail prisms (what vessels lay) are not a lifeform's prisms and never appear in a spec.
A colony MEMBER is different: `colony.py check-part` allows a member no sting and fewer than three health prisms,
and prints each allowance it used.

## 5. Transitions (what the page does when a prism dies)

`morph.py` pairs the limbs of two bodies (each limb is its centreline resampled at 17 points; least total distance,
Hungarian) over ALL limbs: crystal-rooted limbs first, then the children of each pair among themselves. So
min(nA, nB) limbs pair wherever the hierarchy allows, and only the surplus RETRACTS into shards or GROWS from them.
- **A paired limb is moved as a limb:** its root slides (along its moving parent, or round the crystal), its overall
  direction turns, and its length and its shape in that turning frame blend. It swings and reshapes; it never shrinks
  through itself. Both wires are drawn along the one moving centreline and cross-fade, so both ends are exact.
- Bars (`morph.py` and the page tests, nine moments a step): ends exact (0); prisms conserved (alive + killed + freed
  = start); PAIRED (partners >= 0.9 x the smaller body's limbs); LIVE (wire drawn >= 0.6 x the smaller body's at
  every moment); ARC (a paired limb's length within 0.8 to 1.2 x the blend of its two lengths); FLOAT (every prism on
  drawn wire or in the cocoon); ROOTED (every drawn limb's root on its parent or at the crystal); PLAN (the page's
  matching = the kit's).
- **What was tried first and why it failed:** pairing only limbs nearer than a threshold left neighbours with few
  pairs (dandelion to turtle: 2 pairs, 9 retract, 20 grow), so the body dissolved to "a crystal in a cocoon" and
  regrew. It passed FLOAT and ROOTED at 100% and still looked like a collapse. A bar that passes is not a good
  transition: LOOK at the frames at a quarter, a half and three quarters, and add the bar that names what you see.
- One of the game's own MESH bodies (Shark, Clawfish, Tadpole) has no limbs: the page cuts it into its parts and
  pairs them like limbs (bar MESH-LIVE: body drawn >= 0.5 x the smaller body's at every moment of such a step).
- Run the bars on the flagship chain AND with every alternate picked: the alternates find the rare failures.
- **A limb's WAVE counts toward its length.** The ARC bar failed on 4 of 14,418 limb-frames although the pair's line
  was held to the blended length: the wire on that line also waves, and mid-change the two bodies' beats run into
  one phase. `pairScale()` in `page.html` holds the drawn wire, wave and all, to the blend and fades out at both ends.
- **Nine moments cannot see a pop.** `test/cont.js` steps a change in 250 moments and prints the largest move of any
  drawn vertex in one step (the page: 5.7 to 11.8 u). Run it on any change to `settle()` or the clocks.
- **Still open: the crossing at the crystal.** Pairs whose parents are not a pair all walk to the crystal, cross and
  walk out in the same window, so very different neighbours (Seahorse to Eurypterid) are a starburst mid-change.
  Giving each pair its own delayed clock passed every nine-moment bar and jumped 72 u between frames: an early limb
  reaches the new body's road while limbs further up it are still in the old place. A stagger needs an ORDER along
  each road (tips first going in, trunk first coming out, about 0.17 of the change apart), not only delays.
- When choosing a rung's leader, prefer the body that shares limbs with its two neighbours.

## 6. Colonies: Big, Giant, Kaiju

A body above 20 prisms is a colony of one-crystal MEMBERS (each at most 20 prisms, its own wire part), and a species
is a generator `layout(c)` that says where every member sits at EVERY crystal count from 1 to its top.

```python
# ladder/parts/<species>_<part>.py                      # a member, in the fauna kit's own language
from _env import K, member, staves, skin
PART = member("WhaleRib", N, limbs, prisms, membranes, premise="...", feel="...", rear=19.0, nest=4.6)
# ladder/colonies/<species>.py
COLONY = {"name", "tier", "crystals": (lo, hi), "hurt_to", "symmetry", "becomes", "premise", "science", "motion": {...}}
def layout(c): ...      # stations {"id", "part", "role", "p", "q", "s", "chain", "u"}, one per crystal
def motion(c, sts): ... # optional per-station numbers for the one motion formula (colony.MOTION_FORMULA)
```

- **Ids persist.** `layout(c - 1)` is `layout(c)` without exactly ONE id. Decide the wither order first, as a list;
  make a member's scale depend on its PLACE, never on `c`, so survivors stay put (bar: <= 1.5 stations of movement).
- Wither from the outside in and keep the silhouette's nouns longest (the whale keeps brow, stock and flukes to 3
  crystals; the kraken keeps mantle, crown, arms and clubs to 31). What holds the stings withers last of its chain.
- `rear` (where the next member joins) and `nest` (how far its front sits inside the member ahead) hide every seam.
- A member needs SURFACE: barrels of `staves` + `skin`, membranes between two edges, barbs. Sticks fail. At most
  2,000 vertices a member at scale 1; every limb sways.
- Kaiju members use `CO.KAIJU` (4.97, the worm colony's own Kaiju scale). Bar C7: >= 7,200 u and 1,000 to 2,000 prisms
  at 100 crystals.
- Motion: name the real mechanism, its numbers and source in the file; mark a number you chose as chosen, and a
  figure you did not look up as "from memory, not looked up". A chain that sways needs `tilt` = atan(amplitude x 2 pi
  / wavelength) or its members come apart: look at a moving sheet.
- **Solve a hanging chain joint by joint.** For a chain of reaches (the Lion's mane's tentacles, the Dragon's limbs),
  choose each station's amplitude and lag so its crystal rides the tail point of the station before it, and MEASURE
  the worst joint gap while moving against the gap at rest (the kraken-style formula left 68 u gaps on the Lion's
  mane; solved joint by joint it left 9.9 u, the same as at rest).
- `motion["roll_hz"]` turns the whole colony about its travel axis as one rigid body (a Volvox rolls). One station
  gets ONE sine wave, with tilt a quarter cycle from heave: a limb cannot paddle out of step with the ring it hangs
  from, and a wing panel cannot rotate about its root as it heaves. Say so in the report; do not fake it.
- `sheet` draws side, above and ahead. A dome, a ring or a wing reads best from ahead: look at all three.
- **A change of kind is member by member, at an EQUAL crystal count** (a Kaiju at 30 is a Giant at 30; a Giant at 10
  a Big at 10; a Big at 1 a Small body): `colony_view.js` pairs old members to new stations by least total travel,
  each flies to its station as its old wire retracts and the new grows, and prisms are conserved (kept + freed = old
  count). So a species needs a body worth handing over at its `hurt_to` count. The Swarm is the same machine run on
  tadpoles: one tadpole a prism, each to a distinct seat. Tests: `test/colony_kind.js`.
- **Every colony is one multi-element, multi-domain form (Garrett, 2026-12-13, item 5).** Each member is one crystal of
  one element and one domain: the colony file ends with `EXPRESSES = (element, domain)` (what it leads with) and a
  `RECIPE` list of `(selector, element, domain)`, first match wins (a part, a role, a chain prefix or an id regex).
  `python3 ladder/recipes.py check` must PASS: every station has a token, the lead matches the shares, and across the
  roster each tier's elements and domains lead equally (8 forms a tier: each element and domain leads two). A new form
  takes the lead its tier lacks (`recipes.py table`). `solve <tokens>` answers which colony a swarm converges to (the
  largest count whose recipe is a subset, then the nearest mix) and how members split; `sheet <dir>` renders the roster
  (wire by domain, prisms by element). The game reads the same table (`ShapeshifterRecipes.bytes`, `/shapeshifter`).
  `COLONY["buds"] = True` makes a colony reproduce by budding at its full count (the Volvox).
- To hand a species to another maker, send `references/brief_colony.md`. To make a species that passes its bars look
  better, `references/brief_look.md`.
- Bars C0 to C7 are printed by `colony.py check <species>`; all must pass. Then sheets at the top count, the bottom
  count and one above `hurt_to`: a stranger must name the animal at all three.
- There are 27 species (`ladder/colonies/`), all in the game. Worked examples: `whale` (Big, one straight chain), `volvox` (Big, cells on a sphere that close up as one leaves),
  `siphonophore` (Giant, literal science), `lionsmane` (Giant, a dome with a curtain; joints solved one by one),
  `kraken` (Kaiju, eleven chains off a hub, an explicit wither order), `dragon` (Kaiju, bonkers: each ring's direction
  comes from its PLACE, so survivors do not move), `leviathan` (Kaiju, a wing as a lattice of spar chains).

## 7. Verifying: numbers from something that did not make the work

| what | command | floor |
|---|---|---|
| a rung body | `fauna.py check`, `elements.py --check <name>`, `elements.py --silhouette <name>` | PASS; four forms <= 5,072; outline >= the bar or reported |
| the ladder | `ladder.py check` | 20 of 20 counts have a body |
| JS builder = the kit | the page test (`parity.js`) | <= 1e-3 u on every grown body |
| transitions | `morph.py`, the page tests (`choreo.js`) | ends exact; prisms conserved; PAIRED, LIVE, ARC, FLOAT, ROOTED, PLAN |
| a colony | `colony.py check <species>` | C0 to C7 |
| does it READ as the animal | `blind.py`, then fresh readers | see below |
| the kit's own gates | fauna-maker step 7 | as on a clean tree |

**The blind naming test** (the independent check on "a stranger names it"; run it after every batch of bodies).
For colonies: `blind.py /tmp/ladder/cb --colonies atlas_beetle,whale,nautilus,sailfish,luna_moth --lists 1`, and a second set
with the new one at `<key>@<hurt_to + 1>`; add its `colony:<key>` row to `blind_meant.py` first. Then:
1. `blind.py --new --lists 2` draws each body as ONE unlabelled four-view picture under a random id in
   `/tmp/ladder/blind/`, writes shuffled `list_<k>.txt`, and puts the key in the SIBLING folder `/tmp/ladder/blindkey/`
   (`--new`: the ladder's new bodies and rung leaders; no flag: all the lab; `--only a,b`). Every run makes new ids
   and moves the last run's answers aside, so one round cannot leak into the next. `--lists N` SPLITS the pictures
   into N lists (one judge a picture). For two judges a picture, also give a second judge every picture
   (`cat list_*.txt | shuf > list_all.txt`) and have it write `second_judge.json`. Move an old `second_judge.json`
   aside first: a new set does not clear it.
2. A judge is a fresh agent (or person) who has never seen the kit. Its whole brief: "Look at each picture in this
   list. For each, give your honest first guess and second guess of what animal or thing it is, and how sure you are
   (1 to 3). Do not be kind. Write `answers_<k>.json` beside the pictures: {"<id>": {"first": ..., "second": ...,
   "sure": 1}}." Give it the picture folder and its
   list ONLY: no names, no kit path, no key folder, nothing about fauna. Use TWO judges a picture: a second judge
   who names every picture writes `second_judge.json`, and `score` prints both. One judge's answer moves an
   UNCHANGED body by a verdict either way (the Dandelion: named, then "umbrella frame", then named), so trust
   "named by both" and "missed by both", and read a single HIT or MISS as noise.
3. `blind.py score [--md]` applies ONE rule (`ladder/blind_meant.py`): HIT = the first guess names the animal; NEAR =
   the second does, or the first names its family or nearest everyday thing; MISS otherwise; bodies with no
   real-world referent are left out. Write a body's word list BEFORE reading its answers and never edit it after.
   Say in the report that the rule is yours, not the judges'.
4. Rework every MISS (`references/brief_refine.md`) and test again with fresh judges. A rework takes one maker about
   five minutes and a test about one: do not stop at the makers' own reading, which was wrong for two of three
   bodies in round 5. When testing a rework, show it among ten unchanged bodies.
Baseline, 2026-12-11: the lab's bodies 13% named outright (79 pictures, one judge); the ladder's first sixteen 38%;
after two rounds of reworks the nineteen new bodies 58% and 68% (two judges), ten named by both, four missed by both;
after round 5, 63% and 68%, twelve named by both, three missed by both (samara, anglerfish, hammerhead); round 6 reworked
the anglerfish and the hammerhead and both judges of a fourth test named both. Left missed: the Samara ("moth or
butterfly"; a true double maple key IS two wings). The two plan changes that worked are in `/fauna-maker`, "Lessons
from the ladder": the whole icon in ONE plane, and one closed body with the mouth cut into it.
A last try on the Samara (stem, two pods, slim keys in a narrow V) and the Tardigrade (four fat rolls, stubby legs)
left both verdicts where they were in a fifth test ("moth"; "woodlouse") and was dropped: the next try at either
needs a different idea, not more of the same proportions. The same test named the Anglerfish and the Hammerhead again.
A rung's leader is the body readers name; the game's own and curated bodies keep a rung only by the owner's word.

**The sparse checkout.** `recreate.py --check`, `lab_export.py --check` and `unity_port.py --dry` read prefabs and
models (`Assets/_Prefabs/FloraAndFauna`, `Assets/_Prefabs/Trails`, `Assets/_Models/Testing`, `Assets/_SO_Assets/Light
Fauna Data`, `Tools/Shaders`); in a sparse worktree they fail with FileNotFoundError, which is the checkout, not the
change. Add those paths (or copy the tree aside and take them with `git archive HEAD <paths>`), say which you did,
and never report a gate that did not run. Refresh the copy's `fauna_kit` before each run and give it the tree's OWN
`FaunaLab.html`: a copy left holding a trial export reads STALE for a reason that is not the change.

## 8. The learned ladder (a goal-conditioned Growing NCA)

One network, goal = prism count: a prism dies, the goal drops by one, and the living picture morphs into the next
body with no reset. Code and exact resume commands: `ladder/nca/` and its README. Method: Mordvintsev et al. 2020
(Growing Neural Cellular Automata), with a goal embedding. Lessons so far:
- **Calibrate first** on the textbook case (one emoji-like target to IoU >= 0.90) before any ladder claim. Round 1 did
  not reach it (0.811) and every later bar failed with it.
- **The halo term.** With the paper's loss alone the calibration still failed in round 2 (0.732): the model leaves a
  faint alpha halo of 0.1 to 0.4 round the body, which MSE barely sees and an alpha > 0.1 IoU counts in full. An L1
  penalty on alpha outside the target (`nca.py --halo 0.2`) took it to 0.930 grown and 0.921 held at four times the
  horizon. Read the code against the paper line by line BEFORE concluding the method is at its limit.
- A trained model resumed at full learning rate collapsed in one step (0.78 to 0.15): ramp the rate up (`--warmup`).
- **One PyTorch thread per process on a shared box** (`OMP_NUM_THREADS=1`): with other agents loading 4 cores, a
  2-thread step ran 3 to 10 times slower. Update only cells that fire and are alive: same numbers, 2.4 times faster.
- Thin and hollow bodies are the worst rungs (Squid and Manta 0.45, Bee 0.65 grown). Weighting prism pixels
  (`--prism 8`) with a soft IoU term (`--dice 0.2`) lifted the 20-rung mean from 0.743 to 0.816 (11 of 20 pass).
- **Where it stands:** at 48 px, 16 channels, about 7,500 CPU iterations, a morph between neighbours is as good as
  growing from the seed (0.83), and NO rung grows a countable set of prism blocks (0 of 20): blocks a pixel apart
  merge. Next, on a GPU: 96 px, 32+ channels, 8,000 to 20,000 iterations, a prism channel of its own trained per
  pixel against the prism mask, 3 px strokes, a curriculum of 3, then 10, then 20 rungs.
- Targets must be emoji-like: FILLED silhouettes with strokes of 2 px or more and prisms as bright blocks. A 1 px wire
  drawing at 40 px grows as a blur, and IoU of thin lines punishes a 1 px shift.
- The target must be alive at the seed cell (the crystal); the pool reseeds its worst sample; keep the best FRESH-seed
  checkpoint, never a pool score; train morphs both ways between neighbouring goals and regrowth after a cut.
- A 3D kaiju in the game's lizard format (`Docs/NCA_CREATURES.md`) is days of CPU: say so; do not start it here.
  The JS runtime must match PyTorch (`test_runtime.py`, <= 1e-4) before the page shows it.

## 9. Running this as a team of agents (what worked on 2026-12-11)

The Agent tool blocks the turn until every agent returns, so work goes in WAVES of parallel agents on DISJOINT files.
- Write a contract first: the rules, who owns which files, the JSON the page reads, and the bars (floor and stretch)
  BEFORE anything runs. One creature, one colony species or one subsystem an agent.
- A brief contains: why (the owner's words), the exact procedure and commands, the hard rules (never edit a law or
  another worker's file; no git that changes anything), the files it owns, the bar, the verifier it must run, a UTC
  time box ("report by 11:15 UTC; check `date -u`"), and the report's contents and length.
- Agents write half-made files into shared folders: every loader must survive another worker's broken spec, and a
  kit command that fails on someone else's file is retried after 30 seconds.
- Long training runs in the background with an exact README; a later agent evaluates and exports.
- **The machine can restart** (it did once: two workers lost their reports, not their files). Work in small finished
  steps, write the report file as you go, and copy the scratch folder to the project's files each wave.
- Two workers on one page: split it into files first (`page.html`, `colony_view.js`, inlined by `build.js`).
- Before a wave is briefed on a number, check it is what the full repo would print (section 3, step 4).
- After a wave: look at every picture yourself, rerun the bars yourself (`outline.py`, `colony.py --all`, the page
  tests), run the blind test, then brief the next wave on what was weak. Report failures plainly.
- **Late changes need a safe point.** Commit and publish what passes, save copies of the files a late worker may
  touch, and tell it: keep the change only if every bar still passes and the pictures are clearly better, otherwise
  put the saved files back and confirm with `cmp`. A dropped attempt is written up with why it failed.

## 10. Into the Fauna Lab and into Unity

- The lab (fauna-maker step 6): add the names to `lab_export.py` in their own tuple appended to `NEW_SPECIES`, run
  `lab_export.py` (about 40 s; each creature adds roughly 0.7 MB to the 31 MB page), then `verify_lab.cjs`
  (slow: many minutes in a software renderer), then publish to the SAME lab artifact.
- Unity (only when a person asks): `unity_port.py <name> --dry` exited 0 for all seventeen new `specs/` bodies on
  2026-12-11. That proves the files generate, nothing about the editor. Larvae go like any species (L4, 2026-12-13).
  A colony reaches the game through `/shapeshifter-sync` alone: its member parts become forms, a crowd that holds its
  recipe swarms into its shape (the mimic field) and merges into it. No colony has species configs of its own.
