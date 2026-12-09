# Swarm Fauna — a creature made of creatures

> **Playing the demo cell?** Start with **[`SWARM_CELL_PLAY_GUIDE.md`](SWARM_CELL_PLAY_GUIDE.md)**: the editor checks
> in priority order, how to get in, and a tour of every creature by radius.

**Status: authored headless, NEVER run in the Unity editor.** Read "Verification status" before
trusting anything below that describes behaviour on screen. Branch: `cece/swarm-fauna-game`.

A **swarm** is a population of tadpoles that swims as one large animal. Every tadpole is a real
lifeform — one elemental heart, one spindle, one body prism — and the swarm's **body plan** is
chosen by its **majority element**:

| majority | creature | tadpoles at full size | element mix of the full body (Charge/Mass/Space/Time) |
|---|---|---|---|
| Mass | whale | 192 | 19 / 126 / 25 / 22 |
| Charge | pufferfish | 179 | 131 / 1 / 16 / 31 |
| Space | jellyfish | 88 | 25 / 2 / 54 / 7 (the 25 Charge bell members wear shields) |
| Time | dragonfly | 76 | 2 / 3 / 18 / 53 |

Kill enough of a swarm's majority and another element leads; after a short hysteresis the
swarm **morphs** into that element's creature, in motion, with every surviving tadpole swimming
to a new home in the new body.

It ports the research "field" model (`Tools/NCA/`, restored from the lab branch `cece/gifted-curie-x2cpd0`,
`field_swarm.py`) into the game, plus the three things the research did not have: laying that is
**funded by eating**, **starvation**, and **swimming through a real cell**.

**There are four species of swarm, on four simulation cores**: the **field** swarm
(`SwarmFieldCore`, designed attractor fields — every tadpole owns a slot), the **grid** swarm
(`SwarmGridCore`, §8 and §10 — since round 5 the research's `combo`: the `hgrid2` grid morphogen made
LOSSLESS by molting; nothing assigns a tadpole a place, each reads only fields at its own position),
the **sort** swarm (`SwarmSortCore`, §9, the research's emergent cell sorting — each tadpole commits to
one positional-information well of its element, unlike elements repel harder than like ones, and a
surplus member MOLTS into a missing element) and the **evofate** swarm (`SwarmEvoFateCore`, §11, the
research's `evofate` — a trained neural network moves every tadpole, and a small designed pull toward
the well it committed to sorts it). One config field picks the core (`SwarmFaunaConfigSO.Model`), and
the Swarm cell hosted all four side by side through round 6. **Since round 7 (§14) the cell holds THREE
big SORT swarms** - a whale, a pufferfish and a jellyfish of up to ~1,000 tadpoles each, simulated off the
main thread and drawn on the GPU, with a real GameObject only for members near a vessel. Where §1-§4 and
§14 disagree about the cell, the per-member GameObjects or the collider budget, §14 is current.

---

## 1. Architecture

```
SwarmFauna (heartless population anchor, a Fauna — the worm-colony shape)
 ├─ ISwarmCore                what the glue drives; config.Model picks the implementation:
 ├─ SwarmFieldCore | SwarmGridCore | SwarmSortCore | SwarmEvoFateCore   pure C#, System.Numerics, SoA arrays — ALL behaviour
 │    ├─ SwarmPlanData x4     baked body plans (8 frames of slot positions + facings)
 │    └─ SwarmFieldParams     every behaviour constant (research values + game additions)
 ├─ fixed-step clock          TickHz (10) steps/s, MaxStepsPerFrame (3), render interpolates
 └─ SwarmTadpoleFauna[]       one per live tadpole — a real Fauna with NO behaviour of its own
       heart (LifeFormCrystal) · spindle · one HealthPrism body
```

| file | role |
|---|---|
| `Assets/_Scripts/Controller/Environment/FloraAndFauna/Swarm/SwarmFieldCore.cs` | The FIELD simulation. No `UnityEngine` reference; compiled and RUN headless by `Tools/Build/swarm_core_harness`. Also holds the shared plan data (`SwarmPlanData`, `SwarmPlanJson`) and events. |
| `.../Swarm/SwarmGridCore.cs` | The GRID simulation (research `hgrid2`, §8, made lossless as research `combo`, §10). Same constraints, same harness. |
| `.../Swarm/SwarmSortCore.cs` | The SORT simulation (research `sort`, §9) and its plan code (`SwarmSortCode`). Same constraints, same harness. |
| `.../Swarm/SwarmEvoFateCore.cs` | The EVOFATE simulation (research `evofate`, §11): the trained G2 network (`SwarmEvoRule`, weights read from a TextAsset) + sort's code and composition. Same constraints, same harness. |
| `.../Swarm/ISwarmCore.cs` | The interface the glue drives, `SwarmModel` (Field / Grid / Sort / EvoFate), and `SwarmCoreShared` - the vessel reaction, funded laying and the neighbour-hash bucket walk, written once for the cores. |
| `.../Swarm/SwarmFauna.cs` | The anchor. Owns the core, the clock, member spawn/pose, vessel sensing, feeding, starvation, extinction. |
| `.../Swarm/SwarmTadpoleFauna.cs` | One member. Heart, body shape, tier (danger/shield), death paths. No `Update`. |
| `.../Swarm/SwarmFaunaConfigSO.cs` | Every number, including `Model` and the grid model's parameters. One asset per MODEL serves every swarm of that model. |
| `.../Swarm/SwarmPlanLibrary.cs` | Loads the four plan `TextAsset`s via `JsonUtility`, caches them. |
| `Assets/_SO_Assets/Swarm Fauna/Plans/SwarmPlan_*.json` | The baked plans (`Tools/Build/swarm_plans.py`). Research units. |
| `Assets/_SO_Assets/Swarm Fauna/SwarmFaunaConfig.asset`, `SwarmGridFaunaConfig.asset`, `SwarmSortFaunaConfig.asset` | The three configs (`Model: 0` field, `1` grid, `2` sort); identical except the model. |
| `Assets/_Prefabs/FloraAndFauna/SwarmFauna.prefab`, `SwarmGridFauna.prefab`, `SwarmSortFauna.prefab`, `SwarmTadpole.prefab` | The three anchors (one per config) + the shared member. The tadpole is derived from `TadPoleFauna.prefab` with its NetworkObject, NetworkTransform, FaunaNetworkSync, FMOD emitters and embedded crystal stripped. |
| `Assets/_SO_Assets/Cell Configs/Swarm Cell/` | The cell, its spawn profile, three swarm fauna configs, three flora configs. |
| `Tools/Build/author_swarm_fauna.py` | **Owns every asset above** (`--check`). Hand edits are drift. |

**Why a pure-C# core and no Burst/Jobs.** The step is dominated by greedy slot assignment
(sorting candidate costs) and boids neighbour loops over ≤192 units; measured on .NET (CoreCLR)
it costs **0.95 ms/step** for the 179-unit pufferfish, **0.85** whale, **0.14** jellyfish,
**0.11** dragonfly. At 10 Hz that is ≤10 ms per second of game time per swarm, i.e. ~1 ms of
frame budget amortised. That did not justify a Burst port (whose `NativeArray` plumbing would
also have made the core un-runnable headless). **Mono in a player will be slower than CoreCLR —
re-measure with the Profiler** (`QA-SWARM-FAUNA` step 9). The SoA layout is Burst-ready if it is
ever needed.

**Clock.** `SwarmFauna.Update` accumulates `Time.deltaTime`, runs whole steps at `TickHz`, and
renders every member at `lerp(prev, current, alpha)` for position and facing. Behaviour is
therefore frame-rate independent; a hitch drops time after `MaxStepsPerFrame` rather than
cascading.

**Units.** The core runs in the research's units ("voxels", per step). `UnitScale` converts
to world units at the boundary: 2 in the research, so the whale was ~130 world units long and adjacent tadpoles sat
~5 units apart — a body made of individually shootable pieces. **Since 2026-10-26 the Swarm cell's configs ship
`UnitScale` 4.088** (x 2.044, the members' bodies grown to the one 3.55 heart size, with `ElementBodyScale` scaling
Charge/Space back to their x 1.545 and `Cruise` / `SortVMaxScale` holding world speeds): the whale is ~265 u long and
tadpoles ~9 u apart. Tandava inherits it and grows its world round it. `Docs/ECOSYSTEM.md` §64.4-64.5.

### 1.1 What the core does each step (in order)

1. **Plan choice** — the majority element of the live, non-molting members is the candidate
   plan; it must lead for `Dwell` (12) consecutive steps before the swarm commits. While a
   candidate is pending the swarm is **contested**: it neither lays nor molts.
2. **Morph** — on commit, a `MorphSteps` (60) vortex blends from the old body to the new, homes are
   re-solved, and a `SettleSteps` (300) window opens (see Molting).
3. **Slot assignment** — greedy over sorted costs, with stickiness (4) and an element-mismatch
   penalty (60), every `ReassignEvery` steps.
4. **Predators** — sensed vessels startle members inside `Sense` with a lookahead; startle relays
   through the body and decays. Per-element **flee** (Charge 0.6, Mass 0.5, Space 1.4, Time 2.0).
   Time members **mob** a ship that is loitering (speed < `MobSpeed`). Charge members **inflate**
   with threat (pufferfish).
5. **Boids + arrive** — separation (2.0), alignment (5.0), arrive-to-home with speed cap.
6. **Swimming** — the anchor turns toward `SwimTarget` at ≤`Turn` rad/step, cruises at `Cruise`,
   and is clamped to its radial band and inside the membrane. The body basis follows the heading,
   so the creature swims nose-first.
7. **Molting** (only inside the settle window) and **laying** (funded — below).

Events (`Laid`, `MoltBegan`, `MoltDone`, `Switched`) are the only things the glue reacts to.

---

## 2. Invariants touched (ecology protocol)

| invariant | how this holds it |
|---|---|
| **Continuity of existence** | A newborn tadpole blooms from scale 0.001 over `BirthBloomSeconds`; a molting heart shrinks away and re-forms over `MoltHeartSeconds`; a body prism re-shape is a `ChangeSize()` grow on the prism clock; a dead member's husk shrinks out over 0.45 s; the body prism is left as a skeleton or suctioned into an eater. Nothing is `Destroy`ed while visible. |
| **No imposed death** | No lifespan, no timer cull. (The GRID model's research rule withers misplaced surplus on a hunger clock; in the game hunger only picks the starvation victim — §8.3. The SORT model has no death of its own at all: its surplus MOLTS — §9.3.) The only self-inflicted death is **starvation**: after `StarvationSeconds` (90) with no meal the swarm sheds one member every `ShedIntervalSeconds` (4), each withering to its crystal. Feeding resets the clock. An extinct anchor (no members, no heart, no body) removes itself after `ExtinctLingerSeconds` so the seeder can hatch a fresh swarm — extinction recovery, the same as every species. |
| **One-colour spawning** | Every member wears the swarm's ONE domain (the cell's controlling colour, stamped on the anchor by the standard spawner). **Conservative choice, deliberately:** the research gives each slot a domain as well as an element; that was dropped. Elements vary within a swarm — elements are not domains — so "a creature made of four elements" is legal, but "a creature made of three teams" would be the cross-domain spawning the invariant forbids. The three swarms differ by starting ELEMENT MIX, not by colour. Revisit only with sign-off. |
| **Shielded mass is never food** | Every bite routes through `Fauna.IsShieldedMass` and `IsPreyForMe`. Consequence worth knowing: **Charge flora are inedible** (Charge plant leaves are armoured, `Docs/ECOSYSTEM.md §35`), so the cell plants no Charge flora — it would be a feeding ground nothing can graze. |
| **A creature dies when its last body prism is destroyed** | Each tadpole has exactly one body prism, so destroying it kills that tadpole through `Fauna.OnBodyPrismExploded` → sealed `Die`. The swarm itself is a population, not a creature. |
| **Every lifeform drops one crystal** | Every tadpole carries its own heart (the worm-colony ruling, `ECOSYSTEM.md §23.3`); the anchor is heartless (`ProvisionHeart` is overridden to record the start element only). Heart sizes are the canonical Tadpole species' band values. A heart caught mid-molt is restored to full size before any death path releases it, so a molt can never make a kill pay less. |
| **Mass is conserved** | Laying is funded: an egg costs eaten volume (below). A starved member leaves its prism as a skeleton; a killed one leaves its prism to whatever killed it. |
| **Clock-material law** | No per-frame material/scale writes on prisms. Member poses are TRANSFORM writes (a mover), each followed by `NotifyBodyPrismsMoved()` — the mover contract that keeps `PrismSpatialIndex` honest. Shape changes are one `ChangeSize()` stamp. Tier changes are state changes (`MakeDangerous`, `ActivateShield`, `DeactivateShields`). |
| **Cell owns the environment** | No parallel spawner. Three ordinary `FaunaConfigurationSO`s (one per swarm) with per-species `BandInner/OuterRadius` in an ordinary `SpawnProfileSO`, seeded by the cell's own spawner. The swarm's anchor is clamped to that band. |
| **Replication seam** | `SwarmTadpole.prefab` carries NO NetworkObject; members are client-local like every freestyle creature. `SpawnMember` still routes through `FaunaNetworkSync.ServerSpawn`, so `check_fauna_replication_seam.py` holds for this producer. |
| **FMOD** | `SwarmLoopEvent` (one loop per swarm, at the anchor) and `MorphEvent` are exposed `EventReference`s, **shipped empty**. Silent until the audio owner authors them. |

**Danger.** A Charge member startled past `DangerEnter` spikes its plate to DANGER (the
pufferfish's spines), relaxing below `DangerExit`. Danger prisms hurt any vessel that rams them,
including the swarm's own domain (locked design). There is no "make safe" API; the revert clears
`IsDangerous` and calls `DeactivateShields()` (the reverse of `MakeDangerous`'s two writes).

**Molting — flagged.** A member whose element mismatches its home slot may **molt** into the
slot's element: its body prism re-forms, its heart shrinks away and re-grows as the new element.
The research molts continuously. In the game, molting runs **only inside the settle window after
a committed morph**, because continuous molting turned out to defeat the mechanic it exists for:
measured, a swarm whose majority was being killed simply molted minority members into the
majority and shrank, never morphing. Molting remains a transform of a lifeform's element without a
death, which no other species does — it is kept because it is what makes a morph read as the body
re-arranging itself rather than a population replacing itself, and it is visibly animated. If it is
judged to violate "a lifeform is its species and its element" (`ECOSYSTEM.md §40`), set
`SettleSteps` to 0 and the swarm will morph by laying alone (slower, and the new body is mostly
newborns). **The SORT swarm molts too, and ALWAYS (no settle window)** — its corrector is absolute
rather than proportional, so it cannot molt a morph back (§9.3); the same §40 question applies to it,
and its off-switch is `SortMoltRate` 0 (then it behaves like the grid swarm after a morph: the old
majority's surplus lingers).

---

## 3. Feeding, laying and starvation

Every tadpole may bite: `BitersPerStep` (96) members per step, round-robin, query
`PrismSpatialIndex.QuerySphere` within `BiteRadius` (10 world units). A prism is food when it is a
flora `HealthPrism` (never another fauna's body, never a dying plant), not shielded, and
`IsPreyForMe` (outside the nucleus every domain is prey). The bite is a `Consume` toward the biter
(the suction death visual), and its **volume** lands in the swarm's stomach **under the plant's
element**.

An egg of element *e* costs `EggVolume[e]` of element-*e* food — authored at the tadpole body
prism's own volume (Charge 20.4, Mass 40.3, Space 22.2, Time 12.8), so eaten mass converts to
swarm mass 1:1. If the stomach lacks *e*, the egg can be paid out of OTHER elements' food at
`CrossElementCost` (2) times the price. Which element is laid is decided by the body plan (the
element with the largest deficit that still has a parent); food decides only whether it can be
afforded. A full stomach (`StomachEggs`, 240 eggs) stops grazing. Laying runs at `LayRate` 0.2 of the
headcount per step, at most `LayMax` 16 per step (10 Hz), whenever the stomach can pay.

**Hatching is budgeted, laying is not.** A laid member is alive in the sim at once, but its
GameObject is queued and given a body under `MaxSpawnsPerFrame` (48), a budget shared by EVERY
swarm in the cell — so a whole cell of swarms seeding together, or a burst of laying, never puts
more than 48 `Instantiate`s in one frame. A queued member is simply not drawn and cannot be hit
or bite until it hatches (normally the same or next frame).

**A wounded swarm holds its eggs** (`KillLayHoldSeconds`, 2 s). Every kill postpones laying, so a
burst of kills is a window the body cannot refill. At the overtuned lay rate this is load-bearing:
without it a fed dragonfly survives 80 Time kills in 4 s unchanged; with it, 53 kills in the same
burst morph it into a jellyfish (harness test 3c, both halves asserted).

Goal-seeking: the swarm swims to the nearest living flora heart inside its band (via
`FloraHeartRegistry`), and a plant it has sat beside for 10 s without landing a bite is
remembered as barren for 45 s. With nothing to eat it wanders to a point in its band at least
`WanderReach` away.

---

## 4. The Swarm cell

> **Superseded by §14 (round 7):** three sort swarms over Borromean feeding grounds, 18 always-on
> colliders. The table below is the round-5/6 cell, kept as the record.

`Assets/_SO_Assets/Cell Configs/Swarm Cell/Swarm Cell Config.asset` — **no `EnvironmentPrefab`**,
its own spawn profile, the Arboretum's membrane / nucleus / cytoplasm (nucleus world radius ~392),
appended to `Menu_Main` → Cell → `CellConfigs[12]`, so it appears in the freestyle **Cell
Selector** toy (a bare station: like Lattice and the Arboretum, a grown world has no scale model).

| band (world radius) | model | swarms | swarm starts as | flora to eat (floor / cap) | food relation |
|---|---|---|---|---|---|
| inner 430–560 | **grid** (lossless, §10) | 6 | **whale** (Mass) | Arbor, Mass (40 / 80) | own element — grows fast, hardest to convert |
| middle 610–740 | **field** | 8 | **dragonfly** (Time) | Spire, Space (52 / 110) | cross — grows at half rate, and Space food is the jellyfish's element |
| outer 790–920 | **sort** | 7 | **pufferfish** (Charge) | Frond, Time (60 / 120) | cross — grows at half rate |
| rim 970–1120 | **evofate** (§11) | 3 | **jellyfish** (Space) | Reed, Space (40 / 90) | own element — the cheapest body for the dearest model |

One model per band, never mixed within one: every tadpole wears the cell's one colour (§2), so where
a swarm swims is the only way a pilot can tell which model it runs. A pilot flying outward meets
grid, field, sort, evofate. The author script FAILS if the cell stops hosting all four, puts two models
in one band, or holds other than 24 swarms (round 5: the evofate swarms are PAID FOR, not added - §11.4). (The outer band was grid until the sort species landed; it moved to sort because the
grid-vs-sort comparison is the interesting one — the same pufferfish, the same feeding ground, a
lossy corrector against a lossless one — and it halves the grid CPU.)

Bands are disjoint, so the four populations stay separated in the cytoplasm. Each band holds a
SCHOOL of swarms: `InitialSpawnCount / PopulationSize / MaxLivePopulation` = the table's swarm count; a new swarm
hatches with `SeedMembers` (96, clamped to its plan's size) tadpoles at its plan's own mix and grows by eating. Flora use the shipped
canonical phyllotactic species through `ElementPalette` + per-cell band overrides; they reproduce
(`GrowthPerOffspring` = 0.8 × budget) so a grazed feeding ground regrows.

**Volume ladder — MODELLED, not measured.** RestlessEnter/Exit 3,576,000 / 2,656,000, FrenzyEnter/Exit
25,538,000 / 22,474,000 (counts 23,700 / 17,600 / 169,000 / 148,700), derived by
`author_swarm_fauna.py` from a model of the mature cell (~67,588 prisms, ~10,215,161 volume):
Restless early, Frenzy above the mature cell. The phyllotactic per-prism volume in that model is
an approximation (leaf cross-section × segment). **Re-measure in the editor** (FrogletTools >
Ecology > Measure Cell Environment Baselines, then a few minutes of growth) and re-author.

### 4.1 Collider budget (the hard gate)

| | always-on | notes |
|---|---|---|
| tadpole hearts at cap | **4,608** | 24 swarms × 192 (each swarm's cap is the largest plan; a swarm only reaches it as a whale) |
| flora hearts at cap | **400** | 80 + 110 + 120 + 90 (round 5 re-split the same 400 over four grounds) |
| **total always-on** | **5,008** | **4.6× the Lattice cell's 1,080** — see the overtune note below |
| tadpole body prisms | ≤4,608 | ordinary prism colliders, one per member |

**OVERTUNE PASS (user-authorized: "the next order of magnitude across the board").** This cell
deliberately breaks the collider budget every other cell is held to: 5,008 always-on hearts
against the Lattice cell's 1,080, and a mature cell (~76k prisms) above Atlantis' ~69k. The author
script's gate is restated as an explicit `OVERTUNE_HEART_CEILING` (6,000), so it still fails if the
numbers drift further. **It is unprofiled.** The dials to bring it back, cheapest first:
`SWARMS_PER_BAND` (each swarm is up to 192 hearts), the flora caps, then `SeedMembers`/`LayRate`.

Realistic load is lower: a dragonfly is 76 and a jellyfish 88. The cell authors no environment
prisms at all.

**No model changes these numbers.** Every swarm is the same population of
the same tadpoles under the same 192 cap: one heart collider and one body prism per member, so a whale
at full size is **192 hearts + 192 body prisms** on any core. The cell's swarm count is unchanged by
the third and fourth species (24: grid 6, field 8, sort 7, evofate 3 since round 5). What the models
differ in is CPU and memory:

| | swarms | grown cost per step (CoreCLR) | CPU per second of game at 10 Hz |
|---|---|---|---|
| grid whales (inner, G8, §10) | 6 | ~0.74 ms | ~44 ms |
| field dragonflies (middle) | 8 | ~0.09 ms | ~8 ms |
| sort pufferfish (outer) | 7 | ~0.16 ms | ~11 ms |
| evofate jellyfish (rim, §11) | 3 | ~0.74 ms SIMD / **~1.58 scalar** | ~22 / **~47 ms** |
| **cell, as seeded** | 24 | | **~85 ms/s** CoreCLR-SIMD, **~110 ms/s** with the evofate network on its scalar path (Mono's) — round 4 was ~100 ms/s |

Round 5 kept the cell's CPU roughly where it was while adding a fourth, much dearer model: the grid's
G8 default (§10.3) frees ~36 ms/s, which pays for three evofate jellyfish on the scalar path (the
evofate count is set by that budget - §11.4). Worst case (every swarm morphed into a whale): grid
0.74 x 6 + field 0.75 x 8 + sort 0.18 x 7 + evofate 1.69 x 3 (SIMD) / 3.73 x 3 (scalar) ≈ 165 / 225 ms/s.
Mono will be slower than CoreCLR on everything — re-measure (`QA-SWARM-ROUND5` step 7). Memory: the sort
code is a few KB per plan (wells + looks), cached and shared by every sort swarm.

---

## 5. In-editor test steps (exact)

1. Open `Assets/_Scenes/Bootstrap.unity` and press Play (or Play from Bootstrap as usual); let it
   reach **Menu_Main**. Optional but recommended first: **FrogletTools > Toolbox > Logging**, enable
   the **Ecology** channel — the swarm logs `[Swarm] … hatched as …` and `[Swarm] … morphs X -> Y`.
2. Take control: **click the centre of the screen** (gamepad **Y**). You are in freestyle.
3. Fly to the **Cell Selector** toy (a ring near the membrane, World group). Fly through it; a row
   of stations blooms outward. Fly into the station for **Swarm** (a bare station — no miniature).
   The world suctions out and the Swarm cell grows in behind the loading veil.
4. Wait ~6 s (`InitialFaunaSpawnWaitTime`). Twenty-four swarms of up to 96 tadpoles hatch, eight in each band,
   and flora seed around them. **Look for:** each swarm already reads as a sparse ghost of its
   creature; it swims nose-first; newborn tadpoles grow in, never pop.
5. **Feeding:** watch a swarm reach a plant. Prisms suction off the plant into tadpoles; the
   swarm fills toward its full creature (whale fastest — it eats its own element).
6. **Vessel reaction:** fly through a body without firing. Members near your path scatter ahead of
   you and the startle ripples through the body; Space/Time members flee hardest. Near the
   pufferfish, Charge members puff up and their plates turn **danger** (do not ram them).
   **Hover still** next to the dragonfly: its Time members converge on you (mobbing).
7. **Killing:** switch to a gun vessel with the **Vessel Changer** toy (Sparrow is easiest) and
   shoot tadpoles. Each kill: the body prism dies, the heart drops a collectable crystal, the
   husk shrinks away, and the body re-arranges around the hole. Every tadpole is killable by
   any active force (ram, gun, missile, blast).
8. **Morph:** the cheapest morph is the **dragonfly** (middle band): kill **~36 of its 53 Time
   members** (it turns into a jellyfish — Space leads). The whale needs ~102 Mass kills (→
   jellyfish); the pufferfish ~101 Charge kills (→ dragonfly). Kill quickly: a swarm sitting on
   food re-lays its majority (measured: the same kills spread over time against a fed swarm never
   convert it). **Look for:** after the last kill, ~1.2 s of hesitation (the swarm stops laying),
   then the body swirls into the new creature while swimming; mismatched members visibly molt
   (heart shrinks, re-grows in the new element's colour/shape, body prism re-forms). The Ecology
   log prints the morph.
9. **Profiler:** with the swarms grown, record `SwarmFauna.Update` cost per frame.
10. **Starvation (long):** a swarm that cannot reach food (e.g. after its plants are grazed out)
    begins shedding members after 90 s; each withers to a crystal and leaves its body prism.

### 5.1 Comparing the three swarms (exact)

The cell hosts all three models (§4): the **inner** band (430–600 u from the centre) holds GRID
whales, the **middle** band (660–840 u) FIELD dragonflies, the **outer** band (900–1120 u) SORT
pufferfish. The Ecology log line names the model: `[Swarm] SwarmSortFauna(Clone) (Sort) hatched as
charge …`.

11. **Find one of each.** From the Cell Selector (near the membrane, ~980 u out) fly inward. The
    first creatures you reach are SORT pufferfish; keep going past ~840 u for the field dragonflies;
    past ~600 u for the grid whales. Park alongside one of each for 20–30 s.
12. **What to look for — the grid's look.** A grid body is a *school that happens to be a whale*:
    it forms loosely from its knot and then sharpens; members jostle for places (two that want one
    site push it between them and one drifts on); the outline is right, the interior shuffles.
    The field body is crisper: every tadpole sits on its slot, members move in near-lockstep, and
    when it is wrong it is wrong *mechanically* (a member stuck, a ripple of identical motion).
    Note which reads as alive at gameplay distance — that is the question the lead is answering.
    **The sort look:** a body of clean TISSUES — each element packed in its own patches with sharp
    borders (like cells push one another apart less than unlike cells), the pufferfish's shielded and
    danger plates on its shell; it animates with its plan (each member rides its well); newborns
    appear beside a parent and then visibly SWIM ACROSS the body to the place their fate names; a
    wound refills from the inside out, because the next eggs are fated exactly to the holes.
13. **Morph all three.** Kill the majority of a field dragonfly (~36 Time), of a grid whale
    (~100 Mass) and of a sort pufferfish (~95 Charge → it becomes a dragonfly). The field swarm hesitates
    ~1.2 s (its `Dwell`), then swirls into the new body with members visibly MOLTING. The grid swarm
    commits on the kill that tips the majority (no dwell; a 3 s `GridPlanLock` stops it flickering
    back), never molts, and re-forms by members CLIMBING to where the new plan wants their element;
    the surplus element drifts to the edges and stays (it is not killed — §8.3). The SORT swarm
    hesitates ~1.2 s (its `SortDwell`), then the survivors re-sort into the new body while the old
    majority's surplus MOLTS one by one (heart shrinks away, re-forms as the missing element, ~1 s
    each) until the composition is right — the lossless corrector, the thing to compare against the
    grid's lingering debris. Nothing dies that you did not shoot.
14. **Fly through all three** without firing. All scatter the same way (the grid and sort cores share
    the field core's vessel reaction, `SwarmCoreShared.FleeFrom`), so any difference you see is the
    body, not the reaction.
15. **Profiler:** `SwarmFauna.Update` for a grown grid whale, a field dragonfly and a sort pufferfish
    (headless CoreCLR: ~1.0 / ~0.1 / ~0.13 ms per step; §4.1, §9.5). With the cell grown (8 swarms of
    each), record the total frame time — this cell is the overtune pass and is unprofiled.

### 5.2 Round 5: the lossless grid and the evofate swarm (exact)

The cell now holds FOUR models, one per band (§4): grid whales 430–560 u from the centre, field
dragonflies 610–740, sort pufferfish 790–920, **evofate jellyfish 970–1120** (the rim, nearest the
membrane). The Ecology log line names the model: `[Swarm] SwarmEvoFateFauna(Clone) (EvoFate) hatched as
space …`.

16. **Check the evofate asset first.** Select `Assets/_SO_Assets/Swarm Fauna/SwarmEvoFateFaunaConfig.asset`:
    **Model = EvoFate**, **Evo Rule** = `SwarmEvoFateRule.json`. If the Console shows
    `an EvoFate swarm needs SwarmFaunaConfigSO.EvoRule … Falling back to the field model`, the rule
    asset did not import - the jellyfish you then see are FIELD swarms, and nothing below is evofate.
17. **Find an evofate swarm.** From the Cell Selector (~980 u out) the first creatures you meet are the
    three evofate jellyfish, grazing the Reed plants. Park beside one for 30 s.
18. **What to look for — the evofate look.** The body is a jellyfish whose members never settle:
    inside its bell each tadpole keeps moving on its own (the trained network drives it; the designed
    pull only acts on a member that has wandered out of its place), so the interior reads as a living
    swarm rather than as tiles. Elements stay sorted (shielded Charge bell members on the rim). The
    whole body drifts a little while it feeds and sidles back to its plant when it has drifted half a
    body away (§11.3). Members move in short spurts on alternate ticks - that cadence is the network's
    own; a member visibly snapping back and forth every tick is the failure (`osc`, §11.5).
19. **Compare the grid whale against round 4.** Fly to a grid whale (inner band). Morph it (~100 Mass
    kills in a burst). After the morph the old Mass surplus now MOLTS into the new body's elements
    (heart shrinks away, re-forms, ~1 s each) - it no longer clings to the new creature's edge as debris
    (finding 17, §10).
20. **Morph an evofate jellyfish** (~30 Space kills in a burst, a Sparrow is easiest). It re-forms as the
    new majority's creature; the surplus molts; nothing dies you did not shoot.
21. **Side by side:** park beside one of each of the four for 20 s and note which reads as most alive.
    That is the question round 5 is for.
22. **Profiler:** `SwarmFauna.Update` for a grown evofate jellyfish, a grown grid whale and the whole
    grown cell. Headless CoreCLR per step: evofate jellyfish ~0.7 ms (SIMD) / ~1.6 (scalar - Unity's
    Mono does not accelerate `Vector<T>`, so expect the scalar figure or worse), grid whale ~0.6 (G8).

---

## 6. Verification status

What was proved, and how:

- **`SwarmFieldCore.cs` is compiled and RUN** by `Tools/Build/swarm_core_harness/run.sh` (Roslyn
  `csc`, .NET 8): 33 assertions — growth to each plan, funded laying (an empty stomach lays
  nothing; a fixed meal lays exactly what it pays for; cross-element eggs at double price),
  selective-kill morphs for all four plans, homeostasis on food, vessel reaction, mobbing,
  swimming with shape held, band clamp.
- **The five Swarm files type-check** (`Tools/Build/swarm_glue_typecheck/run.sh`) against a
  hand-written stub of every Unity and first-party member they touch. Every first-party stub
  signature was then checked by grep against the real source (Fauna, Prism, HealthPrism, Crystal,
  LifeForm, Cell, PrismSpatialIndex, FloraHeartRegistry, FaunaNetworkSync, LifeFormCrystal,
  AudioSystem, CSLogChannel). This proves internal consistency against that stub, **not** a
  compile against the real assemblies.
- `author_swarm_fauna.py --check`: every asset matches its model; GUIDs owned by exactly one
  `.meta`; bands disjoint, outside the nucleus, inside the membrane; hearts under the Lattice
  ceiling; the tadpole prefab stripped of networking and FMOD emitters with its local references
  intact; Menu_Main carries the config.
- Standing gates green (conditional compilation, enum members, switch labels, using directives,
  self-referential locals, duplicate attributes, abstract members, fauna replication seam,
  heart sizes). `check_console_logging` reports one pre-existing finding in
  `TrainingSessionRunner.cs`, not on this branch.

- **`SwarmGridCore.cs` is compiled and RUN** by the same harness (`GridHarness.cs`, 33 more
  assertions): research-mode growth of every plan; game-mode growth, funded laying, selective-kill
  morphs on all four plans with exactly one commit, the wounded-swarm lay hold (G4b), hunger that
  never kills in game mode and picks the starvation victim, vessel reaction, swimming, station-
  keeping (G7b), band, cost.
- **SwarmGridCore is scored with the research's UNCHANGED scorer** (`score_grid.py`: exported
  states → `swarm_nca.decode` → `swarm_nca.swarm_loss`, default `LossCfg`) next to the Python
  hgrid2 itself over 8 seeds — §8.5. Raw output: `Tools/Build/swarm_core_harness/score_grid_results.txt`.
- The glue type-check now covers `ISwarmCore.cs` and `SwarmGridCore.cs` too (seven files).

- **`SwarmSortCore.cs` is compiled and RUN** by the same harness (`SortHarness.cs`, S0–S10, all
  green): the code builds for every plan; research-mode growth; game growth to ≥ 85% of every plan;
  funded laying; selective-kill morphs on all four plans with one commit and molting always on; the
  wounded-swarm lay hold; the lossless corrector (a dragonfly killed into a jellyfish UNFED corrects
  its surplus by molting, headcount unchanged, every molt 10 steps long); **zero self-inflicted
  deaths across every sort run in the harness**; vessel reaction; swimming with members on their
  wells; station-keeping; band; cost.
- **SwarmSortCore is scored with the research's UNCHANGED scorer** (`score_sort.py`) next to the
  Python sort over 8 seeds — §9.5. Raw output: `Tools/Build/swarm_core_harness/score_sort_results.txt`.
- The glue type-check covers `SwarmSortCore.cs` too (eight files). `author_swarm_fauna.py --check`
  now also fails if a `SwarmFaunaConfigSO` sort default differs from the authored value
  (negative-controlled).

- **Round 5 — the lossless grid (`SwarmGridCore.cs`, research `combo`) is compiled and RUN**
  (`GridHarness.cs` G1–G11, all green, including G10 — after a morph the old majority's surplus molts
  into the new body, composition error 0.04–0.05 against the pre-round-5 core's 0.72–0.84 — and G11,
  zero self-inflicted deaths) and **scored with the research's unchanged scorer on its own 16-transition
  yardstick** (`score_combo.py`, §10.4). Raw output: `Tools/Build/swarm_core_harness/score_combo_results.txt`.
- **Round 5 — `SwarmEvoFateCore.cs` (research `evofate`) is compiled and RUN** (`EvoHarness.cs`
  E1–E8, all green). **E1 is EXACT**: `evofate_fixture.py` has the research's own
  `evofate_model.EvoFate` perceive and run its network on six random swarm states (849 members), and the
  C# recomputes all 232 features and 35 outputs per member — worst error 3.0e-7 / 9.5e-7 (float32
  rounding), on BOTH the SIMD and the scalar dot-product paths. The step itself draws random numbers,
  so it is proven by DISTRIBUTION: the unchanged scorer on the yardstick, and swarm_feel (§11.5).
- **The neighbour-hash fix (round 5) is in all four cores**: `SwarmCoreShared.NeighbourBuckets` — two of
  the 27 cells around a member can hash to one bucket (0.5% of query cells), and every core counted that
  bucket's members twice. Every harness test re-passes; the grid yardstick moved by noise only.
- The glue type-check covers `SwarmEvoFateCore.cs` (nine files); `author_swarm_fauna.py --check` now
  also fails unless the cell holds exactly 24 swarms and hosts all four models.

**NOT verified — needs the editor:** that it compiles in Unity; that the prefabs import and the
tadpole's spindle/heart/prism hierarchy is right after the strip; everything on screen in §5; the
modelled volume ladder; Mono frame cost; the Cell Selector station. Tracked as `QA-SWARM-FAUNA`
in `Docs/QA/QA_BACKLOG.md`. For the grid model additionally: that a grid swarm reads as a creature
on screen at all, its Mono frame cost with 16 grid swarms grown, and the side-by-side comparison
(§5.1) — `QA-SWARM-GRID`. For the sort model: that it reads as a creature with sorted tissues, that
its molts read as re-forming rather than flicker, its Mono cost — `QA-SWARM-SORT`. For round 5: that
the evofate rule asset imports and the jellyfish read as alive, the grid's molts after a morph, and
the Mono cost of the network — `QA-SWARM-ROUND5`.

---

- **Round 6 (§12):** `SwarmSortCore`'s sortfeel + 1-in-8 options are compiled and RUN by the same harness (S0-S11
  green on the shipped config) and scored by `score_sortfeel.py` with the research's unchanged scorer on the
  16-transition yardstick (two RNG streams, 3,840 records, 0 self-inflicted deaths), the organic band, and
  `swarm_smooth`'s events over three seeds. Glue type-check and `author_swarm_fauna.py --check` green. Nothing
  about Unity: QA-SWARM-ROUND6.

## 7. Findings for the research

Things the game port taught, for whoever iterates the field model:

1. **Tick rate.** 10 Hz with interpolation is enough: the research's step constants (boids,
   arrive, startle decay) are all per-step, so they carry over unchanged and only `TickHz` maps
   them to seconds. Running the sim at frame rate would have made every constant frame-rate
   dependent. Facing must be interpolated too, or members visibly tick-rotate.
2. **Scale.** At 2 world units per voxel a 192-unit whale is ~130 units long with ~5-unit slot
   spacing: shootable pieces, still one silhouette at arena range. Smaller scales make tadpoles
   overlap their own hearts.
3. **Continuous molting defeats morphing.** With molting always on, killing the majority made the
   body molt minority members into the majority and shrink; it never morphed (measured). Molting
   only inside a post-commit settle window (300 steps) fixed it and is the single most important
   game-side change to the model.
4. **Homeostasis on food.** A swarm on its own food re-lays its majority faster than a steady
   player kills it: 100 Time kills spread over 200 steps against a fed dragonfly produced 0
   switches. A morph is therefore a burst-damage objective — an emergent difficulty dial set by
   the feeding ground, not a tuned number.
5. **Funded laying makes the feeding ground the strategy layer.** Cross-element eggs at 2× mean
   a swarm grows at half rate on foreign food, and food of a rival element is effectively a slow
   push toward that element (the dragonfly grazing Space flora). The research's free laying
   (0.04 / 4) was first replaced by LayRate 0.02 / LayMax 2 gated on the stomach; the overtune pass
   runs 0.2 / 16, which only stays morphable because kills hold laying (test 3c).
6. **Stomach cap.** Without one, a grown swarm strips its feeding ground for nothing; capping at
   24 eggs (240 after the overtune pass) leaves grazing pressure proportional to growth.
7. **Kills needed** (from the harness): dragonfly 36 Time → jellyfish; jellyfish 30 Space →
   pufferfish; whale 102 Mass → jellyfish; pufferfish 101 Charge → dragonfly. Small creatures are
   the accessible morphs; the big ones are bosses.
8. **Startle helps avoidance measurably:** a straight ship pass touched 2% / 1% / 0% of members
   (whale / puffer / dragonfly) with predator reaction on, vs 5% / 3% / 3% inert.
9. **Mobbing works:** a loitering ship had 25.7 tadpoles within two ship radii with mobbing on
   vs 2.3 off.
10. **Dragonfly shape error** (median 4.0 voxels) comes from the wing runners lapping faster than
    `VMax`; excluding runners the body holds its shape. A higher `VMax` for runners, or slower wing
    frames, would tighten it.
11. **Domain slots were dropped** (one-colour invariant, §2). If the research wants multi-domain
    bodies, that is a fundamentals conversation, not a parameter.
12. **What has NOT been learned** (needs play): whether the morph reads as one creature
    becoming another at arena range; whether the swim speed (`Cruise` 0.35 voxels/step = 7
    world u/s) reads as alive or sluggish next to 60+ u/s vessels; whether a 10 Hz pose is smooth
    enough under fast startle flight.
13. **A body hovering on its goal must not chase its own jitter.** Both cores re-aimed the body at
    its swim target every step; a swarm grazing a plant has its centre jittering around that plant,
    so the FIELD creature spun ~1,000° a minute while it fed (measured over 600 hovering steps) and
    the GRID body, rebuilt every step around a frame turning a few degrees, smeared (whale own-plan
    loss 8.1 → 5.6 once fixed). Fixed in both (`AimHold`): the field core holds its heading inside
    half a body radius; the grid core, whose centre is not pinned by any anchor, holds its heading
    inside 1.5 radii and STATION-KEEPS there (sidles back without turning). Harness 6b / G7b assert
    < 5° a minute. **If the research ever adds swimming, this is the first thing it will hit.**

### 7.1 Findings from the grid species (hgrid2 in the game)

14. **The port reproduces hgrid2.** Research mode (the model exactly as the research runs it) lands
    in hgrid2's own range under the unchanged scorer (§8.5: own-plan means 7.9 / 4.7 / 4.3 / 7.7 vs
    Python's 6.7 / 4.6 / 5.0 / 7.4 over 8 seeds) and its feel metrics match to the second decimal
    (jerk_rel 0.598 vs 0.597, coherence 0.565 vs 0.571, jitter 1.094 vs 1.098). The whale sits ~1.2
    above Python's mean on every seed while the pufferfish sits ~0.6 below; no port difference was
    found that explains either (the plan data were checked to 5e-4, the dynamics line by line). Worth
    a look from the research side: the whale is at the bar's edge in BOTH implementations.
15. **One domain makes the grid model easier, not harder.** Collapsing the three domain slots to
    one (the game's one-colour law) means a tadpole competes with every same-ELEMENT tadpole for the
    plan's sites instead of only its own domain's; scored against the one-domain plan, game mode
    lands at 5.1 / 1.6 / 3.4 / 3.9 with 32/32 passes. The domain sort was the hard part of hgrid2.
16. **The grid model needs no dwell.** The field core waits `Dwell` (12 steps) before committing a
    new majority; hgrid2 commits the step a new element leads. In the game that is fine with a
    lock (`GridPlanLock`, 30 steps = 3 s) to stop a near-tie flickering — harness G4: one commit,
    no flip-back, on all four plans.
17. **Without molting, a morph leaves a surplus that does not go away.** The research corrects a
    morph's composition by withering misplaced surplus tadpoles (hunger). The game cannot (§8.3), and
    the grid model never molts, so after a morph the old majority's leftovers drift to the edge of
    the new body and stay until something eats or shoots them — e.g. a jellyfish of 100 where the
    plan holds 88. It reads (to us, headless) as debris clinging to a new creature; whether that is
    organic or a bug is a judgement for play.
18. **Feel, in numbers** (`swarm_feel.metrics`, mean over plans and seeds, grown bodies): the field
    core in the game is the "too clean" model the lead described — coherence 0.776 (lock-step),
    jitter 0.656 (rigid), jerk_rel 0.130, and **9.4% of members stuck** (a bug-like freeze) — while
    the grid core is 0.574 / 1.023 / 0.572 / 0.000 stuck, matching Python hgrid2. The metric that
    separates them most is `stuck`: the field model's mistakes are frozen members, the grid's are
    members still searching.
19. **Cost.** hgrid2's grid work is per STEP, not per member: ~0.6 ms/step for a 76-tadpole
    dragonfly and ~1.2 ms for a 192-tadpole whale on CoreCLR, against the field core's 0.1 and 0.9.
    The fixed part is the 16³ grid (splat, blur, deficits); the plan fields are cached per plan and
    frame (770 KB a frame). A research model that wants to be cheaper in the game should shrink G or
    run the coarse grid every other step.

---

### 7.2 Findings from the sort species (emergent cell sorting in the game)

20. **The port reproduces sort, a little better than the original.** Research mode under the unchanged
    scorer, 8 seeds: own-plan means **1.43 / 2.44 / 1.01 / 4.00** (whale / jellyfish / pufferfish /
    dragonfly) against Python sort's **1.57 / 2.70 / 1.12 / 4.72**; 32/32 pass both. The dynamics are a
    line-by-line port; what differs is the WELL CODE — its k-means starts from `System.Random(1234)`
    where Python's starts from `numpy.default_rng(1234)`, so the wells are a different (equally valid)
    fit. The dragonfly varies most by seed in both (C# 3.0–5.7, Python 3.5–5.1). **For the research:**
    the code's k-means start alone moves the score this much, so the code is a free variable worth
    searching (several starts, keep the best), not a fixed input.
21. **One region makes sort easier too (finding 15 again).** Against the one-domain plan the game
    lands at **1.55 / 1.83 / 1.56 / 4.32**, 32/32. The jellyfish improves (2.44 → 1.83: no region term);
    the pufferfish gets worse (1.01 → 1.56) because with one region its 131 Charge share ONE code of at
    most 12 wells where the research split Charge across regions into up to 24. Code size is a
    resolution dial: K = 24 with one well per 3 units takes the game to 1.25 / 1.40 / 0.84 / 3.52 — but
    a finer code is closer to slots, i.e. more designed. The game ships the research's K = 12 / 4.
22. **Continuous molting does NOT defeat morphing here — finding 3 was about the field model's RULE,
    not about molting.** Sort calls a class surplus only above its plan COUNT (absolute), so killing a
    majority creates deficits and never a surplus: there is nothing to molt back into the majority.
    Harness S4: all four plans morph with one commit while molting runs every step. The field model
    molts against a PROPORTIONAL surplus, which is what turned its minority into the majority.
23. **The lossless corrector works with no food at all.** A dragonfly killed into a jellyfish, unfed:
    the ~10 Time members over the jellyfish's count molt into Space and Charge (10 steps each) until the
    surplus is 0; headcount unchanged (S5). This is the game-legal composition corrector hgrid2 needed a
    hunger cull for (finding 17): **sort is the only model of the three that is accurate, lossless AND
    has no imposed death.**
24. **The code rides the body.** Read in the body frame (centroid + heading + inflation) and fed the
    well's own animation, members stay on their wells while the body swims and turns (median distance
    to their well 3.12 voxels at rest, 3.13 worst while swimming a 90° turn — S8). A well being a FIXED
    SET OF PLAN UNITS is what makes this free: its centre in any frame is theirs, so the code animates
    with no new fitting. The research's code is frame 0 only; this is the cheapest way to give it motion.
25. **Feel: the motion layer made it a machine, a little noise made it alive, and one flaw is the
    model's own.** With the research's settings plus animation, the game body moved in lock-step —
    coherence 0.84, jerk_rel 0.18 (under the organic floor 0.2) and 8% `stuck` (all of it the
    jellyfish's still tentacle wells while the bell pulses): members ride their wells like slots. The
    grid core's per-step noise (0.1 voxels) fixes all three (0.56 / 0.63 / 0.000) for ~0.1 of loss. What
    is left outside the organic band is PLANARITY: sort packs flatter than its plan — planar excess
    **0.28** in the game, **0.16** C# research, **0.26** Python sort — so it is the model, not the port:
    all-repulsive adhesion inside Gaussian wells lays members in sheets. The grid core is the only model
    inside the band. Widening the wells (`cov_scale` 1.3) takes it to 0.20. **For the research:** a
    planarity term in the next search.
26. **Cost: the cheapest model of the three, by far.** 0.05–0.16 ms/step grown (pufferfish 0.13, whale
    0.16) against the grid's 0.5–1.1, the field's 0.1–0.9 and Python sort's 1.4–4.1. The work is per
    MEMBER (one 3x3 well evaluation + a neighbour pass over a hash grid) with no grid and no
    assignment. Measured ZERO self-inflicted deaths over every C# run (64 scored runs + the harness).

### 7.3 Findings from round 5 (the lossless grid and the evolved rule in the game)

27. **The pre-round-5 grid "research mode" was not faithful hgrid2.** Porting combo forced a second
    reading of hgrid2, and the earlier C# was missing four of its pieces: the MIGRANTS (a member stranded
    in an unwanted cell walks to the nearest wanted one), `dmap_low`, the 60-step plan lock (it ran 30),
    and `sigma_rel` (the fine bump width as 1.2 x the plan's OWN mean neighbour spacing - whale 2.81,
    jellyfish 5.07 - where the port used a fixed 3.5). Finding 14's unexplained whale gap (C# 7.93 vs
    Python 6.66) is plausibly this; with the pieces in, research-mode own-plan losses fall to 1.2-1.5
    (whale) under combo. **For the research:** the per-plan `sigma_rel` is load-bearing and easy to drop.
28. **combo ports cleanly and keeps hgrid2's feel.** Research mode under the unchanged scorer passes
    15/16 at every seed on G16 and 16/16, 14/15, 14/16 on G8, against Python combo's 16/16, 16/16, 14/16
    (G16) and 16/16, 15/16, 15/16 (G8). Every C# failure is a switch INTO Time or into Space sitting
    just over the bar (8.0-9.2); the Python fails the same kind. Feel is unchanged from hgrid2 (jerk_rel
    0.57, coherence 0.63, stuck 0, osc 0.03).
29. **G8 costs half and scores the same.** At G = 8 (cell 12) the grid reads the same: game 12/13 at
    every seed, own-plan 1.1-1.3 / 1.0 / 1.3-1.6 / 1.9-2.0, against G16's 12-13/13 and 1.0-1.2 / 0.8-1.0 /
    1.2-1.3 / 2.0; grown cost 0.70-0.74 ms/step for the big bodies (G16 1.05-1.12) and 0.21-0.23 for the
    small (G16 0.62-0.63). The coarse grid's job is the gross distribution; the fine morphogen carries the
    shape. The game ships G8.
30. **Finding 17 is gone.** After a morph the old majority's surplus now molts: mass -> space, the body
    ends at composition error 0.045 with 0% strays against the old core's 0.840 and 41%. A swarm that is
    SHORT after a morph (time -> space leaves 40 of 88) molts nothing it does not need and waits for food:
    no element over its plan count, which is the lossless rule.
31. **The one game failure is a regrowth PACE, not a composition error.** Game mode fails `time -> mass`
    on 2-3 of 3 seeds (loss ~43): a 76-member dragonfly culled to Mass keeps ~9 members, and with laying
    capped at 3 a step and held after the kills it reaches 115-158 of the whale's 192 in the yardstick's
    240 steps. Research mode (uncapped, free laying) passes it. In play that is "a dragonfly turned whale
    takes ~30 s of feeding to fill out", which is the funded-growth design, not a defect.
32. **G2 reproduces exactly; its feel in the game had two traps, both of the research's own kind.** The
    network and its perception match Python to float32 rounding (E1), and research mode lands on Python
    evofate's feel to two decimals (jerk_rel 2.432 vs 2.435, jitter 2.562 vs 2.574, coherence 0.394 vs
    0.401). But the GAME's swim broke it twice. (a) Drifting every member toward the swim target on every
    step made a member G2 had just moved against the swim back up on its idle step: `osc` 0.355 (research
    0.05) - exactly the "pulling on the idle steps reverses the motion" defect the research's `sync`
    removed, re-entering through a game layer. Fix: the swim obeys sync (a member moves only on the steps
    its network fires, x 2). (b) Station-keeping cancelled the body's collective drift, which is part of
    the research's motion: members fell to half the research's speed and 13% of a whale's read as frozen
    (`stuck`). Fix: a free zone (0.75 radii) inside which the body drifts as the network moves it, LATCHED
    so it returns to half the zone before drifting again (unlatched, it parked on the edge and the swim
    chattered on and off - fired-to-fired reversals, osc 0.19). Final game feel: osc 0.055, stuck 0.007.
    **For the research:** any designed motion added to a fire-rate network must follow the fire mask, and
    the network's "alive" includes whole-body drift - a host that holds the body still will make it read
    dead.
33. **evofate in the game is more accurate than in the research.** Game mode passes 13/13 at every seed
    (own-plan 1.9-2.1 / 3.2-3.5 / 2.3-2.4 / 6.8-6.9) against research mode's 10-11/13 and Python's 11-12/13:
    the one-domain plan removes the region term the evolved rule was weakest at (finding 15, a third time).
34. **evofate is the dearest model by a factor of four, and the network is 80-90% of it.** 0.74 ms/step
    for a grown jellyfish and 1.69 for a whale (CoreCLR, SIMD), **1.58 / 3.73 on the scalar path** -
    which is what Unity's Mono runs, since it does not hardware-accelerate `Vector<T>`. Every step half the
    members run a 232-192-192-35 MLP: ~14 us a pass with SIMD, ~36 without. Python evofate (torch,
    batched) is 5.6 ms/step. The cheapest further win is not SIMD but a smaller network (a distilled
    student) or a lower fire rate in the game; the research owns both.
35. **The neighbour hash double-counted.** Every core walks the 27 cells around a member through a hash
    of 4,096 buckets; two of those cells can share a bucket (0.5% of query cells), and the member's
    neighbours there were counted twice - in perception, separation, collision. Fixed once in
    `SwarmCoreShared.NeighbourBuckets`. Fixing it also exposed a latent field-core bug: its body parked
    exactly ON its re-aim threshold (it cruises until 0.5 radii, then stops), so any change in its
    trajectory flipped it across and it re-aimed every few steps (harness 6b: 11.9 deg a minute). The
    arrival is now latched (re-aim only past twice the hold). **Finding 13 has a second half: a hold
    threshold needs hysteresis, or the body parks on it.**

## 8. The second species: the grid swarm (`SwarmGridCore`, research `hgrid2`)

The lead's verdict on the field model: *"the transitions are fun, but it has lost too much organic
imperfection; its mistakes feel like bugs, not emergence."* On the grid morphogen family: *"an
excellent direction: both accurate and organic."* Its second round, **hgrid2**, was the first LOCAL
model to pass the research's tier 1 under the loss-8 bar. This is that model, in the game.

### 8.1 How it differs from the field swarm

| | field (`SwarmFieldCore`) | grid (`SwarmGridCore`) |
|---|---|---|
| where a tadpole goes | a SLOT the swarm assigns it (greedy assignment over sorted costs) | nowhere in particular: it climbs its class's DEFICIT field |
| what it reads | its slot's position and velocity | only fields at its own position |
| shape control | arrive-to-slot + boids | a coarse 16³ grid of class deficits riding the body + a fine per-class morphogen (a Gaussian bump per wanted site minus one per live tadpole of the class) + feed-forward of the plan's own motion |
| composition | molting (a member changes element) in a settle window + laying toward the plan's element deficit | laying INTO its class's deficit (chance ∝ the deficit; a quarter take the most-wanted element); never molts |
| plan switch | majority must lead `Dwell` steps; then a swirl morph | commits the step a new majority leads; held by a 3 s lock |
| imperfection | rare and mechanical (a stuck member; lock-step motion) | constant and local (members jostle for sites, the interior shuffles) |

Everything else is shared, unchanged: funded laying, the stomach, feeding, starvation, swimming in
a band, the vessel reaction (the grid core reuses the field core's startle / flee / mob / inflate
layer verbatim), the kill path, hearts, crystals, continuity of existence, the glue, the prefab.

### 8.2 One step

1. **Plan** — the live majority element names the plan (`hgrid_boid.decide_plan`); a switch emits
   `Switched` unless the current plan is still inside its `Lock`.
2. **Coarse grid** — the plan frame's field (wanted density per element × slot, plus the looks:
   prism, Charge tier, facing, spindle), rasterised once per (plan, frame) and cached, is mapped to
   (element × DOMAIN) through the slot→domain map; the live tadpoles are splatted per class and
   blurred; deficit = wanted − actual.
3. **Desire** — each tadpole: `KClass` × its own class's deficit gradient (only if the plan has room
   for its class anywhere) + `KTotal` × the all-class deficit gradient + a home pull if it sits
   where nothing is wanted + noise.
4. **Vessel reaction** (game) — startle / relay / flee / mob from the field core; startle damps the
   desire and raises the top speed. Then persistence and the element's top speed.
5. **Swim** (game) — far from its goal the body swims nose-first; near it, it station-keeps (§8.4).
6. **Collision + membrane** (`swarm_nca`'s designed boid), **looks** eased toward the field's
   attributes, **hatching**, **hunger**.
7. **Laying** into the deficits (`hgrid_boid._lay`), funded and held while wounded (game).
8. **Fine morphogen** (`hgrid2_model.fine_disp`) — the per-class bump field, its gain ramped by how
   settled the body is, plus feed-forward; clamped at the element's top speed.

### 8.3 Ecology decision: hunger never kills (no imposed death)

hgrid2 corrects composition by STARVING misplaced surplus: a tadpole whose class the whole swarm
holds 15% more of than the plan, sitting where its class is not wanted, gains hunger 0.04 a step
and withers at 1.0 — about 2.5 seconds at 10 Hz. Run in the game, that is a **timer cull of a fed
animal**: nothing about it is starvation (the swarm may have a full stomach), and CLAUDE.md's
no-imposed-death invariant forbids it (`/ecology`: populations are bounded by consumption and
starvation, never an imposed clock).

**Decision (conservative):** the grid core still COMPUTES hunger exactly as hgrid2 does, but in the
game (`SwarmGridParams.HungerKills = false`, what `SwarmFauna` always builds) **hunger never kills
anything**. The ONLY self-inflicted death remains the host's starvation: when the swarm has gone
`StarvationSeconds` without a meal, it sheds one member every `ShedIntervalSeconds`, and hunger
only decides WHO — the hungriest (most misplaced surplus) member first
(`ISwarmCore.StarvationVictim`). That is starvation in the plain sense (the swarm is unfed) with the
research's rule picking the victim, and it holds the law with no exception. The research behaviour
is kept behind `HungerKills = true` for the harness only (research mode); the event it raises
(`Starved`) is still routed to the sealed death path so it could never be silent.

**Cost, stated:** after a morph, the old majority's surplus is not culled — it drifts to the edges
and persists (finding 17). A fed grid swarm can therefore carry more members of an element than
its plan wants; laying never adds to a class with no deficit, so the overshoot is bounded by what
the morph left behind, and the cap (192) still holds.

### 8.4 What the game changes in hgrid2, and why

| | research | game | why |
|---|---|---|---|
| domains | three slots, mapped to domains | ONE domain — every slot → domain 0 | one-colour fauna law (§2) |
| hunger | kills at 1.0 | picks the starvation victim only | §8.3 |
| laying | free | funded (`TryFund`, the field core's rule) + `GridLayMaxPerStep` 3 + the wounded-swarm hold (`KillLayHoldSeconds`) | mass is conserved; a morph must stay reachable against a fed swarm (G4b) |
| plan lock | 0 | 30 steps (3 s) | the grid commits on the tipping kill; a near-tie must not flicker |
| frame | fixed world axes | the plan turns to the body's heading | the creature swims nose-first |
| grid centre | snapped to whole cells | the exact centroid | a swimming body would see its target jump a cell at a time |
| goal | — | far: swim along the heading toward it; within 1.5 radii: hold heading, station-keep | finding 13 |
| seed | 16 in a knot | `SeedMembers` (96) in a knot, clamped to the plan's size | the overtune pass |
| capacity | 280 | 192 (the largest plan) | the collider budget is stated per member |
| vessel reaction | none | the field core's predator layer | the brief; and so a feel comparison compares bodies, not reactions |

### 8.5 Proof

**Accuracy** — `python3 Tools/Build/swarm_core_harness/score_grid.py` (the shipped C# is compiled,
run, and its exported states scored by the research's unchanged `swarm_nca.swarm_loss`, default
`LossCfg`; bar 8). Own-plan loss per seed 7, 23, 41, 108, 209, 310, 411, 512:

| | whale | jellyfish | pufferfish | dragonfly |
|---|---|---|---|---|
| **Python hgrid2** (reference, same seeds) | 6.66 (6/8 pass) | 4.61 (8/8) | 4.95 (8/8) | 7.44 (5/8) |
| **C# grid, research mode** (the port check) | 7.93 (3/8) | 4.74 (8/8) | 4.33 (8/8) | 7.72 (5/8) |
| **C# grid, game mode** (what ships; one-domain plan) | 5.14 (8/8) | 1.59 (8/8) | 3.35 (8/8) | 3.87 (8/8) |

Research mode is the apples-to-apples check: same seed protocol (16 tadpoles, randn × 2), same
240 steps, same scorer. Game mode differs in the ways §8.4 lists (notably a 96-tadpole seed and
one domain) and is scored against the one-domain version of each plan (every unit's slot set to 0 —
a different Target handed to the same function), because the domain term would only measure that
the game dropped domains. The brief's own-plan reference (6.1 / 4.8 / 5.5 / 7.2, seed 7, 3 samples)
is a different seed protocol from the per-seed table above; the Python column is the like-for-like.

**Feel** (`swarm_feel.metrics` on a 64-step window of each grown body, mean over plans and seeds):

| | speed | jerk_rel | planar | coherence | jitter | phase | stuck | osc |
|---|---|---|---|---|---|---|---|---|
| Python hgrid2 | 0.198 | 0.597 | 0.419 | 0.571 | 1.098 | 0.821 | 0.000 | 0.033 |
| C# grid, research | 0.197 | 0.598 | 0.428 | 0.565 | 1.094 | 0.822 | 0.000 | 0.034 |
| C# grid, game | 0.209 | 0.572 | 0.460 | 0.574 | 1.023 | 0.546 | 0.000 | 0.031 |
| C# **field**, game | 0.404 | 0.130 | 0.500 | 0.776 | 0.656 | 0.777 | **0.094** | 0.028 |

**Cost** (CoreCLR, Release, grown bodies, game mode): whale ~1.2 ms/step, pufferfish ~1.1, jellyfish
~0.7, dragonfly ~0.6 — against the field core's 0.9 / 0.9 / 0.15 / 0.1 and Python hgrid2's ~13. At
10 Hz a grid whale is ~12 ms of CPU per second. **The overtuned cell runs 16 grid swarms**: grown,
that is ~0.2 s of CPU per second on CoreCLR before Mono's slowdown — a real frame-time risk, and
the reason `QA-SWARM-GRID` asks for a Profiler capture. Dials, cheapest first: `SWARMS_PER_BAND`,
`GridSize` (12 roughly halves the grid work), `TickHz`. Memory: the plan fields are cached per plan
and per frame, shared by every swarm — 770 KB a frame, 6.2 MB a plan, built on first use.

**Colliders at full size:** unchanged from the field swarm — **one heart collider and one body
prism per member**, cap 192, so a full grid whale is 192 + 192 and the cell's ceiling is the same
5,008 always-on hearts (§4.1).

**Asserted** (harness `G1`–`G9`, all green): research growth of every plan; game growth to ≥ 85% of
every plan with its own majority; an unfed swarm lays nothing and a meal lays only what it pays for;
selective kills morph all four plans with ONE commit; a fed swarm under a kill burst morphs only
with the lay hold; hunger never kills in game mode and picks the starvation victim; the vessel
reaction (the pufferfish's threat rises); swimming to a target; station-keeping (< 5° a minute);
the band.

### 8.6 Files

| file | role |
|---|---|
| `Assets/.../Swarm/SwarmGridCore.cs` | the core and `SwarmGridParams` |
| `Assets/.../Swarm/ISwarmCore.cs` | the interface; `SwarmModel` |
| `Assets/_SO_Assets/Swarm Fauna/SwarmGridFaunaConfig.asset` | `Model: 1` + the grid parameters |
| `Assets/_Prefabs/FloraAndFauna/SwarmGridFauna.prefab` | the grid anchor (references the grid config) |
| `Tools/Build/swarm_core_harness/GridHarness.cs` | the asserted tests + the state export |
| `Tools/Build/swarm_core_harness/score_grid.py` | the unchanged-scorer comparison (needs torch; reads the research code off its branch) |
| `Tools/Build/swarm_plans.py` | now also bakes each unit's slot and every frame's prism / tier / spindle (the grid's coarse field rasterises them) |

---

## 9. The third species: the sort swarm (`SwarmSortCore`, research `sort`)

The lead on the two before it: the field model's transitions are fun but *"it has lost too much
organic imperfection; its mistakes feel like bugs, not emergence"*; the grid model is accurate and
organic, but its composition corrector had to be switched off in the game (no imposed death), so after
a morph the old majority's surplus clings to the new body as debris (finding 17). The research's
`sort` direction (emergent cell sorting) passed tier 1 at the loss-8 bar on every seed tried, and its
corrector is **lossless by design**: a surplus member MOLTS into a missing element of its own region,
a member with no region may TRANSFER, and nothing dies on a clock. Its own recommendation was to put
its fate-committed positional code under the field model's motion layer — which the game already has.

### 9.1 How it differs from the other two

| | field | grid | **sort** |
|---|---|---|---|
| where a tadpole goes | a slot the swarm assigns it | nowhere: it climbs its class's deficit field | the ONE well of its type it committed to at birth (its FATE: the well its type under-occupied then) |
| what it reads | its slot | fields at its own position | its well (positional information, in body coordinates) + its neighbours' TYPES (differential adhesion) |
| shape control | arrive + boids | a 16³ deficit grid + a fine per-class morphogen | Gaussian wells (≤ 12 per element, ≤ 1 per 4 units) + collision + adhesion (unlike types repel harder) + Potts swaps |
| composition | lays toward the plan; molts in a settle window | lays into deficits; never molts; surplus lingers | a joint homeostat lays; surplus MOLTS, always (absolute counts — §9.3) |
| plan switch | dwell 12, then a swirl morph | commits on the tipping kill, 3 s lock | dwell 12, then the survivors re-sort and the surplus molts |
| imperfection | rare and mechanical | constant and local (members jostle for sites) | tissues with sharp borders; members migrate across the body to their wells |
| cost (grown, CoreCLR) | 0.1–0.9 ms/step | 0.5–1.1 | **0.05–0.16** |

Shared and unchanged: funded laying, the stomach, feeding, starvation (the host's decision), swimming
in a band, the vessel reaction (now one copy, `SwarmCoreShared`), the kill path, hearts, crystals,
continuity of existence, the glue, the member prefab.

### 9.2 One step

1. **Plan** — the hatched majority names the plan; a new majority must lead `SortDwell` (12) steps,
   contested meanwhile (no laying, no molting); commit emits `Switched`.
2. **Regions** — (research only) the swarm re-picks the domain → region map from its census every 10
   steps. The game has one region.
3. **Hatching** — an egg hatches after 3 steps.
4. **Fate** — a member whose fate is stale (newborn, just molted, new plan, new region) commits to the
   well of its type with the largest `w·n − occupied` (+ a 1e-3 tie-break).
5. **Positional information** — the member climbs its fated well's log-density (`−k_well · Σ⁻¹(x − μ)`,
   capped at `well_clip`), read in BODY coordinates: centred on the swarm's centroid, yawed onto the
   heading, scaled by the pufferfish's inflation, the well riding the plan's animation (game). An orphan
   (a type the plan has no wells for) climbs the best mixture of the whole body.
6. **Neighbours** — collision under `R0`; differential adhesion inside `RAdh` (same type −0.050, same
   element other region −0.037, same region other element −0.027, neither −0.064: all repulsive,
   unlike harder); Potts swaps for touching pairs that would each sit better in the other's spot.
7. **Move** — the vessel reaction (startle damps the well pull, raises the top speed, adds the flee),
   the game's noise, inertia 0.69, the element's top speed. Then the body swims (game), the membrane.
8. **Molts in progress** advance (game: 10 steps; the glue animates the heart re-forming).
9. **Composition** (unless contested) — the homeostat lays (funded, held while wounded), then a
   surplus member may begin a molt.

### 9.3 Molting, and why it is always on here

A member of a SURPLUS class — more of its element (in its region) than the plan's COUNT — re-forms its
crystal into the least-filled element of its region, at `SortMoltRate` (0.03 per member per step); if
its region has no deficit it may TRANSFER to the neediest region (research; the game's one region makes
transfer inert). No molt may let a non-majority element tie the majority. The field core had to
confine molting to a settle window after a morph (finding 3) because its surplus is PROPORTIONAL: kill a
whale's Mass and every other element becomes "too many" in proportion and molts into Mass, so the body
shrinks instead of morphing. Sort's surplus is ABSOLUTE, so a kill campaign creates only deficits and
nothing can molt back into the majority (harness S4: all four plans morph, one commit each, molting
on). Molting therefore runs at all times, and what it buys is the thing the grid swarm lacks: after a
morph the old majority's leftovers become the new body's missing parts (finding 23) — accurate,
lossless, no imposed death.

Molting is still the relaxed constraint flagged in §2 (a lifeform changing its element without a
death). It animates — `MoltBegan` → the heart shrinks away over `MoltHeartSeconds`, re-forms as the
new element, grows back; the body prism re-forms — and while it runs the member already steers and
counts as what it is becoming. Off-switch: `SortMoltRate` 0.

### 9.4 What the game changes in sort, and why

| | research | game | why |
|---|---|---|---|
| regions | three domains → regions | ONE region; a type is an element | one-colour fauna law (§2) |
| laying | free | funded (`SwarmCoreShared.TryFund`) + `SortLayMax` 5 + the wounded-swarm hold | mass is conserved; a morph must stay reachable against a fed swarm (S4b) |
| molt | instant | 10 steps, animated (`MoltBegan`/`MoltDone`) | continuity of existence |
| the code's frame | world axes, frame 0 | the body frame (centroid, heading, inflation); each well rides the plan's animation (`SortFramePeriod`), with feed-forward 1 | the creature swims nose-first and animates (finding 24) |
| look | the type's mean (`well_look` 0) | each member wears its fated WELL's look (`well_look` 1) | the jellyfish's shielded bell and the pufferfish's spines sit where the plan puts them |
| noise | 0 | 0.1 voxels/step | without it members ride their wells like slots (finding 25) |
| goal | — | far: swim nose-first; within 1.5 radii: hold heading, station-keep | finding 13 |
| seed | 16 in a knot | `SeedMembers` (96) in a knot | the overtune pass |
| capacity | 280 | 192 | the collider budget is stated per member |
| vessel reaction | a simple flee (look) | the field core's predator layer | so a comparison compares bodies, not reactions |

### 9.5 Proof

**Accuracy** — `python3 Tools/Build/swarm_core_harness/score_sort.py --seeds 7,23,41,108,209,310,411,512`
(the shipped C# compiled, run, its exported states scored by the research's unchanged
`swarm_nca.swarm_loss`, default `LossCfg`; bar 8). Own-plan loss, mean over the 8 seeds:

| | whale | jellyfish | pufferfish | dragonfly | pass | ms/step grown |
|---|---|---|---|---|---|---|
| **Python sort** (reference, same seeds) | 1.57 | 2.70 | 1.12 | 4.72 | 32/32 | 1.4–4.1 |
| **C# sort, research mode** (the port check) | 1.43 | 2.44 | 1.01 | 4.00 | 32/32 | 0.03–0.13 |
| **C# sort, game mode** (what ships; one-domain plan) | 1.55 | 1.83 | 1.56 | 4.32 | 32/32 | 0.05–0.16 |
| C# grid, game mode (for comparison) | 5.14 | 1.59 | 3.35 | 3.87 | 32/32 | 0.54–1.06 |

**Feel** (`swarm_feel.metrics`, 64-step window of each grown body, mean over plans and seeds; ORGANIC
= the research's calibrated band `swarm_feel.BAND`):

| | speed | jerk_rel | planar excess | coherence | jitter | phase | stuck | osc | band |
|---|---|---|---|---|---|---|---|---|---|
| Python sort | 0.020 | 0.899 | 0.262 | 0.687 | 0.675 | 0.090 | 0.000 | 0.035 | out (planar) |
| C# sort, research | 0.019 | 0.799 | 0.160 | 0.761 | 0.637 | 0.113 | 0.000 | 0.016 | out (planar) |
| **C# sort, game** | 0.192 | 0.633 | 0.278 | 0.555 | 0.846 | 0.809 | 0.000 | 0.016 | out (planar) |
| C# grid, game | 0.209 | 0.572 | 0.000 | 0.574 | 1.023 | 0.546 | 0.000 | 0.031 | **ORGANIC** |
| C# field, game | 0.404 | 0.130 | 0.034 | 0.776 | 0.656 | 0.777 | 0.094 | 0.028 | out (jerk_rel, stuck) |

**Lossless** — zero members vanished without being killed in all 64 scored C# runs (32 research, 32
game) and across every sort test in the harness (S6 counts it the way `Tools/NCA/scorecard.py` does);
Python sort's own scorecard: 0 deaths.

**Colliders at full size:** unchanged — one heart collider and one body prism per member, cap 192;
the cell's ceiling is the same 5,008 always-on hearts (§4.1). **CPU:** §4.1's table.

**Asserted** (harness S0–S10, all green): the code builds for every plan; research growth; game growth
to ≥ 85% of every plan with its own majority; an unfed swarm lays nothing and a meal lays at most what
it pays for; selective kills morph all four plans with ONE commit (molting on); a fed swarm under a kill
burst morphs only with the lay hold; the lossless corrector (S5); zero self-inflicted deaths (S6); the
pufferfish's threat rises; swimming to a target with members on their wells; station-keeping (< 5° a
minute); the band.

### 9.6 Files

| file | role |
|---|---|
| `Assets/.../Swarm/SwarmSortCore.cs` | the core, `SwarmSortParams`, `SwarmSortCode` (the wells and looks, built once per plan and shared) |
| `Assets/.../Swarm/ISwarmCore.cs` | `SwarmModel.Sort`; `SwarmCoreShared` (vessel reaction, funded laying) |
| `Assets/_SO_Assets/Swarm Fauna/SwarmSortFaunaConfig.asset` | `Model: 2` + the sort parameters (every config carries them) |
| `Assets/_Prefabs/FloraAndFauna/SwarmSortFauna.prefab` | the sort anchor (references the sort config) |
| `Tools/Build/swarm_core_harness/SortHarness.cs` | the asserted tests (S0–S10) + the state export |
| `Tools/Build/swarm_core_harness/score_sort.py` | the unchanged-scorer comparison with the Python sort, the grid and field feel, the lossless count (needs torch, numpy, scipy; reads the research code off its branch) |
| `Tools/Build/swarm_core_harness/score_sort_results.txt` | the raw 8-seed output behind §9.5 |

---

## 10. Round 5: the grid swarm made lossless (`SwarmGridCore`, research `combo`)

### 10.1 What changed

The grid swarm's known flaw (finding 17) was that a morph left the old majority's surplus clinging to
the new body: hgrid2 corrects composition by withering misplaced surplus, which the game forbids
(§8.3), so the game had no corrector at all. The research's `combo` (Tools/NCA/combo_model.py) makes
hgrid2 lossless by MOLTING instead, and that is now the grid core:

| piece | what it does |
|---|---|
| molt clock | every member carries its own rate factor (0.5-1.5, seeded); a member of a class in SURPLUS accumulates toward a molt at `MoltRate` x its factor, so molts are staggered, never a wave |
| quotas | per step, at most the class's EXCESS may molt out and at most each class's DEFICIT may molt in; a guard keeps a class from molting below its want; slack 2 for elements a plan wants <= 2 of |
| ratio target 2 | spare capacity takes the body's GLOBAL residual element mix, so a body that is short stays proportionate |
| lay cap | no egg while the live count already equals the plan's whole grid integral |
| migrants | a member stranded where its class is not wanted walks to the nearest cell that wants it (k_mig 1, threshold 0.3, reach 40) |
| sigma_rel | the fine bump width is 1.2 x the plan's own mean neighbour spacing (finding 27) |
| `orphan_proxy`, `transfer2` | ported, **inert with one domain**: they steer a member whose class the plan has no room for toward a domain proxy, and every game plan holds all four elements in its one domain, so no class is ever an orphan |

The game animates a molt like the sort core (`MoltBegan` .. `MoltDone` over `GridMoltSteps` = 10: the
heart shrinks away and re-forms as the new element). Hunger still never kills (§8.3).

### 10.2 Order of one step

Python's order, kept: decide plan -> coarse step -> lay (capped) -> molt corrector -> fine morphogen ->
migrants. The molt corrector replaces the legacy hunger loop whenever `GridLossless` is on.

### 10.3 G = 8, and why the cell ships it

`GridSize` 8 with `GridCell` 12 covers the same volume as 16 x 6 with an eighth of the cells. Measured
(§10.4, finding 29) it scores the same in game mode and costs ~0.7 ms/step for a whale against ~1.1.
The coarse grid only has to say WHERE each element is short; the fine morphogen, whose width is per
plan (sigma_rel), carries the shape. **Default: G8**, and the half of the grid CPU it frees is what pays
for the evofate band (§11.4).

### 10.4 Proof

`python3 Tools/Build/swarm_core_harness/score_combo.py --seeds 7,23,41 --samples 3 --modes
research16,research8,game16,game8` - the shipped C# runs the research's own yardstick (`swarm_eval`:
4 own-plan tests + 12 switches by `cull_to`, 3 samples each, majority rule, loss-8 bar) and the records
are scored by the UNCHANGED `swarm_nca.swarm_loss` and `swarm_eval._passes`. Game mode is scored
against the one-domain plans. Python combo's numbers are its own published scorecard (same seeds).

| | seed 7 | seed 23 | seed 41 | own-plan (whale / jellyfish / pufferfish / dragonfly), seed 7 |
|---|---|---|---|---|
| Python combo G16 | 16/16 | 16/16 | 14/16 | |
| Python combo G8 | 16/16 | 15/16 | 15/16 | 2.26 / 2.33 / 3.23 / 3.46 |
| **C# research16** | 15/16 | 15/16 | 15/16 | 1.44 / 1.21 / 2.04 / 3.84 |
| **C# research8** | 16/16 | 14/15 | 14/16 | 1.26 / 1.19 / 2.29 / 4.31 |
| **C# game16** | 12/13 | 12/13 | 13/13 | 1.15 / 0.95 / 1.31 / 1.98 |
| **C# game8** (ships) | 12/13 | 12/13 | 12/13 | 1.08 / 0.99 / 1.60 / 1.92 |

(`/13` and `/15`: the yardstick marks a switch n/a when the cull would leave fewer than 6 members.
Game fails are all `time -> mass`, finding 31.) **Zero self-inflicted deaths** over all 576 records.
**Feel** (swarm_feel, grown bodies): game8 speed 0.207, jerk_rel 0.567, coherence 0.648, jitter 0.875,
stuck 0, osc 0.029 — inside the organic band like hgrid2. **Harness:** G1–G11 green; G9 costs (CoreCLR,
grown, game): G16 1.12 / 1.05 / 0.63 / 0.62, **G8 0.70 / 0.74 / 0.23 / 0.21**, pre-round-5 0.82 / 0.75 /
0.40 / 0.38 ms/step (pufferfish / whale / jellyfish / dragonfly). Raw: `score_combo_results.txt`.

### 10.5 Files

| file | role |
|---|---|
| `Assets/.../Swarm/SwarmGridCore.cs` | the combo corrector (`MoltCorrector`, `RatioTarget2`, `SteerDomains`, `Migrate`, `SigmaOf`, the lay cap) |
| `Assets/.../Swarm/SwarmFaunaConfigSO.cs` | `GridSigmaRel`, `GridMigrate`, `GridLossless`, `GridMoltRate`, `GridMoltSteps`, `GridLayCap`; `GridSize` 8 / `GridCell` 12 |
| `Tools/Build/swarm_core_harness/GridHarness.cs` | G5 (the corrector), G9 (cost at G16 / G8 / legacy), G10 (finding 17 before/after), G11 (zero self-deaths), the yardstick export |
| `Tools/Build/swarm_core_harness/score_combo.py` | the unchanged-scorer yardstick for every C# mode (grid and evofate) |

---

## 11. The fourth species: the evofate swarm (`SwarmEvoFateCore`, research `evofate`)

### 11.1 What it is

The lead liked the research's EVOLVED rule (a trained network, G2, plus a CMA-ES behaviour genome)
for its motion, and it did not sort: its outlines were right and its elements sat in the wrong places.
`evofate` gives it a FATE — sort's mechanism — and that is this core:

| layer | source | what it does |
|---|---|---|
| motion | **learned** - G2's trained weights (`results/swarm_coevo_g2/rule.pt`, exported float32 as `results/live/evo_rule.json`; the evo genome's output-gain switch is off, so the weights are G2's own) | every step a random half of the members FIRE: each perceives its neighbours within 8 voxels (232 numbers: own state + element + hatched, the same- and other-domain neighbour means, the gradient of every channel, two densities, the swarm's headcount and element mix) and a 232-192-192(+residual)-35 MLP writes its 32 state channels and proposes its velocity |
| fate | designed (sort's code) | each member commits to one positional-information well of its type and is pulled up it - **only outside a dead zone** (energy 1.5; Time 0.3x), **only on its fired steps** (x2: `sync`), never pushed away from its well while outside the dead zone (the rectifier); weak differential adhesion (sort's matrix x 0.35); its visual channels set to its type's look |
| composition | designed (sort's) | the joint lay homeostat, cross-laying, molting + transfer; G2's own laying is off and its learned death suppressed |

The weights ship as `Assets/_SO_Assets/Swarm Fauna/SwarmEvoFateRule.json` (~470 KB, a TextAsset on
`SwarmFaunaConfigSO.EvoRule`), re-packed by `author_swarm_fauna.py` from `Tools/NCA/results/live/evo_rule.json`;
`SwarmEvoRule.Parse` reads it once and every evofate swarm shares it. A config without it logs an error
and falls back to the field model (fail loud, never silent). The MLP is plain C#: `Vector<float>`
dot products where the runtime accelerates them (CoreCLR) and a 4-way unrolled scalar loop where it does
not (Unity's Mono); both paths are proven exact (§11.5).

### 11.2 What the game changes, and why

| | research | game | why |
|---|---|---|---|
| domains | three, as regions | ONE (perception sees one domain) | one-colour law; it made the model more accurate, finding 33 |
| egg loss | an egg G2 has not hatched in 6 steps (or with no live neighbour) VANISHES | it HATCHES | it was paid for with eaten mass - a silent egg loss would be mass leaving the world |
| laying | free | funded + capped + held after kills (sort's) | conserved mass; a morph must stay reachable |
| molts | instant | animated over `SortMoltSteps` | continuity of existence |
| frame | fixed | the network perceives and steers in BODY coordinates; the body turns to its heading | the creature swims nose-first, and G2 must see the frame it was trained in |
| wells | frame 0 | ride the plan's animation | the body animates |
| swim | none | sync'd to the fire mask; a latched free zone around the goal | finding 32 |
| vessel reaction | none | the shared predator layer (`SwarmCoreShared.FleeFrom`) | so a comparison compares bodies, not reactions |

### 11.3 The swim (finding 32)

Outside 1.5 radii of its goal the body swims nose-first toward it. Inside that, it does not station-keep
continuously: within `HoldFree` (0.75 radii) it drifts as its network moves it; once it has drifted past
that it sidles back to half of it, then drifts again. Every swim displacement is applied to a member only
on the steps its network fires (x 1 / fire rate), the research's own `sync` rule.

### 11.4 How many, and why three

The brief: as many evofate swarms as cost allows, at least one, without raising the cell's 24. The budget
used is round 4's as-seeded cell (~100 ms of CPU per second of game, CoreCLR). Round 5's G8 grid frees
~36 ms/s; an evofate jellyfish costs ~16 ms/s on the scalar path Mono will run (~7 with SIMD). Three fit
(the cell lands at ~110 ms/s scalar, ~85 SIMD - §4.1); four would put it at ~126. They start as
**jellyfish** - the cheapest body (88 members) for the dearest model, and the one creature no other band
starts as - and take the swarms from the grid (-2, the costliest band before) and sort (-1). A jellyfish
that morphs into a whale costs ~2.3x as much; the worst case is in §4.1.

### 11.5 Proof

**Exact (E1):** `evofate_fixture.py` builds six random swarm states (40-260 members, random elements,
three domains, 15% eggs, random state), and the research's own `evofate_model.EvoFate` computes every
member's perception (`perceive` + the glob row exactly as `_g2` builds it) and network output. The C#
(`SwarmEvoFateCore.FeaturesOf` + `SwarmEvoRule.Forward` on the shipped asset) reproduces them for all 849
members: **features within 3.0e-7, outputs within 9.5e-7 (6e-7 relative)** - SIMD and scalar paths both.
This proves the weights, their layout, the asset round trip and the perception.

**Distribution** (`score_combo.py --modes researchEvo,gameEvo`, unchanged scorer, the research's yardstick):

| | seed 7 | seed 23 | seed 41 | own-plan (whale / jellyfish / pufferfish / dragonfly), seed 7 |
|---|---|---|---|---|
| Python evofate (published) | 12/13 | 11/13 | 12/13 | 2.95 / 3.65 / 1.58 / 6.28 |
| **C# research mode** | 11/13 | 11/13 | 10/13 | 2.47 / 3.28 / 1.90 / 5.78 |
| **C# game mode** (ships) | **13/13** | **13/13** | **13/13** | 2.02 / 3.23 / 2.33 / 6.81 |

The same three switches are n/a in both. Python fails `time -> space` at every seed (8.9-10.5) and so
does the C# (8.6-11.0); the C#'s other fails are switches into Time sitting at the bar (7.9-9.2) where
Python's sat just under it (7.1-7.9) - different random streams around the same bar.

**Feel** (swarm_feel, grown bodies, mean over plans and seeds):

| | speed | jerk_rel | planar | coherence | jitter | phase | stuck | osc |
|---|---|---|---|---|---|---|---|---|
| Python evofate | 0.105 | 2.435 | 0.398 | 0.401 | 2.574 | 0.067 | 0.000 | 0.044 |
| C# evofate, research | 0.107 | 2.432 | 0.354 | 0.394 | 2.562 | 0.155 | 0.000 | 0.050 |
| **C# evofate, game** | 0.153 | 2.653 | 0.455 | 0.274 | 2.666 | 0.246 | 0.007 | 0.055 |
| C# evofate, game, before finding 32's fixes | 0.186 | 2.392 | 0.458 | 0.141 | 1.329 | 0.379 | 0.000 | **0.355** |

**Lossless:** zero self-inflicted deaths over all 288 records and every harness run; in game mode no egg
is ever lost (E4 counts it). **Harness:** E1-E8 green (exactness, growth in both modes, funded laying,
selective-kill morphs on four transitions with zero deaths and zero eggs lost, swimming, the vessel
reaction, cost, feel). **Cost (E7, grown, game):** pufferfish 1.57 / whale 1.69 / jellyfish 0.74 /
dragonfly 0.77 ms/step with SIMD (the network 80%), **3.49 / 3.73 / 1.58 / 1.33 scalar** (the network
89%); Python evofate 5.6. Raw: `score_combo_results.txt`.

**Colliders:** unchanged — one heart and one body prism per member, cap 192; the cell stays at 5,008
always-on hearts (§4.1).

### 11.6 Files

| file | role |
|---|---|
| `Assets/.../Swarm/SwarmEvoFateCore.cs` | the core, `SwarmEvoFateParams`, `SwarmEvoRule` (the network + its parser) |
| `Assets/_SO_Assets/Swarm Fauna/SwarmEvoFateRule.json` | the trained weights (authored, never hand-edited) |
| `Assets/_SO_Assets/Swarm Fauna/SwarmEvoFateFaunaConfig.asset` | `Model: 3`, `EvoRule`, the evofate fields; code + composition read the Sort fields |
| `Assets/_Prefabs/FloraAndFauna/SwarmEvoFateFauna.prefab` | the evofate anchor |
| `Assets/_SO_Assets/Cell Configs/Swarm Cell/Swarm Rim *` | the rim band's swarm config and its Reed feeding ground |
| `Tools/Build/swarm_core_harness/EvoHarness.cs` | E1-E8 + the yardstick records (`SWARM_EVO_GAME` / `SWARM_EVO_RESEARCH` override params; `SWARM_EVO_PROBE=1` prints where reversals come from) |
| `Tools/Build/swarm_core_harness/evofate_fixture.py` | the exactness fixture from the research's own model |

---

## 12. Round 6: the sort swarm made organic AND light (`SwarmSortCore` + research `sortfeel`, `lite_sortfeel`)

### 12.1 What changed

The research's verdict at the end of 2026-10-01 (`Tools/NCA/DISCOVERIES.md`):
the first LIGHT configuration to pass its hold is **`sortfeel` with a 1-in-8 fractional update** - sort with
its planar sheets removed, re-steering one tadpole in eight per step. Three mechanisms, ported into the sort
core behind `SwarmSortParams`; every default is OFF, so a core built without them is sort:

| mechanism | research | C# (`SwarmSortParams`) | what it does |
|---|---|---|---|
| flat-bottomed wells | `well_dead` 0.7, `well_dead_time` | `WellDead`, `WellDeadTime` | the fate pull is the gradient of `0.5 max(0, m - m0)^2` (m = Mahalanobis distance to the fated well): inside 0.7 sigma there is NO pull, so a tissue fills its well as a liquid instead of being crushed into a sheet against its thin axis. `WellDeadTime` overrides m0 on the dragonfly plan only. `Energy[i]` stays sort's quadratic (StarvationVictim reads it as "how far from its place"); only the pull is cut |
| OU wander | `wander` 0.05, `wander_tau` 12 | `Wander`, `WanderTau` | per tadpole `w <- a w + sqrt(1 - a^2) 0.05 N(0,1)^3`, `tau = 12 (0.6 + 0.8 frac(slot 0.618))`, added to the POSITION and kept OUT of `Vel` (the inertia state would integrate it into a drift); zeroed at seed, hatch, lay and kill |
| fractional update | `frac` 8 (`lite_sortfeel_model.py`) | `Frac` | only members with `(slot + step) % k == 0` read their neighbours (collision, adhesion, swaps - rows U, columns everyone) and blend `v = inertia^k v + (1 - inertia^k) want`; the rest COAST on their last velocity. Fate, chemotaxis (needed for the swap energies anyway), wander, hatching, laying, molting, the plan's dwell and the startle bookkeeping run for EVERYONE every step - the split `lite_sortfeel_model._core` makes |

One GAME addition, because the research has no vessels: **a member a vessel has startled (Startle > 0.02) or
that is inside a predator's reach re-steers every step whatever its phase** (with the one-step inertia), so the
swarm's flinch is never 0.8 s late. `vec_look` (the research's other lite flag) has no C# counterpart: the C#
core never wrote a per-step look; the glue reads `LookState` on demand. The step stays allocation-free (`_upd`,
and the per-slot OU constants `_wA`/`_wB` computed once in the constructor). Box-Muller now keeps its second
normal (the wander draws three per member per step; throwing half away was ~15% of a frac-8 step).

### 12.2 What ships

`SwarmFaunaConfigSO` (authored by `author_swarm_fauna.py`, `--check` green): `SortWellDead 0.7`,
**`SortWellDeadTime 0`**, `SortWander 0.05`, `SortWanderTau 12`, `SortUpdateFraction 8`; `SortNoise` stays 0.1.
Two choices differ from the research's held lite config or were open, and both were measured (§12.3):

- **`SortWellDeadTime 0`** (sortfeel v2's dragonfly override). The held lite config's `params.json` carries no
  `well_dead_time`, so the hold ran 0.7 on the dragonfly too. In C# research mode the two are inside the
  yardstick's noise (50 vs 49 and 49 vs 49 over two RNG streams), the override is smoother (0.763 vs 0.724, three
  seeds) and its dragonfly own-plan loss is lower on every seed (4.19-4.63 vs 4.57-5.30). Never worse: kept.
- **`SortNoise 0.1`** (round 3's game noise) kept beside the wander. Off, the body is twice as coherent (0.40 vs
  0.23) and its own-plan losses are lower on every plan; on, it is smoother on EVERY seed (0.917 vs 0.837).
  Accuracy is 52/52 both ways, so the held axis decides. Part of that gain is how `lurch` is measured
  (finding 40).

The old behaviour is one switch away: `SortUpdateFraction 1`, `SortWellDead 0`, `SortWander 0`.

### 12.3 Proof

`python3 Tools/Build/swarm_core_harness/score_sortfeel.py --smooth-seed 7,23,41` - the research's own
16-transition yardstick (`swarm_eval`: 4 own-plan tests + 12 switches by `cull_to`, 3 samples each, majority
rule, loss-8 bar) on the SHIPPED C# core at the hold's seeds **7 / 23 / 41 / 101**, every record scored by the
UNCHANGED `swarm_nca.swarm_loss` + `swarm_eval._passes`; research modes against the research plans, game modes
against the one-domain plans. Everything was run twice, on two independent RNG streams of the same models
(**A**: before the Box-Muller change; **B**: the shipped code) - the gap between them is the yardstick's own noise,
which the research found the hard way (`lite_sortfeel` NOTE §5.1). Raw: `score_sortfeel_results.txt`.

| C# mode | B: 7 | 23 | 41 | 101 | **B total** | A total | fails (B) |
|---|---|---|---|---|---|---|---|
| research sort (round 3) | 12 | 13 | 13 | 12 | **50/52** | 50/52 | `time->space` x2 |
| research sort, frac 8 only | 12 | 13 | 13 | 12 | 50/52 | 50/52 | same; **leaves the organic band (osc)** |
| research sortfeel, frac 1 | 11 | 13 | 12 | 11 | 47/52 | 48/52 | `time->space` x2, `charge->time` x2, `mass->time` |
| research sortfeel, frac 8 (the HELD config) | 11 | 13 | 13 | 12 | 49/52 | 49/52 | `time->space` x2, `charge->time` |
| research sortfeel, frac 8, dragonfly m0 0 | 12 | 12 | 13 | 12 | 49/52 | 50/52 | `time->space` x3 |
| game, round 5 | 13 | 13 | 13 | 13 | 52/52 | 52/52 | - |
| **game, SHIPPED** (sortfeel, frac 8, m0 0, noise 0.1) | 13 | 13 | 13 | 13 | **52/52** | 52/52 | - |
| game, shipped with noise 0 | 13 | 13 | 13 | 13 | 52/52 | 52/52 | - |

Python, the research's own hold (`results/hold/sortfeel.json`, `results/lite_sortfeel/hold/vec_look_1_frac_8.txt`):
sortfeel 12/11/13/13 = 49/52, lite frac 8 11/12/13/13 = 49/52; re-run here at seed 7 they reproduce exactly
(sortfeel 12/13, lite 11/13 losing `mass->time` at 7.88; 3.37 and 1.50 ms/step in Python). The C# held config
lands on the same 49 in both streams, at ~27x the speed of the Python lite model. Every research-mode fail is a switch INTO or OUT OF the dragonfly near the bar (7.7-9.7) - the research's
known open problem, not a port defect. Own-plan losses (whale / jellyfish / pufferfish / dragonfly), stream B
seed 7: game round 5 1.66 / 1.86 / 1.38 / 4.35, **shipped 1.91 / 2.18 / 1.63 / 5.50** - every body loosens a
little and the dragonfly most (+1.2, still 2.5 under the bar): the price of a body that fills its wells instead
of pressing into them.

**Lossless:** **0 self-inflicted deaths** over every C# yardstick record of both streams (3,840), every smoothness
event (352) and the harness. **Organic** (`swarm_feel` over each grown own-plan body, the research band; planar
excess = a plan's mean planar fraction over that plan's own), stream B:

| | speed | jerk_rel | planar excess | coherence | jitter | phase | stuck | osc | band |
|---|---|---|---|---|---|---|---|---|---|
| research sort | 0.019 | 0.82 | 0.171 | 0.76 | 0.62 | 0.08 | 0 | 0.021 | **out (planar)** |
| research sort, frac 8 only | 0.327 | 0.49 | 0.122 | 0.14 | 1.29 | 0.60 | 0.007 | **0.109** | **out (osc)** |
| research sortfeel, frac 8 (held) | 0.107 | 0.67 | 0.033 | 0.03 | 1.20 | 0.75 | 0 | 0.027 | in |
| research sortfeel, frac 8, m0 0 | 0.156 | 0.65 | 0.114 | 0.01 | 1.21 | 0.75 | 0 | 0.043 | in |
| **game, round 5** | 0.192 | 0.63 | **0.280** | 0.56 | 0.85 | 0.83 | 0 | 0.016 | **out (planar)** |
| **game, SHIPPED** | 0.354 | 0.48 | 0.015 | 0.23 | 1.10 | 0.89 | 0 | 0.042 | **in** |
| game, shipped with noise 0 | 0.255 | 0.49 | 0.032 | 0.40 | 1.02 | 0.86 | 0 | 0.027 | in |

**Smoothness of change** - `swarm_smooth.py`'s events (the 4 standard switches and a vessel strike on every plan)
recorded step by step from the C# core (`run.sh smoothsort`) and reduced with `swarm_smooth._track`'s formulas,
transcribed in `score_sortfeel.py`; smoothness per seed (1 / (1 + mean rough)), averaged over seeds 7, 23, 41:

| C# mode | smoothness (7 / 23 / 41) | lurch mean / worst | teleport worst | molt / birth burst worst | backtrack worst |
|---|---|---|---|---|---|
| research sort (round 3) | **0.166** (0.165 / 0.153 / 0.179) | 14.7 / **31.1** | 1.00 | 0.13 / 0.36 | 0.25 |
| research sort, frac 8 only | 0.841 (0.786 / 0.892 / 0.846) | 1.80 / 2.80 | 1.00 | 0.13 / 0.36 | 0.24 |
| research sortfeel, frac 1 | 0.403 (0.397 / 0.384 / 0.427) | 5.78 / 8.48 | 1.02 | 0.14 / 0.36 | 0.005 |
| research sortfeel, frac 8 (held) | 0.724 (0.737 / 0.733 / 0.701) | 2.84 / 4.27 | 1.06 | 0.14 / 0.36 | 0.016 |
| research sortfeel, frac 8, m0 0 | 0.763 (0.752 / 0.791 / 0.746) | 2.66 / 4.08 | 1.06 | 0.14 / 0.33 | 0.016 |
| game, round 5 | 0.751 (0.721 / 0.796 / 0.736) | 2.71 / 4.27 | 1.02 | 0.14 / 0.35 | 0.06 |
| **game, SHIPPED** | **0.917** (0.901 / 0.963 / 0.886) | 1.63 / 3.20 | 1.08 | 0.13 / 0.31 | **0** |
| game, shipped with noise 0 | 0.837 (0.851 / 0.846 / 0.813) | 2.20 / 4.64 | 1.09 | 0.14 / 0.33 | 0.016 |

Research Python, same events and formulas, seed 7: sortfeel **0.44**, lite frac 8 **0.771**
(`results/hold/calibration/sortfeel.json`, `results/lite_sortfeel/smooth/vec_look1_frac8.json`). The C# port
reproduces both at seed 7 within the metric's seed-to-seed spread (0.397 vs 0.44; 0.737 vs 0.771). Nothing
teleports past swarm_smooth's 1.5 comfort line, nothing dies, and the shipped body never backtracks.

**Cost** (`run.sh benchsort`, CoreCLR Release, grown swarms over the four plans; ms per swarm-step, us per
tadpole-step):

| config | B = 1 | 4 | 16 | 64 | us / tadpole (B 16) |
|---|---|---|---|---|---|
| game, round 5 (frac 1) | 0.262 | 0.276 | 0.149 | 0.153 | 1.16 |
| game shipped at frac 1 | 0.190 | 0.151 | 0.155 | 0.153 | 1.20 |
| frac 2 | 0.178 | 0.097 | 0.095 | 0.100 | 0.74 |
| frac 4 | 0.086 | 0.069 | 0.069 | 0.072 | 0.53 |
| **frac 8 (ships)** | 0.069 | 0.054 | **0.055** | 0.058 | **0.43** |
| frac 16 | 0.060 | 0.048 | 0.050 | 0.052 | 0.39 |
| research sort / sortfeel frac 8 m0 0 | 0.150 / 0.066 | 0.125 / 0.048 | 0.131 / 0.050 | 0.139 / 0.055 | 1.04 / 0.40 |

(B = 1 and 4 are noisy - one or four bodies, a short timing window.) Per-swarm cost is flat in B: each cell's
swarm is its own core and there is nothing to batch across them. Frac 8 is **2.8x** cheaper than frac 1 at
B >= 16; past it the pair loop is no longer the bill (finding 41). The Swarm cell's seven sort swarms at 10 Hz
cost ~3.9 ms of simulation per second (was ~10.5), ~0.06 ms per 60 fps frame. **Mono, which Unity runs, is
unmeasured** - expect 2-3x CoreCLR (QA-SWARM-ROUND6).

**Harness:** S0-S10 green on the shipped config, plus **S11** - every off-phase member keeps its velocity exactly,
every hatched member wanders and no egg does, frac 8 costs 0.076 vs 0.217 ms/step on a grown whale. The field,
grid and evofate suites are unchanged and green; the glue type-check is green.

### 12.4 Colliders and the invariants

**Colliders: unchanged** - one heart and one body prism per member, the same cap; the cell stays at 5,008
always-on hearts (§4.1). The change is entirely inside the simulation: how a member moves.

**Continuity of existence:** nothing appears or vanishes; a coasting member keeps moving on its last velocity,
which is precisely what removes the jolts (worst lurch 4.27 -> 3.20). **No imposed death:** the round adds no
clock and no culling; molting and funded laying are sort's, unchanged; 0 self-inflicted deaths. **Emergence:**
the wander is per-member noise (a local rule), the dead zone is a property of each member's own well, and the
fractional schedule decides only WHEN a member reads its neighbours, never WHERE it goes.

### 12.5 Files

| file | role |
|---|---|
| `Assets/.../Swarm/SwarmSortCore.cs` | `WellDead`/`WellDeadTime`/`Wander`/`WanderTau`/`Frac`, `WithSortFeel`, `Wand`, `NeighboursFractional`, the paired Gauss |
| `Assets/.../Swarm/SwarmFaunaConfigSO.cs`, `SwarmFauna.cs` | the five round-6 `Sort*` fields; `BuildSortCore` passes them |
| `Tools/Build/author_swarm_fauna.py` | authors them into every config (the evofate core reads Sort fields but not these) |
| `Tools/Build/swarm_core_harness/SortFeelHarness.cs` | yardstick sort modes (`research|game` + `Sort` [+ `Feel` [+ `D0`]] [+ `N0`] [+ `F<k>`]), `smoothsort`, `benchsort` |
| `Tools/Build/swarm_core_harness/SortHarness.cs` | S11; `Game()` = the shipped config, `GameRound5()` the old |
| `Tools/Build/swarm_core_harness/score_sortfeel.py` | the scorer (yardstick + feel + multi-seed smoothness + optional Python reference via `--ref`) |
| `Tools/Build/swarm_core_harness/score_sortfeel_results.txt` | raw output of this section, both streams |

### 12.6 Findings from round 6

36. **The shipped game sort species was outside the organic band, and nothing said so.** score_sort.py scored
    game-mode feel with no plan, so planar excess was 0 by construction; scored against each plan's own
    flatness the round-5 game body has planar excess **0.280** - the crystal sheets the lead disliked, in the
    game, not only in the research. The shipped round-6 body: 0.015. *A band test that compares a body to
    nothing cannot fail.*
37. **The research's smoothness is reproducible on C# trajectories** (0.397 vs Python 0.44; 0.737 vs 0.771 at
    the same seed), so the hold's SMOOTH axis can gate a C# change without a Python model - with three seeds:
    one seed moved the shipped config 0.826 -> 0.852 between two RNG streams and flipped a noise-on/off call.
38. **Coasting needs a soft well.** frac 8 on plain sort (no dead zone) is cheap and smooth (0.841) but leaves
    the organic band on oscillation (osc 0.109 vs 0.08): a member that coasts for 8 steps overshoots a stiff
    quadratic well and rings. The flat bottom absorbs the overshoot; the two changes are one package.
39. **The held config's dragonfly is a parameter-file accident.** sortfeel v2 turned the dead zone off on the
    dragonfly; `results/lite_sortfeel/params.json` predates that field, so the hold ran 0.7 there. In C# the
    override is inside the yardstick's noise on accuracy and better on smoothness and dragonfly loss: shipped.
40. **Two noise sources: smoother by the metric, gassier by eye-proxy.** With the round-3 velocity noise beside
    the wander, smoothness is higher on every seed (0.917 vs 0.837), coherence lower (0.23 vs 0.40), own-plan
    losses a little higher. `lurch` is the worst step's p95 speed over the event's MEDIAN p95, and the noise
    raises that median - part of the gain is the denominator, not a gentler jolt. Kept because smoothness is
    the held axis and accuracy is unchanged; if the lead reads the body as fizz, `SortNoise 0` is the dial.
41. **The O(N) floor is now the cost.** Profiled (frac 8, ~170 members): neighbours 21 us, move + wander 20 us
    (three Gaussian draws per member - the paired Box-Muller took ~10 us off it), swim 9 us, fate / chemotaxis /
    molts / facing ~6 us each, of ~69 us. Past k = 8 a larger k saves ~5%; the next lever is the RNG (a cheaper
    normal, or uniform noise of matched variance for the wander) and the swim loop, not k.
42. **`swarm_nca` sets `torch.set_num_threads(4)` at import.** A scorer that sets one thread BEFORE importing it
    runs four, and on a busy 4-core box one `swarm_loss` took ~20 s instead of ~0.1 s (measured). Set threads
    after the import; this folder's new scorer spreads losses over worker processes.
43. **At the game's 10 Hz a frac-8 member re-steers every 0.8 s.** The yardstick and the feel metrics count
    steps and pass; whether 0.8 s of straight coasting reads well against wells that animate one frame per
    0.8 s is a LOOK question only the editor answers - QA-SWARM-ROUND6 step 4 (dial: `SortUpdateFraction 4`).
    The vessel reaction is unaffected (a threatened member re-steers every step; harness S7).

---

## 13. The frame budget: one scheduler for the whole cell (playtest, 3 FPS)

> **Partly superseded by §14 (round 7):** the sort tick now runs off the main thread, so the scheduler's
> budget applies only to the inline fallback; per-member posing (`PoseEveryFrameWithin`, `FarPoseInterval`)
> and the `Step.*` / `Render.*` markers are gone. QA-SWARM-FRAMEBUDGET below is replaced by QA-SWARM-ROUND7.

**What was reported.** The Swarm cell ran fine at first, then the CPU line climbed as the bodies grew
and stepped up to a plateau near **3 FPS** (~330 ms frames), with `SwarmFauna.Update` at ~65% of the
frame, almost all of it SELF time (the cores, posing and the mover contract carried no profiler
markers, so everything landed on the one line).

**Why it locked instead of just running slow — a spiral.** Every swarm ran its own fixed-step clock and
caught up after a slow frame: up to `MaxStepsPerFrame` (3) steps per frame. Once the grown cell's cost
pushed a frame past 1/`TickHz` (100 ms), each of the 24 swarms ran 2-3 steps the NEXT frame, which made
that frame slower still, so it stayed pinned at three steps per swarm per frame. The per-swarm "drop
time" clamp only stopped the backlog growing; it never stopped the 3x. **A catch-up clock per object
is a spiral as soon as there are enough objects** — the bound has to be on the frame, not the object.

**The fix.**

- **One scheduler** (`SwarmFauna.Schedule`, run by whichever swarm updates first in a frame) steps
  every live swarm that is due, ROUND-ROBIN, one step per swarm per pass, until a **cell-wide CPU
  budget** is spent (`SwarmFaunaConfigSO.SimBudgetMsPerFrame`, default 3 ms; the cell takes the
  largest value any live swarm authors). The cursor resumes where the last frame stopped, so no
  swarm is starved by its place in the list.
- **Falling behind drops time; it is never banked past `MaxStepsPerFrame`.** An overloaded cell's
  swarms swim in slow motion, and the frame stays at render + budget. After 5 s of saturation one
  warning names the swarm count and points at the profiler markers and at the Editor's Debug code
  optimization (which runs the plain-C# cores several times slower than Release).
- **Staggered from birth**: each swarm's clock starts at a random phase, so 24 swarms at 10 Hz spread
  ~4 steps over each 60 fps frame instead of landing together.
- **Far swarms are re-posed less often.** Posing — a transform, a spatial-index entry and a
  render-entity matrix per member — is paid every frame for every member (~4,600 at cap) and is the
  swarm's other big bill. A swarm further than `PoseEveryFrameWithin` (500) + its own radius from the
  camera is re-posed every `FarPoseInterval` (4) frames, staggered across swarms. Transform, colliders
  and index entries move together, so they never disagree; the heart's molt display advances by the
  time since that swarm's last pose, so a far molt is not slowed.
- **Profiler markers**, so the next capture names the bill: `SwarmFauna.Schedule`,
  `SwarmFauna.Step.{Field,Grid,Sort,EvoFate}`, `SwarmFauna.SenseVessels`, `SwarmFauna.Tick.Members`,
  `SwarmFauna.Feed`, `SwarmFauna.Hatch`, `SwarmFauna.Render.Pose`, `SwarmFauna.Render.SyncBodies`.

**Verified offline:** `SwarmFauna.cs` + the config + the five cores compile against Unity's
netstandard2.1 profile beside a stub of the monolith surface it touches (negative-controlled: a planted
missing member is reported); the seven textual gates pass. **Not verified:** any frame time — only the
editor can say what the cell costs now. QA-SWARM-FRAMEBUDGET:

1. Load the Swarm cell, let the bodies grow (the old spiral took a few minutes), and profile. Expect no
   step to a plateau: `SwarmFauna.Schedule` should sit at or under ~3 ms per frame.
2. Read the markers. If `Step.Grid` / `Step.EvoFate` dominate, the dear models are the bill (they have
   no 1-in-k update yet - only the sort core does). If `Render.SyncBodies` dominates, the mover
   contract is, and the next lever is the far-pose interval or a cheaper render-entity sync.
3. Set Code Optimization to Release (bug icon, bottom-right of the editor) and compare.
4. Watch a far swarm while flying: re-posing at 15 Hz at range should not read as stepping. If it
   does, raise `PoseEveryFrameWithin` or set `FarPoseInterval` to 2.
5. If the 5 s warning fires in Release, the cell is over budget on real hardware: lower the swarm count
   or raise `SimBudgetMsPerFrame` - the swarms will otherwise visibly swim in slow motion.

---

## 14. Round 7: three big swarms at ~zero main-thread cost (playtest: CPU climbing back to 15-30 FPS)

**What was reported.** Round 6b fixed the 3 FPS spiral, but `PhyllotacticFlora.Update` was ~17% of the
frame (11% self) and the CPU line still climbed over a few minutes toward 15-30 FPS. The lead's call:
cheaper and fewer flora; back to THREE swarms, each substantially filled; not every member updated every
frame; entity/GPU drawing; "ideally the cpu cost goes to zero".

**Since 2026-10-28 the HEARTS are not the member shader's** (Docs/ECOSYSTEM.md §65.7): the shader draws the body
prism only, and `CrystalHeartDraw` draws each listed heart with the elemental crystal's own models and inactive
materials, posed per frame in Burst by `SwarmHeartPose` (harness R65a-c). The member's tier follows the element law
(`SwarmTickJob.MemberTier`: Mass armoured, Charge all danger; a scripted plan keeps its own). Where this section says the
shader re-forms a molting heart or draws one crystal model per element, read the heart draw.

**What this round SUPERSEDES.** §4's 24-swarm, four-model cell and §4.1's 5,008-collider budget; §3's
"every member is a GameObject, hatching is budgeted"; §13's per-member posing (`PoseEveryFrameWithin`,
`FarPoseInterval` are deleted - nothing is posed per member any more). The field, grid and evofate cores
and their configs/prefabs STAY in the tree (Spawn Matrix, harness) - they are just not in the cell.

### 14.1 Design

```
SwarmFauna (anchor, main thread)                               worker thread (ThreadPool)
 ├─ Update: acc += dt; if tick due:                           SwarmTickJob.Run
 │    Collect()  - swap front/back buffers (0.002 ms / 3 swarms)  ├─ apply queued kills + deposits
 │    OnTickPublished: Upload (2 SetData), events, proxies, feed  ├─ SwarmSortCore.Step (1-in-8 update)
 │    Kick()     - next tick to the worker                      ├─ build SwarmInstance[] (80 B/member)
 │  every frame: pose the few proxies, Draw()                  ├─ heart index lists per element
 ├─ SwarmMemberRenderer  one GraphicsBuffer, RenderMeshPrimitives └─ engaged set (members near a vessel)
 │    body draw + one draw per crystal model per element
 └─ SwarmTadpoleFauna proxies (only within EngageRadius of a vessel; MaxProxies nearest)
```

- **Bigger bodies, same creature** (`SwarmPlanData.Upsample(m)`, `SwarmFaunaConfigSO.PlanDensity` 5). The
  plan is scaled by m^(1/3) so the tadpole DENSITY - the spacing the sort core's collision and adhesion were
  tuned at - is unchanged, and each unit becomes m copies on a small hashed Fibonacci sphere. One density
  for every creature, because a swarm MORPHS between them: whale **960**, pufferfish **895**, jellyfish
  **440**, dragonfly **380** tadpoles at full size (round 6: 192 / 179 / 88 / 76). `LayMax` and the stomach
  scale with density so a body grows in proportion; `BitersPerStep` deliberately does NOT (24 per swarm per
  tick - bites are the one main-thread cost that scales with appetite).
- **Fractional update.** Unchanged from round 6: `SortUpdateFraction` 8, so 1 in 8 members re-steers per
  step (and any member a vessel wakes). No tick pays for the whole body.
- **Off the main thread** (`SwarmTickJob`). State is Idle -> Running -> Done, published with `Volatile`.
  The worker owns the core while Running; the main thread only queues kills and food deposits under a lock
  and reads the FRONT buffers. If a tick is still running when the next is due, the display holds at
  alpha 1 and DROPS the time (never banks it) - the round-6 spiral cannot come back. `SimulateOffMainThread`
  off = the same tick inline, budgeted by `SimBudgetMsPerFrame` (the round-6 scheduler's budget).
- **GPU drawing** (`SwarmMemberRenderer` + `SwarmMemberInstanced.shader/.hlsl`). Per tick: two
  `GraphicsBuffer.SetData`. Per frame: ~a dozen per-swarm values and one `RenderMeshPrimitives` per mesh.
  The shader interpolates position and facing between ticks, blooms a newborn from 0.001 over the bloom,
  plays the molt (old heart shrinks to 0 at the midpoint, the new element re-forms), shows the tier (plain /
  danger / shielded pair of the swarm's ONE domain, from `SO_ColorSet.TryGetPrismKindColors`), collapses a
  dead slot, and composes the prism occlusion corridor (`PrismOcclusionFade_float`, screen-door clip) - the
  platform law holds for members too. Meshes are the member's own: the body prism mesh off the tadpole
  prefab and each element's crystal models off `ElementalCrystalSetSO`. `DrawMembersOnGpu` off = every member
  gets a GameObject as in round 6, warned once. A device without vertex-stage structured buffers (WebGL2,
  GLES 3.0) draws the same members through the SM 3.5 instanced path instead (§14.8); only a device with
  neither path falls back to GameObjects.
- **Proxies.** A member within `EngageRadius` (160) of a vessel becomes a real `SwarmTadpoleFauna` - heart,
  body prism, colliders, spatial-index entry - nearest first, at most `MaxProxies` (155; 160 until 2026-10-08, §14.3) per swarm, created
  under the cell-wide `MaxSpawnsPerFrame` (24) and kept `ProxyLingerSeconds` (2) after it leaves range. Its
  living visuals are hidden (`Prism.SetOwnerHidden`: the render entity exists but is not drawn; crystal and
  spindle renderers off) because the GPU draw already shows it; `OnDeath` un-hides them first, so the
  released heart, the withering skeleton and the suction are the platform's own. A retired proxy is
  destroyed WITHOUT dying (`Fauna.OnDestroy` releases a heart only if the creature died), so leaving range
  mints no crystal.
- **Kills** route proxy -> `HandleMemberDeath` -> `QueueKill` + mask the slot in the uploaded buffer at
  once (one 80-byte `SetData`), so a killed member never reappears for the tick in flight.
- **Starvation** asks the worker for a victim; the next tick materialises a proxy for it (`force`), waits
  for its body to be ready, and starves it - a starved member withers to its crystal like every member.

### 14.2 Flora

The **Borromean membrane**, forked per band from the canonical `Lifeforms/Borromean Flora <Element>`
configs by `author_swarm_fauna.py` (the Wrecking Ball precedent: the cell generator owns the cell's copies;
`author_flora_populations.py` hands any config whose name CONTAINS "Borromean" to the species' owner).
Why it is the cheap family: no per-frame `Update` (PhyllotacticFlora's was the 11% self time) and it is
COMPACT - it closes on itself and stops, so a finished plant's grow tick is one compare. Fewer plants: 18
at cap (was 400).

| band (world radius) | swarm starts as | body (tadpoles) | egg bill to full | grazes | plants floor / cap | forest at cap |
|---|---|---|---|---|---|---|
| inner 470-620 | whale (Mass) | 960 | 35,346 | Borromean Mass (15,739 / plant) | 2 / 3 | 47,217 |
| middle 690-840 | pufferfish (Charge) | 895 | 30,729 | Borromean Time (3,279 / plant) | 6 / 10 | 32,790 |
| outer 910-1080 | jellyfish (Space) | 440 | 12,022 | Borromean Space (2,623 / plant) | 3 / 5 | 13,115 |

The egg bill is the full body's element mix at `EggVolume` (eaten volume converts to member volume 1:1),
own element at its price and the rest at `CrossElementCost` 2. The author script FAILS if any band's forest
at cap cannot pay its body once (a grazed plant regrows, so this is a floor on the economy). Charge is
never food (armoured leaves), so the pufferfish's Charge majority is always paid at the cross price.

**Since 2026-10-28 the armoured element is MASS** (Docs/ECOSYSTEM.md §65.7), and an armoured plant is no food outside a
Frenzy, so the table's inner row is history: the whale's band grazes **Borromean Time** (Garrett: "graze Time, stay
small"). At the scaled body (§64.4) its 3 plants hold 76,705 against a full whale's 451,260 at the cross price, about a
sixth, so the Inner whale stays small. More plants would break the collider ceiling, and the plants needed would be
about 440 u across in a 100 u planting band. `author_swarm_fauna.py` REPORTS that band (`underfed`) instead of failing;
every other band still fails if its forest cannot pay. The table's numbers are round 7's; `--check` prints the current
ones. Charge plants are food now (danger, not armoured); the pufferfish band still grazes Time, unchanged.

**Volume ladder - MODELLED, re-derive in the editor.** A GPU-drawn member is not a registered prism, so
the cell's LiveVolume holds the flora, skeletons, trails and the proxies - not the bodies. The ladder is
derived from the modelled mature forest (5,688 prisms, 93,122 volume) plus a full proxy engagement:
Restless 2,200 / 1,700 (volume 33,000 / 25,000), Frenzy 15,500 / 13,600 (volume 233,000 / 205,000). The
seeded floor (59,021 volume) already sits above RestlessEnter, so the food web is live from the start.

### 14.3 Collider budget

| | always-on | only while a vessel is within 160 u of a swarm |
|---|---|---|
| round 6 (24 swarms) | **5,008** (4,608 tadpole hearts + 400 plant hearts) + up to 4,608 body prisms | - |
| round 7 (3 swarms) | **18** (plant hearts at cap) | up to 2 x 160 per swarm = **960** (heart + body prism per proxy) |

Worst case 978, asserted under `COLLIDER_CEILING` 1,200 by the author script. 2,295 starting tadpoles
(up to ~2,880 if all three became whales) carry **zero** colliders.

**2026-10-08 trim: `MaxProxies` 160 → 155.** Two merges that each passed the gate alone (the physarum
sclerotium cap 5 → 8, +3 grove hearts; the NCA creatures, +4) put the cell at 1,178 + 23 = **1,201 / 1,200**
together. Five fewer proxies per swarm frees 30 colliders: **1,148 + 23 = 1,171 / 1,200**. Only the five
farthest of each swarm's nearest members lose their collider; members past the proxy set were already
GPU-only. The ladder counts proxies as prisms, so `FrenzyEnter` moved 17,300 → 17,200.

### 14.4 Invariants - what holds, and what each costs

| law | holds? | how / cost |
|---|---|---|
| members are shootable | **yes, within 160 u of a vessel** | **COST:** a member with no proxy has no collider, so a weapon that reaches past `EngageRadius` - the Serpent's 3,000 u sniper, the Dolphin's 2,400 u cone, a rocket fired from range - passes through it. Options: raise `EngageRadius` (proxies are the collider bill), engage along a weapon's line on fire (a seam on the weapon side), or a `PrismSpatialIndex`-style query over member positions for hitscan weapons. Not built - it needs the lead's call on which weapons must reach a swarm at range. |
| joustable | yes | a joust is contact, always inside 160 u |
| every death drops a LifeFormCrystal | yes | only a proxy can die, and it dies through the sealed `Fauna.Die`; a retired proxy does not die |
| starvation withers | yes | the victim is materialised first, then starved |
| mass is conserved | yes | eggs are paid 1:1 from eaten volume (queued deposits); a dead proxy leaves its skeleton |
| continuity of existence | yes | births bloom and molts re-form in the shader; a proxy appears and leaves under an unchanged picture; deaths are the platform's own |
| one colour per swarm | yes | the renderer's palette is the anchor's one domain, read once at bind |
| no imposed death | yes | unchanged |
| killing the majority element morphs | **yes, but it takes ~5x the kills** | **COST:** the body is 5x bigger, so flipping its majority takes 5x the kills (harness S4b scales its burst with density and still morphs). If it reads as a slog, lower `PlanDensity`. |
| other fauna prey on members | **no, outside proxies** | **COST:** members are not prisms, so the cell's predators cannot target them (they still can a proxy). Members still eat flora. |
| member body volume in LiveVolume | **no** | **COST:** the bodies do not move the cell's phase ladder (the ladder is derived without them, §14.2). |
| a virtual member's tier | colour only | danger / shield show as the tier's palette pair, not the octahedron shell; a proxy shows the real state |

Round 8 closed the three costed rows (shootable at range, predation, LiveVolume) - see the updated table in §16.5.

### 14.5 Proof (offline)

- **Body reads as its creature** - `score_sortfeel.py --density 5` (the research's Sinkhorn shape loss
  against each plan's own target, exported positions scaled back by 1/m^(1/3)): **64/64** transitions
  (seeds 7, 23, 41, 101), own-plan loss mass 1.27-1.30 / space 2.03-2.08 / charge 0.93-0.94 / time
  5.56-5.78 against the loss-8 bar (round 6 at density 1: 1.91 / 2.18 / 1.63 / 5.50). FEEL: speed 0.246,
  jerk_rel 0.386, coherence 0.443, osc 0.025, planar_excess 0 -> ORGANIC. **Smoothness 0.882** at
  density 5 (seeds 7 / 23 / 41: 0.848 / 0.910 / 0.889) against 0.917 at density 1 and the research hold's
  0.724. 0 self-inflicted deaths. The copy radius was chosen by the same yardstick (seeds 7, 23): 0.15
  fails the dragonfly (8.8), 0.45 -> worst 6.6, **0.6 -> worst 5.6** with the others <= 2.1, 0.75 ->
  5.5 but space 2.3.
- **Harness** (`run.sh`, all four cores OK; `SWARM_DENSITY=5 run.sh <plans> sort` OK - S7 needed
  `ThreatGain` scaled by density^(2/3), because a fixed-size ship startles a smaller fraction of a bigger
  body; `tickjob` R7a-g OK: worker == inline bit for bit over 300 ticks, frame/heart consistency, a kill
  queued mid-tick lands next tick, deposit-funded laying, engagement, captured worker exceptions).
- **Cost (CoreCLR):** three swarms grown to 2,157 members (902 / 841 / 414): **1.08 ms of worker CPU per
  10 Hz tick** for all three (10.8 ms/s), **0.0019 ms on the main thread** per tick (kick + collect).
  Mono will be slower - the worker's cost is reported by the swarm itself (below).
- **Shader:** `Tools/Shaders/verify_swarm_member_pose.py` compiles the shipped HLSL with clang against the
  proxy's own pose rules: body / heart worst relative error 8.2e-05 / 1.0e-04, molt switches at the
  midpoint, bloom 0.001 -> 1, dead slot not drawn; negative control (PrismZ sign) fires.
- **Glue:** type-checks against netstandard2.1 + a stub of the monolith surface (`swarm_glue_typecheck`),
  negative-controlled (a planted missing member is CS1061). Gates: using-directives, self-referential
  locals, duplicate attributes, abstract members, conditional compilation, enum members, switch labels,
  fauna replication seam - all OK. (`check_console_logging` reports one pre-existing finding in
  `TrainingSessionRunner.cs`; `author_flora_populations --check` fails on a pre-existing Tollway lattice
  row - neither is this branch's.)

**What only the editor can prove:** that the shader compiles on URP and the target devices; that
`RenderMeshPrimitives` + `SV_InstanceID` + the per-draw `MaterialPropertyBlock`s behave as assumed (one
block per draw, never shared); that harvesting a SKINNED crystal mesh gives the right local transform;
the Mono timings; and the look.

### 14.6 Profiler markers and the worker readout

Main thread: `SwarmFauna.Tick.{Collect, Upload, Proxies, SenseVessels, Feed, Kick, InlineStep}`,
`SwarmFauna.Frame.{PoseProxies, Draw}`. **The worker is invisible to the Unity Profiler** (thread-pool
threads are not sampled), so `SwarmTickJob.LastTickMs` times it and each swarm logs
`[Swarm] <name>: N tadpoles, P proxies, worker X ms/tick (off-thread, GPU-drawn)` every 10 s on the
`Ecology` log channel (off by default; FrogletTools > Toolbox > Logging).

### 14.7 Files

| file | role |
|---|---|
| `.../Swarm/SwarmTickJob.cs` | the off-thread tick, double-buffered frame (`SwarmInstance`, 80 B), heart lists, engaged set |
| `.../Swarm/SwarmMemberRenderer.cs` | the GPU draw of every living member (one buffer, one draw per mesh) |
| `Assets/_Graphics/Materials/Graphs/SwarmMemberInstanced.shader` / `.hlsl` | member pose + look; the occlusion corridor |
| `.../Swarm/SwarmFieldCore.cs` | `SwarmPlanData.Upsample` (+ `DefaultUpsampleRadius` 0.6) |
| `.../Swarm/SwarmSortCore.cs` | `ThreatGain` |
| `.../Swarm/SwarmFauna.cs`, `SwarmTadpoleFauna.cs`, `SwarmFaunaConfigSO.cs` | the glue, the proxy, the round-7 fields |
| `Assets/_Scripts/Controller/Vessel/Prism.cs`, `.../Environment/HealthPrism.cs` | `Prism.SetOwnerHidden` (entity kept, not drawn); a skeleton un-hides |
| `Tools/Build/author_swarm_fauna.py` | the cell (3 sort swarms, Borromean forks, ladder, collider gate, stale-file removal) |
| `Tools/Build/swarm_core_harness/TickJobHarness.cs`, `score_sortfeel.py --density` | the proof above |
| `Tools/Shaders/verify_swarm_member_pose.py` | the shader proof |

### 14.8 Devices without compute: the SM 3.5 instanced path (WebGL2, GLES 3.0)

**The gap.** The member draw reads a `StructuredBuffer` in the vertex stage (SM 4.5). WebGL2 has neither compute
nor structured buffers, so `SwarmMemberRenderer.Supported` is false there. Before this path existed, every member of
every swarm became a real GameObject on such a device (the pre-round-7 cost, ~2,300 GameObjects for the Swarm cell),
and every substrate agent (§20, `Docs/SUBSTRATE_FAUNA.md` §5.1) was invisible unless it had a proxy.

**Selection.** It happens inside the renderers, not in the hosts. `SwarmMemberRenderer` and `SubstrateMemberRenderer`
keep the GraphicsBuffer path, unchanged, wherever `Supported` is true. Where it is false they build a
`SwarmMemberFallbackDraw` and report `Valid`. The choice keys off the GPU (`SystemInfo.supportsComputeShaders`,
`maxComputeBufferInputsVertex`), never off the toybox build flag, so any device without compute gets it. The
fallback needs `SystemInfo.supportsInstancing` and `Resources/SwarmMemberInstancedFallback.mat`. When either is
missing, the old one-time warning names the reason and the old behaviour stands. When the fallback engages, it is
logged once per owner kind on the `Ecology` channel (verbose: a WebGL build always takes it, so it is not a fault).
`SwarmFauna`, `SubstrateFauna` and `BuilderColonyFauna` are unchanged: `_gpu = _render.Valid` is now true on WebGL. A
WebGL swarm therefore runs the same data-member path as desktop: proxies only near a vessel, index entries, the macro
LOD. The simulation, the counts and every rule are the desktop ones. Only the draw's carrier differs.

**The carrier.** `SwarmMemberInstancedFallback.shader` (`#pragma target 3.5`, `multi_compile_instancing`) includes
the same `SwarmMemberInstanced.hlsl`. That file is now split in two:
- **The core**, used by both shaders: `SwarmMemberPoseOf(SwarmInstance, ...)` and `SwarmMemberShade`.
- **The SM 4.5 half**: the buffers and the fetch by instance id. The fallback skips it by defining the include guard
  first. The guard does this job because `verify_swarm_member_pose.py` strips only that guard.

The fetch is the only difference:
- **Per tick**, each living member's 80-byte `SwarmInstance` is packed into five `float4` rows
  (`SwarmMemberFallbackDraw.Pack`; Flags travel as a float VALUE, exact below 2^10, never as raw bits a GPU could
  flush as a denormal). Bodies are compacted to the living slots in slot order. Hearts are gathered per element from
  the tick's own heart lists, so a molting heart sits in two lists exactly as on the GPU path. (Superseded 2026-10-28: the fallback draws
  bodies only; the hearts are `CrystalHeartDraw` on every device, Docs/ECOSYSTEM.md §65.7.)
- **Per frame**, each list draws with `Graphics.RenderMeshInstanced` in batches of **128**. The rows travel as
  MaterialPropertyBlock arrays in the instancing constant buffer, and the shader rebuilds the instance with
  `SwarmInstanceFromRows`. 128 x 80 B = 10 KB fits the 16 KB minimum uniform block of WebGL2 / GLES 3.0, so each
  call is one draw everywhere this runs, and correctness never relies on Unity splitting a batch. The matrices the
  API requires are identity and unread. Culling uses the swarm's bounds, as before.
- **Death between ticks.** `HideSlot` zeroes the slot's Flags in its body row and in up to two heart rows, and bumps
  that batch's version. Each (part, batch) block re-reads its arrays only when its list's version changed.
  `MaterialPropertyBlock`s stay one per draw, never shared (§14.5).

**Look.** Identical by construction: the same pose, bloom, molt, tier and domain palette, spread and occlusion
corridor code over the same instance, proved bitwise below. No visual difference from the SM 4.5 path is expected;
the side-by-side look is on the in-editor checklist.

**Cost.**
- **Per tick:** ~20 floats per living member, plus five array re-sets per touched (part, batch).
- **Per frame:** one `RenderMeshInstanced` per (part, batch), with five block writes each. Nothing per member.
- **Draw calls:** for the Swarm cell's ~2,300 members, about 19 body draws, plus heart draws (each element's heart
  count / 128 per crystal model).
- **CPU:** WebGL runs the tick inline already (`_inline`), so the per-tick packing is main-thread time.

**Proof (offline, 2026-10-14).**
- `Tools/Shaders/verify_swarm_member_pose.py`, unmodified, passes on the split file with the same numbers as before
  (T1-T10, negative controls firing).
- **Old file and new file compiled into one binary** (asset-surgery §4.5c). Over 400,000 random members (dead,
  newborn, molting, every tier, slot and heart; degenerate facings) both the buffer fetch and the row fetch match the
  shipped shader bit for bit: position, normal, palette and shade, 0 mismatches. Negative control (one basis constant
  perturbed): 1,192 / 2,383 mismatches.
- **DXC** compiled both instancing variants of the fallback, vertex and fragment, against Unity's own SRP
  `UnityInstancing.hlsl` under `SHADER_API_GLES3`. spirv-cross lowered them to **GLSL ES 3.00** and glslang accepted
  that. The result reads its rows from the `UnityInstancing_SwarmMemberRows` uniform block by `gl_InstanceID`, with
  no buffer blocks. Negative controls: the SM 4.5 shader, and the fallback made to call the buffer fetch, both fail ES
  3.00 on `std430`. An undeclared row is named by DXC. The refactored SM 4.5 shader still compiles to DXIL, as the
  original did.
- **C#:** `unity_refcompile` `--config webgl` and `--config player` both exit 0. Planted errors in copies of the new
  files are reported, so the compile reads them.

**A/B in the editor.** The editor always has compute, so the console command `memberdraw sm35` forces the SM 3.5
path for populations hatched afterwards (re-pick the cell, or re-enter play mode: this project skips the domain
reload, so the switch persists until the next script compile). `memberdraw auto` clears it, and `memberdraw` reports
the device's path. Editor and development builds only (`DiagnosticsHUD.RegisterCommand`).

**What only Unity can prove:** that Unity's own compiler (FXC/HLSLcc to GLSL ES) accepts the pass; that
`RenderMeshInstanced` feeds MaterialPropertyBlock arrays to `UNITY_INSTANCING_BUFFER` props on WebGL as on other
APIs; that the material keeps the INSTANCING_ON variant in a WebGL build; the look side by side with the desktop path;
and the WebGL frame time.

**Files:** `Swarm/SwarmMemberFallbackDraw.cs` (new), `Swarm/SwarmMemberDrawConsoleCommand.cs` (new), `SwarmMemberRenderer.cs`, `Substrate/SubstrateMemberRenderer.cs`,
`Assets/_Graphics/Materials/Graphs/SwarmMemberInstanced.hlsl` (split), `SwarmMemberInstancedFallback.shader` (new),
`Assets/Resources/SwarmMemberInstancedFallback.mat` (new, GPU instancing on). Stale on purpose, not this change's to
edit: `SwarmFaunaConfigSO.DrawMembersOnGpu`'s tooltip still says a device without vertex-stage structured buffers
gets GameObjects.

## 15. Members OPEN with distance like every other prism (playtest: "the spread value ... not allowing them to open")

**The report.** In freestyle, the swarm cell's members stayed closed boxes at every range, where a live prism
of the same tier visibly opens (its faces push apart) as the camera pulls away.

**The cause.** Round 7 moved members off `BlockGraph` onto `SwarmMemberInstanced.shader`, and only the
pose came across. A prism's opening is not in its mesh or its transform: it is BlockGraph's vertex SPREAD,
traced out of the graphs exactly:

- `DistanceSpreadAndColors`: `norm = |objectPos - camera|^2 / _SqrDistance`, and `over = norm > 1`.
- `SpreadSubGraph`: `far = _Spread * (50, 35, 20)`; `eff = over ? far : lerp(-7, far, norm)`; then
  `eff = max(eff, _Spread)`; `pos += eff / objectScale * normalOS`.
- `TangentSlider`: `pos += (eff - _Spread) / objectScale * tangentOS * 0.5`.

**The fix.**

- `SwarmPrismSpread` in `SwarmMemberInstanced.hlsl` is that formula, evaluated per vertex in the member's
  own mesh space before the pose. The distance is measured from the BODY PRISM's centre (`PrismZ` along
  the body axis, after bloom), matching `PrismFlightSqrDistance`'s object position.
- The shader now reads `TANGENT`.
- The three tier spreads (`_Spread.xyz`, `_SqrDistance` in `w`) are READ off the theme's
  `BaseMaterialSet` (Block / Dangerous / Shielded) in `SwarmFauna.ApplyPalette`. They are pushed through
  `SwarmMemberRenderer.SetSpread`, once per palette change, never per frame.
- Because it is a read, a retune of the prism materials moves the swarm with it.
- The crystal heart is untouched. It has its own `CrystalGraph` spread, and the report was about prisms.

**Verified offline.** `Tools/Shaders/verify_swarm_member_pose.py` compiles the shipped HLSL and checks it
against an independent Python transcription of the three graphs:

- **T7:** worst error 9.95e-05 u; far-camera face separation 22.6 u.
- **T8:** the negative control, which drops the spread, fires at 2.26e+01.

The glue type-check passes.

**Cost.** Zero CPU per frame. Per vertex, it adds one dot product and a lerp.

**QA (QA-SWARM-SPREAD).** In the Swarm cell, fly away from a swarm. Its members' faces should part with
distance exactly like a nearby trail prism of the same tier. Fly back in: they should close again, and at
contact range a member should read as one box.

## 16. Round 8: a member that is only data is still a creature (weapons, predators, the ladder, colours)

> **Partly superseded by §19 (round 11a):** the member grid, `SwarmVolume`, `SwarmTargets` and the cell's
> virtual-volume aggregate (§16.1, the round-8 halves of §16.2/§16.3) are retired. Members are found through the
> spatial index's own virtual entries, and their bodies are drawn as ordinary prism render entities. Every
> behaviour this section promises still holds; §19.5 restates the table.

Round 7 (§14) bought three ~1,000-tadpole swarms at near-zero main-thread cost by drawing every member from
one GPU buffer and giving a GameObject only to the members near a vessel (the proxies, `EngageRadius` 160).
Its own invariant table (§14.4) listed what that cost: past 160 u a member had no collider, so long-range
weapons passed through a whale; the cell's predators could not see a member; and the member bodies did not
move the cell's volume ladder. Round 8 closes all three, and adds the swarm's one deliberate departure from
the one-colour law. **None of it raises `EngageRadius` and none of it materialises proxies to be FOUND.** A
proxy is made only for the member that is actually hit or actually eaten, and only at the instant it is.

**Nothing in this section was run in the Unity editor.** Every claim below is either a headless measurement
(named) or a statement about code that type-checks against stubs checked member by member against the real
API. The QA items in §16.8 are what turns it into a fact.

### 16.1 The member query (`SwarmMemberQuery.cs`, `SwarmTargets.cs`)

Two pieces. Both are plain C#, so the same file compiles and runs in `Tools/Build/swarm_core_harness`.

- **`SwarmVolume`** is the five shapes the platform already uses to find PRISMS, transcribed term for term
  from `PrismSpatialIndex`:
  - the sphere (`QuerySphere` and the AOE sphere job);
  - the capsule (`QuerySegment`, a projectile's swept step);
  - the cone (`QueryCone`, the Serpent's rifle);
  - the cone slab (`AOEConicSweepQueryJob`, the Dolphin's blast);
  - the cylinder slab (`AOECylinderSweepQueryJob`, the Scarab's plate, mirror flag included).

  It also carries each shape's preprocessing (`normalizesafe`, the tangent precomputation), so a member
  and a prism standing at one point get the same answer to the last bit. The test point is the member's
  **body prism centre** (`SwarmTickJob.BodyAt`: the interpolated pose plus `PrismZ` along the face), which
  is the point the prism index tests for a prism.
- **`SwarmMemberGrid`** is a counting-sort spatial hash of the living members.
  - The tick job **builds it on its worker thread** and publishes it with the frame, so it costs the
    main thread nothing. It allocates nothing after the first tick.
  - A query walks only the hash cells under the volume's bounding box, padded by the largest step a member
    took that tick plus the largest body seat. The pad is needed because a member is filed at `CurPos` but
    drawn anywhere on the `PrevPos -> CurPos` step. Without it, R8b's negative control misses 7 of 3,264
    members.
  - Cost is O(members near the volume). A rocket on the far side of the cell touches no member.
- **`SwarmTargets`** is the Unity-typed front door a weapon calls with the same arguments it hands the prism
  index. Members that have a proxy (the proxy's own colliders and prisms already answer) and members killed
  since the frame was built are excluded.

### 16.2 Weapons (item 1)

**One rule: a virtual member is treated exactly as its body prism would be.** The weapon runs the same
volume test and the same domain test. When a member is hit, it is **materialised at its slot**
(`SwarmFauna.MaterialiseForHit`): the proxy is spawned and posed where the GPU draws the member, and its
body prism is completed synchronously (`Prism.CompleteCreationImmediately`, the creation coroutine's tail
run now). The weapon's **own** per-prism or per-heart code then runs on it.

A kill is therefore the sealed `Fauna.Die` path, with its crystal, its wither or suction, and its killer's
name. The kill credit and the `ReportFaunaKill_ServerRpc` round trip are the ordinary creature path. Nothing
about scoring knows a swarm exists.

| weapon | seam it already used for prisms | what it now does for a member |
|---|---|---|
| explosions: sphere, the Dolphin's cone, the Scarab's plate (`ExplosionImpactor`) | the Burst AOE sweep per batch frame | `ResolveSwarmMembers` builds the same shape for the swept-so-far slab. **Bodies:** the domain pre-filter is exactly `ExecuteCommonPrismCommands`' (own domain spared unless `affectSelf`; a non-destructive blast is not a kill), then `ExecuteCommonPrismCommands` runs on the body. **Hearts:** `explosionLifeformCrystalEffects` run on the materialised heart, with the narrowphase the crystal sweep uses. A per-blast ledger means a member is hit once. Work is queued and drained under the frame budget, then forced at `EndBatchProcessing`. |
| the Serpent's rifle (`SniperShotActionExecutor`) | `PrismSpatialIndex.QueryCone`, sorted along the axis | Members from the same cone join the same sorted list. Own-domain members are skipped like own-domain prisms. A member in the kill order is materialised (forced) and its body takes the shot. Pierce counts it like a prism. |
| projectile guns (`Projectile`) | the swept capsule (`sweptPrismDetection`) | Member hits merge into the same sweep, with a contact distance of round radius + member body radius. The member's body `PrismImpactor` goes through `AcceptImpacteeFromSweep`, so the round's own prism effects (damage, embed, steal, chain) apply. A round that does not sweep prisms still sweeps members (`membersOnly`), because a member has no trigger collider for it to hit. |

**Budget.** At most `SwarmFaunaConfigSO.MaxHitMaterialisationsPerFrame` (48) blast-hit members are
materialised per frame, cell-wide. The rest wait in the blast's queue for the next frame. A hitscan or
projectile hit is forced, since it is one member and the shot must land on the frame it is fired.

### 16.3 Predators and the ladder (items 2 and 3)

**Predators.** Proxies were never in `Cell.LiveFauna`, which has no lineage for them, so no predator ever
saw a member. Two changes fix that.

- `LightFauna`'s hunt asks `SwarmFauna.NearestPrey`. It checks proxies first, then grows a sphere query
  over the grid, materialising only the winner.
- `LightFauna` and `WormFauna`'s bites ask `SwarmFauna.PreyAtMouth`. The eat is the sealed `Predated`
  path, so the body suctions into the mouth and the mass transfers.

Every candidate passes the predator's own diet. That covers `Diet` (a herbivore-only hunter takes only
herbivores), `IsInsideBand`, and **predation immunity measured from the member's real age**: the proxy
back-dates its spawn by the member's age (`Fauna.BackdateSpawn`), so a newborn is not free food just
because its GameObject is new. A hunted proxy is kept alive by `NotifyHunted -> KeepProxy` so the chase
does not retire its target.

**The ladder.** Each member body now moves `Cell.LiveVolume` the way a fauna `HealthPrism` does. That means
VOLUME ONLY: no environment volume, no nucleus or exterior volume, and no `LiveBlockCount`.
`DominantDomain`, which reads only nucleus environment volume, is therefore untouched, as it is for any
creature.

- The tick job sums the drawn bodies per domain slot on the worker (`VolumeBySlot`) and records which slot
  it counted each member in (`Counted`).
- `SwarmVolumeLedger.State` takes out exactly two kinds of member: those whose volume the cell already sees
  (a proxy whose body prism finished creation is a registered prism and counts itself), and those killed
  since the frame was built.
- The swarm hands the cell ONE ABSOLUTE vector per tick (`Cell.SetVirtualVolume`). The cell folds the sum
  over swarms into `liveVolumeByDomain` / `liveVolumeTotal` on every republish. That is an aggregate push,
  never per member per frame, and a swarm that dies clears its entry (`ClearVirtualVolume`).
- **Finding: the whale plan authors negative half-extents** (5 of its prisms). A signed `x*y*z` therefore
  SUBTRACTED volume. A body's volume is `|x*y*z|`, as a prism's scale is read everywhere else.
- **The ladder was re-derived on forest + bodies** (`author_swarm_fauna.py`).
  - Bodies grown full: 62,643 volume, beside the forest's 93,122 at cap.
  - Restless 33,000 / 25,000 -> **55,000 / 41,000**.
  - Frenzy 233,000 / 205,000 -> **390,000 / 343,000**.
  - The count ladder is unchanged (2,200 / 1,700 / 15,500 / 13,600). Bodies are volume-only, and count
    is a backstop.
- **float32.** At the ladder's top with margin (1,557,652) the float32 ulp is 0.125. The smallest member
  body is 4.82, i.e. 38 ulps. The generator FAILS below 16.

### 16.4 MultiDomain swarms (item 4)

`SwarmFaunaConfigSO.MultiDomain` defaults to OFF. The generator asserts that default, and authors it ON for
the four swarm configs, which only the Swarm cell references. CLAUDE.md records it beside "No domain
asymmetry" as the named exception, together with its reason: **a swarm IS its population's diet history**.

- **Seeds** all take slot 0, the cell's controlling domain when the swarm hatched.
- **The slot table** (`SwarmFauna.BuildSlotDomains`) is fixed for the swarm's life, so a member's slot
  always names one domain. Slot 0 is the anchor; slots 1 and 2 are the other two playable domains in
  Jade/Ruby/Gold order. Mass of a domain the table does not hold, i.e. neutral Blue environment, funds
  slot 0.
- **Feeding.** A member grazes as ITS domain (`Fauna.IsPreyForMe(position, prey, eater)`, the one
  predicate with an explicit eater). Each bite's deposit is tagged with the eaten prism's domain slot
  (`QueueDeposit(element, volume, slot)` -> `StomachDom`, banked per element per slot).
- **Newborns.** `SwarmCoreShared.TryFund(stomach, stomachDom, ...)` pays for an egg exactly as before. It
  then draws each element's domain split in proportion to what it took, and names the slot that paid
  most. A cross-element egg is credited to the reserve it actually drew. The newborn takes that slot.
- **Regions.** Sort, EvoFate and Grid run with `DomainSlots` plus the new `FoodDomains`: seeds go to slot 0
  rather than the research's slot mix, and a child takes the funding slot. The members therefore sort into
  domain regions through the research's own `PickPerm` / region-transfer machinery. A domain with no
  region in the current plan (a 2-slot plan holding 3 domains) transfers, as research members always have.
  The Field core has no regions and only recolours. The sort/evofate lay bookkeeping now credits the
  CHILD's region, not the parent's.
- **Drawing.** `Flags` bits 7-8 carry the slot. The shader reads a per-tier, per-slot palette
  (`_SwarmTierDark/_SwarmTierBright[9]`, `[tier*3 + slot]`). These are new property names, because a
  shader array property's length is pinned per editor session by NAME (the `PrismLit` finding).
- **Domain everywhere else.** A proxy takes its member's domain. Weapons spare and credit by the member's
  domain: `MemberHit.Domain` is `MemberDomain(i)`, and the proxy's body prism wears it.
- **Recolour.** `Cell.SetModeControlOverride` no longer re-colours a MultiDomain swarm
  (`Fauna.AcceptsTeamRecolour`). A one-colour swarm now re-colours fully, slots, palette and live proxies,
  through `SwarmFauna.OnTeamChanged`. Before this the override changed the swarm's `domain` field and
  nothing it drew.

**Stated approximation.** The swarm's GOAL plant, i.e. where the whole body swims, is still chosen in the
anchor domain's diet. In a nucleus-less cell, a body whose members wear mixed colours steers toward food
edible to slot 0, while each member's actual bite uses its own domain.

### 16.5 Invariants - §14.4 updated

| law | holds? | how / cost |
|---|---|---|
| members are shootable | **yes, at any range** | §16.2. A hit materialises one proxy at the member's slot, and the weapon's own code runs on it. |
| joustable | yes | unchanged (contact, inside 160 u) |
| every death drops a LifeFormCrystal | yes | only a proxy dies, and it dies through the sealed `Fauna.Die`. A hit member is a proxy before it dies. |
| starvation withers | yes | unchanged |
| mass is conserved | yes | eggs are still paid 1:1 from eaten volume. A predated member suctions into its eater. |
| continuity of existence | yes | a materialised proxy is posed exactly where the GPU draws the member (proven by `verify_swarm_member_pose.py`), and its body is completed in the frame it appears, under an unchanged picture |
| one colour per swarm | **yes, unless MultiDomain** | §16.4, the named exception: seeds one colour, newborns the colour of their funding mass |
| no imposed death | yes | unchanged |
| killing the majority element morphs | yes, ~5x the kills | unchanged (§14.4) |
| other fauna prey on members | **yes** | §16.3. Same diet, band and age immunity as any prey. |
| member body volume in LiveVolume | **yes** | §16.3. Aggregate, volume-only, never double-counted. |
| a virtual member's tier | colour only | unchanged |

### 16.6 Costs

- **Colliders: no always-on change.** A hit or hunted member gets a proxy for as long as it lives. That is
  the proxy's two colliders (body prism plus heart crystal), until it dies or retires after
  `ProxyLingerSeconds`. The blast budget caps how many appear per frame.
- **Main thread, per weapon event.**
  - One grid walk: R8b averages 158 candidate slots of 2,000 for a random volume, and none for a far one.
  - Plus one proxy Instantiate per member actually hit, capped at 48 per frame for blasts and
    budget-free for single hitscan or projectile hits.
- **Main thread, per tick.**
  - `StateVirtualVolume`: O(proxies + recently killed) subtractions and one dictionary write.
  - The cell re-sums its swarms (three).
  - `Feed` adds one domain read per bite.
- **Worker, per tick.** The grid build is a counting sort over the members, and the volume sum is one
  multiply-add per member. Both stay inside the existing tick, so R7f's main-thread share is unchanged.
- **GPU.** One palette index per body vertex.

### 16.7 Proof (offline)

- **R8a** (`swarm_core_harness`, query mode). `SwarmVolume` matches the shipped Burst predicates.
  - The predicates are extracted VERBATIM from `PrismSpatialIndex.cs` by `extract_burst_predicates.py` and
    compiled against a Unity.Mathematics shim.
  - Each of the five shapes is tested at 1,000,000 points with **0 disagreements**.
  - Each shape has its own mutant negative control, and all five are caught.
- **R8b.** The padded grid never misses a member drawn inside the volume and never returns one twice
  (3,264 cases over 3,000 volumes). The unpadded negative control misses 7. A query walks 158 of 2,000
  slots on average, and none for a far volume.
- **R8c.** `QueryMembers` on a live job returns exactly the brute-force set over `BodyAt`: 902 members,
  400 volumes, 17,215 member hits, 0 disagreements. `VolumeBySlot` sums every drawn body.
- **R8d.** Stated plus proxied volume equals every member's body exactly once. The negative control, a
  ledger without exclusions, over-counts by exactly the proxied volume (6,217).
- **R8e.** With MultiDomain on, every seed and only the seeds wear slot 0, and newborns wear slot 1 and
  then slot 2 as the food changes.
  - Sort core: 96/83/73 by slot. A member's nearest neighbour shares its domain 56% of the time, against
    34% for random labels.
  - Grid: 96/97/91. Field: 96/98/100.
  - Each core has a one-colour control fed the SAME mixed-domain food, and stays one colour
    (264/0/0, 259/0/0, 294/0/0).
- **R8f.** The funding rule draws a domain split in proportion and names the slot that paid most. It also
  holds for cross-element eggs, unaffordable eggs and one-colour swarms.
- **`verify_swarm_member_pose.py` T9/T10.** Every (tier, slot) pair reads its own palette entry. A shader
  that ignores the slot fails (6 wrong).
- **`author_swarm_fauna.py --check`** passes with the re-derived ladder and the ulp gate. The glue
  type-check passes. The textual gates pass, except `check_console_logging`'s pre-existing
  `TrainingSessionRunner.cs:710`, which is not this branch.

### 16.8 QA

`Docs/QA/QA_BACKLOG.md`: **QA-SWARM-ROUND8-1** (weapons at range), **-2** (predators), **-3** (the ladder),
and **-4** (MultiDomain colours). Run `QA-SWARM-ROUND7` first.

### 16.9 Files

- **Core.**
  - `Swarm/SwarmMemberQuery.cs` (new: `SwarmVolume`, `SwarmMemberGrid`, `SwarmVolumeLedger`)
  - `Swarm/SwarmTargets.cs` (new)
  - `Swarm/SwarmTickJob.cs` (grid, `VolumeBySlot`, `Counted`, `BodyAt`, `QueryMembers`, the domain slot
    in `Flags`)
  - `Swarm/ISwarmCore.cs` (`StomachDom`, `Dom`, the domain-aware `TryFund`)
  - the four cores (`FoodDomains`)
- **Glue.**
  - `Swarm/SwarmFauna.cs`
  - `Swarm/SwarmTadpoleFauna.cs`
  - `Swarm/SwarmFaunaConfigSO.cs` (`MaxHitMaterialisationsPerFrame`, `MultiDomain`)
  - `Swarm/SwarmMemberRenderer.cs`
  - `SwarmMemberInstanced.hlsl`
- **Platform seams.**
  - `ExplosionImpactor.cs`
  - `SniperShotActionExecutor.cs`
  - `Projectile.cs`
  - `LightFauna.cs`
  - `WormFauna.cs`
  - `Fauna.cs` (`BackdateSpawn`, `NotifyHunted`, `PredationImmunitySeconds`, `IsPreyForMe` with an eater,
    `AcceptsTeamRecolour`/`OnTeamChanged`)
  - `Prism.cs` (`CompleteCreationImmediately`)
  - `Cell.cs` (`SetVirtualVolume`/`ClearVirtualVolume`)
- **Tools.**
  - `Tools/Build/swarm_core_harness/` (`QueryHarness.cs`, `BurstShim.cs`, `extract_burst_predicates.py`,
    R8c-R8f in `TickJobHarness.cs`)
  - `Tools/Build/swarm_glue_typecheck/Stubs.cs`
  - `Tools/Shaders/verify_swarm_member_pose.py`
  - `Tools/Build/author_swarm_fauna.py`

## 17. Round 9: one colour at birth, regional lineages, and a grazer that moves on (playtest of round 8)

**What was reported.** "The swarms were attracted to the crystals of flora and never left. The swarms began one
colour and mixed in the colour they consumed if killed. ... not worth deviating from ecology expectations for
this. The hope is that we could get different domains growing as a subpopulation within a population, to give
the superstructures some colour contrast with regions that biased a difference in domains. The goal is not to
prescribe any asymmetry by prescribing specific domains, but expect two regions to have different domains, like
the belly vs back of a whale."

**What this round SUPERSEDES.** §16.4's diet colouring is gone: `StomachDom`, the domain-aware `TryFund`, the
domain-tagged `QueueDeposit` and every core's `FoodDomains` are deleted. Food pays for eggs and nothing else.
§16.4's drawing, proxy, weapon and recolour plumbing (`Flags` bits 7-8, the per-slot palette, the slot table,
`MemberDomain`, `AcceptsTeamRecolour`) is KEPT: it is what a member's domain means, whatever gave it the domain.

**Nothing in this section was run in the Unity editor.** QA: `QA-SWARM-ROUND9-1` (foraging) and `-2` (lineages).

### 17.1 Foraging: the cause of "never left" and the fix

The swarm's goal was `FloraHeartRegistry.NearestToPoint` - the nearest plant's HEART, which is the plant's
crystal (`LifeForm.HeartTransform`), so a body parked on a crystal. It had exactly one way to leave: 10 s at the
plant with no bite. But any bite by any member anywhere reset that clock, and a Borromean membrane regrows, so
there was always a bite; and with 2-3 plants per band the nearest plant was always the same one. It also never
asked whether the plant was food.

Now (`SwarmFauna.ResolveGoal`) the swarm is an ordinary grazer:

| state | goal | leaves when |
|---|---|---|
| hungry (stomach < `ForageBelow` 0.5 of `StomachEggs`) | the nearest plant in its band that it can EAT (`IsPreyForMe` on the plant's own domain, not in the nucleus) and has not just left | sated (stomach >= `SatedAbove` 0.9), or `GiveUpSeconds` (10) at the plant with no bite taken from THAT plant (bites elsewhere no longer count), or 6 x `GiveUpSeconds` without reaching it |
| sated | a wander point on its own shell of the band (unchanged) | it gets hungry |

A plant it leaves is passed over for `PlantRestSeconds` (60), so the next meal is somewhere else and the plant
regrows. A full-grown body has a full stomach (it only spends food on eggs), so it roams until kills or
starvation make it hungry - "a grown body does not strip its feeding ground for nothing" (§3) now also means it
does not sit on it. No new death: starvation is unchanged (`Feed` still counts a full stomach as fed).

### 17.2 Regional lineages (`SwarmSortParams.Lineages`, `Drift`)

The research plans already divide each body into REGIONS (`plan.Slot`): the whale's are its back (+y, tail) and
belly (-y, head), the pufferfish's top and bottom, the jellyfish's bell and tentacles, the dragonfly's three.
Round 9 treats a region as ANATOMY and lets a LINEAGE own it:

- **Birth is one colour.** Every seed wears slot 0, the cell's controlling domain. A child keeps its parent's
  domain. Food colours nothing.
- **Seeds settle in one region**, drawn in proportion to its tissue - so the controlling colour is the back in
  some bodies and the belly in others.
- **Ownership is census, not assignment** (`PickOwners`, every `RoleEvery` steps): each region is owned by the
  lineage holding most of its hatched tissue, one region per lineage, sticky by two members. A region nobody
  holds is UNOWNED.
- **Unowned tissue is grown by any parent** with room (the same deficit rule, at `PCross`). A child laid there by
  a parent whose own lineage owns a region **founds a new lineage with probability `Drift` (0.01)**: a domain the
  swarm holds no member of, drawn uniformly. That is the only place a new colour can begin.
- **The founder breeds true** into the region it now owns. **Strangers** (members sitting in tissue another
  lineage owns) go home when their own region has room, at the molt rate, and a surplus transfer never moves a
  member into another lineage's tissue. Nothing dies for its colour; turnover (kills, starvation) does the rest.

What is and is not prescribed: the regions are the plan's (they were authored by the research as body parts);
WHICH domain lands in WHICH region, WHEN a second lineage appears and WHETHER one does are all drawn. Slots 1 and
2 are the other two playable domains in Jade, Ruby, Gold order (the §16.4 slot table), so a founder is either of
them with equal chance.

`MultiDomain` now means lineages, and only the SORT model has them (`SwarmFauna.Lineages`); a MultiDomain grid,
field or evofate config is one colour. All three Swarm-cell swarms are sort.

### 17.3 Proof (headless, `run.sh <plans> lineage`, SWARM_DENSITY=5, the cell's 240-tadpole seed)

- **R9a.** Lineages off: 240 seeds grow to 902 members, 902/0/0 by domain, on plain food. Lineages on: every seed
  wears slot 0.
- **R9b** (8 whales, 900 growth steps + 2,400 steps of turnover). A second lineage founded itself in 8/8; back
  and belly ended DIFFERENT domains in 8/8; mean region purity 100%; a member's nearest neighbour shares its
  domain 92-97% (50% for random labels). Founders: slot 1 x4, slot 2 x4. The anchor's lineage holds the back in
  4, the belly in 4.
- **R9c.** The second lineage GROWS: in the first whale it founds at step 10, reaches 186 by step 50, and under
  turnover takes its whole region (441 of 833) as strangers drain home.
- **R9d.** Pufferfish 412/405 split top/bottom; jellyfish 300/112; the dragonfly stayed one colour in this run
  (its seed filled the body before a founder drew) - variance the rule allows on purpose.
- At `Drift` 0.003 founding is too rare (3/8 bodies two-tone); at 0.05 it is near-instant. 0.01 keeps a
  visible founding moment and two-tone bodies.
- The sort, tick-job, field, grid and evofate suites still pass; the glue type-check and
  `verify_swarm_member_pose.py` (T9/T10, the per-slot palette) pass; `author_swarm_fauna.py --check` passes.

### 17.4 Files

- `Swarm/SwarmSortCore.cs` (`Lineages`, `Drift`, `PickOwners`, `UnownedNeed`, `AbsentDomain`, the seed's region,
  stranger homing, `RegionOf`), `ISwarmCore.cs`, `SwarmTickJob.cs`, the other three cores (diet colouring removed)
- `Swarm/SwarmFauna.cs` (foraging, `Lineages`), `Swarm/SwarmFaunaConfigSO.cs` (`LineageDrift`, `ForageBelow`,
  `SatedAbove`, `GiveUpSeconds`, `PlantRestSeconds`), the four config assets
- `Tools/Build/swarm_core_harness/LineageHarness.cs` (R9a-d; `lineage <out.json>` exports grown bodies),
  `Tools/Build/author_swarm_fauna.py`, `Tools/Build/swarm_glue_typecheck/Stubs.cs`

## 18. Round 10: a bestiary whose strikes burn petals for good

Until round 9 only the Charge pufferfish ever grew a danger plate, so a pilot could fly through three of the four
swarms with nothing at stake. Round 10 gives the other three elements their own strike. A strike is the existing
danger tier (`tier = 1`), so the member's proxy becomes a hostile danger prism in the member's domain, and the
locked economy rule decides the cost (`Docs/ELEMENTAL_ECONOMY.md` §4): an **opposing-domain** pilot who hits it
**burns** petals out of the match; the swarm's own domain is only stung. Nothing gates on domain.

| Element | Creature | When it is dangerous | How to beat it |
|---|---|---|---|
| Charge | pufferfish (unchanged) | startle above `DangerEnter`, until below `DangerExit` | stay calm near it, or hit it before it puffs |
| Mass | **lurker** | while half-startled: `LurkCalm < startle < DangerEnter` | rush it so it bolts (safe), never creep up on it |
| Space | **locust** | a quarter of the cloud at a time, the quarter moving every `LocustPhaseSeconds` | read the shimmer and thread the safe gaps |
| Time | **pack hunter** | startle above `HuntEnter` (0.2, earlier than the pufferfish), until below `DangerExit` | keep your distance; they turn on you early |

**Fair burns (2026-10-08).** The pufferfish and the pack hunter now WIND UP: the plate goes up only after the
startle has shown above its threshold for `PuffWindupSeconds` / `HuntWindupSeconds` (0.4 s each, the lab's
bestiary `WINDUP`), so a strike never lands on the frame it is telegraphed (`SwarmTickJob.WindUp`;
Docs/ELEMENTAL_ECONOMY.md §4.1 "Fair burns").

`SwarmFaunaConfigSO.Bestiary` (default **on**, so every existing swarm config gets it without an asset edit) turns
it off. The rule is `SwarmTickJob.BestiaryStrike`: pure per-member arithmetic on data the tick already had, no new
neighbour queries, so the cost stays flat. Far members show the strike through the GPU tier colour; near ones get it
on the proxy via the existing `SetTier` path.

Verified by `Tools/Build/swarm_glue_typecheck/run.sh` (netstandard2.1). Not run in the editor; see
QA-SWARM-ROUND10-1.

**Round 11g: the burn size is a per-cell switch.** The Swarm cell plays the **Tuned** burn, so a strike costs 1 petal
per element (4 per contact). Every other cell keeps the **Shipped** 5 petals per element (20 per contact). The
switch is `CellConfigDataSO.PetalBurnRule`, authored here by `author_swarm_fauna.py` (`PETAL_BURN_RULE`). See
`Docs/ELEMENTAL_ECONOMY.md` §4.1 for both measured outcomes; QA-SWARM-ROUND11-7.

## 19. Round 11a: one prism system

Until this round a swarm member's body was a prism only in name. Weapons and predators found it through a member
grid that the swarm kept itself (`SwarmMemberQuery.cs`, a hand transcription of the index's predicates). A
dedicated shader drew it (`SwarmMemberInstanced`). The cell counted it through a separate per-swarm volume
aggregate. PR #944 gave the platform virtual prism entries and a batched ECS render service. Round 11a moves the
members onto both, so the game has **one** prism system again: the AOE pass, every prism query, the cell's volume
sum and the render path see a member exactly as they see any prism.

### 19.1 Detection: every living member is a `PrismSpatialIndex` virtual entry

- **One entry per living member.** The owner is the swarm and the slot is the member index. `SwarmEntryLedger`
  (`Swarm/SwarmPrismSync.cs`, pure C#) decides what the index must hold from each published frame:
  - **Birth.** A member registers when it first appears: `RegisterVirtual` with volume |x·y·z| of its body, the
    shield flag for the shielded tier, and its domain from its slot. Its bounding radius is
    `0.5·|Scale|`, the same allowance a swept weapon adds for a real prism.
  - **Slot reuse.** A newborn in a reused slot (a different `BirthTick`) gets a fresh entry.
  - **Changes.** A tier or domain change is pushed (`UpdateShieldState`, `UpdateDomain`, `UpdateCellVolume`).
  - **Death.** `HandleMemberDeath` releases the entry at once (`Unregister`). Its skeleton or its eater holds the
    mass from then on.
- **One bulk position push per tick.** The worker computes each member's stored point while it builds the frame
  (`SwarmTickJob.IndexPoint`). The point is the body prism's centre at the middle of the published step
  (`SwarmBodyPose.Body(alpha 0.5)`). The glue copies ids and points into two persistent native arrays and calls
  `UpdatePositionsBatch` once.
  - **Bound.** The stored point is never further from where the body is drawn than
    **0.5·|step| + |PrismZ|·(the face's half-tick turn)**.
  - **Measured** (R11b, 902 whale members × 11 display alphas): mean 0.18 u, p99 1.2 u, max 5.6 u (at a sharp
    turn). 0.10% of (member, alpha) pairs fall outside the drawn body's bounding sphere. A stored heart (round
    7's `CurPos`) would be off by 4.8 u on average.
- **Count once.** While a member has a real body prism (a proxy whose body has finished creation), its virtual
  entry is **suspended**, and that prism is the member's one entry.
  - `PoseProxies` suspends in the frame the proxy body completes.
  - A proxy that retires without dying resumes the entry, re-filed where the member is drawn now.
  - When the index materialises a member itself (an AOE hit, a `ResolvePrism`), it suspends first. The swarm is
    told through `IVirtualPrismOwner.MaterialiseVirtualPrism`.
- **Volume is the cell's own sum.** `Cell.BindVirtualMass` binds each entry to the host cell's volume id
  (`SetCellBinding(id, cell, false, domain)`). `CellVolumeSumJob` then counts it as volume-only fauna body mass,
  exactly where a fauna body prism lands. The round-8 `SetVirtualVolume` aggregate and its ledger are deleted.
  `LiveVolume` and the phase ladder are unchanged in value (R11c: live entries plus real bodies equal every body,
  error 1e-8).
  - **Edge.** `Cell.ClearAllCellBindings` (cell reset, world retire) drops the bindings. Both paths also destroy
    the swarm, so nothing re-binds.
- **Weapons and predators ask the platform.**
  - **AOE.** The Burst AOE pass walks `_spatial`, so the three blast shapes already meet virtual entries.
    `ResolveExplosionHit` gained two steps for a live virtual entry:
    - **(a) The spare rule first.** A same-domain blast without `affectSelf`, or a non-destructive blast, returns
      before paying for an Instantiate. The exception is a shielding blast on its own domain, which needs the
      real prism.
    - **(b) The owner's budget.** `IVirtualPrismBudget.HasMaterialiseBudget` is checked next (the swarm's
      `MaxHitMaterialisationsPerFrame`, 48). Over it, the hit is deferred into the blast's backlog,
      generation-guarded like every deferred hit, and never lost. `DrainBacklog` now examines only the entries
      queued before it started, so a re-deferred hit waits for the next frame.
  - **Projectiles.** A projectile's swept path now uses `QuerySegmentVirtualIds` + `TryGetVirtualEntry`. The
    contact radius is the round's radius plus the entry's bounding radius, ordered nearest-first with the prisms.
    A virtual hit is materialised at its turn with `ResolvePrism(id, true)`.
    - A trigger round (prisms through PhysX) sweeps only the virtual entries, and only while
      `VirtualCount > 0`.
  - **Sniper.** The sniper's cone uses `QueryConeVirtualIds`. The own-domain skip is read from the entry
    before materialising.
  - **Predators.** `LightFauna` and `WormFauna` call `VirtualFauna.NearestPrey` / `PreyInReach`.
    - **Contract.** `VirtualFauna` (new, owner-agnostic) holds the creature side: `IVirtualFaunaOwner` answers
      diet, grace and band (`IsVirtualPrey`), the heart position, and the proxies the registry does not hold.
    - **Search.** Nearest prey grows a sphere from 64 u, doubling to 2,048 u, then takes the remaining reach in one
      query. A predator with no territory is clamped to 100,000 u.
  - **Hearts.** `ExplosionImpactor`'s lifeform-crystal sweep calls `VirtualFauna.CollectHearts`. The walk is
    widened by the owners' `HeartReach`, the furthest a heart is drawn from its stored point, computed each tick.
    - **Test.** Each heart is then tested where it is drawn, with the 2.4 u heart allowance and the blast's
      narrowphase.
    - **Budget.** Materialisation goes through the same budget. The rest are deferred and forced when the blast
      ends (the round-8 `_batchPending` rule).
  - **No weapon or predator names a swarm any more.** `SwarmMemberQuery.cs`, `SwarmTargets.cs`,
    `SwarmFauna.MemberHit`/`NearestPrey`/`PreyAtMouth`/`CollectMembers` and `ExplosionImpactor`'s
    `ResolveSwarmMembers` are deleted.
- **Platform queries the members are now part of.**
  - The `List<Prism>` queries skip virtual entries (PR #944's contract), so consumers that want them use the
    `*VirtualIds` twins. The twins are built on the SAME predicate code (R11a).
  - Flora growth reservations (`IsOccupied`-style checks over `_spatial`) now see members, which occupy space.
    This is intended: a plant no longer grows through a swarm.
- **Changes from round 8 worth knowing.**
  - Round 8 tested members against a cone/cylinder blast's swept-SO-FAR slab. The platform tests each frame's
    slab against the stored point, like any prism. A member is ~1 u per frame against a front that moves tens of
    units, so a slip between slabs needs a member to outrun the blast's front. Not measured in-engine.
  - A blast with `ForceLegacyPhysics` on (the AOE benchmark's A/B switch) cannot hit virtual members. Nothing
    is ever hit by a virtual entry's collider, because it has none.

### 19.2 Rendering: member bodies are `PrismRenderService` entities

- **Entities, not a shader.** `SwarmEntityLedger` (pure C#) plans each tick. Each slot gets ONE entity the first
  time it holds a member, made in a single `CreateBatch` (clones are born hidden). The entity is reused by every
  later member in that slot. Members are shown while they live (`QueueVisible`, flushed as one structural change
  per direction), hidden at death in the same frame (`HideNow`), and destroyed only with the swarm.
- **Pose per frame.** The pose is computed once per frame:
  - `SwarmBodyPose.PoseMatrix` computes every shown member's matrix at this frame's display alpha. This is
    `SwarmMemberInstanced.hlsl`'s body pose term for term: interpolated root, `LookRotation(face, BY | BZ)`,
    PrismZ seat, Scale, and the newborn **bloom** about the heart (smoothstep from 0.001 over `bloomTicks`).
  - Since round 11a-2 it runs in the Burst `SwarmPoseJob`, scheduled early in `Update`.
  - ONE `SetTransformsBatch` chained on that job then writes the matrices (a Burst `ComponentLookup` write). §19.4
    has the details.
  - The bloom is folded into the matrix rather than `StampGrow`. The matrix is rewritten every frame anyway,
    and `StampGrow` scales about the prism's centre, not the heart.
- **Looks.** The nine looks are tier (plain, danger, shielded) × domain slot. Each is the theme's per-domain
  material (`ThemeManagerDataContainerSO.TeamMaterialSets[domain]`: `BlockMaterial`, `DangerousBlockMaterial`,
  `ShieldedBlockMaterial`), so members wear exactly what a prism of that tier and domain wears.
  - A domain the theme has not painted falls back to `BaseMaterialSet`, warned once.
  - The tick diffs every shown member's look and restyles all changes with ONE new
    `PrismRenderService.SetLooksBatch`. It writes the material id and the look's colour trio in a Burst pass.
  - **MultiDomain colours** (Flags bits 7-8), **tiers** and **round-10 strikes** (the danger tier) are all looks.
  - A team recolour rebuilds the looks and restyles everything.
  - The shielded tier is the shielded material only. A far member shows no octahedron morph; its proxy shows the
    real shield.
- **Open-with-distance (§15)** comes from the platform material's own spread, so it is identical to a prism's
  by construction. One side effect: a member that is blooming far away shows its (world-size) spread on a tiny
  body for its few bloom ticks.
- **Fallback.** `SwarmFaunaConfigSO.UnifiedPrismBodies` (default **on**). Off, or when `PrismRenderService` is
  disabled or `CreateBatch` declines (no ECS world), the round-7 instanced body draw takes over automatically
  (`SwarmMemberRenderer.DrawBodies`), with a warning. Detection is the index's in both cases.

### 19.3 Hearts stay on the instanced crystal draw

The evidence says moving hearts is not a clear win, so they stay (the reasons are also in `SwarmMemberRenderer`'s
class doc):

- **Not prisms.** A heart is not a prism, and no platform prism effect applies to it: no spread, no shield, no
  danger look.
- **Mesh.** It draws one of several crystal meshes per element. That would mean several entity batches per swarm
  and a re-mesh on every element change.
- **Molt.** Its **molt** (`HeartFrom`/`HeartTo` with the molt clock) re-forms the crystal between meshes in the
  shader. An entity would need a structural mesh swap twice per molt.
- **Tint.** Its neutral tint is per element, not per domain.
- **Cost.** It would add ~2,200 more matrices to the per-frame CPU pose pass (§19.4) for no visual or rule
  change. The instanced heart draw costs the main thread one `RenderMeshPrimitives` per element.

### 19.4 Costs: honest against the §13/§14 budget (round 11a-2)

Round 7's budget was ~0 main-thread cost at ~3,000 members: 0.002 ms per frame (one draw call per element, with
interpolation in the vertex shader). Round 11a missed it by about 0.4-0.5 ms per frame, because a managed pose
loop and a managed handle loop ran on the main thread. Round 11a-2 (`overnight/prism2`) moves that work onto Burst
jobs.

**What changed:**
- **The pose is one function.** `SwarmBodyPose.PoseMatrix` is a scalar, Burst-compilable static function: field
  reads, `KernelMath` (never `MathF`: Burst cannot find `MathF`'s internal calls, and until 2026-10-07 this
  job failed Burst compilation on `MathF.Sqrt` and ran managed; see `Docs/SUBSTRATE_FAUNA.md` §7.6), no
  `System.Numerics` method, no allocation. Two callers run it:
  - **The game.** `SwarmPoseJob`, a `[BurstCompile] IJobParallelFor` in batches of 128, writes `float4x4`
    directly. It reads native copies of the published frame and of the shown-slot list, refreshed once per tick (two
    memcpys).
  - **The harness.** R11d runs the same function against round 11a's `System.Numerics` pose, which is kept as the
    reference (`ReferenceMatrix`). Over 8,118 poses, including the `upAlt` branch and newborns, the largest
    difference is 6e-5 u, which is float rounding at world coordinates.
  - **The Burst gate.** `check_burst_pose.py` runs inside `run.sh`. It is a textual check that the function stays
    inside what Burst compiles. Its negative control is the round-11a pose, which trips 5 rules.
  - **Found 2026-10-08: `MathF.Sqrt` broke Burst for the whole game.** The pose first called `MathF.Sqrt`, as the
    gate recommended. In Unity's Mono that is an InternalCall that Burst cannot link. Editor.log reads
    `` Unable to find internal function `System.MathF::Sqrt` ``. Every Assembly-CSharp job shares one Burst library,
    so from 10-05 every game job ran as managed code (`Docs/SUBSTRATE_FAUNA.md` §7.6, whose agent kernel had the
    same defect; `Docs/SKIM_RACE_AI.md` §8.0k). The pose now calls `(float)Math.Sqrt`. That is a Burst intrinsic and bit-identical to `MathF.Sqrt`,
    and R11d is unchanged. The gate now fails on any `MathF` member other than `Min/Max/Abs/PI` anywhere in
    `SwarmBodyPose`, and on the 10-07 file it reports the one `MathF.Sqrt`.
- **The job runs alongside other work.** `SwarmFauna.Update` schedules the job as soon as the frame's alpha is
  known and wakes the workers with `ScheduleBatchedJobs`. It then poses the proxies and issues the heart draw while
  the job runs.
- **One transform write.** At the end of `Update`, a new
  `PrismRenderService.SetTransformsBatch(handles, matrices, count, JobHandle dependsOn)` does the following:
  - resolves handles to entities in a Burst job (`ResolveHandlesJob`), in parallel with the pose;
  - schedules the existing Burst `LocalToWorld` write on both jobs;
  - completes once.
  - If same-frame queued poses exist, it completes the dependency and takes the old overload. That overload drops
    the queued poses per entity, which is managed work.
- **The index update is a Burst job.** `PrismSpatialIndex.UpdatePositionsBatch` now runs as `UpdatePositionsJob`, a
  Burst `IJob` run inline:
  - An entry that did not move is skipped before anything is written.
  - An entry that stayed in its 8 u bucket gets one field write.
  - Only a bucket crossing pays the hash-map remove and add. That is 10.2% of members per tick (R11b).
  - The job never grows the map. It stops at the first add that could exceed capacity, and the old managed loop
    finishes from there, growing as before. The result is therefore exactly the managed loop's.

| when | work | estimate at ~3,000 members |
|---|---|---|
| per FRAME | schedule `SwarmPoseJob` + `ScheduleBatchedJobs` | ~0.01 ms |
| per FRAME | the pose itself, on the job workers | not on the main thread. Upper bound without Burst: 0.13 ms wall (R11d, the job's shape on a 4-core .NET pool); managed single-thread 0.32 ms. Burst should be several times faster |
| per FRAME | main-thread wait at the transform write | ~0 when proxy posing and the heart draw cover the pose job, otherwise its remaining wall time (~0.01-0.03 ms with Burst, estimated) |
| per FRAME | `SetTransformsBatch(..., dependsOn)`: one `NativeArray` alloc, two schedules, `CompleteDependencyBeforeRW`, one complete | ~0.02-0.04 ms (not measured) |
| per TICK (10 Hz) | `SyncIndex`: managed realBody/heart-reach scan over the slots, 2 memcpys, Burst `UpdatePositionsJob` (~300 hash moves + ~2,700 field writes) | ~0.03-0.06 ms per tick (not measured) |
| per TICK | `SyncEntities`: managed O(cap) ledger + 2 memcpys for the job inputs; `CreateBatch` only for first-time slots; one `SetLooksBatch` for changes | ~0.03 ms typical |
| per TICK | `SwarmEntryLedger.Sync`: O(cap) compares, index calls only on change | ~0.02 ms |

- **Net (estimate, not measured in Unity).** About **0.03-0.07 ms per frame** on the main thread for 3,000
  members, plus ~0.1 ms on tick frames. Round 11a cost ~0.4-0.5 ms per frame plus ~0.2 ms per tick.
  - That is close to, but not at, round 7's 0.002 ms. What remains is the fixed cost of handing matrices to ECS:
    schedule, complete and the `LocalToWorld` sync point. Round 7's shader-side interpolation never paid it.
  - The managed per-slot loops left (`SyncIndex`'s realBody scan and the two ledgers) are O(cap) once per tick,
    not per frame.
- **Turning it off.** `UnifiedPrismBodies` off returns to round 7's draw cost. The index entries, and their
  per-tick cost, remain either way.
- **Colliders: unchanged.** A virtual entry has no collider, and proxies are as in round 8.

### 19.5 Invariants (§16.5 restated)

| law | holds? | how |
|---|---|---|
| hittable at range | yes | AOE (platform resolve), projectile, sniper: §19.1 |
| predatable | yes | `VirtualFauna.NearestPrey`/`PreyInReach`: same diet, grace, band; budgeted materialisation |
| counted in `LiveVolume` / the phase ladder | yes | bound virtual entries in `CellVolumeSumJob`; R11c count-once |
| never counted twice | yes | suspended while a real body exists; R11c (and its negative control) |
| shielded mass never food | yes | the shielded tier registers shielded, and `IsVirtualPrey` now refuses it outright (new this round: round 8 relied on the proxy) |
| mass conserved / no imposed death | yes | unchanged: a death is still only a proxy's sealed `Fauna.Die` |
| continuity of existence | yes | the entity's matrix is the shader pose (R11d); a proxy appears under an unchanged picture |
| MultiDomain colours, tiers, round-10 strikes | yes | looks (§19.2) |
| molting hearts | yes | hearts unchanged (§19.3) |
| newborn bloom | yes | folded into the matrix (R11d) |
| open with distance (§15) | yes | platform material spread |

### 19.6 Proof (headless)

All runs use `export DOTNET_ROOT=/usr/lib/dotnet` and a private `TMPDIR`. Other workers share the default
`/tmp/swarm_core_harness`.

- `bash Tools/Build/swarm_glue_typecheck/run.sh` passes with `type-check OK`. It now covers
  `SwarmPrismSync.cs`, `VirtualFauna.cs` and stubs for every new API: the virtual-entry API,
  `IVirtualPrismBudget`, `PrismRenderService.CreateBatch`/`SetTransformsBatch`/`SetLooksBatch`/`QueueVisible`/`Destroy`,
  `NativeArray`, `float3`/`float4x4`, `TeamMaterialSets`, `Cell.BindVirtualMass` and `Fauna.LivingHeart`.
- `bash Tools/Build/swarm_core_harness/run.sh` exits with rc 0.
  - **R11a** is the query executable. It replaces R8a/R8b. `extract_burst_predicates.py` now also lifts
    `VirtualQueryShape` and the three `*VirtualIds` queries' shape construction, and fails if
    `QueryConeVirtualIds`' preprocessing drifts textually from `QueryCone`'s.
    - Sphere vs `AOESpatialQueryJob`, segment vs `QuerySegment`, and cone vs `QueryCone`: 1,000,000 points each,
      **0 disagreements**.
    - Three mutants are all caught: strict `<`, unclamped segment, and dropped minimum radius.
- `SWARM_DENSITY=5 bash Tools/Build/swarm_core_harness/run.sh "Assets/_SO_Assets/Swarm Fauna/Plans" tickjob`
  ends with `tick job: OK` (R7a-g unchanged, then R11b-e):
  - **R11b.** `IndexPoint` is exactly `Body(0.5)`. Every displacement is within the stated bound (§19.1 numbers).
    Fewer than 1% of pairs fall outside the bounding sphere. The negative control (a stored heart) is ~27× worse
    on average.
  - **R11c.** The ledger runs against a model of the index's virtual-entry contract: ids recycled, live or
    suspended, misuse counted.
    - The run is 400 ticks with 72 kills, 55 reused slots, 720 proxies made and 766 retired, and 84 hits
      materialised by the index.
    - **0** count-once violations after every sync and every between-tick event. The volume error is 1e-8.
    - Ids are recycled (highest 115 for 960 slots).
    - Negative control (proxies withheld): 181 members seen twice, volume over by 19%.
  - **R11d.** The matrix's translation equals `BodyAt` (within 6e-5 u since round 11a-2's scalar pose), the basis
    is orthogonal, and each column is the body's Scale. The bloom is 0.001 at birth and 0.500 half way. A dead slot
    gives the zero matrix.
    - Round 11a-2: `PoseMatrix`, the function the Burst job runs, matches round 11a's pose within 6e-5 over 8,118
      poses.
    - Cost: managed single-thread 0.32 ms for 3,000 members; the job's shape on a .NET pool takes 0.13 ms wall.
  - **Burst gate.** `check_burst_pose.py` passes, and its negative control trips 5 rules.
  - **R11e.** Over 300 ticks, shown == alive every tick. An entity is made once per slot and reused, a death
    hides at once, and a failed `CreateBatch` is retried.
- `python3 Tools/Build/author_swarm_fauna.py --check` passes.

### 19.7 What is NOT proved

- **Nothing ran in Unity.** The ECS entities and their look restyle (`SetLooksBatch`, new) have not run: the
  Burst jobs, the material-id swap, and that a hidden-born clone with a bloom-scaled matrix draws correctly.
- **Burst compilation is not proven.** `SwarmPoseJob`, `ResolveHandlesJob` and `UpdatePositionsJob` (round 11a-2)
  have not been Burst-compiled. `check_burst_pose.py` is a textual gate on the pose function only.
  `UpdatePositionsJob`'s equivalence to the managed loop is by construction and review; no test runs it.
- **Not type-checked.** The platform files outside the swarm type-check are only syntax-checked:
  `ExplosionImpactor`, `Projectile`, `SniperShotActionExecutor`, `LightFauna`, `WormFauna`,
  `PrismSpatialIndex` and `PrismRenderService`.
- **Not measured in-engine:** every per-frame and per-tick cost in §19.4 (the Burst numbers there are estimates), the AOE behaviour against a moving member at
  a slab boundary, and the visual parity of platform materials against the round-7 shader (spread, palette).
- **Cost of the larger index.** `UpdatePositionsBatch`'s bucket churn has not been measured with a full
  Atlantis-sized index (69k prisms) sharing buckets with members.
- **Bucket-walk heuristic.** A virtual-id query wider than the index's linear-scan threshold scans
  `_highWaterMark` entries. That is cheap per call, but a predator with no territory pays it once per behaviour
  tick when no member is near.

### 19.8 Files

- **Platform.**
  - `Controller/Managers/PrismSpatialIndex.cs`: `IVirtualPrismBudget`, virtual bounding radius,
    `TryGetVirtualEntry`, `HasMaterialiseBudget`, `Query{Sphere,Segment,Cone}VirtualIds`, the AOE spare rule +
    budget deferral, and the `DrainBacklog` examinable bound. Round 11a-2 adds the Burst `UpdatePositionsJob`.
  - `Controller/ECS/Rendering/PrismRenderService.cs`: `SetLooksBatch`; round 11a-2 adds the
    `SetTransformsBatch(..., JobHandle)` overload and `ResolveHandlesJob`.
  - `Controller/Environment/Cell.cs`: `BindVirtualMass`; the round-8 virtual-volume aggregate is deleted.
  - `FloraAndFauna/VirtualFauna.cs` (new).
  - `Fauna.cs`: `LivingHeart`.
- **Swarm.**
  - `Swarm/SwarmPrismSync.cs` (new): `SwarmBodyPose` (`PoseMatrix`, the Burst-compilable pose, round 11a-2),
    `SwarmPoseMatrix`, `SwarmEntryLedger`, `SwarmEntityLedger`.
  - `Swarm/SwarmPoseJob.cs` (round 11a-2): the per-frame Burst pose job.
  - `Swarm/SwarmFauna.cs`
  - `Swarm/SwarmTickJob.cs`: `IndexPoint`; the grid, `VolumeBySlot` and `Counted` are removed.
  - `Swarm/SwarmMemberRenderer.cs`: `DrawBodies`.
  - `Swarm/SwarmFaunaConfigSO.cs`: `UnifiedPrismBodies`.
  - Deleted: `Swarm/SwarmMemberQuery.cs`, `Swarm/SwarmTargets.cs`.
- **Consumers.** `ExplosionImpactor.cs`, `Projectile.cs`, `SniperShotActionExecutor.cs`, `LightFauna.cs`,
  `WormFauna.cs`.
- **Tools.**
  - `swarm_core_harness/`: `QueryHarness.cs` (R11a), `TickJobHarness.cs` (R11b-e), `extract_burst_predicates.py`,
    `BurstShim.cs`, `run.sh`.
  - `swarm_glue_typecheck/`: `Stubs.cs`, `run.sh`.
  - `author_swarm_fauna.py` (comment).
- **QA.** QA-SWARM-ROUND11-1.

## 20. Round 11b: the Living Ecology substrate shares the cell

The Swarm cell now also holds three populations of the research's **agent substrate**: pack hunters, locusts and
lurkers. One agent model, with the species as data, runs off the main thread. Full write-up:
**[`Docs/SUBSTRATE_FAUNA.md`](SUBSTRATE_FAUNA.md)**.

What it shares with the swarm, and what it adds:

- **Shared with the swarm** (`Swarm/` files are unchanged):
  - the tick-job shape (§14) and its `SwarmInstance` and `SwarmJobState`;
  - the member shader for hearts (§14);
  - the index ledger `SwarmEntryLedger` and the body pose `SwarmBodyPose` (§19);
  - `VirtualFauna`, so predators and blasts reach agents through the same front door as members.
- **The cell's two generators.** `author_swarm_fauna.py` still owns the cell. Two hooks call
  `author_substrate_fauna.py`:
  - `profile_entries()` adds the three populations to the spawn profile;
  - `proxy_colliders()` adds their proxies to the ceiling: +78, 1056 worst case vs 1200.
- **Stakes.** A striking agent is a danger prism in its domain (§18's petal burn). The pack strikes all at once when
  its ring closes, then is winded for 3 s.
- **QA.** QA-SWARM-ROUND11-2.

## 21. Round 11c: threat flora in the rim (snap traps and a physarum grove)

Round 11c plants two plants that hurt you in the Swarm cell. Full design, proof and findings:
**[`Docs/THREAT_FLORA.md`](THREAT_FLORA.md)**. QA: `QA-SWARM-ROUND11-3`.

- **Where.** A sector of the rim shell, radius 1,095-1,192 u and half-angle 18° about `normalize(1, 0.3, 0)` from
  the cell centre. It lies past the outer swarm band (ends at 1,080) and inside the membrane (1,200), so no swarm
  is penned through it or grazes it. The colour rule holds: the config says where the grove is, never its domain.
- **Snap traps** (Time element, `SnapTrapFlora`). Venus flytraps of 27 prisms (stalk, two lobes, danger teeth)
  with the heart crystal in the jaws. They sense a vessel at 146 u, glow (the telegraph), arm, and snap when your
  path crosses the mouth; the closing lobes and the teeth are danger prisms, so an opposing-domain hit burns
  petals. Three clumps share one rhizome reserve; heliotropism turns the mouths toward traffic inside a 60° cone,
  which keeps the jaws between the swarm band and the membrane.
- **Physarum grove** (Space element, `PhysarumSclerotium`). A 3D Jones slime mould that cables the sector between
  food and your trails. The cables carry a Greenberg-Hastings danger pulse at ~65 u/s; the sclerotia (hearts)
  climb into the cables and beat danger every ~3 s after a 0.8 s glow. A cut cable re-forms.
- **Ecology.** Mass is conserved per colony (the trap rhizome and the network reserve both audit to 0); no timers
  or TTLs; prisms are laid from and resorbed to the reserve with flights, never popped; one crystal per lifeform;
  shielded mass is never food.
- **Collider budget.** The grove's 20 always-on hearts bring the cell's worst case to 1,160 of 1,200
  (978 + 78 substrate proxies + 84 builder proxies + 20; `author_swarm_fauna.py` and `author_threat_flora.py`
  both check it). The grove and round 11e's builders never take each other's mass (`THREAT_FLORA.md` §4.1).
- **Gates.** `Tools/Build/threat_flora_harness/run.sh` (the shipped cores, plus the glue type-checked against
  hand-copied stubs) and `python3 Tools/Build/author_threat_flora.py --check`.

## 22. Round 11d: the jolt, the time→space switch, round 10 hardened

Three loose ends from the research (`Tools/NCA/DISCOVERIES.md`, "open problems") and from round 10, closed in the
sort core (`SwarmSortCore`), the tick job's strike rule (`SwarmTickJob.StrikeState`) and the harness. Every new core
option defaults OFF in `SwarmSortParams` except the region-map fix, so the harness's research modes still reproduce
the Python models; the game turns them on through `SwarmFaunaConfigSO` (authored by `author_swarm_fauna.py`, `--check`
green).

### 22.1 The post-cull jolt (research open problem 2)

**What the research saw.** Right after a cull or a strike, combo / sortfeel / posinfo2 pace spikes to 4-7x the
change's own median (swarm_smooth's `lurch`: the worst step's p95 speed over the event's median p95); evo eases in at
~1.7. `run.sh jolt <plans> <seeds> <modes>` computes the same lurch in C# (no torch) on the research's own events (the
4 standard switches by `cull_to` + a strike on every plan): research sortfeel (frac 1) reproduces it at **mean 5.7,
worst 7.3**.

**The cause, measured** (`jolt` with `SWARM_SORT_RESEARCH` overrides and the `JOLT_SURVIVORS` / `JOLT_NEWBORN` /
`JOLT_HATCH` diagnostics):

- It is the **regrowth**, not the cut. With laying off (`LayRate=0`) the same events score lurch 1.8. With the
  newborns' fate pull switched off, every strike scores 1.2.
- Newborns hatch **~10 well-sigmas from their fated well** (median 6.6-12.8 at seed 7): the homeostat's parent is any
  random member, budding in a random direction, and the hatchling's fate is the most-short well (the wound) wherever
  it is. It then crosses the body at the clipped pull (`WellClip` 0.52), and every neighbour it would trade places with
  adds a Potts-swap spring (`Swap` x half the offset, 0.8-2.3 voxels/step at the peak, 2-4x the well pull), shoving
  survivors the other way. ~5% of the body moving at VMax against a median of 0.12 is the 4-7x.
- The game's round-6 ship hides most of it: the 1-in-8 coasting is a low-pass, and the 0.1 velocity noise raises the
  median (finding 40). At its own dials it comes back: `SortUpdateFraction 4` (QA-SWARM-ROUND6's dial) worst 2.94,
  5/24 events over swarm_smooth's `LURCH_OK` 2.5; `SortNoise 0` worst 3.87; every member every step worst 3.62.
  Its heals peak ~30 steps after the strike = the 20-step kill hold + hatch + travel: **the flood of eggs the step the
  hold lifts**.

**The fix: the body regrows from the wound, and its laying eases back in.** Three local rules, no clamp on motion:

| `SwarmSortParams` | config | rule |
|---|---|---|
| `BudAtWound` | `SortBudAtWound` (on) | the egg the homeostat chose is budded, toward a short well of its type (picked in proportion to need), by the member of its lineage standing nearest that well. The parent is still a real member next to the egg (continuity holds). |
| `FateNear` | `SortFateNear` (on) | a member choosing a fate joins the NEAREST of the wells its type is short of by a whole member (lateral inhibition still decides which wells are open). |
| `LayRamp` | `SortLayRampSeconds` 12 (120 steps at 10 Hz) | after a WOUND the lay cap eases from 1 egg a step back to LayMax (smoothstep). A wound sets it back by 3x the share of the body lost (a third: all the way; one member of 800: 0.4%), and it recovers on the clock, so steady grazing is never throttled (R9d at density 5 is unchanged: 818 members). A committed switch also restarts it. |

Tried and dropped (all measured in `jolt`, numbers in this session's log): a sensed body centre that lags the
centroid (cures the first 5 steps of a strike, nothing after), a ramped fate gain / juvenile speed (only delays the
sprint: the peak moves from step 12 to step 30-90), one swap partner per step, a swap clip, budding into free room,
wound-edge parents first, and diluting an orphan team (§22.2: hurt).

**Proof** (`Round11dHarness` R11d-J, asserted in `run.sh <plans> sort`; seeds 7/23/41, 24 events a config):

| config | round 6 lurch mean / worst / events over 2.5 | round 11d |
|---|---|---|
| shipped (1-in-8, noise 0.1) | 1.59 / 2.55 / 1 | **1.46 / 1.89 / 0** |
| dial `SortUpdateFraction 4` | 2.17 / 2.94 / 5 | **1.90 / 2.41 / 0** |
| dial `SortNoise 0` | 2.04 / 3.87 / 5 | **1.81 / 2.50 / 0** |
| every member every step | 2.57 / 3.62 / 15 | 2.05 / 2.94 / 5 |

The research's own scorer (`score_sortfeel.py --smooth`, swarm_smooth's formulas, seeds 7/23/41; raw:
`score_sortfeel_round11d_results.txt`): **shipped smoothness 0.917 → 0.954, worst lurch 3.20 → 2.02, birth burst
0.173 → 0.110**; at the `SortUpdateFraction 4` dial 0.861 → 0.927 (worst lurch 3.34 → 2.48). Accuracy holds: game
yardstick **65/65** at seeds 7/23/41/101/1000 (round 6: 65/65), organic band unchanged (planar excess 0.015, osc
0.041), 0 self-inflicted deaths. The dragonfly's own-plan loss moves within noise (5.34-6.21 vs 5.49-5.71).

**Not fixed:** the research's frac-1, noise-free sortfeel (no game features) still lurches ~4: its settled median is
0.12 voxels/step, and any regrowth faster than ~0.3 reads as a jolt by this metric. The game never runs that config.

### 22.2 dragonfly → jellyfish (time→space; research open problem 1)

**Cause: the region map orphaned the jellyfish's own tissue by its id.** `PickPerm` is `sort_model._pick_perm`: an
n-region plan's slots map only onto domain ids 0..n-1 (`swarm_nca.PERMS`), and the cost never counts who it leaves
out. The dragonfly is the only three-region plan; after `cull_to(space)` its Space body often wears domain 2, and the
two-region jellyfish can then only be worn by domains 0 and 1, so ~60% of the survivors were orphaned at the switch and
~25% of the regrown body stayed orphaned (`switchdiag`). That is the research's "orphan third team" floor (~25 f):
loss 8.6-9.6. The research fixed the same id bug in its scorer (`LOSS_PERMS`) but not in its models.

**Fix** (`RolesFromAnyDomain`, on; `RoleOrphanWeight` 3): the map ranges over every injective slot → domain map, and
each member of a domain left without a region costs 3 misplaced crystals (a domain is a lineage and never changes; a
crystal molts). With every domain given a region (any three-region plan, any body grown from two domains) the cost is
sort's exactly: every own-plan body grows **bit-identical** (asserted, R11d-T). Diluting an orphan team instead
(stop counting it as tissue so the owners lay past it) made the switch WORSE (loss ~10): the orphans already sit in the
regions, and the extra owners crowd them.

**Proof** (research modes = the research model + this fix, scored by the UNCHANGED `swarm_loss` + `_passes`, 3 samples,
loss-8 bar, `score_sortfeel.py --assert-pass researchSortFeelDom3D0F8,researchSortDom3,gameSortFeelWndFnLr120D0F8`
exits 0):

| mode | time→space loss at 7 / 23 / 41 / 101 / 1000 | yardstick |
|---|---|---|
| research sortfeel frac 8 (round 6) | 9.49 / 8.59 / 6.97 / 9.41 / 9.62 | 61/65 (time→space x4) |
| **+ round 11d's map** | **4.00 / 4.39 / 4.14 / 3.55 / 4.84** | **65/65** |
| research sort (round 3) + the map | 3.45 / 3.25 / 3.45 / 3.21 / 3.86 | 65/65 |

The held-out seeds 101 and 1000 pass like the others; time→space now lands within ~1.5 of the jellyfish's own-plan loss.
R11d-T asserts the mechanism without torch: orphan share after the switch, 9 samples, sort's map mean 0.21 vs 0.03
(max 0.05). The game's lineage mode (`PickOwners`, round 9) never used this path; the lineage harness stays green.

### 22.3 Round 10 hardened (`SwarmTickJob.StrikeState`)

Round 10 had only a type-check. Reviewed adversarially and rewritten as one pure, static state machine (calm / noticed /
striking / bolted) that the harness drives directly (R11d-B):

- **Bug: the lurker bit the pilot who rushed it.** Round 10 read the band (`LurkCalm < startle < DangerEnter`) every
  tick, so a bolted lurker (startle 0.95) bristled again for **20 ticks** on the way back down (decay 0.9/tick). Now a
  lurker that bolts stays safe until it is calm (startle < LurkCalm / 2): 0 ticks.
- **Bug: lurker flicker at either band edge.** With startle jittering ±0.012 around LurkCalm or DangerEnter, round 10
  toggled the plate 189 and 211 times in 400 ticks. Now the plate rises after two ticks in the band (a rush carries a
  member straight through without a flash) and drops with hysteresis: 1 and 0 toggles.
- **Latent bug: inverted hysteresis.** A designer setting `DangerExit` above `HuntEnter` made the hunter toggle every
  tick (400 in 400). Exit is now `min(DangerExit, entry)` for the hunter and the pufferfish.
- **Species change mid-strike.** A molt into another element now starts that species' rules from calm.
- **NaN / negative startle** reads as calm (no plate can stick on).
- Verified correct and unchanged: the locust's phase arithmetic (each member one phase in four, a quarter of the cloud
  at a time, switching only on phase boundaries), the hunter's and pufferfish's thresholds, Bestiary off.
- **GPU colour vs proxy tier agree by construction:** both read `Instances[i].Tier` from the same front buffer
  (`SwarmFauna` proxy `SetTier`, the entity restyle). A live job (a vessel creeping along a grown whale's flank, then
  charging through) raises plates, publishes no NaN, and no member's plate changes more than 5 times in 160 ticks.
- **For the lead (not changed here, round 11a's file):** `SwarmPrismSync` registers `shield = Tier == 2`, and a
  pufferfish's danger plate wins over its shield in the tier, so a puffed shield member is registered UNshielded
  (food, a steering target, one-hit) for as long as it is puffed.

### 22.4 Files and commands

- `Swarm/SwarmSortCore.cs`: `RolesFromAnyDomain`, `RoleOrphanWeight`, `PERMS_ANY`; `BudAtWound` + `WoundBud`,
  `FateNear`, `LayRamp` + `LayEase`.
- `Swarm/SwarmTickJob.cs`: `StrikeState` (replaces `BestiaryStrike`), per-slot state + species.
- `Swarm/SwarmFaunaConfigSO.cs`, `SwarmFauna.cs` (`BuildSortCore`, 3 lines), `author_swarm_fauna.py` (+ bool defaults
  in `--check`), the four Swarm configs re-authored.
- Harness: `Round11dHarness.cs` (R11d-J/T/B, run by the sort suite); `SortFeelHarness.cs` (`jolt`, `switchdiag`, mode
  tokens `Dom3` / `Wnd` / `Fn` / `Lr<k>`); `SortHarness.Game` = the shipped config (= `gameSortFeelWndFnLr120D0F8`);
  `score_sortfeel.py --assert-pass`; raw results `score_sortfeel_round11d_results.txt`.
- QA: QA-SWARM-ROUND11-4.

## 23. Round 11e: creatures that steal and build

Two new species take prisms that already exist and give them a new owner:

- **The fortress colony.** Workers steal loose mass and wall their core in with it. A cut wall knits shut: with the
  alarm and gap rules and a 30% defender caste, t50 is 5.5 s, against 23.8 s for ordinary building.
- **The thief nest.** It sits on a plant. Its thieves tail a ship and snatch its warm wake (trail at most 1.5 s
  old), then fly it home at half speed to a visible hoard. Knocking a laden thief down returns the prism.

They share the swarm's member machinery: GPU-drawn members, `SwarmTadpoleFauna` proxies near vessels, round 11a's
virtual index entries through `SwarmEntryLedger`, and `IVirtualFaunaOwner`. Neither species creates or destroys a
prism, so structures add 0 colliders.

The full write-up, proof and limits are in [`Docs/BUILDERS_AND_THIEVES.md`](BUILDERS_AND_THIEVES.md). QA:
QA-SWARM-ROUND11-5.

## 24. Round 11f: a far swarm costs nothing, and every creature has a stomach

This round ports the research's hierarchical-ecology architecture (regions, a 1 Hz macro cohort ledger, one conserved
stomach). The full write-up, every gate's number and the limits are in
**[`Docs/ECOLOGY_LOD.md`](ECOLOGY_LOD.md)**.

What changes for the swarm:

- **It collapses when far and unseen** (`SwarmFaunaConfigSO.MacroLod`, on by default):
  - its 10 Hz worker tick stops;
  - its frozen formation drifts rigidly toward its goal once per second;
  - its index entries stay, so LiveVolume and the phase ladder read the same mass;
  - it keeps grazing at the macro cadence.
- **It expands before a pilot can see it.** This happens on the research prefetch radii (280 u, or 450 u ahead), with
  a per-frame guard for fast pilots. It also expands at once when hit, or when a starving member is due to be shed.
- **`SwarmTickJob.Translate` / `ISwarmCore.Translate`** move the core, the published frames, the index points and the
  anchor together, so expansion never jumps.
- **The host.** `CellEcologyLod` is the per-cell host. Since round 11f-2, substrate populations (frozen blocks) and
  builder colonies (fortress, thief nest, wearers roosting at torpor) implement the same `IMacroPopulation` contract,
  and the threat flora's network runs on slowed time when nobody is near; see ECOLOGY_LOD.md §6.

Every other creature's `starvationSeconds` is now a conserved stomach, migrated so a standard leaf meal behaves as the
clock did (ECOLOGY_LOD.md §2). The volume-paid feed is opt-in per cell (`CellConfigDataSO.ConservedFaunaStomach`,
ECOLOGY_LOD.md §2.0) and only the Swarm cell sets it; everywhere else any feed is still a full refill.

**QA.** QA-SWARM-ROUND11-6.

## 25. Round 11h: a real compile, and what it caught

Until now every round's Unity glue was type-checked against hand-written stubs (`swarm_glue_typecheck`,
`substrate_glue_typecheck`), and several platform files were only syntax-parsed. Stubs can only check what
their author already believed about the API. `Tools/Build/unity_refcompile/run.sh` (README beside it) now
compiles **all of Assembly-CSharp and every package assembly it references** the way a Unity player build
would: Entities 1.4.2, Entities.Graphics, Collections, Mathematics, Netcode, InputSystem, Cinemachine, the
Services packages and the rest come as source at their exact `packages-lock.json` versions. URP/SRP come from the
Graphics 6000.0 branch. The engine comes as Unity 6000.0.75 reference DLLs, de-publicized against the 2021.1
engine. The Entities and Reflex source generators run. The `player`, `player-dev` and an approximate `editor`
configuration are all green.

It found two errors from tonight that the stubs could not see. Each would have stopped the project compiling on
open:

- **CS0104 `Random` is ambiguous** in `SwarmFauna` (round 11a), `ThreatGrove` (11c) and `BuilderColonyFauna`
  (11e). These files import both `Unity.Mathematics` and `UnityEngine`, and both namespaces declare `Random`. The
  stubs had no `Unity.Mathematics.Random`. Fix: `using Random = UnityEngine.Random;`.
- **CS1061 `EntityManager.GetComponentLookup` is `internal`** in Entities 1.4.2. `PrismRenderService` called it
  at 12 sites (the batched create/transform jobs from the prism-platform round). Fix: the public route is a
  system's `ComponentSystemBase.GetComponentLookup`. A `[DisableAutoCreation]` `PrismRenderLookupSystem` is
  created on demand in the service's world and joins no update group. It exists only to issue those lookups.
  The cache is cleared whenever the cached world changes.

What it still cannot see is listed in the README. In short: Unity 6000.0 to 6000.3 engine additions (these would
show as false errors, not false passes), the unfetchable Services.Multiplayer/Friends/Leaderboards/Playmode
packages (files that use them are bucketed, not gated), real `UnityEditor` 6 API (the `editor` config uses the
2021.1 UnityEditor), ILPostProcessors, Burst and IL2CPP. QA: `QA-COMPILE-ROUND11H-1`.


## 26. The showcase cell, all together (round 11-9)

Each creature family had its own harness, but none had run with the others: one world, one prism store, one collider
budget and one mass ledger. **`Tools/Build/showcase_cell_harness/`** compiles every pure core that ships into one
program. It lays them out exactly as the Swarm cell's authored assets place them, and flies three scripted pilots
through the cell.

```
export DOTNET_ROOT=/usr/lib/dotnet TMPDIR=<private dir>
bash Tools/Build/showcase_cell_harness/run.sh quick                  # U1-U5 + seed 1 x 2 min (~40 s)
bash Tools/Build/showcase_cell_harness/run.sh all <snap.json>        # U1-U5 + seeds 1,2,3 x 5 min + seed 7 x 30 min (~3.5 min)
python3 Tools/Build/showcase_cell_harness/render.py <snap.json> <out.png>   # the minute-5 picture (matplotlib, headless)
```

### 25.1 What runs

**The layout.** `layout.py` reads every number from the generators and the assets they wrote; none is re-typed:
- `author_swarm_fauna.py`: the bands, plates, budgets and collider model;
- `author_substrate_fauna.py`;
- `author_builders.py`;
- `author_threat_flora.py`;
- `SwarmSortFaunaConfig.asset`, the BuilderColonyConfigSO assets, and the Swarm Cell Config's `PetalBurnRule`.

**The cores, one line each in `run.sh`.** They are compiled first against netstandard2.1 / C# 9, the way Unity compiles
them.

| System | Cores | Cadence |
|---|---|---|
| Swarm | `SwarmSortCore` via `SwarmTickJob`, `SwarmEvoFateCore`, one per region (inner/middle/outer) | 10 Hz |
| Substrate | `SubstrateCore` via `SubstrateTickJob` (pack, locust, lurker) | 10 Hz |
| Builders | `BuilderColonyCore` (fortress), `ThiefNestCore`, `WearerCore` (400-465 u) | 10 Hz |
| Threat grove | `SnapTrapCore` + `PhysarumCore` | 10 Hz, ×0.25 when far |
| Ecology LOD | `EcologyLodDirector` over every population above | Guard per frame, Tick at 1 Hz |

**Shared state.** The flora is shared food: every eater bites the same plant-heart prisms. The world is one prism
store (`CellWorld`) with one audit.

**The pilots** each lay the game's trail at 0.25 s / 6 volume:
- careless: a straight-line cruiser that never dodges;
- skilled: dodges anything whose intent is rising;
- raider: targets the thief hoard and cuts through the fortress walls.

**Burns** follow the Tuned rule: 1 petal per element per landed hostile contact, with a 1 s cooldown per vessel. A burn
is *telegraphed* when the striker's intent was above 0.5 for at least 0.25 s before contact (overnight burn-rules.md).

**The ecology LOD** is the game's: swarms collapse into `SwarmMacroBody`, substrate populations freeze, and builder
colonies roost. The grove's network runs at quarter time when no pilot is within its reach + 400 u.

### 25.2 Results (`run.sh all`, after the fixes in §25.3)

| Check | Result | Gate |
|---|---|---|
| C1 colliders | authored worst case **1,192 / 1,200**; observed max 1,048 / 1,076 / 1,121 / 1,115 (means 544-600) | law |
| C2 CPU, sum of every core's step at its rate | **0.84-0.97 ms per 60 Hz frame** mean (worst p99 3.5 ms) vs the 3 ms inline budget. Split: swarm 0.27-0.37, substrate 0.38-0.49, builders 0.04-0.08, grove 0.05-0.18, LOD 0.001 | law |
| C3 global mass ledger | closes to **3.8e-7** of the booked volume (worst residual 0.05 of 3.6e5) | law |
| C4 populations | no class exceeds its cap. **Extinctions:** see §25.4 | finding |
| C5 burns/min (petals/min ×4) | careless **1.76**, skilled **3.29**, raider **5.96**; 76% of 495 burns telegraphed (stakes_eval: 92-93%) | finding |
| C6 encounter diversity | distinct threat classes met per minute: careless 4.5, skilled 4.9, raider 5.2. All three pilots meet all 11 classes over 30 min. Minute-by-minute table in the run log | report |
| C7 LOD contract | **0** ticks seen while collapsed; **0** pilots inside a collapsed extent | law |

**Collapse share of the 30-min run (C7):**
- substrate lurker 22%;
- swarm inner 1%;
- everything else about 0%.

There were 145 collapse/expand pairs. With three pilots in a 1,200 u cell, LOD rarely engages; see §25.4.

**Wearers after the fix:** 605 / 599 / 252 / 1,206 worn steals per run. Before the fix: 0, 111, 428 and 948.

**Burns by class.** Most land from the charge swarm's danger plates (careless 32, skilled 129, raider 94). The raider
also takes space-swarm (73), locust (38), fortress (24) and wearer (22) burns.

**The picture** is `/mnt/project-files/overnight/cell-snapshot.png`: seed 1 at t = 300 s, drawn from the run's
snapshot. It has a top view, a side view and a 600 u close-up. They show:
- the swarm bodies by colour region, including danger plates;
- substrate agents;
- fortress walls and workers;
- the thief nest and hoard;
- wearer hearts and worn prisms;
- snap traps and physarum tubes;
- each pilot with its wake and path.

### 25.3 Cross-system bugs the cell found, fixed in the cores

Every fix has a unit in the harness (U1-U5) or the builders harness (W8), each with a negative control that fails on
the pre-fix code.

1. **Plan density: the game ran 192-member whales.** `SwarmPlanLibrary.Load` never upsampled a baked plan to
   `config.PlanDensity`. A swarm's `Cap` was therefore the raw baked N (192), not the authored 960, and seeds past it
   never hatched. Now `Load` upsamples. Tests: U2 (a 240-seed whale: all hatch; the baked plan drops 48) and
   `check_plan_density.py` (a textual gate on the Unity-only file, with `--self-test`).
2. **Substrate engagement belonged to the first population.** `SubstrateTickJob` engaged every population to one
   radius and cap. `SubstratePopulation.EngageRadius` / `MaxEngaged` now make it per-population, set by
   `SubstrateFauna.ClaimBlock`. Test: U1 (the second population engages 10 to 169 u; pre-fix it was clipped to 2 within
   44 u).
3. **A meal queued in the pass that kills its eater vanished.** It left a 9.1-volume ledger residual. The job now
   applies feeds before kills and publishes `Killed` (the body's stock including the meal). Test: U3. See
   SUBSTRATE_FAUNA.md §8.
4. **Subnormal float dust made the substrate fields 16× slower.** The 30-min run measured 5.8 ms per frame, with fields
   going from 2 to 32 ms per tick. A hovering pilot's wake blurs and decays into subnormal floats, whose arithmetic is
   about 100× slower. `SubstrateFields.Blur` now flushes values below `MinNormal` to 0, and the cell runs at
   ~1 ms per frame. Test: U5.
5. **A death recorded the wrong stomach.** When a builder slot was reused in the same step, the death was booked with
   the newborn's stomach, leaving a 231.8 ledger residual. `BuilderDeath.Stomach` now carries the stomach the member
   died with, in all three builder cores. Test: U4.
6. **Wearers chased prisms they could never reach.** Pilots trail along the membrane beyond the wearer's containment.
   A heart claimed such a prism and held it forever, so a whole colony could steal nothing. `WearerCore.Reachable` now
   rejects these prisms. Test: W8 (BUILDERS_AND_THIEVES.md §10.3).

### 25.4 Findings: reported, not fixed (they are design and tuning; `SHOWCASE_STRICT=1` fails them)

- **Extinctions.** Every population that dies out is killed by pilots or starvation. No core imposes a death.
  - Thieves die by minute 1 in every seed: pilots ram all of them (6-7 kills; the raider flies at the hoard).
  - Substrate packs die by minute 3-4.
  - Locusts die by minute 2. They cannot feed: 42-93 bites out of 7-8k asks. Their food field and the shared flora
    disagree, and the shared food field also draws populations out of their bands.
  - In seed 7 (30 min), lurkers die by minute 9, fortress workers by minute 17 (59 rammed or stung kills, 728 wall
    prisms rammed), and wearers by minute 15 (16 kills, 0 starved).
  - The game's spawner re-seed (an anchor despawns after 8 s, and the seeder may re-hatch) is not modelled here.
    Extinction in the harness is therefore an upper bound on what a player sees.
- **The inner swarm cycles hard over 30 min:** it peaks at 902/960, with 734 starved and 239 rammed. This is turnover,
  not a crash. No class exceeds its cap.
- **The skilled pilot burns more than the careless one** (3.29 vs 1.76 burns/min). Its dodge heuristic flies it into
  the charge swarm's danger plates (129 of its burns). That is partly a harness-pilot artefact, but the plates are hard
  to avoid. The telegraphed share is 76%, against the flight sim's 92-93%.
- **The LOD rarely engages with three pilots.** Swarms are collapsed ≤ 1% of the time.
  - Thieves and wearers sense membrane-wide: territory + scout range is 1,300 u, and a wearer reads from the cell
    centre. So they never roost while a pilot is in the cell.
  - The fortress roosts only when nobody is within 440 u.
  - The grove ran at quarter time for 75-1,730 s of each run.
- **Unstated volume in the game glue.** A late meal (one queued in the pass that kills its eater) is now booked with
  the body in the core, but `SubstrateFauna` still does not state it (SUBSTRATE_FAUNA.md §8).
- **The builder newborn's body volume** is 0.5 × BirthCost, while a founder's entry volume is 3.276. These may be
  intended to differ; not checked.
- **`PhysarumCore` and `SwarmGridCore` also blur and decay fields.** Subnormal dust is possible there too but was not
  observed.

### 25.5 What is NOT proved

- **Nothing here ran in Unity.** Rendering, physics colliders, Burst, main-thread glue, `CellEcologyLod` (the Unity host)
  and the game's spawners are stubbed or absent.
- **C2 is the cores' summed step cost on this machine, single-threaded.** It excludes prism render sync, physics and
  the glue.
- **The pilots are heuristics,** not players or the AI. The burn rates are comparative only.
- **One cell.** The other cells' creatures and multiplayer are not exercised.

**QA:** QA-SWARM-ROUND11-9.

### 26.6 Round 11-14: the balance pass (before / after)

The showcase cell after rounds 11-10 to 11-13 still lost classes over 30 minutes, the skilled pilot's comparison was
noise, and the band-occupancy report (C8) had no floor. This pass fixed what the cell measured; every fix is in the
shipped code or the shipped assets, and the harness reads the SHIPPED species/config assets (`ShippedSpecies`, so a
demo override such as the pack's `RingHoldSeconds` 6 is what runs).

**Fixes:**
1. **A sated swarm starved with a full stomach** (`SwarmFauna.Starving`). Starvation was the clock alone (unfed
   `StarvationSeconds`). A full body stops foraging and takes no bite, and its stomach only pays for eggs, so at its
   plan size it never drains: 90 s after it was sated it shed a member a second, each shed held laying
   (`KillLayHoldSeconds`), and the inner swarm starved 899 members to extinction holding a 96%-full stomach. Starving
   now also needs a hungry stomach (`StomachFill < ForageBelow`). Gate: C4 "a swarm starves only HUNGRY" (the fullest
   stomach any swarm shed with); the clock-only mutant fails it at 96%.
2. **A swarm rides its band with its whole body inside it** (`SwarmShellPath.Ride`, `SwarmFauna.RideRadius`). A
   sated swarm wanders at its current radius; one whose anchor sat at the band's edge kept half its body outside the
   band (C8 inner 70%, outer 63% once fix 1 stopped culling sated swarms). The wander and the shell path to a plant
   ride at the radius pulled inside the band by the body's radius (at most half the band).
3. **A parent breeds only when fed** (`SubstrateCore`, reproduction: `Hunger <= EatHunger`). The child inherits its
   parent's hunger; after a ram wiped the pack, a big hungry survivor split into young that starved together (11
   starved inside 35 s, the pack died out at minute 28).
4. **The leech's proxies** (`author_substrate_fauna.py`, `substrate_harness` ProxyCaps): the round-11-14 pen
   (`SubstrateKernel.PenWeight`) packs a puddle of 4 tighter, and 2 proxies covered 84% of a ram's passes. The 39
   substrate proxies are re-divided (lurker 4 → 3, stampede 6 → 5, leech 2 → 4); the collider worst case is unchanged
   at 1,194 / 1,200.
5. **Thief and wearer sight narrowed so they can roost** (`author_builders.py` overrides): the thief nest's
   `SpotRange` 700 → 400 (its `ScoutRange`) and the wearer's `WearSight` 700 → 400. From a nest on the 1,085-1,140
   shell or hearts in the 400-465 gap, 700 u put every pilot in a 1,200 u cell inside the sight sphere.
6. **The wearer colony's worn-prism budget is checked at the steal** (`WearerCore`), not only when a heart claims a
   goal: several hearts claimed under the cap at once and each landed (builders harness W1: 301 of 300).
7. **Harness fairness, not tuning:** the skilled pilot flies the careless pilot's itinerary mirrored through the cell
   centre (same radii in the same order, only the dodge differs); a wearer's burn is rated on the heart that lunged
   (`ArmedFor`), not the nearest heart of a 100-prism creature. C8 now has floors: 75% of member-seconds in the pen per
   banded population, 95% of seconds a plant in every planting pen.

**Results (`run.sh all`: seeds 1-3 × 5 min + seed 7 × 30 min):**

| Check | Before (head 081344e9a) | After |
|---|---|---|
| Extinctions, 30-min run | swarm/inner (min 27), wearers (min 14); 3 seeder re-hatches | lurker only (min 23.8, rammed by pilots; back in 19 s), 1 re-hatch |
| Inner swarm starved, 30 min | 899 | none while sated (fullest stomach at any swarm's shed: 37%) |
| Min population over 30 min | swarm inner 0, wearers 0, pack 4, locust 27, lurker 7, leviathan 34, fortress 23, thieves 10 | swarm inner 582 / middle 324 / outer 279, pack 6, locust 34, lurker 0 (re-hatched), stampede 47, mobber 50, leech 64, leviathan 32, fortress 17, thieves 8, wearers 2 |
| C8 worst occupancy (asserted ≥ 75%) | (no floor) swarm/middle 80.1%, swarm/inner 82.5% | leviathan 79.0%, mobber 82.4%, fortress 85.9%, swarm/middle 86.9%, swarm/outer 90.5%, swarm/inner 99.8%; plant pens 100% |
| C8 thieves / wearers (reported) | 34% / 7% | 58% / 8% |
| C5 burns/min careless / skilled / raider | 2.42 / 0.51 / 2.04 | **1.71 / 0.24** / 1.29 |
| C5 telegraphed share | 90% of 224 | **97%** of 146 |
| C7 collapsed (roosting) share, thieves / wearers, per run | 1-4% / 0-16% (30-min: 1% / 5%, wearers extinct) | 11-31% / 0-13% |
| C1 colliders, worst case / observed max | 1,194 / 704 | 1,194 / 666 |
| C2 mean step cost per 60 Hz frame | 1.77 ms | 1.61 ms |

**Not fixed, measured:**
- **The lurker can still be rammed out** (16 at most, a slow breeder: 15 of its 18 deaths in a 25-min trace were pilot
  rams). In the final 30-min run it died out at minute 23.8 and the seeder had it back in 19 s; the run before it
  (identical but for fix 6) it held at 4. A kill by a pilot is not an imposed death, so this is left to the seeder.
- **Thieves and wearers range outside their nominal shells by design** (a raid, a hunt): 58% and 8% of their
  member-seconds lie in the 1,085-1,140 / 400-465 bands. Reported, not asserted.
- **Fortress workers** fall to 14 / 48 in the 30-min run (rammed by the raider cutting its walls), recovering by births;
  not extinct.
- **Locust starvation turnover** remains high (hundreds starved per 30 min, populations 28-88 of 360): the outer
  shell's food supports far fewer than the cap; the pack (its predator) holds at 7.
- **Swarm turnover** after the 5× plan density: the remaining swarm deaths are rams and hungry-swarm sheds; none
  starved while sated.

**What is NOT proved:** nothing ran in Unity; the pilots are heuristics; the burn rates are comparative (146-249
burns per `run.sh all`, so the per-class split is noisy); one 30-min seed is a single sample. The fix-1 and
fix-2 changes to `SwarmFauna` are type-checked (swarm_glue_typecheck) and reference-compiled, and mirrored in the
harness; the Unity component itself was not run. **QA:** QA-SWARM-ROUND11-14.

## 27. The cell's emotional range

**The question.** Does the Swarm cell span cute to terrifying? **Yes.** Every creature the cell ships was scored with
the research's emotion probe (`research/Tools/Ecology/emotion/`, DISCOVERIES.md "Emotion probe"). The probe reads only
motion and size. The game's reads cover all seven classes: cute, playful, neutral, eerie, majestic, menacing and
terrifying. The scorer asserts this.

The chart is `/mnt/project-files/overnight/emotion-range.png`. Rows are creature·phase and columns are the seven
classes. Blue shading is the game's probability. An orange box marks the research model's own top read for the same
creature and phase.

### 27.1 Protocol

- **Exports come from the shipped pure cores, not from re-implementations.** Each harness gained an `emotion` command
  that reads a pilot track and writes a float32 frame stream (`EmotionWriter`):
  - `swarm_core_harness/EmotionExport.cs`: `SortHarness.Game`, the off-thread `SwarmTickJob` with the round 10/11d
    strike states, and the pilot sensed as a `SwarmPredator`, as `SenseVessels` builds it. Density 5, one body.
  - `substrate_harness/EmotionSubstrate.cs`: `SubstrateResearch.GamePack` / `GameLocust` / `GameLurker`.
  - `builders_harness/EmotionBuilders.cs`: `BuilderColonyCore` (120 s of building first) and `ThiefNestCore`.
  - `threat_flora_harness/EmotionFlora.cs`: `SnapTrapSpecies` / `PhysarumSpecies` in the harness grove.
- **One pilot for both sides.** The pilot is a bestiary-style encounter. It starts 350 u from the creature's centre,
  heading at it, with a goal 400 u beyond; after that it wanders between goals at 0.2-0.9 R. There are two viewers:
  hover (25 u/s) and cruise (90 u/s). Each runs seeds 7, 23 and 41 for 60 s. The same track is replayed into the
  game core and into the research's Python model of the same species, so differences come from the creature and not
  the flight.
- **The probe.** The research's ensemble scores 8 s windows every 2 s. Each window takes a phase label: the most
  urgent label present in at least 25% of its frames.
- **What is published.** Sizes and headings follow each research module's convention: substrate and builders publish
  no heading, and flora publishes static hearts.
- **Command:**
  `TMPDIR=<private> python3 Tools/Build/emotion_range/emotion_range.py --png <out.png> --assert`
  - It takes about 25 min and streams one export at a time, deleting each after scoring.
  - `--rescore` re-charts and re-asserts the saved `emotion_range_results.json`.
  - `--only <group>` runs a single group.
- **After merging bda147a8f** (the substrate/builder LOD), the substrate, builders and flora groups were re-run.
  Their reads are identical to the committed results.

### 27.2 Reads, hover viewer

The game is the shipped core. "Research" is the research's model under the same tracks; "bestiary" is the bestiary
species where the research has one. Numbers are the ensemble's top probability.

| Creature | Game, run | Game, per phase | Research / bestiary, same protocol | Research's published intent |
|---|---|---|---|---|
| Swarm pufferfish (Charge) | majestic .40 | plates majestic .48 | (no research body) | majestic |
| Swarm whale lurker (Mass) | terrifying .34 | plates majestic .43; strike **terrifying .53** | SwarmBody whale majestic .40 | majestic, dread up close |
| Swarm jellyfish locust (Space) | majestic .38 | strike majestic .46 | (no research body) | majestic |
| Swarm dragonfly hunter (Time) | menacing .34 | plates majestic .37; strike **terrifying .50** | menacing .46 | menacing |
| Substrate pack | terrifying .42 | strike T .42; winded T .30; ring T (1 window) | substrate playful .84; bestiary menacing .29 | bestiary pack terrifying 4/4 |
| Substrate pack, demo ring hold (round 11-12) | terrifying .37 | ring T .34, with menacing/eerie windows; winded T .30 (cruise: ring **eerie** .33) | (no research model of the hold) | menace, then terror |
| Substrate locust, sparse and fed | **cute .72** | solitary cute .70 | cute .73; bestiary cute .58 | cute .86 |
| Substrate locust, dense and hungry | **terrifying .85** | storm T .80; solitary neutral .62 | terrifying .75 | terrifying .95 |
| Substrate lurker | terrifying .41 | snap T .37; creep cute | substrate playful .23; bestiary neutral .35 | eerie, terror at the snap |
| Builder fortress | terrifying .24 | build neutral .35; strike **terrifying .51** | build neutral .37; strike T .63 | neutral, then the sting |
| Thief nest | playful .64 | laden playful .60 | bestiary cute .49 | playful 4/4 |
| Snap-trap grove | majestic .40 | rest majestic .59; snap majestic .34 | terrifying .41 (rest majestic .58) | threat at the snap |
| Physarum grove | neutral .35 | pulse neutral .42 | neutral .38 | neutral |

**Cruise viewer.** At 90 u/s everything reads one notch calmer, as the research found:
- The swarm bodies read majestic.
- The pack reads terrifying .37, with **eerie** stalk and ring windows.
- The lurker reads neutral.
- The thief reads neutral, with cute foraging.
- The dense locust is still terrifying .74.

**Timelines** (hover; one letter per window: J majestic, T terrifying, M menacing):
- The swarm bodies read T while the pilot passes through them, then J: awe, with dread up close, like the bestiary
  leviathan.
- The pufferfish reads `JJTTTTTTJJJ…`.

### 27.3 Drift review

Each reading that differs from the research was traced to its cause. **None was a port error, so no parameter was
changed.**

- **Pack: no menacing window on a direct approach.** The research's design arc is stalk, then a held ring (menacing),
  then strike (terrifying).
  - The game pack's arc was measured: stalk about 2.5 s; ring held about 3 s at hover (1-2 s at cruise) before the
    first strike; a re-strike after about 0.8 s of ring.
  - A pilot that flies straight in never sees the ring held for a whole 8 s window. So the read is terrifying
    throughout, with eerie ring windows at cruise.
  - It is not a port error. The port's ≥ 8 s hold is asserted against the round's own scenario: a 120 u/s wanderer
    starting 600 u away.
  - **A menace beat on a direct approach cannot be reached inside the research's measured ranges, so the pack is
    unchanged.** Garrett's image is "surrounded, then everything dives in at once", so this was searched directly.
    - **The ranges.** The research's own pack search (`substrate/pack_search.py`, results in
      `substrate/results/emotion_pack.json`) sampled:
      - `q_up` 0.5-1.2;
      - ring radius 60-300 u;
      - stalk speed 30-140 u/s;
      - `w_ring` 0.3-2.0;
      - turn 0.8-3.5.
    - **The search.** Each candidate was replayed against the same straight-in hover and cruise tracks (3 seeds each).
      The grid crossed `q_up` {0.65, 0.75, 0.85, 0.95}, ring radius {110, 220, 300} and stalk speed {50, 85, 120},
      plus `w_ring` 0.5 and turn 1.2 at `q_up` 0.9.
    - **The metric.** A run counts when a ring or stalk window reads menacing or eerie before the first strike window.
    - **The result.** No candidate reached more than 1 of 6 runs. The first strike always came 1.6-7.6 s after the
      pilot entered, apart from three isolated runs (10-17 s).
    - **Why.** Closure is the bestiary formula `(1 - res) · clip((n-1)/3) · 1.6`, clipped to 1. Against a pilot that
      comes to the pack, six hunters reach closure 1.0 within 3-7 s whatever their speed or ring radius. Any `q_up`
      below 1 then fires within about 1 s (`q_rate` 0.8). `q_up` 0.97-0.99 behaves the same as 0.95, because closure
      is pinned at 1. `q_up` ≥ 1.0 never fires.
    - **What breaks.** At `q_up` 0.95 the round-11b-2 wanderer gate fails: only 3 of 5 seeds ever strike.
    - **A long hold would not read as menace either.** With `q_up` 1.0 the ring is held for the whole 60 s, and the
      held ring reads **playful** at hover, not menacing. The research's menacing ring (0.37-0.42) was 4-5 members of
      14-18 u. The game's pack is 6 members of 12 u, and its count and size are in the cell's volume ladder (round
      11b §7.4).
  - **What would deliver the beat** is a design change outside the research's model:
    - a ring-hold timer (hold ≥ 6 s after closure saturates, then strike together); or
    - fewer, larger hunters (4-5 at 14-18 u), which re-tunes the volume ladder.
  - **Round 11-12 shipped the first, as an opt-in** (`RingHoldSeconds`: 0 = research; the demo cell's pack 6 s;
    `Docs/SUBSTRATE_FAUNA.md` §7.7).
    - The straight-in read now has a menacing or eerie ring window before the strike in 6/6 runs (`pack_hold`,
      asserted). The ring reads eerie at cruise and mostly terrifying at hover.
    - The wanderer, telegraph (0.5 s), together, tightening and counterplay checks pass. Breaking out of the ring
      resets the hold in 5/5 dashes.
- **Substrate pack in the research model reads playful .84.** This is the research's known finding: its substrate
  pack is a jittery small-agent cloud. The game follows the bestiary's terrifying intent instead.
- **Lurker.** The research model reads playful at the snap and the bestiary model reads neutral. The game reads
  terrifying at the snap, with eerie windows between snaps. That is closest to the bestiary design note ("neutral,
  eerie, terror at the snap"), so it is not a drift.
- **Snap-trap grove.** The research run reads terrifying because its pilot passed 25 u from a heart; the game layout
  put the nearest heart 80 u away (different RNG). The probe cannot see the snap itself, because flora publishes
  static hearts with no velocity. This is a limit of the probe, not a drift.
- **Swarm Space locust (jellyfish).** It reads majestic. Only the locust's strike rhythm was ported, never the
  research's locust cloud, so it moves as a body. It is plated about 25% of the time, so every window is labelled
  strike. Plate colour is what tells the player, and the probe cannot see colour.

### 27.4 Asserted (`--assert`; all pass)

1. The sparse fed locust reads cute to both viewers.
2. The dense hungry locust reads terrifying, and its storm reads terrifying.
3. The pack reads as a threat at hover, and its strike reads terrifying.
4. The lurker's snap reads terrifying.
5. The thief nest reads playful or cute.
6. Every swarm body reads majestic, menacing or terrifying, never cute (four checks, one per body).
7. For the whale and the dragonfly, the game's threat mass (menacing + terrifying) is within 0.25 of the research
   model's: .66 vs .50, and .68 vs .69.
8. The game's reads span cute to terrifying, with at least six of the seven classes; all seven appear.

### 27.5 Also this round: a puffed shield member stays shielded

**The bug.** `SwarmPrismSync` registered a member as shielded only when `Tier == 2`. A puffed pufferfish shield member
shows the danger tier (1), so the index read it as unshielded. That made shielded mass edible and steerable, and
invisible to weapons as a shield.

**The fix.**
- The shield is now its own bit on `SwarmInstance` (bit 9, `Shielded`). The tier stays the look, and danger wins.
- The ledger, `IsPreyFor` and the proxy's `SetTier` read the bit.
- `SwarmTadpoleFauna.SetTier` keeps `IsShielded` alongside `MakeDangerous`.

**Test R11c-2** in the tick-job harness: a vessel hounds a Space-plan shield member.
- At density 5 there are 379 puffed shield member-ticks, with 0 mis-filed and 0 count-once violations.
- The negative control shows the old rule would mis-file every one.

### 27.6 Not proved

- Nothing here ran in Unity.
- The probe sees motion and size only. Plate colour, the danger glow and sound are invisible to it, and these carry
  much of the swarm's threat in play.
- The class labels are the research's archetypes, not human ratings.
- Flora is read as static hearts.
- The R11e entity-ledger test fails at density 1 at every base back to 9e34f0b9b. It is a known pre-existing issue:
  the documented gate is density 5, where it passes.

**QA.** QA-SWARM-ROUND11-12.
## 28. Round 11i: the generated assets, audited against the compiled code

Tonight's `author_*.py` scripts wrote prefabs, ScriptableObjects, spawn profiles and a Menu_Main override as YAML
that Unity never opened. `python3 Tools/Build/check_generated_assets.py` (`--self-test`: 15 negative controls)
audits every asset added or changed since `origin/bleeding-edge`. The field, enum and script facts come from
Roslyn binding Assembly-CSharp exactly as `unity_refcompile` builds it, so run that tool first. The audit covers:

- the YAML structure (`%YAML 1.1`, `%TAG !u!`, `--- !u!<class> &<fileID>`);
- `.meta` presence, and guid uniqueness across `Assets/`;
- every guid and every cross-file or in-file fileID;
- `m_Script` resolves to a file whose same-named class derives MonoBehaviour or ScriptableObject;
- every serialized key and nested `[Serializable]` key names a real field, since Unity drops a typo silently;
- enum values, and reference types (a type mismatch loads as null);
- prefab-override property paths, and references to deleted files;
- the Swarm wiring: the Cell Selector lists the cell, the cell points at its profile, and the profile lists
  every new fauna and flora config.

A modified file is judged only on the documents the change touched, and only for findings its base did not
already have.

It found one real defect. `SwarmTadpole.prefab` (and `SubstrateAgent.prefab`, which is built from it) inherited
TadPoleFauna's three overrides of `HealthPrism.TargetScale`, a field the prism-animation rework retired. Unity
keeps unresolvable modifications forever, so they did nothing. `author_swarm_fauna.tadpole_prefab()` now drops
them, and both prefabs were regenerated. Everything else checks out: 48 added and 2 modified assets, 0 duplicate
guids, 0 dangling references, every script, field and enum value resolves, and the Swarm cell is reachable with
all 9 fauna and 5 flora configs listed. Two things are counted but not judged: the flora prefabs' `domain: 0` (the
spawner assigns it at runtime, the same as every shipped flora prefab), and override targets inside nested
prefabs.

