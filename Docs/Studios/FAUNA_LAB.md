# Fauna Possession Lab

**Page:** `Docs/Studios/FaunaLab.html` · **Artifact:** https://claude.ai/artifact/PMh24N63DgLuEJphkrbcV4 ·
**Kit:** `Tools/Build/fauna_kit/` · **Skill:** `/fauna-creation` · **Branch:** `cece/peaceful-babbage-tsg0kd`

Garrett, 2026-11-15: "our goal is great fauna, but first our goal is the skill that can make great fauna ... give me a
lab that allows me to control the existing fauna in the game like the jewel wasp does. then get your fauna creation
skill as good as you can make it, and use it to make some new fauna that will broaden the fun a jewel wasp can have. i
should be able to try out each new design in the lab, and give feedback on your fauna to help steer a better tool.
give me a vessel, ark, and prism cluster to attack."

## The brief

- **The decision this lab exists to make:** which creatures are fun to ride as a Jewel Wasp, and what the fauna kit
  must learn next to make better ones. One column per kind of fun (below); a creature is judged by a person riding
  it, and the columns say what the numbers can.
- **Fundamental it serves:** possession (the Jewel Wasp, `JEWEL_WASP.md`): any creature is a vessel for a while.
- **Rules it obeys:** the celestial laws (`/fauna-creation` section 2), PvP is petals only (a strike is a scored hit),
  a game mode never changes a vessel (the wasp's kit is the shipped one; only creatures differ), the ecology's
  invariants (nothing here changes them: nothing here is in the game).
- **The rule it comes closest to breaking:** law L2 (a body is braid spindles). The new creatures keep it. The
  shipped creatures mostly do not (below), and that is theirs to keep until Garrett picks one to redesign.
- **Who judges, and where:** Garrett, on the page, in its Feedback tab.
- **Retire condition for a new creature:** a "cut it" in the feedback log, or a second round in which it still wins
  no column and nobody says it feels good.

## Where things stand (read this first; the rounds below are a dated log, and later rounds overrule earlier ones)

- **In the lab:** seven shipped creatures (recreated from their prefabs), five grown creatures (Ray, Plume, Lantern,
  Ammon, Nettle) each with four element forms of its own, the Manta (braid kit), 24 murmuration flyers (round 12),
  three burrowing grazers (Rootvole, Glasscud, Plowsnout; round 13, no forms of their own yet), forty predator and
  prey creatures with four forms each (round 14), five archived round-1 proposals.
- **In Unity (round 15):** twelve more grown creatures (Rootvole, Glasscud, Plowsnout, Wisp, Whale, Spore, Weaver,
  Salp, Beetle, Heron, Copepod, Tern), each four element prefabs, on the Spawn Matrix and in the Untested Lifeforms cell.
- **In Unity:** the five grown creatures, each as four element prefabs (`<Name>`, `<Name>Charge`, `<Name>Mass`,
  `<Name>Space`) on the Spawn Matrix and in no cell. One class, `GrownFauna`. No network rig. Not opened in the editor.
- **How a grown body moves in the game:** its wave is in the spindle shader (`SpindleGrownSway`), from what each mesh
  vertex carries; it answers its own turning (stroke, twist, lag, bank); `GrownLimbDriver` carries its prisms; joints
  exist only where the attack whips. Superseded, and no longer true of any prefab: round 7's wingbeat at the joints,
  round 8's jointed streamers, `RayFauna`, and any mention of network list entries.
- **How to make the next one:** `/fauna-maker` (seven steps, the four forms, three commands into Unity), with
  `.claude/skills/fauna-maker/references/RAY.md` as the worked example.
- **Waiting on a person:** the editor hand tests (`Docs/UNITY_VERIFICATION_CHECKLIST.md`: the armour entry, the four
  creatures' entry, the Ray's entry), and judging the sixteen new forms here.

## Follow-ups (debt this work created or walked past; rows, not promises)

| what | where | how to see it |
|---|---|---|
| `GrownLimbDriver`'s joint beat and the Ray's `degrees` / `lag` are used only by the `"sway": "joints"` fallback. Delete both once the shader wave has been seen in the editor | `GrownLimbDriver.cs`, `specs/ray.py` `unity` block, `unity_port.sway_mode` | `grep -n '"sway"' Tools/Build/fauna_kit/specs/*.py` prints nothing: no creature uses the fallback |
| `FaunaAttackDriver.Scan` walks FIRST children and turns every one, renderers included; grown limbs end on an empty tip to stay out of its way. A scan that stops at a renderer would remove the need | `FaunaAttackDriver.cs` `Scan`, `unity_port.py` (the tip) | `grep -n "Tip" Tools/Build/fauna_kit/unity_port.py` |
| The lab has suction shapes the game does not (`funnel`, `bore`: the archived round-1 creatures) | `GrownFauna.SuctionShape`, `unity_port.SUCTION` | `unity_port.py` refuses them by name |
| A Plume is 16 renderers, each with a per-renderer property block for the turn (not SRP-batched). Unmeasured. Options if it shows: whip joints on five arms, or the turn's six floats as per-instance properties | `GrownLimbDriver.AnswerTheTurn`, `unity_port.WHIP_HINGES` | a frame-time A/B with eight Plumes on the Spawn Matrix |
| Element armour now lands on every Mass and Charge light fauna and boid: the cost of shields on a large Mass school has never been measured | `Fauna.AssignLineage` | a frame-time A/B in a cell with a Mass tadpole school |
| Amoebius does not build on bleeding-edge (`UIThemeLive.cs` line 272 against the engine's `Shadow : MonoBehaviour`) | `Port/src/CosmicShore.Engine/UI/PackageComponents.cs:261` | Shombith's (queued in his `/approve`) |
| The Manta is still the braid kit's body with no forms of its own; the five archived round-1 creatures were never brought up | `specs/manta.py`, `lab_export.ARCHIVED` | `elements.py` lists only grown creatures |
| No Codex page for any grown creature | - | - |
| A ridden pulse swimmer's kick is timed from `Time.time` and the spec's pulse period (Ammon 1.2 s, Nettle 1.8 s); the bell's visible beat is the wave's own (1.59 s, 1.30 s). The kick drifts against the contraction a rider sees. A design call: one of the two periods has to give | `GrownFauna.PossessedSuction` and `LeashSpeedScale`, the specs' `"motion"` | ride an Ammon for ten seconds and watch the shells against the surge |
| `GrownLimbDriver` takes each prism's seat in `Awake`, before the game could erode the body. Safe today (every grown Space prefab is authored eroded, which `unity_port.py --check` holds). A grown prefab eroded by the game would have its prisms put back on the un-eroded seats | `GrownLimbDriver.Awake`, `Fauna.ErodeSpindle` | `grep -L "spindleAuthoredEroded: 1" Assets/_Prefabs/FloraAndFauna/*Space.prefab` lists no grown creature |

## Round 19 (2026-12-24): the Diadem, and two lab bodies into Unity

For the Moth Court, Kraken and Urchins cells. **The Diadem** (`specs/diadem.py`) is a sea urchin: 40 needles in five rows, 16 prisms, a
long sting it whips. Two blind judges both named it "sea urchin" first. Forms (outline distance to the nearest other body,
bar 0.406): base 0.438, Time 0.445 (sprinter), Charge 0.415 (crown of thorns), Mass 0.423 (pencil urchin), Space 0.416
(feeler). One judge noted that the long red-tipped tail does not fit an urchin: that is the law's one stinger. **Silkmoth** and
**Octopus** were in the lab already and went to Unity through `unity_port.py`; the same judges named them moth and octopus.
None has been seen in Unity.

**The great Volvox** (`ladder/colonies/great_volvox.py`), a Giant of 20 to 30 crystals: 24 wall cells, a new part
(`parts/great_volvox_cell.py`), round 6 daughters, rolling slowly.

## Round 18 (2026-12-22): the Atlas beetle, the same test for a colony

A Big colony (3 to 10 crystals, leads with Charge and Jade) made from `/fauna-ladder` section 6 and `brief_colony.md`:
`ladder/colonies/atlas_beetle.py`, seven parts. Three long horns ahead of a broad shield, a split domed shell, six legs.

- **Checks:** every colony bar and part bar passes; the roster is still balanced (`recipes.py check`).
- **Blind naming, two fresh judges a round, among other colonies.** Round 1 (side horns bent 32 degrees): both named a
  horned beetle, and both said the side horns looked like arms. Round 2 (19 degrees): one "atlas beetle", one "weevil",
  because the feelers sat halfway up the middle horn. Round 3 (11 degrees, feelers back on the skull): both a horned beetle
  first, but not sure (2 and 1 of 3): three horns of one length still make them hesitate.
- **At 2 crystals** (shield and head) both said "weevil": a beetle, not this one.
- **In the game's library:** a form a crowd can swarm into and merge into; every harness bar passes. Not opened in Unity.
- **What it taught the skills:** `blind.py --colonies` (it could not draw a colony before), four lessons in
  `brief_colony.md`, and a step `sync.py` skipped (`choose_reference.py`, without which bar B25 fails on any new colony).

## Round 17 (2026-12-21): the Spanish dancer, made from the skills alone

The test of whether the shapeshifters' craft is in the skills: one new creature made by following `/fauna-ladder`
section 0 and the skills it points to. Spec `specs/spanish_dancer.py`, species `SpanishDancer`: a swimming sea slug, 15
prisms, a frilled mantle with a travelling wave, two ringed horns, gill plumes, four element forms.

- **Checks:** `fauna.py check` passes; mesh 4,609 vertices (bar 5,072); outline 0.409 from the nearest vessel (Ark; bar
  0.406). **Two of the four forms are under that bar:** Time 0.404 (Scarab) and Mass 0.369 (Rhino).
- **Blind naming:** two fresh judges, six bodies each; both said "sea slug (nudibranch)" first. Its word list in
  `ladder/blind_meant.py` was added after they had answered.
- **In Unity:** four prefabs and configs written by `unity_port.py`, a Spawn Matrix row, and a form the shapeshifters
  can take. Not opened in Unity and not run in Amoebius.
- **What it taught the skills:** `/fauna-maker` "Lessons from the Spanish dancer".

## Round 16 (2026-12-11): the fauna ladder (not in this lab yet)

Nineteen new one-crystal bodies were made in the kit for the size ladder (one body for every prism count from 1 to
20), with colonies above them: `Docs/Studios/FAUNA_LADDER.md`, `/fauna-ladder`. **None of them is in this lab:**
`lab_export.py` and its `NEW_SPECIES` are unchanged and `lab_export.py --check` reads current. Adding them is the
owner's decision (that document, section 6, item 7). Three things this lab should know:
- **The outline bar in a sparse checkout is wrong.** Without the vessel hull models `elements.py --silhouette` prints
  0.522; with them the bar is 0.406, this document's "bar 0.41". `ladder/outline.py` measures every body against
  every body with the hulls read from git.
- **A blind naming test exists** (`ladder/blind.py`): fresh readers named 13% of this lab's 79 bodies outright from
  an unlabelled four-view picture, under a rule we wrote. The table is in that document, section 2.
- `fauna.py sheet` now draws a grown limb's edges (`dossier.py`, 2 lines); until then a sheet showed membranes and
  prisms only.

## Round 15 (2026-12-09): twelve creatures into Unity, and the grazers' own forms

Garrett, 2026-12-09: "complete a full batch ... including all four of their elements, then get all 12 new flora and 12
new fauna into unity and make a new cell in the toybox cell spawner that populates the cell with all 24".

- **The grazers' forms:** Rootvole (sprinter, gouger, excavator, rootling), Glasscud (rover, ramhorn, bulwark,
  driftglass), Plowsnout (furrower, coulter, ox, fallow). Plowsnout's harrow tines were lengthened (15/19/17 to
  17/22/19.5) so its base clears Dart (0.40 to 0.45). Glasscud's Charge is lightened x1.9: its base body already was
  before any form (24 band arcs); the form does not add to it.
- **Picked from round 14** for nine different body plans, every base and form over the 0.406 bar: Wisp, Whale, Spore,
  Weaver, Salp, Beetle, Heron, Copepod, Tern. Salp's Mass form read as the Ripple Midge (0.375): its hub fan became a
  fin flung out past each barrel (0.448). Lurker was dropped: a Substrate Lurker already exists on the Spawn Matrix.
- **Into Unity:** `unity_port.py` for all twelve (48 prefabs, 48 configs), Spawn Matrix rows, and the cell
  (`Tools/Build/author_untested_lifeforms_cell.py`). Gates: `fauna.py check`, `celestial.py --all`,
  `spindle.py --budget --check`, `elements.py --check`, `unity_port.py --check` and `--self-test`, network hashes,
  heart collection and seat. Not opened in the editor: `Docs/UNITY_VERIFICATION_CHECKLIST.md` has the hand test.

## Round 14 (2026-12-06): forty predator and prey creatures (twenty pairs)

Garrett, 2026-12-05: "use the new fauna skills that made the manta fauna etc."; 2026-12-06: "finish, ship, and merge
all of these new creatures". Made with `/fauna-maker` steps 1-6.5, prey and its hunter side by side:

| prey | hunter | | prey | hunter |
|---|---|---|---|---|
| Starling | Comet | | Midge | Harrier |
| Mote | Pike | | Quill | Stooper |
| Gazelle | Wolf | | Hopper | Lurker |
| Spore | Weaver | | Ember | Cinder |
| Krill | Whale | | Lark | Kestrel |
| Moth | Bat | | Tern | Skua |
| Minnow | Eel | | Wisp | Heron |
| Dart | Mantis | | Beetle | Wasp |
| Siskin | Osprey | | Salp | Siphon |
| Daphne | Hydra | | Copepod | Arrow |

- **Every one passes** `fauna.py check`, `celestial.py --all`, `spindle.py --budget --check` and `elements.py --check`
  (four forms each, every form at or under 5,072 vertices; several lightened, none past x1.6). All forty are in the lab
  (`lab_export.NEW_SPECIES`); `verify_lab.cjs` passes. The data block grew from 4.6 MB to 25 MB with them.
- **Forms:** 160, each with its own feeling line in the spec. Against older bodies every form clears the 0.522 bar
  except the Heron's Time / Charge / Space (0.47-0.52) and the Copepod's Charge / Space (0.46-0.51), both left after
  their base bodies were reshaped late (below). No creature has an ALIKE pair of its own forms (closest 0.19).
- **Renamed:** the Shrike Comet ships as `comet` (species "Comet"): the Shrike is a vessel.
- **Outlines against each other (the open item):** each body was checked against the older bodies as it was made,
  in parallel, so the forty were never checked against EACH OTHER until the end. The first full `silhouette.py` put
  the closest new pair at 0.25 (Kestrel / Copepod). Five bodies were reshaped (Copepod, Tern, Beetle, Starling, Heron)
  and the closest pair among the forty became 0.40 (Comet / Skua). Those numbers came from a sparse checkout that
  lacked the vessel hulls (bar 0.522). On the full roster with rounds 12 and 13 merged in, the bar is 0.41 (shipped
  bodies stand 0.20-0.52 from their nearest, median 0.36): the forty stand at median 0.44, and 13 sit under it,
  nearly all against a murmuration flyer or another new body (closest: Orbit Kestrel / Gull 0.29). Which forty stay is Garrett's to judge on the page; the ones that win no column are the ones to cut
  or reshape next.
- **Behaviour:** each pair also has a learned chase / evade controller from a co-evolution run outside the repo
  (`predprey.py` in the NCA ecology lab's Drive folder: a tiny heading-frame MLP per species, prey and hunter trained in
  turn by `pareto_complexity.ParetoSearch`). Not wired to anything in the game or the lab.
- **Known quirk, kept:** Ember, Stooper and Wasp add degree-sized numbers to `K.polar`'s radians in their base bodies
  (`a + 16.0`). The bodies stay N-fold symmetric and pass every law; their limbs simply sit at a different angle than
  the docstrings say. Fixing it reshapes them and their forms.
- **Not done:** nothing is in Unity (`unity_port.py` waits for a person's pick); no Codex pages; the lab artifact was
  republished only if this round's report says so.
## Round 13 (2026-12-06): three burrowing grazers from the ecology lab

Garrett (2026-12-05): "you can also use the new fauna skills that made the manta fauna etc. they don't all need to be
NCA based"; (2026-12-06) "finish, ship, and merge all of these new creatures". Three creatures carried over from the
burrowing-grazer ecology lab (`Tools/Build/fauna_kit/grazer_lab/`: a flora-coupled simulation where 12 learned and 113
designed grazers/burrowers were scored on what they do to a meadow; its `BESTIARY.md` lists them all). Each takes a
body plan the lab did not have; none is the round-1 "spine, radial limbs, tail sting" plan.

| creature | plan | N | mesh (base) | silhouette (base: nearest, distance; bar 0.406) | possession |
|---|---|---|---|---|---|
| Rootvole | an auger: three twisted vanes woven into a cone that LEADS the heart (lead 9), three spade lobes behind | 3 | 3,630 | Puffin 0.435 | 20 u/s, pulse bores, whip |
| Glasscud | nested shells: four flared bands of glass, each woven from three narrow staves, rings of light between | 3 | 2,694 | Firefly 0.410 | 19 u/s, ram suction 18, turn 4, whip |
| Plowsnout | plough and harrow: a two-share blade ahead of the heart (lead 6), a beam raking three tines a side | 2 | 2,129 | Flyingfish 0.444 | 28 u/s, whip |

- **Checked:** `fauna.py check` PASS for all three; `celestial.py --all`, `spindle.py --budget --check`,
  `elements.py --check`, `elements.py --self-test`, `recreate.py --check`, `lab_export.py --check` all exit 0;
  `verify_lab.cjs Docs/Studios/FaunaLab.html` PASS (45 creatures with round 12's flyers; the three ride: Rootvole siege 43.1 s, Glasscud
  graze 56.2, Plowsnout graze 235.8).
- **The silhouette took tries:** a closed four-fold barrel Glasscud read as the Clawfish (0.28 to 0.35) and, flared,
  the Urchin (0.39); three-fold flared bands cleared it, and after round 12's flyers landed the staves were narrowed
  (0.85 to 0.45 rad) to clear the Firefly (0.395 before). The Rootvole's spades were widened from 16 to 29 u to clear
  the QuadFish and then the Puffin (0.386 before). Distances are measured against round 12's flyers too.
- **Not done:** no element forms of their own yet (layer 3, step 6.5): all three have the law's and the style's forms
  only, and their four forms are ALIKE to the silhouette check (0.01 to 0.08 apart). That is enough for the lab, not
  for Unity. Nothing is in Unity. The lab artifact was not republished from this session.
- **For Garrett to judge:** whether each reads as its animal (an auger-snouted mole, a banded grazer, a plough-snouted
  pack animal), and how they ride.

## Round 12 (2026-12-06): 24 murmuration flyers

Branch `claude/murmuration-flyer-fauna` (Garrett, 2026-12-05/06: make new murmuration fauna, then "finish, ship, and merge
all of these new creatures"). 24 flock-scale flyer bodies join the lab as `lab_export.MURMURATION_FLYERS`: murmur
(starling), swift, silkmoth, mayfly, dragonfly, firefly, duskbat, swallow, locust, hummingbird, hobby (the falcon that
hunts the flocks), albatross, butterfly, lacewing, owl, egret, crane, gull, cicada, hornet, flyingfish, pterosaur, puffin
and waxwing. Each spec passes `fauna.py check`, every form is under 5,072 vertices (`elements.py --check`), and every line
of `elements.py --silhouette <name>` (base and the four forms) is at or over 0.406; the closest are silkmoth Mass and
flyingfish at 0.408, which a new body near them could push under. Each card (in the project files) names the flock it
flies with; the flocks themselves are `Tools/Build/murmuration_lab/` (a numpy simulator and 24 flock behaviours).

Not done: most of the 24 have no hand-written element forms (layer 3 of /fauna-maker step 6.5), so their four forms
print ALIKE in the full silhouette run; nobody has ridden them in the lab yet; nothing is in Unity (`unity_port.py`).
Five were renamed before shipping because `claude/predprey-fauna` adds specs with the same names (starling, bat, heron,
kestrel, moth). Lessons: `/labmaker` L-STU-202.

## Round 11 (2026-11-21): the other four brought to the Ray's standard, and into Unity

Garrett: "bring everything up to this ones standard and continue learning and updating the skills along the way so we
can make many many more fauna to come."

**All five grown creatures are in Unity now**, each as four element prefabs on the Spawn Matrix, each with the wave
and the turn response in the shader and its ridden feel from its spec:

| creature | attack | under a rider | Charge's one big thing (new this round) |
|---|---|---|---|
| Ray | whips two wings and its lash | glides, feeds on the wing | talons and a trident tail |
| Plume | whips ten arms | eats and attacks all round | five forward talons |
| Lantern | lunges | the smoothest swimmer, quick to turn | four spurs flaring from the combs |
| Ammon | whips its shells and feelers | swims in jets: a kick, then a glide | two great horns |
| Nettle | whips its frilled arms | swims in pulses, eats and attacks all round | four claws from the bell's rim |

**What the method learned from them** (all of it is in `/fauna-maker` now):
- **One class, no code a creature.** `GrownFauna` (the Ray's class, generalised) reads the spec's `possession` block
  off the prefab: the turn rate, the ease into speed, the suction's shape, a pulse, the body's radius to a rider, the
  attack's aim cone. `unity_port.py` writes them. A new creature needs no C#.
- **Whip limbs are found and cut by the tool.** The limbs the lab whips (three or more growing from one limb) are cut
  along their own paths, so a coil or a curved arm can whip; each ends on an empty tip so the game's attack never
  turns a skin. A `lunge` body stays whole. Nobody writes a `unity` block unless a body has flat wings.
- **Charge needs one big sharp thing.** Three of the four first Charge forms (thorns and small tines) were nearer than
  0.18 to another form of their own species; `elements.py --silhouette` now prints `ALIKE` for that. A claw, a spur
  and a horn fixed all three (now 0.29 to 0.38 from their nearest kin).
- **The trunk had taken the network rig off the donor prefab** while this branch worked. The tool failed loudly on the
  merge ("the donor moved"), which is what a generator that owns its output is for; grown creatures now carry no
  network rig and stay out of the network prefab list (it is part of the multiplayer protocol).

**Run in Amoebius, all twenty configs** (five creatures by four elements, 360 frames each, the spawner's own calls):

| creature | errors | prisms active | Mass shielded | Charge danger | Space scale, meshes unchanged | attack |
|---|---|---|---|---|---|---|
| Ray | 0 | 9 of 9 | 8 of 8 | 9 of 9 | 2.0596, yes | whips 3 limbs |
| Plume | 0 | 20 of 20 | 10 of 10 | 20 of 20 | 1.6477, yes | whips 15 limbs (Time: ten arms, five streamers) |
| Lantern | 0 | 10 of 10 | 8 of 8 | 10 of 10 | 1.6477, yes | lunges |
| Ammon | 0 | 10 of 10 | 4 of 4 | 10 of 10 | 1.6477, yes | whips 8 limbs |
| Nettle | 0 | 16 of 16 | 8 of 8 | 16 of 16 | 1.6477, yes | whips 4 limbs |

Every whip limb ends on a tip with no renderer; the attack plays and ends; the prisms sit exactly on the wave and the
turn's terms; each `GrownFauna` carries its spec's numbers (the Plume and the Nettle eat on every side and aim all
round, the Ammon and the Nettle pulse). Amoebius does not draw the spindle shader. **The engine did not build on the
merged trunk** (one error in the trunk's own `UIThemeLive.cs` against the engine's `Shadow` class, nothing to do with
this branch), so these runs used a scratch copy of the engine with that one line changed; the repo's engine was not
touched. That gap is Shombith's to hear of.

**Checked:** every gate; the reference compile (0 errors in changed files); the lab verifier. **NOT checked: the
Unity editor** (the hand tests are in `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "Four more grown creatures").

## Round 10 (2026-11-18): the body answers its own turning

Garrett, after flying the Ray: "the ripples look good when the ray is moving forward. but its rotations just happen
and the fauna movement doesn't match it ... i want the wings to take on chiral movements that match their rotations".

A body that only rotates is a model on a stick. Every grown creature now reads its own angular velocity, in its own
frame, and answers it four ways. The two sides of the body always do mirrored things, and a body flying straight does
none of them.

| answer | what you see | from |
|---|---|---|
| **Stroke** | the OUTSIDE of a turn beats harder, the inside quieter: the body rows itself round | yaw and pitch rate |
| **Twist** | in a roll the hind edges deflect like ailerons, one side up and the other down | roll rate |
| **Lag** | wingtips, sleeves, streamers and tail trail the rotation, swing past once and settle (a spring) | all three |
| **Bank** | the whole body rolls into the turn and levels out when it ends | yaw rate, and speed |

**One formula, three places.** `SpindleGrownSway.hlsl` in the game's shader (compiled and proved:
`verify_spindle_grown_sway.py` T6 to T9), `GrownLimbDriver.AnswerTheTurn` on the CPU (measures the rotation, runs the
spring, hands the numbers to the body's renderers and carries the prisms by the same formula), and this page
(`stepTurn`, and the same terms in its vertex stage). The numbers are `elements.TURN`; an element scales the lag and
the spring (Time quick, Mass heavy, Space drifting); a spec may state its own `"turn"`.

**Tune it here.** The **Body** tab has four multipliers: Lag, Stroke, Twist, Bank. Fly, set them where the Ray feels
alive in a turn, and say the numbers; they become the creature's own.

**Measured on this page** (the Ray, Time form, sticks hard over): a steady yaw of 1.8 rad/s gives a bank of 34
degrees, the inside wing beating 0.45 x and the outside 1.55 x, the tips trailing 0.20 rad; 1.5 s after release
everything is back within 0.03. A roll of 1.9 rad/s deflects the hind edges 0.23 rad at the tip.

**Run in Amoebius** (the game's own code on the prefabs; it does not draw the spindle shader): 600 frames a creature,
0 errors, 0 exceptions; the driver carries 10 skins and 9 rider homes; the six numbers read back from a skin's
property block; a free-swimming Ray's own turns reach 1.0 to 1.4 rad/s and bank it 18 degrees (Time) and 24 (Mass),
the body's roll equal to the driver's bank; held still, all five answers are exactly 0 and the riders sit on the wave
alone; Mass still shields 8 of 8.

**Not modelled:** the turn does not change how the creature FLIES (its path, its turn rate): it is how the body
looks while it does. In the game a Ray's renderers carry a per-renderer property block for this, so they are not
SRP-batched.

## Round 9 (2026-11-17): the Ray taken to completion, and the skill proved on the other four

Garrett: "fix everything and take it all to their natural conclusion so the skill can get the best possible flagship
example both to refer to and develop the necessary skills to reproduce the start to completion process."

**The Ray in Unity now moves as it does here.** Round 8's Ray moved only at its joints. Now:
- **The wave is in the game's spindle shader.** Every mesh vertex carries the sine and cosine parts of its own wave
  (the numbers this page plays), and `SpindleGrownSway.hlsl`, wired into `SpindleGraph` after `SpindleSway`, adds them
  from the platform clock. It is off (0) for every other material, and off is a bit-identical passthrough (the
  shipped file compiled with clang: `Tools/Shaders/verify_spindle_grown_sway.py`). `Docs/ECOSYSTEM.md` 47.8.
- **Prisms ride it** on the CPU (`GrownLimbDriver`), from the same clock and phase. Joints are only what the attack whips.
- **It glides and rolls** under a rider as it does here: `RayFauna` answers a turn at 0.3 and eases speed at 0.9, and
  takes the rider's frame for its up (`IFaunaLeashFrame`, which the Jewel Wasp implements).
- **The leviathan is bigger**: Mass x 1.25, so Space x 2.06 (one number, `K.elements(prisms, mass=1.25)`).
- **A cut body's pieces keep the body's space**: the old shear sway would have torn the tail 2.6 u at its first hinge.
- **The lace runs along each strand** (UV0), as on the shipped braid; it was one stripe.

**The other four creatures have their four forms** (lab only; pick one, then an element):

| creature | Time | Charge | Mass | Space |
|---|---|---|---|---|
| Plume | the comet: five streamers flung out between the plumes | the storm: barbs turned forward, five talons | the leviathan: braces from the cup to the arms | the ghost: five thin lines drifting far out |
| Lantern | the drift: two ribbons from the comb tails | the corona: forward thorns on every comb, two tines | the nave: eight hoops between combs | the veil: four threads with gauze between |
| Ammon | the jet: paired ribbons from each shell | the corona: thorned whorls, two horns | the elder: a hood | the drift: strands and a sleeve from each shell |
| Nettle | the sprite: four flung ribbons | the thornbell: eight forward spears | the abbey: a girdle of hoops, curtains | the veil: four long strands with gossamer |

Each passes the laws, the 5,072 bar (several lightened, x 1.6 at most) and the outline check (`elements.py --check`,
`--silhouette <name>`). **They were made by smaller models following `/fauna-maker` step 6.5, not by hand, and nobody
has judged them.** They are proposals: ride each and say which to keep. They port to Unity by one command each
(`unity_port.py <name> --dry` passes) once the Ray has been opened in the editor.

**The skill was tested by making it do the work** (the point of this round):
- Round 1, four sessions on a smaller model, one creature each, the skill as written. All finished; each reported
  where the skill failed it. Common: nothing said what the outline check measures or which way to move (all four
  found "spread outward" by trial); law failures inside a form did not fail `fauna.py check`; `barbs: False` handed a
  limb back its design's barbs (a bug); nothing said which key replaces what; a heavy body's budget.
- What changed: step 6.5 rewritten (an example function, where to hang, how far to reach, a section on the outline, a
  table from each failure to its fix); `fauna.py check` fails on a form's broken law and prints its fix;
  `elements.py --check <name>`, `--silhouette <name> --form X` with three decimals and the base body's distance; a
  form over the mesh bar lightens itself; the tool refuses a Time form that changes the body, a form that re-routes a
  limb, and a form that strips more than half a limb's barbs (the first Plume had passed its outline by plucking its
  feathers); a form may reach 2.5 x its body at most.
- Round 2, the Plume again with the rewrite: two edit-and-check rounds (19 tool calls became 11), no kit source read,
  feathers kept.
- Round 3, the smallest model, a new creature from "make a seahorse" to four forms: every check passed in about nine
  rounds with no kit source read, **and the body is not a seahorse** (its own verdict, and mine). The no-up law turned
  the one curl into three and nothing in step 1 had made it decide what that should look like. Step 1 now asks. The
  trial body was not kept. What this says: the skill reproduces the PROCESS on a small model; whether the result is
  the animal, and beautiful, still needs the bigger model's eye or a person's.

**The game's own code was run on the four prefabs, in Amoebius** (the engine under `Port/`, which compiles
`Assets/_Scripts` and reads the real assets). It is not Unity and does not run the spindle shader, so it says nothing
about the wave's look. What it did show, 300 to 750 frames an element:
- the engine builds with the changed source; the four prefabs and their 72-byte meshes load at the asset's own counts;
- each element spawns through the spawner's own order and swims, 0 errors, 0 exceptions;
- nine prisms an element, active, sized; **every rider prism sits exactly on seat + riderSin sin t + riderCos cos t**
  on all four (the driver ran and nothing overwrote it);
- RaySpace: root scale 2.0596, girth factor 0.6069, mesh vertex counts identical before and after tuning (not eroded
  twice), plates the law's needles;
- **and one fault nobody had seen: the element armour never landed.** Ray Mass 0 of 8 shielded, Ray Charge only its
  sting danger; then the SHIPPED QuadFish the same (Mass 0 of 4, Charge 0 of 4). `LightFauna` and `Boid` arm the body
  in `Initialize`, before `AssignLineage` rolls the element. Fixed in `Fauna.AssignLineage` (one line); after it, in
  the same harness: QuadFish Mass 4 of 4, Charge 4 of 4; Ray Mass 8 of 8, Charge 9 of 9; Time and Space unchanged.
  **This changes shipped creatures** (`Docs/ECOSYSTEM.md` 65.4; its own entry in the verification checklist).
- Not done there: the Spawn Matrix itself (a fresh profile stops at the sign-in prompts), so the Rays were spawned by
  a throwaway harness calling what the spawner calls. An engine gap noted for Shombith, not changed: its mesh
  importer keeps each UV channel as two floats, so the wave's z would be dropped there (the Ray's wave has none).

**Checked:** every gate in round 8's list, plus `wire_spindle_grown_sway.py --check` / `--self-test`,
`verify_spindle_grown_sway.py`, `wire_spindle_lod.py --check`, `unity_port.py --self-test` (five planted defects).
**NOT checked: the Unity editor.** The shared spindle shader changed: the first hand test is that every other
spindle still draws (`Docs/UNITY_VERIFICATION_CHECKLIST.md`, the Ray, check 0).

## Round 8 (2026-11-17): the Ray's four elements are four creatures

Garrett: "be sure that you create all four elements and follow the rules for doing so. when differentiating by element
really take things to the next level where these four fauna become our flagship fauna ... emotionally provocative
lifeforms of the highest fidelity that define our own unique whimsical style while remaining scalable and performant.
then be sure that all those learnings further upgrade these skills"; "by four fauna i mean each element of ray".

**The four forms** (`specs/ray.py`: `comet`, `storm`, `leviathan`, `ghost`; `elements.py --sheet ray <png>` draws them):

| element | the form | one feeling | what only this form grows | size | vertices | beat |
|---|---|---|---|---|---|---|
| Time | the comet | joy | a streamer from each wingtip, jointed, whipping behind | x 1 | 2,688 | 0.53 Hz |
| Charge | the storm | awe with fear in it | thorns forward on the leading edges, serrated hind edges, a talon at each wingtip, a trident tail | x 1 | 3,650 | 0.44 Hz |
| Mass | the leviathan | reverence | four ribs vaulting each wing, a tail fluke, thick tube wire | x 1 | 4,575 | 0.27 Hz |
| Space | the ghost | longing | a torn sleeve hanging from the outer half of each hind edge; the law's eroded, ribbon wire | x 1.6477 | 2,838 | 0.30 Hz |

**How a form is made: three layers** (`elements.py`).
1. The game's law, untouched: prisms and size (`Fauna.ArmourBody`, `BaseBodyScale`).
2. The element's style, by rule for every grown creature: strands, wire gauge, section, tempo, sparks.
3. The creature's own anatomy for the element: the spec's `forms` block. A form may add limbs and membranes and change
   a limb's wire; it may not touch the prisms or drop a limb of the body's plan (the self-test holds both).

**Three things the rules turned out to need, each measured:**
- **The game's Space erosion tears a jointed body.** It thins each mesh about its own spine; a wing cut into three
  jointed pieces is drawn toward the middle of each piece. `erosion.py` is a port of `SpindleErosion` (pinned to the
  numbers `FaunaElementalFormTests` pins) and measures it: vertices that touched across a hinge end up 6.7 u apart on
  the Ray. That was true of round 7's Ray at Space. Now the Space form is thinned by the same law when it is made
  (each limb's girth by `ErodedGirth`, the wire by 1/1.6477, each prism the law's needle), and its prefab says
  `spindleAuthoredEroded`, a new field on `Fauna` that makes `ErodeSpindle` leave it alone and report the law's girth.
- **The kit shrank Mass.** `K.elements` took the smallest body whose shields clear the heart's swing; for a body whose
  prisms are far from the heart that is under 1 (the Ray: x 0.58, and Space x 0.96). "Let mass have size": Mass is
  never under the base body now (law L8 says so), so the Ray is x 1 at Mass and x 1.6477 at Space. This also moved the
  Nettle, Plume, Lantern and Ammon (lab only).
- **A form can lose its outline.** The first ghost hung a veil along the whole hind edge; it filled the outline in and
  read as the Sparrow hull (0.35, under the 0.41 bar). Hung from the outer half only, as sleeves, it is 0.44.
  `elements.py --silhouette ray`: Time 0.49 (nearest the Manta), Charge 0.45 (Manta), Mass 0.45 (Goby), Space 0.44
  (Sparrow). Between the Ray's own forms: 0.19 to 0.33 (kin; no bar).

**In Unity:** one prefab an element (`Ray`, `RayCharge`, `RayMass`, `RaySpace`), each with its own meshes, the four
configs pointing at their own prefab, four network entries. A limb a form adds rides a moving part (`wires`) or is one
(`limbs` with `parent` and `origin`: the Time streamers hang from the wingtip joints).

**In the lab:** pick Ray, then Time / Charge / Mass / Space under Ride. Each draws its own body at its own size and
tempo; the HUD names the form.

**Checked:** the gates in the list above and the kit's others; the reference compile (0 errors in changed files).
**NOT checked:** the Unity editor (twelve hand tests in `Docs/UNITY_VERIFICATION_CHECKLIST.md`); whether the four
feelings land, which is Garrett's to judge on the page and in the game. **Not modelled in Unity:** the ripple and the
light, so a sleeve, a fluke or a streamer moves only at its joints there.

**Open:** the other four grown creatures have layers 1 and 2 only, and their Mass forms (Charge too on the Lantern
and Nettle) are over the mesh bar (`elements.py`); each needs its own `forms` and a lighter wire before its port.
Mass at x 1 is the law's floor, not a tuned size: a bigger leviathan is one number in `specs/ray.py`'s `elements`
(and Space follows at 1.6477 x).

## Round 7 (2026-11-17): the Ray completed in Unity, and on the Spawn Matrix

Garrett: "take the ray all the way to completion and place it in the spawn matrix".

- **On the Spawn Matrix:** a Ray row with a station for each element (`author_spawn_matrix_roster.py`).
- **Jointed:** each vane is cut into three pieces and the whip into three, each hanging from a joint
  (`specs/ray.py`, the `unity` block). **`GrownLimbDriver`** turns the joints, each a beat behind the one before, so
  the vanes rise and fall in a wave and the whip sways; the beat quickens and deepens with the Ray's speed.
- **Its attack whips:** three limbs under the body (two vanes, the whip), which is what the game's attack looks for.
- **`RayFauna`:** a LightFauna that feeds on the wing. A rider's suction takes what is round its mouth on every side.
- **Checked:** the reference compile reports 0 errors in the files this branch changed; `unity_port.py ray --check`
  (ten mesh assets read back at the spec's triangle count, every prism at its spec position under the body or a
  joint, three attack limbs, the driver and the class on the root); the Spawn Matrix, network, heart and colour gates.
- **NOT checked: the Unity editor.** Ten hand tests are in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.
- **Still different from the lab:** a jointed vane bends at three hinges; it does not ripple across its membrane, and
  no light runs down it. Both need the spindle shader. The slow change of speed and a Codex page are not built.

## Round 6 (2026-11-17): the Ray in Unity, step one

Garrett: "yes start the unity port with the ray".

- **`Tools/Build/fauna_kit/unity_port.py`** writes a grown creature's Unity assets from its spec, and `--check`
  holds them to it. For the Ray: `RayBody.asset` (one native mesh, 2,408 vertices, drawn double-sided),
  `Ray.prefab`, `RayFaunaDataSO.asset`, four `Ray Fauna <Element>.asset` configs, and its entry in the network list.
- **How it is built:** the QuadFish's prefab re-fitted (its components, network wiring and heart kept; its mesh,
  material, scale, fins and swim driver replaced), so the Ray is the shape of body the game already runs: one mesh
  under one Spindle, nine prisms as that Spindle's direct children, the heart at the root.
- **Checked without the editor:** the mesh asset reads back at the spec's counts; every prism reads back at its spec
  position under the Spindle; every guid has an owner; the network identity is unique; the heart-collection and
  colour-trace gates pass; a sheet drawn from the Unity assets themselves shows the Ray (wing, lobes, whip, sting).
  `unity_port.py --self-test` plants a wrong vertex count and an unowned mesh guid; both are caught.
- **NOT checked: anything in the Unity editor.** `Docs/UNITY_VERIFICATION_CHECKLIST.md` has the eight hand tests.
  The first is whether Unity accepts a mesh asset written as text.
- **What the Ray is not yet in Unity:** it spawns nowhere (no cell lists it); its wings do not ripple (the per-vertex
  wave is not in the spindle shader: the body shears as one); it will lunge, not whip (one mesh has no limbs); it
  steers with world up; its glide and feeding on the wing are not written. Each needs C# and is the next step.
- The dossier now reads native mesh assets, so a ported creature can be measured like a shipped one.

## Round 5 (2026-11-17): the method as skills

Garrett, answering round 4's questions: "1. all five. 2. accept them. 3. we need you to turn all of this into skills
so more efficient models can create more fauna. part of that skill is learning how to place prisms, spindles, and
crystals. it needs to be how to make and shape those spindles."

- **Decided: all five grown creatures go to Unity** (Ray, Nettle, Plume, Lantern, Ammon). NOT started: the order of
  work is at the end of `/fauna-maker`.
- **Decided: the Plume's and the Nettle's outlines are accepted.** `silhouette.ACCEPTED` records it, and
  `silhouette.py --check` now exits 0.
- **`/fauna-maker`** (new skill): seven steps from an animal's name to a creature in the lab, with the numbers for
  placing the crystal, the spindles and the prisms, and a table of what to do when something goes wrong.
- **`fauna.py`** (new): `new <name>` writes a working creature from `specs/_template.py`; `check <name>` runs the
  laws, prints where every prism sits against the numbers it must meet, measures the mesh, and prints a FIX for each
  failure; `sheet <name> <png>` draws it.
- **`/spindle` section 2.5**: how to shape a path and a girth, and copyable recipes (an arm, a tendril, a feather, a
  bell rib, a shell, a whip, a wing), with what each sway, glow and barb setting does.
- Checked: the template passes `fauna.py check` as written (955 vertices); a plate planted ahead of the crystal is
  caught with its FIX line (L1 and L3); every kit gate.
- Not checked: the skills have not been followed by another model yet. The first creature made from them by a
  smaller model is the real test, and what it trips on goes into `/fauna-maker`'s last table.

## Round 4 (2026-11-16): further, and spindles from scratch

Garrett: "yes this is a far better direction. now go far in this direction with a few more that really stretch what
you are capable of", and then: "create a whole new skill that can make the spindles from scratch. deconstruct the
current spindles of the fauna bodies ... then remake these bodies with bespoke spindles as another hierarchy of the
design."

### What changed

1. **The `/spindle` skill and `Tools/Build/fauna_kit/spindle.py`.** The shipped spindle meshes taken apart (the braid
   is three strands of a three-sided tube, 225 vertices; the sculpted bodies are ribbons two vertices wide woven into
   nets), a library of eleven designs built from those two parts, the mesh each makes, and a vertex budget.
2. **A new level in the hierarchy:** a creature is limbs, a limb names a spindle design, a design is how its wire is
   made. The Ray and the Nettle were remade with designs.
3. **`organic.py` grew:** barbs (a feather's, a comb's, a tendril's side lines), a limb's sway now ADDS to its
   parent's (a tendril rides its bell), and light that travels down a limb.
4. **The lab:** the travelling light, prisms on grown bodies drawn as light, and a bloom pass (the Wasp tab's last
   slider; 0 is off).
5. **Three new creatures:**
   - **The Plume** (a feather star): ten feathered arms curling back from a small cup, five rising as five fall.
   - **The Lantern** (a comb jelly): a clear woven body lit by the Etherion, eight comb rows with light running down
     them, two long lines.
   - **The Ammon** (a coiled shell): two mirrored spiral shells, light winding into their centres, six feelers.

### Measured

`spindle.py --budget --check` (the mesh each grown body makes; the bar is the Brittlestar's 5,072 vertices):

| creature | limbs | vertices | triangles |
|---|---|---|---|
| Ray | 10 | 2,408 | 4,202 |
| Ammon | 9 | 3,600 | 3,360 |
| Plume | 11 | 4,076 | 3,420 |
| Nettle | 29 | 4,789 | 5,268 |
| Lantern | 19 | 5,006 | 5,240 |

The Nettle as first built in round 3 was 11,508 vertices: the budget refused it, and designs brought it under.

`silhouette.py --check` (bar 0.41): Ray 0.45, Manta 0.45, Lantern 0.43, Ammon 0.43 pass. **The Plume (0.36, nearest
the Urchin hull) and the Nettle (0.40, the Rhino hull) FAIL**, and the command exits 1.

### Checked

`celestial.py --all` (twelve specs) and `--self-test`; `spindle.py --self-test` and `--budget --check`;
`recreate.py --check` (0.00002 u, unchanged); `lab_export.py --check`; `verify_lab.cjs` PASS with the bloom pass on
(no WebGL fault). Read: the Plume, Lantern, Ammon and Nettle in the lab.

### Not done, and what only a person can judge

- **Nothing is in Unity.** `spindle.py --obj` writes limbs as meshes Unity could import; none has been. A grown
  creature needs those assets, a Spindle per limb, and a per-vertex sway in the spindle shader (`/spindle` section 5).
- The vertex budget is not frame time: additive wire, bloom and one mesh a limb are not measured.
- **The prisms still read as boxes** on these bodies, and the red stings are the loudest thing on screen.
- The scorecard was not re-run for the three new creatures.
- Whether they are beautiful: that is the live page, and yours.

### Decisions needed (Garrett)

1. Which of the five grown creatures go to Unity first, if any.
2. The Plume's and the Nettle's outlines: reshape, or accept.
3. What a prism should look like on a grown body.

## Round 3 (2026-11-16): the rules relaxed, and bodies that are grown

Garrett: "keep these. we will test them. but now Relax the fauna rules a bit, so you can get us some fauna that are
more lifelike. these feel like you are using tinker toys, when I want you to be making hyper realistic ethereal
lifeforms in a celestial environment."

### What changed

1. **Kept:** the Manta and round 1's five are in the lab unchanged.
2. **Three laws relaxed** (`/fauna-creation` section 10): a limb may be GROWN (curved, tapered, woven wire, and
   membranes between limbs) instead of a straight braid; a body may be two-fold (flat, two identical faces); wire may
   lead the heart by a stated amount (a bell over the Etherion, lobes round a mouth). Prisms, the sting, mass and the
   heart's rules are as they were.
3. **`organic.py`:** grows limbs along smooth curves and weaves membranes between them. Every vertex carries its
   limb's sway, so the motion is a wave the vertex stage plays, not keyed limbs.
4. **The lab draws grown wire as light:** filaments add where they cross, membranes are a faint veil, prisms ride
   their limb's wave.
5. **Two grown creatures:**
   - **The Ray**: one pair of woven wings rippling from shoulder to tip and from leading edge to hind edge, two lobes
     curling forward round the Etherion, a whip. 77 u long, 68 u across. Rides as the Manta does (a glide, feeding on
     the wing).
   - **The Nettle**: a wide woven bell over the Etherion, which shows through it; eight tendrils from the rim, each
     ending in a sting; four frilled arms beneath. It pulses, and it eats and strikes all round.

### Measured

**The silhouette measure was wrong twice more, and these numbers replace round 2's table.** The Ray first read 0.03
from the Brittlestar: matching each view at its own best pose calls any two flat bodies alike, because edge-on both
are a line. The three views of ONE pose are now compared together, and pooled so a view counts by how much outline it
holds. `python3 Tools/Build/fauna_kit/silhouette.py --check`:

| | nearest look-alike | distance |
|---|---|---|
| shipped bodies (28 hulls, 7 creatures) | each other | 0.20 to 0.52, median 0.36; the bar (upper quartile) is **0.41** |
| **Ray** | the Manta | **0.44** (passes) |
| **Manta** | the Ray | **0.44** (passes) |
| **Nettle** | the Rhino hull | **0.39 (FAILS by 0.02)** |
| archived: Marlin, Basker, Medusa, Nautilus, Teredo | | 0.36, 0.43, 0.43, 0.39, 0.26 |

- The Nettle began 0.24 from the Clawfish (a bulb with a train). Widening the bell into a parasol took it to 0.39; a
  longer train made it worse (0.37) and was undone. It is in the lab as it is, flagged here: the gate is red for it.
- Scorecard (same games): Ray duel 14, brawl 3.8, siege 69.5 s, graze 88, sprint 28.7 s, slalom 33.5 s. The Nettle
  was scored before its bell was widened (0, 6, 28.4 s, 170, 56.7 s, 54.9 s) and not again. Neither wins a column;
  neither was built for one.

### Checked

`celestial.py --all` (nine specs pass the relaxed laws) and `--self-test`; `recreate.py --check` (0.00002 u,
unchanged); `lab_export.py --check`; `verify_lab.cjs` PASS; `silhouette.py --self-test`. Read: the Ray mid-roll and
the first Nettle in the lab. `silhouette.py --check` exits 1 (the Nettle).

### What only a person can judge, and what is not done

- Whether these are lifelike enough. The lab is lines and a veil in stand-in colours: no shading, no bloom, no depth.
- **Nothing here can go into the game yet.** A grown body needs a mesh writer and a per-vertex sway in the spindle
  shader (`/fauna-creation` section 10). The Space erosion of grown wire is not designed.
- The prisms on a grown body are still boxes, and read as boxes.

### Decisions needed (Garrett)

1. **Is this the direction?** If yes, the next round is the route into Unity for one grown creature.
2. **The Nettle's outline:** accept 0.39, or reshape it further.
3. The relaxed laws as written (section 10): two-fold bodies, a lead of a quarter of the length, grown wire.

## Round 2 (2026-11-16): the Manta, and a silhouette of its own

Garrett: "these seem like variations on what we have ... take inspirations from the shark, brittlestar, and worm by
comparing them to their real counterparts ... give us a manta fauna but really try to build something that belongs in
this world and would be called a manta for its hypnotic resemblance, but is of course not the real thing or the
vessel. the fauna and vessels need to have unique silhouettes so they are all distinguished."

### What changed

1. **Round 1's five are archived.** They were one body plan (a spine, radial limbs, a tail sting: the Bee's) and a
   bare spoke star from ahead. They stay in the lab under "Round 1 archive" so their rides can still be compared.
2. **The study** (`/fauna-creation` section 9): what the real clade, the fauna and the vessel each take from the
   names Brittlestar, Shark, Worm and Manta, and the method that follows from it (name the clade's signature shapes
   and motion, take what the vessel did not, re-derive each under the laws, choose a body PLAN and not a limb count).
3. **A silhouette gate** (`Tools/Build/fauna_kit/silhouette.py`, law L12). Every vessel hull (28) and every creature,
   flattened to an outline from the side and from ahead, compared at every roll, nose to tail and along each axis.
   The bar is measured from the fleet each run: a new species must stand further from everything than three in four
   shipped bodies stand from their nearest look-alike.
4. **Limbs that beat.** A spec's spindle can carry a `beat` (a rotation about its root, with a phase), and the lab
   plays it. The Manta's wingbeat is a wave from shoulder to tip; opposite wings mirror, and the second pair runs a
   quarter beat behind the first.
5. **The Manta** (`specs/manta.py`, all twelve laws pass): four rib-fan wings a quarter turn apart (a swept spar of
   three braids, four ribs, a hem closing the hind edge, three thin plates a wing), a lobe curled round the Etherion
   between each pair, a three-braid whip carrying the sting. 57 u long, 64 u across. For a rider it glides (slow to
   gain and lose speed) and feeds on the wing: holding RT eats what passes between its lobes with no wait.

### Measured (SUPERSEDED by round 3: the measure was corrected twice after this table)

`python3 Tools/Build/fauna_kit/silhouette.py --check` (0 = the same outline, 1 = nothing shared):

| | nearest look-alike | distance |
|---|---|---|
| shipped bodies (28 hulls, 7 creatures) | each other | 0.10 to 0.46, median 0.25; the bar (upper quartile) is **0.30** |
| **Manta** (new) | the Honeyguide hull | **0.42** (passes); 0.53 from the Manta hull |
| Brittlestar fauna against the Brittle Star hull | | 0.53 |
| Marlin (archived) | the Thresher hull | 0.31 |
| Basker (archived) | the Rhino hull | 0.43 |
| Medusa (archived) | the Grizzly hull | 0.32 |
| Nautilus (archived) | the Manta | 0.29 |
| Teredo (archived) | the Angler hull | 0.19 |

- The closest shipped pairs are hulls: several sit under 0.2 of each other. That is a finding about the fleet, not
  about fauna, and it is left for whoever owns those hulls.
- The measure agrees with "variations" for the Teredo and the Nautilus, is lukewarm on the Marlin and the Medusa,
  and disagrees on the Basker (0.43). It sees outlines, not body plans: whether the Basker's body comes back is
  Garrett's call.

The Manta on the scorecard (same games as round 1): duel 11, brawl 4, siege 59.5 s, graze 80.4, sprint 30.5 s,
slalom 34.7 s; a rookie: 3.6, 1.2, 116 s, 65.4, 43.3 s, 39.6 s. It wins no column. Feeding on the wing eats little
in the lab's sparse field (80 prisms against the QuadFish's 456): its meal is a line, and the lab has no trail to
fly down. It was built for its shape and its motion this round, not for a column.

### Checked

- `celestial.py --all` (seven specs celestial) and `--self-test`; `recreate.py --check` (0.00002 u, unchanged);
  `lab_export.py --check`; `verify_lab.cjs` PASS; `silhouette.py --self-test`.
- Read: the Manta's three-view sheet (a diamond with lobes and a whip from the side and from above, a cross with
  four short lobes from ahead), the silhouette sheet of all 41 bodies, and the Manta in the lab mid-turn.

### Found

1. **My first silhouette measure was wrong, and its own control said so.** Scaling each view to fill the grid made a
   dart seen end-on read as a disc. One scale per body fixed it, and several distances moved (the Marlin and the Bee
   went from the closest pair in the game to unremarkable).
2. A hull's travel axis is not always z in its model file, so every axis is tried.

### What only a person can judge

Whether it is hypnotic. The lab draws wires as lines in stand-in colours; the wingbeat is there, the game's look is
not. Nothing is in Unity.

### Decisions needed (Garrett)

1. **Is the four-winged Manta the right reading of "no up"?** Two flat wings with identical faces would be closer to
   the animal and closer to the Manta hull's outline; law L6 asks for three-fold or more, so this one is a cross.
2. **Which clade next** (`/fauna-creation` section 9 lists eight body plans the game does not have).
3. Whether any round 1 body comes back, and round 1's open decisions below.

## Round 1 (2026-11-15)

### What was built

1. **The kit learned the creatures the game already has.**
   - `fbx_model.py` reads a model file as Unity imports it (file scale, handedness, a Z-up file's root turn), and
     `prefab_read.py` flattens a prefab with its nested prefab and model instances. Two things the skills said could
     not be done without the editor are now done: a model's MESH fileID is `xxHash64("Type:Mesh-><name>0")`
     (reproduces two shipped ids), and a prism parented to a bone INSIDE a model instance is placed through the rig's
     constraints, which name the bones (the Brittlestar's ten prisms).
   - `dossier.py` measures the seven creatures a wasp can possess (Tadpole, QuadFish, Clawfish, Shark, Brittlestar,
     Bee, Worm Colony): wires, prisms, heart, the limbs the attack whips (the game's own `FaunaAttackDriver.Scan`
     rule on the measured tree), and the numbers a possession reads.
2. **The kit recreates them, and measures the difference** (`recreate.py`). Each creature's body is built from a spec
   by `body.from_spec`, the function a new species goes through, and held against the prefab measured again.
3. **A new law, L11: what a rider gets.** A spec states its top speed, mouth reach and attack, and the attack must
   be one the body can play (the game whips a body with three limb chains under one hub, and lunges any other).
4. **Five new creatures**, as celestial specs (all ten earlier laws and L11 pass): Marlin, Basker, Medusa, Nautilus,
   Teredo. Each brings one move of its own to the same four controls.
5. **The lab.** Ride all twelve with the wasp's shipped numbers (read from `JewelWaspConfig.asset`), in any of the
   four element forms, at a rival vessel (still, looping, evading or attacking), an Ark (108 sockets of its real
   kinds, regrowing one every 2 s) and a prism cluster. Leave the host with A and sting another. A headless
   scorecard rides every creature with an input-only pilot, and a Feedback tab records a rating, tags and a note per
   creature in the shared decision log.

### Measured: the recreation

`python3 Tools/Build/fauna_kit/recreate.py --check` (largest difference between the spec's body and the shipped
prefab, world units at root scale 1; tolerance 0.002):

| Creature | How | prisms | wires | heart | attack limbs | numbers |
|---|---|---|---|---|---|---|
| Tadpole | transcribed | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 |
| QuadFish | transcribed | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 |
| Clawfish | transcribed | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 |
| Shark | transcribed | 0.00000 | 0.00002 | 0.00000 | 0.00000 | 0.00000 |
| Brittlestar | transcribed | 0.00000 | 0.00001 | 0.00000 | 0.00000 | 0.00000 |
| Bee | **rebuilt from rules** | 0.00000 | 0.00002 | 0.00000 | 0.00000 | 0.00000 |
| Worm Colony (head, body, tail) | transcribed | 0.00000 | 0.00001 | 0.00000 | 0.00000 | 0.00000 |

What this does and does not prove:
- **The Bee is the real test.** Its spec is the generative language (braids from a point to a point, prisms by rule),
  and the body rebuilt from those rules matches the shipped prefab to 0.00002 u, wires and attack limbs included.
- **The other six are transcriptions.** Their spec states the shipped meshes by reference and the prisms, heart and
  limbs by pose. The table proves the kit's language can state them and that nothing is lost between a spec and a
  body. It does not prove the kit can generate a Shark from rules: their bodies are sculpted models.
- The first run of this table was not zero. It found a wrong limb match (several limbs share a root joint), a wrong
  attack-limb joint on the Bee (the game's last joint is the braid's own transform, not the limb's tip), and a
  non-unit quaternion on the QuadFish's sheared fins that made identical boxes read 0.015 apart (a metric bug).
- `recreate.py --self-test` plants nine drifts (a tooth moved 0.02, a fin resized, a kind changed, a model shifted,
  a heart moved, a joint moved, a speed changed, a Bee vane and rib moved in the generative spec): all nine measured.

`python3 Tools/Build/fauna_kit/celestial.py --shipped` lists the laws each shipped body breaks (the redesign list of
`/fauna-creation` section 7.1). Every one but the Bee steers with world up; the QuadFish, Clawfish, Shark,
Brittlestar and Worm wear sculpted models (L2); the Tadpole has one health prism and no stinger.

### Measured: the scorecard

`window.__lab.runBatch()` on the page (the Scorecard tab). An input-only pilot, seeds 1-5 (each starts the host up to
30 u off its mark), every creature at scale 1 and its own base speed, the wasp at element level 0.

| Creature | duel (strikes) | brawl (strikes) | siege (s, low) | graze (prisms) | sprint (s, low) | slalom (s, low) |
|---|---|---|---|---|---|---|
| Tadpole | 0 | 1 | 21.91 | 213.6 | 60 | 61.17 |
| QuadFish | 0 | 0 | **7.37** | 456.2 | 34.17 | 34.62 |
| Clawfish | 11 | 4 | 10.45 | 364.6 | 29.76 | 30.94 |
| Shark | 12.8 | 4 | 29.29 | 146.2 | 27.13 | 28.77 |
| Brittlestar | 0 | 4.4 | 13.69 | 331.8 | 38.4 | 38.22 |
| Bee | 0 | 4 | 80.81 | 52 | 36.88 | 36.92 |
| Worm Colony | 0 | 5 | 12.7 | 346.4 | 36.47 | 35.95 |
| Marlin (new, for sprint) | **17.2** | 4.4 | 120 | 17.2 | **20.26** | **27.19** |
| Basker (new, for graze) | 0 | 5 | 8.56 | **649** | 56.96 | 56.68 |
| Medusa (new, for siege) | 0 | 6 | 8.47 | 474 | 39.54 | 40.05 |
| Nautilus (new, for slalom) | 15.8 | 7.6 | 82.95 | 59.6 | 25.48 | 27.68 |
| Teredo (new, for brawl) | 0 | **12** | 42.26 | 123 | 31.82 | 34.02 |
| Control: RT never pressed | 0 | 0 | 120 | 0 | 60 | 61.9 |

The games: **duel**, strikes in 60 s on a vessel that turns away at 44 u/s; **brawl**, strikes in 60 s on a vessel
strafing the host at 80 u/s from outside the shipped strike reach; **siege**, seconds to strip the Ark from 108
sockets to 30; **graze**, prisms eaten in 30 s from a field of 700; **sprint**, seconds to the first strike on a still
vessel 1500 u away; **slalom**, seconds through ten tight gates.

Reading it:
- **Three new creatures win their column clearly:** the Marlin (sprint 20.3 s against the next 25.5), the Basker
  (graze 649 against 474) and the Teredo (brawl 12 against 7.6).
- **Two do not.** The Nautilus ties the Marlin in the slalom (27.68 against 27.19; the five seeds spread 0.8 and
  1.9 s, so that is no difference). The Medusa ties the shipped QuadFish and the Basker at the Ark (8.47, 7.37, 8.56;
  spreads 1.4 to 3.2 s). Neither earned its place on numbers.
- **The shipped creatures are not equal hosts.** Five of seven cannot land one strike on a vessel that turns away at
  44 u/s (at wasp Time level 0 they swim 22 to 42 u/s). The QuadFish is the best shipped eater (mouth 81 u).
- **A rookie pilot** (the second button) loses most on the Nautilus (brawl 7.6 to 0.6, siege never) and the Shark;
  the Basker barely changes (649 to 648.6): it is the forgiving host.
- Noise: the vessel and slalom games moved 0 to 4 across seeds, graze about 30 to 70 prisms.

### Checked

- `node .claude/skills/labmaker/verify_lab.cjs Docs/Studios/FaunaLab.html`: PASS (no console or WebGL error, no page
  scroll on desktop, no sideways scroll on a phone, the hook, every SPEC key in SHIPPED and in range, the manual
  clock, the batch byte-identical twice and across two page loads). The stage is WebGL, so its blank check is the
  screenshots, which were read: a Shark from behind, a Medusa eating the Ark, a Basker inside the cluster.
- `celestial.py --all` (six specs celestial), `--self-test` (every law but L4 and L10 catches a planted defect, L11 three),
  `dossier.py --self-test`, `prefab_read.py --self-test` (51 stripped documents obey source XOR instance),
  `recreate.py --check` and `--self-test`, `lab_export.py --check` (the page's data block is what the kit exports),
  `author_bee_assets.py --check` (the Bee's spec gained a possession block; its assets still match).
- `bash .claude/skills/ship/gates.sh`: 111 checks ok; two fail in files this round did not touch
  (`doc_summaries` on `SwitchbackBlastRunTests.cs:580`, and `colour_grade.json` stale), and the reference compile
  was skipped (no .NET SDK in this container; no C# changed).
- The shared decision log: `ArtifactData list decisions` on the published page reads back (empty). Pressing Save in
  the viewer was not exercised.

### Found

1. **The shipped host camera sits inside a big host.** The stand-back is `hostCameraBase + PossessionBodyRadius x
   hostCameraBodies`, and the body radius is `max(2, the root's scale)`, which is the SCALE and not the size: 2 for
   a Shark that is 56 u long, so the camera stands 42 u behind its heart, inside its tail. The lab's camera stands
   back at least 1.6 body lengths (the Wasp tab's last slider; 0 is the game's formula). Not seen in the Unity
   editor: it is read from `Fauna.Possession.cs` and `JewelWaspExecutor.cs`. **Decision needed (Garrett):** whether
   `PossessionBodyRadius` should be the body's measured reach.
2. **The same radius is the strike's reach.** A strike lands within `attackReach 22 + body radius`, so every
   creature that is not a worm reaches 24 u whatever its size. A Brittlestar's arms span 42 u from its hub and its
   whip animates them, but the hit is still 24 u from its root.
3. **Holding RT wastes attacks.** RT attacks at a vessel within three reaches (72 u), the strike can land only from
   0.21 s to 0.6 s later and only within one reach, and the recharge is spent on the press. A pilot who holds RT
   (the rookie) attacks too early every time. The scorecard's skilled pilot presses when the gap will have closed.
4. **Three seeds were one run three times** in the vessel and slalom games until the host's start was seeded.
5. The first scorecard's Siege and Graze columns sat at a lab limit for nearly every creature (the whole cluster
   eaten, the Ark stripped as fast as it regrew). Each game now pins its own conditions and none saturates.
6. A stand-in vessel that chases a slow host orbits it at its own turn radius and never comes inside reach. It now
   flies committed passes.

### What this lab does not model

Listed on the page's About tab: the game's look, a real rival hull and its petals, the Ark's model, course and danger
contact, collisions, starvation and the stomach, a LightFauna's mouth growing with its girth, the murmuration,
multiplayer. The new creatures' own moves and every `turn_rate` are proposals: nothing in the game has them.

### Decisions needed (Garrett)

1. **Which new creatures are worth another round**, from riding them (the Feedback tab).
2. **May a new limb wear a shipped limb mesh** (a Brittlestar arm, a Shark vane) as well as the braid? L2 says braid
   only, so the five new bodies are plain beside the sculpted ones. Reusing shipped limb meshes as a parts library is
   the cheapest way to raise their look; it is a change to L2 and so it is yours.
3. **The body radius** (Found 1 and 2).
4. **Which shipped creature to redesign first** under the celestial laws (`celestial.py --shipped`).

### Next round (proposed)

- Apply the feedback log to the specs (`ArtifactData list decisions` at the start of the round).
- The murmuration as a host. A possessed plant (the wasp's LT).
- Build the kept creatures in Unity with `fauna_kit/build.py`, and their own moves as species overrides
  (`PlayPossessionAttack`, `PossessedSuction`), after a `who_works_where` look and a design brief each.
