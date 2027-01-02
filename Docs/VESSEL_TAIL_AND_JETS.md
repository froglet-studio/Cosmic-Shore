# Vessel Tails and Jets

> **Vessel construction, guid ownership, nested-instance parenting and what the unreferenced
> vessel models actually carry are in `Docs/VESSEL_CONSTRUCTION.md`.** Two of the three
> discrepancy classes recorded there were found by this pass; read it before swapping a
> vessel's model, because a rig swap moves every mount measured here.

**Status:** standard shipped, fleet migrated. Every vessel has a tail; 7 of 12 have jets.
The Sparrow's **skyburst missile** has one too — the first non-vessel to carry a tail (§4.2).
Audit with **FrogletTools ▸ Vessels ▸ Audits ▸ Audit Vessel Tails and Jets**.

## 1. Three things stream off the back of a vessel, and they are not interchangeable

The platform had one word — *trail* — for three different things, and the beacon on the Dolphin
was literally a prefab called `TrailEmpty`. That is the confusion this document ends.

| | **Trail** | **Tail** | **Jets** |
|---|---|---|---|
| what it is | conserved PRISM mass | one long streak | short plumes, one per engine |
| tuned FOR | the arena | **other players** finding you | **this vessel's own pilot** |
| what it says | "this territory is mine" | "there is a ship over there" | "you are moving, and how fast" |
| mounted on | laid into the world behind the vessel | the **vessel root**, behind the camera | the **model's engine nodes** |
| gameplay | yes — grazed, scored, ridden, stolen | none, pure photons | none, pure photons |
| persists | until an active force removes it | ~4 s | ~0.5 s |
| domain colour | yes (prism materials) | **yes** | **yes** |
| owner | `VesselPrismController` | `VesselTail` | `VesselJet` |

The tail sits **between** the trail and the jets — longer-lived and more distant than a jet, far
shorter-lived and non-physical compared to the trail.

**A tail is not a vessel's alone.** The table says "vessel" because vessels were the only things
that had one; the *definition* is a purpose, not an owner — a long streak whose whole job is
legibility at range. The Sparrow's skyburst missile crosses 360 units of arena over three seconds
and everybody in that arena has a reason to know it is coming, so it carries one, mounted on the
round's own rear and wearing the firing pilot's domain (§4.2). A jet stays vessel-only: it is a
readout of an *engine*, and a missile is one.

**Nothing here touches the trail.** Conserved mass, its laws and its lifetime are
`Docs/ECOSYSTEM.md` §0 and are unaffected: a tail and a jet are photons, carry no collider and no
state, and removing one destroys nothing.

## 2. Tuned for one viewer, drawn for all of them

A **tail exists to be seen by someone else.** It hangs off the vessel ROOT (not the model) because
it wants a clean silhouette at range rather than a mechanism, and it is placed **behind that
vessel's own camera** so it never obstructs its own pilot.

A **jet is TUNED for its own pilot** — its size, its placement on the engines and its short life
are all judged against that vessel's own camera — **but it is not hidden from anyone else.** A
rival's plumes are how you read their thrust in a close fight, and hiding them would throw that
away to solve a clutter problem the short lifetime already solves. Both layers are drawn on every
machine, and there is no per-viewer switch: an earlier pass added one, and it was removed.

## 3. The components

```
Vessel root
├── VesselTailAndJets          ← ONE per vessel. Paints every tail and jet with the domain.
├── VesselTail.prefab          ← the beacon. TrailRenderer, m_Time 4.0, width 1.0 x widthScale.
│     └── VesselTail (widthScale)
└── <model>
      └── <engine node>
            └── VesselJet.prefab   ← a plume. TrailRenderer m_Time 0.5 width 0.3 + particles.
                  └── VesselJet (widthScale)

SkyBurstProjectile (a ROUND, not a vessel - see 4.2)
├── Projectile                 ← owns its own tail: paints, places, sizes, clears, releases it.
├── MissileVisual              ← the body MASS grows; the tail is measured off it
└── VesselTail.prefab          ← the SAME shared asset. widthScale inert; the code sizes it.
      └── VesselTail
```

`VesselTailAndJets` is a **vessel's** owner, and a round has none — its `Projectile` does that job
itself, per flight, alongside the spike appearance and the charge shell it already owned. That is
the existing shape rather than a new one: a round changes pilots, domains and MASS levels between
shots, so everything about its look is re-decided at launch and nothing is snapshotted.

`VesselTail` and `VesselJet` are **markers** carrying one number each. They hold no look — that is
authored on the shared prefabs — and no colour, because a tail's colour is not the tail's to
choose. What a marker buys is that *"does this vessel have a tail, and where are its jets?"* is a
question the audit tool and this spec can ask of any prefab, instead of a name convention that the
next hull spells differently.

`VesselTailAndJets` is the sibling of `VesselCustomization`: the hull's materials take the domain,
and so do its tail and jets. It was `VesselTrailCustomization` (renamed in place, so every existing
prefab reference resolved unchanged).

### Domain colour

Every `TrailRenderer` under the vessel is repainted with the vessel's live domain, from the same
`SO_ColorSet` pair the prism trail reads (`TrailHighlightColor` → head, `TrailCoreColor` → the far
end of the gradient; those palette field names predate this vocabulary and are shared with the
domain UI colour, so they keep their names). The authored **alpha** curve is preserved per trail —
only the colour keys are rebuilt.

That composition lives in **`TailGradient`**, not inline, because a vessel is no longer the only
thing wearing a tail: two transcriptions of one gradient drift the first time either is retuned,
and a tail that reads differently depending on what is wearing it has stopped being one signal.
The caller keeps its own alpha-key capture (a vessel discovers a growing set of trails and keys
them in a dictionary; a round has exactly one).

**Scope is the markers, not every trail under the vessel** — which is the whole reason `VesselTail`
and `VesselJet` are components rather than a naming convention. A vessel can carry streaks that are
not identity at all: the Rhino's five `RhinoSwordBladeTracer`s are a STATE readout owned by
`SwordfishSwordFXController`, which drives their colour from the blade's energy and its impact flash.
An earlier pass swept every `TrailRenderer` under the vessel and repainted those with the domain,
fighting the controller for them every frame. Anything that wants the domain says so by carrying a
marker.

**Discovery is live, never cached at Awake.** A vessel's FX arrive across several frames, and a
runtime vessel swap brings a whole new set; a set captured once silently omits everything that
showed up afterwards and leaves it wearing its prefab colour forever. Re-discovery is free because
it runs on a domain change and on init, never per frame.

### Width is per vessel, and it has to be

A `TrailRenderer`'s width is a **world-space** quantity that transform scale does not affect. The
fleet's camera distances span 6.67 (Urchin) to 250 (Serpent) — a 37× range — while the shared
prefabs are tuned at the Dolphin's 20. One authored ribbon width therefore cannot serve the fleet:
unscaled, the same ribbon engulfs the small hulls and disappears on the big ones.

`VesselTail.widthScale` / `VesselJet.widthScale` multiply the prefab's authored width once in
`Awake` (`VesselFXWidth`). The fleet derives it as **`|followOffset.z| / 20`**, the Dolphin being
1. It is a transform-independent multiplier on purpose: a transform scale would do nothing, and a
per-hull width would fork the shared prefab twelve ways.

### A jet has TWO sizes, and `widthScale` is only one of them

**`widthScale` reaches the ribbon inside a jet and nothing else.** `VesselFXWidth.Apply` walks
`TrailRenderer`s, and a jet is not a trail renderer — `VesselJet.prefab` nests `vfx_Projectile_02`,
which is **three particle systems** (`Head`, `Particles`, and a one-shot on the root) beside one
`Trail`. Those particle systems are `scalingMode: Hierarchy`, so their size, their shape and their
speeds come from the jet's **transform scale**, which is exactly the thing a `TrailRenderer` ignores
and therefore exactly the thing `widthScale` was written not to be.

So the two halves of one jet are sized by two unrelated numbers, and until this pass only one of
them was authored per vessel. **The plume's dial is `m_LocalScale` on the jet instance**, and the
reference is a measurement rather than a preference: the Dolphin and the Squirrel are the two hulls
whose jets were actually hand-tuned, and both author exactly **(0.6, 0.6, 0.13)** — girth 0.6,
length 0.13, a short tight puff. Scale that by the same camera ratio the ribbon uses:

> **plume = (0.6, 0.6, 0.13) × `|followOffset.z| / 20`**

A jet that authors no scale gets `(1, 1, 1)` times whatever its **mount** inherited, which is not a
decision anybody made. That is how the Urchin shipped: its jets hang on `JetTop/Bottom Left/Right`,
model nodes carrying a **1.75** scale, so its plumes were the LARGEST in the fleet on the smallest
hull with the closest camera — **8.75× the target girth and 40× its length** (girth 1.75 against a
target of 0.200; length 1.75 against 0.0434). Its four jets now author
`(0.1145143, 0.1145143, 0.02481143)`, which is the target divided back through that 1.75. The odd
digits are the mount, not a magic number.

Scaling the transform is the right instrument here precisely because it moves the whole plume
together: particle size, emission shape, particle speed, and the `Trail` child's own +0.36 standoff
(which the Urchin was rendering at 0.63 units — one and a half hull diameters behind a ship whose
body sphere is 0.207 in radius).

**Audit it, don't remember it:** *FrogletTools ▸ Vessels ▸ Audits ▸ Audit Vessel Tails and Jets* now reports
each hull's effective plume scale against its camera-derived target and flags a jet that authors no
scale at all as `UNSIZED`. For a bone-mounted jet it calls **`VesselJet.ResolveMountBone`** — the
same method `MountOnBone` uses at Awake, not a second copy of the search — so what it reports is
what will actually ship. That matters more than it looks: the reader previously reached the private
field through `SerializedObject.FindProperty("mountBone")`, and a `FindProperty` that misses after a
rename returns null, which is indistinguishable from *this jet has no mount* and would have made the
audit quietly report the prefab's scale instead of the bone's.

### Where it binds

`VesselController.Initialize` calls `ShipHelper.SetShipProperties`, which calls
`IVessel.SetTailAndJetColors`. `Initialize` is the one method every vessel calls on every spawn
path (single-player, multiplayer, menu autopilot, every runtime swap), which is what makes it
impossible to author a hull whose tail flies the wrong domain.

### A scoped hold: hiding a TAIL without touching anything else

`VesselTailAndJets.HideTails()` / `ShowTails()` darken this vessel's tail for as long as a caller
holds it. Today's one caller is the screenshot director, which takes it on every ship within 30
units of its lens for one hand-stepped render (`Docs/SCREENSHOT_DIRECTOR.md`): a ribbon sized to be
legible from across a cell is, at that range, several hull lengths crossing the frame in front of
the thing the photograph is of.

Three properties are the whole of it, and each is a defect if it goes the other way:

- **It reaches TAILS and not JETS.** A jet reads thrust, which is a close-range read — so hiding
  one at close range removes the thing that works and keeps the thing that does not.
- **It hides by `Renderer.forceRenderingOff`, never by disabling the component.** A disabled
  `TrailRenderer` stops **recording** as well as drawing, so on release the ribbon bridges the gap
  with one straight segment — a visible artefact left behind by a hold that is supposed to leave
  nothing. Forcing rendering off leaves the simulation running untouched.
- **It records what it flipped**, so the release restores exactly those renderers and never
  re-shows one something else had already hidden — the identity guard the platform's other scoped
  holds (the occlusion corridor's, the capture pass's) use for the same reason.

The **prism trail is not reachable from here and must never be**. It is conserved mass, mass is
never hidden (`CLAUDE.md` ▸ *Mass is conserved*), and it is not a `TrailRenderer` at all.

### A teleport CUTS every ribbon instead of streaking it

A `TrailRenderer` records world positions, so a hull that jumps draws one straight ribbon between
where it was and where it is — a line nothing flew along. `VesselTransformer.SetPose` (every pose
write, every machine) calls `TeleportContinuity.OnTeleported`, which splits **every** trail under
the vessel at the jump: the ribbon laid so far goes to a `TeleportRibbonGhost` that ends where the
vessel left and drains from its tail at the rate it would have aged out, and the live renderer
starts again where the vessel arrived. Every trail rather than only the markers, because a cut
copies what the renderer shows at that instant and hands the renderer back untouched, so it fights
nobody's colour work — and a streak across the arena is a defect on every ribbon. Through a
wormhole (the pair every Butterfly fold leaves) the cut points are the two mouths' spheres, so a
tail reads as passing through (`Docs/WORMHOLES.md` §3).

## 4. Placement: the rules, and every vessel's numbers

**Tail** — on the vessel root, on the centreline, at `z = −1.05 × |followOffset.z|`: just past the
camera, so it streams from behind the lens and never enters its own pilot's view. The Dolphin's
hand-authored −21 against a −20 camera is exactly this rule, which is where the 1.05 comes from.
The Squirrel is the one exception: it authors a laterally-offset PAIR at `(±4, 0, −12)`, in front
of its camera but out at the edges of frame, and it is left alone because it works and it is the
reference hull.

**Jets** — at whatever the model calls an engine, pointing where that engine points. Where the
model has named engine nodes the jet is parented to them, so it follows the engine when the engine
animates. Where it does not, the jet is placed at the measured rear of the hull on the vessel root.

| vessel | camera | tail z | width× | jets | mount |
|---|---|---|---|---|---|
| **Dolphin** | −20 | −21 | 1.0 | 6 | parented to the six `Engine case *`, at each pod's measured exhaust mouth |
| **Squirrel** | −17 | ±4, −12 (authored pair) | 0.85 | 4 | parented to model nodes (authored) |
| **Sparrow** | −50 | −52.5 | 2.5 | 6 | bone-mounted at width×1.5 on `b_Tail1..3 .L/.R` (see §3.1) |
| **Urchin** | −6.67 | −7.0 | 0.334 | 4 | parented to `JetTopLeft/Right`, `JetBottomLeft/Right` (those nodes carry a **1.75** scale, so the jets author `m_LocalScale (0.1145, 0.1145, 0.0248)` to land the plume on target — see §3) |
| **Rhino** | **−70** ‡ | −126 (authored) | 6.0 (authored) | 10 | 2 on `engine left`/`engine right` at width×10 (the wing pods); 8 on `fusalage`, one per nozzle — table below |
| **Grizzly** | −30 † | −31.5 | 1.5 | 4 | parented to `Ship_Wedge_Jet_UL/UR/BL/BR` |
| **Scarab** | −50 | −52.5 | 2.5 | 2 | `(±1.50, 0.10, −4.40)` — the carapace rear |
| **Manta** | −30 | −31.5 | 1.5 | — | see §5 |
| **Serpent** | −250 | −262.5 | 12.5 | — | see §5 |
| **Brittle Star** | −38 | ±1.2, −3, hidden from its own pilot (`hideTailFromOwnPilot`: its camera is dead behind it) | 1 | none | one `JetPlume` (one clean beam in the style of the long tails with streaks flying down it, `CosmicShore/JetPlume`) on the cockpit engine (0, 0, −0.95), tilted down 40° on its own pilot's screen only; tuned by the sliders on `JetPlumeMaterial` |
| **Falcon / Shrike / Termite** | −30 † | −31.5 | 1.5 | — | see §5 |

‡ **Rhino row is OPEN (2026-10-16).** `RhinoCameraSettingsSO.followOffset.z` is **−70**, not the −120
this table was derived for. The authored tail (`z −126`, `widthScale 6.0`) is −1.05 × 120 and 120 / 20,
so by this section's own rule it should be **`z −73.5`, `widthScale 3.5`** — not yet re-authored or
play-checked, and the wing-pod jets' width×10 was cut against the same −120.

† no `CameraSettingsSO` of its own. Falcon/Shrike/Termite are flat copies of the Manta and inherit
its 30; the Grizzly has no sibling and takes 30 as the fleet's mid value. Both are *inherited*, not
measured — re-derive them when those vessels get real camera settings.

### 3.1 Mounting a jet on a BONE

A jet that belongs on an engine has to follow that engine when the model animates, which means
parenting to a bone rather than to the vessel root. For the skinned family that is the normal
case, and `VesselJet.mountBone` is how it is authored: put the bone's NAME on the jet instance and
it re-parents itself at Awake, keeping its authored local position as an offset FROM the bone — so
`(0,0,0)` pins it exactly.

**By name, not by reference, and that is not a shortcut.** A bone inside a nested model prefab can
only be referenced from a vessel prefab by the model file's own sub-asset id. Those ids are
generated by the importer, are not written into the `.meta` when `internalIDToNameTable` is empty
(as it is for every vessel model here), and do not survive a re-export — so an FX mount authored
that way detaches silently the next time the art is updated. Name resolution is the same choice
`VesselAnimation.ResolvePart` already makes for animated parts, for the same reason
(`Docs/VESSEL_CONSTRUCTION.md` §5). An unresolvable name is a loud error naming the vessel and the
bone, and the jet stays where the prefab put it.

The search starts at the vessel's `VesselTailAndJets`, never at `transform.root`: during a spawn
the root may still be the scene root, and a bone on a DIFFERENT vessel must never be a candidate.
It lives in **`VesselJet.ResolveMountBone`** (public) because the audit tool has to ask the same
question, and two transcriptions of one search drift the first time either is retuned — the same
argument `TailGradient` records for the tail's colour.

### How the mount numbers were measured

Nothing here was eyeballed. Three methods, all offline:

- **Named engine nodes** (Dolphin, Urchin, Rhino's wing pods, Grizzly): the node's own
  `BoxCollider` gives its size and centre in Unity space directly, so the jet sits at that centre
  with `z` pulled to the collider's rear face. The Dolphin instead measures its FBX vertices,
  because its engine cases carry their offset in mesh space: the case spans `z [−0.422, −0.012]`
  after the ÷100 import and the x-mirror, and its local −z maps to `(·,·,−0.917)` in vessel space,
  so `z = −0.422` is the rear. Cross-checked against the case's own collider
  `(0.1815, 0.1310, 0.4101)`.
- **Nozzles cut into the hull** (Rhino's body, Sparrow's nacelle rings): an opening cut as a lathe
  is found rather than guessed — group vertices by quantized z, cluster in `(x, y)`, keep the
  clusters that fit a circle, then merge coaxial clusters into axes. Each axis is one nozzle; its
  rearmost ring is the mouth plane and that ring's inner radius is the aperture. Thresholds and
  what it found on the Rhino are below.
- **No engine node** (Scarab): the hull's own geometry. The Scarab's is procedural, so the numbers
  come from the builder: `ZAt(t) = (t − 0.5) × length` with `length 9` puts the tail at
  `z = −4.5`, and the authored taper leaves it at ~⅔ of the `width 7.2`.

The Sparrow's tail was at `z = −4.72` — on the hull, in the pilot's face, doing a jet's job. That
is what prompted this pass.

**These two took four and five passes, and what the passes cost is the useful part:**

- The **Sparrow** took five passes, and what each one cost is the useful part. Two jets at the
  measured rear lobes `|x| ∈ [1.59, 1.64]`; one centred plume at the hull's rearmost point `z =
  −4.65`; one centred plume pulled forward to `(0, 0.40, −0.09)`, which had the right depth and
  sat on the centreline — i.e. inside the fuselage fan (69 hull vertices within 0.5 of it); two
  jets on the plug nozzles at `(±3.03, 0.40, −0.96)`; and finally six, bone-mounted on `b_Tail1..3
  .L/.R`.

  **The skin weights settle what every earlier pass was guessing at.** A bone's cluster names
  exactly the vertices it drives, so ranking all 65 bones by the z-centroid of the geometry they
  skin describes the whole ship with no interpretation: `b_WingPiece*` and `b_SlideChip*` at the
  back (down to `z −4.66`), `a_Body` through the middle, and the six `b_Tail*` bones alone at the
  far end, `z +4.58 … +7.57`. The structures the fourth pass called nacelles are skinned by
  **`b_ShipGun1.L/.R`** — they are the ship's GUNS, which is why the prefab's hand-authored
  `LeftGun`/`RightGun` muzzle points sit on them at `(±3.2, 0.4, +1.3)`, just past the barrel end
  at `z +1.19`.

  **Which way the ship faces was worth pinning down three independent ways**, because the artist's
  naming and the geometry disagree: Unity's own Z-up→Y-up conversion `(−x, z, −y)`; the gun bone
  landing on the authored muzzle on all three axes; and the SkyBurst `Gun Point` at `z +9.9`, just
  ahead of the hull's `+z` extremity at `+7.57`. The gameplay camera's `followOffset.z = −50`
  agrees. So **`+z` is forward**, and the six bones the artist named `b_Tail*` drive the blades at
  the ship's NOSE. Recorded as measured, not resolved — the naming may be a hold-over from the
  model's orientation before the ship's forward was chosen.
- The **Rhino** took four passes. The first sampled `fusalage` — the right mesh — but only the top
  of its rear face, and put four jets where there is one nozzle. The next two abandoned that mesh
  for the wrong one. Its prefab's `MeshFilter`s all carry guid
  `4a586f927b9527f469c6d95a0ac32051`, and resolving that with
  `grep -rl "guid: $g" Assets --include=*.meta | head -1` returned
  `Placeholder/Vessel_Placeholder_1.fbx.meta`, which merely sorts first. (Both placeholders were
  retired in 2026-08 — `Docs/VESSEL_CONSTRUCTION.md` §7 — so the file this names is gone; the trap
  it demonstrates is not, which is why the account is kept verbatim.) That file is a REFERENCE —
  the placeholder points its own filters at the Rhino's meshes. `Rhino_Test.fbx.meta` is the one
  whose top-level `guid:` line carries it, so the Rhino rendered `Rhino_Test.fbx`'s `fusalage` (until 2026-10-18,
  when the prefab moved to the skinned rig `rhino_shapekey_with_animations.fbx`).

  **Exactly one `.meta` OWNS a guid; every other hit is something referencing it.** `head -1`
  picks by filename order, which has nothing to do with ownership — the check is
  `grep -c "^guid: $g"` per candidate, and the answer is the file that returns 1. Cross-check the
  result against something the prefab itself authored: the Rhino body's `BoxCollider` reproduces
  `fusalage`'s extents
  `(5.6182, 15.3091, 16.8157)` and centre `(0, −1.1999, −1.9744)` to four decimals. Getting this
  wrong is quiet — the placeholder hull is a fifth the Rhino's height, so the jets sat in empty
  space above a ship that was never there, and the first, correct `fusalage` measurement was
  discarded as the mistake.

  With the right mesh the eight body nozzles fall out of it exactly. Each is a lathe about a
  z-parallel axis, so grouping vertices by quantized z, clustering in `(x, y)` and keeping the
  clusters that fit a circle (radial σ/r < 0.08, largest angular gap < 0.9 rad) finds them with
  nothing seeded by eye: eight axes, each a stack of coaxial rings ending at the rear in a
  64-point rolled lip band whose INNER radius is the aperture.

  | nozzle | mount (vessel space) | lip band | aperture | `widthScale` |
  |---|---|---|---|---|
  | body engine top | `(0, 3.197, −10.382)` | 0.766–0.882 | 0.766 | 3.3 |
  | body engine upper | `(0, 1.539, −9.898)` | 0.282–0.397 | 0.282 | 1.2 |
  | body engine mid L/R | `(∓1.359, −1.349, −9.067)` | 0.822–0.944 | 0.822 | 3.5 |
  | body engine low L/R | `(∓1.220, −3.445, −6.436)` | 0.582–0.704 | 0.582 | 2.5 |
  | body engine keel L/R | `(∓0.803, −5.271, −3.180)` | 0.452–0.574 | 0.452 | 1.9 |

  `widthScale` is ONE rule for all eight rather than eight judgements: `VesselJet`'s TrailRenderer
  is authored 0.3 wide, so `widthScale = 0.64 × 2r / 0.3 = 4.267 r` makes every plume the same
  fraction of its own aperture. That is what makes a ten-jet stern read as one machine — the
  apertures span 2.9× across it, and what has to be held constant is the RATIO, not the width.

  The five mouth planes step forward and down (`−10.382 → −9.898 → −9.067 → −6.436 → −3.180`)
  because the Rhino's belly rakes up toward the nose, and checking that is not optional: a plume
  tube of aperture radius swept aft from each mouth contains **zero** hull vertices, which is the
  property that says a jet will not fire through the ship. Treating the stern as one plane would
  have buried all six lower jets in several units of hull.

**The rule the Sparrow and the Rhino are both instances of: the rearmost geometry is not the
exhaust, and the way to stop guessing is to LOOK.** A wireframe of the stern plus a stack of thin
z-slabs through it takes a minute and settles what an hour of binning statistics will not — both
ships were placed correctly within one pass of rendering them, and wrongly in every pass before
that.

### 4.2 A missile carries one too — the Sparrow's skyburst

The skyburst is the first non-vessel with a tail, and it is the one projectile that wants one: it
crosses ~360 u of arena over three seconds at 120 u/s, and in Dog Fight a rocket is worth 10-30
points against a 90-point race, so "there is one coming, and it is Ruby's" is the most useful fact
on the field. A bullet
gets nothing — a 20-long tracer is already a streak, and 90 volleys/s of them is the last thing
that needs lengthening.

It is a **tail**, not a jet and not a trail, on every axis of the §1 table: it hangs off the round's
own rear rather than an engine node, it lives ~4 s rather than ~0.5, it wears the firing pilot's
domain, and it carries no collider and no state — killing it destroys nothing.

**It is the shared asset, not a copy.** `SkyBurstProjectile.prefab` nests
`Components/VesselTail.prefab`, so a retune of the tail's look reaches the missile with no second
edit. Two of the instance's fields are inert here and that is deliberate: `VesselTail.widthScale`
stays 1 (a round has no camera to derive one from) and the authored local position stays 0 — the
code owns both, per flight, because the missile's size is not a constant.

| | how it is decided |
|---|---|
| **where it mounts** | the model's measured **rear face**, root-local, scaled by growth — the exact mirror of the hit sphere's nose fit (`Projectile.TailMount`) |
| **how wide** | `0.4 × the round's own body diameter`, where the diameter is twice the radius the collider is fitted to (`Projectile.TailWidth`) |
| **what colour** | the firing pilot's domain, re-read **per flight** — `TrailHighlightColor → TrailCoreColor`, the same pair a vessel's tail and its prism trail read |
| **how long it lives** | the shared prefab's `m_Time` 4 s, unmodified |

**Both numbers are measurements, not authoring.** `Projectile.CaptureModelHitSphere` already
measures the growth target's drawn geometry in root-local space every launch — the skyburst is the
one round where the MODEL grows and the collider is fitted to it (`SPARROW_SKYBURST_BAY.md`) — so
the rear face and the body diameter come out of the same numbers the hit sphere does. The tail and
the hit volume therefore cannot disagree about how big the round is, and nothing here hardcodes
this missile.

The width has to be derived because the round **swells 14×–38× with MASS**, and a `TrailRenderer`'s
width is world-space: left alone it would fly a constant thread behind a 63-unit missile. This is
the same problem `widthScale` solves for the fleet, answered from the other end — a vessel has a
camera distance to scale by, a round has a measured body.

| Mass level | −5 | **0 (rest)** | 5 | 10 | 15 |
|---|---|---|---|---|---|
| Body diameter | 5.33 u | **7.62 u** | 9.91 u | 12.19 u | 14.48 u |
| Tail width | 2.13 u | **3.05 u** | 3.96 u | 4.88 u | 5.79 u |
| Emitter behind the round's origin | 11.3 u | **16.2 u** | 21.0 u | 25.9 u | 30.7 u |

**0.4 is not a taste call.** It is the ratio the one hull the fleet actually tuned a tail against
already flies at — the Sparrow's `widthScale` 2.5 against a ~6.4 u hull (§3.1) — so the missile's
tail reads as the same *kind* of streak as the ship's, a little wider because the missile is a
little bigger than the ship that fired it. It is still the first dial
(`Projectile.tailWidthPerBodyDiameter`), and `SparrowRoundGrowthTests` pins it so a retune has to
argue with the number.

#### The two things a pooled round gets wrong, and what fixes each

Neither of these arises on a vessel, which is why the tail contract had not met them before.

- **A pooled round is reissued somewhere else entirely.** A `TrailRenderer` records world-space
  points, so without `Clear()` the first frame of every reissue draws one straight ribbon from
  wherever the last missile detonated to this one's launch bay. `Projectile.ReclaimTail` is the
  one line that matters here, and it runs at launch, where the round's parent chain, scale and
  position are all final.
- **A pooled round is switched off 0.025 s after it detonates**, which would take several hundred
  units of live ribbon with it in a single frame. The blast covers the head of that ribbon; the
  rest of it is nowhere near the explosion. So `Projectile.ReleaseTailToFade` cuts the tail loose
  into world space at retirement and stops it emitting — a TrailRenderer's points age out on their
  own, so the "fade" needs no animation, only for the ribbon to stop being a child of something
  about to be deactivated. It comes home either when the fade runs out or when the round is fired
  again, whichever is first: a 20-deep pool cycles faster than a 4-second ribbon, so a round
  really can be re-fired mid-fade, and the live round outranks it.

That second one is **continuity of existence** (`CLAUDE.md` § Ecosystem Design Principles), not
polish. It applies to a tail the same way it applies to a prism: nothing the player can see may
pop out of existence.

## 5. Why five vessels have tails but no jets

Manta, Falcon, Shrike, Termite and Serpent get the tail and the tint, and no jets, because their
models do not answer "where is the engine" and inventing an answer is the opposite of the care the
rest of the fleet got:

- The **Manta family** shares one rig whose authored scales do not reconcile: its armature carries
  a ×100 scale against a 30-unit camera, and its wing colliders are 0.004 units. Falcon, Shrike and
  Termite are flat copies of it.
- The **Serpent's** rig does have an `EngineBone` — but no serialized field in the prefab
  references it, so its fileID cannot be resolved from the asset, and the mesh bounds, the box
  collider and the 250-unit camera disagree about the hull's size by an order of magnitude.

All five are on the rig-swap list in `CLAUDE.md` § "The rigged-model swap". Their jets belong in
the same pass that gives them real art, when "where is the engine" has an answer to read.

## 6. Tuning and open items

- **Width scale is the first dial.** Every vessel's is derived, not play-tested. It is one float on
  the vessel's own tail/jet instance.
- ~~**The Urchin is the extreme case**: its hull is ~0.4 units across with a 6.67-unit camera, so
  its 0.334 scale is doing real work. Check it first.~~ — **checked, and the ribbon was the half
  that was fine.** Its `widthScale` 0.334 was working; its PLUMES were at 8.75× the target girth and
  40× its length, because `widthScale` never reaches a jet's particle systems and its engine nodes
  carry a 1.75 scale. Fixed by authoring the plume scale on the four jet instances (§3).
- **Four hulls still author no plume scale at all**, so they render at `(1, 1, 1)` — Sparrow,
  Rhino, Grizzly and Scarab. Measured against the (0.6, 0.6, 0.13) reference scaled by their own
  cameras, their girth lands between **0.48×** (Rhino) and **1.11×** (Grizzly) of target, which is
  defensible, but their plume **length** is **2.2×–5.13×** because the reference is a *short* puff
  and an unauthored jet is not. *(Recomputed 2026-10-16 against the Rhino's real −70 camera: target
  (0.6, 0.6, 0.13) × 70/20 = (2.1, 2.1, 0.455), so an effective (1, 1, 1) plume is 0.48× girth and
  2.2× length. These bullets used to read 0.28× and 1.28×–5.13×, derived from a −120 camera the
  Rhino does not have.)* None of them is anywhere near the Urchin's 40×, and every one is a
  look call on a hull nobody has complained about — so they are left alone deliberately rather than
  swept up. The audit names them `UNSIZED`; fixing one is a single `m_LocalScale` on its jets.
  Note the Sparrow's number is the one to actually LOOK at rather than compute: its jets are
  bone-mounted into an armature that carries its own scale, so the shipped size is the bone's,
  not the prefab's.
- **Jet count on the Dolphin.** Six mouths sit ~0.3 apart with a 0.3-wide ribbon each, so they may
  merge into one sheet. Levers in order: `widthScale`, then dropping to the outer pair.
- **Count and location are look questions, not bounding-box ones.** The Sparrow proved both: two
  measured lobes but one apparent exhaust, and the exhaust nowhere near the hull's rearmost point.
  Render the model, find the structure the artist built as an engine, and mount on that.
- **A nested prefab instance is reachable TWO ways, and needs both when its parent is a plain
  Transform.** `m_TransformParent` in the instance's own modification block always, PLUS an entry
  in the parent Transform's `m_Children`. An earlier version of this list claimed the second was
  unnecessary, reasoning from the Squirrel's four jets, which carry none and work — they attach to
  a STRIPPED Transform inside the nested model prefab, and a stripped document has no children
  list to write into. That is the one case that structurally cannot carry the entry, and
  generalising from it shipped eight unreachable Rhino jets. Full record:
  `Docs/VESSEL_CONSTRUCTION.md` §3.
- ~~**`VesselTail.prefab` carries six disabled particle systems**~~ — **done.** They were dead
  experiments (`m_IsActive: 0`, referenced by nothing) making the asset ~690 KB, and they stopped
  being free the moment the tail was nested into a POOLED projectile: the skyburst pool is 20 deep
  per Sparrow, so a four-Sparrow match would have carried ~480 disabled `ParticleSystem`s that
  nothing could ever play. Removing them took the asset to ~4 KB. Proven safe rather than assumed:
  every reference into this prefab anywhere in the project resolves to one of the four surviving
  objects (root GameObject, Transform, TrailRenderer, `VesselTail`), so no instance carried a
  modification or a removal targeting a deleted child.
- **`DriftJet`** on the Squirrel's four jets aims them along the drift course. It is a
  Squirrel-specific extra, not part of the standard, and nothing else uses it. Since 2026-10-21
  `DriftEngineSwivel` turns the engine pods the jets are mounted in onto the same Course, so pod and
  plume stay parallel (`R_VesselActions/SQUIRREL_DRIFT.md` §12).
- **The missile's tail width fraction (0.4) is derived, not play-tested** — like every vessel's
  `widthScale`. It is one float on `SkyBurstProjectile.prefab`'s `Projectile`. Check it at Mass 15,
  where the ribbon is 5.79 u wide behind a 63 u missile.
- **The missile's tail lives 4 s against a 3 s flight**, so its ribbon is the whole flight path
  rather than a steady-state streak — deliberate (that is what makes it a beacon rather than a
  plume) but it means the ribbon reaches back toward the firing ship. If it reads as clutter, the
  lever is an `m_Time` override on that instance, not a width change. Note that shortening it far
  enough turns it into a jet, which is the thing it is not.
- **The skyburst's root `ParticleSystem` exhaust is still untouched** and is now the odd one out:
  it was tuned against the retired 15 u wedge, sits on the ROOT so it does not grow with the model,
  and is the only thing streaming off that missile that is neither measured nor domain-coloured.
  See `SPARROW_SKYBURST_BAY.md` § Follow-ups.
- The retired branch `claude/vessel-jet-fx-audit-rdze50` attempted the whole fleet at once by
  resolving mounts from node NAMES at runtime. Its measurements are worth reading; the name
  heuristics are what made it unshippable, and hand-authoring each hull's mounts replaced it.
