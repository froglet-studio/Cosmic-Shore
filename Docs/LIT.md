# LIT — a fundamental

**Mass standing inside a force volume is LIT, in the colour of whoever owns that force.**

That is the whole of it. A producer publishes a volume and a domain; every prism inside it is
drawn lit. It is a *statement*, never a query — nothing walks prisms, tests prisms, tracks prisms
or stores anything on a prism.

| | |
|---|---|
| The state | `LIT` |
| One light | `LitVolume` (`_Scripts/Utility/Lit/`) + `LitShape` (`_Scripts/Data/Enums/`) |
| The system | `PrismLit` (`_Scripts/Utility/Lit/`) |
| The GPU half | `PrismDestructionSight.hlsl` (`_Graphics/Materials/Graphs/`) - the pre-rename name, deliberately |

**The rename is SPLIT on purpose, so the two halves disagree about their own name.** `PrismLit`
is the C# system; the SHADER side kept `PrismDestructionSight` everywhere — the `.hlsl` file, the
Custom Function node, its `FUNCTION_NAME`, `Tools/Shaders/wire_prism_destruction_sight.py`, that
wirer's own validator case labels and `verify_prism_sight_composition.py`. That is correct rather
than unfinished, and the reason is NOT the file reference: a graph names its HLSL by **guid**
(`m_FunctionSource: c7d41a9e5b8f4e3ab216d0f97c4e8a52`), which a `git mv` of the `.hlsl` and its
`.meta` would carry intact. What pins the old name is the **function**, named by an exact string —
`m_FunctionName: "PrismDestructionSight"` in both shipped graphs, `FUNCTION_NAME` in the wirer,
and the wirer's own `m_FunctionName ==` lookups and assertions. So finishing the rename is a
coordinated edit across the HLSL body, two graph JSONs, the wirer, its validator and the composition
verifier, for zero behaviour change and one chance to dangle a node the console cannot report on.
Do not "finish" it; the ~50 hits across ~19 files are the shader half and are meant to stay.

## Why it is a fundamental

Several systems independently wanted to say the same sentence — *my force is reaching that mass,
and it is mine* — and each was about to say it its own way. They differ only in **when** the force
lands, which is a property of the producer, not of the state:

| Producer | Volume | Moment | Lights | Owner |
|---|---|---|---|---|
| Echo Sight (Dolphin, Charge) | Cone | **pending** — what the next blast would sweep (a super-shield in it glows DANGER: the blast ends there) | everything | `EchoSightActionExecutor` |
| Proximity fuze (Sparrow skyburst) | Sphere | **armed** — where this warhead will go off | everything | `Projectile.PublishFuzeLit` |
| Explosion passthrough | any | **resolved** — the blast arrived and spared this | **own domain only** | `ExplosionImpactor.PublishLit` |
| Bomb passage (Grizzly trigger bomb) | Cylinder wake / Sphere when frozen | **live** — a bomb is inside this mass and has not gone off | everything | `GrizzlyBombVisual.PublishLit` |
| Dust (Tiger Moth, Dust mode) | Cylinder over the live capsule (mirrored about its centre) | **live** — this prism is in my dust, whatever the dust does or does not do to it (super-shielded, shielded, growing, plain) | everything | `ButterflyDustField.Update` |
| Contact acknowledgement (Thresher cord and ball) | Cylinder over the step's touches / Sphere for one | **resolved** — the cord passed through own mass it had nothing left to do to (already shielded) | **own domain only** | `ThresherExecutor.PublishAcknowledged` |

**DYNAMIC CONTACT NEVER DOES NOTHING** (Garrett, 2026-10-20: *"dynamic clipping should never do
nothing"*). A moving thing that passes through a prism with no mechanical effect reads on screen as
a clip. The Thresher's cord passing through its own already-shielded mass did exactly that. So the
contact is acknowledged even when nothing happens mechanically: own-domain mass is LIT (the row
above), and super-shielded rival mass gets its deflection jiggle (`Prism.AbsorbSuperShieldHit`), the
same answer every other hit on it gets. The one deliberate exception is the fleet's own-fresh-trail
grace (`SelfTrailContactConfigSO`): the cord trails through the mass its own hull laid a moment ago
on every step, and lighting that would make the producer always-on (see below).

The same rule, applied across the fleet on 2026-10-20 (a sweep for every place a mover tested a
prism and then silently skipped it):

| Where | Was | Now |
|---|---|---|
| `PrismTeamManager.Steal` (hull, skimmer, Urchin spike, black hole, Thresher Mass Mode) | super-shielded: silent `return` | deflection jiggle |
| `AstroLeagueBall` (also the Scarab's forged balls) | super-shielded passed "untouched"; own already-shielded mass: nothing | jiggle; own armour LIT (`ownDomainOnly`, the ball's colour) |
| `BrittleStarExecutor.CutWithCords` | super-shielded skipped before the touch test | jiggle on touch |
| `ShrikeExecutor.FireLance` (below the pierce upgrade) | super-shielded skipped before the ray test | jiggle where the beam meets it |
| `GrizzlyFlamethrowerActionExecutor` | super-shielded refused inside `Ignite`, spending an ignite | jiggle, no ignite spent |

**Still open (each a call for the vessel's owner, `Docs/TEAM_TASKS.md`):** own-domain mass a
round with friendly fire off flies through (`Projectile.DisallowImpactOnPrism`: Urchin spikes,
explodable and energised spikes), the Serpent sniper's own-domain and sub-Charge-5 super-shielded
pass-through (its cone query reaches the full range, so the prisms the round actually passed
need the stop point first), the Kite navigator's head through own mass, and every own-fresh-trail grace window. (The Butterfly dust on own
super-shielded mass was on this list; closed 2026-10-29 by the dust row above, Garrett: "the dust should be causing the
lit state on any prism it does or doesn't affect". It is an always-on producer for as long as Dust mode is, by request.) Lighting these risks always-on
producers (see below), which is why they are decisions rather than fixes.

**A producer that wants to say TWO things about one force should look for a different CHANNEL, not a
second light.** The fuze row was briefly paired with a prism *ripple* on the same round — a vertex
morph rather than a light — the sphere saying **WHERE** the warhead goes off and the ripple **HOW
FAR**. That ripple was removed with its family (`.claude/skills/prism-morph` §13) and the fuze row
is a solo effect today, but the shape is the reusable part: a second lit volume competes for the
eight slots and for the same colour language, where a vertex morph competes for neither.

The **bomb passage** row (2026-10-08) answers the two questions below the way a producer should:
it is for **everyone** (a rival needs to see where a live bomb is sitting in their trail), and it is
**on only while a bomb is out** — at most two per Grizzly, gone the moment the trigger blows them.
It exists because a Grizzly trigger bomb flies THROUGH prisms and only the trigger detonates it, and
a hot body sliding through mass with no reaction read as a clipping bug
(`R_VesselActions/GRIZZLY_TRIGGER_BOMBS.md`). It wears the firing pilot's domain, per rule 3, not the
bomb's own danger shade.

The first three producers are older, and the third one is a **replacement rather than an addition**: it is what the
2-second temporary shield used to do (see below), so it is the only one of the three that removes
code instead of adding it. It covers every shape, because every blast that spares its own domain
has a passthrough to express — the Scarab's swept plate (`affectSelf: 0`) lights through exactly
the same call as the Dolphin's cone and the sphere blasts.

A **skim field** was built as a fourth (a sphere, `continuous` — the mass a skimmer is working)
and was **cut on a look call** after playtest. The Scarab plate stopped being counted as a
producer in the same pass — not because its light went away (it still lights, through the
passthrough row above) but because calling it one implied a hook that does not exist. Two things
the skim field leaves behind. It was the only **always-on** producer in the game, and an
ARENA card seats eight hulls with two skimmers each, so on that card alone it would have filled
`PrismLit.Slots` twice over with ambient light and evicted every light that carries information —
*a producer that is always on competes with every producer that is only on when it matters.* And
it was the only one whose sentence is addressed to its **own** pilot: a pending blast, an armed
warhead and a spared prism are all things a rival needs to read, where "where am I farming" is
feedback nobody else wants. Adding a producer is therefore two questions, not one — *who is this
sentence for*, and *is it on all the time*.
Composition with the other fundamentals is what earns it the weight: **Domain** (a light says
*whose*), **Mass/Prisms** (a predicate over conserved mass that adds no state to it),
**Elementals** (every volume above is elementally scaled already), **Vessels** (who lights),
**Cells** (lit mass is ordinary mass — lighting it changes nothing about it).

## Path light: its own channel, not a producer (Urchin, 2026-12-14)

The Urchin's **path light** answers the skim field's two questions the other way on purpose, so it
is **not** a LIT producer and takes **none** of the bank's slots. Garrett, 2026-12-14: "predict a
path along the faces of the prisms further ahead ... and light up those prisms ... light up to 100
or until moving off an edge". While the local pilot rides a prismscape, a ghost of the ride runs
forward with the controls held as they are (`GunVesselTransformer.PathLight.cs`, the same rail,
half-pipe and guided-flight steps on copies of their state) and the faces it will carry the hull
over light up: a helix round a rail when the held stick carves, a contour across a half-pipe, the
struts a volume guides you along.

- **Who is it for:** its own pilot only. Only the local human pilot's transformer publishes; a
  rival's path is never drawn, and an AI Urchin never touches the globals.
- **Is it on all the time:** yes, whenever you ride. That is exactly why it cannot share the bank:
  it would hold a slot for the whole ride and evict every light that carries information.
- **So it has its own globals** (`PrismPathLight.cs`, `PrismDestructionSight.hlsl`
  `PrismPathFaceFill`): `_PrismPathPoints` (`float4[128]`, the path, w = brightness),
  `_PrismPathChunks` (`float4[16]`, one bounding sphere per 8 segments) and `_PrismPathParams`
  (count, above, margin, strength). Both arrays are written at full length from
  `ResetOnLoad`, so their pinned length (below) is always the shader's.
- **Faces, not whole prisms:** unlike every producer, it lights the FACE under the path, found per
  fragment from the object matrix (the prism mesh is the unit cube). Colour: the own sight's pale
  cast (`PRISM_SIGHT_COLOR`), at `PRISM_PATH_GAIN`.
- **Cost:** off, one compare. On, up to 16 sphere rejects a fragment, and segment tests only where
  the path passes near. CPU: the ghost ride, one spatial query a step on a half-pipe or in a
  volume (profiler marker `GunVesselTransformer.PathLight`).
- **Verified** over the shipped HLSL by `Tools/Shaders/verify_prism_sight_composition.py`
  (property 7: the face under the path lights, the far side never does, off is inert, and the
  chunk culling never changes the answer), and the CPU half by `PrismPathLightMathTests`.

## Cost

- **Zero per-prism CPU.** Five plain uniforms (the viewer's own aim) plus five `float4[8]` arrays
  and a float (everything else), written once per frame in `LateUpdate`. O(1) in total — not per
  light, and not per prism.
- **Zero colliders.** Nothing is added and nothing is enabled.
- **GPU:** per prism, per occupied slot, each shape's own first test — one dot and two compares —
  when the prism is outside. That is why there is no bounding sphere to maintain and why the bank
  went from 4 slots to 8 cheaply. The shape branch is **uniform across a wave** (every prism in a
  draw reads the same bank), so it never diverges.
- With no producer lighting anything, `Flush` returns before writing and the shader returns after
  two compares.

### Growing the bank RENAMES its globals, because a name carries a pinned length

Unity binds a shader GLOBAL array at the length of its **first** `SetGlobal*Array` and keeps that
length **for the whole editor session**, keyed on the property NAME — which is what its own error
message means by *"Restart Unity to recreate the arrays."*:

```
Property (_PrismSightPeerApex) exceeds previous array size (8 vs 4). Cap to previous size.
```

That is exactly what happened when `PrismDestructionSight` (`PeerSlots = 4`) became `PrismLit`
(`Slots = 8`) in `8618ea98`: the new system inherited the retired one's property names, so any
editor session that had ever run the old code had those names pinned at 4 — every frame logged the
error and **peers 5-8 were silently dropped**. Nothing was wrong in the tree, and a player build
never saw it, because a fresh process has nothing pinned.

**A restart is not the fix, because it only helps the machine that performs it, only until the next
supersession, and only if whoever hits the wall knows to.** The fix is the RENAME: the bank's six
globals are `_PrismLitPeerApex/Axis/Gape/Tint/Shape/Count` (sized by `PRISM_LIT_PEER_SLOTS`,
tuned by `PRISM_LIT_PEER_DESATURATION`/`_GAIN`), not the `_PrismSightPeer*` the retired system
published — **a name Unity has never been asked to bind cannot carry a pinned length**, so the
first write in any session, fresh or reloaded, is the one that sets it. It also stops the bank
being named for a system that no longer owns it.

**So: superseding or resizing anything that publishes a shader global ARRAY is a one-time,
session-scoped, loud-and-lossy event that no offline gate can see — and the answer is to rename the
globals in the same commit, not to tell everyone to restart.** If the bank ever grows past 8 under
these names, it needs the same treatment. (`PrismLitTests` keeps `Slots` and
`PRISM_LIT_PEER_SLOTS` in step, which is the *other* half — it catches the two drifting apart, not
this.)

## Rules

1. **One predicate, three shapes.** `LitVolume.Contains` is the single CPU transcription of the
   three Burst sweeps in `PrismSpatialIndex` and of the GPU half. `BlastVolume.Contains` now
   **delegates** to it — it used to be a fourth hand-written copy of the cone arm, and a preview
   that drifts from the damage it previews is worse than no preview.
2. **`LitShape`'s numbers are the wire format.** `PrismLit` packs the enum member into a shader
   global that the HLSL switches on; `PRISM_LIT_SHAPE_*` mirrors it. Change both together.
3. **A light wears its owner's domain, resolved in one place.** `PrismLit.DomainTint` reads
   `SO_ColorSet.GetDomainSignalColor`. The palette is handed to `PrismLit.ColorSet` by
   `ThemeManager.Awake`, exactly as it already hands the same asset to `GameToastAPI` — a static
   that needs one asset and cannot be injected is an existing shape here, not a new mechanism.
   `Domains.Blue` answers white.
4. **Continuity of existence is structural, not per-producer.** A slot that stops being reported
   **fades** and is then dropped (`PrismLit.Flush`, on `unscaledDeltaTime`). There is no API that
   can make a light pop out of existence; only a scene teardown clears outright. This matters most
   for the shortest-lived producer: an explosion is `Destroy`ed the frame its sweep ends and cannot
   fade anything itself.
5. **Your own aim always wins.** `PublishAimed` is a separate, exclusive channel on plain uniforms,
   evaluated first and returning early. The instrument you are aiming with is never recoloured by
   a rival sweeping past, and that arm of the shader is **untouched** by the generalisation — which
   is what keeps `Tools/Shaders/verify_prism_sight_composition.py` a regression proof rather than a
   fresh measurement. It is cone-only, deliberately: a shape tag there would mean a fourth `Vector3`
   property on every prism graph for a shape no producer needs.
6. **Overflow evicts the weakest**, never whichever the dictionary enumerated last — an arbitrary
   drop would be an invisible, machine-dependent difference in what each player sees.
7. **A restriction to one domain's mass belongs to the LIGHT, not to the fundamental** — see the
   next section.

## The domain gate — who a light is allowed to reach

A light may be restricted to **one domain's mass**, and the restriction is a property of the
light rather than of the state. `PrismLit.PublishLight(..., ownDomainOnly: true)` sets it; the
default lights every prism the volume reaches.

**Only the passthrough uses it, and the reason is what the sentence says.** The passthrough's
sentence is *"that blast went through here and **spared** this"*, which is only true of mass the
blast declined to touch — everything else inside the volume is being destroyed, so lighting it
says the opposite of what is happening. That was the report: an own-domain blast lit the
opposing-domain prisms it was in the middle of removing. The two **aim** producers stay ungated on
purpose, because their sentence is the mirror image: *"that rival is about to take **your**
mass"*. A blanket own-domain rule would have deleted both.

**How the prism's own domain reaches the shader: its MATERIAL.** `ThemeManager.Awake` already
clones every prism material once per domain, so a prism's material *is* its domain, and
`PaintPrismTier` stamps `_PrismLitDomain` on the same pair it paints the tier colours on. That
buys three things a per-instance override would not: no per-frame CPU, no new override component,
and a **stolen** prism carries its new domain the instant its material is swapped — the swap is
already the mechanism by which a domain change becomes visible. It costs one float in
`UnityPerMaterial`. The gate itself rides `_PrismLitPeerShape[i].y`, a channel the bank slot was
already carrying unused.

**Zero is safe at both ends, and that is what makes it cheap.** `Domains` has no zero member (Jade
1, Ruby 2, Blue 3, Gold 4), so an unset gate reads as *no gate* and an unset prism domain reads as
*this thing has no domain*.

**The second half of that is what excludes DEBRIS**, which was the other half of the report. A
dying prism's fragments draw with the pooled debris material (`PrismDebris` reads mesh and
material off the pool prefab; the per-domain `ExplodingBlockMaterial` copies are never consumed),
which nothing stamps — so fragments read 0 and no gated light reaches them. That is the honest
answer rather than a special case: **fragments are not mass any more**, and a blast that spared
the prism they came from did not spare *them*, it never touched them. Note the aim producers still
light debris, and still should — a chunk in a rival's cone is a chunk that rival's blast is about
to be in among.

**Both prism graphs carry the property, and that is not redundancy.**
`ExplodingBlockGraph` is not the debris graph: it is also the material the **plain transparent
tier** of a live prism wears (`TransparentPrismMaterial`), while the shielded, super-shielded and
danger transparent variants are on `BlockGraph`. *A graph named for one thing draws another* — so
a gate added to only one of the two would have silently excluded every plain transparent prism in
the game from every gated light.

**Measured, not assumed.** `Tools/Shaders/verify_prism_sight_composition.py` compiles the shipped
HLSL and runs it: test 3c proves a gated light reaches its own domain, not a foreign domain and
not a domain-less fragment, with the **same light, gate cleared** as its negative control (it must
light all three again). Test 1 still proves the own-aim arm bit-identical over ~200k samples, so
the gate cannot have moved the instrument a pilot aims with.

## Nothing reads it to decide an outcome — deliberately

There is no `IsLit()` consumer. The state is published and drawn; consuming it is a later,
separate decision, and it carries a replication problem this system does not solve.

A light's **size** is a function of owner-local element levels and locally-simulated resources, and
a peer's arrives as a tick-rate, 0.5%-change-gated `NetworkVariable` (`NetEchoSightShape`) while
the owner uses its live value. Two machines therefore agree on a boundary prism only to within a
tick. That is fine for photons and **not** fine for a kill.

So any future combo must resolve on the **owning machine and report** — the
`Player.ReportFaunaKill_ServerRpc` family — never evaluate `Contains` independently per peer and
act on it.

## The temporary shield it replaced

An own-domain explosion used to `ActivateShield(2f, …)` **on every prism it spared**, in both the
managed path (`ExplosionImpactor.ExecuteCommonPrismCommands`) and its Burst twin
(`PrismSpatialIndex.ResolveExplosionHit`). It was reached for as a *visual* — "the prism armours up
instead of the explosion visibly passing through it" — and a light says the same thing.

It was not only a visual. Measured, a 2-second shield also:

- **Blacked out the food web on the blast's own footprint.** Shielded mass is not food
  (`Fauna.IsShieldedMass`, `Docs/ECOSYSTEM.md` §16/§22) and is re-filed *out* of the cell's fauna
  targeting grids (`PrismStateManager.SyncAOERegistryShieldState` → `ForwardShieldChangeToCell`).
  So a friendly blast briefly armoured its own trail against the ecology and churned the targeting
  grids twice per blast. Nobody designed that; removing it is a move **toward** the conserved-mass
  invariant, since it returns mass to the one sanctioned sink (fauna eating it).
- **Played one `ShieldActivate` SFX per prism** (`ApplyShieldState`, subject only to
  `AudioSystem`'s category throttle).
- **Cost N shield transitions, N `PrismTimerManager` timers, N octahedron engages and N
  shed-debris entities**, where N is every own-domain prism in the blast. The light costs **one
  volume**.

**Collider impact: zero, in both directions.** A shield swaps the mesh and the mass, never the
collider — `shieldMeshCollider.enabled = true` appears nowhere in the codebase (four sites, all
`= false`), and both components' `sharedMesh` writes land on the MeshFilter, so there is not even a
convex cook. An earlier version of this note flagged `PrismKind`'s own doc comment as still claiming
otherwise; that comment — and **22 further sites** the same false claim had reached — are corrected,
and `Tools/Build/check_shield_collider_claims.py` fails the build on the next one.

**What is kept.** `shielding` — the Sparrow's CHARGE-5 *Shielded Prisms* — still lands. It is a
real ability, it is **permanent** rather than timed, and it is a gameplay grant rather than a
stand-in for a visual. Only the timed stand-in went away, and its registry sync moved *inside* that
branch: writing `UpdateShieldState(idx, true, false)` unconditionally would have told the index
every spared prism was shielded when none of them are any more, which is the blackout the swap
exists to remove.

**What is lost, stated plainly.** The shed-debris spray each shield threw when it popped 2 s later.
Light says *acknowledged*; debris said *it cost something*. A blast that destroys everything it
touches (`affectSelf` **and** `destructive`) publishes no light at all, so every fully destructive
blast in the game looks exactly as it did.

## Verification (not yet run — no editor in this session)

1. **Dolphin, freestyle.** Hold Echo Sight. The cone should read exactly as before — this arm is
   bit-identical. Run `Tools/Shaders/verify_prism_sight_composition.py` to prove it.
2. **Dolphin, The Bends / Rampage.** Fly a crystal into your own trail. The spared prisms should
   glow in your domain and fade over ~0.35 s. **No shield octahedra, no pops, no shield SFX.**
2a. **Same blast, with OPPOSING mass in the cone.** The prisms being destroyed must **not** light,
   and neither must their debris — that is the domain gate. Do it in a mixed-colour stand of flora
   or over a rival's trail, where both colours are inside one cone at once.
2b. **Fly the cone over a prism you STEAL mid-blast.** Its material swaps to your domain, so it
   should start lighting — that is the gate reading the material rather than a snapshot.
3. **Same, with fauna present.** Graze the blast's footprint immediately after. Fauna should be
   able to eat it — previously they could not for 2 s.
4. **Sparrow, Dog Fight.** Fire a skyburst past a wreck. The fuze sphere should light mass as it
   passes and grow with MASS.
5. **Scarab, Scramble.** Juke-dash beside your own mass. The plate spares its own domain
   (`affectSelf: 0`), so the passthrough light covers it — both halves of the mirrored cylinder,
   including the half **behind** you. This is the cylinder arm of one producer, not a producer of
   its own.
6. **Any vessel, freestyle.** Skim. **Nothing should light** — the skim-field producer was cut.
7. **Editor validators:** FrogletTools ▸ Ecology ▸ Prism Animation, plus `PrismLitTests`,
   `Tools/Build/check_shadergraph_custom_function_signatures.py` and
   `Tools/Shaders/verify_prism_sight_composition.py`.
8. **Open both prism graphs once** (`BlockGraph`, `ExplodingBlockGraph`). The sight node gained a
   **Domain** input fed by a new `PrismLitDomain` float property — the graph JSON was authored
   headlessly, so the editor opening them without complaint, and every prism still rendering
   materialed, is the check that could not be run here. The Custom Function's **name and file are
   unchanged**, so nothing else about either graph needed rewiring.
