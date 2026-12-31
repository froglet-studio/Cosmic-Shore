# Scarab — the Rocket League vessel (design proposal)

> **STATUS UPDATE (2026-08-15): the vessel is flyable and the element map is AUTHORED** — enum 12,
> `Scarab.prefab` (Sparrow clone, weapons excised), `ScarabVesselTransformer` (velocity-integrator
> throttle along the nose + Snap Dash), `ScarabJukeController` (free dash, `OnJukeFired`),
> `ScarabCavitationBlast` + `AOEScarabCavitation.prefab` + its elemental-debuff container,
> `PlaceSwitchActionSO`/executor + `ScarabSwitch` + `ScarabWingDais` (toy ring, Vogel interior
> fill blown out on the strike, plane-crossing trigger, the scarab-wing dais it pays out, MASS-5
> shielded body), `ScarabBallForgeBySkimmerCrystalEffectSO` (an OMNI crystal — never an elemental
> one — becomes a ball in place, at rest; SPACE scales it to ×4),
> the four-row ability map, containers, camera SO, class card, HUD view/controller, and all
> registrations (arcade card, prefab container, network prefabs, vessel-changer toy). In-editor
> verification steps + first-pass tuning: `Docs/UNITY_VERIFICATION_CHECKLIST.md` § Scarab.
> Everything below the next paragraph is the DESIGN record.
>
> **STATUS UPDATE 2 (2026-08-18): the §4.2–§4.5 mode-side ball work SHIPPED — as a SECOND MODE.**
> `GameModes.ScarabScramble = 43` (`_Scripts/Controller/Arcade/SCARABSCRAMBLE.md`) answers §15.11
> as "a second mode that shares the arena machinery" and lands: permanent ownership
> (`AstroLeagueBall.SetOwnershipLockedServer`, §4.2 — resolved with a LAST-TOUCH ARMING gate on
> scoring, and the JUKE as the sanctioned steal via `ScarabJukeController.IsJukeStrikeWindowOpen`),
> multi-ball with per-ball attribution (§4.4/§4.5 — `Live` + `ScarabBallForge.OnForged` adoption +
> a forger/last-toucher ledger; §15.12 answered "the ball's domain scores, last toucher gets
> personal credit"), a ball ceiling (§15.5 answered: overload, never expire — see
> the per-CELL rule in §4.6), goals that stop nothing (§15.13's
> party answer), and the forged ball's previously-unreplicated `SetSizeScale` (`n_SizeScale`).
> §4.3's boundary DEATH is deliberately NOT used in that mode (walls reflect — a beachhead mode
> must not make balls a resource you can waste); it remains available per-mode via
> `destroyedBySuperShielded` + a lined court. Astro League itself is unchanged (its ball never
> locks ownership; the touch ledger is inert bookkeeping there).
>
> **STATUS UPDATE 3 (2026-08-24): the switch's Vogel-spiral interior fill is RETIRED, and the
> ring is 20% larger.** `ScarabSwitch` no longer lays a disc of body prisms across the mouth at
> placement — it blooms in as a bare ring and stays that way until struck, at which point the
> **payout dais is unchanged** (still the only prism mass a switch ever carries). Requested
> directly: the placement-time fill read as clutter, the dais is the payout everyone wants kept.
> Two things this retires along with it, both now dead until a future pass revives them
> intentionally: the **MASS-5 "Armored Switch" upgrade** (§7's table) has no body left to build
> from shielded prisms, so it currently has no gameplay effect; and an opposing ball threading the
> mouth no longer has to "eat its way in" (§5's original framing) — the mouth is unobstructed for
> every ball. `PlaceSwitchActionSO.ringRadius` moved **20 → 24** (`switchScale`/MASS still scales
> from there); `interiorPrismCount` and `brickScale` are deleted fields, not just zeroed. The §8
> Astro-League-integration volume-ladder derivation (`RestlessEnterVolume` et al., already
> authored onto `Astro League Cell Config.asset`) is **unaffected** — it is built from the DAIS's
> 50,773 volume per spent switch, not the retired 840-volume interior fill, which was only ever a
> transient blip on top.

> **STATUS UPDATE 4 (2026-09-05): the SWITCH RECHARGES, and a pilot holds at most three
> standing.** The ability was, in practice, single-use: `Scarab.prefab` authors the "Switch
> Charges" meter with `resourceGainRate 0` and **one** charge banked, and the only refill wired
> anywhere in the game (`ScarabSwitchChargeByCrystalEffect`, +0.334) sits on the four **ELEMENTAL**
> crystal branches — while both Scarab arenas stock **OMNI** crystals, which the skimmer converts
> into a ball before the hull can ever collect them. So a Scarab placed one switch per life and the
> whole §5 economy ("crystals make balls, balls through switches make energy") could not close.
> `PlaceSwitchActionSO.rechargeSecondsPerCharge` (**20 s**) is the fix and the bank now starts
> **full** (`initialAmount` 0.34 → 1, i.e. 3 charges). Details, and why the cadence is authored on
> the ACTION rather than on the meter's own gain rate, are in §5.2.

> **STATUS UPDATE 5 (2026-09-05): the switch's "it PAYS" half is wired, and a THIRD mode is
> built on it.** `ScarabSwitch` now raises **`OnThreaded`** (static, every peer, carrying
> `PlacerName`/`PlacerDomain`/`RingRadius`) and keeps a **`Live`** roster in the
> `AstroLeagueBall.Live` shape. Until now a threading raised the dais and told nobody: nothing
> outside the class could observe the event this whole ability is built around, so §5's second
> job of a switch — *it pays* — existed only in this document. It now pays twice: the placer gets
> a switch charge back (`chargeRefundOnThread`, §5.2) and, in the mode below, a point.
> **`GameModes.Tollway = 48`** (`_Scripts/Controller/Arcade/TOLLWAY.md`) is the Scarab-only ring
> race that finally makes §5's best idea load-bearing — *any ball threading your ring pays you,
> friend or enemy* — with the dais as the arena the scoring builds. It answers §15's "what else
> could a second Scarab mode be" differently from Scramble: there the scoring surfaces are the
> arena's and permanent, here they are the PLAYERS' and consumed.
>
> **Revised the same week:** unconstrained placement made that mode one move long (plant a ring in
> front of your own ball, nudge it through, repeat), so the ability grew an ANCHOR RULE (§5.3) —
> **a ring is grafted onto a living plant's heart** (`ScarabSwitchAnchors`), in every arena, plus
> **`PlaceSwitchActionExecutor.PlacementResolver`**, the sibling of `ScarabBallForge.ForgeGate`,
> which Tollway installs to REFUSE a press that found no anchor. It takes away the WHERE and leaves
> the pilot the facing and the choice of plant. An arena with no flora in reach places free, and
> nothing installs a resolver in freestyle or Scramble, so placement there is unchanged. The general
> lesson is recorded in TOLLWAY.md and is worth carrying to any future place-a-structure ability:
> *if a player picks both where a scoring surface goes and what goes through it, the two collapse
> into one move — constrain one of them* — with its corollary from the second cut: *before a mode
> builds a set of points of interest, check whether the platform already grows one.*

> **Original design gate note — nothing beyond the foundation is implemented.** Written for Garrett to
> mark up before any code or asset lands (the `/vessel` design-approval gate). The element map is
> mirrored as a proposal row in `Docs/ElementalAbilitySystem/FLEET_MAPS.md` §2. Every file/line
> citation was verified against branch HEAD (2026-08-12); values marked *(proposal)* are
> first-pass tuning, everything else is shipped ground truth the design builds on.
>
> **Revision 2** — rewritten from the design notes of 2026-08-12, which changed the vessel's name,
> its ball model (player-generated, multi-ball, permanently coloured), replaced the braking wall
> with the **switch**, and re-cut the element map. The superseded first pass (name "Mantis", a
> single mode ball launched by a cavitation cone, a braking wall on the A button) is kept only in
> git history — **the notes are the record, do not re-litigate from the first pass.**

The **Scarab** is a dung beetle: the animal whose entire behavioural repertoire is *rolling a ball
it made itself*. It is Cosmic Shore's **Rocket League vessel** — and the distinction that governs
every decision below is that it is a *vessel*, not a Rocket League minigame clone. Its kit is
designed at the intersection of four uses (§1), and it earns its place by being a full citizen of
the HyperSea everywhere, not a special case that only functions inside one arena.

Its verbs: **fly fast and loose** (analog throttle + analog drift), **shove** (the juke — a side
bump that hits vessels and balls alike), **make balls out of crystal energy**, and **place
switches** — curved directional rings that both deflect balls and pay energy when a ball threads
them. The economy closes on itself: crystals make balls, balls through switches make energy,
energy makes balls.

- Class: `VesselClassType.Scarab = 12` (next free ID; highest today is `Sparrow = 11`,
  `Assets/_Scripts/Data/Enums/VesselClassType.cs`).
- Prefab: `Assets/_Prefabs/Spacevessels/Scarab.prefab` (name must equal the enum member —
  auditors and `ElementalAbilityMapSO.LoadFor` key off it).

---

## 1. The quadrality — four uses, one design

The Scarab is designed against **four simultaneous constraints**, and the design notes are
explicit that this is the method, not a nice-to-have: a mechanic earns its place by paying off in
all four lanes, and *each use case highlights why the others are more fun*. Constraint-based
design of this shape produces a cohesive, mutually reinforcing kit rather than a vessel that is
compromised everywhere.

| Lane | What the Scarab is there |
|---|---|
| **Minigame** (Astro League) | The striker: generate a ball, drive it, thread it through the enemy net; place switches to farm energy and to bat loose balls off your own goal-line |
| **Esport play** | The legibility constraint. Every verb must be readable by a spectator and masterable: analog throttle and drift give a continuous skill ceiling; the juke is a read; switch placement is the strategy layer |
| **Free space toy** (Menu_Main freestyle) | A self-contained loop with no score and no end condition: make balls, place rings, punt balls through them. The ball/switch pair IS a toy — see §9.2 |
| **HyperSea citizen** | An ordinary vessel anywhere: it lays trail, skims, collects crystals, fights, and its balls interact with prisms and the food web by the platform's own rules |

**Consequence — the Scarab is NOT mode-locked.** The first pass proposed an Astro-League-only
vessel; the notes overrule that. It ships into the hangar, the vessel-changer toy, and the arcade
cards like any other hull. Astro League is where it is *tuned*, not where it is *fenced*.

The chaos this produces is a deliberate lane choice: multiple simultaneous balls make the mode a
**party game**, not a competitive esport. The esport lens is a constraint on legibility, not a
mandate for determinism.

---

## 2. Kit summary

| Control | Verb | One line |
|---|---|---|
| **Left stick** | Pitch / yaw | Single-stick flight (Sparrow/Serpent family) |
| **RT (analog)** | **Throttle** | Continuous analog *acceleration* — not a target-speed dial. The fleet's first |
| **LT (analog)** | **Drift** | Analog heading/course decoupling (the Squirrel's exact `singleTriggerDrift` scheme) |
| **Right stick (to perimeter)** | **Juke** | Sparrow-style side bump: a lateral displacement that shoves enemy vessels and strikes balls |
| **A button** | **Switch** | Places a curved directional ring: deflects balls, pays energy when one threads it, then breaks |
| **Crystal contact at full energy** | **Ball** | The crystal materialises into a ball carrying your velocity — no button, an aimed act |

> **RECUT 2026-10-29 (Garrett).** The four mapped abilities are now **Shove · Switch · Nucleus
> Seeding · Throttle** (§7): Charge scales the shove's DEBUFF and its L5 Backdraft adds the pull,
> Mass 5 Sun Cores raises the dais's super-shielded suns, Space is the balls seeded on the nucleus
> (L5 Core Breaker: they break super-shielded prisms), and Snap Dash is 5x stronger on a 5 s
> cooldown. The ball forge is the Scarab's **omni-crystal** ability, and drift shows as a core card
> beside the row, as the Squirrel's does (§12). The text below is the earlier kit, kept for history;
> "cavitation" is a retired Mantis name and survives only in class names.

Four element-mapped abilities — **Ball · Switch · Juke · Throttle** — plus drift as base kit (the
Sparrow's strafing roll is the precedent for an unmapped base verb). Map in §7. There is no fifth
button: a held modifier over the hull was built twice, on the drift and then on `Button2Action`,
and cut both times (§3.8, §4.7). The juke's cavitation plate always claims its own mirror image, so a committed dash breaks mass
behind the pilot as well as ahead and drags it forward through them (§3.9).

---

## 3. Control model

### 3.0 The hull, and the camera behind it

**A real FBX since 2026-10-18** (`Assets/_Models/Vessel Models/Scarab.fbx`, built by `/vessel-model`
from `Tools/Build/vessel_model/specs/scarab.py`; `build.py scarab --check` is its drift gate; sheet
`Docs/VesselModels/sheets/scarab_after.jpg`). It replaced the procedural placeholder described
below, which the owner had accepted only as a placeholder ("more like a low poly scarab than a space
ship", 2026-09-01) and then judged, with every C# runtime hull, "terrible even as placeholders"
(2026-10-17). Like the Butterfly it has no artist file behind it; it is built to the fleet
convention for a new vessel and to the fleet's look (dark gunmetal armour, domain plates and trim
lines, cyan glass, lime engine glows; since 2026-10-18 the engine slot is the Fire ember of
`Docs/VesselModels/COLOR.md`, never Lime, which is the call-to-action colour):

| | |
|---|---|
| Nodes | mesh `mesh`, armature `rig`, root bone `hull`, preset `zup` (Blender: nose -Y, up +Z, +X = the pilot's left) |
| Bones | each head on the placeholder's pivot (`ScarabHullForm.Generate` at the prefab's settings, run offline through `Tools/Build/scarab_icon_harness`), Blender frame: `wing.L` / `wing.R` (the elytra) (0, 0.409, -0.695), the centreline hinge; `horn` (0, -3.191, -0.180); `antenna.L/.R` (±1.134, -3.109, -0.367); `leg.1.L/.R` (aft) (±3.338, 2.700, -1.016), `leg.2.*` (±3.434, 0.900, -1.055), `leg.3.*` (fore) (±2.659, -1.391, -0.979); plus `jet.L/.R` (±1.2, 3.55, -0.5) and their `.mouth` children at the nozzle lips (±1.2, 4.62, -0.5), the FX mounts of FLEET_CONVENTION rule 2.5 (no `VesselJet` is wired to them yet) |
| Size | span 9.65 / length 10.38 / height 4.06 against the placeholder's 9.79 / 10.30 / 4.12 (-1.4 / +0.7 / -1.5%); circumscribing radius 6.27 against 6.40 (-2%), so the occlusion corridor, the speed-tunnel camera and the r 4.5 hull trigger keep the sizes they were tuned to |
| Slots | `Domain` (the cases' crown plates and skirt trims, the collar's plates and flank trims, the sensor fans, the knee barrels, the lance's collars, the nozzle lips, the prow's edge: 8% of the surface, inside the artist hulls' 6-29% band), `Body`, `Window` (the canopy visor and the sensor eyes), `Engine` (the twin mouths, the flank and dorsal vents, the cases' tail lights, the lance's emitter) |
| Morphs | Charge 5.4% (the prow's teeth run out, the cases' rims flare into armour, the lance's emitter swells), Mass 4.5% (the shells dome up, the core and collar fatten, every limb rides out with its socket), Space 7.5% (the lance, the masts and the struts reach along their own axes), Time 6.8% (the cases sweep back and taper to a sharper stern, the masts rake back) of the diagonal. The nozzles never move (their `.mouth` lips are pinned) |
| Takes | none drive it: `ScarabAnimation` springs the bones in code. `flare`, `hang`, `tuck`, `aim` are documentation poses for the sheet and the studio, authored with `ScarabAnimation`'s own signs and proven by `pose_expect` |
| Budget | 13,928 triangles, 7,148 vertices, 16 bones |

**Clade to ship, part by part:** the elytra are two hinged armour shells, cut in facets (not a smooth
dome), each carrying a long domain plate on its crown cut by two sunken transverse panel gaps, a
domain trim along its skirt and a lime running light at its tail; they hinge open at the centreline
over a dark spine rail to show the engine core. The pronotum is the forward armour collar: two
domain plates either side of a dark keel, flank trims and a sunken cyan canopy visor on its brow. The
toothed clypeus is the dozer prow, a flat ram blade with six teeth (the sacred scarab's six) and a
domain edge trim: the bumper that shoves balls and pilots. The horn is the forge lance, a faceted
spar with two domain collars and a lime emitter tip. The eyes are cyan sensor domes in dark socket
rings under the collar's margin. The lamellate antennae are sensor masts, each topped by a
three-blade domain sensor fan facing astern. The legs are six landing struts / manipulator arms: a
socket ball on a hip housing, a femur strut, a domain hinge barrel at the knee, a piston tibia and a
clawed foot pad, the fore pair carrying a scarab's three digging teeth. The abdomen under the cases
is the engine core: a flat ventral keel plate, lime vent slits along each flank and down its back
(seen when the cases open), and twin engine nacelles at the stern under the cases' tails, which is
what the 50 u chase camera looks at.

**Integration is by NAME, not by fileID** (an FBX's sub-object fileIDs cannot be derived offline):
the prefab's `ScarabHull` holds the model instance in place of the placeholder's MeshFilter /
MeshRenderer / `ScarabHullBuilder`. `ScarabAnimation` resolves `wing.L`, `horn`, `antenna.L`,
`leg.1.L` … (the placeholder's `elytron.l`, `leg.l1` … still resolve, so either hull works), finds
the SkinnedMeshRenderer (`updateWhenOffscreen`, since the springs swing the cases past the bind
bounds), flares it through the same per-material-index property blocks, and composes every spring
in the HULL frame (`ScarabHull`, which the juke's roll spins) onto the rest captured there, then
carries it into the bone's parent space: identical to the old parent-space Euler on the procedural
parts, and what keeps a pitch a pitch on bones whose parents point wherever the rig points. The
element morphs are the model's blend shapes, driven by `VesselAnimation` by name; the builder's
`IProceduralElementMorphSource` duty ended with it. `VesselCustomization` resolves `ScarabHull`
(no Renderer) to the model's SkinnedMeshRenderer and paints by material identity
(`_domainReplacesMaterials` = the Domain material).

**The wrapped Sparrow is gone from the prefab.** It was kept only because the hull trigger sphere
(r 4.5) and the `ImpactCollider` lived on its root and repointing the instance would have dangled
them; both moved onto `ScarabHull` (same layer 8, same identity frame, same radius;
`verify_scarab_cavitation_plate.py` still finds the hull sphere). Its other stripped references
(the skinned renderer, a bone, the disabled Animator) were referenced by nothing. With it went the
last Sparrow blend shapes the morph audit had to mark INERT and the Sparrow mesh the toy and codex
harvesters had to be told to skip.

**What changed nowhere else:** the spring tuning, the amplitudes and every sign in `ScarabAnimation`
are as they were (the doc poses were authored to them). The model's child GameObjects sit on the
Default layer, like the Butterfly's (the procedural parts sat on Ships; only colliders read that
layer, and the colliders stayed on Ships).

**The procedural placeholder** is kept in the tree until the owner accepts the model, then retired
(`ScarabHullForm.cs`, `ScarabHullBuilder.cs` (no longer on the prefab), `ScarabHullFormTests`,
`ScarabHullMorphTests`, `Tools/Build/scarab_icon_harness/`). `render_scarab_card_icons.py` was retired
2026-10-18: the card images are rendered from the model by `Tools/Build/vessel_model/render_cards.py Scarab`. Its record follows, kept because its reasoning (spring puppetry, the
morph meanings, the NaN and Core-offset lessons) still holds.

#### The procedural placeholder (2026-08-15 to 2026-10-18)

> ⚠ **DESIGN STATUS (2026-09-01, Garrett, on the shipped procedural hull): "it looks more like a
> low poly scarab than a space ship with independent floating parts, but it is a good
> placeholder."** Accepted as a placeholder; the silhouette is NOT the target. The gap is not
> polish — it is a category error in the form: this hull is a *contiguous creature body* (a
> closed carapace with limbs attached to it), and the vessel wants to read as a *machine*, a set
> of **independent floating parts** held in formation rather than a solid shell. See §15.17 for
> the direction and what the current architecture already gives it for free. Everything §3.0.1
> (spring puppetry), §3.0.2 (elemental morphs) and §3.0.3 describe is form-agnostic and survives
> the re-form: they key off part NAMES and a pure Settings→geometry function, so a new silhouette
> is a `ScarabHullForm` change, not an animation or morph change.

**The model is the Scarab's own.** It shipped instancing `SparrowModel1.fbx` and was
indistinguishable from the Sparrow in flight. `ScarabHullBuilder` (on the `ScarabHull` child of
the vessel prefab) now generates the ship procedurally — the beetle silhouette, which nothing
else in the fleet shares:

| part | submesh | what it is |
|---|---|---|
| Carapace | **1 — domain** | Two wing cases split by a real seam groove, ribbed with four longitudinal striae, widest behind the middle |
| Pronotum | **1 — domain** | The thorax shield ahead of the wing cases, standing 9% proud of the shell profile so there is a visible step where the elytra begin |
| Horn | **1 — domain** | The clypeal spike, swept up and forward, finishing **above** the dome. The single most identifying feature |
| Clypeus | 0 — chassis | The flat shovel a scarab pushes with — a solid wedge, tilted nose-down |
| Belly | 0 — chassis | Shallow keel, deepest on the centreline |
| Abdomen | 0 — chassis | The soft body UNDER the wing cases — a low dome at a fraction of the shell profile. Without it every open-elytra pose (turn flare, juke splay) shows straight through the ship, and the beetle reads as a hollow shell prop |
| Legs | 0 — chassis | Six **jointed** legs, three a side: femur out to a knee, tibia down and back to the foot |
| Antennae | shafts 0, clubs **1** | Two lamellate-club antennae off the clypeus sides, swept up and BACK so the three-plate clubs break the dome's silhouette from the chase camera astern — the hull's dedicated secondary-motion showcase. The clubs ride the domain submesh so the fan glows the pilot's team |

1,734 vertices / 3,019 triangles, built once at `Awake`. The two-submesh split is the fleet's
material contract, not decoration: `ShipHelper.ApplyShipMaterial` paints a MeshRenderer hull on
**slot 1**, so the carapace, pronotum and horn have to be submesh 1 or the domain colour lands on
the underside. Proportions are authored (`length` 9 × `width` 7.4 × dome 2.15) and the mesh is
FITTED to them after assembly — the clypeus and horn are otherwise purely additive and the vessel
comes out ~40% longer than authored, which is not cosmetic: the occlusion corridor and the
speed-tunnel camera both size themselves off the hull's circumscribing radius (7.82 as shipped).

**The fit measures the CARAPACE only.** Measuring every part instead let the legs and horn drive
the divisor: the body was scaled to ~70% of its authored size while the appendages kept their
reach, so the finished hull was *wider across the legs than across the shell* (12.24 vs 7.40) and
read as a lump with a spider on it. Carapace-only measurement makes `width`/`length` mean the body
and lets appendages extend past it, which is what those tooltips have always claimed.

**Every profile function clamps before `Pow`.** In float32 `Sin(PI)` is ≈ `-8.74e-8` — *negative* —
and `Pow(negative, fractional)` is NaN. One unclamped height profile put a NaN Y on every vertex at
t = 1, which Unity surfaced as a rejected `localPosition` assignment on the horn
(`{0.000000, NaN, 2.616583}`) and `abnormal mesh bounds ... -nan(ind)` on three meshes — and which
froze the puppetry, because a renderer with invalid bounds stops updating. The sibling width
profile escaped only because its `Max` clamp happened to sit in the same place. This is also a
lesson about verification: a Python re-implementation of the profile *silently clamped where the
C# did not*, so the numbers said the mesh was fine. The validator now compiles and runs the
**shipped C# file itself** against a faithful `Mathf`/`Vector3` stub
(`scratchpad/hull2`) and checks NaN, degenerate triangles, index ranges and finished extents.

Two other defects the same pass removed: the clypeus was one quad emitted **twice with opposite
winding on the same four vertices**, which makes `RecalculateNormals` average `+n` and `-n` to zero
at every corner and renders the head as a black smear (anything double-sided needs its own
vertices, or it needs thickness — this now has thickness); and the horn's rings ran to a zero
radius, collapsing `hornSides` quads onto a single point, so the tip is now a proper apex fan.

**Why procedural rather than a different FBX.** The model hangs off the vessel as a
`PrefabInstance` of the Sparrow FBX carrying ~40 per-child modifications plus stripped references
from the vessel root — the hull GameObject that owns the vessel's hull SphereCollider and ImpactCollider,
the Animator, several transforms. Repointing that instance's guid at another FBX dangles every one
of them (the failure `Docs/GAMECANVAS.md` records for hard-copied prefabs). So the legacy instance
stays with its colliders and rig wiring intact and only its **renderers** are switched off;
`ScarabHullBuilder` draws the ship. Disabled renderers are also excluded from the corridor's hull
measurement, so the corridor re-sizes to the new hull with nothing authored. When real Scarab art
lands it replaces the builder, not the scaffolding.

**The hull is PUPPETEERED, not a single mesh.** A vessel that does not move its own parts reads as
a prop being slid around, however good the flight model under it is. The builder therefore emits
**13 parts** — `Core` (on the builder's own renderer, because that is what
`VesselCustomization._shipGeometries` paints), `elytron.l` / `elytron.r`, `pronotum`, `horn`,
`leg.{l,r}{1..3}` and `antenna.{l,r}` — each pivoted where it should hinge: the wing cases at the
centreline, the horn at the head, each leg at its socket, each antenna at its clypeus socket.
`ScarabAnimation` resolves them BY NAME and drives them through per-channel springs (§3.0.1). Real
art can replace the procedural hull without touching the animation, as long as it names its pieces
the same way.

**Amplitudes are fleet-scale on purpose.** The first cut swung its parts 14–26°, which is invisible
at chase-camera distance and read as *no puppeteering at all*. `RhinoAnimation` is the calibration:
it swings wings and engines through `yawAnimationScaler = 80` degrees and the fuselage through 25.
Vessel puppetry in this game is a big, legible gesture — if you cannot see it from the chase camera
it is not doing its job. The Scarab is authored at elytra 40° (+14° cruise, +16° throttle sweep),
legs 42° down / 30° up, horn 34°.

⚠ **That retune HALF-LANDED, and this doc lied about it for two weeks.** The recalibration commit
updated the C# field initializers and this section — and not the prefab, which still serialized the
first cut's `elytraFlare: 26 / elytraCruiseFlare: 8 / hornScaler: 14` (serialized values beat field
initializers, the standing platform trap), plus a dead `legSplay` key from before the signed-arc
rename and the whole first-cut HULL parameter set (7.2-wide balloon dome, 0.34/0.95 stub horn,
0.52 spider legs — 1,181 verts against the documented 1,402). So the game ran the "invisible"
amplitudes this section claims were fixed. The scarab-polish branch reconciled the prefab to the
authored set (proven by running the shipped C# offline: the landed values reproduce the documented
1,402 verts / 2,459 tris exactly) and serialized EVERY tunable explicitly so a future C# retune
fails loud in field-parity instead of silently not landing. None of these numbers has yet been
judged on screen — they are *authored, unverified in editor*, and the checklist entry sends a pilot
to confirm they read at the 50 u chase camera.

A related mistake worth not repeating: the legs originally rotated *toward* their rest pose as
speed rose, and their rest pose is the one the mesh was built in — out and down. A one-sided
"splay toward rest" can therefore only ever reach a pose that is neither gear-down nor tucked. The
arc has to be **signed** through rest for the two ends to read as two states.

The Scarab shipped carrying `MantaAnimationContoller` from its Sparrow clone — resolving
Manta/Sparrow bone names, i.e. puppeteering the inherited FBX whose renderers this component
disables. It was animating an invisible ship while the visible one sat rigid.

Runtime parts cannot be in the serialized `_shipGeometries` list, so they mirror the core's
materials instead (`PropagateMaterials`, one reference compare per frame) — which also means they
share its material instance rather than minting one each. That watch is a poll on purpose: the
domain material is swapped at spawn AND on any later domain change, and neither raises an event
this component could bind to.

**The dash's 360° roll spins the visible hull.** `ScarabJukeController.rollVisualTarget` is wired
to `ScarabHull`. Left unwired it resolves to the first `Animator` among the children — the
inherited FBX model — so the roll played on geometry that is no longer drawn.

**Camera.** `ScarabCameraSettingsSO.followOffset` is `{0, 0, -50}` — directly behind the vessel,
like every other vessel in the fleet. It was cloned from the Sparrow, which is the *only* vessel
carrying a vertical offset (`y: 10`); that lift was never intended here.

### 3.0.1 Spring puppetry — one writer per part, and where every signal comes from

The scarab-polish branch replaced the fleet's `Lerp(current, target, k·dt)` idiom with
**`AngularSpring`** — an exact closed-form damped-harmonic step (never Euler): unconditionally
stable through any dt, frame-rate independent by construction (stepping 1 s in one call or 240
lands on the same state — `AngularSpringTests` pins the semigroup property), and
velocity-continuous, so an event can KICK a channel with `AddImpulse` and the motion peaks
immediately then settles through the same spring instead of fighting an easing. The damping ratio
is the personality dial: ζ 1 = critically damped (fast, no overshoot), ζ 0.6 = a visible settle
(~8–16% overshoot), ζ 0.4 = one or two honest oscillations. **ζ 0.8 was measured and rejected —
1.5% overshoot reads as nothing at 50 u.**

**One pose pipeline.** `PerformShipPuppetry` and the base's `Idle()` branch both route into
`DrivePose` — the base implementation of Idle is a SECOND writer lerping parts to rest, and two
writers on one channel is the recorded fleet bug class. Every contributor (flight pose, drift
language, event flourish, idle life) SUMS into one target per channel per frame, upstream of the
spring; `StepPart` is the single `localRotation` writer.

**Channel ownership (nothing has two writers):**

| channel | writer | signal |
|---|---|---|
| part `localRotation` | `ScarabAnimation.StepPart` (springs) | flight pose + drift + flourish + idle, summed |
| part `localPosition` | `ScarabHullBuilder.ApplyElementMorphWeights` | blended morph pivot (§3.0.2) |
| part mesh verts/normals | `ScarabHullBuilder.ApplyElementMorphWeights` | blended morph deltas (§3.0.2) |
| root roll (juke) | `ScarabJukeController.RollRoutine` | `BankIntoTurnSuppressed` held for the roll, smoothstep-delta applied |
| hull `_ColorMultiplier` | `ScarabAnimation.ApplyFlare` (PER-MATERIAL-INDEX MPB get-modify-set — Unity gives a per-index block precedence over the renderer-wide one, and the vision band stamps every submesh per-index, so a renderer-wide write never reaches the screen) | `Flare*` overrides — quantized to 1/64 steps (the velocity-modifier envelope feeds a continuously-decaying value per frame), material counts cached at collect (the `sharedMaterials` getter allocates), re-asserted every 30 frames while a caller is live (EchoSight restores this same float to the MATERIAL's rest and cannot know about a flare in progress — a pure cache early-out left the boost flare dead after a mid-flare sight release). Accepted limitation: while a flare VARIES and a local Echo Sight marks this hull in the same frames, the two writers alternate — two live writers of one scalar cannot both win. Restore is writing 1, never `SetPropertyBlock(null)` |

**Signals are the vessel's real ones, not the dispatch args.** The base passes one-thumb hulls
`(pitch, yaw, 0, 0)`, so the old throttle arg was dead (D-2). v2 reads: `RightTriggerAnalog` for
throttle (autopilot = fully held, mirroring the transformer's rule so AI wing cases ride swept);
`speed01` normalized against the transformer's LIVE `CurrentTopSpeed` (`ThrottleCeiling()`, so
Time levels don't pin the legs tucked); **slip** — `SignedAngle(forward, Course, up)` — for the
drift language, which is derived geometry and therefore identical on every peer with no flag
replication; `VelocityShift` jumps for the owner-local shove kick; and
`ScarabJukeController.OnJukeRollStarted` for the dash flourish, which fires on the owner AND the
cosmetic ClientRpc path, so every machine that sees the roll sees the splay (plus the FMOD whoosh
slot — shipped EMPTY per the audio convention). The owner suppresses the shove read for 0.35 s
around a juke so its flourish plays once, not twice.

⚠ **The throttle sweep also rides SPEED PRESSURE, and that is a peer-agreement rule, not feel.**
`AutoPilotEnabled` and the analog trigger are LOCAL state — an AI's autopilot flag never
replicates and a replica's trigger reads 0 — so a sweep driven by them alone split per spectator:
the host saw its AI Scarab swept while every client watched slack wing cases at full flight speed
(review finding). `throttle01 = max(trigger-or-autopilot, speed01)` makes the sweep a function of
a signal that DOES replicate, so the same hull reads the same on every machine; the side effect —
a fast coast sweeps the cases — is aerodynamically honest. The general rule: **an animation
signal a spectator must agree about has to come from replicated state or derived geometry, never
a local input read.** Back-to-back jukes had the sibling defect on the cosmetic path:
`BroadcastJukeRoll_ClientRpc` dropped any broadcast landing inside the previous roll's playback
(the owner's earliest re-fire EQUALS the roll duration, so delivery jitter drops ~half of chained
pairs), making the second dash a spin-less teleport on every peer — it now RESTARTS the cosmetic
roll, with a one-shot echo flag so a host-simulated AI's own loopback doesn't double-roll.

**Tuning (serialized on the prefab; springs are `(omega rad/s, zeta)`):**

| group | spring | targets |
|---|---|---|
| Horn | (30, 1.0) | ±34° with the RAW stick — the pilot's aim instrument: fast, critical, never a wobble; easing + spring would be two low-pass filters on it |
| Elytra | (20, 0.95) | 40° flare at full stick (outside of the turn opens further) + 14° cruise + 16° throttle sweep + 24° outside-case air-brake in a full drift + juke kick 320°/s |
| Legs | (12, 0.6) | signed 42° hang ↔ −30° tuck through rest, 26° row with pitch, 22° paddle into the slide, juke kick 260°/s |
| Antennae | (22, 0.4) | ±16° stick + idle scan 18° — the under-damped showcase; juke kick 520°/s |
| Idle life | 0.25 Hz | legs ±10° travelling ripple, antenna scan, elytra 7° breathe — each channel on its own phase so the set never moves as one rack; fades in as `speed01` falls |
| Drift | full at 25° slip | drift pose ∝ `|slip| / driftSlipFullDegrees`, signed by slip |

### 3.0.2 Elemental hull morphs — the generated hull is an element display

> **On the model (2026-10-18)** the morphs are `Scarab.fbx`'s `Charge` / `Mass` / `Space` / `Time`
> blend shapes, driven by `VesselAnimation` like every blend-shape vessel; the procedural path below
> (and the builder's rows in §3.0.1's channel table) runs only if the placeholder builder is put back.

The fleet's morph contract (CLAUDE.md "Elemental Hull Morphs") assumes FBX blend shapes; the
Scarab's hull is a pure function, so its morphs are **the four element extremes of that same
function**. `ScarabHullForm.ApplyElementExtreme` is the one code-owned table:

| element | convention | extreme (level 10) |
|---|---|---|
| Charge | threat/energy | pronotum keel crest (0.34 × dome) + serrated wing-case rims (6 teeth, 0.12 × half-width) — the silhouette grows armour |
| Mass | size/volume | dome ×1.25, belly ×1.30, width ×1.08 — sockets and pivots ride the authored-extents fit |
| Space | reach/presence | horn 0.42 → 0.62 of hull length, sweep 1.25 → 1.45 rad — the identity feature reaches further. Touches ONLY the horn (asserted): the horn sits outside the carapace fit, so the growth reads as reach, not the whole ship changing |
| Time | rate/mobility | tail pinch (`ShellTailPinch` 0.10 → **0.04** — LOWER is narrower: the value is where the profile arch starts being sampled, so lowering it toward the arch's endpoint tapers the stern −32%, while the first cut's 0.16 walked it toward the arch's PEAK and *widened* it 20%; caught in review, now pinned by `TimeExtremeNarrowsTheStern`) + leg sockets 0.06 aft / 0.10 inboard — a sprinter's stance |

`BakeMorphSet` builds base + 4 extremes at `Rebuild` (three extra Generate calls at build time,
nothing per frame), asserts topology per part (a float channel that flips a feature gate THROWS
instead of corrupting the blend), and bakes per-part vertex/normal deltas in the part's local
frame plus pivot deltas in hull frame. Blending is multilinear, so a corner weight reconstructs
its extreme EXACTLY (test-pinned at 0 error) and per-vertex interval sums give mesh bounds that
contain the entire 16-corner weight lattice — bounds are pinned once at emit and every animated
write passes `MeshUpdateFlags.DontRecalculateBounds`.

Split of responsibilities: the BUILDER owns geometry (`ApplyElementMorphWeights` — verts,
renormalized normals, pivots onto `localPosition`; idempotent when no weight moved), the
ANIMATION owns time and feel — the same `VesselElementalMorphConfigSO` duration/ease/[0,10] band
as every blend-shape vessel, instant seed at spawn, kill-and-retween per element, and the push
happens in `LateUpdate` AFTER the base's shape-key write. The morph channels' defaults are
bit-exact no-ops (the base build is byte-identical to the pre-morph dump; `ScarabHullMorphTests`
holds all of the above).

**Honesty, twice.** (1) The Scarab wraps the Sparrow FBX renderers-off, and the Sparrow ships
element blend shapes — so the base morph system drives shapes on a HIDDEN model and the fleet
audit would count the Scarab morph-complete via geometry nobody can see.
`IProceduralElementMorphSource` (implemented by the builder) is the auditor's honesty surface:
procedural coverage counts, and shapes under the declared hidden legacy root report as **INERT**.
(2) Element levels do not replicate (the Echo Sight record), and every machine's `ResourceSystem`
simulates its own vessel — so like every blend-shape vessel in the fleet, the morph is an
**owner-read display**: your hull shows YOUR levels; a remote replica's hull shows the levels its
observer's simulation holds for it. That is the fleet's shipped behaviour, stated rather than
hidden; replicating levels for display is a fleet-wide follow-up, not a Scarab one.

### 3.0.3 The Core offset — a defect the offline renders were structurally blind to

The emitter subtracts each part's pivot from its mesh and restores it as the child's
`localPosition` — and part 0 (Core) lives on the builder's OWN GameObject, whose transform
belongs to the prefab author, so its subtraction was never restored. `FitToAuthoredExtents`
centres the hull, so Core's "pivot zero" comes back as minus the carapace centre
`(0, −0.695, −0.409)`, and the belly, clypeus and abdomen drew **0.70 u above / 0.41 u ahead** of
the shell in the assembled frame for the hull's whole life. Every offline render composites
HULL-SPACE verts — the design frame, where everything is correct — so the render harness could
never see it; only assembling the parts the way `EmitParts` actually does surfaces it. The Core
now emits in hull frame outright (and its morph blend folds the blended pivot back into the
verts, since it cannot re-seat its own transform). *The general lesson: a verification harness
that reconstructs the design instead of replaying the emitter validates the design, not the
ship.*

### 3.1 Input plumbing (ground truth the scheme rides on)

The gamepad naming trap first: on gamepad, `InputEvents.LeftStickAction (2)` / `RightStickAction
(1)` are raised by the **triggers** (LT/RT edge events at `TriggerDeadzone = 0.05f`), not the
sticks — the names come from the touch scheme (`Assets/_Scripts/Controller/IO/GamepadInputStrategy.cs`).
The analog values publish continuously as `InputStatus.LeftTriggerAnalog` / `RightTriggerAnalog`
(owner-write NetworkVariables — readable on remote peers). The A button (`buttonSouth`) raises
`InputEvents.Button1Action (6)` (GamepadInputStrategy.cs:57-61; `InputHintBindingMap` agrees:
`PadButtonSouth → Button1Action`; the enum-file comments saying Button1 = X are stale — code
wins. On desktop the raise site is the live `KeyboardInputStrategy` — the stray file at `Assets/`
root, **Space** key; `Controller/IO/KeyboardMouseInputStrategy.cs` is dead code no strategy
selector instantiates, a known audit trap).

**No dedicated InputEvent exists for right-stick deflection** — stick direction is polled state
only, which is exactly how the Sparrow's `BarrelRollController` consumes it. (The derived
straight-line gestures `FullSpeedStraightAction (0)` / `MinimumSpeedStraightAction (5)` do fold
right-stick components into their `XDiff`/`XSum` math — the Scarab leaves both unbound, so a
stick pinned at the perimeter for a juke perturbs nothing.)

| Physical control | Plumbing | Scarab binding |
|---|---|---|
| Left stick | `EasedLeftJoystickPosition` | Pitch/yaw via the transformer (§3.5) |
| RT | `InputStatus.RightTriggerAnalog` + `RightStickAction (1)` edges | Throttle integrated per-frame by `ScarabVesselTransformer` (§3.2); the **edges are the double-tap detector** for the Time-5 dash (§3.6) |
| LT | `InputStatus.LeftTriggerAnalog` + `LeftStickAction (2)` edges | `LeftStickAction (2)` → `[ScarabSharpDriftAction, ScarabDriftAction, DriftTrailAction]` — the Squirrel stack |
| Right stick | `RightNormalizedJoystickPosition` (polled) | `ScarabJukeController` (§3.4) |
| A (`buttonSouth`) / Space | `Button1Action (6)` | `PlaceSwitchAction` (§5) |
| RB | raises `FlipAction` + feeds binary `InputStatus.Throttle` | unbound (RB's `Throttle` feed is ignored on a pad — §3.2; `Throttle` is read only on touch, §3.11) |
| B / X / Y, LB, D-pad | `Button2Action` / `Button3Action` / — | unbound |

Combo events (`OnlyLeftStickAction (12)` / `OnlyRightStickAction (11)` / `BothSticksAction (13)`)
fire constantly under a two-analog-trigger scheme — all three stay unbound on gamepad. Touch: the
prefab carries no touch overrides, and since 2026-10-21 the Scarab's phone controls are on-screen
buttons that raise the shared events above (the Switch card raises `Button1Action`, a Drift button
`LeftStickAction`) plus a throttle slider writing `InputStatus.Throttle` — §3.11. *(Superseded: this
paragraph used to say touch had no raise site for `Button1Action`; the ability cards became buttons
in 9718a382, `AbilityCardPress`.)*

### 3.2 Throttle — continuous analog acceleration (a different model from the fleet)

> **Since 2026-12-31 this is the "Unity Today" style only. RT rolls the hull: §3.12.**

Every shipped vessel computes a **target speed** and eases toward it
(`ComputeThrottleTarget()` → `AdvanceSpeed()`, exponential `Mathf.Lerp(speed, target, 1.5f·dt)`).
The notes ask for something else: *continuous analog acceleration with no hard speed cap
initially*. That is an **integrator**, not a dial — hold the trigger and you keep gaining speed;
the trigger's depth is how hard you push, not how fast you end up.

> **SHIPPED SHAPE (2026-08-15) — this section's original claim is superseded.** It said
> `ScarabVesselTransformer : SingleStickVesselTransformer`. It does **not**: it extends
> `VesselTransformer` directly, because the single-stick subclass writes `Course = forward` every
> frame and drops the drift-course blend, so a vessel running it cannot drift at all. The Scarab
> re-implements the three small single-stick rotation overrides itself and keeps the base drift
> machinery. Further, the velocity-vector flight model this vessel introduced has since been
> **lifted into the base transformer** (`vectorFlightModel`, `SQUIRREL_DRIFT.md` §3) and is shared
> with the Squirrel and Dolphin; `ScarabVesselTransformer` is now a ~50-line **acceleration
> policy** — `ComputeNoseAcceleration` + `ShapeSpeed` — and owns no flight model, no `MoveShip`,
> and no velocity state of its own.

**`ScarabVesselTransformer : VesselTransformer`** — re-implements left-stick-only pitch/yaw/roll
(`EasedLeftJoystickPosition`; the Sparrow/Serpent/Grizzly pattern) and replaces the target model
with an integrator:

```
ComputeNoseAcceleration(dt) = RightTriggerAnalog × accelerationPerSecond × dt   // push, ALONG THE NOSE
ShapeSpeed(s, dt)           = trigger released ? s − coastDragPerSecond × dt : s
                              then Clamp(s, MinimumSpeed, TopSpeed)
TopSpeed                    = baseTopSpeed × ThrottleScalerMultiplier.EvaluateLive(status)  // ← Time
```

The base model does the rest: grip, the Course/Speed publish, the modifier channels, integration,
and re-seeding from external `speed`/`Course` writes.

Notes and consequences, all of which are design decisions worth marking up:

- **Momentum is the feel.** A long coast (low `coastDragPerSecond`) is what makes the vessel read
  as a *thing with mass* rolling around an arena — the Rocket League register — and it is what
  makes drift meaningful, since a decoupled course only matters when you carry speed through it.
- **"No hard speed cap initially" is a genuine ambiguity** (§15): does the ceiling not exist at
  element level 0 (uncapped ramp, Time raising a *soft* limit), or does it exist and Time raise
  it? Recommended reading: the ceiling always exists and Time raises it, because a truly uncapped
  vessel breaks three things that are already shipped and measured — the **speed tunnel
  saturates** at `maxEffectSpeed 280` (so past ~280 the optics stop conveying speed at all), the
  **ball caps at 300** (`AstroLeagueSettings.maxSpeed`, so above that you can never impart your
  own velocity to a ball), and the **arena is only 400–540u long** (so at 300 u/s you cross the
  entire pitch in under two seconds and every touch becomes a coin flip). A ceiling in the
  200–260 band keeps the vessel the fastest thing on the pitch while leaving all three intact.
- The analog read is per-frame in the transformer (the `ShieldSwipeActionExecutor` /
  `MantaAnalogTurnBoostExecutor` precedent: continuous behaviours poll `InputStatus`, they do not
  ride events). `InputStatus.Throttle` — the binary right-**bumper** feed ("this is just the boost
  button", GamepadInputStrategy.cs:47) — is ignored on every device but touch; repointing it would
  be a global input change affecting every vessel. **On touch** it is the throttle: no touch
  strategy writes it, and the phone HUD's set-and-hold slider does (`ScarabVesselTransformer.PilotThrottle01`, §3.11).
- `ThrottleScalerMultiplier` is the **existing** `ElementalFloat` on `VesselTransformer` (the
  Squirrel ships it disabled) — the Scarab enables it as its Time scaling. Double-dipping is now
  impossible by construction rather than by authoring: the map's generic per-element multiplier
  was REMOVED on 2026-09-18 (`Docs/ElementalAbilitySystem/ELEMENT_SCALING_UNIFICATION.md`), so
  there is no second channel left for `CurrentBoostAmount()` to read.
- Speed-tunnel law: nothing to author (absolute fleet-wide mapping) — the tunnel becomes the
  throttle's readout for free, crossing `minEffectSpeed 70` partway up the ramp.

### 3.3 Drift — analog, on LT

The Squirrel's scheme, zero new transformer code: prefab `singleTriggerDrift = 1` →
`GetTriggerSum()` returns `LeftTriggerAnalog × 2`, so LT's travel spans no-drift → full single →
full sharp analogically; `LeftStickAction (2)` binds `[ScarabSharpDriftAction, ScarabDriftAction,
DriftTrailAction]`. Drift decouples heading from course (`Course` slerps between
`transform.forward` and the drifted course by trigger sum) and **never touches speed** — 100%
retention. On a pitch this is the whole handling story: nose at the ball, momentum carrying you
across its path.

First-pass values *(proposal)*: single `Mult 1.4 / damping 0.5 / sfx on`, sharp `Mult 1.8 /
damping 0.25 / sfx off` (the Squirrel's shipped pair — start from proven feel).

### 3.4 The juke — `ScarabJukeController`

Modelled on the Sparrow's `BarrelRollController`
(`Assets/_Scripts/Controller/Vessel/BarrelRollController.cs`) — a plain per-frame poll, not a
`ShipActionSO` — with three differences:

1. **Right stick, not left.** Fire gate: `RightNormalizedJoystickPosition` radial magnitude ≥
   `perimeterThreshold (1) − ε` — the radially-clamped **raw** stick, deliberately not the eased
   vector (per-axis easing makes diagonal magnitudes direction-dependent; the Sparrow learned
   this). On the Scarab the right stick is otherwise unused (single-stick steering), so the juke
   collides with nothing.
2. **Uncooled (`jukeCooldownSeconds 0`).** The Sparrow arms one roll per boost press; the Scarab
   has no boost button, and the dash is deliberately **free and always available** — dodging is
   mobility and is never rationed. The knob survives (a mode could pace it) and the binary pip
   (§12) still reads `IsJukeArmed`, but at 0 it is always armed. What *is* paced is the
   cavitation blast that rides the dash, and that cooldown lives on the blast (§7, Charge). A
   cooldown on a vessel ability is input pacing, not world decay — nothing is removed from the
   world by a clock.
3. **It is an attack.** Displacement is the Sparrow's construction verbatim:
   `transformer.ModifyVelocity(dir.normalized × jukeSpeed, jukeDurationSeconds,
   ignoresTranslationRestriction: true)` — the cosine-eased impulse channel clamped at
   `velocityModifierMax 100`; direction = `ship.right × stick.x + ship.up × stick.y` projected
   onto the plane ⊥ `VesselStatus.Course`, with the same `transform.forward` and
   `ship.right × rollSign` fallbacks; a 360° smoothstep spin on the **visual child only** (the
   camera reads the root); real root bank `rootRollDegrees 15`; `BlockRotationOverride` set each
   rolling frame so bridging trail prisms lay travel-aligned, cleared when done. What is new is
   what the juke **hits**:
   - **Enemy vessels** — juking into an opponent shoves them (the Rocket League bump). ⚠ **There
     is no hull-vs-hull contact event in the platform at all** — `VesselImpactor.AcceptImpactee`
     handles prisms, crystals and skimmers, and has no vessel case. *All* vessel-on-vessel
     interaction is **skimmer-mediated**: one vessel's hull sweeping the other's skimmer volume
     runs that skimmer's `VesselSkimmerEffects` (the joust, the same-domain overtake buff, the
     elemental steal, shrink… — the SPIN that used to be in this list is removed, `Docs/
     ELEMENTAL_ECONOMY.md` §9), gated on **relative speed** and **opposing domain**,
     owner-authoritative. So the
     shove is a new `VesselSkimmerEffectsSO` in the Scarab's *skimmer* container, not its vessel
     container — and it must be a **new effect, not the joust**, for a reason that is easy to
     miss: `ModifyVelocity` displaces the vessel without touching `VesselStatus.Speed`, so a
     juking Scarab reads as *no faster than usual* and would fail the joust's
     faster-vessel-wins gate every time. The shove's own gate must read the juke state, not speed.
   - **Balls** — a ball caught by the juking hull is struck with the juke's true velocity, which
     is larger and more lateral than the vessel's flight velocity. Same caveat, different
     consumer: the ball samples striker velocity from **per-tick transform deltas** (not
     `Course * Speed`), so it sees the juke's real motion correctly with nothing to fix. This is
     how you hit a ball sideways without turning.

> **SUPERSEDED IN PART (2026-09-04) by §3.7.** The juke below is described as a single binary
> perimeter dash that always throws the plate. It is now **analog** — deflection between
> `engageThreshold` and the perimeter is a proportional nudge that neither spins, steals, nor
> blasts. The drift no longer changes any of it (§3.8); the plate the committed dash throws now
> claims its own mirror image on every firing (§3.9). Everything else in this
> section (the kinematics, the owner gate, the replication, the traps) is unchanged and still the
> record.

**RESOLVED (2026-08-15) — the juke fires a blast: `ScarabCavitationBlast`.** The original brief
asked for a short-range lateral cone of destruction; the revised notes described a bump. Garrett's
markup settled it as a **small blast** in the shape the Dolphin's AOE had *before* it was reworked
into the parametric capsule cone.

**REVISED (2026-08-19) — the blast is a SWEPT PLATE, and its size is the HULL's size.** It is a
circular disc whose face normal is the dash direction — so it lies flat **across** the vessel's
course — starting **centred on the hull** (no offset to author) and sweeping along its own normal.
The volume it leaves behind is a cylinder with flat end caps: `AOECylindricalExplosion`, the AOE
family's third shape after the sphere and the cone. The cone cannot express it — its cross-section
is proportional to axial depth, and a plate is the same width at the hull as at full reach, which
is what makes it read as a *slap* rather than a muzzle blast.

- Prefab `Assets/_Prefabs/Projectile/AOEScarabCavitation.prefab` — `AOECylindricalExplosion`,
  `proportionalDebris 1`, `debrisRestitution 1/3 × Inertia 3` (product **1.0**, so the debris
  magnitude IS the blast's own velocity — see the wavefront table below).
- **Its dimensions are a RELATIONSHIP to the ship, not a second number beside it.** The plate's
  radius is `radiusPerVesselRadius` (**10**) × the vessel's own collider radius, measured live off
  `VesselImpactor.HullColliders` at fire time, and its length is `lengthPerRadius` (**1.2**) × that
  radius. The Scarab's hull is a single **4.5**-unit sphere, so the shipped punch is **r 45, length
  54** — a broad, shallow wall of destruction sweeping off the hull, about 90% of the volume the
  original spherical blast had, redistributed into a plate. Reshape the hull collider and the blast
  follows; there is nothing left behind to drift. (`HullColliders` is the same set the shell tier
  probes with, so the skimmer — which owns its own Rigidbody — can never be mistaken for the ship.)
- **The trigger is a CIRCUMSCRIBING box, and that is not a detail.** Prisms come off the exact
  Burst sweep, but VESSEL and BALL contacts resolve through the AOE's collider, and Unity ships no
  cylinder. An inscribed *sphere* was the first shape here and it is only honest while the plate is
  at least as long as it is wide: its radius is `min(depth/2, R)`, so the moment the cylinder went
  squat (45 wide, 54 long) it capped at 27 and silently lost **40% of the plate's reach** — a ball
  plainly inside the punch the player was shown would not have launched. Between the two errors,
  over-reach is the survivable one: the box's only excess is the four corners of the square
  cross-section (27% of area, nothing further out than √2·R), against an under-reach that reads as
  the weapon being broken. **General rule: an inscribed proxy collider is an unstated assumption
  about the volume's ASPECT RATIO, and it fails silently the first time someone retunes the shape.**
- **Everything it claims leaves ALONG the sweep, at the blast's own velocity.** The Burst job hands
  back the sweep axis itself as every prism's impact direction (no per-hit normalize), and
  `CalculateImpactVector` returns that same vector at every position — so a pilot caught in the
  plate and an Astro League ball it reaches are launched the way the punch *travelled* rather than
  away from a point. The beetle's strike throws mass DOWN-RANGE.
- Fired from `ScarabJukeController.OnJukeFired(direction)`, domain-tinted from
  `IVesselStatus.AOEExplosionMaterial`.
- **`Initialize` only ARMS a blast — `Detonate()` is what runs it.** `AOEExplosion.Initialize`
  deliberately leaves the explosion at zero scale with its renderer off; `Detonate` starts
  `ExplodeAsync`. Missing that call is why the blast never worked from the day it shipped: every
  dash spawned a correctly-configured explosion that then sat inert and invisible forever, leaking
  a GameObject with it. Every other AOE call site in the codebase pairs the two.
- It **kills fauna** with no fauna-specific code: a creature dies when its body prisms are
  destroyed (platform-wide since Wildlife Liberation), and a destructive blast destroys prisms.
- It **debuffs pilots** through the explosion's container
  (`ScarabCavitationExplosionImpactorDataContainer` → `ScarabCavitationDebuffByExplosionEffect`, a
  new `VesselElementalDebuffByExplosionEffectSO`): −0.5 on **all four elements**, decaying over 4 s,
  1 s per-victim anti-spam. Elemental, because elementals are the single system that governs all
  buffing and debuffing — this is the danger-prism debuff lifted onto the explosion impactor, not a
  bespoke status. Own-domain vessels are already spared upstream by
  `ExplosionImpactor.AcceptImpactee` (`affectSelf 0`), so the effect adds no second domain gate.
- Super-shielded mass still both survives it and destroys the blast, so the Astro League edge
  lining protects itself for free.
- **CHARGE owns its cooldown** (4.25 s → 2.125 s at Charge 10 since 2026-11-19, from the Broadside judge; 2.5 s → 1.25 s before) and **CHARGE 5** makes it devastating
  (§7). The **dash itself is never gated**: `IsBlastReady` false declines the punch and lets the
  dodge through.

**Replication.** The Sparrow's roll needs none (displacement rides the owner-authoritative
NetworkTransform). The juke's *hits* are outcome-affecting, so `ScarabJukeController` is a
`NetworkBehaviour`: owner poll → execute locally (zero latency) → `NotifyJukeFired_ServerRpc(rollSign)`
→ `BroadcastJukeRoll_ClientRpc` → non-owner peers play the visual (sender-filtered). The ball
strike and the vessel shove resolve **server-side**, where the ball already lives.

**Traps this ability sits next to, recorded so nobody re-derives them.**

- **`RightStickAction` (1) and `OnlyRightStickAction` (11) are RIGHT-TRIGGER events**, not
  thumbstick events — `GamepadInputStrategy` raises both off `rightTrigger.ReadValue() >
  TriggerDeadzone`. The enum has NO member for "right thumbstick at the perimeter"; the juke polls
  `RightNormalizedJoystickPosition` directly and raises nothing. `Scarab.asset` claimed `Input: 11`
  for the Cavitation Blast, which would have taught the four-icon row that the blast is a trigger
  ability the moment that row is authored; it is now `0`, the same "no input-event binding" value
  the Space entry uses for the ball mint.
- **Blast↔ball works only because the ball is on layer 0 (Default).** Explosions (10) does NOT
  collide with Crystals (9) in `ProjectSettings/DynamicsManager.asset`. Moving the ball onto the
  Crystals layer — a natural-looking change, since it is forged from a crystal — would silently
  kill every blast→ball interaction with no error. Crystals themselves are reached instead by
  `ExplosionImpactor.SweepCrystals`'s own `Physics.OverlapSphereNonAlloc`, which the matrix does
  not gate, which is why the forge still works.
- **`ExplosionImpactor.s_crystalHits` is a shared 16-element buffer** and `OverlapSphereNonAlloc`
  truncates silently. This blast hands it the largest sphere in the game (radius ≈ 52.5 at full
  extent). Fine at Scarab Scramble's crystal counts; a mode with dense crystals would drop some.
- **The blast's debuff effect asset is SHARED with the Dolphin's cone.**
  `ScarabCavitationExplosionImpactorDataContainer` and `AOEConicExplosionImpactorDataContainer`
  both reference `ScarabCavitationDebuffByExplosionEffect`, so retuning the Scarab's blast debuff
  retunes the Dolphin's cone and therefore The Bends' scoring effect.
- **`AOEConicExplosion` still has the turn-end gap this branch fixed here.** An AOE subclass that
  overrides `Initialize` wholesale must call `SubscribeToGameEvents` itself (now `protected`),
  because `OnEnable` runs inside `Instantiate`, before any call site can inject, so `gameData` is
  null there. The cylindrical blast now does; the Dolphin's cone does not, and so keeps sweeping
  past a turn end. Left alone deliberately — it is another vessel's play-tested mode and deserves
  its own change and its own playtest.

**SHIPPED 2026-08-20 — the "owner poll" above was never actually owner-gated, and that is what
made the dash misbehave.** `InputStatus.RightNormalizedJoystickPosition` is a `NetworkVariable`
with read permission **Everyone** (`InputStatus.n_rNorm`), so every peer's copy of a Scarab could
see the owning pilot's stick. `ScarabJukeController.Update` had no ownership test, and none of the
gates above it stops a replica: `_jukeArmed` re-arms everywhere (cooldown 0), `AutoPilotEnabled` is
false on every peer for a *human* pilot (`Player.StartPlayer` only autopilots `IsInitializedAsAI`,
and returns early on network clients), and `InputStatus` is non-null on replicas. So the entire
fire path ran **N times, once per peer**:

| consequence | why it mattered |
|---|---|
| **N cavitation blasts per dash** | each peer spawned its own `AOECylindricalExplosion` and shredded its own local prism set |
| **The Astro League ball took two kicks** | the server's own replica-blast called `AstroLeagueBall.ApplyBlastServer` directly, *and* the owner's blast arrived again through `RequestBlastBall_ServerRpc` — the exact double-credit shape `Docs/…/BENDS.md` records for a replayed blast |
| **Replicas wrote velocity** | `ModifyVelocity` on a vessel they do not own, fighting the owner-authoritative NetworkTransform |
| **The ServerRpc looked redundant** | it was added so the server's replica would open `IsJukeStrikeWindowOpen`; the server was in fact already firing, which is the tell that nobody expected the replicated stick |

The fix is the one line the design always implied: `if (_status.Player is not { IsLocalPilot: true }) return;`.
**`IsLocalPilot`, never `IsOwner`** — it is the same predicate `InputController.Update` uses to
decide who may *consume* the stick, and the only one that also holds on the legacy non-networked
single-player spawn path where `IsSpawned` is false (CLAUDE.md, `IPlayer`). *A response to local
input belongs behind the same gate as the input itself.*

The 360° spin then had to be **sent** rather than left to fall out of duplicated simulation, which
is what `BroadcastJukeRoll_ClientRpc` is for: it plays the visual on the peers that did not fire,
and passes a **null transformer** into `RollRoutine` so a replica writes only the visual child's
local rotation — never the root bank, never `BlockRotationOverride`, both of which belong to the
owner. The general rule: **a replicated INPUT value makes every peer a simulator unless something
says otherwise; grep for who READS a networked input before assuming an `Update` is owner-local.**

### 3.5 Pitch/yaw on the left stick

Free with `SingleStickVesselTransformer`. Pitch/Yaw/Roll `120/120/30`, `RotationThrottleScaler 0.1`.

**Quicker nose, quicker engine (2026-12-29, beautifulb628: "less responsive, unlike the squirrel").** Pitch/Yaw 100 → **120**,
the Squirrel's own base rate, and `accelerationPerSecond` 90 → **120**. What was compared first:

| | Scarab before | Scarab now | Squirrel |
|---|---|---|---|
| Base pitch/yaw, deg/s | 100 | 120 | 120 |
| Turn rate at full speed (216 u/s), deg/s | 121.6 | 141.6 | - |
| Circle at full speed | 102 u | 87 u | 29-57 u at its 60-108 u/s |
| Standstill to full speed | 2.4 s | 1.8 s | - |

The Scarab still draws a wider circle than the Squirrel because it flies at two to three times its speed; the drift is
its answer to that and is unchanged. The camera is not the cause (both are hard-attached), and the nose lag on a gamepad
is the same on both hulls (Garrett's fleet rule), so neither was touched. Priced in `scarab_drive_sim` on the Regatta
I1-I4 courses, the change moves the Scarab's lap by less than 0.6%: a model with an AI pilot, not the game. The three
line sims (`scarab_drive_sim.py`, `scarab_nose_lead_sim.py`, `regatta_line_sim.py`) still carry 100 / 90 in their pinned
self-tests. Not flown in Unity yet; if it still feels slow, 140 is the next step (77 u circle; under 1% on I1-I4 in the same
model).

### 3.6 Time 5 — the double-tap dash

> **Under the Tumble (§3.12) the dash comes from a full wind, not a double tap.**

The Time level-5 upgrade (§7) is a **double-tap of the throttle** producing a burst/dash gap
closer. The *signal* is already in the pipeline: RT crossing `TriggerDeadzone 0.05` raises
`RightStickAction (1)` **press and release** edges, so two press edges inside
`doubleTapWindowSeconds 0.3` *(proposal)* is the gesture — using the one event the Scarab was
otherwise going to leave unbound. The *detector* is net-new: nothing in the codebase does
double-tap, multi-tap or press-timing today (verified — zero hits fleet-wide). It is a timestamp
comparison, so it is small; the only decision is where it lives. Keep it local to the Scarab's
transformer unless a second vessel wants one, in which case it belongs on the shared input
layer so every strategy inherits it. The dash itself reuses
`ModifyVelocity` along `Course` (the same impulse channel as the juke, so the 100-unit clamp and
the eased envelope are shared and already tested), gated on `IsUpgradeActive(Element.Time)` at
the moment of the second tap.

**Retuned 2026-10-29 (Garrett: "5x more significant, cooldown 5 seconds").** `ScarabVesselTransformer.dashSpeed`
went 100 → **500** and the dash raises the velocity ceiling to that speed for its own duration
(`ModifyVelocity(..., ceiling: dashSpeed)`), so the boost is not clipped back to the shared 100 u/s
clamp. A dash then waits **`snapDashCooldownSeconds 5`** (`SnapDashOffCooldown`, tested in
`ScarabKitTests`); a double-tap inside the cooldown does nothing, for the pilot and the autopilot alike.

### 3.7 The analog juke

**SHIPPED 2026-09-04.** *The stick's magnitude is the dash's magnitude.*

The juke shipped binary — the stick was at the perimeter or nothing happened — and it always threw
the cavitation plate. Both properties are correct for a dash and wrong for the last metre before a
ball, which is where this vessel's whole game is played. A pilot lining up on a resting ball had
exactly one lateral input available and it was a 45-unit wall of destruction.

**The juke is now ANALOG.** `engageThreshold` (0.35) is where a juke fires at all;
`perimeterThreshold` (1) is where it becomes **COMMITTED**. Between them the stick's radial
magnitude IS the dash's strength, and it scales the three things that make a dash a dash:

| | partial juke | committed juke |
|---|---|---|
| displacement | `jukeSpeed × deflection` | `jukeSpeed` |
| root bank | `rootRollDegrees × deflection` | `rootRollDegrees` |
| visual | a LEAN out and back (`partialLeanDegrees × deflection`, one sine lobe) | the 360° spin |
| hull flourish (`ScarabAnimation`) | scaled by strength | full |
| juke-steal window (`IsJukeStrikeWindowOpen`) | **never** | yes |
| cavitation blast | **never** | yes (mirrored about its start plane on every firing — §3.9) |

The partial's LEAN rather than a scaled spin is deliberate: a 90° spin is not a small 360° spin, it
is a thing that ends pointing the wrong way. A nudge should read as a nudge.

**ONE PUSH IS ONE GESTURE, and that is what makes the blast reliable** (`ScarabJukeGesture`, pure
and unit-tested). The first cut decided a juke's whole character on the frame the stick first
crossed `engageThreshold` — which is a question about the pilot's THUMB SPEED, not their intent. A
stick does not arrive at its destination; a push sweeps through every magnitude on the way. So a
fast flick crossed engage and the perimeter in the same frame and came out committed, while a
slower push of exactly the same distance was filed as a nudge — and the roll it started then locked
out re-entry for `jukeDurationSeconds`, so reaching the limit half a beat later did *nothing*. The
plate came out for quick hands only, which is exactly how it was reported.

A push is now tracked from the frame it passes `engageThreshold` to the frame it falls back inside
the release band (half that threshold — hysteresis, so a shaky thumb does not spend a dash per
wobble). It **BEGINS** immediately at whatever it has reached, because a dodge must never wait on
input smoothing, and it **COMMITS** whenever it reaches the limit, however long that takes: the
steal window opens, the displacement is topped up to exactly one full dash (the upgrade adds only
the remainder), the lean is replaced by the 360° spin, and the plate flies — so
"any flick that reaches the limit blasts" is true at any push speed. `PerimeterEpsilon` (0.03) is a HARDWARE margin on top, so a worn stick
that tops out a hair under full still commits; a controller that cannot quite reach 1 must not
present as a broken ability.

Two consequences worth stating. Holding the stick pinned now dashes **exactly once** — the
behaviour §14.4 always claimed and never actually had, since the old path re-fired every time the
roll ended. And one flick is at most one blast, which is what makes the plate's own cooldown the
only thing pacing it.

**THIS IS ALSO WHY THE BLAST IS NO LONGER SILENCED UNDER A HELD DRIFT.** The first cut had the
plate SHEATHE itself while the drift was fully held, so a pilot could creep up on a ball without
punching it across the court. Play-testing retired it: **the analog juke already does that job, and
does it better.** A small deflection is a nudge that fires no plate at all, available at any moment,
with no second input to hold — so the sheath was spending a whole modifier on something the stick
already said, and it cost the pilot their weapon exactly when they were closest to a target.

**And the DRIFT no longer says anything about the plate at all.** For two playtests a buried drift
INVERTED it (the plate swept backwards) and refused a partial juke on top. Both are retired with the
held-drift modifier itself: the grab moved onto its own button and was then cut outright (§3.8),
and the plate claims its own mirror image instead (§3.9). The partial-juke gate above is the blast's **only** remaining hold-back, and
that is the point — the drift is just the drift, and *"nothing interesting should be happening at
full drift"* is now a true sentence about this vessel.

**Retired with it: three readings of the trigger that each looked like a level and were not.**
`VesselTransformer.DriftHold01` — a public 0..1 accessor over `_frameTriggerSum`, the SMOOTHED
value `ApplyAnalogDrift` runs on — is **deleted** along with its `MaxDriftTriggerSum` constant: it
was left standing for one pass "for the blend that owns it", which was not true (the blend reads
the field directly), so what survived was a public surface with no consumer and a standing
invitation to gate on it again. The trap now lives on `_frameTriggerSum`'s own doc comment, where
the value actually is. `VesselTransformer.DriftTriggerHeld01`,
`ScarabJukeController.IsDriftFullyHeld`, its `n_DriftFullyHeld` NetworkVariable, and
`ScarabPhaseReversal` (with its whole file) are **deleted** — the apparatus existed to make a
threshold on a steering control behave like a button, the answer turned out to be a button, and the
mechanic that button served was then cut. The findings are kept in §3.8; the code is not.

---

### 3.8 The PHASE GRAB — RETIRED

**Shipped 2026-09-09 and CUT the same day, by design call: *"this whole ball grab idea can go
away. it doesn't need the ability at all."*** The Scarab's hull is a wall again — a strike is the
ordinary elastic bounce, and nothing about the ball changes when a button is held.

The mechanic went through four rounds, and each one produced a general trap worth more than the
feature did. **The code is deleted; these are what survive.** `ScarabPhaseReversal` and its tests,
`ScarabPhaseGrabExecutor`, `ScarabPhaseGrabActionSO`, `ScarabPhaseGrabAction.asset`, the
`InputEvents.Button2Action` binding on `Scarab.prefab`, and every reversal / pass-through /
blast-drag construct in `AstroLeagueBall` are gone; `AstroLeagueSettingsSO` lost its six phase
fields. **`R_VesselActionHandler.ReleaseHeldInputs` STAYS** — it is a platform fix that also covers
the Dolphin's Echo Sight and every future hold (see below).

1. **When successive correct fixes keep buying diminishing amounts of the same complaint, the
   defect is one layer below the one being fixed.** Rounds 1–2 rode a fully-held LEFT TRIGGER.
   Each report produced a real fix — the value was smoothed, so read the honest channel; the
   threshold had no hysteresis, so latch it; the hold never crossed the wire, so replicate it —
   and each left the same complaint one notch quieter, until the pilot named the actual problem:
   *"we don't want to couple this grab move with the drift… nothing interesting should be
   happening at full drift."* A drift is a control the pilot is STEERING with, so a threshold on
   it inherits every property of a steering input and makes "nothing may happen at full drift"
   impossible to state.
2. **A value smoothed for one consumer is not a reading of the thing it was smoothed from.**
   `VesselTransformer.DriftHold01` named itself like a trigger reading and was `_frameTriggerSum` —
   eased on any non-analog device, derived there from the drift TIER FLAGS rather than the trigger
   at all, and written only inside an `Update` that early-returns while the vessel is stationary,
   so it FREEZES rather than going stale. Its **corollary, learned one pass later:** the accessor
   was first kept "for the blend that owns it" and the blend never read it — so the retirement left
   a public 0..1 property with no consumer, which is exactly the shape a future gate reaches for.
   It is deleted and the trap moved onto `_frameTriggerSum`. *A public surface that must never be
   read is a trap generator, not a trap record.*
3. **A threshold on a held ANALOG control needs hysteresis; a threshold on a discrete act does
   not.** A bare `≥ 0.95` re-evaluated per frame dropped the modifier on every wobble of a trigger
   pressed to its stop.
4. **An edge and a level are not interchangeable across a tick.** `LeftTriggerAnalog` is
   local-only, so the server-side strike path saw 0 on every remote pilot and the modifier worked
   for the host alone. **A bound `ShipActionSO` needs none of it**: `R_VesselActionHandler` already
   round-trips every press and release through the server, so an executor runs on EVERY peer
   including the server and the server reads the flag off its own replica. Check that channel
   before building a `NetworkVariable`.
5. **A rule inherited "for free" from a shared path is only free while the new act agrees with
   what that rule was protecting.** Riding the ordinary strike path gave the reversal the touch
   ledger, the ownership rules and the cooldown pacing for nothing — and also the
   approaching-contact gate and the depenetration, both of which were protecting *the ball never
   travels through a hull*, which is precisely what a grab-and-fling has to do.
6. **A rule that reads two controls at one instant has quietly specified which hand the player
   must have.** On a pad the phase button (B) and the juke (the right stick) are the same thumb,
   so "hold phase and juke" is an input the hardware cannot perform.
7. **A fall-through is a DECISION, not a neutral outcome.** Below the reversal threshold a phased
   contact fell through to the ordinary strike, so the hull BATTED the ball — the one thing the
   held button promised could not happen — and it was guaranteed on a freshly forged ball, which
   is created at rest by design. It was justified by *"nothing happens is the one outcome a
   committed input must never produce"*, and both halves of that were wrong.
8. **A latch added to stop an involution running twice must not run out mid-transit, or it becomes
   the failure it prevents.** The pass-through cap was measured from the grab, so any overlap
   longer than it expired while the hull was still inside the ball; the next frame grabbed again,
   and the two reversals cancelled exactly.
9. **Once the control is no longer suspect, an intermittent ability is a per-contact PREDICATE
   that varies while the input does not** — so ask what the predicate reads that the pilot is not
   looking at. Round 4's two causes were the ball's SPEED and a 0.35 s clock, neither on screen.
10. **A held ability must be torn down where the vessel goes QUIET, not at the edge that would
    have ended it.** A release is an input event, so it never arrives for a vessel whose input is
    paused or that hands over to autopilot — `R_VesselActionHandler.ReleaseHeldInputs` releases
    what it holds before it unsubscribes. That fix is kept and is fleet-wide.
11. **A capability an AI acquires by accident is a design decision nobody made.** While the
    modifier rode the drift, an AI's binary drift made every bot reverse every ball it struck.

The BLAST half of the round-3 pass is **not** retired — the plate still claims its own mirror
image, always, and that is §3.9.

### 3.9 The plate claims its own MIRROR IMAGE

> **SUPERSEDED 2026-10-29.** The mirror is now the **Charge L5 upgrade, Backdraft**: at rest the shove
> is push-only (`AOEScarabCavitation.prefab mirrorAboutStartPlane: 0`), and with Charge 5 held the
> blast sets `SetMirrorAboutStartPlane(true)` per use, doubling the cylinder into push AND pull
> (`ScarabCavitationBlast.PlateMirrors`). Undertow and Wrecking Ball tuned their AI ranges against
> the always-mirrored plate; they were left as they are.

**SHIPPED 2026-09-09**, replacing the held-drift plate INVERSION of 2026-09-07.

The cavitation plate (§3.7) sweeps a cylinder forward from the hull along the dash. Now it also
claims **its own reflection through the plane it starts on**: the same cylinder, the same radius,
the same reach, extending *behind* the pilot as well as ahead of them.

> *"instead of reversing the blast lets leave the blast unaffected by the new button and double the
> volume of the base blast by having the volume affect the mirror image of its original blast as
> well. Mirrored about the starting plane of the blast. The volume is mirrored but the velocity
> through the whole field should be uniform. This means if the ball is on the other side of vessel
> it will be grabbed by the blast."*

**THE VELOCITY IS UNIFORM ACROSS THE WHOLE FIELD, AND THAT IS THE MECHANIC.** The impulse is
untouched by the mirror: everything the plate claims still leaves **along the sweep**, on both
sides. So the forward half throws mass away from the pilot and the back half **drags mass forward
through them** — a ball behind you is not batted further behind you, it is picked up and brought
with you. That asymmetry of *effect* out of a symmetry of *volume* is the whole reason this is
better than a second blast pointing backwards, which would just push everything away in two
directions and read as an explosion.

It is one serialized bool on the blast prefab, `AOECylindricalExplosion.mirrorAboutStartPlane`,
default OFF — the class has exactly one consumer today (`AOEScarabCavitation.prefab`) and this is
the Scarab's plate, not a change to every cylindrical blast that might ever exist.

**THE VOLUME IS WRITTEN DOWN IN FOUR PLACES AND THEY ALL HAD TO MOVE TOGETHER.** This is the trap
worth carrying, and it is why the change is small and the verification is not:

| where | ordinary | mirrored |
|---|---|---|
| the trigger `BoxCollider` (vessel + BALL contacts resolve here) | span `depth`, centred at `depth/2` | span `2·depth`, centred on the **emitter** |
| the plate's visual cylinder (see the note below on who can see it) | y-scale `depth/2`, at `depth/2` | y-scale `depth` (the mesh's y IS its half-length), at **0** |
| `AOECylinderSweepQueryJob` (the Burst prism query) | `axial = s`, slab `[sliceMin, sliceMax]` | `axial = |s|`, same slab — so one frame claims **both** signed slabs |
| `ExplosionImpactor.SweptCylinder.Contains` (the crystal narrowphase) | `0 ≤ s ≤ Depth` | `−Depth ≤ s ≤ Depth` |

Plus the crystal **broadphase** sphere, which had to be re-centred on the emitter with the full
half-diagonal — get that one wrong and the blast under-reaches behind the pilot, which is precisely
the half the mirror was added for.

**The Burst tiling survives for free, and that is a property rather than a coincidence.** Reflecting
a partition of `[0, L]` through 0 partitions `[−L, 0]` the same way, so successive frames' `|axial|`
bands are still consecutive, their union is still exactly the full reach, and the shared endpoints
are still deduped by the caller's `alreadyHit` claim. Verified by sampling anyway
(`Tools/Build/verify_scarab_cavitation_plate.py`), because "inherited" is an argument and that file
exists to distrust arguments.

**The verifier now pins all four transcriptions to the SOURCE they were copied from.** Everything it
did before compared four Python transcriptions of the geometry against each other, which is only
evidence about the C# if the transcriptions are faithful — the very step the file was written to
distrust. Each mirrored expression is now regex-pinned to the shipped file, and the flag's path
(prefab → `AOECylindricalExplosion` → `ExplosionImpactor` → the Burst job) is asserted end to end,
because *a serialized bool that nothing forwards is the exact shape of a feature that is authored,
documented, and does nothing.* Four defect injections confirm each gate bites.

**The back half brings mass toward the pilot, and there is nothing special about a ball.** An
earlier pass TAGGED a ball kicked out of the rear half so a held button could let it phase through
the hull it was being dragged into; that went with the phase grab (§3.8), and a dragged ball now
simply arrives and bounces like any other. What survives from it is the geometric test that decided
which half a target was in — one dot product against the blast's own start plane, which doubles as
the mirror test since an un-mirrored cylinder's volume is `s ∈ [0, depth]` and nothing it claims can
sit at negative `s`. Reading `MirrorsAboutStartPlane` there instead would have been a second source
of truth for one fact.

**The crystal broadphase buffer was raised 16 → 64 with a saturation warning.** The mirrored
sphere is 2.4× the volume and no longer front-loaded, and the type filter that rejects non-omni
crystals runs AFTER `OverlapSphereNonAlloc` has filled the buffer — so in a flora-dense cell the
arena's own lifeform hearts (crystals, on the Crystals layer) can crowd out the omni crystal the
blast was reaching for. Both shipped modes are far under (Scramble tops out at 6 crystals), but the
Scarab is not mode-fenced. The size is paired with a warn-once at saturation, because a cap that can
be hit without saying so is exactly the failure this project keeps re-learning.

Code: `AOECylindricalExplosion.mirrorAboutStartPlane` (+ `MirrorsAboutStartPlane`,
`ShapeTriggerBox`, `ShapePlateVisual`, `MaxScaleVector`), `ExplosionImpactor.SweptCylinder.Mirrored`
+ `ProcessBatchCylinderFrame(…, bool mirrored)` + `BlastImpactVector` + the crystal buffer,
`PrismSpatialIndex.AOECylinderSweepQueryJob.Mirrored`
+ `ProcessExplosionCylinderFrame(…, bool mirrored, …)`, `ScarabBallForgeByExplosionEffectSO`, and
`Tools/Build/verify_scarab_cavitation_plate.py`.

---

### 3.10 AUTOPILOT can dash (SHIPPED 2026-09-14, with Wrecking Ball and Undertow)

The juke is stick-driven and `Update` returns before the gesture logic for an autopilot vessel, so
an AI Scarab could never dash and never fire the plate — in a mode whose weapon is the plate, an
all-AI domain would be an opponent that cannot play (the Tollway rule).
`ScarabJukeController.TryAutopilotDash(worldShove)` runs a **committed** dash through the same
`Fire` path a human's perimeter push runs (steal window, roll, `OnJukeFired` → the plate), gated to
the SIMULATING machine (an AI is server-owned; a spawned non-server peer refuses) and refused while
the juke is spent or a roll is live, so an AI can never fire faster than a human. Returns whether
it fired, so a caller paces off the answer. Modes call it from their `SetExternalTargetProvider`
closure on a slow sample clock. Nothing changes for a human pilot.

**And the plate now SCORES and KILLS THROUGH A HEART, platform-wide** (Undertow's platform change):
`ScarabCavitationExplosionImpactorDataContainer` carries a Debuff-class
`VesselCombatHitByExplosionEffectSO` (`requireDebuffableVictim`, so the score follows the drain)
and an `ExplosionWitherLifeformByCrystalEffectSO` (fauna only, own-domain not spared), beside the
debuff and the ball forge it always had. Counted everywhere, paid only by Undertow's rule.
Record: `Arcade/UNDERTOW.md`.

### 3.11 On a phone (2026-10-21)

Garrett, 2026-10-21: *"scarab can have a throttle appear on mobile as a slider that is set. the juke
can be done from anywhere with the right thumb. drift becomes a button, and the ring is another
button."* The Scarab flies the **TotemButtons** scheme (`Tools/Build/author_touch_profiles.py`,
`Resources/TouchControlProfiles.asset`): lifting a thumb raises nothing, the left thumb (or any single
thumb) steers, and the rest is on screen.

| Control | Raises / writes | What it does |
|---|---|---|
| **Throttle slider** (set and hold, starts at half) | `InputStatus.Throttle` 0..1 (owner-write, replicated) | The throttle (§3.2). Drag it to a speed and let go: it stays there, so no thumb is spent holding it. The bottom is the brake (coast below the 0.05 deadzone) |
| **Drift** button (held) | `LeftStickAction` (LT) | `ScarabSharpDriftAction` + `ScarabDriftAction` + `DriftTrailAction` |
| Switch card (Mass) — "the ring" | `Button1Action` (A) | Place the switch (§5) |
| Throttle card (Time) | — | Display only on touch (the slider is the throttle) |
| Cavitation Blast / Ball Forge cards | — | Not buttons on any device (the juke and flying through a crystal are their controls) |
| **Juke** | the right stick | A second finger on the right side of the glass, anywhere |

- **The throttle read.** `ScarabVesselTransformer.PilotThrottle01` reads `InputStatus.Throttle` when the
  pilot's device (`ActiveInputDevice`, replicated) is Touch and `RightTriggerAnalog` otherwise; the
  autopilot still reads a full throttle. `ScarabAnimation` reads the same value, and on touch an idle
  frame (no thumb on the glass) does not drop it to zero, because the slider still holds it.
- **Snap Dash (Time 5): flick the slider up.** Garrett: "why can't the scarab just record a swipe with the
  right thumb for the snap dash?" It does: a quick upward swipe that STARTS on the throttle slider (at least
  8 mm up, more up than across, inside 0.25 s; `TouchThrottleSlider.Flicked`) fires
  `ScarabVesselTransformer.TryTouchSnapDash` - the same TIME-5 gate and impulse as the pad's double tap - and
  the slider goes back to where it was set, so a dash never moves the throttle. It lives on the slider, not
  on open glass, because the juke owns the right thumb everywhere else: any right-thumb push past 35 % is a
  juke, so a free swipe would juke first. A touch that starts on the slider is the slider's
  (`FlightTouchClaims`), never the right stick. On touch the double-tap detector no longer counts the
  slider's value as taps (a flick raises and restores it, and would otherwise dash twice).
- **The juke.** `ScarabJukeController` polls `RightNormalizedJoystickPosition`. With one flight thumb
  the touch strategy writes the right stick as zero on a single-stick hull (it used to mirror the
  steering thumb onto it, so every hard turn was also a juke). A second flight finger is the right
  stick, measured from where it landed, so a flick from anywhere on the right is a juke and a flick to
  the rim is the plate. Of two flight fingers the left one steers and the right one jukes, by
  position: a juke finger that lands LEFT of the steering thumb swaps them for that touch.
- **The drift's depth.** A phone has no analog LT, so `VesselTransformer.GetTriggerSum` reads the
  button as binary: both drift actions are active, the sum is 2, and the button is always the
  **sharp** tier (eased in at the non-pad ramp, passing through the single tier on the way). The
  single-only drift (a half pull on a pad) has no phone equivalent.
- **Not reachable on a phone**: the single (half-pull) drift.
- **If the HUD builds no slider** (a mode without the phone HUD), `Throttle` stays 0 and a touch
  Scarab does not move — as before this change, when touch wrote no trigger depth at all.

### 3.12 The Tumble: RT rolls forward, LT rolls backward (2026-12-31, FOR PLAY TEST on `Ys-work`)

Yash, 2026-12-31: *"we can use the RT to pitch roll in forward direction, and LT for pitch roll in backward direction ...
modify this idea ... for the best fun experience for player, so that they enjoy this mechanics even after playing for a
1000 hours"*. Designed and played in the Vessel Studio's Scarab page first, then cloned (`/artifact-to-unity`).
**It replaces §3.2's engine, §3.3's stand-alone drift and §3.6's double-tap while the config's style is a tumble**, and
those sections are what flies when `ScarabTumbleConfig.asset ▸ Style` is **Unity Today**. The style can be changed in
play mode.

| Input | What it does |
|---|---|
| **Hold RT** | Somersault after somersault. Each pushes 60 u/s along the nose over 0.5 s, which is exactly the old 120 u/s² engine, so nobody has to learn anything to fly as fast as before |
| **Tap RT as the hull lands** | A clean landing: a link. Each link is +6 % top speed, five at most (216 → 281 u/s at Time 10), and a clean roll pushes ×1.25. The window (0.14 s before, 0.10 s after) shrinks to half as the chain fills. Too early costs a link; four held rolls cost a link; 0.6 s of coasting costs the chain; a danger prism costs the chain |
| **LT** | A back roll: it sheds 90 u/s and stores 80 % of that as WIND (150 at most, gone 1.4 s after you let go). The nose follows the stick faster while it runs, and the old LT drift (its turn and its loose grip) rides inside it |
| **RT after LT** | Launch: the wind goes along the NEW nose in 0.15 s. This is the corner: brake, aim, go |
| **LT past a standstill** | The hull flies backward, up to 108 u/s |
| **LT and RT together** | A half roll: the hull turns round and keeps 70 % of its speed |
| **Snap Dash (Time 5)** | A launch from a full wind (over 85 %) is also the 500 u/s dash, along the nose, on its own 5 s cooldown. The double-tap is off: a double tap is what linking is |
| **A committed juke** | Counts as a landing for 0.3 s, so a juke in the middle of a chain keeps it |
| **A ball met in a roll** | Forward: ×1.3 and leaning to the nose. Backward: over the hull's head and behind it |

**Where it lives**
- `ScarabTumble` (pure): the page's `edge / windowOf / startRoll / press / stepPilot`, line for line.
- `ScarabTumbleConfigSO` + `ScarabTumbleConfig.asset`: every number under the studio's own names.
  `python3 Tools/Build/studio_to_unity.py --vessel scarab --check` holds the two together; change a number in the page
  (`scarab-sim.js` `SHIPPED`), never in the asset by hand, once it is settled.
- `VesselTransformer.StepOwnVelocity`: the one shared-model hook, false for every other hull. `ScarabVesselTransformer`
  overrides it, `NoseFollowFraction` (the back roll's quicker nose), `RotateShip` (a half roll owns the heading) and
  `CanReverse` (the jets turn round).
- `ScarabTumbleVisual` (prefab root): the somersault, on every machine. It turns the MODEL under `ScarabHull`: the juke
  writes `ScarabHull` and the camera reads the root, so neither is touched. Only the half roll turns the root, and the
  pilot's own camera is capped at 300°/s through it (`CustomCameraController.MaxFollowTurnRate`).
- `ScarabTumblePilot`: the AI's two triggers, input only. It taps in the window as well as its level can time it, holds LT
  through a corner sharper than 60°, and slows down when it finds itself circling.

**Networking: no wire change.** The trigger depths already replicate (`InputStatus`), so every other machine replays the
rolls from them (`ScarabTumble.Replay`), and an AI's triggers are written into the same channel by the server. A replay
can be a roll out of step after a lost packet; it decides nothing but the look and, on the server, which way a ball struck
in mid-roll is thrown.

**What the pilot reads**: the wing cases crack open while the landing window is; the hull glows with the wind and, more
softly, with the chain; the Throttle card's fill is speed over the chain's live top speed. There is no chain counter or
wind gauge on the HUD yet: the studio page has both, and whether the hull alone says enough is a play-test question.

**On a phone**: the slider is RT, held (below a third it does not roll, so the hull coasts); a flick up on it is one tap;
the Drift button is LT. A half roll needs both triggers and has no phone gesture.

**Sound**: six exposed FMOD slots on `ScarabTumbleVisual`, all empty: forward roll, back roll, clean landing, too early,
launch, half roll.

**Checks**: `bash Tools/Build/scarab_tumble_harness/run.sh --self-test` runs `ScarabTumbleTests` without Unity against
goldens written by the page's own step (`goldens.cjs --check` fails when the page has moved on).

**Not re-tuned**: Regatta's balance and the drive models (`Tools/Build/scarab_drive_sim.py`, `regatta_balance.py`) still
describe the engine flight. A chained Scarab is up to 30 % faster than they assume.

## 4. The ball

This is the largest departure from the shipped mode, and it is worth stating plainly: **today
Astro League has exactly one ball**, owned by the match, re-centred on every goal, recoloured to
whoever touched it last, and contained by boundary reflection. The Scarab's design replaces all
four of those properties.

### 4.1 Generation — crystals become balls

**SHIPPED MECHANIC: the SKIMMER touches a crystal and the crystal BECOMES a ball, in place, at
rest** (`ScarabBallForgeBySkimmerCrystalEffectSO`). The skimmer sphere reaches well past the hull,
so the conversion happens *before* the ship arrives and the ball is sitting still when it does. The
hull then hits a real ball and the ordinary strike path produces the trajectory.

*This replaced a hull-collision forge that tried to make collecting a crystal FEEL like striking a
ball* — it spawned the ball ahead of the vessel along its course, carrying a fraction of its
velocity, with a forward clearance so it did not materialise inside the hull
(`_inheritedVelocityFraction`, `_minimumLaunchSpeed`, `_forwardClearance`). Every one of those
numbers was approximating a collision that had not happened yet, and no amount of tuning could make
it read right, because the ball was always leaving before the ship got there. **Do not reintroduce
them.** The skimmer makes the collision real instead of imitating it, which is both simpler and
strictly better-feeling.

> **The crystal now BECOMES the ball on screen too, not just in the rules.** The shared
> spent-crystal husk spray is replaced by a retirement that carries the crystal's own body onto the
> ball's hull and hands the surface over — so a forge reads as one event rather than as "something
> exploded, and separately a ball appeared". Full record:
> **`SCARAB_CRYSTAL_MORPH.md`**. The BLAST forge (§4.1a) deliberately keeps the husk: it launches
> the ball 20 u away, so "this crystal became this ball, in place" is not what happens there.

Two properties are load-bearing:

- **Mechanically instant.** The ball is fully live the frame it is minted, so a pilot arriving one
  frame later strikes a finished ball — not a crystal, and not a half-built object.
- **Visually gradual, and free to finish late.** The crystal leaves through its own shipped collect
  burst and the ball blooms in over `AstroLeagueSettingsSO.spawnBloomSeconds`. That bloom is armed
  in the ball's `Awake` on *every* peer and is a pure scale animation, so it needs no RPC and simply
  keeps running wherever the ball has got to — it may still be finishing while the ball is struck
  and travelling, which is exactly the intended read.
- **A plain skim field never strikes the ball** (`AstroLeagueBall.VesselContact`). Without that,
  the very sphere that converted the crystal would strike the new ball on the same frame and throw
  it clear — reproducing the old feel through a different door. The Rhino's sword is unaffected: it
  is routed through the blade branch, tested on `SwingKinematics` rather than on the
  `bladeAwareStrikes` flag.
- **OMNI crystals only — an ELEMENTAL crystal is never converted.** An elemental crystal is the
  platform's element economy (it is how every vessel levels Charge/Mass/Space/Time), so spending
  one on a ball meant a Scarab could never level an element it flew past. The skimmer effect
  returns on anything that is not an `OmniCrystalImpactor`, handing the crystal back to the HULL,
  whose four elemental branches collect it normally. `TeamCrystalImpactor` derives from
  `OmniCrystalImpactor` and is deliberately included — a team crystal is a domain-locked omni, the
  same family. The BLAST path was already omni-only, not by choice but by construction
  (`ExplosionImpactor.SweepCrystals` only picks up `OmniCrystalImpactor`); this makes the two
  paths agree instead of leaving the skimmer as the odd one out.
- **The hull carries NO omni-crystal effects on this vessel** (`ScarabImpactorDataContainer`'s
  `vesselCrystalEffects` is empty). The skimmer sphere strictly contains the hull, so whatever the
  skimmer converts, the hull never sees — an omni effect on the hull could therefore only fire on
  a crystal the forge had *already* refused, and there is no such case. The four elemental
  branches keep their effects, because those are exactly the crystals the forge hands back.

The energy-meter economy below is the ORIGINAL design and is currently **off**
(`_requireEnergy = false` was carried onto the skimmer effect's predecessor; every omni crystal
converts outright). It is retained here because turning it back on is still the intended path to a
paced economy:

Balls are made from **crystal energy**, not spawned by the mode:

1. Collecting crystals fills the Scarab's energy meter (a `ResourceSystem` resource — normalized
   0..1, no passive regen; the Sparrow missile-meter pattern).
2. When the meter reaches its **final threshold**, the *next crystal contact* does not collect —
   it **materialises that crystal into a ball**, carrying **inherited velocity** from the impact.
3. The meter drains by the ball's cost, and the crystal respawns as normal.

**Two things forge, one place mints.** A hull flying through a crystal
(`ScarabBallForgeBySkimmerCrystalEffectSO`) and a BLAST engulfing one
(`ScarabBallForgeByExplosionEffectSO`) both route through `ScarabBallForge`, which owns the spawn,
the network gate, the SPACE size stamp and the client→server hop. Writing the spawn twice is how
the two would drift apart on the one thing that must never differ — what a ball *is*.

The blast variant exists because the cavitation punch is the Scarab's REACH weapon, and until it
could forge, it was the only one of the vessel's four tools that could not make a payload: a
crystal parked behind a wall of your own trail was simply unreachable. The forged ball is born
**at the crystal** and leaves along the blast's own outward radial — the blast is the thing doing
the forging, so it is the blast that aims — with the launch speed part authored and part read off
the blast's real `ExplosionImpulse`, so a harder-throwing blast fires the payload harder for the
same reason it throws prism debris harder.

**Blast → crystal is dispatched by an explicit overlap, NOT by the trigger, and that is
load-bearing.** Crystals sit on layer 9 and explosions on layer 10, and that pair is **disabled**
in the project's collision matrix — so the obvious implementation (a `case OmniCrystalImpactor` in
`ExplosionImpactor.AcceptImpactee`, next to the vessel and prism cases the crystal's own
`ImpactCollider` already feeds) compiles, reads correctly, and never fires once. The alternative
was enabling that layer pair project-wide, which would mint trigger pairs between every blast and
every crystal in every mode to serve one weapon. `ExplosionImpactor.SweepCrystals` queries
instead, and skips the query entirely unless the blast AUTHORS `explosionCrystalEffects` — so the
other twelve AOE prefabs pay one null array check per frame. There is a comment in the switch
saying why no case lives there; do not tidy it back in.

**A blast forging is authored per blast.** `ExplosionImpactorDataContainerSO.explosionCrystalEffects`
is empty on every explosion in the fleet except `ScarabCavitationExplosionImpactorDataContainer` —
a Dolphin crystal cone hitting the same crystal must not start minting Astro League balls. The
crystal is spent through `OmniCrystalImpactor.ConsumeByBlast`, which is the collect path's own
retirement (bloom out, respawn — continuity of existence) behind the same `IsImpacting` /
`IsExploding` / `IsNetworkClient` guards, plus `IsDomainMatching`: a blast must not be a way past
a gate a hull cannot pass.

**KNOWN LIMITATION: blast-forging is host-only in a networked session.** The ball is a
NetworkObject, so only the server may spawn one. The vessel-impact forge reaches the server for
free because it arrives through `NetworkVesselImpactor`'s ServerRpc → ClientRpc fan-out, so it
works for every pilot. A blast does not: `ScarabJukeController` fires only on the owning pilot's
machine (§3.4 replication — true since the owner gate landed; before it, the blast existed on
*every* peer, so this paragraph described an intent the code did not have), so
a client's cavitation explosion exists **only on that client** — and the crystal it engulfs cannot
be spent there either, because `OmniCrystalImpactor.CanBlastConsume` refuses on a network client
exactly as every other crystal collect does. A client's blast therefore forges nothing; the
vessel-impact forge still works for them.

A forge-only client→server RPC was written for this and **removed during review**, because it
could never be reached: the crystal-consumption gate runs BEFORE the forge effect and returns
first, so the RPC was plumbing that described a fix it could not deliver — and plumbing that
lies is worse than a documented gap. **Follow-up:** close it with ONE round-trip carrying the
crystal's `Crystal.Id`, letting the server do both halves (consume + forge), because the crystal
is the authoritative object here, not the ball. Do not re-add a forge-only RPC.

### 4.1a Explosions move the ball

A blast shoves the ball the way it shoves prism mass: the ball takes the blast's **own** impact
vector (`AOEExplosion.CalculateImpactVector`, i.e. `ExplosionImpulse.Along(radial)`), so a weapon
tuned to throw mass hard throws the payload hard and there is no second tuning surface to drift
from the first. There is no distance falloff, because prisms do not get one either — the blast
either reached you or it did not.

Before this, an explosion passed straight through the ball. Nothing in the mode could move the
payload except a hull or a blade, which quietly made every AOE weapon useless on the one object
the match is about.

| property | behaviour | why |
|---|---|---|
| Dispatch | `ExplosionImpactor.OnTriggerEnter` recognises `AstroLeagueBall` directly | Ball (layer 0) × Explosions (layer 10) **is** enabled, unlike crystals, so the trigger already fires — and a growing trigger enters exactly once per blast, which is the semantics we want for free |
| No `ImpactCollider` / impactor pair | The response is one fixed physics impulse with no authored variation | Same reason `ExecuteCommonPrismCommands` is hard-coded alongside the prism effect list |
| Claim | A blast **re-colours** the ball to the blasting domain | Same rule as a strike: whoever touched it last owns it. Blowing the payload is a way to claim it |
| Friendly fire | None — the blast's own domain is never a reason to skip | Blasting your OWN ball toward the goal is a play, not an accident |
| Spin | The impulse is applied off-centre at the blast-facing surface | The split form of `AddForceAtPosition` the vessel strike already uses — a blast tumbles the ball instead of sliding it flat |
| Ceiling | Re-clamped to `AstroLeagueSettingsSO.maxSpeed` | The ball's own universal bound, so a blast can never launch it past what the mode can simulate |
| Client blasts | `AstroLeagueBall.RequestBlast` → `Player.RequestBlastBall_ServerRpc` | Blasts are local, the ball is server-simulated; without the hop "explosions move the ball" would mean "the *host's* explosions move the ball", which reads as netcode jitter rather than as a missing feature |

**The blast's SPEED is its geometry.** `AOEExplosion.speed = MaxScale / ExplosionDuration` —
how big the wavefront gets, over how long it takes to get there — and every impulse downstream is
built from it. So "make the blast hit harder" is not a ball-side multiplier, it is *make the
wavefront faster*, and the cavitation punch shipped as a slow bloom: 90 units over 0.85 s, a
106 u/s wavefront. Against a ball whose own ceiling is 300 u/s, one blast was worth ~32 u/s —
11% of top speed, less than the drag eats — which is why it read as doing nothing.

| | wavefront | debris | `Inertia` | ball kick | as % of ball `maxSpeed` |
|---|---|---|---|---|---|
| before | 105.9 u/s | 35.3 | 1.8 | **31.8 u/s** | 11% |
| after | 257.1 u/s | 85.7 | 3.0 | **257.1 u/s** | 86% |

**So the plate authors its SPEED and DERIVES its duration** (`sweepSpeed 257.14`,
`AOECylindricalExplosion`). This is the direct consequence of sizing the blast off the hull: the
reach stopped being an authored constant, so holding the *duration* fixed would have silently
retuned every impulse in the table above — and the reach was then re-derived **twice on one
branch** (90 → 18 when it was first sized off the hull, 18 → **54** when the hull ratio was
retuned to 10×), which is exactly the churn that would have made a fixed duration lethal. At a
fixed 0.35 s the first of those alone would have dropped the wavefront to **51 u/s** and the ball
kick back to **17%**, undoing this whole pass without touching a number anyone would think to look
at. Authoring the speed made both re-derivations free. The general rule: **when a blast's reach
becomes derived, its SPEED is the thing to author** — and its corollary, learned the same week:
**prose that quotes derived numbers goes stale the moment the derivation is retuned**, so state
the relationship and let the verifier print the arithmetic.

The shipped plate is therefore **r 45 · 54 long · 0.210 s**, and it still LEADS the dash it rides:
over 0.210 s the dashing hull covers 16.8 u while the plate sweeps 54 (at 0.35 s it would cover
28 u and the punch would trail the ship that threw it).

Its cost is that the whole blast is ~5 physics steps, and PhysX only raises trigger events inside
the physics step while the sweep loop runs in `Update` — so the final, largest trigger shape would
be written and disabled inside one frame and never simulated. `contactHoldSeconds` holds the
trigger at full extent for a beat first, **floored at 2 × `Time.fixedDeltaTime`**: the authored
0.05 was chosen against Unity's default 0.02 timestep, and this project runs **0.04**
(`ProjectSettings/TimeManager.asset`), where 0.05 buys only 1.25 steps. Deriving the floor from
`fixedDeltaTime` means the guarantee survives someone retuning the timestep instead of quietly
becoming a wall-clock number that no longer means what it meant when it was chosen.

Three changes, all of them the *blast's* dials rather than the ball's:
`ExplosionDuration` 0.85 → **0.35** (same 90-unit reach, 2.4× the wavefront speed — and a punch
should read as a punch, not a bloom), `Inertia` 1.8 → **3.0**, and the ball's
`explosionKickMultiplier` 0.5 → **1.0** so the payload takes the blast's true impulse exactly as
prism debris does. Debris speed and shatter rate are ONE quantity on the proportional contract, so
`restitution × Inertia` moved from 0.60 to **1.00** — the documented parity value — meaning the
blast now shatters mass at the rate the contract intends instead of 40% under it. The prism side
gets the same 4× harder throw, which is the point: this is one weapon getting more violent, not a
ball-only exemption.

Dials: `explosionsAffectBall`, `explosionKickMultiplier`, `explosionSpinFraction`,
`explosionClaimsBall` on `AstroLeagueSettingsSO` (all four now authored explicitly in
`AstroLeagueSettings.asset` — a key the asset lacks is invisible tuning that only reads as the
C# initializer).

Two things make this the right shape rather than a spawn button. First, it is an **aimed act**:
you must fly *through* a crystal at the speed and heading you want the ball to have, so making a
ball is a piece of driving, not a menu choice — and the vessel's own throttle/drift skill sets
the ball's opening velocity. Second, it works entirely **through the crystal fundamental**: no
new spawner, no mode-local pickup, and every crystal source the platform already has (the mode's
respawning anchor crystal, fauna-dropped elemental hearts, freestyle crystals) feeds it.

**Wiring — crystal-side, not vessel-side.** The Astro League anchor crystal carries an
`OmniCrystalImpactor`, and its `AcceptImpactee` is already server-gated, already latched against
multi-collider double-fire, and already holds the striking `VesselImpactor` — so it can see the
Scarab's energy meter, domain, position and velocity in one place. The recommended shape is a
subclass, `BallForgeCrystalImpactor : OmniCrystalImpactor`, swapped onto a Scarab-facing crystal
prefab (`IsDomainMatching` is already a `protected virtual` seam and `TeamCrystalImpactor` is the
existing precedent for subclassing it): below threshold fall through to today's collect; at
threshold, materialise the ball and skip the collect so no fuel or score is granted, then
`Crystal.Respawn()` exactly as today.

The tempting alternative — a `VesselCrystalEffectSO` in the Scarab's own container — is worse for
a specific reason worth recording: the vessel-side and crystal-side chains run **independently**,
so the crystal would still run its own collect/explode/respawn regardless of what the vessel-side
effect decided, and the vessel-side path is not guaranteed to be on the server. Choose the
crystal side.

**The no-generation zone.** Balls may not be generated in the **last quarter of the arena nearest
the opponent's goal** — otherwise you would simply carry energy to their doorstep and materialise
point-blank shots, which is trivial and unfun. The gate is a spatial test at generation time
against the arena's own geometry (goal plane distance vs `Boundary.MaxExtent`), refused with a
distinct failure cue. Outside a mode with goals (freestyle), the gate is inert.

### 4.1b What prisms cost the ball

> **2026-10-29: a Scarab's balls are not slowed by mass.** `AstroLeagueBall.slowedByEatenMass` is
> off on `AstroLeagueBall.prefab` (the forged and seeded balls), so the speed-cost column below no
> longer applies to them; the Astro League scene's own ball keeps it. A ball stamped by **Core
> Breaker** (Space 5, `SetBreaksSuperShieldedServer`) shatters super-shielded prisms
> (`DeactivateShields` then a devastating `Damage`) instead of bouncing off them.

The payload's whole relationship with mass is three rules, and the tier a prism is wearing is
deliberately absent from all three:

| what the ball meets | what happens | speed cost |
|---|---|---|
| Same-colour, unshielded | **Shielded** (the ball armours its own side's mass as it passes) | none |
| Opposing / neutral, unshielded — **plain OR danger** | **Eaten**: destroyed, mass credited | `× ballMass / (ballMass + prismDragMassScale × volume)` |
| Opposing, **shielded** | Shield **popped**, prism **left standing**, ball **redirected** | **none** |
| **Super-shielded**, any colour | Untouched (or, for a forged ball, pops it and is spent) | none |

**Danger and plain cost exactly the same.** Danger is mutually exclusive with both shield tiers
(`PrismStateManager.MakeDangerous` clears them), so a danger prism can only ever arrive at the
"unshielded" branch, and nothing in that branch reads the tier — the slow is a function of
**volume** and nothing else. That is the intent, not an accident of the code: danger is a
punishment for a **pilot** (the slow, the elemental debuff, the boost reset), not for the payload.
A ball that braked harder on danger mass would hand the defending side a wall it could build out
of a hazard. There is a comment saying so at the branch and another on the dial; do not add a
per-tier multiplier to either.

**A shielded prism costs the ball its LINE, never its momentum.** The carom used to reuse
`wallRestitution` (0.72), which bled 28% of the approach speed out of every deflection and made a
shielded wall a brake as well as a bumper. It now runs its own `prismCaromRestitution`, which
defaults to **1** — an exact mirror reflection, so `|v|` is unchanged and only the heading turns.
The prism itself is left standing and is protected from being eaten on the way past
(`_shieldPoppedThisVisit`), so armour buys exactly one thing: it turns the shot and spends itself.
A wall still bleeds energy at 0.72, because a wall is supposed to.

**The plow-through drag is 3× lighter** — `prismDragMassScale` 0.05 → **0.0167**. The formula
saturates, so the *felt* loss falls by less than the dial does, and by different amounts depending
on how big the prism was:

| prism | loss before | loss after | reduction |
|---|---|---|---|
| nominal trail prism (vol 16) | 21.1% | 8.2% | 2.6× |
| Squirrel-class sliver (vol 3.1) | 4.9% | 1.7% | 2.9× |
| cactus leaf (vol 75) | 55.6% | 29.5% | 1.9× |

If an exact 3× on the *felt* loss at nominal volume is wanted rather than a 3× on the dial, the
value is `0.0142` — but the dial is the authored quantity and compounds correctly through a thick
wall, which a per-prism target does not.

### 4.1c Leaving the pitch — a soft boundary, never a wall

A ball outside the nucleus bleeds speed increasingly fast: `ballDrag` is scaled by a linear ramp
from ×1 at the nucleus surface to **×`outsideNucleusDragMultiplier`** (6) once the ball is a full
`outsideNucleusDragFalloff` (250 u) beyond it.

| where | drag | speed half-life |
|---|---|---|
| inside the nucleus | 0.35 /s | 1.98 s |
| 125 u outside | 1.22 /s | 0.57 s |
| 250 u+ outside | 2.10 /s | 0.33 s |

This is deliberately the **only** kind of boundary the payload gets off the pitch. A ball that
gets out is never teleported back, culled, or reflected off an invisible wall — the hypersea just
gets thicker and it settles, which keeps it a thing players can go and fetch rather than something
that vanished. It also composes with, rather than replaces, the arena's real reflection: in a mode
whose court IS the nucleus (Astro League) the ball is bounced at that same radius, so the ramp
never engages and the mode's feel is untouched. It exists for a ball that got out anyway, and for
the Scarab's forged balls in a cell that has no court at all.

**Nucleus size is read from `Cell.NucleusVisualWorldRadius`, and that property had to be added.**
`Cell.NucleusWorldRadius` is the CONTROL radius, and Astro League sets
`Cell.NucleusIsControlZone = false` because it borrowed the nucleus as play geometry —
`RefreshNucleusControlRadius` returns early on that flag, leaving the control radius at **0**. So
the obvious read reports zero for the exact mode this feature is about, and every position in the
world would have counted as "outside the nucleus". The new property is the same renderer-bounds
measurement taken *before* the control-zone branch, so it answers "how big is the core, in metres"
while the old one keeps answering "who owns this cell".

That is `Docs/ECOSYSTEM.md §25` running in reverse. The recorded trap is that a mode repurposing a
Cell-owned visual **inherits semantics it did not want** with the geometry; this is the mirror —
ask a semantic accessor a geometric question and you **lose the geometry along with the
semantics**, silently, because zero is a perfectly plausible-looking radius.

### 4.1d The ball SCORES for its pilot (SHIPPED 2026-09-14, with Wrecking Ball)

The prism scan above named **"Astro League"** as the attacker of every prism a ball ate — a name on
no roster, so nothing a ball ever ate scored for anyone. `AstroLeagueBall` now carries
`n_PilotName` (server-written, replicated, mirrored into a managed string per change): stamped
with the **forger** at the forge (`ScarabBallForge.Request` → `RecordPilotServer`), re-stamped by
every **vessel strike** (`RecordTouchServer`), left alone by a **blast** (so a plate that shoves
your ball does not launder its credit), cleared at the Astro League **kickoff**. Replicated because
the scan runs on every peer and environment mass is credited by the machine that simulates the
attacker (`StatsManager.OwnsAttacker`). `PilotName` falls back to the old string for a ball
nobody has claimed. Record: `Arcade/WRECKING_BALL.md`.

### 4.2 Permanent team colour

**A ball is its maker's colour forever.** No striker recolouring: an opponent can bat your ball
around, but it never becomes theirs. Today the ball recolours on *every* vessel contact
(`n_LastHitDomain` — deliberate or not), and that same value drives what the ball eats — so
permanence is not just cosmetic, it makes the ball's interaction with the world **stable and
readable**: your ball always eats the enemy's trail and always shields yours, from birth to
death. In a multi-ball arena, that readability is what keeps the chaos legible (the esport
constraint from §1 doing real work).

Cheap to build, as it turns out: the domain is written in exactly two places (on contact, and
back to neutral on kickoff re-centre) and read in three (the prism diet, the material tint, and a
public accessor with no callers today). Dropping the contact write and seeding the value at
creation is nearly the whole change — it must stay a replicated variable, because the prism-diet
scan runs on **every peer**.

⚠ **Colour does not currently drive scoring.** Goal credit comes from the striker list, not from
the ball — so a permanently-Ruby ball put through a net by a Jade last-toucher credits *Jade*
today. That is either exactly right (Rocket League's own-goal rule) or exactly wrong (your ball,
your point), and it is a decision, not an accident: §15.12.

### 4.3 Death at the boundary

**A ball that leaves the nucleus boundary is destroyed** — no carom. The arena boundary today
reflects the ball inward with `wallRestitution 0.72`; the Scarab's balls instead expire on
contact with it. This is what makes a ball a *resource you can waste*: a wild shot is gone, and
the balance target in §6 exists precisely to keep that from feeling punishing.

Continuity of existence applies — a ball must **dissipate visibly** (fade/collapse/evaporate),
never blink out. It is not prism mass, so mass conservation is not implicated; the continuity law
is platform-wide regardless. The mode's existing detonate path (which already hides the ball and
plays a client-side burst on a goal) is the animation to reuse.

Two implementation notes from the shipped boundary: `Contain` reports only *"it bounced"* and
**clamps the ball's position unconditionally**, discarding the penetration depth — a destroy
variant needs that depth, so the branch belongs at the call site with a pre-clamp read. And a
ball whose boundary reference is never set is **completely unbounded** (the containment call
early-outs), so runtime-created balls must be handed the boundary at creation or they coast out
of the world forever.

### 4.4 Multiple balls

Several balls coexist. This is the mode's chaos dial and the reason the notes place it in the
**party-game** lane. Every player generating their own permanently-coloured balls means the
arena state is a live population, not a single tracked object — closer to a playground than to a
match clock.

### 4.5 What this costs on the mode side (honest accounting)

The mode is **architecturally one-ball**, more so than it looks. Verified against the shipped
code, in rough order of cost:

1. **There is no ball prefab.** The ball is a *scene-placed* NetworkObject spawned by Netcode's
   scene sync — no prefab asset exists, and nothing registers it in the network prefab list. There
   is also **no spawn/despawn API**: the entire match-control surface is freeze / hide /
   re-centre. Step one of a multi-ball model is extracting the prefab and registering it. (Its
   `Awake` is self-sufficient — it builds its own rigidbody, physics material, layer exclusions
   and visuals — so a runtime instance comes up correctly once it is handed its settings, its
   boundary, its size scale and its spawn position, and once every goal is re-configured to see
   it.)
2. **Four hard-wired single references**: the controller's, the arena's (portal anticipation
   glow + boundary handoff), the goal's, and the goal-replay recorder's.
3. **The goal detector holds per-ball crossing state as plain fields** (last position + a
   has-sampled flag) — meaningless with N balls; it must become per-ball state or move onto the
   ball.
4. **Strike attribution is global and cannot express a ball.** The controller keeps one
   two-element striker list, and the strike handler's signature takes *(vessel, intensity)* with
   **no ball parameter at all** — so with N balls, whoever last hit *any* ball is credited for
   *every* goal. This is the single most misleading break, because it produces plausible-looking
   wrong scores rather than an error.
5. **A goal stops the whole match** — celebrate, pause the clock, global slow-mo, park every
   vessel, sweep every field prism, re-centre, kickoff-freeze. With other balls still in flight
   that is wrong by construction, and it is a *design* question (§15), not just plumbing.
6. **The HUD objective marker** finds a ball once with `FindAnyObjectByType` and caches it
   forever — it would latch onto an arbitrary ball for the match.
7. **The AI striker** reads the one ball directly for role assignment and intercept; nearest-ball
   selection does not exist.
8. **Cost scales**: each ball samples every vessel's velocity every physics tick, so N balls
   means N× redundant sampling — a real reason to cap the population (§13).

None of this is exotic, but it is substantial mode work and should be scoped up front rather than
discovered mid-implementation. Whether it belongs in the vessel branch at all is §15.11.

---

### 4.6 Nucleus seeding — the Scarab studs the core (SHIPPED)

> **2026-10-29: seeding is now the Space ability** (§7) and has a HUD slot: the Space card shows a
> ball sitting in the membrane, growing with Space (×1 → ×4, `ScarabHUDView.SetSeedScale`). Space 5
> **Core Breaker** stamps each seeded ball to break super-shielded prisms. "No HUD slot" below is
> the earlier design.

**Passive, platform-level, and not a minigame feature.** While a Scarab flies, balls of its own
domain periodically appear **embedded in the cell's nucleus**, waiting for anyone to knock them
loose. No input, no meter, no HUD slot — the Dolphin's shipped crystal-seeding shape, and the
reason it can be a property of the *vessel* rather than of a mode: nothing is wired per scene, so
it behaves identically in a match, in freestyle, and in the menu.

The loop, and what each direction means:

| Act | Result |
|---|---|
| Scarab flies (passive, `seedIntervalSeconds`) | One ball of its domain embeds in the nucleus surface, up to `maxEmbeddedPerDomain` |
| Anyone dislodges it **outward** (hull, blade, or any blast — the dash's cavitation punch included) | It flies into the **CYTOPLASM** and lives there — bouncing off the nucleus from the *outside* and the membrane from the inside (the ball's own containment, below). Deliberately inconsequential: a toy, not a scoring path |
| Anyone dislodges it **inward** | It enters the **NUCLEUS** — which in Scarab Scramble *is* the court — so it becomes a ball of consequence. This is the mode's **second source of balls**, alongside the crystal forge |
| One of a Scarab's balls too many goes in (`nucleusEntryLimit`, 5 **per Scarab** — counted by domain) | **Overload**: every ball detonates with an explosion `detonationRadiusScale`× its own radius. Feeding the core is the greedy line, and the greedy line has a cliff |

**Leaving the nucleus is a HIT, not a shove.** An embedded ball sits part-sunk in the shell, which
is on the wrong side of BOTH the court and the cytoplasm volumes — so the frame it is released,
containment corrects it and the ball jumps radially in or out. `nucleusReleaseGraceSeconds` (1 s)
suspends its boundary so the strike's own velocity carries it across that band; containment then
engages on a ball that is already where it belongs. This is presentation-only: the ball is a normal
body the whole time, and nothing else about the release changes.

**Too many balls is ONE event with one look, and the count is per CELL, per Scarab.** A **cell**
holds at most `AstroLeagueBall.cellBallLimit` (5) LOOSE balls of one domain — one Scarab's share
(`!n_Embedded && !n_Hidden`, position inside `Cell.ContainsPosition`): the moment that domain's
sixth enters, every loose ball in that cell detonates **regardless of domain**, the arriving one
included — `TickCellMembershipServer` →
`DetonateAllLooseInCellServer` → `CellOverload_ClientRpc`, one networked event on every peer, using
the same per-ball `DetonateWithRadiusServer` the nucleus overload uses, so the two cannot drift into
different-looking detonations.

It replaced a per-DOMAIN cap enforced at FORGE time, and the reason generalises: **a rule enforced
at one PRODUCER can only ever see that producer.** A ball enters play two ways — forged from a
crystal, and knocked loose out of the nucleus (the table above) — so a forge-time gate was blind to
half of them by construction, and a *refusal* additionally made a crystal silently do nothing at
the worst possible moment. Counting what is actually IN the cell notices every route, needs no
producer to remember to ask, and is the same count the player can see.

**A ball detonates in a DOMAIN explosion.** `AstroLeagueSettingsSO.detonationExplosionPrefabs`
spawns an `AOEExplosion` carrying the BALL's domain and that domain's `AOEExplosionMaterial`, so the
blast wears the ball's colour. The rest is stock `ExplosionImpactor` behaviour with the shipped
`affectSelf = false, destructive = true` flags: own-domain prisms are drawn LIT in the blast's
domain colour (`Docs/LIT.md`; they took a temporary shield until 2026-09) (the
no-perceived-clipping rule) and other domains are destroyed — a shielded one sheds its shield
instead (`Prism.Damage`, non-devastating), a super-shielded one deflects the blast. It is flagged
`AnnonymousExplosion` because no vessel made it — which is also what keeps the damage path from
dereferencing a null pilot.

**The blast spawns on EVERY peer, from `Detonate_ClientRpc`, not on the server.** Prisms are
simulated per peer and nothing replicates a prism's destruction, which is why every vessel blast
already runs everywhere. Until 2026-10-13 the ball's blast was spawned server-side only, so a
detonation destroyed and popped opposing prisms on the host and left every client's copy standing.
The server resolves the blast's diameter (from the ball's authoritative size) and domain and ships
both in the RPC. Ball KICKS from the blast stay server-authoritative on their own:
`AstroLeagueBall.RequestBlast` from a vessel-less blast on a client does nothing.

**A STUDDING BALL IS JUST A BALL. `n_Embedded` IS BOOKKEEPING, NOT A PHYSICS STATE.** That is the
whole specification, and it is the third design this state has had — the first two were both
special physics modes, and every defect either of them produced came from being special.

A seeded ball is an ordinary live rigidbody: dynamic, contactable, blastable, depenetrable,
integrated every tick like any other ball. It is simply *placed* part-sunk in a shell that has no
collider in it, at rest, with nothing pushing it. The flag says three things and nothing else — its
containment is suspended, it is not counted among the cell's LOOSE balls, and the seeding field
still has it on its books.

*Why it is not pinned.* It used to be `isKinematic` and re-pinned to an anchor every physics step,
and both halves of that were bugs wearing a costume:

- **KINEMATIC meant no blast could move it.** Every AOE in the game reaches the ball by writing
  `rb.linearVelocity` (`ApplyBlastServer`), and a kinematic body does not integrate — so every
  blast in the game passed straight through a seeded ball. The most visible casualty was **the
  Scarab's own dash**, whose entire reach onto a ball it does not physically touch is its
  cavitation blast (`ScarabJukeController.OnJukeFired` → `ScarabCavitationBlast` →
  `ExplosionImpactor` → `ApplyBlastServer`).
- **PINNED meant the anchor fought the depenetration.** `VesselContact` pushes the ball out of the
  hull on *every* contact frame (~one `vesselClearRadius`), while the pin wrote the anchor back on
  every physics step. Against a free ball the push sticks and reads as the ball being shoved aside;
  against the pin the two alternate and the ball visibly **jumps out of the surface and snaps
  back** for as long as a hull overlaps it.

Un-pinning fixes both at the root, and it deletes rather than adds: `ApplyEmbeddedPhysics`, the
anchor write, the deferred depenetration, and the per-force un-pin calls in the strike and blast
paths are all gone. Neither `VesselStrike` nor `ApplyBlastServer` mentions the nucleus any more.
That also retired a second impulse model nobody meant to author — the strike used to short-circuit
on `n_Embedded` into the striker's speed along the striker's heading, floored at `ballRestSpeed`,
with no arcade pop, no off-centre torque and no strike RPC, so a seeded ball answered a hit
*differently from every other ball in the cell*. **Two models for one contact is one model too
many.**

**THE RELEASE IS AN OBSERVATION, NOT A CALL.** `AstroLeagueBall.TickNucleusDepartureServer` runs on
the closing line of the server tick and asks one question: has this ball actually left its seed
point — is it moving, or has it been shoved more than half its own radius off the anchor? If so it
clears the flag, arms `nucleusReleaseGraceSeconds`, and raises `OnNucleusReleasedServer` with the
side it left on (its velocity, or where it ended up when it was shoved rather than struck).

Nothing has to *tell* it. That is the same lesson §4.6 already records for the forge-time ball cap
— **a rule enforced at one PRODUCER can only ever see that producer** — reached from the other
side: a release announced by each force individually is a release that a force nobody wired
announces never, and the force that was never wired here was *every blast in the game*. Watching
the ball sees every force there is, including ones added tomorrow. A nudge the ball absorbs (below
`ballRestSpeed`, which the tick snaps to zero) leaves it studding, exactly as the same nudge leaves
any resting ball resting.

It is announced LAST because a subscriber can **detonate this ball** — banking one too many
overloads the nucleus, and the shipped `detonateAllLiveBalls` default takes every live ball with
it, this one included.

**IT IS ONE WAY. A dislodged ball is a ball, permanently.** `EmbedOnNucleusServer` refuses any ball
that has ever been released (`_releasedFromNucleus`). Studding the shell is a state the *world* puts
a ball into — a place a player cannot fly to and cannot put a ball back into — so nothing should be
able to make a loose ball quietly stop behaving like one because it drifted through the wrong
volume.

**THE BALL NEVER SLEEPS (`rb.sleepThreshold = 0`).** The ball is *designed* to come to rest —
`ballDrag` exists precisely so an untouched ball settles and becomes something players contest — and
a resting rigidbody sleeps, which drops it out of the physics engine's active set. A blast finds the
ball through a trigger on a collider with no rigidbody of its own that merely **grows**
(`AOECylindricalExplosion` reshapes its box each frame), and a pair with no awake actor in it is not
something a physics engine owes you an event for. So a settled ball — and above all a studding ball,
which never moves at all — is exactly the ball a blast can silently fail to reach. One
always-simulated sphere per live ball is a cheap price for *every force reaches every ball*.

Be honest about which half of this is proven. The KINEMATIC failure is certain and needs no
experiment: a kinematic body does not integrate, so `ApplyBlastServer`'s velocity write could not
have moved a pinned ball whether or not the trigger ever fired. The SLEEP failure is a
hypothesis — reasoned from how PhysX schedules pairs, not measured — and `sleepThreshold = 0` is
carried as cheap insurance against it rather than as a diagnosis. If a blast is ever found still
missing a resting ball, this is the paragraph to test first, and the next thing to try is finding
the ball actively off `AstroLeagueBall.Live` (the way `ScarabSwitch` already does) instead of
through a physics trigger at all.

**One thing a studding ball deliberately does NOT do: resolve prism mass.** `ProcessPrismInteractions`
gates on `n_Embedded` beside `n_Frozen` and `n_Hidden`. The server had always skipped it while
`ClientFixedUpdate` ran it for every non-frozen, non-hidden ball, so every peer but the host was
popping shields and eating the prisms a seeded ball sat in. Keeping the *server's* behaviour is
deliberate and load-bearing: the shipped ball prefab authors `destroyedBySuperShielded`, so a ball
that scans while parked against arena structure **spends itself on it instantly** — a seeded ball
would detonate the moment the world grew near it.

**The nucleus surface is ONE surface serving both sides, and riding it is a property of the
BALL — not of any mode.** The court ball rides it from within (`Sphere` outer containment); the
cytoplasm ball rides it from without (`AstroLeagueBoundary(coreObstacleRadius:)`, a central sphere
obstacle added as an *orthogonal* feature composable with every outer shape, mirroring the existing
`NotchedRing` torus). No second geometry, no duplicated radius.

The ball resolves that surface itself, every tick, from whatever cell it is in
(`AstroLeagueBall.ResolveNucleusBoundary`), so it holds in freestyle, in the menu, and in any
future mode — the same reasoning that puts the ownership lock at the forge (§4.2) and the ball
limit on the cell (above). **Which side is read from POSITION**, not from the strike direction this
field knows, because each regime pushes *away* from the surface (`ContainSphere` clamps distance to
a maximum, `ContainCore` to a minimum): a ball settles into whichever side it is on and cannot
oscillate, and one that gets across by any route is contained correctly with nobody having to tell
it. The side is then **sticky behind a dead band** of one ball radius plus one tick of travel at
top speed — the largest a ball can be past the surface without having genuinely left. Without it a
court ball that ended a tick just past the wall it was reflected off would re-classify as *outside*
and be ejected, so the containment would leak balls at exactly the moment it was working;
`nucleusReleaseGraceSeconds` is what carries a struck embed across that band deliberately.

This is what a mode gets for free: **Scarab Scramble installs no boundary at all** — its court IS
the nucleus, so `Cell.SetNucleusWorldRadius(courtRadius)` builds it. It used to push a matching
sphere onto every ball it adopted, which made a platform behaviour read as a mode feature while a
ball forged anywhere *else* bounced off nothing. `AstroLeagueBall.SetBoundary` survives as the
override for a court whose shape a nucleus radius **cannot** express — Astro League's polytopes,
whose nucleus is mesh-morphed to match. Tuning for the cytoplasm half is
`AstroLeagueSettingsSO.cytoplasmOuterFraction`, beside its siblings `outsideNucleusDragMultiplier`
/ `Falloff`; it is deliberately **not** on `ScarabNucleusFieldConfig`, because containment belongs
to every ball rather than to the ability that seeded one.

**Read `NucleusVisualWorldRadius`, never `NucleusWorldRadius`.** The latter reports **0** whenever a
mode has declared the nucleus play geometry rather than a territorial claim
(`NucleusIsControlZone = false` — which both Scramble and Astro League set), because that field
answers "how big is the claim", not "how big is the sphere". The ball needs the shape.
`Docs/ECOSYSTEM.md §25.1`.

**Ownership composes with §4.2 rather than special-casing it.** A seeded ball is minted through
`ScarabBallForge`, so it is ownership-locked from birth like every other forged ball: it is that
Scarab's, and an enemy who wants it must **dash-steal** it exactly as they would any ball — in the
same contact that knocks it loose.

**Platform-law compliance.** Nothing is culled and nothing ages out: at the embedded cap the seed
clock *pauses* (not creating mass is allowed; aging it out is not), and the overload is an
**active, player-caused** removal — the same class as a vessel ability firing, never a timer. Every
ball still leaves through a detonate-then-despawn beat, so continuity of existence holds for all of
them at once.

Tuning is one asset, `Resources/ScarabNucleusFieldConfig` (`ScarabNucleusFieldConfigSO`). Code:
`ScarabNucleusSeeder` (the vessel component — "is it time, which cell am I in") and
`ScarabNucleusField` (the per-cell server book — embedded caps, nucleus entries, the overload).
Verbose telemetry rides `CSLogChannel.ScarabNucleus`, off by default.

### 4.7 The held-drift GRAPPLE — RETIRED

**Shipped 2026-09-04, removed 2026-09-07.** With the drift fully held, a hull that touched a ball
stuck to it and swung around it on a parametric orbit; releasing the drift flung the ball along the
swing. It worked exactly as specified — the carry, the aim, the camera and the netcode all did what
they were designed to do — and play-testing found it **wasn't fun**, which no amount of tuning was
going to fix. Its replacement, a held-drift REVERSE modifier, lasted two playtests before the
control itself was rejected. It was then re-cut as the **phase grab** on its own button, and that
was cut in turn (§3.8) — three shapes of one idea, all retired. Only the blast half survives, as
the plate's mirror image (§3.9).

Do not rebuild it from this section. What is worth carrying forward, because none of it was wrong:

- **A vessel's pose can be handed to an ability** — `VesselTransformer.BeginExternalMotion` /
  `SetExternalMotion` / `EndExternalMotion`, default-off and bit-for-bit inert for anything that did
  not use it. Deleted with the mechanic (nothing else called it), and the finding inside it is
  fleet-wide: **the exit velocity must be the driver's OWN last write, replayed** — reconstructing it
  from `VesselStatus.Course × Speed` bakes in `throttleMultiplier`, so a vessel released while a
  danger-prism slow was live had the debuff folded into its base speed and multiplied again the next
  frame. *A value a system PUBLISHES is not the value it INTEGRATES.*
- **A spinning vessel must not spin the camera** — the anchor hold, which kept the camera's
  distance, stopped deriving position and roll from the vessel, and looked at the ball instead. Also
  deleted. Two transferable findings: blend at the **INPUTS** (desired position, look-at, up) so the
  existing SmoothDamp/Slerp carries the transition rather than a second smoothing model; and *"the
  camera's x axis lies along the orbit axis"* and *"the camera sits in the plane the hull is swinging
  in"* are the **same statement**, so aligning an axis is a constraint on where the camera IS, not
  only on its roll.
- **An edge and a level are not interchangeable across a tick.** A `NetworkVariable` only carries the
  value it holds when the tick serialises, so a hold that drops and returns between two ticks is
  coalesced away and the server never sees it — which stranded a ball as "held" by a hull that had
  already flown off. *To send a transition shorter than a tick, send something that COUNTS.* That one
  is general to every owner→server signal in the project.

---

## 5. The switch

> **2026-10-27 (Garrett): a switch is always placed around an ELEMENTAL CRYSTAL, in every game.** This is
> part of the Scarab's kit (`ScarabSwitchAnchors`, called by `PlaceSwitchActionExecutor` before any mode's
> resolver). It is no longer a flora-heart assist that falls back to free placement. Any Charge, Mass, Space or
> Time crystal anchors a ring, in any state: a free pickup, a flora heart, or a heart still embedded in a living
> fauna. Omni crystals never do. With no elemental crystal on the flight path (within `anchorReach`, floored at
> 10 u), the press is refused and nothing is spent. The ring is placed where the crystal is at the press and does
> not follow a fauna that carries it away.

The Scarab's placeable structure is **not** a wall. It is a **curved, directional switch** — a
ring with a mouth and a curved deflecting panel, placed ahead of the vessel on the A button, with
its size and shape governed by the Mass element (§7).

A switch does **two jobs at once**, and every interesting decision comes from their interaction:

1. **It deflects.** The curved panel bats balls off their line. Aimed one way it funnels shots
   toward a goal; aimed the other it is a defensive backboard that turns an incoming shot away
   from your own net. Direction and curvature are the whole skill of placement.
2. **It pays.** A ball that threads the mouth triggers the switch: the placer receives **energy**
   (which is to say, progress toward the next ball) and the switch is **destroyed**.

**The ring is drawn in this switch's DOMAIN prism material** (`ToyFactory.AddSwitchRing` with
`ToySwitchSignal.Domain`) — the same asset the dais prisms it pays out are laid in, so the two
cannot drift, and the same builder every freestyle toy's ring comes from. The theme reaches it by
`PlaceSwitchActionExecutor` `[Inject]`ing `GameDataSO` (the vessel is DI-injected on spawn, the
same door `ScarabCavitationBlast` on this hull already comes through) and handing it to
`ScarabSwitch.Build`; the class carries no per-domain palette of its own.

This is also the **one domain-coloured switch outside the freestyle toybox**. There, a
domain-coloured switch is reserved to the things that hand you that domain (the Domain Changer,
the painting's stroke gates — `Docs/ToySystem/ARCHITECTURE.md` § "What a switch's SHADER says").
Here the colour names the domain the switch *belongs* to instead, and that is safe only because
nothing in this mode changes a pilot's domain, so the two readings never share a screen. It is
allow-listed in `ToySwitchVocabularyTests` with exactly that reason.

**Any ball triggers it — friendly or enemy.** This is the design's best idea and it should not be
softened — and since 2026-09-05 it is finally LOAD-BEARING somewhere: `GameModes.Tollway = 48`
scores exactly this event (`_Scripts/Controller/Arcade/TOLLWAY.md`), reading the payer off the
SWITCH rather than the ball: because an enemy ball threading your switch still pays *you*, switches are worth
placing where the enemy's balls will go, i.e. defensively, in front of your own goal. The
defensive play and the economic play are the same play. A player who ignores defence starves.

**The technical crux — a prism can never bounce a ball.** The ball's collider excludes the
`TrailBlocks` layer outright, and its prism interaction is a spatial-index sweep that *eats*
mass with a drag multiplier: it has no reflection path against prisms at all, and the only
surfaces it bounces off today are the analytic arena boundary and vessels. So a switch made of
plain prisms would be a *speed bump*, not a deflector, and the entire "curved panels deflect
balls" mechanic would silently not exist. The switch must therefore be a **structure with an
analytic deflecting surface** — the same class of thing as the arena boundary, whose curved
inward-facing planes already reflect the ball correctly — while its *visual body* is prisms
(domain-coloured, blooming in, grazeable by fauna, a citizen of the mass economy). Recommended
shape: a mode-side `Switch` object owning (a) a curved reflector the ball resolves against, and
(b) a mouth-crossing detector — which is precisely what `AstroLeagueGoal` already is, so the
switch is a **player-placed goal that pays energy instead of points**. That reuse is the answer
to "work through the fundamentals" here; the alternative (teaching the ball to bounce off a new
prism class) is a much larger platform change for one consumer.

The goal detector is genuinely close to reusable — it disables its own collider and detects by
polling, its mouth is just its transform position, and `Configure` **already** accepts an
explicit inward normal, a per-instance mouth radius, and a `passThrough` mode that scores on
centre-crossing rather than against a back wall (all three were added for the central-goal
layout). Four couplings have to be broken for a player-placed instance: the controller
**overwrites goal positions and re-configures them** on every match-config change (so a placed
ring would be stomped); registration is a fixed serialized list indexed by domain with no
register/unregister API; the controller back-reference is serialized; and the ring's *visual* is
drawn separately by the arena, so a placed switch needs its own body (which is the prism pane
anyway). Its report hook detonates the ball and triggers the whole celebration — a switch wants a
different outcome.

Placement: on the **course**, not the nose (mid-drift you throw the switch where you are
*going*), at a base distance ahead *(proposal: 150u — the mode's own kickoff-line distance)*.
Bricks spawn through the pooled `PrismEventChannelWithReturnSO` channel the skyburst
block-creator uses, and **bloom in** on the prism clock (`AdmitTargetScale` + `TargetScale` +
`SetGrowthRate` — the one growth engine; never tween scales).

Cost: one **switch charge** *(proposal: 3 charges, refilled by crystals alongside energy — or a
single shared meter, §15)*.

> **Superseded (2026-08-18).** This section used to say bricks "claim occupancy via
> `PrismSpatialIndex.TryReserve`" and are "**plain**: never super-shielded … and not shielded".
> Both have been overtaken by §5.1 below, deliberately and for stated reasons — the reservation
> because it is a per-peer VETO on an authored structure, and the tier rule because §4.1b turned
> out to make each tier mean something different and worth having. Do not restore either from
> this paragraph.

### 5.1 The payout — a scarab-wing DAIS

A struck switch does not scatter prisms outward. It raises a **rosette**: **super-shielded sun
cores** ringing the spent switch (five at the shipped tuning), each **WRAPPED** by a mirrored pair
of wings. A wing is a **fan about its own sun** — every blade a radial spoke from it — and the
pair's two wings **begin together on the inboard axis**, their first blades long spars running back
to the switch ring, then sweep apart around the sun and close into a **C that opens away from the
switch**. So the wing starts where the ball threaded the switch and grows outward until it has the
sun in its crook. Geometry: `ScarabWingDais` (pure closed-form, no scene dependency); shape:
`ScarabWingDaisSettings` on `PlaceSwitchActionSO`; tests: `ScarabWingDaisTests`, which are the
gate on any retune.

> **Superseded (2026-08-24).** This paragraph described the Vogel-spiral interior fill's
> `BlowOutInterior` blast, which no longer exists — see STATUS UPDATE 3. The mouth is simply
> never occupied: the ring blooms in empty and stays that way until struck, so the dais rises
> around a clear ring with nothing to blow out first. Kept below for the record of *why* an
> active-removal design was chosen over decay, which still governs anything conserved-mass this
> vessel places in the future.

**The mouth used to be cleared on the strike.** The switch's own membrane — the Vogel-spiral
interior fill inside the ring — was blown out along the ball's velocity when the ball threaded it,
so the dais rose around a clear ring rather than around the wreck of the switch that paid for it.
That was **active removal, not decay**: a specific ball threaded a specific switch at a specific
instant and the prisms it hit were destroyed by that impact — exactly what would have happened
anyway had they been laid one prism further apart. There was no timer and no cull; an unstruck
switch held its membrane for the whole match. It was `devastate`d because a MASS-5 armoured body
had to go with the switch instead of shedding its shield and standing there in the middle of the
rosette.

**Four shape rules, all asserted rather than eyeballed.** The wings **begin at the switch ring**
(`EveryWingBeginsAtTheSwitchRing` — the nearest prism in the whole rosette is a blade 0; it stops
outside the mouth a ball threads, and it starts within a quarter of the rosette's own radius, which
is the form that survives tuning: `WingRootReach` says how near, and `WingHalfGapDeg` swings the
spar's tip off-axis on top of it); each pair **wraps its own sun** (`EveryPairWrapsItsOwnSun` —
measured as the angle its blades span *seen from the sun*, the only reading a wing merely passing
nearby cannot satisfy: 288° shipped, and the test demands over 180° and under 360° so the C keeps
its mouth); the sun sits **clear inside** the ring of blade roots
(`TheSunSitsClearInsideTheHoleItsWingsWrap`); and every sun **aims a spike at the switch**
(`EverySunAimsASpikeAtTheSwitch`).

The spar's length is **derived, never authored**: `WingRootReach` states where its tip lands as a
multiple of the ring radius, and `BuildWing` solves the length from the sun radius and the hole. So
"the wings begin at the ring" is one number, and it cannot drift away from the geometry that
realises it.

#### Nothing overlaps, and it is TWO arguments rather than one

`ScarabWingDaisTests` proves it with an exact separating-axis test over every pair of prisms, using
the silhouette each one actually presents — a rectangle for a plain or danger blade, a **rhombus**
for a shielded one, the stella's eight-point hull for a sun. A box-based check would pass a rosette
whose diamonds were fusing. But the *reason* it holds is two separate constructions:

| between | why they cannot meet |
|---|---|
| blades of one wing | they are spokes from one centre, stepped apart by the sum of their own root half-angles plus `BladeGapDeg` |
| pairs | every blade is clipped to `ScarabWingDais.SectorLimit` — the longest it can be and still lie inside its pair's own `360/PairCount` wedge |

The sector clip is the stronger of the two and it is worth naming as an invariant: **a pair
physically cannot reach its neighbour, whatever the dials say.** `SectorConfinementHoldsEvenWhenThe
BladeDialsAreAbsurd` asks for blades four times longer than the rosette's own radius and still finds
zero inter-pair contact. ⚠ The clip is applied **last, after the length floor** —
clamping *up* to `BladeMinLength` afterwards lets a generous floor push a blade straight back out of
its sector, and the whole confinement argument stops holding for reasons no dial announces.

#### The octahedra open the fan — the tier pattern IS the shape

| neighbour of | stand-off it demands | at the shipped numbers |
|---|---|---|
| a plain/danger blade | its root CORNER: `atan(halfWidth / hole)` — and no more however long the blade is | ≈ 2° |
| a **shielded** blade | its root POINT with faces sloping at `atan(w/L)` from the axis, so a flush neighbour stands off by that whole angle | 4°–9°, rising as the blades shorten |

So the wing takes a big visible step at every hinge and small ones everywhere else: the curve is
*placed* (wherever a shielded blade goes) and never tuned. Shielded blades also cap both ends of
every wing, which is what gives the curve a beginning and an end. Everything between them alternates
**plain → danger**.

⚠ **The exception is honest and worth naming.** On the **inboard spar** the octahedron is a needle
— `atan(2.4 / 71)` is under two degrees — so blade 0's cap does *not* open anything; it is an accent
marking where the wing begins. The mechanic belongs to the wrap, and it **strengthens as the wing
closes**, because a hinge's stand-off is `atan(w/L)` and the blades are shortening. Measured along
the shipped wing, each hinge opens this much more than the plain step beside it:

| hinge | 4 | 8 | 12 | 16 | 20 |
|---|---|---|---|---|---|
| ratio | 1.17× | 1.30× | 1.33× | 1.33× | 1.62× |

`TheFanOpensWidestAtTheOctahedralHinges` asserts every hinge beats its neighbours *and* that the
last one beats the first by 1.2×, rather than pinning a single ratio that a width retune would
break for the wrong reason.

`HingeWidthScale` is how much wider a hinge is than the plain blade beside it, and it is the
curvature dial: a fatter wedge opens the fan further around the sun without touching a single
feather's width (`HingeWidthScaleOpensTheFanWithoutTouchingThePlainBlades`).

#### The wing's silhouette is a curve, not a wedge

Blade length falls as `((1 + cos θ)/2)^BladeTaper` from the spar to the tip — a cardioid in the fan
angle. That matters because the sector clip would otherwise draw the *wedge*: a length that only
ever hits the clip traces the two straight sector boundaries and the rosette reads as a ten-pointed
star of pie slices. The taper keeps the tips on a curve and lets the clip be what it should be — a
guard that almost never fires.

#### Every sun points AT the switch it rings

A sun core is a stella octangula, so its eight spikes point at the **cube corners**. The dais aims
its **(1,1,1) body diagonal** inboard (`ScarabWingDais.SunCornerAim`, the minimal rotation taking
the unit body diagonal onto local +z, composed inside the sun's own frame before the look
rotation), which puts one spike exactly on the line from the sun to the spent switch. Every sun
therefore points at the thing it rings — the one direction in the rosette that means anything —
and reads in plan as a hexagon rather than a square, because a cube seen down a body diagonal *is*
a hexagon.

⚠ **The aim costs clearance, and that is the trap to remember.** An axis-aligned sun reaches
`CIRCUMSCRIBING_SCALE·√2/2` in the dais plane; aiming a spike puts the corner that used to sit 45°
out of the plane **into** it, so the in-plane reach becomes the **full circumradius** — 22.5% more.
`SunInPlaneReach` is that number and `SunClearance` reports the margin left inside
`WingHoleRadius`. A rotation nobody costed is a collision.

It also changes what the sun's SILHOUETTE is, which matters to every overlap check downstream. The
stellation's convex hull is exactly the cube its spikes corner, so the outline is the hull of those
eight points under the sun's own rotation (`ScarabWingDais.SunSpikeTipsPerEdge`). The hard-coded
octagon of alternating axis and corner radii that preceded it was only ever the outline of an
*axis-aligned* sun — keep it and every SAT check would be measuring a shape the game does not draw.

#### What each tier does to a ball (SCARAB.md §4.1b)

| tier | to a BALL | to a PILOT |
|---|---|---|
| plain | eaten; costs speed in proportion to volume | nothing |
| shielded | shield popped, prism left standing, **no speed lost**; a forged ball is *turned* | nothing |
| danger | identical to plain — the code forbids a per-tier drag multiplier | slow + all-element debuff + boost reset |
| sun core (super) | inert to the match ball; a **forged** ball dies on it and strips the super-shield | nothing |

#### Sizing a shielded prism, and the mistake to never make twice

Both shield meshes are built from the box HALF-extents × `CIRCUMSCRIBING_SCALE` (3), so a prism of
full size `S` gets a semi-axis of `1.5 S` — **three times the box's own extent**. But the two tiers
put their vertices in different places, and that is where the first pass went wrong:

| tier | mesh | vertices at | axis extent | **apparent (circumsphere) size** |
|---|---|---|---|---|
| shielded | octahedron | `(±1.5S, 0, 0)` &c — **ON THE AXES** | `3S` | `3S` |
| super-shielded | stella octangula | `(±1.5S, ±1.5S, ±1.5S)` — the **CUBE CORNERS** | `3S` | `3S·√3 ≈ 5.196 S` |

So a sun core sized by its *bounding box* renders **73% too big**, and no axis-extent measurement
can see the error. `ScarabWingDais.SunApparentFactor` is `CIRCUMSCRIBING_SCALE × √3` and
`SunApparentDiameter` states **the sphere the spikes reach** — the size you SEE — with the cube
derived from it. `SunInPlaneReach` is a third number again (`CIRCUMSCRIBING_SCALE × √2 / 2`), the
in-plane spike reach the wing's hole has to clear; `SunClearance` reports the margin and the Dais
Lab refuses to write a setting where it is negative.

Conversely `ShieldedFit = 1/CIRCUMSCRIBING_SCALE` shrinks a shielded blade so its octahedron
occupies exactly the plain blade's envelope — uniformly, so the blade's aspect (and therefore the
angle it stands its neighbours off by) is exact. Without it a tier change would be a *size* change
and every hinge blade would be triple-length. `Docs/ECOSYSTEM.md §35`'s "fit the PRISM, never the
pattern".

#### Four laying rules, each of which was a live defect

1. **`AdmitTargetScale` goes AFTER `Initialize`, not before.** `Initialize` → `ResetState` →
   `RestoreAuthoredScaleWindow()` undoes any widening and then re-clamps the target against the
   restored window. The interactive prism pool's window is `(0.5,0.5,0.5)..(40,10,10)` and the dais
   states blades over 90 long and 0.33 thin, so getting this backwards is the difference between
   the authored rosette and a field of 10-unit stubs — silently, with no error anywhere.
2. **`ChangeTeam`, never the `Domain` setter**, which routes to `SetInitialTeam` and is a no-op
   once the team is non-Blue; a pooled prism arrives wearing its last life's colour.
3. **Kind flags cleared before `Initialize`.** The Interactive pool path does not reset them (the
   Boost path does) and `Initialize` re-engages whatever it finds.
4. **No occupancy reservation.** `TryReserve` answers from each peer's OWN live prism set, and a
   switch is rebuilt independently on every peer from a replicated input event — so a reservation
   is a per-peer veto on an authored structure. `BoostRingBuilder` does not reserve either.

The rosette is laid **over several frames**, ordered root-outward (every wing's blade 0, then every
wing's blade 1, …) with the ten suns igniting LAST — so the payout reads as twenty spars striking
out from the spent switch and then closing around their suns, and a 255-prism burst never lands in
one frame.

#### Cost, measured from the shipped generator (ring radius 20)

| quantity | value |
|---|---|
| prisms per dais | **255** (5 pairs × 2 wings × 25 blades + 5 suns) |
| tiers | 90 plain / 90 danger / 70 shielded / 5 super-shielded |
| box volume | **50,773** (≈ 3,173 nominal-16 prisms) |
| shielded / super-shielded prisms | **75** (70 + 5) — **collider-free**; a shield swaps the mesh and the mass, never the collider |
| LOD-cullable BoxColliders | **255** (every prism on the dais) |
| planar band | **28.5 → 155.3** (ring 20; Astro League's court radius ≈ 392) |
| wrap per pair | **288°** around its sun (144° per wing), opened at six hinges |
| longest / shortest blade | 70.7 / 17.3 |
| sun clearance inside its hole | 4.0 (in-plane spike reach 20.0 vs hole 24.0) |
| overlapping prism pairs | **0** (exact SAT over the real shield silhouettes, sun hull included) |
| blades outside their own pair's sector | **0 / 250** |
| prisms inside the switch ring | **0** |

Everything scales with the ring radius, so **Mass grows the whole rosette with the switch** and
there is still exactly one size dial. `BladesPerWing` and `PairCount` are the cost dials —
`BladesPerWing` is also the wrap dial, since every blade adds its own stand-off to the sweep;
`HingeWidthScale` and `HingeEvery` are the curvature dials; `BladeThickness` is the cheapest volume
dial (it is the axis nobody looks along); `WingRootReach` decides where the wings begin and
`SunRadius` sets the whole rosette's scale.

⚠ **`SunRadius` and `WingHoleRadius` are SOLVED, not styled.** Every pair has to fit beside its
neighbours and each sun has to fit inside its own hole, so changing a blade dial moves that
solution — re-run `ScarabWingDaisTests`, which will fail rather than ship a rosette that clips.
(The parametric **Dais Lab** that solved the shipped tuning was retired once it landed; the offline
harness that ran its checks headlessly is recorded in the `asset-surgery` skill, and rebuilding it
is a morning's work if the shape is ever re-opened.)
`ScarabWingDaisSettings.Default` is kept **in step with `PlaceSwitchAction.asset`** for the same
reason: a default that has drifted from the shipped asset means the tests are guarding a shape
nobody plays.

⚠ **Known, pre-existing, NOT fixed here: the switch diverges across peers.** The charge gate is
evaluated against the per-peer, non-replicated `ResourceSystem` meter, and `PlaceSwitch` returns
before creating the GameObject — so on a peer whose meter is empty the switch, its body and its
dais simply do not exist, forever. The in-repo precedent for the fix is `NetElementUnlocks` on
`R_VesselActionHandler`. Placement centre and axis also differ by (latency × speed) because each
peer reads its own interpolated transform.

---

### 5.2 The cooldown — why the switch was single-use, and what refills it now

**The defect.** `Scarab.prefab` authors two resource meters; the second, "Switch Charges", shipped
with `resourceGainRate: 0` and `initialAmount: 0.34` — one charge out of the three-charge meter
`PlaceSwitchActionSO.chargesPerFullMeter` authored *at the time* (a switch cost 1/3 of it; the
bank is retired and both are **1** today, see "ONE RING AT A TIME" below — this paragraph describes
the defect as it shipped, not the asset as it stands). The only thing in the
project that ever put a charge back is `ScarabSwitchChargeByCrystalEffect` (+0.334), and
`ScarabImpactorDataContainer` wires it into the four **elemental** crystal branches —
`vesselMassCrystalEffects`, `vesselChargeCrystalEffects`, `vesselSpaceCrystalEffects`,
`vesselTimeCrystalEffects` — and deliberately **not** into `vesselCrystalEffects`, the OMNI branch,
which this vessel leaves empty because its skimmer forges omni crystals into balls before the hull
reaches them (`ScarabBallForgeBySkimmerCrystalEffectSO`, §4.1).

Both Scarab arenas stock omni crystals. Astro League's contested anchor crystal is omni; Scramble
runs `CrystalCountMode.PlayerCountPlusExtra` on omni crystals *because forging balls is the mode*.
Elemental crystals appear there only as fauna hearts, once the cleanup crew is released at
Restless. So the refill path existed, was correctly authored, and was **unreachable in the two
places the vessel is played** — the switch was a one-shot, and the closed loop §5 describes
("crystals make balls, balls through switches make energy, energy makes balls") could never turn
more than once.

*Generalisation worth carrying: an ability refilled by a resource its own mode converts into
something else has no refill at all. Check what the ARENA actually stocks, not what the container
is wired to.*

**The fix.** `PlaceSwitchActionSO.rechargeSecondsPerCharge`, applied by
`PlaceSwitchActionExecutor.Update` as a smooth per-frame trickle. The meter starts full. The
crystal grant is untouched and still stacks: a Scarab that collects elemental crystals re-arms
faster than one that does not, which keeps the authored effect meaningful instead of retiring it.

**ONE RING AT A TIME (2026-09-06).** The first cut of the recharge shipped a **three-charge bank
on a 20 s cadence**, and that made the interesting decision *when to spend the stack*: a pilot who
banked could answer a rival's ring by planting three of their own, and a ring you can replace every
twenty seconds is a consumable rather than a commitment. Both halves are now **1** —
`chargesPerFullMeter 1` (the meter IS the single charge) and `maxLiveSwitches 1` (one ring standing
in the world) — on a **60 s** recharge. Every press is now a commitment to a *place*, which is the
decision §5.3's anchor rule exists to create; without the ceiling the anchor rule only constrained
*where* while the bank still let you cover three wheres at once.

**What keeps the loop turning is the refund, and it does more work now than it did.**
`chargeRefundOnThread` is 1 and the cost is the whole meter, so a ring somebody threads — anybody,
which is §5's whole idea — re-arms you **instantly**, and only a ring nobody uses costs you the
full minute. The recharge is therefore the price of a *bad* placement, not the cadence of a good
one. The failure case to watch in play is the pilot whose ring nobody threads: they spend a minute
with no scoring surface at all, and if that reads as being locked out rather than as having made a
bad call, `rechargeSecondsPerCharge` is the lever (a vessel number, so it moves freestyle, Scramble
and Tollway together). Tollway re-derived its toll target 8 → 4 in the same pass for exactly this
reason — a toll is several times the work it was.

**Why the cadence is authored on the ACTION, not on the meter.** `ResourceSystem` already has a
per-second `resourceGainRate`, and setting it to `1/60` would have been a one-line asset edit. It
was rejected for three reasons: the meter's gain coroutine ticks at **1 Hz**, so a charge would
arrive up to a second after it was earned; the number would live on the vessel prefab, a long way
from the `chargesPerFullMeter` cost it is the counterpart to, where nobody reading the ability will
find it; and it would make the meter's fill a *second* author of a quantity the action already
owns — the multiple-writers trap CLAUDE.md records against the Dolphin's boost. `resourceGainRate`
stays **0** and the action SO is the single author of both the cost and the cadence.

**Why it is not element-scaled.** Mass already owns this ability's one parameter (the ring
aperture) and Charge already owns a cooldown (the cavitation blast, §3.4). Scaling the recharge on
either would double-dip that element or put two unrelated meanings on one flower, so the cadence is
a flat authored number — the same ruling §7 makes for `placementDistance`.

**A pilot holds at most `maxLiveSwitches` (**1** since 2026-09-06) unspent switches.** An unstruck
switch lives for the whole match by design — nothing expires, nothing is culled — which was harmless
when a pilot could place one and is not harmless when they can place one every twenty seconds
forever. At the shipped ceiling of 1 the rule below fires on the pilot's every second placement, so
it is the common path rather than the edge case it was written as. Freestyle makes
that literal: there is no match end, so an unbounded placer would silt the lava lamp with rings. So
placing past the ceiling **retires that pilot's oldest standing ring**
(`PlaceSwitchActionExecutor.RegisterAndEnforceCeiling` → `ScarabSwitch.Retire`). Three properties
make that legal rather than a timed cull:

- The removal is caused by **this placement** — a player putting one switch too many into the world
  — never by a clock. It is the same argument, and the same shape, as the ball's cell overload
  (`AstroLeagueBall.DetonateAllLooseInCellServer`, §4.6).
- **Nothing conserved is lost.** A standing switch is a generated ring mesh in the domain prism
  material (`ToyFactory.AddSwitchRing` → `AddRingBody`), not prisms — the ring has carried no prism
  mass since the interior fill was retired (STATUS UPDATE 3). The dais is the only prism mass a
  switch ever creates, and a retired switch pays **no dais**, because nothing threaded it.
- **Continuity of existence still applies**: the ring shrinks away over `retireSeconds` (0.5 s)
  rather than blinking out.

**What this does to the volume ladders — nothing, and here is why.** §8's Astro League ladder and
Scramble's are both derived from **spent** switches (50,773 volume per dais), not placed ones, and
a switch only pays out when a ball threads its mouth. The recharge raises how many switches can be
*standing*, which costs no volume at all; it raises the ceiling on daises only to the extent that
players actually thread more of them. The ladders are therefore left as authored, and the first
playtest question is whether Restless now arrives sooner than §8 intends.

**Known limitation, pre-existing and not fixed here: a switch can be missing on a third peer.**
Placement rides the action handler's `SendButtonPressed_ServerRpc` → `ClientRpc`, so `PlaceSwitch`
— gate, spend and build — runs on **every** peer against that peer's own meter, and the peers only
agree a switch exists if their meters agree. The recharge is symmetric (every peer accumulates the
same elapsed seconds) and the spend is symmetric (every peer performs it), so this change makes the
meters agree *more* than they did. The remaining asymmetry is the crystal grant: an elemental
crystal resolves server-side and its vessel effects are replayed only onto the **owner**
(`CrystalManager.ReplayVesselCrystalEffects`), so in a match with three or more machines a third
peer can be a charge short and refuse a switch the placer built. Gating only the owner would be
**worse**, not better: the owner sends the RPC and then executes it from the ClientRpc like everyone
else, so an owner-side refusal arrives too late to recall the switch the other peers have already
built, turning a missing ring into a ghost one. The real fix is a can-this-action-run veto on
`ShipActionSO` consulted in `R_VesselActionHandler.OnButtonPressed`, **before** the RPC goes out —
a small shared-handler addition that would serve every future costed ability, and a deliberate
follow-up rather than a scope creep on this one.

| knob | asset | shipped | what it does |
|---|---|---|---|
| `rechargeSecondsPerCharge` | `PlaceSwitchAction.asset` | **60** | seconds to earn the charge back; 0 restores crystal-only refills |
| `chargesPerFullMeter` | `PlaceSwitchAction.asset` | **1** | charges the meter holds; cost = the WHOLE meter |
| `maxLiveSwitches` | `PlaceSwitchAction.asset` | **1** | unspent switches one pilot may have standing |
| `chargeRefundOnThread` | `PlaceSwitchAction.asset` | **1** | a threaded ring refunds the whole meter, so a used ring is free |
| `retireSeconds` | `PlaceSwitchAction.asset` | **0.5** | how long a retired ring takes to shrink away |
| `initialAmount` (Switch Charges) | `Scarab.prefab` | **1** (was 0.34) | the bank starts full |
| `anchorReach` | `PlaceSwitchAction.asset` | **70** | how far off the flight path a plant's heart may sit and still anchor the ring (§5.3); 0 disables anchoring |

**The recharge is DRAWN on the Mass card.** `ScarabHUDController` pushes
`VesselHUDView.SetAbilityCooldown(Element.Mass, remaining01)` off the same `OnResourceChanged` event
it was already subscribed to, so the fleet's clockwise depleting veil sweeps over the switch icon
while the bank is empty and clears — with the lockup's ready flash — the instant the first charge
lands. No polling and no second clock: the meter IS the cooldown.

The two readouts on that card answer different questions and it matters which is which. The **pip
count** says how many rings the pilot HOLDS; the **veil** says whether the button does anything if
pressed right now, so it is clear whenever ≥1 charge is banked even though the meter is still
filling toward the next. At the shipped `chargesPerFullMeter 1` those two collapse onto the same
moment and the veil carries the whole answer — but the split is kept rather than simplified away,
because the count and the readiness are different questions the day anything reintroduces a bank.
`ScarabHUDController.switchChargesPerFullMeter` must track the action SO (it is authored on
`Scarab.prefab`, so the C# default alone is not enough — an instance override beats the class).
That is the fleet's meaning of a veil and deliberately not "progress toward
the next charge" — a tank of three cannot say both on one dial (the split CLAUDE.md records for the
Sparrow's rocket bay), and a veil drawn over a button that works is the one reading a player cannot
recover from.

⚠ **A field added to an existing `.asset` deserializes as ZERO**, and for the recharge zero means
*disabled* — which is exactly the state this section exists to end. **`anchorReach` is the second
field with that hazard and the same answer**: zero disables anchoring, so a Scarab would go back to
planting rings wherever the nose points and Tollway would refuse every press. All five new fields
are written into `Assets/_SO_Assets/VesselActions/Scarab/PlaceSwitchAction.asset` explicitly;
`PlaceSwitchActionSO.OnValidate` repairs the two where zero is nonsense (a zero ceiling would refuse
every placement, a zero retire time would make a ring vanish) but deliberately leaves the recharge
and the reach alone, because zero is a real authored choice for both and `OnValidate` does not run
in a build.

### 5.3 A ring is grafted onto a LIVING PLANT'S HEART

**The vessel snaps its switch onto a flora crystal.** `ScarabSwitchAnchors.TryResolve` finds the
nearest free plant heart within `PlaceSwitchActionSO.anchorReach` (70u) of the SEGMENT from the
ship to the projected ring centre, and `PlaceSwitchActionExecutor` plants there instead of at the
projected point. It happens in **every arena a Scarab flies in**, with nothing wired: an arena with
no flora in reach places free, exactly as before, so freestyle and Scarab Scramble — neither of
which authors any flora — are byte-for-byte unchanged.

It exists because **placing a ring anywhere is degenerate wherever a ring scores**. With placement
unconstrained and any ball paying the ring's owner, Tollway was one move — plant a ring in front of
your own ball, nudge it through, repeat — and a minigame with no shot to get better at is not
replayable. Anchoring takes away the WHERE and leaves the pilot the facing (still the course they
flew in on) and the choice of plant.

**Why the anchor is a flora crystal, and why that is a VESSEL rule.** The first shipped version of
this was a mode-owned socket system — Tollway built, replicated, drew and tested its own seeded
field of emblems. It worked and it was the wrong owner. A flora crystal is the same affordance the
ecology already produces everywhere, and it arrives with four properties a bespoke socket had to be
given by hand: it is **placed by the food web** (so the set is alive — grazeable, and re-seeded);
it is **already drawn** and already a thing a pilot flies at; it is **already replicable**
(`FloraConfigurationSO.NetworkSynced`); and it is a **joustable heart**, so killing an anchor to
deny it — and taking an element level for doing so — is counter-play nobody had to design. The
general rule: *before a mode builds a set of points of interest, check whether the platform already
grows one.*

Two properties of the geometry are load-bearing:

- **Gate the PATH, not the projected point.** The centre is `placementDistance` (150u) AHEAD of the
  nose, so a proximity test on that point is an ANNULUS — admitted 80–220u out, refused at every
  range inside 80, i.e. point-blank, which is exactly where a pilot following a HUD arrow ends up.
  That shipped once and read as a dead button. `FloraHeartRegistry.DistanceToSegment` is the fix
  and `ScarabSwitchAnchorGeometryTests` is the guard.
- **The anchor set must agree across peers if a mode RELIES on it.** A press re-executes on every
  peer and nothing about a placed switch is replicated, so snapping to a discrete set is more
  forgiving than the continuous placement it replaces — but only if the plants agree, and flora
  are per-peer by default. A mode whose scoring depends on the anchors sets `NetworkSynced` on the
  species it seeds (Tollway is the first shipped user of `FloraNetworkSync`). Where the snap is
  only an assist, a disagreement costs nothing.

#### `PlacementResolver` — a mode may still say WHERE

`PlaceSwitchActionExecutor.PlacementResolver` is a static, null-by-default hook a mode installs to
veto or relocate a placement. It now receives the vessel's own `anchored` answer, so the *finding*
is the vessel's and only the *refusal* is the mode's — Tollway's whole resolver is
`if (anchored) return true;` plus a toast. Nothing installs one in freestyle or in Scramble.

Three properties are the contract, and a second mode that installs one inherits all three:

- **It is the sibling of `ScarabBallForge.ForgeGate`**, and makes the same argument: a rule about
  how a MODE uses an ability belongs to the mode. Put it on the vessel and every other arena
  inherits it. (The ANCHORING is on the vessel precisely because it is not such a rule — it is how
  this hull places a structure, in every arena.)
- **It must be a pure function of replicated state.** It is consulted on every peer, because a
  press re-executes on every peer through the action handler's ClientRpc — so a resolver that
  answered differently on two machines would build a switch on one and not the other,
  *permanently*, since nothing about a placed switch is replicated. Tollway's reads only
  `anchored`, itself a function of the replicated flora slot list and `ScarabSwitch.Live`;
  anything that lags (a ball's position, a velocity) has no business in one.
- **It is consulted BEFORE the charge is spent**, so a refusal costs the pilot nothing but the
  press — the same shape as the existing no-charge refusal — and its installer must remove it
  identity-guarded on despawn, because a leaked resolver silently refuses every switch in the
  next scene.

The centre may MOVE (the anchor snap puts it exactly on the heart, which is also what makes
occupancy an exact equality test rather than a fuzzy proximity one) but the AXIS never does: which
way the mouth faces stays the placer's decision, in every mode.

## 6. The energy economy and balance

```
crystals ──► energy ──► BALL (at threshold, inherited velocity, aimed)
                ▲                              │
                │                              ▼
           SWITCH pays  ◄──── any ball threads a switch ────► switch destroyed
```

Authored balance targets from the notes, to be tuned against in playtest:

- **~80% of generated balls should end in a goal.** Below that, balls read as wasted resources
  and the generation loop feels like a tax. This is the number that governs boundary-death
  frequency, arena scale, and how much velocity a fresh ball inherits — and it is measurable in
  a playtest (§14).
- **No generation in the final quarter near the opponent's goal** (§4.1) — the anti-trivialisation
  rule.
- **Enemy balls pay your switches** (§5) — the defensive incentive that keeps players from all
  crowding the enemy net.
- **Multiple balls are chaos on purpose** — party-game lane, not esport determinism (§1).

The whole loop is built from existing fundamentals: crystals (unchanged), prisms/mass (the switch
body), domains (ball ownership), elementals (the four scaling knobs). Nothing here adds a
fundamental or a parallel system, and nothing is removed from the world by a timer.

> **Later (2026-08-18):** the **switch** itself was named as a platform fundamental — *a ring you
> thread, and threading it activates something* — when the freestyle toybox was put on the same
> shape. That is a NAMING of what this section already describes, not a new mechanism the Scarab
> introduced: the ring shape and the mouth-crossing test were already shared with `AstroLeagueGoal`
> and the painting toy's stroke gates. The law that came out of it, and that `ScarabSwitch` already
> satisfies, is **the ring IS the trigger volume, drawn at its own radius** (`CrossedMouth` tests
> exactly `_ringRadius`). See `CLAUDE.md` § fundamentals and `Docs/ToySystem/ARCHITECTURE.md`
> § "The switch".

---

## 7. The four abilities × four elements

Convention: **Space = reach/presence · Time = rate/mobility · Charge = threat/energy · Mass =
size/volume.** One scaled parameter per element; map multipliers pinned to **1** wherever the real
scaling lives on an authored field/`ElementalFloat` (the Dolphin no-double-dip pattern) — Space is
the one row where the map's generic multiplier *is* the carrier, because there is no authored ball
scale to double-dip against.

Map asset: `Assets/Resources/ElementalAbilityMaps/Scarab.asset` (exact folder + name, 4 entries,
`UnlockLevel 5 / RelockBelowLevel 4 / LatchPolicy Relock`).

> **CANON RE-CUT (2026-12-11, Garrett's overnight build; canon findings `finding:tempo-leaks` and
> `finding:scarab-swapped`) — the shipped scalings.** Abilities and upgrades are unchanged; two scalings moved so each
> element reads as its verb (Docs/Canon/grammar.yaml: Time = tempo, Charge = strike, Mass = substance, Space = reach).
>
> | Element | Ability | Scales now | Was |
> |---|---|---|---|
> | **Charge** | Shove | the plate's **width**, ×1 → **×1.5** at Charge 10 (`ScarabCavitationBlast.plateRadiusScale`, replicated level at fire; the length follows the radius) | the shove's cooldown |
> | **Mass** | Switch | the payout **dais** — every wing and sun of the rosette, ×1 → ×2.5 (`switchScale` now sizes the radius the dais is built on); the ring's **mouth is flat** at `ringRadius` 24 | the ring's mouth (and the dais with it) |
> | **Space** | Nucleus Seeding | seeded ball size ×1 → ×4 — **unchanged**, see below | — |
> | **Time** | Throttle | top speed + acceleration as before, **plus the shove's recharge**, 4.25 s → 2.125 s at Time 10 (`cooldownScale`, element Time; same numbers) | — |
>
> *Why the switch keeps its own ability and Mass moved to the dais, not the ring to Space.* The ring radius and the seeded
> ball size each live in their own ability's code path (`PlaceSwitchActionExecutor` sizes the ring, `ScarabNucleusSeeder`
> mints the balls via `ScarabBallForge.SizeScaleFor`), so swapping the two `element` fields would make Mass grow
> Nucleus Seeding and Space grow the Switch: each element scaling the ability under the OTHER mark, which breaks
> `law:hud-promise`. The dais is the switch's only prism mass and already carries Mass 5 (Sun Cores), so Mass sizing the
> dais is substance under its own mark. **Space is left as it was**: Nucleus Seeding owns no reach parameter (it seeds a
> random point on the nearest nucleus, with only an interval, a cap and a sink depth), and Garrett set the ball size on
> Space twice (2026-08-15, 2026-10-29); a reach reading for it needs a design call, not a re-wire. (Space already has
> reach on this hull through the skimmer, `Skimmer.Scale` 30 → 60.) The Time row now also scales a Charge-marked
> ability (the shove's recharge) by the house rule for tempo leaks; the HUD's Charge card still sweeps that recharge.
> The Switch card's ball no longer shrinks with Mass (the mouth no longer grows); a Mass state for the dais is an icon
> follow-up.

> **RECUT (2026-10-29) — the shipped map.** Garrett: Charge controls the blast's debuff, the name
> "cavitation" goes, Charge 5 makes the blast push AND pull, Mass 5 adds the super-shielded prisms,
> Space is the balls seeded on the membrane, the ball forge moves to the omni crystal, drift shows
> beside the row; then: balls are not slowed, Space 5 breaks super-shielded prisms, Snap Dash 5x on a
> 5 s cooldown.
>
> | Element | Ability | Quantitative | L5 upgrade |
> |---|---|---|---|
> | **Charge (1)** | **Shove** (the juke's blast) | **Cooldown** 2.5 s → **1.25 s** at Charge 10 (`ScarabCavitationBlast.cooldownSeconds` × `cooldownScale`, an `ElementalFloat` ×1 → ×0.5 floored ×0.25 on `Scarab.prefab`; re-cut 2026-11-11, see the note below) | **Backdraft** — the plate mirrors about its start plane: push and pull (§3.9) |
> | **Mass (2)** | **Switch** | Ring aperture (`switchScale` 1 → 2.5) | **Sun Cores** — a scored switch's dais raises its super-shielded suns (`ScarabSwitch.LaysDaisElement`); without it only the wings rise |
> | **Space (3)** | **Nucleus Seeding** | Seeded ball size ×1 → ×4 (`ScarabBallForge.SizeScaleFor`) | **Core Breaker** — the ball breaks super-shielded prisms (§4.1b) |
> | **Time (4)** | **Throttle** | Top speed ×0.95 → ×1 (205 → 216 u/s; was ×1 → ×1.5 until the Regatta retune of 2026-11-18, `ThrottleScalerMultiplier` on `Scarab.prefab`), acceleration ×1 → ×2 (`accelerationScale`) | **Snap Dash** — 500 u/s, 5 s cooldown (§3.6) |
>
> The ball forge (crystal at full energy → a ball) is the omni-crystal ability and forges at ×1.
> Cavitation Shear (`DevastatingOverride`) is retired.
>
> **Charge re-cut (2026-11-11, Garrett):** *"scarab charge parameter can switch to the cooldown on its shove plate."*
> Charge's bite on the debuff (×1 → ×2.5, `magnitudeAtFullCharge`) moved in whole petals and was too coarse to tune, so
> Charge sets the shove's PACE again: 2.5 s at rest, 1.875 s at Charge 5, 1.25 s at Charge 10, 3.125 s at Charge −5,
> 0.625 s at Charge 15 (`cooldownScale`). It reads the replicated level when the plate fires and keeps that wait for
> the whole recharge (`_cooldownAtFire`), so a Charge change moves the next wait, never the running one, and the Charge
> card's sweep and the readiness agree. The debuff is the flat priced 1.2 petals per element
> (`ScarabShoveDebuffByExplosionEffect.asset` `magnitudeAtFullCharge: 1`). Tests: `ScarabShoveCooldownTests`.
>
> Everything below this note is REVISION 3, kept for history.

> **REVISION 3 (2026-08-15) — the map below is AUTHORED, not proposed.** Garrett's markup of
> 2026-08-15 named Charge (cavitation blast cooldown, +CHARGE-5 shielded destruction), Mass-5
> (shielded switch prisms), and Space (ball size ×4 at Space 10). Only the Space **L5 upgrade**
> remains an open slot. The superseded proposal rows (Charge = ball-generation energy, "Split
> Shot", "Second Pass", Space = juke reach) are kept only in git history.

| Element | Ability | Quantitative | L5 upgrade |
|---|---|---|---|
| **Charge (1)** | **Cavitation blast** | Blast **cooldown** — `ScarabCavitationBlast.cooldownSeconds 2.5` × `cooldownMultiplierAtFullCharge 0.5` at Charge 10 (authored-cooldown idiom) | **Cavitation Shear** — the blast destroys **shielded** prisms outright instead of only shedding their shields (`DevastatingOverride`, per-use snapshot). Super-shielded mass is still untouchable |
| **Mass (2)** | **Switch** | Switch ring aperture (`switchScale` ElementalFloat 1 → 2.5) | **Armored Switch** — ⚠ **currently a no-op** (2026-08-24): built the switch's interior fill from **shielded** prisms so an opposing ball caromed off it and shed one shield per prism instead of eating through, but that fill is retired (STATUS UPDATE 3) and the ring itself carries no prisms to shield. Needs a new home before this upgrade means anything again |
| **Space (3)** | **Ball forge** | Forged **ball size** — ×1 at rest, **×4 at Space 10** (`ScarabBallForge.BallSizeScale`, a `static readonly` endpoint pair on the forge itself since the 2026-09-18 element-scaling unification; it was `MultiplierAtFullLevel 4` on the map, and that generic channel is gone. Stamped once at forge time, a ball keeps the size it was born with) | **(open design slot)** |
| **Time (4)** | **Throttle** | Top speed of the throttle ramp (`ThrottleScalerMultiplier` ElementalFloat 1 → 1.5, the existing dormant `VesselTransformer` field, enabled) | **Snap Dash** — double-tap the **throttle** (RT) for a burst gap-closer along the nose (§3.6) |

**Snap Dash is the throttle's upgrade, not the dash's.** The right-stick juke (§3.4) is base kit,
always available, and has **no cooldown at all** (`jukeCooldownSeconds 0`) — dodging is mobility and
is never rationed. What is paced is the *cavitation blast* that rides it, and that pacing is the
Charge row. The two are separate on purpose: a recharging blast never costs you the dodge.

**Space's L5 is deliberately unfilled.** Per the design-approval gate an unapproved upgrade is
never invented to complete a map; the notes assign Space the ball's size and name no qualitative
upgrade for it. The Sparrow ships 3/4 upgrades under the same rule.

**One parameter per element — the placement-distance retirement.** The first pass had Space scaling
`PlaceSwitchActionSO.placementDistance` (150 → 300). With Space now owning ball size, that
`ElementalFloat` ships **disabled** and the distance is a flat authored number. Leaving both live
would put two unrelated meanings on one flower.

Upgrade-name collision check (shipped + reserved + retired-on-record): **Cavitation Shear**,
**Armored Switch**, **Snap Dash** are all free.

**Contract-shape note (deliberate deviation, flagged).** Only the switch is a plain
`InputEvents → ShipActionSO` binding. Ball generation is impact-driven (a crystal effect — the
contract's sanctioned unbound case), the juke is a polled `NetworkBehaviour` (the
`BarrelRollController` precedent; the InputEvents pipe cannot carry a direction), and the throttle
is transformer-internal with its map `Input` declared for hint routing only. Named here so the
deviation is a decision on the record rather than something the auditors trip over later. The
juke's HUD hint has no address today — the fix is a hint-only `InputEvents` member plus a
right-stick glyph (§15).

---

## 8. Astro League integration

**Adding the vessel to the mode is one asset edit.** The whole restriction mechanism is the
arcade card's `Vessels` list (`ArcadeGameAstroLeague.asset`, today exactly `[SO_Class_Rhino]`),
read by three enforcement layers that follow automatically: `GameDataSO.SyncFromArcadeGame` →
`AllowedVesselClasses` + launcher clamp, `ServerPlayerVesselInitializer.ResolveSpawnVesselType` →
server-side spawn clamp, and the AI clamp in `ServerPlayerVesselInitializerWithAI`. There is no
mode-local vessel check and none may be added (the mode's own rule). ⚠ **List order is
load-bearing**: `ClampVesselToGame` falls back to `AllowedVesselClasses[0]` for any illegal hull,
and the scene's AI data authors Squirrel — clamped to Rhino today *because Rhino is index 0*.
Append the Scarab; do not reorder.

**Unlike the first pass, the Scarab is not fenced to the mode** (§1) — it also belongs in the
hangar list, the vessel-changer toy's collection, and any other card design wants.

**The court protects itself.** The play boundary is collider-less analytic math; the only
mode-authored prisms are 480 **super-shielded** edge-lining prisms, which no-op damage and
consumption and **destroy any explosion that touches them**. A juke-cone (if adopted) into the
lining is eaten by the court; balls ignore super-shielded mass entirely. Nothing to author.

**Crystals on this pitch** feed ball generation with no new spawners: the mode's single neutral
anchor crystal respawns *inside* the court (a contested midfield prize — now the ball source,
which makes it far more interesting than it is today), and fauna drop elemental crystal hearts at
their death positions, on-court once the cleanup crew is released at Restless+. Charge income
therefore rises exactly when the pitch is crowded, which is emergent from the food web rather
than authored.

**The volume ladder has been re-authored for the Scarab.** It was written for Rhino trail (~0.75
volume/prism) — Restless at LiveVolume 30,600 over a 30,000 super-shielded lining floor, a **+600**
gameplay band — and the Scarab's placed mass dwarfs that. A switch cycle now nets exactly the
**dais**: the body's 840 goes UP when the switch is placed and comes back DOWN when the ball blows
the membrane out, so a spent switch leaves **50,773** volume across **255** prisms and at most one
live switch's 840 rides on top of it. The mode scales its ladder to the vessel it was opened to
(the minigame yields to the vessel, not the other way round):

| gate | was (Rhino) | now | = |
|---|---|---|---|
| `RestlessEnterVolume` | 30,600 | **182,000** | 30,000 lining floor + 3 spent switches |
| `RestlessExitVolume` | 30,450 | **180,000** | |
| `FrenzyEnterVolume` | 32,000 | **385,000** | floor + 7 spent switches |
| `FrenzyExitVolume` | 31,600 | **382,000** | |
| `RestlessEnter` (count backstop) | 900 | **1,280** | 3 × 255 prisms + the same ~1.6× headroom the old gates carried |
| `RestlessExit` | 800 | **1,220** | |
| `FrenzyEnter` (count backstop) | 3,000 | **2,810** | 7 × 255 prisms + headroom |
| `FrenzyExit` | 2,800 | **2,700** | |

The count gates move with the volume gates so the perf backstop can never fire before the volume
spine does. The read this buys is a good one and is what the volume spine is for: the cell now gets
restless in proportion to **how much the players have built**. Stated side effect — **Rhino-only
matches silt differently** and will sit in Calm far longer than they used to; that is the cost of
one ladder serving two vessels, and it is a playtest call to split it if it matters.

⚠ **Re-measure this whenever the dais changes.** The box volume above comes from the shipped
generator at ring radius 20 and is the number both ladders are derived from — `PrismCount`
× the per-blade box volume, which `ScarabWingDaisTests` can be extended to print. A dais retune
that does not move the ladders with it silently changes when both cells get restless.

⚠ **Scarab Scramble's ladder was re-authored the same way, and for the same reason.**
`GameModes.ScarabScramble` is Scarab-ONLY, so every pilot there carries `PlaceSwitchAction` — and
its cell had been authored on **trail mass over a zero floor** (Restless 12,000 / Frenzy 36,000,
`SCARABSCRAMBLE.md` § Known limitations), with switches never entering the derivation. One spent
switch is 50,773, so the FIRST payout of a match crossed both gates at once and the ladder stopped
pacing anything. It is now **Restless 164,000 / Frenzy 391,000** (counts 2,180 / 5,810) — its trail
band plus 3 and 7 spent switches.

⚠ **Stated cost, and the first thing to re-check at that mode's playtest: Restless no longer fires
from trail alone**, and Restless is Scramble's fauna-release gate. A match with no switch strikes
now sits in Calm much longer than its authoring intended. The alternative reading — keep the trail
band and simply refuse to let a dais satisfy Restless — is a two-row revert.

## 9. The other three lanes

### 9.1 Esport
The legibility constraint (§1) is why the ball keeps its colour (§4.2), why the switch's two jobs
are visually distinct (a curved panel you can read the angle of, a mouth you can read the aim
of), and why the throttle is analog rather than a boost button — a continuous input is a
continuous skill.

### 9.2 Free space toy
In Menu_Main freestyle there is no arena, no goals and no score — and the Scarab still has a
complete loop: fly through a crystal to make a ball, place a ring, punt the ball through the
ring, get energy, make another. That is a **toy** in the platform's exact sense (no score, no end
condition, something to play with indefinitely), and it composes with the existing toys rather
than duplicating them. Two rules degrade gracefully with nothing authored: the no-generation
zone is inert without goals, and boundary death applies at the cell's nucleus boundary if one
exists (open question §15: what bounds a ball in an environment-free freestyle cell — a lifetime
would be a forbidden timer, so the answer is probably a distance-from-owner leash or simply
letting balls fly free).

### 9.3 HyperSea citizen
Everywhere else the Scarab is an ordinary vessel: it lays trail (drift-shaped), skims, collects
crystals, takes danger-prism punishment, and its balls interact with prisms by the platform's
existing rules — eating opposing mass, shielding friendly mass. Its juke is a real anti-vessel
tool in any mode with opponents. Nothing in the kit requires an arena to function.

---

## 10. Ecology & platform-law compliance

- **Mass is conserved.** The switch *creates* prisms through the standard pooled factory channel
  with the standard bloom stamps; the juke-cone (if adopted) *removes* them as an active force.
  No timers, no TTLs, no decay: switches persist until threaded, destroyed, or eaten by fauna.
  Ability cooldowns pace input; they remove nothing from the world. **Balls are not prism mass** —
  their boundary death is not a mass sink.
- **Continuity of existence.** Switches bloom in; switch destruction on trigger animates out;
  **balls dissipate at the boundary rather than popping** (§4.3); HUD pips bloom/wither.
- **Clock-material law.** Every prism the Scarab creates animates by pool-pull + one initial
  stamp; no CPU animation of prism visuals anywhere in the kit.
- **No SuperShield grants** (§5). Shield semantics respected: shielded prisms are a free pass for
  a ball, which is exactly why switch bodies are plain.
- **Maintained-mechanism law.** Nothing holds an element above 10 — energy and switch charges are
  `ResourceSystem` meters, not element levels.
- **Elementals own all buff/debuff.** The juke's anti-vessel effect routes through the impact
  effect system; any debuff it applies goes through `ResourceSystem.ApplyElementalEffect`.
- **The Cell owns the environment.** No mode-local spawners, no parallel crystal system, no
  bespoke arena edge — the switch reuses the goal detector and the boundary's reflection math.
- **Collider budget.** Per switch: its brick bodies (pooled, phase-LOD-managed) plus one analytic
  reflector (no collider) and one mouth detector (no collider — plane-crossing math, as the
  shipped goal already is). Balls carry one SphereCollider each — but the real per-ball cost is
  **CPU, not colliders**: every ball runs a prism spatial-index sweep and samples every vessel's
  velocity each physics tick, both of which scale linearly with the population. State a cap in
  the mode config and measure it *(first pass: 3 live balls per player)*. Juke: zero. If the cone
  is adopted: one capsule trigger for a fraction of a second, prism damage via Burst sweep.
- **Nothing to author** for the speed tunnel or the occlusion corridor (both platform laws bound
  automatically on `IsLocalPilot`); the corridor's hull measurement should be checked for the
  skinned-mesh armature-scale trap that once oversized the Sparrow's by ~5×.

---

## 11. New code & assets inventory

| File | Contents |
|---|---|
| `_Scripts/Controller/Vessel/ScarabVesselTransformer.cs` | `SingleStickVesselTransformer` subclass: the throttle **integrator** + Time-scaled ceiling + double-tap dash (§3.2, §3.6) |
| `_Scripts/Controller/Vessel/ScarabJukeController.cs` | Right-stick poll (uncooled) **gated on `IsLocalPilot`**, displacement + visual roll, `OnJukeFired(direction)`, `NotifyJukeFired_ServerRpc` (strike window) + `BroadcastJukeRoll_ClientRpc` (cosmetic spin on non-owners); vessel shove + ball strike still to come (§3.4) |
| `_Scripts/.../R_VesselActions/ScarabCavitationBlast.cs` | Rides `OnJukeFired`: spawns the swept-plate blast centred on the hull along the dash, sized off `VesselImpactor.HullColliders`, CHARGE-scaled cooldown, CHARGE-5 `DevastatingOverride` (§3.4, §7) |
| `_Scripts/Controller/Projectiles/AOECylindricalExplosion.cs` | The swept-plate blast itself — constant-radius disc, linear sweep, one velocity handed to prisms/vessels/ball alike (§3.4), plus `mirrorAboutStartPlane`: the plate claims its own reflection through its start plane with the impulse untouched (§3.9) |
| `Tools/Build/verify_scarab_cavitation_plate.py` | Re-proves the plate from the SHIPPED prefabs + `ProjectSettings/TimeManager.asset` — the relationship to the hull collider, exact slab tiling (forward AND mirrored), drawn == damaged, the four transcriptions of the volume agreeing *and* being pinned to the source they were copied from, the flag's path prefab → impactor → Burst job, the circumscribing trigger, the zero state, the contact window against the real fixed timestep, and `restitution × Inertia == 1`. Run it after touching any of those numbers |
| `_Scripts/.../Vessel Explosion Effects/VesselElementalDebuffByExplosionEffectSO.cs` | Platform addition: the danger-prism elemental debuff lifted onto the **explosion** impactor (all four elements, decaying, per-victim anti-spam) |
| `_Scripts/Controller/Projectiles/AOEExplosion.cs` + `Impactors/ExplosionImpactor.cs` | Platform additions: `InitializeStruct.DevastatingOverride` + `ApplyDevastatingOverride` + `ExplosionImpactor.SetDevastating`, mirroring the existing `AffectSelfOverride` pair |
| `_Scripts/.../Data Containers/PlaceSwitchActionSO.cs` + `Executors/PlaceSwitchActionExecutor.cs` | Charge gate, placement, pooled spawn, spend, dais shape (§5) |
| `_Scripts/.../R_VesselActions/ScarabWingDais.cs` + `_Scripts/Tests/Editor/ScarabWingDaisTests.cs` | The payout rosette's closed-form geometry + its contract tests (§5.1) |
| `_Scripts/.../Impactors/BallForgeCrystalImpactor.cs` | `OmniCrystalImpactor` subclass: the threshold branch — collect as usual, or materialise a ball with inherited velocity and skip the collect (§4.1) |
| Mode-side: **a ball prefab + network registration** (neither exists), ball registry with spawn/despawn, per-ball goal state, per-ball attribution, `Switch` object (reflector + mouth detector), boundary-death path, no-generation zone, and a goal-outcome decision (§15.13) | §4.5, §5 — scoped as mode work, not vessel work |

New assets: `Scarab.prefab` (clone Sparrow for the single-stick + juke skeleton — **never** the
five placeholder vessels, all of which serialize `vesselType: 0`; root carries the Netcode trio
and the full `[RequireComponent]` set, with `_shipInstance` / `vesselHUDController` /
`_nearFieldSkimmer` / `gameData` wired) · `Resources/ElementalAbilityMaps/Scarab.asset` ·
`_SO_Assets/VesselActions/Scarab/` · `ScarabImpactorDataContainer.asset` (the baseline prism trio
+ the crystal-collection effects that fill the energy meter) ·
`ScarabSkimmerImpactorDataContainer.asset` (**the anti-vessel shove lives here**, not in the
vessel container — all vessel-on-vessel interaction is skimmer-mediated, §3.4; then **run Audit
Vessel Skimmers**, whose container-null and pointer-at-disabled-twin failures are silent by
design) · a crystal prefab variant carrying `BallForgeCrystalImpactor` (§4.1) ·
`ScarabCameraSettingsSO.asset` · `SO_Class_Scarab.asset` (correct name + location) ·
`ScarabHUDVariant.prefab` ·
a switch prefab/definition · **a ball prefab** (§4.5 — the shipped ball is a scene object, so this
does not exist yet).

Edits: `VesselClassType.cs` (+`Scarab = 12`) · `EnumIntegrityTests.cs` (count 13→14 +
`[TestCase]`, **same commit** or the suite fails) · `Vessel Prefab Container.asset` (+prefab —
mandatory the moment the enum member exists, since `VesselSpawner` rolls Random over all members
and an unregistered class is a LogError storm plus a destroyed player) · `DefaultNetworkPrefabs`
· `ArcadeGameAstroLeague.asset` (append after Rhino) · hangar `SO_Classlist_*` +
`VesselChangerToy.DefaultCollection` (the Scarab is **not** mode-fenced) · Astro League
`PhaseThresholds` retune (§8). Prism pool: reuse an existing `PrismType` for v1. Telemetry:
`DefaultVesselTelemetry` **on the prefab** with stat SOs wired. Animation: a concrete
`VesselAnimation` subclass (a `[RequireComponent]`). `VesselCustomization._shipGeometries`
populated, ≥2 material slots per hull MeshRenderer.

---

## 12. HUD

- **Four-icon row** (LOCKED order charge → mass → space → time): **Shove · Switch · Nucleus
  Seeding · Throttle** (recut 2026-10-29), authored at the shared row geometry by
  `Tools/Build/icon_kit/author.py scarab`. The Shove card shows its pull half only while Backdraft is
  up; the Seeding card's ball grows with Space. The **Throttle** card (2026-10-29, option A) is the Scarab flying right
  in domain colour with a white wake in three lengths by trigger depth, the plate filled with speed / live top speed,
  and from Time 5 the Snap Dash chevron ahead of the nose (white ready, grey for its 5 s cooldown); it is the one
  polled readout (`ScarabHUDController.Update`). **Drift** is a core card beside the row
  (`coreAbilities`, input 2, the Squirrel's pattern) and the **omni card** shows the Ball Forge
  (`omniAbilitySprite = Scarab_BallForge`, drawn from the omni crystal's mesh). The energy meter
  below is retired from the HUD with the old Space card. Standard three-layer upgrade signal; any icon
  doubling as a live gauge sets `tintIconOnUpgrade = false` and overrides `SetAbilityUpgraded`
  re-anchoring rest scales (the Squirrel reference).
- **Element flowers**: fleet-required — author them (FrogletTools > Vessels > **Wire Elemental
  Petal Bars**, then assign `ElementalBarsController.elementBars`), don't rely on the loud
  runtime fallback.
- **Energy meter**: the ball-generation gauge, and the most important readout on the HUD — it
  must make the **threshold** unmistakable, because crossing it changes what touching a crystal
  *does*. Recommend a fill that visibly latches/charges at full rather than a bar that quietly
  tops out. Driven event-only off `ResourceSystem.OnResourceChanged` (subscribe the controller
  directly — the Serpent's pattern; the Sparrow reaches the same event transitively through its
  gun executor).
- **Switch charges**: discrete pips as **sibling** images of the Switch icon (never the ability
  icon itself — that belongs to the upgrade tint/badge system), sprite-state driven off the same
  resource event.
- **Juke pip**: one binary ring — armed ↔ recharging, fill wipe + spend punch (the Sparrow's
  `rollChargeIndicator` exactly; binary stays visibly binary).
- **Blast REVERSED tint — RETIRED with the mechanic** (§3.8/§3.9). A third Charge-icon colour used
  to say "the drift is fully held, so the next juke's plate throws mass back past you". There is no
  such state now: the plate always claims its mirror image, and the phase grab that briefly replaced
  the modifier is itself retired — nothing modifies the blast at all, so there is nothing to
  announce before the pilot commits. `SetBlastReversed`, `blastReversedColor` and
  `ScarabHUDController.HandleBlastReversedChanged` are deleted. *A readout of an intent is worth
  more than a flash after the fact — but only while the intent exists.*
- **Control hints**: LT → drift and A → switch derive automatically; RT → the
  Time entry's `Input` places the RT glyph on Throttle even with no `ShipActionSO` bound to the
  event (the map is the hint system's first lookup, verified). The **juke has no input event** (the
  stick is polled), so the Shove card names its control itself (2026-12-27): `ScarabHUDController.Initialize`
  sets `HintBinding.PadRightStick` / `KeyRightStick` on the Charge card, drawn from the glyph set as
  **RS** on a pad and **P L ; '** on a keyboard. The card stays unpressable (no `InputEvents` behind it).

---

## 13. Tuning knobs (shipped values — read the SOURCE column before tuning)

**The transformer rows are authored in the C# INITIALIZER, not on the prefab, and that is not a
mistake to "fix" by hand.** `Scarab.prefab`'s `ScarabVesselTransformer` block was last written by
Unity *before* the Scarab-specific fields existed, so it serializes only the inherited
`VesselTransformer` fields — `accelerationPerSecond`, `coastDragPerSecond`, `baseTopSpeed`,
`doubleTapWindowSeconds`, `dashSpeed` and `dashDurationSeconds` appear nowhere in the YAML. Unity
runs field initializers first and then applies whatever keys the YAML carries, so a missing key
keeps the initializer's value: for these six the C# default IS the shipped number. This is the
converse of the vessel skill's rule 4 (*per-vessel numbers come from the prefab, never the class
default*) — the rule is about which source is AUTHORITATIVE, and here the prefab is silent, so
reading it and concluding "unset" would be as wrong as reading a class default over a real
override. **Check whether the key is present before you trust either.** The moment anyone opens
this prefab in the editor and saves, Unity will write all six at their then-current values and
the prefab becomes authoritative for them; until then, edit the C#.

| Knob | Where | Value |
|---|---|---|
| `accelerationPerSecond` / `coastDragPerSecond` | transformer (C# initializer — see above) | 120 / 120 (was 90 / 120 until 2026-12-29) |
| `baseTopSpeed` × `ThrottleScalerMultiplier` (Time-scaled ×0.95 → ×1 on the prefab since 2026-11-18; was ×1 → ×1.5) | transformer (C# initializer — see above) × prefab | **205 → 216** (was 216 → 324) |
| `DefaultMinimumSpeed` | prefab | 0 (throttle-off is a real stop) |
| The Tumble: every roll, chain, wind and half-roll number (§3.12) | `ScarabTumbleConfig.asset` (from the studio page) | see the asset |
| Pitch/Yaw/Roll · `RotationThrottleScaler` | prefab | 120/120/30 · 0.1 (was 100/100/30 until 2026-12-29) |
| Drift single / sharp (`Mult`, damping) | drift SOs | 1.4, 0.5 / 1.8, 0.25 |
| `jukeSpeed` / `jukeDurationSeconds` / `jukeCooldownSeconds` | juke controller | 80 / 0.5 / 1.2 |
| `engageThreshold` / `perimeterThreshold` / `partialLeanDegrees` (§3.7) | juke controller | 0.35 / 1 / 60 |
| `mirrorAboutStartPlane` (§3.9 — the plate claims its reflection through its start plane; uniform velocity across both halves) | `AOEScarabCavitation.prefab` | on |
| `doubleTapWindowSeconds` / dash impulse | transformer (C# initializer — see above) | 0.3 / 100 for 0.4s |
| Ball energy cost (Charge-scaled ×0.5 at L10) | crystal effect SO | 1.0 meter → 0.5 |
| Ball inherited velocity fraction | crystal effect SO | 1.0 (full vessel velocity) |
| Live balls per player cap | mode config | 3 |
| No-generation zone | mode config | nearest 25% of arena length to the opponent goal |
| Switch charges / cost / crystal grant | prefab `ResourceSystem` | 3 / 1 / +1 |
| Switch placement distance | switch SO | 150 |
| Switch size (Mass-scaled) | switch SO | 1 → 2.5 |
| Target ball→goal conversion | playtest metric | ~80% |
| Dais shape (20 dials) | switch SO (gate: `ScarabWingDaisTests`) | 5 pairs × 25 blades, 255 prisms, 50,773 volume |
| Astro League `PhaseThresholds` | cell config | **re-authored** — Restless 182,000 / Frenzy 385,000 |
| Scarab Scramble `PhaseThresholds` | cell config | **re-authored** — Restless 164,000 / Frenzy 391,000 |

---

## 14. In-editor verification (when implemented — a human at the editor)

Auditors first (all asset-only): **Audit Vessel Ability Rows**, **Audit Vessel Skimmers**, **Audit
Vessel Elemental Morphs**, **Audit Corridor Vessel Radii**, **Validate Speed Tunnel Law**, plus
`EnumIntegrityTests` green. Then in `MinigameAstroLeague` (MPPM two-client where noted):

1. **Throttle**: hold RT → speed climbs continuously to the ceiling and holds; release → long
   coast, never a dead stop; Time L10 seeded → higher ceiling. Confirm the speed tunnel tracks it
   and does not saturate at cruise.
1a. **The Tumble** (§3.12): the list is in `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "The Scarab's Tumble". Items 1, 2 and 3
   here describe the "Unity Today" style.
2. **Double-tap dash** (Time 5 seeded): two RT taps inside the window → burst along course; below
   Time 5 → nothing. Confirm a single tap and a slow double-tap never trigger it.
3. **Drift**: half LT ≈ single tier, full LT = sharp; course visibly decouples from nose; speed
   unchanged.
4. **Juke**: right stick to perimeter → lateral shunt + visual roll; camera does not roll; pip
   spends and re-arms; holding the stick pinned does not re-fire. Juke into an enemy → they are
   shoved; juke into a teammate → nothing. MPPM: remote peer sees it.
4a. **Analog juke** (§3.7): push the right stick to roughly a THIRD of its travel and HOLD it → a
   small lateral nudge with a LEAN, no 360° spin, and **no cavitation plate**. Now, without
   releasing, push the same stick the rest of the way to the limit → it upgrades in place: the spin
   plays and the plate fires. Do the whole push SLOWLY (about half a second) and confirm the plate
   still fires — that is the regression this pass exists for. Confirm a partial-only push does not
   open the steal window (in Scarab Scramble it must NOT convert an enemy's ball), that holding the
   stick pinned dashes exactly ONCE, and that a resting stick on a worn pad fires nothing.
4b. **The MIRRORED plate** (§3.9): juke at the perimeter with a wall of prisms **BEHIND** you as
   well as ahead. Both patches must break, at the same reach, in the same beat — the back half is
   the whole change. Then watch what the two halves DO with the debris: **the velocity is uniform**,
   so the forward half throws mass away from you and the back half brings mass *toward and past*
   you. If both halves throw outward, the impulse is being mirrored along with the volume and the
   mechanic is gone. The plate's visual cylinder must span both halves (it is the player's only
   read of the back half), and the reach behind must equal the reach ahead — an under-reaching back
   half means the trigger box or the broadphase sphere did not move with the query. In Scarab
   Scramble, juke with a ball a short way behind you: it must be **dragged forward through you**,
   not batted further back. The drift is irrelevant to all of this now — hold it, don't hold it,
   the plate is identical.
4c. **What the mirrored plate does to a BALL and a CRYSTAL** (§3.9), in
   `MinigameScarabScramble`:
   • **YOUR OWN DAIS MUST NOT CANCEL YOUR PUNCH.** Pay out a dais (§5.1 — super-shielded sun cores),
     fly past it, and juke with it BEHIND you. Mass in front must still break. A punch that does
     nothing means the mirrored blast is still honouring the block-on-super-shield abort.
   • **A CRYSTAL ASTERN COMES WITH YOU.** With a crystal a short way behind you, juke: the forged
     ball must fly FORWARD along your dash like everything else the plate claimed.
5. **Ball generation**: collect crystals → energy climbs, threshold latch is unmistakable on the
   HUD; fly through a crystal at threshold → a ball materialises carrying your velocity and your
   colour, meter spends, crystal respawns. Below threshold → normal collection, no ball.
6. **No-generation zone**: attempt generation in the opponent's quarter → refused with a clear
   cue; one metre outside it → succeeds.
7. **Colour permanence**: have an opponent strike your ball repeatedly → it stays your colour, and
   keeps eating their trail and shielding yours.
8. **Boundary death**: shoot a ball at the wall → it dissipates visibly (no pop, no carom).
9. **Multi-ball**: three balls live simultaneously → goals detect correctly for each; the HUD
   objective marker picks a sensible target; whatever §15.13 decides a goal does, it does.
   ⚠ **Test attribution deliberately**: have player A strike ball 1 and player B then score
   ball 2 in the same window. Global attribution produces a *plausible-looking wrong score*, not
   an error, so it will not surface by itself.
10. **Switch**: A with a charge → curved ring blooms ahead on the course; a ball threading the
    mouth pays energy and the switch breaks; **an enemy ball threading it pays you too**; a ball
    striking the panel off-mouth **deflects** (this is the §5 crux — if it merely slows, the
    analytic reflector is not wired and the mechanic does not exist).
10a. **The dais** (§5.1), the one thing a playtest must confirm that no offline check can:
    on the strike ten long spars strike **out of the spent ring**, the wings close around their
    suns, and the five sun-stars ignite LAST (~11 frames at `daisPrismsPerFrame` 24), each with a
    spike aimed back down the line at the switch. Then look for
    the failures the geometry cannot see: (a) blades that all read the same LENGTH mean
    `AdmitTargetScale` is not landing and the pool clamped them to 10 — the spar-to-feather
    gradient IS the motif, so this is a fail, not a nit; (b) shielded blades reading three times
    their neighbours mean `ShieldedFit` is not applied; (c) **any overlap or clipping at all** —
    the separating-axis test says there is none, so a clash on screen means the shipped silhouette
    is not the one the test models, which is a bug in the test's model and worth chasing;
    (d) sun cores reading as ordinary blocks rather than eight-pointed stars means the super-shield
    never engaged; (e) the sun cores reading too LARGE again — their authored size is the sphere
    the spikes reach, `√3` bigger than their bounding box, so that is the number to argue with;
    (f) a **void** between the ring and the wings means the spar is being clipped by its sector
    rather than reaching — `WingRootReach` is the dial and `ScarabWingDais.InnerReach` is the
    number (`EveryWingBeginsAtTheSwitchRing` asserts it).
    Also fly the rim and a hinge: blades alternate plain/danger, so brushing the run must slow and
    debuff you about half the time. Frame time during the draw is the perf question —
    `daisPrismsPerFrame` is the dial, and 75 always-on mesh colliders per dais is the standing
    cost. Also check the mouth: an unstruck switch's ring should be visibly EMPTY (no interior
    fill, retired 2026-08-24) — a clump of prisms sitting in it before it is struck means the old
    Vogel-spiral fill has regressed back in.
11. **Mass 5 / Charge 5** (seeded): switch survives its first trigger; threshold hit yields two
    balls. ⚠ The Mass-5 half is currently untestable as written — Armored Switch has no fill left
    to shield (STATUS UPDATE 3).
12. **Conversion rate**: over ~20 generated balls, count goals — target ~80%. This is the headline
    balance number and the one most likely to demand retuning arena scale or inherited velocity.
13. **Freestyle**: in Menu_Main, the full make-ball → place-ring → thread-ring loop runs with no
    arena and no errors.
14. **Spring puppetry** (§3.0.1): flick the stick hard — the horn arrives with the flick (no
    ease-in lag) and never wobbles; the antennae LAG it and ring once or twice; a leg released
    from a pose visibly overshoots and settles. Then park the ship: within a few seconds the idle
    life reads (legs rippling in travelling order, antennae scanning, elytra breathing) and the
    channels are visibly OUT of phase — moving as one rack means the per-channel phases regressed.
    Throttle up from a stand: legs swing DOWN-to-TUCKED through the whole signed arc, wing cases
    sweep back. Hold a full drift: the OUTSIDE case opens as an air brake and the legs paddle into
    the slide — and confirm the same pose on a REMOTE peer's screen (slip is derived, so MPPM must
    agree). Juke: the whole silhouette throws open symmetrically on every machine that sees the
    roll, and the owner's flourish plays ONCE (the shove suppression window). Chain two jukes
    back-to-back and watch a PEER's screen: two dashes must show two full spins (a spin-less
    second dash means the cosmetic-roll restart regressed to the old drop). On the host, an AI
    Scarab's dash must spin exactly once (the loopback echo flag). And at cruise on a client, a
    host-driven AI Scarab's wing cases must ride SWEPT, not slack (the speed-pressure fallback).
15. **Assembled-frame closure** (§3.0.3): from the side at rest, the belly plate meets the shell
    rim with no daylight and no interpenetration — the Core offset fix is the first change that
    moves the ENGINE-assembled hull relative to what the offline renders showed, so this is the
    one look-check the harness cannot stand in for.
16. **Elemental morphs** (§3.0.2): in freestyle, run one element 0 → 10 (the Spawn Matrix /
    crystal loop or a debug grant) and watch the hull GLIDE — 0.75 s InOutSine, never a snap —
    into its column of the §3.0.2 table; confirm the other three channels hold still, that the
    puppetry keeps playing THROUGH the morph (rotation and mesh writes are disjoint channels),
    and that a morphed pose survives a juke + flare without the hull popping back. Then run
    FrogletTools > Vessels > Audits > Audit Vessel Elemental Morphs: the Scarab must report
    `[procedural]` with the Sparrow placeholder's shapes marked INERT.

Anything not verifiable this way gets a 🔴 entry in `Docs/UNITY_VERIFICATION_CHECKLIST.md` at
implementation time.

---

## 15. Open questions & follow-ups (for markup)

1. **Space row** (§7): the notes assign Charge/Mass/Time and leave Space unstated. Recommended:
   Space → juke displacement + hit reach, with drift as unmapped base kit. Needs sign-off, and
   the Space **L5** is open regardless.
2. **Juke: bump or cone?** (§3.4) The original brief asked for a short-range lateral cone of
   destruction; the notes describe a side bump. Difference: whether the juke destroys **mass**
   (trail, switches) as well as shoving vessels and balls.
3. **"No hard speed cap initially"** (§3.2): ceiling absent at level 0 and Time raises a soft
   limit, or ceiling always present and Time raises it? Recommendation and the three measured
   reasons are in §3.2.
4. **One meter or two?** (§4.1, §5) Ball energy and switch charges could be a single resource
   (spend it on either — a real strategic tension) or two meters (clearer, less interesting).
5. **Ball population cap** and what happens at the cap — refuse generation, or expire the oldest
   (an expiry would be an imposed clock and should be avoided).
6. **Freestyle ball bounds** (§9.2): with no arena, what ends a ball's life? A lifetime is a
   forbidden timer; a distance-from-owner leash or "balls simply fly away forever" are the
   candidates.
7. **Do switches score match points**, or only energy? The notes say "switches act as goals and
   scoring mechanisms" while also describing panels that deflect balls *into goals* — read here
   as energy-scoring rings alongside the mode's fixed goals. Confirm.
8. **Right-stick hint address** (§12): approve a hint-only `InputEvents` member + a
   `PadRightStick` glyph, or accept a hint-less juke icon (the audit will flag it).
9. **Touch** (§3.1): **CLOSED 2026-10-21** — Garrett: "scarab can have a throttle appear on mobile as
   a slider that is set. the juke can be done from anywhere with the right thumb. drift becomes a
   button, and the ring is another button." The Switch card is its button; §3.11 has the whole scheme.
9a. **AI and a held modifier** (§3.8): **CLOSED — the mechanic it described is retired.** Kept for
   the trap. While the ball reversal rode a held drift, an AI drift was BINARY — the non-gamepad
   trigger sum reports 1 or 2 for the whole ability, so the drift hold read as FULLY HELD for a
   bot's entire drift and it reversed every ball it struck and every plate it threw. That shipped
   ungated on the grounds that a reversal is one instantaneous act with no state, but it was a real
   behavioural difference nobody had authored. *A capability an AI acquires by accident is a design
   decision nobody made* — and the general fix, before the feature was cut, was moving the trigger
   onto an explicit bound input, which an AI presses only if something explicitly makes it. The
   underlying wish (an analog drift depth on `AIPilot`, which would also make a bot's own drift
   read better) survives as a nice-to-have with no correctness riding on it.

10. **AI Scarab**: `AIPilot` has no throttle setter and no stick synthesis, so an AI Scarab would
    idle with a dead juke; it *does* have a prefab-authored ability loop that could fire switch
    placement blindly. v1 recommendation: AI keeps flying Rhinos in Astro League (free, via the
    `Vessels` list order) until throttle/juke synthesis lands.
11. **Mode scope** (§4.5): the multi-ball, player-generated, boundary-death ball model is a
    substantial change to Astro League's shipped single-ball mode — starting with the fact that
    **no ball prefab exists** (it is a scene object with no spawn API). Is this an evolution of
    Astro League, or a second mode that shares its arena? The answer changes how much of §4.5 is
    in scope for the vessel branch.
12. **Who gets the point?** (§4.2) Goal credit today comes from the last striker, not the ball's
    colour, and the two are independent systems. With permanently-owned balls: last-toucher
    (Rocket League own-goals, keeps the shipped code) or ball-owner (your ball, your point)?
13. **What does a goal DO when other balls are live?** (§4.5) Today a goal stops the world —
    celebration, global slow-mo, every vessel parked, every field prism swept, kickoff freeze.
    With a population in flight, "score and reset" is incoherent. Candidates: goals stop
    nothing (the ball detonates, play continues — the party-game answer), or a short local
    celebration with no freeze. This is the biggest unresolved *design* question in the document.
14. **Hind wings** (cut from the polish branch by critique — FULL spec so the next pass starts
    here, with every critic constraint carried). Real membranous wings that unfold from under the
    elytra when boosting/at top speed, in a translucent additive shader, beating at high
    frequency. Constraints the critique established, all load-bearing: (a) the membranes are
    **two more generated parts** (`wing.l`/`wing.r` under the elytra, hidden at rest INSIDE the
    case — never popped into existence: continuity of existence applies, so they SLIDE out along
    the case line as the elytra flare, driven by the same speed01 signal); (b) the beat is a
    SHADER-CLOCK animation (a vertex-shader flutter on a time uniform), never a per-frame CPU
    transform write — at 40–60 Hz apparent beat a transform write is both a perf violation and
    aliased to mush at any frame rate; judge the flutter at the 50 u chase framing, where a
    correct 3–5 px shimmer reads as speed, not as wings; (c) the shader is a NEW material on the
    two wing parts only (additive, `ZWrite Off`, never touching the domain slot contract —
    slot 1 stays the carapace's) and must honour the vessel vision band's MPB stamp rule
    (get-modify-set, no clears); (d) the unfold gate reads measured `speed01`/boost state — the
    same signals §3.0.1 already sources — so AI and remote peers show it identically;
    (e) `VesselTailAndJets` stays the owner of engine-read plumes — the wings are AIRFRAME, not a
    jet, so no `VesselJet` markers on them; (f) the elytra-open pose at high speed must clear the
    membranes' sweep (fit the wing root inside the case at the §3.0.1 sweep amplitudes before
    authoring the membrane length).
15. **Forge flourish + dribble stance** — blocked on the ball-economy decisions (§15.4/§15.5,
    one-meter-or-two and the population cap), not on animation. When the economy lands: the forge
    flourish is an `OnBallForged`-driven spring kick (the §3.0.1 impulse door is already there —
    a forward horn dip + elytra half-open, ~0.5 s, photons only) and the dribble stance is a
    sustained pose while a owned ball sits inside the skimmer's push radius (legs wide, horn low —
    a target the pose pipeline SUMS in, not a second writer). Neither needs new machinery; both
    need the economy to exist so the signals exist.
16. **Asset-side hull preview** — the builder runs at `Awake`, so every consumer that reads a
    vessel PREFAB's renderers without instantiating sees the hidden Sparrow placeholder, not the
    beetle: the toybox's mini ship models (`VesselModelBuilder`/`ToyVesselRoster`), the codex
    image baker (`Docs/CODEX.md` — it photographs the prefab ASSET, nothing may Awake), and the
    corridor's per-vessel radius auditor (it measures ENABLED renderers on the asset, and the
    legacy renderers are only disabled at runtime by `HideLegacyModel`). Follow-up: either bake
    the generated hull to a mesh asset the prefab references (the preview mesh becomes authored
    data, regenerated by a FrogletTool with `--check` parity against `ScarabHullForm`), or teach
    those three consumers to invoke `ScarabHullForm.Generate` directly (the pure core needs no
    scene). Until then: mini hulls, codex portrait and the corridor AUDITOR read the placeholder,
    while the runtime corridor is correct (it measures after `HideLegacyModel`).

17. **RE-FORM THE HULL** — *superseded 2026-10-18 by `Scarab.fbx` (§3.0): a model, every part
    joined to the next by a mechanical contact. Whether the owner wants real gaps between the modules,
    as this item proposed, is still his call.* The original item: **a ship of independent floating parts, not a low-poly beetle** — the
    highest-value follow-up on this vessel, and the one piece of §3.0 that is explicitly a
    placeholder (design status quote at the top of §3.0). The shipped hull is a **contiguous
    creature**: a closed carapace with limbs attached to it. The target is a **machine** — parts
    held in formation with real space between them, so the silhouette reads as assembled rather
    than grown.
    **What the branch already buys it, and why this is a re-form rather than a rewrite:** the
    hull is 13 independently-pivoted parts, each its own mesh and transform, emitted from a PURE
    `Settings → geometry` function. The puppetry resolves parts BY NAME and the morphs are
    `Generate` at transformed Settings, so **both are form-agnostic**: a new silhouette is a
    `ScarabHullForm` change and touches neither `ScarabAnimation` nor the morph bake. Separation
    also *unlocks* the animation — the current spring amplitudes are bounded by parts fouling
    each other on a closed body, and floating parts can swing much further before they read as
    interpenetrating, which is exactly where the "responsive to our movements" read lives.
    **Four consequences to decide deliberately rather than discover:**
    (a) the **abdomen inverts its job** — it exists today to CLOSE the see-through gap when the
    elytra flare (§3.0's part table); with intentional gaps, seeing between the parts is the
    point, and the abdomen becomes a visible CORE the plates float around rather than a filler;
    (b) `FitToAuthoredExtents` measures the CARAPACE as a proxy for the body — with a spread
    formation it must measure the assembled envelope, or the authored `width`/`length` stop
    meaning what the tooltips say;
    (c) the **occlusion corridor and camera size themselves off the hull's circumscribing
    radius**, which a spread formation grows — re-run FrogletTools > Vessels > Audit Corridor
    Vessel Radii after the re-form and expect the corridor to widen (`Docs/PRISM_ANIMATION.md`
    §4.7);
    (d) the two-submesh material contract (0 = chassis, 1 = domain) is unaffected and must stay —
    it is the fleet's, not this hull's.
    **Needs design sign-off before implementation** (do NOT invent these): how much separation,
    whether the parts stay beetle-derived at all (recognizable elytra/horn/legs vs. abstract
    plates and shards), whether there is a visible core the parts orbit, and whether the gaps are
    empty space or carry an energy/field read. The `/vessel` skill's design-approval gate applies.