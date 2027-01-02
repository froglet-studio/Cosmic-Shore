---
name: shapeshifter
description: Work on the SHAPESHIFTERS in the Unity game - the fauna whose body is, at any moment, one body of the fauna ladder or on its way to another (drift, step down when a prism dies, step up when it eats, convert to a real species), the kaiju colony that circles a cell, and the Shapeshifters cell in the Cell Selector. Loads where every part lives (the library, the three prefabs, the classes, the cell generator), the rules a change must keep, the tuning knobs, the gates and the hand tests. Use on "/shapeshifter", "the shapeshifters", "the shapeshifter cell", "the kaiju", "make shapeshifters do X", "why does a shapeshifter look / not change / not grow", "convert a shapeshifter", "restore a species", or before editing Assets/_Scripts/Controller/Environment/FloraAndFauna/Shapeshifter/**, Tools/Build/author_shapeshifter_cell.py or Tools/Build/shapeshifter_harness/**. When a fauna was ADDED or RESHAPED, use /shapeshifter-sync instead. For the system rules load /ecology and /fauna first.
---

# Shapeshifters in the game

Garrett, 2026-12-12: the fauna ladder and the mesh genomes "hybridized into a single robust solution that becomes a
special class of shapeshifting fauna", then "lets get it fully fleshed out and into cosmic shore ... a new cell in the
cell selector that is 100% shapeshifters including a random kaiju the swims around the cell".

Record: `Docs/Studios/SHAPESHIFTERS.md` (the design, what was measured, what is the owner's to decide; section 12 is
the game). Lab page: https://claude.ai/artifact/PxRMdiMBCvCnuEeByNbL3D. **Run `/ecology` and `/fauna` first**: their
invariants are locked and this skill assumes them.

**Nothing here has been seen in the Unity editor until `Docs/UNITY_VERIFICATION_CHECKLIST.md` says so.** Say that in
every hand-back, and add what your change needs a person to look at.

## 1. What a shapeshifter is, in the game's terms

One crystal (a heart), one to twenty prisms, and a SKIN: a mesh of 16 ribbons and 16 three-sided tubes (2,880
vertices) decoded from a GENOME of 1,567 numbers. Every body of the fauna ladder is one genome in the same
correspondence, so a straight walk between two genomes (the turning line) is a body the whole way.

| move | what triggers it | where |
|---|---|---|
| drift | after its rest it changes toward the body of its count it has been longest away from (a tour of every body of the count) | `ShapeshifterTour`, `LateUpdate` |
| step down | a prism of its body was destroyed: it becomes the body with that many prisms | `OnBodyPrismExploded`, then `LateUpdate` |
| step up | it ate 16 volume of trail: it grows a prism at its heart and becomes the body one rung up | `OnFed`, `Grow` |
| convert | a player's vessel carrying the `shapeshifter-fix` artifact stays within 60 u for 2.5 s while it rests on a real species' form (match 0.9+): `TryConvert()`; the heart passes into the species, none drops (3B) | `ShapeshifterFixer` |
| starve | 45 s without a meal sheds one prism as a skeleton (never the last); it steps down | `ShapeshifterFauna.Starve` |
| mint | every 64 volume eaten mints a crystal (merged mass mints nothing) | `OnFed` |
| merge / split | like-sized school company over 1.5 x its size's company: devour a like-sized neighbour (heart drops lime); under 0.5 x with a minted crystal: half its prisms become a new shapeshifter | `ShapeshifterKin`, `TryMerge`, `TrySplit` |
| converge, merge into a colony | a crowded one first counts the crystals (tokens: element x domain) within `gatherReach`; if they hold a colony's recipe the nearest who hold it swim together `convergeSeconds`, then merge into the largest colony they hold (used hearts pass in) | `TryConverge`, `MergeIntoColony`, `ShapeshifterRecipes` |

A change is never interrupted. What happens during one waits until the body next rests.

A KAIJU is a colony: a heartless anchor (`ShapeshifterColony`) and 50 to 100 members (`ShapeshifterMember`), each a
lifeform with its own heart and a body that is one colony PART. It circles the cell outside the membrane. When a
member dies the rest close ranks: with the recipe table (`ShapeshifterRecipes.bytes`, every station one crystal of one
element and one domain) the body is the largest count of its colony its members still hold, else the largest colony
they make, and members with no station go free as shapeshifters. A colony a SWARM merged into (`Prepare`) is born
where the swarm met: Big and Giant circle inside the cell and take in the free shapeshifter their next count needs; a
Kaiju spirals out and leaves with every crystal. A Giant carries a sealed omni crystal, a Kaiju a little cell round
one (freed when it dies). The Volvox (`@buds`) ripens at its full count and becomes two. Docs: SHAPESHIFTERS.md s13.

## 2. Where everything is

| what | where | made by |
|---|---|---|
| every form's genome | `Tools/Build/fauna_kit/shapeshifter/corpus/*.npz` | `corpus.py` (the lab's fits) |
| the game's library | `Assets/_SO_Assets/Shapeshifters/ShapeshifterLibrary.bytes` | `unity_export.py` |
| the shared asset (library + prism + species table) | `Assets/_SO_Assets/Shapeshifters/Shapeshifter Shapes.asset` | `author_shapeshifter_cell.py` |
| prefabs | `Assets/_Prefabs/FloraAndFauna/Shapeshifter.prefab`, `ShapeshifterMember.prefab`, `ShapeshifterColony.prefab` | `author_shapeshifter_cell.py` (from the QuadFish donor) |
| configs | `Assets/_SO_Assets/Lifeforms/Shapeshifter Fauna <Element>.asset`, `Shapeshifter Kaiju Fauna.asset` | same |
| the cell | `Assets/_SO_Assets/Cell Configs/Shapeshifter Cell/` and Menu_Main's `Cell.CellConfigs` | same |
| code | `Assets/_Scripts/Controller/Environment/FloraAndFauna/Shapeshifter/` | by hand |
| the lab-against-game proof | `Tools/Build/shapeshifter_harness/` | `run.sh` |
| edit-mode tests | `Assets/_Scripts/Tests/Editor/ShapeshifterTests.cs` | by hand |

**Every asset is generated. Never edit one by hand**: change the generator and run it, or `--check` fails on the next
session. The library's binary layout is in `unity_export.py`'s header; `ShapeshifterLibrary.cs` is its only reader.

The classes, and which may use Unity (`Shapeshifter/*.cs` is the full list):

| class | Unity? | job |
|---|---|---|
| `ShapeshifterLibrary` | no | reads the library; `BodyOfCount`, `Distance`, `ColonyAt`, `Form.ElementScale` |
| `ShapeshifterGenome` | no | `Decode` (genome to skin), `Shift` (the turning line), `PaceSeconds` |
| `ShapeshifterColonyPose` | no | a member's place in its colony at a time; a colony's extent |
| `ShapeshifterOrbit` | no | bends a colony round a circle; `RadiusFor` keeps it outside the membrane; `Through` (a merged colony, bar B19) |
| `ShapeshifterSeats` | no | six seats inside a cell on three crossing circles, and which team each wears (B29) |
| `ShapeshifterSerpent` | no | a serpent colony's path (the dragon): circle + swell + its own S, every member on the head's trail |
| `ShapeshifterSchool` | no | how free shapeshifters swim together by size: room, company, speed and agility (`Steer`, `MannerOf`) |
| `ShapeshifterRecipes` | no | every colony station's crystal (element x domain); `Converge`, `Split`, `Holds` (twin of `ladder/recipes.py`, bar B18) |
| `ShapeshifterMurmuration` | no | the swarm that takes a colony's shape before it merges (bars B21, B22, B27); its baked bank is `/shapeshifter-sync`'s |
| `ShapeshifterEcology`, `ShapeshifterGrowth` | no | graze, split, merge and break to the cell's food (B23); a merged colony grows into its size by eating (B26) |
| `ShapeshifterRagdoll` | no | how a skin follows its own turning: a hand-made drag chain, stiffness 0.5 (B20; `/fauna-motion` section 3.5) |
| `ShapeshifterMimic` | yes | runs the murmuration for a converging crowd |
| `ShapeshifterLibraryAsset` | yes | the ScriptableObject: parse once, shared meshes per form, a decode budget a frame, the species table |
| `ShapeshifterBody` | yes | one body: its prisms, `Begin` / `Tick` / `Finish` of a change, seats |
| `ShapeshifterFauna` | yes | the free shapeshifter (a `LightFauna`) |
| `ShapeshifterMember` | yes | one colony member (a `Fauna` with its own heart) |
| `ShapeshifterColony` | yes | the anchor: births, the orbit (or a serpent's path), closing ranks, growing, budding, leaving, omni hearts |

The pure classes are compiled as they ship by the harness and held to the lab's Python. **Keep them free of any
Unity type**, or the proof is lost.

## 3. Rules a change must keep

1. **A body matches its prism count.** At rest, a body whose form has a different count from its live prisms changes
   to `BodyOfCount`. Do not add a state that holds a mismatched body.
2. **It dies when its whole body is lost**, as every fauna does (`base.OnBodyPrismExploded`). Nothing survives on
   its skin alone.
3. **Nothing pops.** A new prism is born at the heart and rides to its seat; a surplus prism is left as a skeleton
   (`LeaveAsSkeleton`), never destroyed; a size change eases with the skin. A change's duration is the largest of the
   floor, the library's pace for that line, and the size pace (`ShapeshifterFauna.ChangeSeconds`).
4. **The root is scaled uniformly, and the heart is re-sized after every scale step** (`ApplyElementScale` then
   `ApplyHeartSize`). The heart is one world size (3.55) whatever the body does.
5. **Each form is its species' own size in its element** (`Form.ElementScale`: the kit's `K.elements`, or a shipped
   species' `BaseBodyScale`). The shapeshifter configs state NO body scale. Do not add one: it would fight the form's.
6. **Prisms are direct children of the body's Spindle** (they sway with it), and nothing is parented under a prism.
7. **A sting seat's prism is dangerous, not shielded**: `Size()` drops a Mass shield before `MakeDangerous`.
8. **A colony root is heartless; every member carries its own heart** and drops it when it dies.
9. **Free shapeshifters do not breed and do not starve** (`FeedsPerOffspring 0`, `starvationSeconds 0`): their cell
   grows no food. They grow by eating trail. If you put shapeshifters in a cell WITH flora, decide both again with
   `/ecology`, and say so. Shifting Sea (`author_showcase_cell.py`, SHAPESHIFTERS.md s14) is that cell: there the
   ecology (`ShapeshifterEcology`) splits, merges and breaks them to the food, and both stay off.
10. **Networked on the fauna stream** (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S4, protocol 53). The host decides
    every drift, step down, step up and convert, and every closing of ranks, as alone; each decision is published
    (`ShapeshifterFormState` on channel 16, `KaijuTopologyState` on 17, which since protocol 55 also names the members that left alive, so a new colony behaviour that removes a member must add its id to `_left` or a guest shows a death, and since 56 a merged colony's growth into its size (shown, paid for, born at), and since 61 the jousted members the body carries, at their stations with `CarriedBit`; a new config a cell or tool writes must opt in, `Tools/Build/ecology_opt_in.py` holds it) and a puppet applies it through the SAME
    code (`ApplyChange`, `AddGrownPrism`, `MoveSlot`). A new decision site must publish, and must not run on a puppet
    (`ShapeshifterFormReplica.MayDecide`, `IsSimAuthority`). A new serialized state of the body that a guest must see
    goes into the payload (and its round-trip test) or it is invisible to guests. Members are never streamed alone:
    their prism losses ride the colony's id (`ColonyMemberPrism`).
11. **The kaiju is not the cell's mass.** It swims outside the membrane, so `Cell.LiveVolume` does not count it. If
    you bring it inside, the ladder must be authored again (a kaiju is millions of volume).

## 4. The knobs (all serialized; all written by the generator)

| knob | where | shipped |
|---|---|---|
| how many of each element | `FREE_EACH` in `author_shapeshifter_cell.py` | 6 |
| newborn prism count | `Shapeshifter.prefab` `bornWithPrisms` | 1 to 20 |
| rest between drifts | `restSeconds` | 20 to 47 s |
| how each size schools | `ShapeshifterSchool.Small` / `Large` (code, not serialized) | school 1.4x reach apart, company 10, speed x1.2; pod 2.2x, company 2, speed x0.7 |
| floor under any change | `leastChangeSeconds` | 0.8 s (member 1.5 s) |
| food for one prism | `growthVolume` | 16 |
| kaiju crystals at birth | `ShapeshifterColony.prefab` `bornWithCrystals` (`KAIJU_CRYSTALS`) | 50 to 100 |
| how far outside the membrane | `orbitClearance` (`ORBIT_CLEARANCE`) | 1.15 |
| kaiju speed, tilt | `swimSpeed`, `orbitTiltDegrees` | 90 u/s, 10 to 35 degrees |
| closing ranks | `closeRanksSeconds` | 6 s |
| decodes a frame, all shapeshifters together | `Shapeshifter Shapes.asset` `decodesAFrame` | 8 |

To change one: edit the constant or the field list in `author_shapeshifter_cell.py`, run it, run `--check`.
A new serialized field must be added to the generator's prefab fields, or `--check` reports it as not authored.

**The cell's ladder is derived, not typed.** A shapeshifter's volume is a state, so the generator draws the cell's
standing volume 20,000 times as the game would and sets the baseline at the level it stays under 99 times in 100,
plus the freestyle trail deltas. Changing `FREE_EACH`, a form's size or the newborn range moves it: read the table
the generator prints, and report the collider line with it.

## 4.5 The school (Garrett, 2026-12-13)

"Have groups of them have their own swarm dynamics so they know their size and follow appropriate swarm dynamics. I
was seeing big ones shove into each other too much." The flock tick (`LightFauna.UpdateBehavior`) runs every 2 s and
its prism separation does not know a body's size, so 24 bodies seeking one crystal piled up (harness B12: big bodies
touching 84% of the time). Now every frame `LightFauna.SwimThisFrame` lets `ShapeshifterFauna` bend the tick's velocity
(its intent) with `ShapeshifterSchool.Steer`: each body reads its own reach (`Form.Reach` x element size, eased through
a change), keeps the larger body's room from every other (surface to surface, more from a body unlike its size; the
smaller gives way), schools with its nearest like-sized company, and swims and turns at its size's speed and agility.
A hover to eat is never forced to swim; possession, the leash and the wither bypass the school. Bar B12 swims the
cell's 24 with and without it. Tune `Small` / `Large` and run the harness; B12 must stay green.

## 4.6 The serpent (Garrett, 2026-12-13)

A wingless eastern dragon should travel "in a 3d hierarchical sinusoidal pattern", its motion locked to its geometry
"so the dragon traces through its own path". A colony whose `MOTION` has a `path` block (only `dragon.py`) is a
SERPENT: `unity_export.py` draws its stations STRAIGHT (`serpent.straighten`: z = -distance along the spine, x and y
and facing in the spine's frame) and fits its S per crystal count (`serpent.fit_shape`); the game's
`ShapeshifterSerpent` swims the head along circle + swell + that S and places every member at its arc length behind
the head (B16 holds the C# to `serpent.py`; B17: a member is on the head's trail within 0.01 u, a new S starts at the
head without moving anything behind it, no lap enters the membrane's clearance). A serpent's orbit only widens, never
shrinks (a shrinking circle would move the path under the body). Do not put the S back into a serpent's stations, and
do not add a dance wave to its spine: either fights the path.

## 4.7 Life in a cell with flora (Shifting Sea, 2026-12-18; `SHAPESHIFTERS.md` section 14)

- The ecology runs ONLY in a cell whose spawn profile has flora. Merging is the lever that holds the number of bodies at the
  food; a body stops growing when grazing passes what the plants regrow. A cell author adds flora first, shapeshifters second.
- A crowd merges into the form whose PRISMS it fits best (B25), a Big one needs six bodies, a merged colony is born
  small and eats its way to size (B26). Spare crystals drop as lime; spare prisms are shed as a skeleton (B28, off by default).
- Kaiju may be "rare and special, as long as it happens" (Garrett): do not raise their rate to show them off.

## 5. Colliders (the hard gate)

Hearts are always on: two colliders each, 248 at 24 free shapeshifters and a 100-crystal kaiju. Prism colliders are
live only within 200 u of a vessel or a shot (`PrismColliderLodManager`), so the kaiju's 1,500 or so prisms are not
all colliders: the generator prints the most prisms of each kaiju inside one such bubble and fails over 1,200. With
the LOD switched off the cell would hold about 2,500. Any change that adds members, prisms or free shapeshifters must
re-run the generator and quote that line.

## 6. Before you commit

```bash
python3 Tools/Build/fauna_kit/shapeshifter/sync.py --check       # corpus, library, prefabs and cell are current
bash Tools/Build/shapeshifter_harness/run.sh                     # the C# decoder against the lab: RESULT: PASS, every bar from B1 up
bash Tools/Build/unity_refcompile/run.sh                         # 0 errors in changed files
bash Tools/Build/unity_refcompile/run.sh --config editor         # the same for ShapeshifterTests.cs
python3 Tools/Build/check_agent_first.py
python3 Tools/Build/check_console_logging.py
python3 Tools/Build/check_conditional_compilation.py
python3 Tools/Build/check_perf_design.py
python3 Tools/Build/colour_trace.py --check
python3 Tools/Build/verify_fauna_heart_seat.py
python3 Tools/Build/author_lifeform_heart_collection.py --check
python3 Tools/Build/check_network_prefab_hashes.py
python3 Tools/Build/approvals.py check --me <person>
```

The reference compile lists errors in files nobody here changed when Unity's package host is unreachable; what counts
is "0 in files changed". To prove it read a new file, plant one error in it, see it reported, and take it out.

Then state in the hand-back: which invariants the change touched, the collider line, and what only the editor can
show. After any prefab change, ask for `FrogletTools > Ecology > Validate Lifeform Crystals`.

## 7. Traps that cost time

- **`SeatAuthoredSize` uses the prism PREFAB's size** (HealthBlock is one size). A run-time seat must stamp
  `AdmitTargetScale` and `TargetScale` itself, after `Initialize`, or every prism is 4 x 4 x 1.
- **`LightFauna` has a private `Update`.** A subclass ticks in `LateUpdate`.
- **`HealthPrism.Initialize` needs its PARENT to carry the Spindle.** Make prisms under the spindle's own object.
- **The element is rolled after `Initialize`** (`AssignLineage`). Anything that depends on the element is applied
  per frame or after it, never in `Initialize`.
- **The donor is `QuadFish.prefab`.** When it changes the generator stops with "the donor moved": read what changed
  and follow it in the generator; never patch a generated prefab.
- **A guid is `md5("cosmicshore/shapeshifter/<name>")`.** Before adding a name, the generator checks it against
  every tracked `.meta`; keep that check.
- **Sizes vary a lot between forms**: a Mass Tadpole is 7.5 times the next rung's body. A change that ignores the
  size pace looks like a pop.
- **The Space form is thinned in the decoder**, not by the game's Space erosion (which rewrites prefab meshes this skin
  does not have; the prefabs say `spindleAuthoredEroded`): `ShapeshifterGenome.Decode`'s `strandWidth`, 0.6 for Space
  (`spaceStrandWidth` on the Shapes asset, decision 4B). A body takes it per frame (`ShapeshifterBody.StrandWidth`),
  because the element is rolled after birth.

## 8. What is not built (say so; do not quietly build it)

- **Missions, hold and steer.** The fixing artifact (`ShapeshifterFixer`) converts; extinction, restoration and the
  artifact's other two verbs are a written proposal (`SHAPESHIFTERS.md` section 6), Garrett's to decide.
- **Colony with colony.** Two colonies never merge; a colony takes in only free shapeshifters' hearts (not minted
  crystals); a split keeps the largest form and frees the rest (only budding makes two colonies).
- **A real fauna for every colony** (item 17): four colonies can be born by name (`NAMED` in `author_shapeshifter_cell.py`, for the
  cells made for them; `Docs/ECOSYSTEM.md` section 72). None converts, and the rest have no config.
- **Galaxy rarity** (common at the rim, rare toward the centre) is `galaxy.py` in the lab; no cell reads it.
- **Shapeshifters in any other cell.** Add the four configs to a cell's spawn profile only with `/ecology`: it changes
  that cell's collider budget and ladder.
