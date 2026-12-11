---
name: vessel
description: Use for ANY work on a Cosmic Shore vessel class — creating or registering a new vessel, vessel abilities/actions/executors (R_VesselActions), elemental ability maps and level-5 upgrades, vessel HUDs (the four-icon ability row, control hints, gauges, controller/view pairs), elemental petal bars, hull morphs / blend shapes / rig swaps, skimmers and impact-effect containers, or vessel prefab wiring (camera, telemetry, customization) on Manta, Dolphin, Rhino, Serpent, Sparrow, Squirrel, Urchin, Grizzly, Termite, Falcon, or Shrike. Loads the fleet-wide vessel contract (4 abilities × 4 elements × 4 icons), the audit tools, and the per-subsystem checklists so vessel work stops re-deriving the requirements each time. Trigger when editing Assets/_Scripts/Controller/Vessel/**, vessel HUD files under Assets/_Scripts/UI/**, Assets/_Prefabs/Spacevessels/**, Assets/Resources/ElementalAbilityMaps/**, or Docs/ElementalAbilitySystem/**.
---

# Vessel Class Protocol

You are working on a **vessel** — one of the 11 classes that are the player-facing fundamental of
Cosmic Shore. Every vessel satisfies one fleet-wide contract, and that contract has historically
been **re-derived from scratch on every vessel branch**, at real cost: on the Dolphin elemental
pass, three of four commits were corrections, and the branch re-discovered rules the fleet had
already paid for once — asymmetric event bindings (three separate instances), a
permanently-latched init race, a gauge bound to a meter that never raises events, doc/asset
drift within the branch itself. This skill exists so that never happens again. Follow it
exactly.

> **See it before you change it: the Vessel Studio.** If the task changes how a vessel FLIES or FEELS, its AI, its
> difficulty, its play styles or its cameras, recommend the Vessel Studio first
> (https://claude.ai/artifact/3igBJJbNvJjsfJoBJnAMPa) and load **`/vessel-studio`**. The team decides those questions
> by playing and watching there, then ports the settled numbers here once (its D13). A vessel with no studio yet
> gets one by `/vessel-studio` §2. This skill stays the contract for the Unity side.

## 1. The contract (what every vessel is)

> **Four abilities, each mapped to one of the four elements, each with a level-5 upgrade, each
> shown as one of four HUD icons in charge → mass → space → time order** — plus the element
> flowers, the hull morphs, the impact/skimmer effect containers, and the registration set that
> makes the vessel spawnable. Element conventions: **Space = reach/presence · Time =
> rate/mobility · Charge = threat/energy · Mass = size/volume.** One parameter per element.

The full clause-by-clause checklist — requirements, enforcing mechanism, key files, wiring
steps, and the recorded failure modes per subsystem — is in
**`references/CONTRACT.md`** (this directory). Read the section(s) for the subsystem you are
touching before editing; read all of it when creating or completing a vessel.

| Your task touches… | Read CONTRACT.md § | Plus canon |
|---|---|---|
| New vessel / spawning / prefab wiring | §1 Registration | CLAUDE.md ▸ Player Spawning |
| Abilities, actions, executors, input | §2 Actions | `R_VesselActions/*.md` for that ability |
| Element scaling, map assets, L5 upgrades | §3 Map, §4 Elementals | `Docs/ElementalAbilitySystem/ARCHITECTURE.md` + `FLEET_MAPS.md` |
| HUD icons, hints, gauges, HUD lifecycle | §5 Ability row, §8 HUD pair | ARCHITECTURE.md §7.1–7.4 |
| Petal flowers / hull morphs / rig or FBX | §6 Bars, §7 Morphs | CLAUDE.md ▸ Elemental Bars / Hull Morphs; `Docs/VESSEL_CONSTRUCTION.md` |
| Prefab construction, model swaps, deleting a model | — | **`Docs/VESSEL_CONSTRUCTION.md`** (guid ownership, nested-instance parenting, what the unreferenced rigs carry) |
| The MODEL itself: the FBX hull, its armature, element shape keys, puppetry takes, material slots; "the procedural model looks terrible" | — | **`/vessel-model`** (the Squirrel passed the owner's Editor test on 2026-10-18 by keeping the artist's hull and takes and adding the framework on top; its section 4 is the loop) (`.claude/skills/vessel-model/SKILL.md`): Blender-as-a-module specs under `Tools/Build/vessel_model/specs/`, verified and rendered before an in-place write; dossiers in `Docs/VesselModels/` |
| Tails, jets, vessel FX mounts | — | `Docs/VESSEL_TAIL_AND_JETS.md` |
| A **duo vessel** (two craft in one squad slot, D-pad / phone-flip swap between halves) | — | **`/duo-vessel`** skill (contract, code anchors, one brief per duo) |
| Collisions, crystals, skimmers, jousting | §9 Impact effects | CLAUDE.md ▸ Impact Effects; `RHINO_SHIELD_SWIPE.md` |
| Docs, shipping, verification | §10 Paper trail | `GIT_RULES.md`, `Docs/UNITY_VERIFICATION_CHECKLIST.md` |

## 2. Establish ground truth before editing (docs drift; assets + code do not)

Fleet-status tables go stale — CLAUDE.md's fleet table, `ARCHITECTURE.md` §3.2's field list, and
`FLEET_MAPS.md` proposals have each contradicted the shipped assets at some point. **The map
asset, the prefab, and the code are the record.** Before changing a vessel:

0. Run **`python3 Tools/Build/element_ability_table.py {Vessel}`** (~1s, reader, no Unity)
   — it performs steps 1-2 for you and prints, per element: the declared ability and input,
   the L5 upgrade AND the call site that actually gates it, and every live scaling channel
   with its authored numbers. It flags an `UpgradeLabel` with no gate, a
   a RETIRED generic map multiplier still authored, and a gate a serialized bool switches off on
   this hull. `--gaps` for the whole fleet. Details: the `/element-ability-table` skill.
1. Read `Assets/Resources/ElementalAbilityMaps/{Vessel}.asset` — what is actually authored?
   `(open design slot)` + `Input: 0` + empty `UpgradeLabel` = the design does not exist yet.
2. Read the vessel prefab (`Assets/_Prefabs/Spacevessels/{Vessel}.prefab`) for the real wiring —
   including HUD icons that live in the **vessel** prefab, not the HUD variant (the Rhino's row
   was missed for exactly this reason), and `m_Modifications` overrides on nested prefabs.
3. Run (or, since you cannot run Unity, reason from the source of) the fleet auditors:
   **FrogletTools > Vessels > Wiring > Wire Vessel Ability Row** (`VesselAbilityRowWirer` — builds or repairs
   ANY vessel's four-icon row from nothing at the fleet-standard bands; idempotent, never touches
   sprites, adopts authored gauges by name. This is the mechanical half of taking a vessel from 0/4
   to 4/4 once its map is designed),
   **FrogletTools > Vessels > Audits > Audit Vessel Ability Rows**, **Audit Vessel Skimmers** and **Audit
   Vessel Elemental Morphs** — all asset-only, all reuse the exact runtime discovery code, so
   report and game cannot disagree.
4. **Per-vessel NUMBERS come from the prefab, never the class default.** Reasoning about a
   vessel's speed, boost, or scaling from the `VesselTransformer` field initializers you can
   see in the `.cs` will be wrong for whichever vessel overrides them — the Manta serializes
   `DefaultThrottleScaler: 180` against a class default of 50, so its cruise is 180 and its
   boosted top 720, not 60/210. Read the prefab YAML. (And note `ThrottleScaler`/`MinimumSpeed`
   are `[HideInInspector] public` runtime mirrors that serialize STALE garbage — `0` on most
   prefabs — and are only correct after `ResetTransformer()`; the authored truth is the
   `Default*` pair.)
4-i. **…and a SILENT prefab is not an unset one — check whether the KEY is present before you
   trust either source.** Unity writes a component's serialized fields when it last saved that
   prefab, then runs field initializers first and applies only the keys the YAML actually
   carries. So a field added to the C# AFTER a prefab was last written appears nowhere in that
   prefab, and the **initializer is the shipped value**. `Scarab.prefab`'s
   `ScarabVesselTransformer` block is exactly this: it serializes only the inherited
   `VesselTransformer` fields, and six Scarab-specific knobs (`baseTopSpeed`,
   `accelerationPerSecond`, `coastDragPerSecond`, `doubleTapWindowSeconds`, `dashSpeed`,
   `dashDurationSeconds`) are absent, so tuning them means editing the C#. This is the converse
   of rule 4, not an exception to it — the rule is about which source is AUTHORITATIVE, and
   reading a silent prefab as "unset" is as wrong as reading a class default over a real
   override. Two consequences: `grep <field> <prefab>` returning nothing is a RESULT, not a
   miss; and the moment anyone opens that prefab in the editor and saves, Unity writes all the
   missing keys at their then-current values and the prefab becomes authoritative — so say in
   the doc which source is live today.
4a. **…and the AUTHORED number is not the EFFECTIVE one — trace the consumer before you tune
   against it.** Reading the field is only half the job; a tuning request is about the value
   that reaches the screen. `VesselTransformer.CurrentBoostAmount()` multiplies
   `BoostMultiplier` **by** `ChargedBoostCharge`, and both are `BoostMultiplierFrom(...)` of the
   same meter — so a charged boost applies `maxBoostMultiplier` **squared**, and the Dolphin's
   real ceiling was `50 × 2² + 10 = 210` while its own design doc described a single ×2 (110).
   Tuning off the authored field would have missed by a factor of two. Read the formula that
   consumes the number — `ComputeThrottleTarget`, `EvaluateLive`, `ElementalScaling.Multiplier`
   — and write the derived value into the doc so the next pass starts from the effective number.
   Corollary: when the code and a design doc disagree, **the code is the record and the doc is
   the bug** — but do NOT correct the code inside a tuning branch. Halving a vessel's boost is
   its own change with its own retune; document the discrepancy, log it as a follow-up, and tune
   against shipped behaviour.
4b. **…and the EFFECTIVE number may never have been AUTHORED by anyone — find the line that
   CHOSE it before you match a second system to it.** The Sparrow's bullets flew a hit sphere of
   world diameter 12. Three assets were tuned to that number "for parity", a config default and
   a design doc both recorded it as deliberate — and nothing had chosen it: a `SphereCollider`
   takes the **largest** lossy-scale component, so the tracer's `(1.5, 1.5, 20)` stretch turned
   `m_Radius 0.3` into a 6.0-world-radius ball, 8× the projectile's visible 0.75 cross-section.
   The accident then propagated for two playtest rounds and produced its own downstream bugs (a
   spray in which every shot destroyed the previous prism). Before adopting a measured constant
   as a target, grep for the line that assigns it; if the number only ever emerges from
   arithmetic — a scale product, a clamp ceiling, a default — treat it as a bug candidate, not a
   spec. Collider sizes specifically: `worldRadius = m_Radius × max(|sx|,|sy|,|sz|)`, and sweep
   sibling prefabs for the same authored value.
5. Grep by **class name**, not file name — the vessel layer renamed Ship→Vessel in file names
   first: `VesselActionSO.cs` declares `ShipActionSO`, `VesselHelper.cs` declares `ShipHelper`,
   `VesselActions.cs` declares `enum ShipActions`. Every class an ASSET binds to now matches its
   file (2026-10-25, `Docs/REFACTOR_BACKLOG.md` M5: `R_VesselElementStatsHandler`, `VesselHUD` and
   nine more were renamed); these three are a base class, a static helper and an enum, which no
   asset names.
6. **Re-fetch any branch you cite immediately before asserting its state** — branches and
   bleeding-edge move mid-session. This skill's own fleet snapshot went stale twice while being
   written: the Dolphin branch grew its row-wiring commit between research and verification, and
   a tooling refactor renamed every editor menu before ship.

## 3. The design-approval gate (do not break this)

**Never invent an element→ability→input mapping or a level-5 upgrade to fill an open slot or to
green the auditor.** Open slots on Manta/Dolphin/Rhino/Serpent-class maps are blocked on
**design, not wiring**: proposals live in `Docs/ElementalAbilitySystem/FLEET_MAPS.md` §2 and are
un-implemented until Garrett marks them up. If your task requires a mapping that isn't approved,
STOP and ask (AskUserQuestion), presenting the FLEET_MAPS proposal for that row. The same gate
applies to new abilities, new resources on the meter list, and anything that adds a fundamental.

## 4. Implement — the rules that keep getting relearned

1. **Ability SOs are shared and stateless.** Per-vessel state lives in executors / vessel-root
   MonoBehaviours; SOs receive `(registry, status)` per call. Never bind state to an SO asset.
   **"Stateless" includes not WRITING your own serialized field for a while** — the shape that
   slips through is a temporary effect implemented as save-multiply-await-restore, because each
   step reads as correct in isolation and the asset is back to normal when it finishes.
   `GrowSkimmerActionSO.ApplyMaxSizeDebuff` (deleted 2026-10-16) did this (`maxSize.Value = original * mul`, await,
   write it back) on an asset every Rhino shares, so two debuffed pilots race and the second
   restore stores the FIRST one's already-multiplied value as "original" — the effect then never
   fully lifts. `_isMaxSizeDebuffed` was an early-out on the SO, which guards one caller and is
   itself shared state. (Both methods by that name are now gone — the dead one with BACKLOG
   5.11a, the live one with the control-theft tier, `Docs/ELEMENTAL_ECONOMY.md §9`. The shape is
   the lesson, not the file.) A temporary per-vessel modifier belongs in the executor and is applied at
   use time; the SO's number is the baseline and never moves. (BACKLOG 5.11 — found by a ship
   pass, not by a gate: nothing in this project can see a shared-asset write.)
2. **Read element scaling at use time** (`ElementalFloat.EvaluateLive(status)`), never cache at
   init. **Scaling is PARAMETER-addressed: one `ElementalFloat` on the asset or component that owns
   the number.** There is no generic per-element multiplier — `handler.Multiplier(element)` and the
   map's `MultiplierAtFullLevel`/`MinMultiplier` were removed 2026-09-18, along with the
   "pin it to 1" convention that was the only safe way to use them. A multiplier is just an
   `ElementalFloat` whose `Min` is 1 (`ElementalFloat.Multiplier(atRest, atFull, element, floor)`),
   and it needs a FLOOR or the deficit band inverts it. `Docs/ElementalAbilitySystem/ELEMENT_SCALING_UNIFICATION.md`.
3. **Outcome-affecting upgrades gate on `IsUpgradeActive(element)`** (replicated
   `NetElementUnlocks` bits on `R_VesselActionHandler`) — never a raw local level read, which
   desyncs the prismscape across peers. Per-use snapshot at fire/use time.
4. **All buffs/debuffs route through Elementals** (`ResourceSystem.ApplyElementalEffect`), and
   no sustained mechanism may HOLD a level above 10 (the maintained-mechanism law, LOCKED).
5. **Event bindings are one symmetric Rebind/Unbind pair** on OnEnable/OnDisable, detach-first
   in Initialize (vessel swaps re-run Initialize on live components) — and the detach must sit
   **ABOVE** the pilot gate, not below it: `Subscribe() { if (IsAI || !IsLocalUser) return; …}`
   strands the previous pilot's handlers the moment a re-init hands that vessel to an AI or a
   remote owner. Teardown (`OnDisable`) is unconditional and idempotent for the same reason. Gated
   on
   `IsInitializedAsAI || !IsLocalUser` for HUD/pilot-only surfaces, and sender-filtered on
   shared SOAP channels. This exact bug shipped three times on one branch.
6. **Executor→SO resolution retries until success** — `R_VesselActionHandler.Initialize` runs
   executors *before* populating its binding maps, so a first-frame query that latches on
   attempt (not success) pins null forever. Resolve lazily via `CollectBoundActions` — **but
   only for an ability that HAS an input.** See rule 20: a passive ability is in no binding
   map, so that sweep can never find its SO.
7. **One authored number per displayed quantity.** A HUD readout adopts the gameplay component's
   value (`RiptideAnimation.MaxJawAngleDegrees` pattern); never author a "keep in step" copy.
   Bind HUD gauges **by name** with index fallback, and only to resources whose writers raise
   the per-resource event.
8. **Fork shared effect SOs before changing behavior** (the skim effect is shared with other
   vessels), and remember an effect executes **only if wired into the vessel's
   Impactor Data Container** — existing-but-unwired assets do nothing.
9. **Gauge-style ability icons**: `tintIconOnUpgrade = false` + override `SetAbilityUpgraded`
   re-anchoring every captured rest scale to `AbilityIconRestScale(element)` — or the view's own
   tweens erase the upgrade bump (`SquirrelVesselHUDView` is the reference).
10. **Author HUD content into prefabs** — runtime-created petals/rows are the loud fallback, not
    the contract. Clean console in play mode IS part of compliance. Respect platform laws on
    every vessel surface: continuity of existence (even previews bloom/wither),
    MaterialPropertyBlock over `renderer.material`, fail-loud SOAP, implicit-bool over `??` for
    UnityEngine.Object.
11. **A skimmer only skims if `VesselStatus` points AT it.** `VesselController.Initialize`
    initializes **only** `NearFieldSkimmer`/`FarFieldSkimmer`, and `SkimmerImpactor` drops every
    contact while `skimmer.IsInitialized` is false — so a vessel can carry a flawless skimmer
    (trigger sphere, kinematic rigidbody, `ImpactCollider`, container, layer 7) and skim nothing,
    silently, because the reference points at a disabled twin. Run **Audit Vessel Skimmers**
    first; never conclude from the prefab looking right.
    **The CRYSTAL side never asked** (until 2026-10-08): `ElementalCrystalImpactor.AcceptImpactee`
    took a crystal from ANY `SkimmerImpactor`, initialised or not, so an uninitialised skimmer
    collected it with `VesselStatus == null` — no score, no element level, no hull fusion, and on
    screen just "the old capture". The Grizzly's nested x30 `Skimmer.prefab` beat its initialised
    `DummySkimmer` to every crystal that way; `DefersToItsVesselsSkimmer` now makes such a skimmer
    stand aside when its vessel HAS an initialised one. The Termite, Falcon and Shrike list NO
    near-field skimmer at all (`_nearFieldSkimmer: {fileID: 0}`), so they still collect crediting
    nobody — `Docs/ElementalAbilitySystem/BACKLOG.md`. A pickup "with no vessel" is now a one-time
    `[CrystalMorph] [HullFusion]` warning, which is how this was found after four rounds of reading
    the prefabs had not found it.
    **A skimmer that is SWITCHED OFF is no skimmer either.** The Butterfly's only skimmer was its
    Dust-mode capsule, which `ButterflyDustField` disables in Mass mode — the spawn mode — so it
    collected no elemental crystal at all while every audit read clean (the slot was assigned). A hull
    whose skimmer is mode-gated needs an always-on crystal catcher: an initialised far-field sphere
    with an EMPTY container (`ButterflyCrystalSkimmer`, `BUTTERFLY.md §3.1a`). Collection is the
    crystal's side, so the catcher needs no effect, and empty lists make it inert to prisms and pilots.
11b. **A skinned renderer's TRANSFORM is not its bind space — never size or aim anything off it.**
    `lossyScale`, `InverseTransformPoint` and `position` on a `SkinnedMeshRenderer` describe a node
    the bones may not agree with: the Sparrow model carries a node moved 185 units, the Manta family
    a 100x node scale folded into its bind poses (its bind-pose mesh is 0.011 units across). Bones
    are right by construction, so read world sizes and directions off points pinned THROUGH them
    (`bone.localToWorldMatrix × bindpose × p`). A hull fusion that used the renderer transform drew
    its faces off-screen on the Sparrow while the identical code worked on the Squirrel — and a
    solver with absolute tolerances landed 6% of its points on the 0.011-unit Manta mesh until it
    solved at unit size (`CRYSTAL_HULL_FUSION.md` §12).
12. **Before removing a "redundant" writer, enumerate ALL writers of that meter.** A resource can
    be fed by both `ResourceSystem`'s per-second `resourceGainRate` and an action executor, and
    an executor's own cooldown can block its path entirely — so deleting the passive trickle
    "because gain should come from the ability" left the Dolphin's boost with no working fill
    path at all. The trickle and `rechargeCooldownSeconds` had to move together. Grep every
    writer, then change the set. **The same enumeration is required to FREEZE a quantity**, and
    there the answer is per-writer rather than all-or-nothing: the Dolphin's drift speed hold
    pins the throttle-derived cruise `speed` but deliberately leaves `throttleMultiplier`
    (impact slows) and `velocityShift` (knockback/AOE) live — freezing those too would have
    quietly made a drifting vessel immune to danger prisms, which is a LOCKED-design violation
    hiding inside a feel change. List every writer, then say per writer whether the freeze
    covers it, and record that list in the doc.
13. **A cancelled UniTask never runs its tail.** `catch (OperationCanceledException) { }` means
    any status the routine set *before* its loop stays set forever. Interrupting a discharge left
    `BoostMultiplier`/`IsBoosting` frozen — a permanent free speed bonus. Restore that state in
    the routine's *starter*, not only in its completion path.
14. **A HUD controller must never reach for another vessel's executor by TYPE.**
    `GetComponentInChildren<SomeOtherVesselsExecutor>(true)` compiles fine, returns null on every
    vessel that isn't the one carrying it, and the gauge it feeds then simply never moves — no
    error, no warning, nothing to notice. `SquirrelHUDController` polled the Sparrow-only
    `OverheatingActionExecutor` for its heat gauge for the component's entire life; the gauge was
    dead the whole time and the bug only surfaced when the Sparrow branch DELETED the type and the
    Squirrel stopped compiling. If a HUD needs a signal, bind it on the vessel's OWN component (a
    serialized reference on that vessel's prefab, so a missing wire is visible in the inspector) or
    route it through SOAP. Auditing tip: any `GetComponentInChildren<T>` in a per-vessel HUD
    controller is worth one grep — if `T`'s script GUID appears in exactly one vessel prefab and
    that is not this vessel, the call is dead.
15. **A gauge whose METER is deleted becomes a lie, not a spare part.** Removing the mechanic
    behind a HUD readout leaves an icon that still looks live. Either give it a new signal from the
    same ability (the Sparrow's heat ring became a binary strafing-roll charge pip) or remove it —
    never leave it stuck at a constant. If the new signal is BINARY, keep it visibly binary (0 or 1
    plus a transition); a partial fill on a pip reads as a meter and reopens the question you just
    closed. Drive it from a sibling image, never the ability icon itself, or you collide with the
    four-icon upgrade tint/badge (rule 9).
16. **Intervene in the flight model at `VesselTransformer.StepTowardTarget`, not at
    `ComputeThrottleTarget`.** Four transformers exist (`VesselTransformer`,
    `SingleStickVesselTransformer` — what the Sparrow and Serpent actually run —
    `GunVesselTransformer`, `CommandVesselTransformer`) and the first two carry their own
    `MoveShip` AND their own `ComputeThrottleTarget`, so a change written into the target reaches
    only the vessels running the class you edited (the single-stick override ignores `XDiff` and
    the throttle-scaler multiplier entirely). `AdvanceSpeed` is the one line both `MoveShip`s call, but it is NOT the bottom any
    more: since the vector model landed, `AdvanceSpeed` is a one-line wrapper over
    **`StepTowardTarget`**, the shared pure step BOTH models run through (the vector path reaches
    it from `ComputeNoseAcceleration`, never from `AdvanceSpeed`). So a rule written into
    `AdvanceSpeed` today silently misses every `vectorFlightModel` hull — the Squirrel and the
    Scarab. `StepTowardTarget` is the real choke point, and it is where the Dolphin's drift speed
    hold and `MinimumThrottleBrake` (the terminal approach that makes a zero throttle target land
    on an actual stop — `R_VesselActions/SQUIRREL_DRIFT.md` §3.5) both sit. Note the two hulls
    that escape it ENTIRELY, for different reasons: the Scarab overrides
    `ComputeNoseAcceleration` wholesale (it integrates rather than tracking a target), and every
    one-thumb hull's `ComputeThrottleTarget` has no throttle axis in it at all, so it can never
    command zero. Two companions of `speed` need the same treatment when you
    touch it: the `toggleManualThrottle` lerp is a SECOND throttle channel living in each
    `MoveShip` (no shipped prefab enables it — check before assuming your change covered it), and
    `_speedTrackingRate` is a latched ramp state (the Rhino's ramp boost) that a naive early-return
    can silently consume.

17. **A `UniTask.Delay(1/rate)` fire loop quantizes to WHOLE FRAMES**, so an authored rate is
    silently `min(rate, framerate)` — a 60 fps client fires twice as fast as a 30 fps one, and
    the rate simply cannot exceed the frame rate. It looks correct at any rate whose interval
    happens to straddle two frames (30/s at 60 fps was right by luck for a year). Owe fire in
    SECONDS and pay it off in whole volleys (`owed += Time.deltaTime`; fire `floor(owed/interval)`),
    capping the per-tick catch-up and DROPPING the excess so a hitch never discharges as a burst.
18. **Never draw from `UnityEngine.Random` in a per-shot hot path.** It is global state that
    deterministic systems seed (`Random.InitState` for the SkimRace track), so a gun rolling it
    120×/s makes their output depend on how long someone held a trigger. Use a pure integer hash
    of a per-shot serial: no global state, and peers that agree on the shot count agree on the
    result — which matters wherever the spawned object is local and unreplicated.
19. **Weapon "feel" complaints are usually a CEILING, not a tuning value.** Before re-tuning,
    find what caps output per unit of input: prisms have no HP (one hit = one kill) and a
    sub-upgrade round dies on its first impact, so a Sparrow's ceiling is exactly *rounds/s*.
    Rate, spread and accuracy all multiply a 1:1 relationship and cannot break it — only pierce
    depth, chain effects, or **size** can, and size wins because destruction footprint goes as the
    SQUARE of the radius. Say which ceiling you found before proposing numbers.
20. **A PASSIVE ability is bound to no input event, so `CollectBoundActions` can never resolve
    its SO.** The binding maps are keyed by `InputEvents`; an ability with no input is in none
    of them, so the lazy sweep of rule 6 returns null forever and the executor silently runs on
    its field initializers — an ability that looks wired, logs nothing, and is tuned by an asset
    nobody is reading. Wire the config **directly on the executor** as a `[SerializeField]`, so a
    missing wire is visible in the inspector, and keep the sweep only as a fallback for a vessel
    that still lists the action against an input. (Dolphin crystal seeding, 2026-08-14.)
21. **An ability that wants the camera's FOV must move the speed tunnel's HOME, never
    `Camera.fieldOfView`.** `VesselSpeedTunnel` owns FOV fleet-wide and is the only writer. A
    direct write fails two ways, both silent: while the tunnel is engaged it is overwritten every
    frame, and when the tunnel ENGAGES it captures whatever FOV it finds as the home to restore
    later — so a live zoom is baked in permanently and the player never gets their FOV back.
    Camera POSE is free (the law is explicitly a no-camera-distance-change effect); FOV is not.
    And before adding a public FOV surface to that law for one vessel, check the ability still
    earns it without the zoom — the Dolphin's Echo Sight did, and the surface was reverted.
22. **A shared impact effect is PER-VESSEL WIRING. Audit which containers list it — never infer
    it from the class existing, from an asset existing, or from a doc saying it happens.** An
    effect only runs for a vessel whose `VesselImpactorDataContainerSO` array actually contains
    it, and a missing entry is *totally silent*: no null, no warning, just a consequence that
    never occurs. `VesselChangeSpeedByPrismEffectSO` shipped absent from the Dolphin (whose
    `DolphinVesselChangeSpeedByPrism` asset existed and was referenced by **no** container) and
    from the Sparrow (no asset at all, in the one vessel Dog Fight flies) — so neither slowed on
    any prism, danger included, for the fleet's whole life. **An orphaned effect asset is the
    tell**, and it is one sweep: map every `*.asset.meta` GUID to its name, then check which
    GUIDs appear inside the six `VesselContainers/*.asset` arrays. Anything of that script type
    that appears in none is authored-but-dead. Do the same sweep for TUNING once wired —
    per-vessel instances drift apart silently, and a prism should read the same whichever hull
    hits it. (Dolphin/Sparrow/Manta prism slow, 2026-08-15.)
23. **An impact effect must not scale a SERIALIZED authored field on `VesselStatus` in place.**
    Check whether the property is runtime bookkeeping or a serialized value with an authored
    default before writing it. `BoostMultiplier` is `[SerializeField] boostMultiplier = 4` and is
    what boost sources that don't write it fall back to (`BoostActionSO` only flips `IsBoosting`;
    `VesselResetBoostPrismEffectSO` restores it to an authored base) — so "halve the boost on a
    ram" applied to it ratchets the vessel's authored number toward 1 a little further on every
    collision, permanently, with nothing in the game to restore it. Scale the RESOURCE METER
    instead and let the executor re-derive; a creeping, unrecoverable nerf is indistinguishable
    from a tuning problem for as long as anyone will look. (Dolphin boost ram, 2026-08-14.)

24. **Puppetry amplitudes are FLEET-SCALE — 14-26 degrees is invisible.** A new vessel whose
    animation swings its parts through "a believable" 15-25 deg reads at chase-camera distance
    as *no puppeteering at all*, and the report you get back is "the ship feels dead", not "the
    numbers are small". `RhinoAnimation` is the calibration: wings and engines swing through
    `yawAnimationScaler = 80` deg, the fuselage through 25. Match that order of magnitude, and
    drive the parts that should answer to FLIGHT rather than to the stick off
    `VesselStatus.Speed`, so they keep moving under a boost or a danger-prism slow the stick
    knows nothing about.
    **Corollary — a part's arc must be SIGNED through its rest pose** when its two ends mean two
    states. Rotating "toward rest" as speed rises can only reach the pose the mesh was authored
    in, which is usually neither state you wanted: legs meant to read gear-down-when-slow /
    tucked-at-speed need `Lerp(+hang, -tuck, speed01)`, not `splay * (1 - speed01)`.
    (Scarab hull, 2026-08-15.)

25. **A named accessor that LOOKS like a geometry is often one factor of it.** Rules 4a/4b cover
    an authored number that isn't the effective one; this is its sibling — a property whose name
    promises the real dimension while its body carries only the base term, with the multipliers
    applied at the *use* site. `VesselPrismController.TrailZScale` is `BaseScale.z` alone, but a
    laid trail prism is `BaseScale.z × ZScaler × boostScale × ∛(MASS volume multiplier)`. The
    `waitTillOutsideSkimmer` clearance delay divided by the accessor, so an upgraded vessel's
    prism collider switched on while the prism was still inside the ship — and the symptom
    ("I clip my own trail after upgrading") points at collision code, not at a scale accessor
    three files away. **Read the accessor's BODY and compare it to the expression at the spawn
    site**; if the spawn site multiplies and the accessor does not, the accessor is a base term
    and every consumer sizing real geometry off it is wrong by the same factor. When you fix one,
    document the accessor as a base term so the next reader does not re-adopt it.
    (Self-trail contact, 2026-08-17.)

26. **RE-SCOPING an L5 upgrade means finding and switching OFF the old one — the map's prose is
    not the wiring.** An `ElementalAbilityMapSO` entry's `UpgradeLabel`/`UpgradeDescription` is
    documentation; the upgrade itself lives in whatever SO gates on `IsUpgradeActive(<element>)`.
    Re-author the map alone and the element now grants TWO upgrades, with the map describing only
    the new one — a balance change invisible in the diff and in the HUD. So: grep
    `IsUpgradeActive` across the effect/action SOs, resolve each hit's per-vessel ASSET, and
    confirm which ones name the element you are re-scoping. (Dolphin Time 5, 2026-08-18: the
    retired "Live Current" was `_dangerBonusElement: 4` on
    `DolphinSkimmerChangeResourceByPrismEffect` and had to be set back to `None`.)
    **Two effects can describe the same sentence and be different mechanisms.** "Danger prisms
    pay more" is `SkimmerBoostPrismEffect.dangerEnergyMultiplier` (10x, BOOST, hardcoded to the
    CHARGE upgrade, platform-wide) *and* `SkimmerChangeResourceByPrismEffectSO._dangerBonusElement`
    (per-asset element, a different RESOURCE). CLAUDE.md and the fleet map each described one of
    them; reading either alone gives a confident wrong answer about which gate you are moving.
    **When an L5 gates an outcome, find EVERY system that re-derives that outcome, and give them one
    gate on the per-vessel state they all read.** Making the Rhino's super-shield pop the Space L5
    (2026-10-26) first put the gate on the damage effect alone, and the review found
    `ShieldSkimmerScaleDriver.UpdateBind` deciding "this blade can pop, so it is not bound" from
    `IsEnergized` by itself, so an energized blade without the upgrade was refused the pop and then slid
    through the prism with no drag. The ignition re-dispatch and the AI's "energize for hardened mass"
    trigger had the same old condition. The fix was one bit on the sword
    (`ISwordfishSwordState.SuperShieldUpgradeActive`, authored on the sword's config) that all four read.
    Grep the old CONDITION (`IsEnergized`), not just the effect you are gating.

27. **Before writing "X still lands" about an upgrade's SCOPE, read that vessel's own effect
    containers.** The platform's danger-prism paragraph lists slow + elemental drain + boost
    reset + input mute, and it is tempting to inherit that list wholesale into a per-vessel
    upgrade description. Per-vessel reality differs: the Dolphin carries the slow and an energy
    halving, its boost effect is a `retainedFraction` halving that deliberately **skips its
    correction while drifting** (i.e. exactly inside a drift-gated ward's window), and the input
    mute (`SparrowDebuffByRhinoDangerPrismEffectSO`, deleted 2026-10-17) — which this rule once said was wired into
    no container, when the Sparrow's and Grizzly's both carried it — is **deleted** (2026-10-17;
    the Grizzly's container held only the mute and had no danger burn at all). Resolve every guid in the vessel's `VesselImpactorDataContainerSO` /
    `SkimmerImpactorDataContainerSO` and read the effects you are about to make claims about —
    the ship protocol's "find the PRODUCER" rule, aimed at your own new prose rather than at
    inherited docs. (Dolphin Drift Ward, 2026-08-18.)

28. **MERGING two abilities merges their ELEMENTS and their L5s — an element carries exactly
    one level-5, so a merge forces a choice.** Two abilities on two triggers own two elements;
    fold them into one and you have a spare element that must be given a REAL parameter (not left
    dangling, and not left scaling the merged ability as a second dial nobody documented), and two
    level-5 upgrades competing for one slot. Resolve both explicitly and say so in the map's
    `UpgradeDescription`: either FUSE them when they are two halves of one idea (the Urchin's
    "Overcharge" became +1 cascade generation **and** no reach falloff, absorbing the retired
    SPACE-5 "Deep Cascade") or drop one on the record. Also move every element READ with the
    ability — the `ElementalFloat`'s own `element` field, and any `ElementalScaling` /
    `GetLevel(Element.X)` read inside the SO, are the half that silently keeps pointing at the
    old element (the Urchin's Charge reach multiplier went 2.0 → 2.5 to inherit what Space had
    authored). Run `element_ability_table.py {Vessel}` after the move: the ability's row must
    name the NEW element and the old element's row must go back to `NO SCALING`.
    (Urchin trigger merge, 2026-08-18.)

29. **Clearing a state flag mid-routine: check what the REST of that frame still reads off it.**
    An ability that ends a mode part-way through a frame (`VesselStatus.IsAttached = false;
    AttachedPrism = null;` inside the ride's own `Slide()`) leaves the remaining ~30 lines running
    against the state it just deleted. The Urchin's end-of-ribbon launch survived only because
    `RideSurfaceOffset` happens to read `trailFollower.AttachedPrism` rather than
    `VesselStatus.AttachedPrism` and null-guards it — one line's difference from an NRE on every
    launch. Grep the rest of the method for every field you nulled before you null it, and prefer
    letting the next frame's edge detector do the teardown over unwinding in place.
    **Its companion:** a state-machine exit that clears BOTH sides of a mirrored flag at once
    makes the edge-detecting branch unreachable. `GunVesselTransformer` had a path that set
    `VesselStatus.IsAttached = false` *and* its own `attached = false` in the same block, so the
    `else if (!IsAttached && attached)` that runs `EndRide` could never fire for it — `_rideMode`
    stayed stale and the ride camera stayed pulled in for the rest of the vessel's life, silently,
    since the vessel still flew. Route every exit through one method.

30. **A pooled-object teardown must prove the object is still YOURS.** An ability that keeps a
    `List<Prism>` of what it laid and returns them at a turn boundary will, sooner or later, hold
    a prism that died mid-match, went back to the pool, and was handed to a different lay site —
    at which point the teardown yanks live mass out from under its new owner. `p.destroyed` does
    not catch it (the recycled prism is alive). Test IDENTITY, not liveness: keep the `Trail`s you
    laid into and skip anything whose `Prism.Trail` is no longer one of them, since pool reuse
    clears membership (`Prism.ResetState`) and the next lay stamps its own.
    `SquirrelTubeActionExecutor` still carries the unguarded version — do not copy it verbatim.

31. **A DEFENSIVE ability is a MODE-level rule in every mode where its vessel is mandatory — and
    the comeback system hands it to whoever is LOSING.** The fleet has mono-vessel modes (Bends +
    Rampage = Dolphin, Dog Fight + Wildlife Liberation = Sparrow, Astro League + Cleave = Rhino,
    Scarab Scramble = Scarab), so a ward / immunity / invulnerability authored as one vessel's
    upgrade is simultaneously a rule that every pilot in those modes holds. Ask the question the
    per-vessel view cannot: **does this ability deny the thing a mono-vessel mode SCORES on?** The
    Dolphin's Time-5 Drift Ward, held as an unscoped elemental-debuff immunity, denied the crystal
    blast's debuff — the entire scoring event of The Bends — and because
    `ElementalComebackSystem` unlocks L5 by DEFICIT, falling one bend behind out of three bought
    the trailing pilot a hard counter to the only way they could be scored on. Nothing errored;
    they simply became unscoreable. Two follow-on rules: **check the mode's `ScoringRuleSO` and
    its scoring EFFECT, not just the mode doc** (here `VesselCombatHitByExplosionEffectSO`'s
    `requireDebuffableVictim` correctly refused to score an event that did not happen, which turned
    a defensive bug into a silent scoring bug), and **when the ability must keep its promise, scope
    the promise rather than gating the ability out of the mode** — a per-mode carve-out is the
    thing to avoid; classing the EVENT (`ElementalDebuffSources`) and masking the GRANT keeps one
    rule for the whole platform. More generally: **a bare bool platform state grows a scope the
    moment a third holder wants to promise less than the first two.** When you add that scope,
    make "everything" `~0` rather than the OR of today's members (it is serialized on prefabs and
    must cover a class added later) and give unclassified events their own default bucket, so
    neither adding a class nor forgetting to classify one can silently widen a narrow grant.
    (Dolphin Drift Ward scoping, 2026-08-19.)

32. **An ability that ROTATES the vessel shares an axis with the flight model, and the two ADD —
    check whether the ability's TRIGGER correlates with the flight model's peak output on that
    axis.** This is rules 4a/4b's third face: there the authored number was not the effective one
    because a *consumer* multiplied it or because nothing ever *chose* it; here the number is
    applied exactly as authored and still describes nothing on screen, because a **sibling writer**
    adds a bigger term of the same kind. The Sparrow's strafing roll applied its authored 15° root
    bank through `ApplyRotation(angle, transform.forward)` — correct call, correct sign, correct
    axis — while `SingleStickVesselTransformer.Roll()` applied `-stick.x × (speed ×
    RotationThrottleScaler + RollScaler)` about the *same* axis. The roll's trigger is a **full
    stick deflection**, i.e. exactly the input that maximises the bank: `33.5 °/s` at cruise
    (20.1° over the 0.6 s roll) and `41.0 °/s` boosting (24.6°), against 15° the other way. Net
    was a few degrees of bank INTO the turn, so the pilot's horizon tilted AGAINST the spin and
    the whole feature read as absent for as long as it shipped. **Do not answer this by raising
    the number** — the sum depends on speed and on whether the pilot keeps holding the stick, so
    a bigger number is a bigger lie. Hand the axis over for the ability's duration
    (`VesselTransformer.BankIntoTurnSuppressed`, the same "an ability owns one transformer
    property while it runs" shape as `BlockRotationOverride`), suppress only the axis you are
    writing, and honour the flag in **every** `Roll()` body — the overrides do not call base, so a
    base-only gate reaches neither the Sparrow nor the Serpent (rule 16's trap, in the roll axis
    this time). Three companions worth carrying: **the camera reads the ROOT's rotation**, so a
    root-level roll is the horizon tilt the pilot actually feels and a visual-child spin is not;
    **advance a cosmetic rotation by the DELTA of the animation's own easing curve** rather than a
    flat `dt / duration`, or the tilt drifts across a spin that is easing and the total overshoots
    on the frame that ends the loop; and **grep for the structural twin before you close the
    branch** — `ScarabJukeController` is a near-copy of `BarrelRollController` and carries the
    identical defect (recorded in `Docs/ElementalAbilitySystem/BACKLOG.md`, deliberately not fixed
    in the Sparrow's branch because it is another vessel's play-tested feel).
    (Sparrow strafing roll, 2026-08-25.)

33. **A type that crosses the gameplay→UI boundary belongs in the `CosmicShore.Data` leaf, and the
    COMPILER is the only thing that will tell you.** A per-vessel HUD view does not necessarily
    import `CosmicShore.Gameplay` — `SparrowHUDView` imports `CosmicShore.Data`, `DG.Tweening`,
    `UnityEngine*` and nothing else — so an enum declared beside its gameplay owner (the ordinary,
    correct home for a single-owner enum: `DriftThrottlePolicy`, `MenuCameraRigKind`,
    `FloraSiteKind`) is invisible to the view that has to switch on it. Put a cross-layer enum in
    `_Scripts/Data/Enums/` (namespace `CosmicShore.Data`): every UI view already imports it,
    `Assembly-CSharp` auto-references the asmdef so gameplay needs one `using`, and the direction
    stays legal for the assembly split. **Nothing static catches the wrong home** — it is a plain
    `CS0246` at compile time, which a session with no editor never sees. Type-check the files you
    actually wrote against a stub harness before committing (`asset-surgery` §4); that is what
    caught this one.
    (Sparrow roll-charge state, 2026-08-25.)

34. **A projectile's RANGE is not `speed × projectileTime` — it is `speed × 2T/π`, because the
    flight decelerates.** `Projectile.MoveProjectileAsync` advances by `Velocity × Δt × cos(π·t /
    2T)`, which integrates to `v·2T/π ≈ 0.6366·v·T`: a round covers **64%** of the distance the
    obvious product predicts, and it arrives at rest rather than at speed. This is rules 4a/4b in
    a third guise — the authored numbers (`speedValue 375`, `projectileTime 0.3`) are both real
    and both correct, and the quantity a design doc cares about is neither of them. The trap is
    unusually sharp because the *stale-looking* value is the right one: the Sparrow doc's "~72 u
    at SPACE 0" reads as drift against an asset saying 375 × 0.3 = 112.5, and a ship-protocol
    doc-drift sweep will try to "fix" it. **Before correcting any range, reach, or
    time-to-target figure, read the movement loop for a shaping factor** — and when you write a
    new one, write the derivation next to it so the next sweep can check it in one line rather
    than re-deriving it from the integral.
    **Corollary — a pilot reports this ease-out as FRICTION.** *"The bombs are stopping due to a
    friction of some sort"* was this loop: every round in the fleet decelerates to rest, so a
    projectile meant to coast reads as dragged. The opt-out is per flight, `Projectile.Cruises`
    (constant velocity, no lifetime — set it AFTER `Gun.FireGun`, because the loop's first step
    runs inside the fire call). Nothing else may be expected to stop a cruising round, so its
    owner must own every retirement path (turn end, disable, re-init) — the Grizzly trigger bomb
    is the reference (`GRIZZLY_TRIGGER_BOMBS.md`). To STOP a round on a hull rather than hit it,
    listen to `Projectile.VesselStruck` and `Freeze()` it from the handler: `Freeze` latches
    `FlightHalted`, so the sweep that raised the event halts at the contact instead of finishing
    the frame's step past it. (Grizzly trigger bombs, 2026-10-08.)

35. **A derivation that collapses two facts into one is a statement about the cases that existed
    when it was written — and it goes on compiling after you add the case that separates them.**
    `GunVesselTransformer.SeedTrailRide` set `_facingSign = (int)trailFollower.Direction`, which
    is correct and unremarkable: `_facingSign` means *does the NOSE agree with the trail's index
    order*, the follower's `Direction` means *does TRAVEL agree with it*, and those are the same
    fact for as long as the vessel can only fly nose-first. Giving the Urchin reverse made them
    different facts, and the seed then claimed a pilot backing into a ribbon was already pointing
    the way they were travelling — so the rail would have fired them off the way they CAME, in
    the same breath it caught them, while they were still asking to keep backing up. The fix is a
    COMPOSITION (`nose vs index = (travel vs index) × (nose vs travel)`), not a sign flip. Nothing
    reports this class: it is invisible on every forward attach, so the old code passes every test
    that existed and the new case is the only one that fails. **When you add a degree of freedom to
    a vessel, grep for the places that read one of its old consequences as a proxy for another** —
    facing vs. travel, throttle vs. speed, nose vs. course — and ask of each whether the two were
    ever really one thing or merely always equal.

36. **A negative control has to be chosen INSIDE the band where the thing you changed can
    matter, or it proves nothing and says so loudly.** The reverse brake's own contract is that
    the exponential lerp owns the fast fall and the constant rate owns only the tail, so the
    symmetric flag can only change an answer BELOW the crossover `rate / LERP_AMOUNT` (21.67 u/s
    on an Urchin at 65 u/s over 2 s). A control asserting "the flag changes the answer" at
    -300 and -40 u/s therefore failed 2 of 3 — the flag was working perfectly and the test was
    asking about speeds at which it cannot apply. The repaired control sweeps the whole range and
    asserts BOTH directions (every case below the crossover differs, every case above is
    bit-identical), which is a stronger statement than the original intended and is also the
    thing to re-read before anyone retunes `minimumThrottleBrakeSeconds`. **Derive where your
    change is reachable before you pick the numbers you test it at** — and prefer a swept control
    that states the boundary over a handful of hand-picked points, because a hand-picked point
    that lands outside the reachable band is indistinguishable from a broken feature.
37. **`ShipActionSO.StopAction` fires on button RELEASE — for a PRESS-and-forget ability it must
    be a no-op, or the ability silently never works for the AI.** `R_VesselActionHandler` calls
    `StopAction` on every release, and `AIPilot.UseAbilityCoroutine` does Start → wait `Duration`
    → Stop; the Serpent authors `Duration: 0`, so its Stop landed the same frame as its Start. The
    Serpent's fuel pellets cancelled every burn in `StopAction`, which (a) made the ability's whole
    point — overlapping burns — impossible for a human, who cannot press again without releasing,
    and (b) zeroed EVERY AI burn, so AI Serpents never boosted and nothing reported it. When an
    ability's effect has its own clock, give it no release semantics at all; decide this per
    ability rather than inheriting a Start/Stop pair because the base class has one. And when
    several instances of an effect may be live at once, track them as END TIMES retired in
    `Update` (rule 13's stranded-tail trap cannot arise) and make the stacking formula ADDITIVE in
    the thing the player feels: `1 + (m − 1) × n`, not `m × n`, if "four at once is four times
    one" is the promise (`SERPENT_FUEL_PELLETS.md`).
38. **Binding a vessel's FIRST ability icon changes how the lockup treats the rest of its HUD.**
    With zero icons bound `AbilityLockupView` clears every drawing child of the HUD root; with one
    or more it SPARES any root branch a HUD-root component still references. So the first binding
    can resurrect retired UI through a stale serialized reference nobody was reading — the
    Serpent's view still pointed `shieldIcon` at the long-unbound Seed Wall readout, which would
    have reappeared as old art in the row's own corner. Before binding a first icon, list every
    object reference on the HUD-root components and null the ones that point at retired UI.
39. **A new vessel subclasses five or six abstract bases at once, and an unimplemented abstract
    member is invisible to every gate this repo has.** `ButterflyHUDView : VesselHUDView` never
    implemented the abstract `Initialize()`. It passed ten green gates, a compile-and-RUN geometry
    harness and a Roslyn syntax pass over every changed file, and failed in the editor on the
    human's first open — `CS0534`. CLAUDE.md already states why: *a check that cannot resolve a
    type cannot see errors ABOUT that type*, and the failure is worse than silent. When Roslyn
    cannot resolve a base type (every `VesselHUDView`, `VesselAnimation`, `ShipActionSO`,
    `ShipActionExecutorBase` and effect base lives in the `Assembly-CSharp` monolith) it
    **abandons class-body binding and reports nothing**, which reads exactly like clean.

    So a new vessel does this BEFORE writing a subclass, not after:

    - **Run `python3 Tools/Build/check_abstract_member_implementations.py`.** Written for exactly
      this bug; it reproduces it by file and line, and it is `--self-test` negative-controlled.
      It is textual and matches on member NAME, so it catches `CS0534` and NOT `CS0115` (an
      override whose *signature* drifted). Which means:
    - **Enumerate the base's abstract/virtual surface first and copy each signature verbatim.**
      One line per base: `grep -n "abstract\|virtual" <base>.cs`. Do it for every base the
      vessel touches — a vessel typically adds subclasses of `VesselHUDView` (abstract
      `Initialize()`), `VesselHUDController`, `VesselAnimation` (abstract `AssignTransforms`,
      `PerformShipPuppetry`), `ShipActionSO` (abstract `StartAction`, `StopAction`),
      `ShipActionExecutorBase`, and one or two effect SOs (`VesselSkimmerEffectsSO.Execute`
      and friends) — and check the INTERFACES the same way (`CS0535` is the same blind spot;
      `IProceduralHullSource.BuildPreviewPieces`, `IProceduralElementMorphSource`'s two
      properties).
    - **Then verify every EXTERNAL member the new files touch** the same way, because `CS1061`
      is in that set too: `grep -n` the declaring type for each accessor you used
      (`ResourceSystem.OnResourceChanged` is `Action<int, float, float>`;
      `Crystal.EmbeddedIn` is `ILifeFormEntity`, not `LifeForm`). It is ten minutes and it is
      the only thing standing between you and the editor.

    **The failure has a signature worth recognising: a gate battery that is entirely green on a
    branch with 2,000 new lines of C# is evidence about SYNTAX and nothing else.** Say which
    class of error each gate covers when you hand the work back, rather than reporting "all
    checks pass". (Butterfly, 2026-09-22.)


40. **The registrations a vessel's SETUP TOOL cannot write are the ones that get missed — and
    the toybox roster is the one that matters.** A new vessel's editor setup tool authors every
    registration that is an ASSET: the `Vessel Prefab Container`, `DefaultNetworkPrefabs`, the
    `SO_Classlist_*` lists, the camera settings, the class asset. So nobody ever has to remember
    those. **`ToyVesselRoster.Default` is CODE** (`Assets/_Scripts/Controller/Toys/
    ToyVesselRoster.cs`), a hand-written array, and it is what the freestyle **Vessel Changer**
    and the **Spawn Matrix's hangar** both offer from. A hull missing from it cannot be flown
    in freestyle at all.

    It fails in the worst available way: **silently and invisibly.** There is no error, no
    warning and no empty station — the matrix is simply one ship smaller than the fleet, which
    is indistinguishable from a matrix that is correct. The Butterfly shipped with every asset
    registration its tool writes and no roster entry, and the only way anyone would have found
    out is by flying the changer and noticing an absence.

    So, for every new vessel, in the SAME branch that designs it:

    - **Add the class to `ToyVesselRoster.Default`.** Do it when you add the enum member, not
      when the prefab is authored — the prefab is authored later, in the editor, by the human.
    - **That is safe because declaration and availability are separate.** Toys that ACT on a
      hull call `ToyVesselRoster.ResolveOffered(Context, ...)`, which drops any class the prefab
      container has no prefab for, so a declared-but-unbuilt vessel is simply not offered yet
      rather than being offered as a swap that resolves to nothing. **Use `ResolveOffered`, not
      `Resolve`, in any new toy that swaps, releases or previews a hull** — bare `Resolve` is for
      documenting the roster (the codex harvester), not for acting on it.
    - **The gate is `ToyVesselRosterCoverageTests`**, which reads the prefab container and
      requires every registered vessel to be in the roster. It asks the question in the
      direction that cannot fire early, so it goes green the moment the vessel is designed and
      red the moment it becomes spawnable without becoming offerable.

    The general shape, worth more than the roster: **a registration that lives in code is one an
    asset-writing tool cannot perform, so it is the one a checklist has to carry — and enumerate
    the whole set by asking which lists name a vessel, not by reading the list of lists somebody
    wrote down last time.** (Butterfly, 2026-09-22.)

41. **`Custom/SpreadFresnelShader` MOVES your geometry — one WORLD unit along every normal.** Its
    `_Spread` property defaults to `(1,1,1)` and `DangerProjectileMaterial` (every Grizzly round,
    `ExplodableProjectile`, `ProjectileFX`) authors no value, so the vertex stage pushes each vertex
    `normal × _Spread / objectScale` — a constant world unit whatever the object's scale. Two
    consequences. **A visible size is the authored scale + 2**: the trigger bomb's doc table said
    2.5–5 and the screen showed 4.5–7 (rule 4b again — nothing chose that number). And **any
    geometry you add on this material must carry RADIAL normals**, or the push tears it: flat-shaded
    faces separate along their own normals, and true cone normals bloat a spike sideways by a full
    unit. The bomb's spike crown uses the sphere's own normal at each vertex, so the whole spike rides
    the sphere's push and stays seated (`GrizzlyBombVisual.SpikeMesh`, `GrizzlyBombSpikeMeshTests`).
    Before sizing anything against a fresnel-shaded body, read the material's `_Spread`; absent means
    one unit. (Grizzly trigger bombs, 2026-10-08.)

42. **A vessel made by COPYING another prefab on disk inherits four things that are silently
    wrong, and the registration list is longer than the setup tool's.** The Thresher (2026-10-08) is
    a YAML clone of the Squirrel and hit each one:
    - **`GlobalObjectIdHash`** is the source's verbatim, so only one of the two can ever spawn
      (Netcode keys on the hash alone). Compute it as
      `XXHash32("GlobalObjectId_V1-1-<prefab guid>-<NetworkObject fileID>-0")` (verify by
      reproducing the source's shipped hash first) and zero
      `InScenePlacedSourceGlobalObjectIdHash`. Gate: `Tools/Build/check_network_prefab_hashes.py`.
    - **`DefaultNetworkPrefabs.asset`** keys by the root GAMEOBJECT fileID; the prefab container
      keys by the root TRANSFORM. Same object, different ids.
    - **Tests that enumerate `VesselClassType`** fail for a new member with no data:
      `CrystalHullFusionConfigTests` needs four `CrystalHullFusionConfig` entries (a hull that
      draws the source's mesh may reuse the source's bakes — `Matches` keys on mesh + tuning),
      `EnumIntegrityTests` counts members (it was already one behind when the Thresher landed), and
      `OneThumbVesselCoverageTests` must be told a new transformer type exists or it skips the hull.
      `grep -rln "GetValues(typeof(VesselClassType))" Assets/_Scripts` before committing.
    - **Stale keys travel with the copy.** The Squirrel's camera asset carried seven fields
      `CameraSettingsSO` no longer has; `Tools/Build/check_generated_assets.py` (after
      `unity_refcompile`) reports them. To tell inherited findings from introduced ones, commit an
      untouched copy of the source in a base worktree, audit it, and diff the two finding lists.

43. **The fleet's chase camera is HARD-ATTACHED, so any hull rotation faster than a stick can make
    is a camera whip.** Every vessel camera asset ships `CameraMode.FixedCamera`, which sets
    `_disableRotationLerp`: the camera's pose is the hull's rotation × the offset, the same frame.
    A mechanic that rotates the hull itself — snapping onto an orbit tangent, a tug that turns the
    nose, a fling that faces the velocity — therefore swings the WORLD on screen. The Thresher's
    plant (2026-10-09) turned the hull up to **91° in one frame** and read as the camera "getting
    whipped around"; the rope's own tug, the suspect, peaked at only 85–131 °/s. Two lessons:
    - **Measure the hull's per-frame turn before guessing.** Copy the transformer's velocity→nose
      logic into a scratch driver over the pure solver (the Thresher harness's stubs compile it in
      seconds) and record max degrees/frame per scenario. The answer pointed at a different line
      than intuition did.
    - **Cap the camera's FOLLOW FRAME, not the hull.** `CustomCameraController.MaxFollowTurnRate`
      (default 0 = hard-attached) `RotateTowards`s the frame at most N °/s. Set it above every
      stick rate (the Thresher uses 240) and ordinary flying is bit-for-bit unchanged; only snaps
      are spread. Slowing the hull instead changes gameplay — a fling bends by exactly the nose's
      lag. `RearViewLawTests` counts `rotation * EffectiveOffset` pose sites in the camera SOURCE
      (exactly two), so keep the follow-frame local named `rotation` and keep the teleport path
      from adding a third site.

44. **A camera blend toward a MOVING pose reads as rough however long you make it — drive the
    transition yourself between poses that are not moving under you, and hand over only where
    they coincide.** `CustomCameraController.Spectate` blends the settled follow pose toward a
    vantage over `SpectateBlendSeconds`, which is correct and was still the Thresher's "make it
    smoother" report (2026-10-13): on ENTRY the follow pose underneath was still spinning with a
    planted hull, on EXIT a turn-capped follow frame (rule 43) was still swinging onto the new
    heading — so both blends chased a target that moved during them. The fix is on the caller's
    clock: capture the camera's ACTUAL pose, ease (SmoothStep) your own vantage from it to the
    destination — a still vantage going in; the follow pose COMPUTED from the hull's live pose and
    the camera's own offset going out — then `SnapToTarget()` and release with a near-zero
    hand-over blend between two equal poses. Two traps: a computed follow pose must use the SAME
    formula the camera does (the warp field made it `EffectiveOffset * WarpFieldRuntime.ScaleAt`,
    merged in mid-branch — a duplicated formula drifts silently; see THRESHER.md's refactor rows),
    and never ease from `transform` read AFTER shake, or the start pose carries the shake.

45. **A hull snap is a VELOCITY snap first — cap the turn, let the constraint stretch, and reel
    the stretch back with a SPRING, never an exponential.** Rule 43 hides a one-frame hull turn
    from the camera; it does not make the motion smooth. The Thresher's plant replaced the ship's
    heading with the orbit tangent in one frame (91°). Capping the heading's turn rate (300 °/s)
    is half the fix, and it STALLS the ship if the constraint holds — a ship flying radially away
    from the pivot, clamped to the rope, has nowhere to go. So let the constraint stretch while
    the heading turns (the ship swings wide, ~15 u), then reel the stretch back. An
    exponential reel-back steps the radial speed from 0 to `rate × stretch` in one frame — that
    was a single **47°** frame in the measurement — while a critically damped spring seeded with
    the swing-out's own radial speed ramps it (worst 6.9°/frame, which is the orbit's own
    curvature). Measure per-frame heading change in the pure solver (rule 43's scratch driver)
    before and after; `HookOn_TurnsOntoTheOrbitAtTheCappedRate_WithoutStalling` is the template.

46. **Removing a CLONED DONOR'S model is four removals, not one — and the model is never only a mesh.** A hull
    built as a text clone that hides its donor's model (the Stoat over the Squirrel's FBX; the Scarab over the
    Sparrow's) still leans on that model for: (a) the **hit box** — the donor's colliders and `ImpactCollider` were
    ADDED to the model's GameObjects, so they go with it and must be re-authored at the new hull's size; (b) the
    **jet mounts** — the jets are parented to the donor's bones and usually carry a donor-specific steering
    component (the Squirrel's `DriftJet` turns its plume SIDEWAYS every frame unless drifting); (c) the **hull-fusion
    bakes**, keyed to the donor's mesh — with no model left the hull is generated at runtime and the fusion solves on a
    worker (`CrystalHullFusion.Prewarm`), so the entries ship with no bake; (d) the **nested-instance plumbing** —
    `m_AddedGameObjects` entries naming objects you are KEEPING must be detached before the instance is deleted.
    Do it as a document-level pass with a reference-integrity gate (every local `{fileID}` names a document in the
    file), never by deleting line ranges: `author_stoat_assets.py` stage 6 (`remove_instance`,
    `remove_gameobject_tree`, `dangling_refs`) is the reference, and it took the Stoat from 4,381 lines to 2,038 with
    zero dangling references. (Stoat own-vessel pass, 2026-10-13.)

47. **A procedural hull with NON-CONVEX pieces needs a parity-ray winding test, and hinged SIBLINGS must be posed
    as a chain.** The Stoat harness checks winding as "every face points away from its piece's centroid" — exact for
    convex pieces and wrong for a torus (a hitch ring's inner faces point AT the centroid) or a curved blade. The
    Thresher's harness (`Tools/Build/thresher_hull_harness`) instead offsets a point a hair along each face's front
    and counts ray crossings with the rest of its closed piece (odd = the face points inward), negative-controlled
    with a flipped face. Second: parts the builder emits as SIBLINGS (so each carries its own mesh) but that read as
    one limb — a tail in segments — open a gap at every joint the moment each rotates about its own pivot. Pose them
    with one composition (`ThresherSwimMath.PoseChain`: joint k sits at joint k−1's ACCUMULATED rotation applied to
    the rest offset) and assert in the harness that each segment's end, carried by its own pose, lands on the next
    pivot over a full beat. Third: the second clone to drop its donor model reuses the first one's machinery —
    `author_thresher_assets.py` IMPORTS `author_stoat_assets`'s document-model helpers (split_docs, remove_instance,
    dangling_refs) rather than copying them; their error text still says "Stoat.prefab" (a refactor row in
    THRESHER.md). (Thresher own-vessel pass, 2026-10-13.)

48. **A LOCAL-only presentation state must never gate a SIMULATED consequence — move the predicate into
    the per-peer step and make the presentation follow its edges.** The Thresher's launch view was decided
    inside the camera code (`_spectating`, the local pilot only), and "turn the trail off while the
    crosshair is up" read as one line against it. On the owner, yes; but trail prisms are laid on EVERY
    peer, and a guest's copy of the hull has no camera state, so it would lay a ring of prisms the owner
    never laid. That is a permanent prismscape desync, not a visual glitch. The fix (2026-10-14) moved the
    engage/release rule into `StepChain` as `LaunchViewUp`, built only from state every peer simulates
    (the chain's spin, the triggers as replicated edges), and the camera switches on ITS edges, so
    crosshair-on == trail-off holds by construction. Before keying a consequence to a camera, HUD or
    input-depth state, ask whether a remote copy of this hull can see that state; if not, it has to be
    computed somewhere that one can. A shared last-writer flag (`SetSpawnerPaused`) is written on EDGES,
    never per frame, or it fights its other writers every frame.

49. **An ability's object the pilot must SEE goes inside the chase camera's frustum — "beside the hull" is off
    screen.** The Stoat's Time mode laid its attractor square to the side at the orbit radius (150 u) with the
    chase camera 21 u behind: ~80° off the view axis, outside every FOV the game ships. In play: "I couldn't see
    the poles at all and was just pulled right or left." Fixed (2026-10-14) by laying it 150 u AHEAD and 45 u to
    the side, where a catch then takes over (`StoatSlingMath.CatchPair`, a test asserts < 30° off the nose).
    Before shipping a placement, compute its angle off the camera's forward from the shipped camera settings
    (`StoatCameraSettingsSO.followOffset`, the FOV) — a cue the pilot cannot see is an unexplained force.
50. **Never draw instanced `Sprites/Default` (or any sprite shader) with `Graphics.RenderMeshInstanced`.** Its
    instanced variant reads `unity_SpriteFlipArray` / `unity_SpriteRendererColorArray` per instance; only a
    `SpriteRenderer` fills them, so both read ZERO and `UnityFlipSprite` collapses every quad to a point. No error,
    nothing drawn. The Stoat's 3D path dots shipped that way and the path vanished ("I no longer see the
    foresight"). Draw custom geometry with a shader whose only per-instance datum is the matrix the call fills
    (`CosmicShore/StoatPathDots`, shipped via a `Resources/` material so builds carry it) — and for many
    billboards, ONE dynamic mesh with the colour in the vertex colour beats N instances.
51. **Amoebius compiles `Assets/_Scripts` LIVE: a Unity API its shim lacks breaks the engine's build.** The
    reference compile (`unity_refcompile`) is against real Unity and stays green; it cannot see this.
    `Graphics.RenderMesh`, `Mesh.Clear(bool)`, ranged `SetColors` / `SetIndices`, `RenderParams.camera` and
    `Vector3.RotateTowards` were all missing (2026-10-14). Build it (`dotnet build Port/src/CosmicShore.Live`,
    .NET 10 SDK) whenever a change calls an engine API the game did not call before, and write to the overloads
    both have (`RenderMeshInstanced` with one identity instance, list-based mesh setters). A game branch does not
    edit `Port/` (Port/CLAUDE.md); a missing API worth having is a port-branch row.
52. **Anything a peer DECIDES from input must read input every peer has - and a GESTURE is input no
    AI has.** Three Rhino defects, one shape (2026-10-16, `R_VesselActions/RHINO_SWORD_AFTERIMAGE.md`):
    - **A press/release event is not a pose.** Remote replicas posed the sword from the replayed
      press events - a full ±1 swing the moment a trigger crossed its deadzone - while the pilot
      posed it from the analog depth, and every peer cuts prisms against its own blade, so a
      half-pull that missed for the pilot cut on every other screen. `InputStatus` already
      replicates the analog trigger MIRRORS (owner-write) and the DEVICE; pose from those on every
      peer and keep events only for a device that writes no mirrors.
    - **An owner-only grader with no event to end it latches every replica.** The graded ramp ends
      only when its own `Tick` sees the pilot leave the grace band (its release event is the top of
      the slope, not an end), and `Tick` returned early off the owner - so every replica held
      `IsBoosting` and ×16.8 for the rest of the turn. Grade from the replicated sticks everywhere.
    - **Owner-authoritative STATE needs a relay, not a hope.** Energy banked from per-peer kills and
      an energize phase run on per-peer clocks decided what pops; `SwordfishSwordNetworkRelay` (energy,
      phase, surge bit, owner-write) is the shape. Route the mirrored phase through the same setter
      the owner uses, so the edges (ignition re-dispatch, FX, the afterimage window) fire everywhere.
    - **No AI raises `FullSpeedStraightAction`** - only a human input strategy does - so an ability
      bound to the gesture is human-only until an `AIBoostPolicySO` presses it; and an ability posed
      by TRIGGERS is human-only until something writes the trigger mirrors for the autopilot
      (`SwordfishSwordAutopilot`). Ask of every new ability: what presses it when the pilot is a bot?
53. **On a PHONE, lifting the thumb is an instant `Idle()`: ease every stick term INSIDE the animation.**
    `TouchInputStrategy` sets `InputStatus.Idle = true` the frame the last thumb leaves the glass, and
    `VesselAnimation.Update` then calls `Idle()` INSTEAD of `PerformShipPuppetry`. An animation whose `Idle()` is
    `Drive(0f, 0f)` and whose pose takes the raw stick (`yaw * bankDegrees`) snaps a full-stick bank or tail swing to
    rest in one frame - invisible on a pad (it rarely goes idle mid-turn), a "glitch" on mobile. The eased stick
    (`EasedLeftJoystickPosition`) does not help: `Idle()` never sees it. Keep `_yaw = Lerp(_yaw, yaw, 1 - Exp(-10 dt))`
    in the animation (Thresher, Shrike, Brittle Star do; Stoat and Angler did not, `Docs/REFACTOR_BACKLOG.md` S29).
    Garrett's Thresher mobile run, 2026-10-19 (`cece/elegant-goldberg-eanwgx`). The Squirrel/Serpent's
    `MantaAnimationContoller` snapped the other way, by writing `Idle()` at a different scale and sign than its
    puppetry (`Pitch = currentPitch` against `-currentPitch * 2`; the Sparrow's controller halved the same way) -
    `Idle()` and puppetry must share ONE setter (`WriteAnimatorPose`, 2026-10-21; S29 lists the audit).
54. **Secondary motion (a tail, a cord, a fin) is driven by STATE, never by a clock - and must be frame-rate proof.**
    A sine "beat" is a wiggle the pilot did not cause; it reads as noise, and worse at 30 fps. The Thresher's tail
    (2026-10-19, `ThresherSwimMath`) is the shape: aim at something real (a point down its own chain), give each
    joint a damped spring (stiffer at the root, softer at the tip, damping under 1 for a sway), drag it by the
    hull's OWN rotation delta (read off the vessel root, not the banking hull the animation itself writes), and
    integrate in fixed sub-steps (<= 1/120 s) with a clamped frame, so the pure math can be tested at 30 and 144 fps
    for the same pose. Two traps on the way: a target that can swing to DEAD AHEAD flips sides through 180 deg -
    fade its weight out before it gets there; and a `Mathf.Sign(local.x)` of a body towed on the centreline
    flickers every frame - hold the side until the body is clearly across (|x| > 0.2 |d|).

55. **A shader you only `Shader.Find` is not in the phone build - and the ability works in the Editor.** The
    Wrasse's kite, tail and motes drew nothing on an Android development build (2026-10-19): `KiteNavigatorView`
    found URP/Unlit by name, nothing in the project referenced it, so the build stripped it, `Shader.Find` returned
    null, and the fallback (Sprites/Default without instancing) made `RenderMeshInstanced` throw every frame. The
    Editor has every shader, so no editor playtest can show this. Ship the shader through a REFERENCED material
    (`Resources/KiteNavigatorUnlit.mat`: transparent, `m_EnableInstancingVariants: 1`, the keywords the code sets)
    and tint copies of it. Two consequences: that material now puts URP/Unlit in every build with only ITS variants,
    so the 12 other runtime `Shader.Find("Universal Render Pipeline/Unlit")` callers start finding the shader and
    run on the nearest kept variant (T-20261019-41bb); and a failed lookup must log an error, because "the effect
    is simply not there" is the only symptom otherwise. `/asset-surgery` records the particle-shader twin.
56. **Raise a UI press on the pilot's `InputStatus`, never on the action handler.** Every on-screen control that
    fires an ability (`AbilityCardPress`, 2026-10-19) calls `InputStatus.OnButtonPressed.Raise` / `OnButtonReleased`,
    the channel every input strategy uses, so it inherits the autopilot / mute / suppression gates, the device byte
    the press replicates with, and the card highlight. `PerformShipControllerActions` is local-only and skips the
    RPC; `PerformShipControllerActionsReplicated` is the AI's path and skips the gates. And a touch that starts on
    such a control must be kept out of touch flight (`FlightTouchClaims`), or the same finger also steers and fires
    the one-thumb drift edges.

57. **To move part of an ANIMATOR-driven hull from code, write in `LateUpdate` on top of the animated pose — and
    undo your own write on any bone the Animator did not rewrite.** The Squirrel's model is an Animator
    (`MantaAnimationContoller`, single-frame poses in blend trees), which rewrites bones between `Update` and
    `LateUpdate`; anything written in `Update` is erased, and an absolute pose written in `LateUpdate` throws the
    takes away. `DriftEngineSwivel` (2026-10-21) applies its swing to the animated pose in `LateUpdate`, records the
    local pose it wrote, and at the next `LateUpdate` restores the animated pose on any bone still holding EXACTLY
    that write (`Equals`, not `==`, which is approximate) — a bone no clip animates would otherwise compound the swing
    every frame. Read every part's pivot and axis BEFORE writing any of them, since writing a parent bone moves its
    children. A child (a jet on a bone) then rides the part with no code of its own. Two audio traps from the same
    branch: **a state that ENDS this frame has usually already been undone by the time you read it** (the drift
    release reads the slip angle off the last DRIFTING frame, because Grip rotates Course back onto the nose the
    moment the drift lets go); and **a new behaviour on a component several hulls share defaults OFF in code and is
    switched on in the one prefab that asked** (`DriftAudioController` also plays the Dolphin's drift).

58. **Every vessel has a PHONE SCHEME, and a new one needs a row in `Tools/Build/author_touch_profiles.py`.** A phone
    has no trigger depth, can never hold LT+RT (lifting the second thumb is "let go of everything"), and a thumb that
    leaves its stick to reach a card fires that thumb's lift ability on the way (Garrett, 2026-10-21,
    `Docs/Reports/MOBILE_VESSELS.md` §8). So each hull picks one: **ThumbLifts** (abilities on thumb lifts, cards show a
    lift glyph and are not buttons) or **TotemButtons** (lifts raise nothing; cards plus `extraButtons` are the
    controls, laid out round the right thumb in millimetres). Ask of every new ability: *how does a phone press it?*
    A trigger-depth read needs a press fallback (`max(analog, held)`, the Thresher and Angler pattern) or a hold-time
    ramp (the Stoat's `Hold01`); an LT+RT ability needs a both-thumbs-off form (`idlePullsBothTriggers`, the Rhino) or a
    card; tilt (`gyroRollOnOneThumb`, `tiltSteersWhileIdle`) stands in for the axis a lifted thumb gave up (the roll one
    is an ANGLE, one to one with the phone like an AR window, `IInputStatus.HoldsRollAngle`, applied to the command so the touch nose lag filters sensor jitter; the steer is a stick). The gate:
    `author_touch_profiles.py --check` fails when a TotemButtons hull shows a card or button whose input resolves to
    no action on touch (it caught the Stoat, whose only bindings were the pad overrides, and the Angler, whose paint and
    erase read only trigger depth), and a ThumbLifts card whose lift glyph names a lift nothing is bound to. **A
    component that reads a trigger itself (a crew seat, an executor) is the same question with no card to catch it:**
    the Wrasse's and the Orca's seats read only `RightTriggerAnalog` / `LeftTriggerAnalog`, so a phone pilot had no
    boost and no shield until the triggers became bindings (`CrewTriggerActionSO`, 2026-10-21: "The grouper can not use
    boost on mobile"). **Bind the stick events, not the "only" ones:** a lift raises OnlyRight/OnlyLeftStickAction at
    once AND `RightStickAction` / `LeftStickAction` for the thumb that flies on (`TouchInputStrategy.HandleRightStick`),
    the pair a pad raises, so one shared `RightStickAction` binding already reaches a phone (the Dolphin, Rhino and
    Honeyguide work that way); a touch override on 11 / 12 is only for an ability that must differ on a phone.
    Run `Tools/Build/touch_controls_harness/run.sh` after touching the layout or tilt.
    **A seat whose hull the AI flies cannot take its phone buttons through `InputStatus`**: while a person aims a crew
    turret the hull is under autopilot and `R_VesselActionHandler` drops the press. Bind the `TouchButtonView` to a
    sink instead (`Bind(Action<bool>)`, the Orca's gunner Fire / Missile, `OrcaHUDController`), lay it out with
    `TouchButtonLayout` + `TouchControlsHud.LayoutSettings`, and have the aiming finger skip any touch that STARTED on a
    claimed region (`FlightTouchClaims.Claims(startPosition)`), or the thumb on the button also aims and also counts as
    half of a two-finger gesture (2026-10-21).
    Two fleet rules ride with it (2026-10-21): **a human pilot's nose follows at their DEVICE's rate** - every
    transformer's RotateShip goes through `VesselTransformer.NoseFollowFraction` (never write `LERP_AMOUNT * dt` into a
    new override; read `NoseFollowRate` to predict a hull), which since 2026-10-23 reads one dial per device
    (`PilotNoseFollowPerSecond`: pad `GamepadFlightConfig` 1.5, touch `TouchControlProfiles` 9, keyboard and mouse
    none; never per hull; an AI hull keeps the fleet's 1.5/s unless a mode sets `AINoseFollowPerSecond`, which only
    Switchback does, by difficulty) - and **Invert Y is the setting's alone** (`ApplyInvertSettings` in every
    input strategy; a pitch never carries a sign of its own; `InputInversionTests`).
    **The pad's smoothness IS its one-stage nose lag; neither a curve nor a smoothing chain replaces it** (Garrett,
    2026-10-23, `cece/serene-galileo-t77xt3`). A response curve shapes how FAR a stick turns the hull, not how the
    turn unfolds, so it gave back none of the smoothness. A chain of 4-6 fast first-order stages is smooth to many
    derivatives with half the mean delay, and it read as "much worse input lag", because a multi-stage chain starts
    almost STILL (0.7% of a step on the first frame) while one stage takes its biggest step on the first frame. The
    feel a pilot wants is "responsive, but eases into its target": answer at once, round the end. Judge any future
    filter by its FIRST-frame response, not its settling time.
    Three traps this cost (2026-10-21): **`BaseInputStrategy.ResetInput` clears `InputStatus.Idle`**, so a strategy that
    re-tests `Idle` after resetting re-raises `IdleAction` every frame - track the edge in the strategy (`idlePressed`);
    **the Input System starts every sensor disabled, and enabling one wakes every reader of it** (tilt enabling the
    accelerometer would have woken a dormant 0.1 g FlipAction detector, so the detector was retired with it); and
    **`AddComponent` runs `OnEnable` before a factory sets the fields `OnEnable` reads**, so a UI control that registers
    a `FlightTouchClaims` region in `OnEnable` must register again at the end of its `Create`.

59. **Show what an ability will hit IN THE WORLD, and light exactly what it will break** (Garrett, 2026-10-21: "always go
    for the 3d in world solution over the 2d flat text solution"; LOCKED in `Docs/claude/SHADERS_AND_PERFORMANCE.md`).
    A pending blast, a target or a range is shown on the mass itself through PrismLit (`Docs/LIT.md`), not as a screen
    ring or a word. Two traps the Orca's bomb seat paid for (`OrcaCrewView.LightBomb`): **`PrismLit.PublishAimed` is
    CONE-ONLY** (it is the Echo Sight's channel; a sphere published there is read as a cone), so any other shape goes
    to the light bank (`PublishLight(sourceId, LitVolume.Sphere(...), ...)`); and **a bank light gates to ONE domain**,
    so a blast that spares its own domain publishes one light per domain it breaks (each fielded rival from
    `GameDataSO.RequestedDomainCount`, plus neutral Blue), never one ungated light that also lights the pilot's own mass.
60. **A vessel with TWO views draws its marks per camera, or the second view inherits the first's** (Marlin and Jacks,
    `cece/sharp-faraday-gq7m65`, 2026-10-21: "make the dots that form the radius much more subtle to the marlin").
    `AnglerWorldMarks` billboards toward the camera given to `Begin`, and `Graphics.RenderMeshInstanced` with no
    `RenderParams.camera` draws in EVERY camera. So one set faced at the pilot's camera also shows, edge-on and at the
    pilot's strength, in the crew's top-down view, and a per-view look (full in one, faint in the other) is impossible.
    Keep one `AnglerWorldMarks` per view and call `Begin(cam, onlyThisCamera: true)` on each. And a vessel whose view is
    sized for a THUMB (a touch-run crew) frames it from a reference phone (`JacksMath.ThumbViewSpan`), the same
    span on every device, keeping the gameplay length (the ring) independent of the view: a span the ring is derived
    from cannot be zoomed without changing the game.


61. **A runtime COPY of a live vessel part (a second blade, a mirrored arm) is cloned under an INACTIVE holder and
    stripped before it wakes.** The Rhino's surge ring (`SwordfishSurgeSwordRing`, 2026-10-26) needed seven more swords that
    cut exactly like the real one. A clone of the blade root carries everything that makes a blade a blade (mesh, both
    trigger colliders, the kinematic body, `SkimmerImpactor` + `ImpactCollider` wired to the CLONE by Unity's internal
    reference remap, its own `SkimmerSwingKinematics`) - and also the one-of-a-kind parts, whose serialized references
    point OUTSIDE the clone and still reach the original: `SwordfishSwordFXController.bladeTracers` names the fuselage's five
    tracers, so a woken copy would re-seat and tint the pilot's own streaks. So: `Instantiate` under a holder whose
    GameObject is INACTIVE (no Awake / OnEnable runs on the copy), `DestroyImmediate` the one-of-a-kind components, then
    arm what is left (`Skimmer.Initialize(status)`, `HasExternalScaleDriver = true`, `SwordState` = the real sword's, so
    every copy cuts through the same effect chain and reads the same energized state), and only then activate. Before
    trusting the remap, list each copied component's serialized object references and sort them into "inside the clone"
    (remapped) and "outside" (shared with the original). Pose every copy from the original's LIVE local pose in
    LateUpdate, after the executor that writes it, and copy the body's MaterialPropertyBlock so the look follows too.
62. **An ability that moves the camera writes a POINT-OF-USE multiplier on `CustomCameraController`, never
    `_followOffset`** - the same rule `RearView`, `FollowHeightScale` and `SurroundFraming01` follow, for the same reason:
    adaptive zoom and every settings re-apply write `_followOffset`, so the first of them to fire would silently undo the
    ability. The Rhino has two (2026-10-26): `SurroundFraming01` (the surge: straight back and centred on the hull) and
    `VesselDistanceScale` (the blade's Space length: the camera pulls back in proportion). Both reset in
    `SetFollowTarget`, both are written only for the LOCAL HUMAN pilot (an AI, a remote copy or the lava lamp's
    autopilot must never move this machine's camera), and the owner releases them on disable (`SwordfishSwordLengthCamera`). Keep
    the hull where it sat on screen by scaling the LOOK POINT with the offset. FOV stays the player's (rule 21).
63. **To move an ability to another button, change the BINDING's owner, then measure who reads the old button.**
    `cece/sweet-mendel-yoq3vo` (2026-10-27) moved the three RB abilities to Y. What it learned:
    - **RB is `FlipAction` (InputEvents 3), and the name is legacy**: it fires whatever a hull binds there. RB also
      writes `InputStatus.Throttle`, but a hull reads that only with `toggleManualThrottle`, which no shipped prefab
      sets. Reading `GamepadInputStrategy` alone said "RB is boost and flip". The prefabs said "RB is three
      abilities". Ask the consumers (`grep -l "InputEvent: 3" Assets/_Prefabs/Spacevessels/*.prefab`, the maps'
      `Input:`), never the producer.
    - **A binding lives in two places**: the prefab's `_inputEventShipActions` and the `ElementalAbilityMapSO`'s
      `Input` (which the HUD chip reads). A generator that authors the vessel owns both. Change its table, or the
      next run puts the old button back. The Shrike's generator re-applies bindings on every run. The Brittle Star's
      applies them only inside its one-shot clone, so after editing its table you also edit the prefab line, and its
      `--check` confirms the two agree.
    - **The executors find their controls by event** (`Enum.GetValues(typeof(InputEvents))`), so the AI follows a
      rebind with no change. The control-chip tests name events, so update those.
64. **A speed buff on a TETHERED vessel must carry the tether, or the tether takes the buff back.** The fleet's
    `throttleMultiplier` scales only a frame's travel, never the momentum, so it reads like the clean way to say "N x
    what the physics gives". It is not, for anything whose physics reads the hull's POSITION against a body it is tied
    to. `cece/sweet-newton-78wr4o` (2026-10-30) gave the Thresher's aimed launch a x3 exit: the chain saw the hull run
    ahead of the ball, stretched, and braked the physics to its 42 u/s floor in 0.25 s, so 3 s after the launch the
    ship had gone 579 u against today's 532 (RT held), and 622 against 655 with RT released, which is worse than no
    buff. Carry the whole rig by the extra travel after each move (ball, pivot and chain links with their previous
    positions, so no link gains a velocity; `ThresherExecutor.CarryRig`), and sweep the carried stretch so the ball
    still hits what it passes. The physics then stays today's frame for frame (1 272 u and 1 570 u). **Test the
    untouched half**: assert the physics speed trace equals the unbuffed one, not only that the ship went further
    (`ExitBuff_MultipliesTheExitAndLeavesThePhysicsAlone_BecauseTheRigIsCarried`).
65. **Entering a mode that hands the sticks a new job must EASE their authority in, never latch them off.** A stick
    already over when the job changes (the turn the pilot was flying, now an aim at 180 deg/s) jumps the new job at
    full rate on its first frame. Ignoring the stick until it re-centres stops that and reads to the pilot as "the
    controls disengaged ... I had to return it to home position and move the sticks again" (Garrett, 2026-10-30, on the
    Thresher's snap aim). Ramp the authority from 0 to full over a short dial (`ThresherCameraFraming.AimStickAuthority`,
    SmoothStep over `aimStickEaseSeconds` 0.3): a held stick starts working on the first frame and never stops.

66. **A skimmer runs its vessel effects on ENTRY, so a contact meant to keep working while a rival STAYS needs the
    standing-contact path, and a take priced in petals must price its silence and score in petals too.** The Tiger
    Moth's shred (`cece/gallant-gauss-1lsqle`, 2026-10-31: one petal of one random element per Charge-scaled tick)
    found that `SkimmerImpactor`'s stay handler runs no effects: Dustup had been designed around "one dusting per
    pass" because of it. The shape that works: `SkimmerImpactor` keeps the hulls standing inside it (only while its
    container holds an effect whose `RepeatsWhileInside` is true, so no other skimmer pays), the vessel's own component
    calls `ReapplyVesselEffectsToOverlapping` every frame (the vessel twin of the Rhino's prism re-apply), and the
    reporter's latch window paces it. The take implements `IPacedContactPetalTake`: its own window
    (`SameVictimCooldownSeconds`), its worth in petals (`PetalsPerTake`, which `CombatHitDrain.TryAdmitPetals` silences
    for), and `CanTakeFrom`, so a victim with nothing to take is not admitted. Score follows petals: one hit of the class
    per `CombatHitDrain.PetalsFor(class)` petals (a Strike is 3.2: ten points to the petal, on four elements). Two
    consequences to check before adopting it: a mode scored on that contact now scores on TIME in contact (re-tune its
    target), and a one-element take must pick among the elements the victim HOLDS by their replicated level, or it
    lands on an empty element while another still has petals.

67. **SPLITTING one vessel's kit into two hulls: clone first, strip second, and the weapon is often the skimmer.**
    The Rhino became the Rhino (the plough) and the Swordfish (the sword) on 2026-11-07
    (`Tools/Build/author_swordfish_assets.py`, `R_VesselActions/SWORDFISH.md`). Four things that recipe learned:
    - **One generator, two one-shots, in order:** clone the donor WITH the kit (fresh hash, rule 42), then strip
      the kit from the donor in a document-level pass gated by `dangling_refs` (rule 46). Each stands down once
      its output is committed (the clone while the new prefab is absent, the strip while the donor still carries
      the kit's executor), and `--check` holds both prefabs' invariants. The strip found a dangling reader nothing
      named (an INACTIVE `CameraZoomFollowScaleProvider` pointing at the blade driver): let the gate find them.
    - **The weapon may be the vessel's only near-field skimmer**, so removing it silently stops elemental crystals
      (rule 11). Keep the skimmer as a crystal catcher (static scale, a haptics-only container) instead.
    - **Re-point the modes, the models AND their generators**: a mode seated on the old hull for the kit you moved
      (Cleave, Astro League) needs the card, the scene's `aiInitializeDatas`, the mode preview's `Vessel:`, the
      training catalog and the generator that authors the card; a balance model keyed by hull name
      (`broadside_balance.py`) needs the row renamed, not duplicated, when only one hull has the verb.
    - **`element_ability_table.py` resolves an L5 gate only when the `IsUpgradeActive` argument IS the serialized
      element field.** A helper `UpgradeActive(status, element)` hides every gate behind one parameter and the
      table reports "UPGRADE IS PROSE". Call `abilities.IsUpgradeActive(<field>)` at each site.

68. **An element's dial is a continuous quantity, not a PETAL COUNT** (Garrett, 2026-11-10: "move away from charge
    being coupled to elemental petals. it is too coarse to adjust"). A petal take settles in whole petals, so Charge
    0 -> 10 on a 1.2-petal bite moves it by about one petal and there is nothing in between to tune. Three hulls were
    re-cut on `cece/cool-dijkstra-4puf92` and they are the pattern: the take goes flat (its priced value), and the
    element moves something continuous the pilot plays with - the Manta's shared FUSE length at each reset
    (`MantaStingConfigSO.fuseScale`; moved to TIME 2026-12-11, a duration being Time's verb, and the Manta's Charge
    now sizes every bloom, `blastScale`), the Squirrel's minimum JOUST SPEED (`JoustSpeedConfigSO`, vessel and lifeform
    jousts), the Scarab's shove COOLDOWN (`ScarabCavitationBlast.cooldownScale`, snapshotted when it fires). Read it
    (`MantaStingConfigSO.fuseScale`), the Squirrel's minimum JOUST SPEED (`JoustSpeedConfigSO`, vessel and lifeform
    jousts), the Scarab's shove COOLDOWN (`ScarabCavitationBlast.cooldownScale`, snapshotted when it fires; moved to TIME on 2026-12-11 as a tempo leak, Charge now widens the plate, `plateRadiusScale`). Read it
    at the REPLICATED level wherever more than one machine decides the outcome (a joust, a blast every peer fires)
    and at the live level where only one does (the Manta's fuse runs on the bomb's simulating machine only). Still
    coupled when this was written, and each the owner's call: the Swordfish's sword steal, the Thresher's ball hit,
    the Goby & Pistol's rings, the Meerkat's zaps (`element_ability_table.py <Hull>` shows each).
    **A behaviour can have several DECIDERS, and the gate goes on all of them** (rule 26's lesson, met again). A
    Squirrel joust is decided in FOUR places: the scored hit and steal (`VesselCombatHitBySkimmerEffectSO`), the
    joust point and its blast, which is what the Joust mode counts (`VesselExplosionBySkimmerEffectSO`), the friendly
    buff (`VesselOvertakeBySkimmerEffectSO.Execute`) and the lifeform joust (`VesselWitherLifeformByCrystalEffectSO`).
    The first cut gated three; the ship review found the joust point still scoring a joust that stole nothing. Two of
    those assets are shared by five hulls, so the rule rides the hull's OWN sibling effect (`IContactAdmission`,
    asked through `ContactAdmission.AdmittedBySiblings`) and the shared assets stay byte-identical. List the deciders
    by grepping the CONDITION the old rule used (here the overtake test, `Speed <= ...Speed`), not the effect you
    started from. **A live measurement on a card** (the joust speed against its minimum) is generated in
    `EnsureGeneratedAbilityIcons` and bound with `BindGeneratedAbilityGauge`, so the lockup adopts and styles it like
    an authored gauge; its threshold is drawn the way the Rhino draws Momentum (ticks below, a gap through the fill
    once past). Three views now carry that mark code (Sparrow, Rhino, Squirrel): `Docs/REFACTOR_BACKLOG.md` S118.

### 4.x Placing prisms from a vessel ability — shield sizing

An ability that BUILDS with prisms (the Scarab's switch dais, the Urchin's track, a boost ring)
inherits two traps that have each cost a round-trip:

- **`AdmitTargetScale` goes AFTER `Initialize`**, never before — `Initialize` -> `ResetState` ->
  `RestoreAuthoredScaleWindow()` undoes the widening and re-clamps against the restored window.
  The interactive prism pool's window is `(0.5,0.5,0.5)..(40,10,10)`, so a stated size outside it
  is silently trimmed with no error anywhere.
- **A shielded or super-shielded prism is 3x the box it replaces**, and the two tiers differ:
  the octahedron's vertices are ON THE AXES, the stella octangula's spikes are at the CUBE
  CORNERS (circumsphere `3S*sqrt(3)`, i.e. `sqrt(3)` bigger than its own bounding box). Size from
  the measure the design cares about and derive it from `CIRCUMSCRIBING_SCALE`. Full table:
  the `asset-surgery` skill, "Trap: a SHIELD's size is not the prism's size".
- **Anything you keep a PRISM REFERENCE in must be identity-tested before you act on it later.**
  Rule 30's trail-membership test only exists for prisms in a `Trail`; an ability that lays loose
  prisms (a switch's membrane, a ring, a placed structure) has no such stamp, and `p.destroyed` is
  useless because the recycled prism is ALIVE. Use `prismProperties.TimeCreated`: `Prism.Initialize`
  re-stamps it on every pool issue, so remembering `(prism, laidAt)` and skipping any entry whose
  stamp has moved is an exact "same object AND same life" test. Without it, tearing your own
  structure down destroys live mass belonging to whoever the pool handed it to.
- **When a value has both a FLOOR and an invariant-preserving CEILING, the ceiling must be applied
  LAST.** A generated structure whose no-overlap guarantee comes from clipping each element into
  its own region loses that guarantee entirely if a "minimum size" clamp runs afterwards — the
  clamp cheerfully pushes an element back out of the region, and nothing announces it. Order the
  clamps so the invariant wins, and prove it with a test that sets the floor absurdly high.
- **ROTATING a super-shielded prism changes how far it reaches in your plane**, so a pose is a
  clearance change. Axis-aligned it reaches `1.5S*sqrt(2)` in-plane; aim a spike into the plane
  (e.g. `(1,1,1)` at a target) and the reach becomes the full `1.5S*sqrt(3)` — 22.5% more, for
  free, with nothing to warn you. Re-derive the clearance whenever you re-pose one, and compute
  its silhouette as the projected hull of its eight spike tips rather than a hard-coded octagon,
  which is only the outline of an AXIS-ALIGNED sun.

### 4.x1 MOVING a live prism from an impact effect (the Rhino plough, 2026-10-13)

An effect that relocates a prism it touched, rather than destroying it, uses the platform's mover
contract — the one `ThreatGrove.PoseAndFly` and `BuilderPrismWorld.Settle` already follow — and
copying only half of it fails silently:

- **Set the transform to the END pose, then `Prism.NotifyPositionChanged()`** — the spatial index,
  the shield shell's pose and the companion render entity all track the transform only through
  that call. Skip it and AOE queries, growth probes and the shell keep the old position.
- **Animate with `PrismRenderService.StampFlight`, never per-frame transform writes.** The visual
  walks in from the start while gameplay is already final; the stamp's velocity is
  `delta × π / (2T)` (its full vector is `v·2T/π`). Then `EncapsulateBoundsPoint` the START in
  object space, or the sliding visual frustum-culls against its resting box.
- **Keep `prismProperties.position` in step** (the sibling mover does) even though nothing reads it.
- **Make the move idempotent.** A multi-collider hull, or the shell tier plus the box tier, reports
  one contact more than once in a frame; a move written as "+N" applies twice. Write it as "land
  at X unless already there" (`RhinoPlough.LateralShove`).
- **Super-shielded mass answers through `Prism.AbsorbSuperShieldHit`** and does not move — that is
  the immovable tier, and arena edge linings are built from it.
- **Removing a destroy is a SCORING change wherever that vessel is mandatory.** The plough stopped
  hull rams counting in Cleave (Rhino-only, scored on destruction) — check the mono-vessel modes'
  scoring the same way rule 31 asks of a defensive ability.

### 4.x2 A `[Range]` on a vessel action's SO is a drawer, not a constraint

`RangeAttribute` is a **property drawer**: it clamps in the inspector and not at deserialization.
So a serialized value outside its own range is LIVE — the Serpent's `coneHalfAngleDegrees` carried
`[Range(0.05f, 5f)]` and shipped an authored **10** that worked perfectly, and would have snapped
to 5 the first time a human clicked that asset. The failure is a retune nobody performed, arriving
on whoever next opens the inspector, with no diff and no console line.

Two consequences whenever you author an asset value by script (a generator, `sed`, a hand edit of
the YAML): check it against the field's own attribute, and when you widen a design past a range,
widen the `[Range]` in the same commit. `[Min]` behaves identically — it is also just a drawer.

### 4.y Spawning a vessel outside the turn flow (a toy, a rig, a mid-match release)

Anything that spawns a vessel somewhere other than the standard spawn-then-turn-start chain
inherits four traps. All four presented as "the ship is there but does nothing / has no trail",
which is the least diagnostic symptom in the fleet.

- **A vessel released at speed 0 lays NO TRAIL, and the reason is a threshold you cannot see
  from the vessel.** `VesselPrismController`'s spawn loop only lays a prism above **3 u/s**, and
  the pair-init hands every vessel a dead stop (`GameDataSO.AddPlayer` -> `Player.ResetForPlay`
  -> `VesselController.ResetForPlay` zeroes `Speed`). The menu vessel SWAP already solves this -
  `SetPose` then `SetInitialSpeed`, in that order - so copy both halves, not just the pose.
- **The AI's own drift PINS the cruise speed at the value the vessel carried in**
  (`VesselTransformer.StepTowardTarget`, `_driftSpeedHeld`; the vector model's equivalent is
  `DriftThrottlePolicy.Locked`). A bot that drifts before it has accelerated stays pinned near
  zero *indefinitely* - so the trail never comes on at all rather than coming on late. Whichever
  hull's authored `AIPilot.abilities` entry is a drift exposes this first (today: the Dolphin).
- **`Player.StartPlayer` ALREADY runs the autopilot branch for a player whose `NetIsAI` is set** -
  `ToggleAIPilot(true)` + `ToggleInputPause(true)`. Calling a second `ToggleAIPilot(true)` on top
  (e.g. the menu's `ActivateAutopilot`, which exists for the HUMAN menu vessel, where StartPlayer
  deliberately does not touch autopilot) used to duplicate every `UseAbilityCoroutine` forever.
  `AIPilot.StartAIPilot` now sweeps its own coroutines first, so it is idempotent - **by clearing,
  not by an `if (AutoPilotEnabled) return`**, because `OnDisable` leaves that flag true while Unity
  kills the coroutines, and an early-out would refuse to restart them on the next enable.
- **A SERVER-OWNED `Player` carries the HOST's `OwnerClientId`**, so its spawn event is
  indistinguishable from the host's own and the human spawn path will try to give it a second
  vessel. Call `ServerPlayerVesselInitializer.ClaimExternallySpawnedPlayer` in the SAME frame as
  `NetworkObject.Spawn()` - `Player.OnNetworkSpawn` raises the event from inside that call. And
  the AI Player prefab needs no scene reference: `NetworkManager.NetworkConfig.PlayerPrefab` IS
  the prefab every game scene wires by hand into `aiPlayerPrefab`.

### 4.z Sizing a vessel's FX — a jet has TWO sizes and the documented dial reaches ONE

`VesselTail.widthScale` / `VesselJet.widthScale` are the fleet's documented "this hull is a
different size" dial, and `VesselFXWidth.Apply` walks **`TrailRenderer`s and nothing else**. A jet
is not a trail renderer: `VesselJet.prefab` nests `vfx_Projectile_02`, which is **three
`scalingMode: Hierarchy` particle systems beside one `Trail`**. So the plumes — most of what a jet
actually draws — take their size from the **transform chain**, which is precisely the thing a
`TrailRenderer` ignores and therefore precisely the thing `widthScale` was written not to be.

- **A jet that authors no `m_LocalScale` renders at `(1,1,1)` x whatever its MOUNT inherited**,
  which is nobody's decision. The Urchin's hang on engine nodes carrying a **1.75** scale and
  shipped at **8.75x the reference girth and 40x its length** — the largest plumes in the fleet on
  the smallest hull with the closest camera — while its ribbon sat correctly at 0.334 the whole
  time. That split is why it survived review: half the jet was right, and the half that was wrong
  had no dial pointing at it.
- **The plume's dial is `m_LocalScale` on the jet instance**, target
  **`(0.6, 0.6, 0.13) x |followOffset.z| / 20`** — the value BOTH hand-tuned hulls (Dolphin,
  Squirrel) author, scaled by the camera ratio the ribbon already uses. Divide back through the
  mount's own scale if it has one.
- **Scale the TRANSFORM, not the particle module**, and only because these systems are
  `Hierarchy`-scaled: it moves particle size, emission shape, particle speed AND the nested
  `Trail` child's standoff together. `startSizeMultiplier` would move one of the four.
- Audit rather than remember: *FrogletTools > Vessels > Audits > Audit Vessel Tails and Jets* reports each
  hull's effective plume against its camera-derived target and flags `UNSIZED`. Sparrow, Rhino,
  Grizzly and Scarab are still unsized — known, deliberate, recorded in the doc's follow-ups.

**The general shape, which is not about jets:** *when one object's size (or colour, or lifetime)
is set by two unrelated mechanisms, a dial that reaches one of them reads as a dial that reaches
the object.* Before tuning any per-vessel FX number, enumerate what the component the number lives
on actually walks, and compare it against everything the prefab draws. Full record:
`Docs/VESSEL_TAIL_AND_JETS.md` §3.

### 4.aa Building a HUD instrument so its FAILURE is diagnostic

A vessel instrument is verified by a human at the editor, so the only thing you ever get back is a
sentence. Design the change so that sentence can only mean one thing. The Serpent's scope eyepiece
cost **eight** rounds and five of them bought nothing, because the report was the same four words
every time: *"I don't see the pip."*

- **Never replace a surface and re-point it in one change.** Round 4 swapped the window's component
  (`RawImage` -> a generated circular `MaskableGraphic`), its aspect, its pivot and its hierarchy
  AND re-pointed its camera. It stopped rendering, and *"I don't see it"* is the identical report
  whether the surface broke or the camera did. Rounds 5 and 6 each found a REAL defect (URP camera
  defaults; a `Canvas.enabled` toggle that freezes UGUI rebuilds) and neither changed anything on
  screen, because neither was about the half that broke. The pilot resolved it in one sentence the
  source could not: *"you were showing the pip fine when you had the vessel view in it."* Round 7
  restored the working surface verbatim and kept only the new camera. **If you must do both, do them
  in two commits so the next report can name one.**
- **When a component renders and only its SHAPE is wrong, subclass it and override the geometry.**
  `ScopePetalImage : RawImage` overrides `OnPopulateMesh` and nothing else, inheriting the texture
  property, the white-texture fallback, material handling and the whole canvas rebuild path — so
  the only thing that can be wrong is the vertex list, and a bad emit reads as a **wrong shape**,
  which a pilot can report, instead of an **absence**, which they cannot. Writing a fresh
  `MaskableGraphic` puts every one of those back on the table; the one that was written that way
  never rendered and the reason was never diagnosed.
- **Hide a generated graphic by its GameObject, never by `Canvas.enabled`.** A `Graphic` caches its
  canvas in `m_Canvas`, and `IsActive()` is `base.IsActive() && m_Canvas != null` — so every
  `SetVerticesDirty` is a silent no-op while that cache is null, and `OnCanvasHierarchyChanged`
  nulls the cache and THEN tests `IsActive()`, which is false *because it just nulled it*, so it
  never re-caches in either direction. The instrument freezes at its first-frame values and keeps
  drawing them, which looks like a working instrument until you watch it move. Assert it through
  `IsActive()`, never through the `canvas` PROPERTY, whose getter re-caches on read and heals the
  thing you were testing.
- **Three mechanics for a generated, non-rectangular instrument**, each of which fails as a
  plausible wrong picture rather than as an error:
  - **Positions ARE the UVs** when the outline is normalised over its own bounding box — that is
    what lets a shaped window sample a render target with nothing squashed and nothing cropped
    (the shape IS the crop), and it is why such a window wants a SQUARE target.
  - **A shaped window cannot bound its own furniture by its bounding box.** Every radius drawn
    inside it clamps to the shape's measured **inradius**; half the rect puts a reticle or a ring
    outside the glass wherever the outline tapers.
  - **A corner sharper than a right angle needs a MITER, not a bisector.** An antialiasing feather
    offset along the bisector is `sin(theta/2)` too thin at the point — at a 72-degree apex that is
    41% — and the apex is exactly where the eye lands first.
- **Not every petal is square — the window's rect AND its render target take the petal's
  aspect.** The Charge petal's bounding box is square to 0.5%, so the Serpent's eyepiece got away
  with a square everything. The Time petal (traced off `time_petal.png`, 2026-10-13) is an exact
  rhombus with 72° tips and width / height = tan 36° = 0.727: positions-are-UVs then needs a 0.727
  rect AND a 0.727 render target (`ScopePipView.RenderAspect`), and its inradius and miters must be
  computed in TRUE proportions (x scaled by the aspect), or the feather and the round marks skew.
  Measure a sprite with coverage-weighted row edges and a line fit per edge; the residual (≤0.05 px
  here) is what tells you the shape really is a polygon.
- **Derive a shape's constants from its outline, never transcribe them.** `ScopePetalGeometry`
  computes inradius, circumradius and area in a static constructor by walking its own edges, so
  re-tracing the sprite moves the picture, the frame, the reticle cap and the recharge ring
  together. Cite the RATIOS in prose (`0.59x the half-side`) and leave the raw values in the code
  where they recompute.
- **An instrument whose only rendering is its VALUE has no rendering at its extremes** — and the
  extremes are the two readings the player needs. A bare recharge fill draws nothing on the frame
  the shot fires and nothing once it is ready, which is indistinguishable from an instrument nobody
  drives. Give it a bed (a dim full ring the fill runs over) and draw READY as a complete bright
  ring rather than as the absence of one.

- **When nothing you wrote renders, reach for a component that PROVABLY renders.** After four
  rounds of *"still no reticle"* every generated mark in the Serpent's eyepiece had been read,
  re-read and argued about from source, and none of it could be told apart from the others. What
  settled it was a **PROBE**: the same mark drawn a second time out of plain `UnityEngine.UI.Image`
  quads. A sprite-less `Image` falls through to `Graphic.OnPopulateMesh` and emits one quad filling
  its rect, so it shares no geometry code with a hand-written `MaskableGraphic` and only the canvas,
  the parent and the draw order with it — which makes **one** playtest separate *the generated
  geometry never reaches the screen* from *nothing parented under this thing does*. Build the probe
  to state the same numbers as the real mark and draw it last, so the report is about the
  COMPONENTS rather than about the values.
- **Ship ONE candidate fix per report, or budget a second observation.** The probe landed in the
  same commit as a second plausible fix (the generated rects went from zero-sized to full-size), the
  report came back *"this is good, I saw it and it changes size nicely"*, and it names neither — so
  the scaffolding has to stay until one more observation with the probe switched off says whether
  the real mark draws. That is the sibling of the surface/camera rule above and it costs the same
  thing: **when two changes could each be the one that worked, the report cannot tell them apart.**
  If you do ship both, make the cheaper-to-undo one switchable in a line and write the experiment
  down while you still remember what it would prove.

**The general shape:** *an instrument's failure mode is the vocabulary of the bug report you will
get.* Before you change one, ask what a pilot could say if it went wrong, and whether that sentence
would point at one thing. If it would not, split the change.

### 4.ab Retuning a vessel's SPEED or TURN constants moves a MODE, not just the hull

A game mode cut against a vessel's own geometry holds a **compile-time copy** of that vessel's
numbers, and nothing tells you it is there. The Rhino is the worked example (2026-09-25: top speed
to 70% via `RhinoRampBoostAction.maxBoostMultiplier` 24 -> 16.8, `RotationThrottleScaler` 0.5 ->
0.2). That one prefab + asset edit had to be carried into:

- `HeadlongCircuitSettings` (`RhinoMaxBoostMultiplier`, `RhinoRotationThrottleScaler`) — held in
  step by `RhinoRampGradingTests`, which fails if you change one side only;
- `HeadlongCircuitTests`' flat-out constants — and, because the flat-out circle nearly DOUBLED in a
  fixed shell, the ladder itself (level 1's `CornerRadiusFactor` 0.62 -> 0.75 to stay hairpin-free);
- `Tools/Build/regatta_course_measurements.json`'s `sourceHash`, which hashes `HeadlongCircuit.cs`
  (shared by Regatta's course) — `author_regatta_assets.py --check` goes red on any edit there even
  when every measurement is byte-identical.

Grep the vessel's constant NAMES and its numbers across `_Scripts/Controller/Arcade/` and
`Tools/Build/` before calling a retune done; a mode whose course was proven against the old curve
is now a different mode, and the doc's measured ladder is the first thing to go stale.

### 4.ab2 "Make it N× stronger" — find the CLAMP before you touch the multiplier

Every displacement a vessel takes through `VesselTransformer.ModifyVelocity` is summed and then
**clamped to one shared ceiling** (`velocityModifierMax`, 100 u/s). A shove that already reaches
that ceiling is not made stronger by a bigger multiplier — it is made LONGER at the same speed,
which a pilot cannot feel. The Grizzly's bomb launch (2026-10-08, "launch 3× more") was sitting on
the 100 for its whole second at full squeeze, so `selfLaunchMultiplier` 1.5 -> 4.5 alone would have
shipped a change that changed nothing. Two rules:

- **Compute the shove's peak against the clamp first** (`impulse × 1.5` — the cosine ease's
  birth weight — vs. the ceiling). If it saturates, the knob that matters is the ceiling.
- **Never raise the shared ceiling for one ability** — it also lifts every knock-back, Rush and
  kick that vessel takes. Use the per-modifier form, `ModifyVelocity(amount, duration,
  ignoresTranslationRestriction, ceiling)` (`ShipVelocityModifier.ceiling`): a live modifier may
  RAISE the cap for its own lifetime, never lower it, and 0 means "the vessel's own".

And then §4.ab applies: a stronger shove is a faster vessel, so any mode cut against that
vessel's curve has to be re-cut (Grizzly Time went 14 gates on 560 u -> 8 on 800 u).

### 4.ab3 "Slower rounds, the same range" multiplies the rounds in the air — size the pool from rate × flight time

Range is `speed × 2T/π` (rule 34: the WHOLE velocity eases to rest, inherited part included), so a gun slowed to a tenth
of its speed keeps its range only with ten times the flight time — and every gun's rounds-alive is `rate × T`. The
Brittle Star's arms (2026-10-15: 1350 → 135 u/s, `projectileTime` 0.3 → 3 s) went from ~135 to **1,350–2,160 rounds alive
per hull**. Unity's `ObjectPool` does not block when empty: a miss instantiates synchronously and a return beyond
`maxSize` destroys the round, so an undersized pool turns into hundreds of instantiate/destroy calls a second rather
than an error. When a speed or flight time moves: recompute `rate × muzzles × T × (the Space range multiplier at 10)`,
size the turret's pool (`defaultCapacity` / `bufferSizeTarget` / `maxSize`, and its refill rates) from it, say the cost in
the vessel doc with the cheap knob (the fire rate) beside it, and check two side effects: a hull flying faster than its
own rounds outruns them within T (own-domain hulls are immune, `Projectile.DisallowImpactOnVessel`), and an in-flight
growth factor (`Gun.FireGun`'s `flightGrowthFactor`, the Sparrow's look) grows the HIT radius too.

### 4.ab4 Analog-trigger-driven STATE diverges across peers; a heat limit bounds the pool

The fleet's analog triggers (`InputStatus.RightTriggerAnalog`) do not replicate — the Thresher, the Manta's analog turn
boost and the Brittle Star all read the owner's depth and fall back to "a press is a full pull" on remote copies and the
autopilot (`ThresherExecutor.PollTriggers`). That is tolerable for something cosmetic or per-peer (a fire RATE, a cord's
stiffness), but anything the depth ACCUMULATES into is state: the Brittle Star's gun heat runs hotter on a remote copy
during a partial pull, so its overheat — and the danger trail it switches on — can differ by peer (vessel rule 48).
Before keying gameplay state off an analog depth, either replicate the depth (two bytes a frame) or write down the gap in
the vessel doc and its verification list, as `BRITTLE_STAR.md` §3.4 and follow-up F13 do. And when a gun overheats, the
burst length — not the sustained rate — sizes its pool (4.ab3): rounds alive ≈ rate × guns × seconds-to-overheat for a
burst that outlives its flight time, not rate × guns × T forever (the Brittle Star's five guns, measured at the first
heat numbers: ~1,100, not 4,050). The cap only holds while the burst is SHORTER than the flight: once a later round
lengthened the bursts (6 s at Space 0, 20 s at Space 10, `cece/gallant-bell-eq7kul`) the 20 s burst outlives the 9 s
flight and the count is back to rate × guns × T, ~4,000 — so re-derive the pool whenever heat or range is retuned.

### 4.ab5 A hull's effect mesh is a pure FORM: tested, twinned in its studio, and never flat

The Brittle Star's ring explosion (`BrittleStarBlastForm`, `cece/gallant-bell-eq7kul`, 2026-10-18) set the pattern for
a vessel effect drawn as one dynamic mesh:
- **The shape is a pure static function** (settings in, flat-shaded triangle lists out, no Unity object), so
  `BrittleStarTests` run it under the Roslyn harness and the executor only uploads it (lists reused: no allocation but the
  mesh upload). The studio page carries a line-for-line JS twin, and parity is checked by dumping the C# corners and the
  JS corners for the same settings and comparing point sets (farthest point 0.001 u).
- **Nothing in the world looks flat** (LOCKED, `Docs/claude/SHADERS_AND_PERFORMANCE.md`): every part is a faceted beam
  or crystal the domain material lights, and **every thickness scales with the effect's own size** — a 6 u beam across a
  780 u blast read as wire. Pin it with a test a flat sheet fails (most facets face sideways; it stands out of the plane)
  and a negative control that flattens it.
- **Honest in the direction that decides play**: never drawn past the edge where prisms stop breaking (tested, with a
  negative control). Where the gameplay volume is thinner than any readable look (a 1.76 u disk), let the look stand out
  of the plane and say so in the vessel doc.
- **Draw it in the thrown object's own frame** (`Detonate(at, ring.rotation)`), so its symmetry starts from the object's
  points and keeps its spin.
- **Two traps.** The fleet spawner lays a SINGLE (gapless) trail at `BaseScale.x / 2` (`VesselPrismController.CreateBlock`:
  `BaseScale.x * XScaler / 2f - |halfGap|`), so a hull that lays extra trails from `TrailBaseScale` lays them twice as
  wide as its base trail unless it halves x too. And the harness's `UnityEngine` stub has `.normalized` but no
  `Normalize()`: write `v = v.normalized` in pure code the harness compiles.

### 4.ac A per-VIEWER rule on something an ability places must fail OPEN — and must know its owner

Some placed objects look different to different pilots: the Butterfly's fold wormhole first
showed a view through only to its own domain, and to a rival a sealed, domain-coloured outline
(`WormholeView`, `BUTTERFLY_FOLD.md` § "The gates became wormholes" — since replaced by a TOLL:
anyone rides and sees through, and a rival pays petals, `WormholeMouth.OwesToll`, which keeps
both rules below). The first cut decided
"rival" whenever the VIEWER's domain could not be resolved (no follow target, a camera rig that
is not a `CustomCameraController`) and compared against a domain CAPTURED at placement — so the
pilot's own pair rendered sealed, and the first playtest reported "the Butterfly made no
wormholes; the switches lost their portal view". Two rules fell out:

- **Restrict on positive evidence only.** Hide/seal/deny for a resolved viewer who is provably
  not entitled; an unresolvable viewer gets the full presentation. Gameplay access (who is
  CARRIED) is a separate, per-vessel check and is the one that must be strict.
- **Give the object its OWNER, not a snapshot of the owner's state.** `WormholeMouth.Settings.Owner`
  is the placer's `IVesselStatus`: the owner is always carried and always sees through, and the
  lock reads the owner's LIVE domain, so a pilot who changes domain keeps a working object.

And one playtest rule: **when a replacement's degraded state looks like the thing it replaced**
(a sealed sphere reads head-on as a ring), a report of "nothing changed" is ambiguous between
"new code misbehaving" and "old code still running". Give the replacement a distinguishable
GameObject name (`FoldWormhole::<pilot>::A`, the old gates were `FoldGate::…`) and tell the
tester to check the Hierarchy — one look separates the two.


**A consequence of a TELEPORT that changes shared state must run where EVERY peer sees the jump,
not where the owner decides it.** A wormhole's `Transit` (and any owner-side detector like it) runs
only on the machine that owns the vessel; the pose then replicates through `SetPose`, and
`VesselTransformer.SetPose` -> `TeleportContinuity.OnTeleported` is the one place every machine
sees that jump, already resolving WHICH mouth it went through (`WormholeMouth.TryResolveTransit`).
Elemental levels are simulated per peer, so the rival toll (`WormholeMouth.LevyToll`, 2026-10-08)
is levied there: putting it in `Transit` would have stripped petals on the owner only and desynced
every other peer's copy of that pilot. Each machine applies a pose exactly once (owner writes first,
server re-broadcasts to everyone else), so a hook there fires once per machine.

**The same rule for BLASTS: an AOE spawned by a server-owned object must be spawned on every peer.**
Prism destruction and shield pops are per-peer and never replicate. A vessel's own blast re-executes
everywhere with the press; a payload the vessel MADE (a forged ball, a mine, a seeded body) usually
lives on the server, and an AOE spawned from its `…Server` method breaks mass on the host only. The
Scarab ball shipped that way until 2026-10-13. Resolve size and domain on the server, spawn from a
`ClientRpc` (`AstroLeagueBall.Detonate_ClientRpc`), and make sure the blast's effect on NETWORKED
objects no-ops off the server (`Docs/claude/MULTIPLAYER_AND_SOCIAL.md`).

- **Anything that PREDICTS where a hull will go must fly the hull's response, not its stick** (the Stoat's
  pathfinder, an AI's lead, an aim-assist line). `VesselTransformer` turns a COMMAND (`CommandedRotation`)
  that the visible hull slerps after at `RotationFollowRate` (1.5 /s, a 0.67 s lag), and eases `speed` to
  `CurrentThrottleTarget` at the same rate. A body that turns at the stick's rate at once is 15–73 u off the
  real path within 3 s of starting a held turn (measured 2026-10-13, `StoatDipoleMath.HullResponse`, since deleted, fixed it
  to within 2 u). Seed the predictor from `CommandedRotation`, the follow rate and the throttle target, and
  pin it with a test against a frame-stepped model of the transformer (the deleted `StoatDipoleTests` had one until 2026-11-21; no test replaces it yet).

### 4.ac2 An ability that takes prisms: `IsEnvironmentOwned` is NOT "a mode's track" (the Jacks' net, 2026-10-25)

`Prism.IsEnvironmentOwned` means only **no player name**. That is Skim Race's track, but it is also every plant prism
and every prism a cell's environment lays: the Toybox boots into **Garland**, whose bough is ~4,300 owner-less
`SpawnablePrism`s (`SpawnableGarland` → `PrismTrailBuilder.ConfigureLaid`, no player name) beside 13 plants. The Jacks'
net skipped `IsEnvironmentOwned` "to spare the track" and so touched NOTHING for three playtest rounds, each reported as
"no interaction with prisms", while static reading of the spatial index, the move and the render path found no bug.
Rules: (1) to spare an indestructible track, test what makes it indestructible (`prismProperties.IsSuperShielded`), not
the owner name; (2) when a prism filter "does nothing" in play, first list what the TEST CELL actually spawns (follow
the scene's `CellConfigs` → the BootDefault config → its EnvironmentPrefab and spawn profile) and run each population
through the filter by hand. The hull breaks owner-less prisms in every mode; an ability that refuses them needs a
reason that names the case.

### 4.ac3 A vessel draws no controls of its own (LOCKED, Garrett 2026-10-25)

The HUD is the five standard cards (four elemental + the omni crystal's); any other active control is a CORE card left
of them with a glyph chip (`Docs/claude/VESSEL_HUD_AND_ELEMENTS.md`). The Jacks' herding view drew a zoom and a call
button top right for rounds 2-9 and they were removed. Put the control on a card instead. A mode that pauses the
flight's buttons (a crew seat, the Jacks' herding) still hears card taps by subscribing to the input status's
`OnButtonPressed` while paused (`JacksExecutor.ListenToCards`). A card is only pressable if its map `Input` is BOUND
on the prefab (`AbilityCardPress` asks `ResolvesOnActiveDevice`), so keep the binding even when one mode ignores it.

### 4.ad Porting a vessel from its studio — the settings, the CAMERA, and the AI's hand-over

The studio (`/vessel-studio`) is where a vessel's numbers are decided; the Unity port is a COPY of them, and
the Stoat's first port (2026-10-10) showed the three places a copy goes wrong. Do all three, every port:

1. **Every studio number lands in the vessel's config SO, and the ARTIFACT owns it.** The generator SEEDS the
   tuning assets once (and checks they exist with the right script); from then on their numbers come from the Vessel
   Studio artifact, written by **`/artifact-to-unity`** (`Tools/Build/studio_to_unity.py`, `--check` for drift). Tune
   in the artifact, press Record, clone; never tune those fields in Unity. (Asserting the numbers in the generator made every live tweak fail
   its gate.) Before that seeding existed the rule read:
   The Stoat's is `Tools/Build/author_stoat_assets.py` (its "vessel creation tool": the prefab, the class
   asset, the registrations, the dipole config and the camera asset, each `--check`ed). An asset edited
   by hand drifts from the generator, and the next re-run silently puts the old numbers back. Map each studio
   row to its field and record the map in the vessel's doc (`STOAT_DIPOLE.md` §1: `ftAhead` → `aheadDistance`,
   `ftStrength × 20,000` → `poleGM`, `ftTurnScale` → the prefab's turn rates ×0.4, `aiWarpQ` →
   `autopilotHold01`, …). A studio number that the Unity side deliberately maps to an ELEMENT LEVEL (the
   Stoat's boost: the studio's 3× is Time level 5, 2× at rest, 4× at 10) is a design decision, not a
   drift; say so in the tooltip, and do not "fix" it to the studio's flat value.
2. **The camera is part of the vessel.** A cloned prefab keeps its donor's `VesselCameraCustomizer.settings`,
   so the Stoat flew on the Squirrel's camera (flat, 17 u straight behind, looking at the hull) and read as
   "the camera is off". Give the vessel its OWN `CameraSettingsSO` at the studio's chase framing:
   `followOffset` = the studio's chase offset with z negated (three.js forward is −z), and
   `lookAheadDistance` / `lookAheadLift` = the studio's look point (`hull + fwd·N + up·M`). Both are 0 on
   every other vessel, which keeps the camera aimed at the hull exactly as before. Port the studio's
   **easing** too (`chaseEaseRate`: the studio's chase closes on its target at 7/s, so the hull swings in the
   frame through a turn; a hard-attached camera reads as "off" beside it). **Never override the player's FOV**
   (a graphics setting, `DisplayGraphicsSettings`, default 90, re-applied on every change). Instead set
   `framingFieldOfView` to the studio's FOV (68): the camera moves nearer by tan(68°/2)/tan(fov/2) and turns
   its look so the hull reads the same size AND sits at the same height on screen at whatever FOV the player
   chose (`CustomCameraController.FramedLook`, `CameraLookAheadTests`). A per-vessel FOV was tried first and
   reverted: `CameraSettingsApplier` re-applied the player's value on every settings change (that class was on no scene and was retired 2026-10-25).
4. **The studio's look has no owner tint.** A slung hole's `DomainTintAmount` filled the black hole's shadow
   with the owner's dark domain colour (it read as JADE, not black). The studio draws a pure black shadow, a
   warm photon ring and a white-hot core; the Stoat's config ships the tint at 0, and the lens draws the ring
   (`BlackHoleConfig.photonRingGlow` / `photonRingWidth`, the studio's `bhRingGlow` / `bhRingWidth`).
3. **An autopilot that PRESSES an input must RELEASE it when it hands the hull back.** The lava lamp flies
   the menu vessel on AI and hands it to you when you click. The Stoat's autopilot ran only while the AI
   flew, so a pair it was holding stayed pressed forever: the menu's pair stayed open and its field flung
   the hull from the first frame of freestyle (what looked like "a black hole spawned at the centre, the
   camera off the vessel"). Any executor whose autopilot holds a replicated press needs a hand-back path
   (`StoatDipoleExecutor.HandBackAiHold`): on the frame `AutoPilotEnabled` goes false with the AI's press
   still held, stop it through the same replicated path it was pressed with.
5. **Port a studio's LOOK the way the studio draws it, and prove it against the page's own code.** The black and
   white hole lens was first rebuilt in Unity a different way (one ray-traced lens sphere per hole); two faults
   came from that design and no tuning could reach them: the pair's overlapping spheres painted over each other,
   and the sphere's skybox swap drew a disc round every hole in lava lamp. The fix was the studio's own structure
   (`lensMat`: ONE screen pass summing every hole), ported line for line (`BlackHoleLens.shader`,
   `BlackHoleLens.ScreenWells`). `Tools/Shaders/verify_black_hole_lens.py` extracts the page's GLSL and
   `setLensUniforms` JavaScript and runs them beside the shipped HLSL and C# — copy that shape (extract, translate
   mechanically, compare, plus a negative control) for any studio visual you port.

Prove the port in Amoebius before handing it over (the `/amoebius` loop; `Port/CLAUDE.md`): set the menu hull
to the vessel (`Menu_Main.unity` `menuVesselClass`, reverted after), wait for the AI to use its ability,
click into freestyle, then read the camera (`get "CM PlayerCam" CustomCameraController _followOffset`), the
live holes or placed objects (`do eval …Registry.Count`) and a screenshot. Amoebius compiles the game
live, so a missing engine API (the boot fix's `MissingReferenceException`) shows up there first; that gap
belongs in `Port/src/CosmicShore.Engine`, its own commit.

## 5. Audit, then hand back verification (you cannot run Unity; the human is the gate)

- **Run the out-of-editor gates FIRST, and name what each one covers.** In particular
  `python3 Tools/Build/check_abstract_member_implementations.py` — written after a new vessel
  shipped a `CS0534` past every other gate (rule 39). The rest:
  `check_conditional_compilation`, `check_enum_member_references`, `check_switch_label_collisions`,
  `check_self_referential_locals`, `check_console_logging`, `check_using_directives`,
  `check_elemental_floats`. **All green is a claim about SYNTAX plus those specific defect
  classes — it is not a compile.** Everything needing a symbol table (a member that does not
  exist, an override whose signature drifted, an argument mismatch) is still editor-only, so say
  so when you hand back rather than reporting "all checks pass".
- **Two gates go past syntax; a change to the ability PRESS path runs both.**
  `bash Tools/Build/unity_refcompile/run.sh` binds all of `Assembly-CSharp` against real Unity
  references and the locked package sources (Netcode included), so for runtime code the
  symbol-table classes above are no longer editor-only (asset-surgery §4 has the setup and its
  limits). `python3 Tools/Build/peer_press_harness/run.py --self-test` runs the shipped
  `R_VesselActionHandler` as an owner copy and a peer copy over every shipped vessel's maps — the
  only check short of two real devices that a press runs the same actions on every machine
  (CONTRACT.md §2; `R_VesselActions/SQUIRREL_DRIFT.md` §11 is what it caught).
- State which auditors to run and the expected result: **Audit Vessel Ability Rows**,
  **Audit Vessel Skimmers**, **Audit Vessel Elemental Morphs** (which measures shape MAGNITUDE,
  not labels), **Audit Vessel Construction** (guid ownership · nested-instance reachability ·
  duplicate coincident hull renderers), plus **Wire Elemental Petal Bars** (or **Bake Elemental
  Petal Bars Into All Vessel HUDs**), **Plan Vessel Rig Swap** and its writer **Swap Vessel Rig**
  where relevant. Vessel-impactor container wiring still has no in-editor auditor, but do NOT
  hand that half back as play-mode-only: run the rule-22 sweep yourself first (GUID → name over
  `*.asset.meta`, then cross-reference the six `VesselContainers/*.asset` arrays) and print the
  per-vessel table — which vessels carry the effect, which are missing it, and whether the wired
  ones share tuning. That is a static, seconds-long check that catches the entire "authored but
  never wired" class before a human ever opens Unity; play-mode checks (prism hit, crystal
  collect ×1, no NREs) then confirm the wiring you already proved exists.
- **Check that the feedback you are asking a human to judge is OBSERVABLE before you ask.** A
  skim's three signals are each individually invisible on a desktop editor: the haptic is a
  NO-OP (NiceVibrations does nothing there), the beam VFX only draws if the skimmed prism
  authored a `ParticleEffect` (several prefabs, incl. the menu trail prism, leave it empty —
  and `Instantiate(null)` throws inside a `.Forget()`ed UniTaskVoid, so it fails invisibly),
  and a gauge that moves a tenth of its range per event reads as nothing. "I feel no X" then
  carries **zero** information about whether X is wired, and three round-trips can be spent
  debugging a chain that was working. Enumerate the signals, ask which of them can actually
  reach the human on their platform, and add a discrete unmistakable beat if the answer is
  none.
- Give numbered in-editor verification steps: scene, action, concrete observable, the SO knobs
  to tune, and an MPPM two-client step wherever replicated state (unlock bits, swaps) changed.
- Anything you could not editor-verify gets a 🔴 entry in `Docs/UNITY_VERIFICATION_CHECKLIST.md`
  (what landed / verify steps / first-pass tuning table) — never only a PR body or chat.
- Never claim something works that you have not seen work.

## 6. Update the paper trail (the drift you don't fix becomes the next branch's bug)

When vessel work ships, update in the same branch: `FLEET_MAPS.md` (§1 live table + §2 proposal
→ APPROVED + SHIPPED, Squirrel-style), `ARCHITECTURE.md` §7.2 fleet status, `BACKLOG.md` item →
SHIPPED with deltas, **CLAUDE.md's fleet-status table** (the Dolphin branch updated FLEET_MAPS
but not CLAUDE.md — don't repeat that), the map asset's `UpgradeLabel`/`UpgradeDescription`, and
a co-located design doc `Assets/_Scripts/Controller/Vessel/R_VesselActions/{FEATURE}.md`
(overview + Files table + tuning-knobs table + "## In-editor verification" + "## Follow-ups";
`RHINO_SHIELD_SWIPE.md` is the exemplar). Delete stale serialized blocks left by script-field
renames, and use `[FormerlySerializedAs]` when renaming container fields. Once it lands on bleeding-edge, refresh the
**Fleet Codex** artifact with `/fleet-codex` §1 (the daily refresh catches it otherwise); never edit the codex by hand.

## 7. Growing the contract (how a vessel requirement becomes enforced)

When a new fleet-wide vessel requirement emerges, don't leave it as tribal knowledge — walk it
up the enforcement ladder the shipped systems use:

1. **Single source**: one code constant or Resources-loaded config SO
   (`VesselHUDView.AbilityDisplayOrder`, `ElementalBarsConfigSO`) — never per-prefab fields.
2. **Author-time**: `OnValidate` normalization + an editor-conditional validator called from the
   runtime init path (`ValidateAbilityIconRow` pattern).
3. **Runtime**: warn-and-degrade with the fix named in the warning
   (`CreateDefaultElementBars` pattern) — visible degradation, never silent, never a crash.
4. **Fleet audit**: an asset-only `FrogletTools > Vessels` auditor (`[MenuItem]` + `[FrogletTool(FrogletToolCategory.Vessels, ...)]` so it shows in the master window) that reuses the exact runtime
   discovery code (`VesselElementalMorphAuditor` pattern).
5. **Record it**: CLAUDE.md + this skill's CONTRACT.md + the ship checklist.

**Worked example (2026-08):** the skimmer half of that gap is now closed —
`VesselSkimmerAudit` (`FrogletTools > Vessels > Audits > Audit Vessel Skimmers`) walks every vessel
prefab's `NearFieldSkimmer`/`FarFieldSkimmer` to its GameObject and checks active state up the
whole ancestor chain, the impactor/`ImpactCollider`/trigger-collider/`Rigidbody` the trigger path
needs, and whether the container holds prism effects; when a container asks for the forcefield
crackle it also checks the `ForcefieldCrackleController` + its `overlayRenderer`, because that
effect needs **three** pieces across three files and returns silently without any of them.

Remaining gap, next candidate: **vessel-impactor container wiring** (null containers, orphaned
effect assets, an effect authored but never added to the vessel's container) still has only
runtime symptoms.

## 8. Commit

Conventional commits per `GIT_RULES.md` (`type(scope): summary`, imperative, ≤72 chars, .meta
files included); one logical change per branch; develop on the feature branch; open a PR only
when asked.


## The design brief comes first (2026-11-07)

Before a new vessel mechanic, ability, camera or control change, write the one-page design brief (`Docs/claude/DESIGN_BRIEF.md`): the fundamental it serves,
the principles it obeys by id (`python3 Tools/Build/principles.py --area vessel`; `Docs/claude/PRINCIPLES.md` holds
the owners' rules in their words, drafted on 2026-11-07 and waiting on each owner to confirm or strike), the one it
comes closest to breaking, the cheapest prototype, who judges it and where, and the retire condition. A design that
breaks a drafted principle is a proposal to that principle's owner first, not a build. The hull's look is `/vessel-model`'s and its icons `/ability-icon`'s; this brief is for what the vessel DOES.
