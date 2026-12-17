---
name: fauna
description: Use for ANY work on a CREATURE — adding a fauna species, reviving or repairing one, changing how a creature moves/looks/eats/dies, wiring a FaunaConfigurationSO or LightFaunaDataSO, seating a heart, placing body prisms, or answering "why does this creature look stiff / do nothing / not die". Loads the fauna anatomy contract, the five things a creature needs to be ALIVE, the four motion tiers, the heart-seat rule and its gate, and the traps that cost real time. Trigger when editing Assets/_Scripts/Controller/Environment/FloraAndFauna/** (Fauna, LightFauna, Boid, WormFauna, Spindle, HealthPrism, LifeFormCrystal), any Assets/_Prefabs/FloraAndFauna/*.prefab or Assets/_Models/Fauna/**, any `* Fauna *` config asset, or Docs/ECOSYSTEM.md §§23-26, 40, 44-47.
---

# Fauna: the per-creature contract

`/ecology` owns the **system** — populations, diets, phase ladders, the locked invariants,
the collider budget. **This skill owns the CREATURE**: what one animal has to be made of,
what makes it move, where its heart goes, and the specific ways a species has shipped
looking finished while being dead.

**Measuring a shipped creature? `python3 Tools/Build/fauna_kit/dossier.py <creature> --sheet <png>`** reads its body
and numbers from the assets (2026-11-15), and `Docs/Studios/FaunaLab.html` lets a person ride it as a Jewel Wasp does.

**Designing a NEW creature, or reshaping a body? Load `/fauna-creation` first.** A creature here is a celestial,
Etherion-based lifeform, not an Earth animal: a wireframe of braid spindles grown from its Etherion, health prisms round
it, a long skinny danger-prism stinger, no sense of up (Garrett, 2026-11-01). That skill holds the laws and the
spec-first build (`Tools/Build/fauna_kit/celestial.py` says no before anything is built); this one holds the contract a
built creature must meet to be alive. (The roster below predates the Bee, `Assets/_Prefabs/FloraAndFauna/Bees/`.)

**Run `/ecology` first for anything that changes the SYSTEM** (spawn counts, caps, diet
rules, reproduction, phase thresholds). The invariants it loads are LOCKED and this skill
does not restate them; it assumes them.

**New BODIES for swarms, or new NCA creatures, are grown by search**: `/bioform-forge` (MAP-Elites over a body
genome, baked to the plan schema `SwarmPlanLibrary` loads, and to NCA training targets the team's idle machines
train, `/compute`).

---

## 1. The roster, measured

Six fauna prefabs are in use. They are **not built the same way**, and "where do I put a
fin / a heart / a prism" has a different answer per species.

| species | prefab | class | body construction | motion | configs |
|---|---|---|---|---|---|
| Shark | `_Models/Fauna/MassSharkFauna.prefab` | `LightFauna` | HealthPrism children + 3 Spindles + an FBX ARMATURE | Animator + Animation Rigging, plus `SharkJawDriver` | 10 |
| Brittlestar | `_Models/Fauna/MassBrittlestarFauna.prefab` | `LightFauna` | HealthPrism children + 11 Spindles + an ARMATURE | Animator + `DampedTransform` chains (the dangling arms) | 12 |
| Tadpole | `_Prefabs/FloraAndFauna/TadPoleFauna.prefab` | `Boid` | one HealthPrism + nested crystal | flocking | 12 |
| QuadFish | `_Prefabs/FloraAndFauna/QuadFish.prefab` | `LightFauna` | a **Spindle** wrapping one mediumfish submesh + 4 HealthPrism fins | GPU sway + `QuadFishSwimDriver` (fin stroke + body bank) | 12 |
| Clawfish | `_Prefabs/FloraAndFauna/Clawfish.prefab` | `LightFauna` | a **Spindle** over a nested FBX model instance (`ClawfishTest.fbx`) + 4 HealthPrism fluke ribs | GPU sway | 4 |
| Worm colony | `_Prefabs/FloraAndFauna/WormColony.prefab` | `WormFauna` | **its MEMBERS** — head/body/tail are each their own fauna | follow-the-leader slither | 9 |

**The SHAPESHIFTERS are a seventh kind, and they are every other kind in turn** (`/shapeshifter`,
`Assets/_Prefabs/FloraAndFauna/Shapeshifter*.prefab`): a `LightFauna` whose body is built at run time from a library
of every ladder body's mesh genome. A new or reshaped creature reaches them through `/shapeshifter-sync`; run it after
any body change here.

The authoritative set is *"every distinct `FaunaPrefab` guid across `_SO_Assets/**/*.asset`"*
— derive it, don't trust this table after a species lands.

---

## 2. The five things a creature needs to be ALIVE

The Clawfish shipped for ~2 years with a prefab, four element configs, a Codex page, a
baked portrait and a station on the Spawn Matrix bench, and **did nothing at all**
(`Docs/ECOSYSTEM.md §45`). Every item below was individually invisible. Check all five,
by measurement, before you conclude a creature is fine.

1. **A behaviour class that actually has behaviour.** `Fauna` is `abstract` and its base
   has **no movement** — an empty subclass compiles, serializes, shows up enabled in the
   inspector and sits there. Today the live classes are `LightFauna`, `Boid` and
   `WormFauna`. *A component named after a fish is not a component that swims.*
2. **A `cellData` that resolves.** Every living flora/fauna prefab points at
   `_SO_Assets/Cell Data/Runtime Cell Data.asset` (`8d4e8398…`). A dangling guid
   deserializes to `None` and renders as an empty slot, i.e. exactly like a slot nobody
   filled in. Check `grep -rl "guid: <g>" Assets --include=*.meta` returns **one** owner.
3. **Field parity with its own class.** Run the parity check (§8). Orphan keys are residue
   Unity never prunes and they read as real wiring; missing keys silently take the C#
   initializer, which may or may not be what the species wants.
4. **A heart, seated clear of the body.** §5.
5. **Body prisms.** `Fauna._bodyPrisms` is `GetComponentsInChildren<HealthPrism>(true)`.
   With **zero**, `OnBodyPrismExploded` can never fire, so the creature **cannot be killed
   by shooting it**, carries no conserved mass in its body, and leaves no §26 skeleton.
   (The Clawfish was in that state for two years; `Docs/ECOSYSTEM.md §46.2` is the fix, and
   the recipe is measured poses on the creature's own extremities, not eyeballed ones —
   §26's starvation wither runs outside-in along the spindle tree (deepest limb first, ties
   farthest-from-the-heart), so the extremities are where body prisms belong.)

---

## 3. Motion: there are FOUR tiers and they are not interchangeable

Reach for the cheapest one that can express the movement.

| tier | what it is | cost | when |
|---|---|---|---|
| **flocking** | `LightFauna` / `Boid` steering — the whole creature translates and turns | free (already running) | shoaling, murmuration. It is **not** limb motion. |
| **GPU sway** | `SpindleSway.hlsl` spliced into the spindle graph, off `_PrismClock` + the `_Phase` Spindle stamps | **zero** per-frame CPU, stays SRP-batchable | a limb that BENDS — branches, a fish body, a worm segment. §4. |
| **CPU driver** | a `[DefaultExecutionOrder(-1)]` MonoBehaviour writing `localRotation` on parts (`SharkJawDriver`, `QuadFishSwimDriver`) | one component per creature | a part a vertex shader cannot touch, above all a **`HealthPrism`** — conserved mass with its own collider. |
| **armature rig** | FBX armature + Animation Rigging (`DampedTransform` chains = dangling arms, `MultiParentConstraint` binds prism clusters to bones) | an Animator per creature | only where the ART already has a rig. Shark and Brittlestar do; nothing else does. |

**A CPU driver must write `localRotation` and never `localPosition`** on a `HealthPrism`.
A rotation costs zero collider work and zero index work; a position write makes
`PrismSpatialIndex` re-file the prism every frame.

**Before assuming a creature has an animation, check whether it has ever RUN.** Both fish
carried a legacy `Animation` component with `m_PlayAutomatically: 1` pointing at a clip
with `m_Legacy: 0` — the component refuses a non-legacy clip, so it had never played on
any build, and it looks *identical* to one that works (`Docs/ECOSYSTEM.md §44.9`).

---

## 4. Sway: what it takes, and what silently denies it

`Docs/ECOSYSTEM.md §44`; `CLAUDE.md ▸ "A SPINDLE IS A LIMB, NOT A ROD"`.

To sway, a piece of geometry needs **all three**:

1. a **`Spindle`** component whose `RenderedObject` is that renderer — this is what stamps
   a bucketed `_Phase`, so neighbouring creatures desync;
2. a **material whose graph carries the `SpindleSway` custom function** into
   `VertexDescription.Position`;
3. that material authoring a non-zero **`_SwayAmplitude`**. It defaults to **0**, which is
   what makes the graph splice a provable no-op for everything that has not opted in.

Consequences to hold on to:

- **`Amplitude` is a dimensionless SLOPE**, because the bend is a first-order SHEAR
  (`offset.x = Amplitude * PositionOS.z * sin(...)`). One number therefore means the same
  bend on meshes that disagree about scale by three orders of magnitude, and the bend is
  exactly zero at the root — a spindle can never tear off its parent.
- **Amplitude transfers across meshes; FREQUENCY does not.** A fern (0.08 / 1.4 rad/s) and
  a fish (0.13 / 5.2) get **different materials**, not a compromise that makes the plant
  buzz. A shared material is a claim that everything wearing it moves alike.
- **No `Spindle` ⇒ one `_Phase` for the whole species**, i.e. every live individual
  undulates in lockstep. That is the failure mode to check for before adding sway to a
  species whose body is a raw model instance.
- **A body that is a nested FBX instance can still have a Spindle.** Its renderer's fileID
  lives inside the model (Unity's `fileIdsGeneration: 2` hashes), so `RenderedObject` cannot
  be authored from outside — and does not need to be: `Spindle.CacheRenderers` resolves an
  unauthored one from its own children, **skipping anything under a `Prism` or a `Crystal`**.
  Put the `Spindle` on a plain GameObject and parent the model under it. All 25 shipped
  Spindles author a `RenderedObject`, so the fallback is dead code for everything older.
- `Tools/Shaders/verify_spindle_sway.py` proves the shipped HLSL (compiles it with clang,
  8 properties, negative-controlled). `Tools/Shaders/wire_spindle_sway.py` does the splice.

**EVERY SPINDLE IS `SpindleGraph`** — fauna and flora alike. A creature-only fork
(`FaunaSpindleGraph`: fresnel rim, brightness breath, pattern flow) was built and **walked
back on a look call**; do not rebuild it without being asked (`Docs/ECOSYSTEM.md §46.1`).
What it leaves behind is the material rule: **a shared material is a claim that everything
wearing it moves alike**, and amplitude transfers across meshes while FREQUENCY does not —
so a new creature takes the shared `SpindleMaterial` (0.08 / 1.4) unless its frequency
genuinely differs, in which case it gets its own material on the same graph, the way
`QuadFishSpindleMaterial` does (0.13 / 5.2). Never paint a fleet-wide colour onto the base
material: `Spindle` mints eight phase-variant clones at runtime, copying the colour at mint
time, so the paint is only correct if `ThemeManager.Awake` happens to beat the first spindle.

**To recolour a LIVE creature's spindles, go through `Spindle.SetHueLean`, never the renderer**
(`cece/sharp-faraday-gq7m65`, 2026-10-21, the tamer's mark). A limb's renderer holds a PHASE
VARIANT, and once `SpindleLodSystem` has registered it, the LOD owns that renderer's material
(near, depth or tier). A `sharedMaterial` swap or an MPB is either undone by the LOD's next tier
change or knocks the limb out of the SRP batch. `SetHueLean` mints a shared leaned clone of the
captured BASE material (cached per base, target and lean), takes the phase variant of that at
the limb's CACHED bucket (`_phaseBucket`; re-hashing the current position would desync its
prisms' stamped sway), and re-registers with the LOD, which copies the new near material into
its tiers. A creature-wide wrapper is `Fauna.ApplyLeashMark`; any holder of a leash marks its
creatures through `IFaunaLeash.TryGetLeashMark`, replicated by `FaunaNetworkSync._netLeashMark`.
The hue lean keeps saturation and HDR value: build the target from the domain's HDR colour, not
a `Color32`, because clamping a bright colour to 8 bits can turn its hue.

**A CREATURE'S BODY PRISMS SWAY WITH IT, and that is where a new species gets it wrong.**
`PrismSway` stamps a health prism with its limb's own shear field
(`Docs/ECOSYSTEM.md §47`), but it only reaches a prism whose **PARENT carries the Spindle** —
`HealthPrism.Initialize` resolves its limb with `transform.parent.GetComponent<Spindle>()`, not
`GetComponentInParent`. So a body prism authored as a SIBLING of the spindle, or one layer too
deep, silently stands still while the body bends: put the prisms directly under the Spindle
GameObject, which is the convention the Clawfish and all three flora growth paths already
follow. Two species deliberately do NOT get it — the **Shark** and the **Brittlestar**, whose
prisms are bound to armature bones by Animation Rigging, because their motion comes from the
rig and a sway on top of a `DampedTransform` chain would fight it. Nothing needs authoring: the
amplitude, frequency and phase all come from the LIMB, so a species tunes its prisms by tuning
its spindle material.

---

## 5. The heart: WHERE it goes, and HOW BIG it is

Two separate rules, two separate authorities. Do not conflate them.

**WHERE — `Docs/ECOSYSTEM.md §23.9` + `§46.2`:** *a heart is seated at the FRONT of its
member's own prisms with the body trailing (the tadpole arrangement — that prefab puts its
crystal at the origin and its body at z −5.81), never buried inside them* — **and never
ahead of the body's own front, either.** §23.9 never had to say the second half because no
species had a hollow body; the Clawfish shipped both failures in turn, five units deep
inside its head and then 1.6 units in front of its open mouth. For a creature with a cavity
the rule is derivable: the cavity narrows going back, so **the shallowest seat that puts the
whole heart behind the body's front plane is also the most enclosed one**.

- **Do not expect it to fully enclose.** On this fleet a heart is about as wide as its
  creature (the QuadFish's is 1.98 world scale inside a 17.5-unit fish), so "encloses with
  clearance" is a standard nothing shipped would pass. Measure how far it shows through and
  report it; gate on the front plane and the depth.

- **Forward is +z.** `LightFauna` steers with `LookRotation`, so the creature travels along
  +z and the leading end is the max-z end of the body, whichever way the artist modelled it.
- **A heart has TWO sizes and a seat must clear BOTH**: the prefab's authored `localScale`
  (what the prefab view shows) and the runtime size, which `LifeFormCrystal.ApplyHeartSize`
  forces from the config's `HeartWorldScale`. They are usually close and never equal, so a
  seat proven against one is proven in exactly one of the two places anyone looks.
- The crystal's visible half-extent is `meshHalfExtent × the crystal prefab's child scale ×
  the seat scale` — the crystal ROOT carries no mesh, only its model child does, and the
  root's `SphereCollider` is **smaller** than what is drawn. Size against what is DRAWN.
- **Gate: `python3 Tools/Build/verify_fauna_heart_seat.py`.** It measures from the shipped
  FBXs and prefab YAML, carries a negative control, and names what it does not cover.

**A seat change can move the SIZE, and that is a bug when it happens.** The heart-size
tool measures a creature's body by walking its transform tree; anything the walk cannot
see makes some *other* part of the creature the binding term. On the Clawfish that was its
own crystal, so `heart = K · body^0.5` made the heart's size a function of the heart's seat
(`Docs/ECOSYSTEM.md §45.3a`). **After any placement change, re-run the authoring gate — and
if it moves a number it should not, look for a loop rather than assuming you caused it.**

**HOW BIG — `Docs/ECOSYSTEM.md §64`:** every heart is ONE size,
`ElementalCrystalSetSO.CrystalWorldScale` (3.55), like every elemental crystal, and is worth
exactly one petal (Garrett, 2026-10-26). `FaunaVariantTuning.HeartWorldScale` is still
serialized and still written by `author_lifeform_heart_sizes.py`, and nothing reads it — the
§40.2 band it describes is retired. **The BODY is scaled to the heart instead** (§64.4): each
creature's body is k = 3.55 / its retired heart, through its prefab root (LightFauna), its variant
`BaseBodyScale` (Boid), `KaijuScale` (worm), `UnitScale` + `ElementBodyScale` (swarm),
`SubstrateSpeciesSO.bodyScale`, `BuilderColonyConfigSO.BodyScale` or `VoxelSize` (NCA). **A new species is
sized the same way**: decide the heart:body proportion you want and set the body, never the heart; scale every
length measured from the body with it (separation, reach, bite, contact radii, heart gap) and leave speeds
and senses in world units. A seat still has to hold the heart: `verify_fauna_heart_seat.py` measures it in
local units (3.55 / root scale).

**Every lifeform drops exactly one elemental crystal** — enforced by `LifeFormCrystal`, and
it must not be possible to author one that does not. A connected COLONY is a population, so
**every member carries its own heart**; only the colony ROOT is heartless.

**Reshape the body, never what hangs below it (Garrett, 2026-10-28: "always be careful about stretching
hierarchically").** Anything that changes a creature's SHAPE - a non-uniform scale on the root or a bone, a mesh
eroded or stretched, a whole-hierarchy `GetComponentsInChildren` sweep - also reaches every child under it, and the
heart is a child: the Space heart is a skinned mesh (`spacecrystalanim`), so the first Space-spindle pass swept it up
with the wings and squashed the one round crystal (and a dead shark dropped the squashed copy). So: scale a root only
UNIFORMLY (the heart divides its world size out of its parent, `LifeFormCrystal.SetWorldScale`, but a parent's shear
cannot be divided out of a turning child); do shape changes on the body's own meshes and filter every sweep to the
body's parts (`Fauna.IsSpindlePart`: nothing under a `Crystal`); and before handing back, measure the HEART after the
change in the game's own code path (its extent must be equal on all three axes),
not in a render that swaps a fresh crystal in afterwards (the offline renders did, which is how the squash got past them).
A stated prism size also needs admitting: `Prism.Initialize` clamps targets into the scale animator's [0.5, 10] window,
so body prisms take `Fauna.SeatAuthoredSize` after Initialize.

**A creature wears its element's ARMOUR on its body (Docs/ECOSYSTEM.md §65).** Mass is shielded (every plain body
prism, re-armoured one a second), Charge is dangerous (every body prism), via `Fauna.ArmourBody` - call it from a new
species' `Initialize` once its body prisms are initialised and its heart is in place, as `LightFauna`, `Boid` and
`WormSegmentFauna` do. A population drawn as DATA (a swarm, a builder colony, a substrate) has no body prisms of its
own: its frame carries the law through `SwarmInstance.ElementLaw` (the swarm's `SwarmTickJob.MemberTier`, a scripted
plan excepted), its proxies take the published tier and shield, and its hearts are drawn by `CrystalHeartDraw` with the
elemental crystal's own models and materials - never by a member shader's look of its own, which is how the Swarm cell's
hearts went stale (§65.7). An NCA creature applies the law to its look, its index entries, its hit prism and a vessel's
pass. Two consequences to carry:
- **"Danger" no longer means "teeth".** On a Charge creature every prism is dangerous, so anything that finds the
  MOUTH, the jaws or a tooth reads `Fauna.IsAuthoredDanger`, never `IsDangerous` - a mouth at the centroid of the
  whole body is no mouth. The authored set is captured before anything arms the body, and only what the element
  armed is undone on a pooled body's next life (a prefab's own shielded cage keeps its shield).
- **A Mass heart's swing is measured to its body's SHIELDS**, which reach 3x the box: 12.44 u
  (`ElementalArmour.HeartSwingClearance`) to every plain prism's octahedron. A heart INSIDE a prism's shield (the
  Mass tadpole) cannot be cleared by growth - scaling about the heart keeps it inside - only by moving the heart.
A species whose body's danger or shield is its BEHAVIOUR (the swarm tiers: `SwarmTadpoleFauna`,
`SubstrateAgentFauna`) does not call it; say so in its doc comment.

---

## 6. Units: the cliff that makes two measurements incomparable

**A raw FBX extent is meaningless until it is normalised by that file's own
`UnitScaleFactor`, and the conversion is a cliff, not a ramp**: a file declaring **100**
lands 1:1 in Unity; a file declaring **1** lands at **1/100** of its raw numbers.

Measured across `Assets/_Models/Fauna/`: Brittlestar and Shark declare 100; Clawfish,
mediumfish, bonita, worm, wormbody, wormhead declare **1**; SwordFish_A declares
0.9999999776. So a naive comparison of two fauna meshes is wrong by 100× most of the time.

Use `Tools/Build/fbx_binary.py` to read vertices, and copy the normalisation from
`Tools/Build/author_lifeform_heart_sizes.py::_fbx_mesh_extent` rather than re-deriving it.

**Reading a body's shape without Unity — and a bounding box is NOT reading it.** The first
pass on the Clawfish read its extents and concluded the +z end was "a dense spiked mass
(the claws)" and the −z end tapered away. Both halves were wrong: +z is the OPEN MOUTH of a
hollow horn and the "claws" are two horizontal tail flukes at −z (`Docs/ECOSYSTEM.md §46.2`).
*A silhouette read off a bounding box is a guess wearing a measurement's clothes.* What
actually answers the question, in order of cost:

1. **Split the mesh into CONNECTED COMPONENTS** (weld coincident vertices, union-find over
   polygons). One call told the Clawfish apart into a horn and two mirrored flukes, which no
   amount of slicing had.
2. **Per-z-slice radii**, and look at the MINIMUM as well as the maximum — a bimodal set is
   a shell, and 8 inward-facing polygons per ring is a tube.
3. **Ray-cast the interior** from the axis to find the cavity: the largest sphere that fits
   at each z is what decides whether a heart can sit there.
4. Only then, the `LookRotation` argument (a creature travels along +z) to name the front.

---

## 7. Prefab surgery on a creature — the shapes that bite

Load **`/asset-surgery`** for the general rules. These are the fauna-specific ones.

- **Swap the SCRIPT guid, keep the `fileID`.** A `FaunaConfigurationSO.FaunaPrefab` field
  addresses the prefab through the **MonoBehaviour's** fileID and the Codex addresses it
  through the **GameObject's**. Re-pointing `m_Script` in place keeps every downstream
  reference valid; deleting and re-adding the component does not.
- **A nested prefab instance's pose is not a `!u!4` document.** It lives as
  `propertyPath: m_LocalPosition.*` / `m_LocalScale.*` rows inside the instance's own
  `m_Modifications`, and those rows **WRAP** — a one-line regex over the block matches
  nothing and reads as "no overrides". Walk lines.
- **(Narrowed 2026-11-15: a model's MESH fileID is `xxHash64("Type:Mesh-><name>0")`, `fauna_kit/fbx_model.mesh_file_id`,
  and a bone a rig constrains is named by that constraint, `fauna_kit/prefab_read.py`; /fauna-creation section 5.)**
  **You cannot derive an FBX sub-object's fileID headlessly.** Anything that needs one —
  binding `Spindle.RenderedObject` to a renderer inside a model instance, overriding a
  nested model's material by fileID — is an **editor** step. Say so rather than guessing.
  (An FBX's **material remap** in its `.meta` `externalObjects` is the one exception: it is
  keyed by material NAME, so it can be re-pointed headlessly.)
- **Placing body prisms is an editor step, not a measurement.** `Docs/VESSEL_CONSTRUCTION.md`
  records two passes of Rhino jets landing on a placeholder hull a fifth of the ship's
  height. Prisms are gameplay colliders and conserved mass; put them where a human can see
  them land.
- **Never scale a creature ROOT non-uniformly.** The heart hangs off the root, so a root at
  `(1, 1, 1.31)` (the QuadFish until 2026-10-14) stretches it, shears its spinning model as it
  turns, and used to bake that stretch into the dropped pickup. Put an elongation on the BODY
  child instead — a roll about z commutes with a z-only scale, so the body's world pose is
  identical. `Crystal.ReparentToCell` now restores a uniform size on release as a backstop.
- **A heart needs its collection pair (`ElementalCrystalImpactor` + `ImpactCollider`).** A bare
  `CrystalSpace` instance has only `Crystal` + a trigger, which the skimmer's VACUUM reads — so
  the dead heart followed the vessel forever and could never be collected (QuadFish, Clawfish,
  Nerve/Pine/Wall flora). `LifeFormCrystal.EnsureElementalCrystal` now wires the pair on a kept
  crystal at runtime, and `python3 Tools/Build/author_lifeform_heart_collection.py [--check]`
  authors it (plus the heart's `Crystal` disabled) on every lifeform prefab — run `--check` on any
  new creature or plant.
- **Every guid a creature prefab references must have exactly one `.meta` owner.** Sweep it:
  `for g in $(grep -o "guid: [0-9a-f]\{32\}" <prefab> | sort -u | cut -d' ' -f2); do ...`

---

## 8. Before you hand back

Run these. They need no Unity.

```bash
# 1. serialized-field parity for every MonoBehaviour on the prefab
#    (.claude/skills/asset-surgery/field_parity.py — walk the INHERITANCE chain,
#     or every base-class field reads as an orphan)
# 2. the heart clears the body
python3 Tools/Build/verify_fauna_heart_seat.py
# 3. the heart is the size the band says
python3 Tools/Build/author_lifeform_heart_sizes.py --check
# 4. the sway HLSL still holds its 8 properties
python3 Tools/Shaders/verify_spindle_sway.py
# 5. the standing C# gates (syntax-only; see CLAUDE.md for what they CANNOT see)
python3 Tools/Build/check_conditional_compilation.py
python3 Tools/Build/check_enum_member_references.py
python3 Tools/Build/check_switch_label_collisions.py
python3 Tools/Build/check_using_directives.py
python3 Tools/Build/check_self_referential_locals.py
```

Then state, in the hand-back:

- **the collider-budget delta** — colliders per live creature × `MaxLivePopulation`, summed
  over the configs, against a cell the game already ships. This is a HARD gate.
- **which invariants the change touched** and that it violates none (`/ecology` §2).
- **what you could not verify** — anything needing the editor, by name. A creature that
  "should" move is not a creature that moves.

---

## 9. Two traps that are about the PROCESS, not the code

- **`git log` in a shallow clone reports the GRAFT BOUNDARY, not the author.** This clone
  has 391 commits and **45** boundaries; asking who wrote a fauna asset returns a commit
  about a menu button. Check `.git/shallow`, then go to the remote
  (`mcp__github__list_commits` with a `path`). Say "provenance is not recoverable here" if
  it is not, rather than naming the boundary commit.
- **A generated document describing a creature is not evidence the creature works.** The
  Codex's Behaviour line for the Clawfish was real output from a real harvester whose input
  was a hand-written prose row keyed on a type name — the only true part of the sentence.
  If you change what a creature IS, `CodexHarvester.BehaviourModel` and the shipped
  `Assets/Resources/Codex.asset` row both have to follow.
