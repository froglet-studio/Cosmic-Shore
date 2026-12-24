# PRISM ANIMATION — the clock-material law (LOCKED)

> **The law:** No prism may ever need multiframe CPU updates in order to animate.
> Prism animation is: **pull** the right prism from the right pool (its material already
> accepts initial conditions), **stamp** the initial conditions once, let the **GPU run the
> course off the clock** with zero further CPU writes, and **swap** to a prism in the
> end state at the pre-computed end frame. **Colliders — and gameplay state generally —
> go to the FINAL state at the START of the animation.** Only photons animate.

This is a required practice, platform-wide, and it cannot be broken by future work.
**STRICT MODE (locked by the prompter, 2026-08-01): there is NO legacy fallback.**
The clock-material path is the only prism animation path — no toggle, no
per-material fallback tier, no CPU animation managers. A prism whose graph is not
wired (§4.4) does not fall back: gameplay state still goes final at the stamp
(law-correct), the visual snaps to its end state, and the stamp site logs a loud
error naming exactly what to wire (`PrismClockDiagnostics`, per the project's
fail-loud policy). If a graph is ever unwired (a revert, a new prism graph),
spawns/transitions/effects visibly snap — that is the intended forcing function,
not a bug to paper over with a fallback. (All four §4.4 phases are wired
in-branch as of 2026-08-02 — see `Docs/PRISM_CLOCK_WIRING_CHECKLIST.md`.)

It is the animation-side counterpart of two locked laws that already exist:

- **Continuity of existence** (CLAUDE.md ▸ Ecosystem Design Principles): everything must
  visibly grow / bloom / wither / suction / fade. This law does not weaken that — every
  transition stays. It states **who runs the transition**: the GPU, from initial
  conditions, not the CPU, frame by frame.
- **The instanced-render handoff** (CLAUDE.md ▸ Anti-Patterns, `Docs/PRISM_ECS_MIGRATION.md`):
  prisms draw through companion entities; per-prism visual state rides per-instance
  material overrides. This law extends that: the overrides carry *initial conditions*,
  never per-frame samples.

Status of the migration is tracked in §5. Until a path is migrated it is a **known
violation** — do not add new code in its style, and do not add ANY new prism update
path that is not clock-material from day one.

---

## 1. The law, precisely

A prism visual change has exactly three CPU touchpoints, ever:

| # | Touchpoint | When | What it may do |
|---|---|---|---|
| 1 | **Start stamp** | The frame the change begins | One write of initial conditions: per-instance material properties (start time, rate/duration, endpoints), material/mesh selection from the pool, and ALL gameplay state at its **final** value (collider size/enabled, spatial index registration + shell + occupancy, volume, state flags). |
| 2 | **(nothing)** | While the animation plays | The GPU evaluates the visual as a **pure function of the shader clock and the stamped initial conditions**. The CPU writes nothing — no transform, no MaterialPropertyBlock, no entity component, no mesh rebuild. |
| 3 | **End swap** | The pre-computed end frame (scheduled, not polled per-prism) | One write that makes the prism *be* the end state: swap to the settled shared material/mesh (so it batches with every equivalent prism), clear animation overrides, fire completion callbacks. A swap may be in-place (same instance re-stamped) or a literal pool exchange — either way it is one write at one known time. |

Everything in the visual between touchpoints 1 and 3 is `f(clock, initial conditions)`.
The end time is **analytic** — computable at stamp time — so the swap is scheduled
through a timer queue (`PrismTimerManager`-class), never discovered by per-frame
progress polling.

### What conforms and what does not

| Pattern | Verdict |
|---|---|
| One-shot `sharedMaterial` swap + `SyncRenderMaterial()` | ✅ conforming (this IS the end-swap primitive) |
| One-shot per-instance override stamp (`[MaterialProperty]` IComponentData / one MPB write) | ✅ conforming (this IS the start-stamp primitive) |
| Timer queue executing one callback at a known future time (`PrismTimerManager`: two min-heaps on the end time) | ✅ conforming (this IS the swap scheduler; its per-frame due-check, which takes only due entries off the heap, is bookkeeping, not animation) |
| A single O(1) global uniform write per frame (a clock publisher) | ✅ conforming (it is not per-prism) |
| Per-frame/per-tick writes of transform scale, colors, shader params, or positions to animate a visual | ❌ violation |
| Per-frame mesh rebuild for a morph | ❌ violation |
| Per-frame collider size compensation | ❌ violation — and unnecessary: the collider is at final size from touchpoint 1 |
| Coroutine / UniTask / DOTween loop stepping any prism visual | ❌ violation |
| Polling animation progress per frame to detect completion | ❌ violation — the end time is analytic; schedule it |

### Animation vs. live gameplay data

The law governs **animation**: visual changes that are a pure function of time given
their initial conditions. It does not govern **live gameplay data** — a fauna body
prism moves because the creature swims; a gyroid mover steers a block into a bond
site. Those are gameplay transform updates at gameplay cadence, and they keep the
existing contracts (`NotifyPositionChanged` → spatial index + `SyncRenderTransform`).

The dividing question: *could the GPU have computed this frame's value from what was
known at the start?* If yes, it is animation and belongs on the clock. If no (the
value depends on live simulation — a moving target, player input, physics), it is
gameplay data. Two consequences:

- An implosion converging on a **moving** eater is gameplay-coupled today
  (`PrismImplosion.RefreshConvergence`). The migrated form snapshots the target at
  stamp time unless play-testing shows the tracking read matters; if it stays, it is a
  **documented exception** carrying exactly one float3 write per frame per implosion,
  and nothing else.
- A creature **parent-scale** lerp (`WormFauna.GlideScales` — and `Fauna.GrowToScale`,
  DELETED 2026-08-26 with lifeform levels, `Docs/ECOSYSTEM.md` §40) is
  the same class as locomotion, not a prism grow. Instanced prism entities ignore
  parent scale unless `NotifyPositionChanged` re-syncs `LocalToWorld`, and locomotion
  already pays that every `Update`. Ruled 2026-08-25 (C6 remainder, **(b)**): parent
  scale is mover-contract. A per-prism grow stamp cannot express a parent transform —
  the entity matrix is the composed world matrix. Snapping the root final and
  compensating with grow-clock stamps ((a)) was rejected: this is a creature-rig
  scale, not a prism blooming to a new leaf. Cost of (b) is zero extra vs locomotion
  once the redundant `GrowToScale` → `NotifyBodyPrismsMoved` call is deleted. The rule
  outlives its first example: no creature grows with age any more, so the worm-colony
  taper glide is the only parent-scale animation the contract now covers.
- "It's easier to lerp it on the CPU" is never an exception. If the curve is
  expressible from initial conditions — linear, exponential approach, eased by a fixed
  curve — it goes in the shader.

### Gameplay state goes final at start

The visual blooms from zero; the *game* does not. At touchpoint 1:

- **Collider**: enabled at its full authored size immediately (the physics footprint
  never tracks the visual — `HoldColliderAtFullSize`'s per-frame compensation loop is
  obsolete under this law and is deleted by the migration).
- **Spatial index**: registered with final position/shell/occupancy at stamp time.
- **Volume** ("volume is the spine"): stamped at its final value at touchpoint 1. The
  per-domain cell sums see the prism's full mass the moment it exists, not a ramp.
  This is the decided semantic — mass accounting is gameplay state, and gameplay state
  does not ride the visual.
- **State flags** (`IsShielded`, `IsDangerous`, domain): final immediately; only the
  material transition rides the clock.

Predicates that used to read live animation state become time predicates:
`IsGrowing` ⇒ `now < growEndTime`; `IsSettledForReveal` ⇒ `now >= growEndTime`
(evaluated by the caller's own sweep — no per-prism update needed).

---

## 2. The conforming primitives (they already exist)

The codebase already contains every primitive the law needs — the migration is
re-plumbing, not invention:

| Primitive | Where it exists today |
|---|---|
| Per-instance initial conditions on batched prisms | `PrismRenderProperties.cs` — `[MaterialProperty]` IComponentData mirrored to Hybrid-Per-Instance ShaderGraph properties (`Docs/PRISM_ECS_MIGRATION.md` §7). Adding `{_AnimStartTime, _AnimDuration, …}` is the same pattern as `_BrightColor`. |
| One-structural-op pooled entity creation | `PrismRenderService.Create` (prototype instantiate + non-structural `SetComponentData`) |
| The end-state material swap | `MaterialPropertyAnimator.UpdateMaterial`'s `OnAnimationComplete` — already ends every color transition with a `sharedMaterial` swap + `SyncRenderMaterial()` |
| The end-state mesh swap (pool-equivalent exchange) | The shields' settled handoff: `OctahedronMeshGenerator.GetSharedShieldMesh` + `Prism.SetRenderMeshOverride` + `SetExoticVisualActive(false)` — a per-prism-unique animation settling into a cache-shared batched end state. **This is the reference implementation of "swap to a prism in the end state."** |
| The swap scheduler | `PrismTimerManager` — two min-heaps on the end time, one callback at a known future time, already used for shield deactivation |
| The clock | The **`_PrismClock` global uniform**, published once per frame by `PrismClock`'s publisher from the SAME value the stamps use (`Time.time`) — CPU and GPU read the same number BY CONSTRUCTION (O(1) per frame, the law's allowed clock publisher). Do NOT use the shader Time node: URP feeds `_Time` from a different clock domain than naive CPU stamps (scaled time since startup, not since level load), which made every bloom evaluate as already finished — prisms popped in fully grown, silently. `Time.time` is scaled, so hitstop/pause freeze prism animation for free — desired. |
| GPU-driven animation precedent | Blend shapes are already converted to textures for shader-driven animation with no controller scripts (CLAUDE.md ▸ Shader & Visual Development); the explosion/implosion shaders are already parametric in an "amount" — the CPU merely feeds them per frame today. |

---

## 3. The audit — every way prisms are updated (2026-07-31)

An 11-agent exhaustive sweep (10 lenses + a completeness critic) inventoried
**162 path entries: 94 violations, 68 conforming**. §3.1–3.6 summarize the seven
core paths; §3.7 is the complete per-lens inventory (lenses overlap deliberately —
a path can appear under more than one; **§5 is the deduplicated work list**);
§3.8 records latent bugs the sweep surfaced and the verified-clean absences.

Verdicts: ✅ conforming · ❌ violation (multiframe CPU animation) · ⚠ exception/decision.

### 3.1 Scale / growth

| Path | Trigger | Mechanism today | Verdict |
|---|---|---|---|
| Grow-in bloom | Every spawn (`Prism.Initialize` → `CreateBlockCoroutine` → `BeginGrowthAnimation`) | `PrismScaleManager.ProcessAnimationFrame` — sliced per-tick `transform.localScale` writes (exponential approach, `1−exp(−k·dt)`), plus per-step `SyncRenderTransform()` + `RefreshVolumeCache()` (`PrismScaleManager.cs:158-165`) | ❌ |
| Grow ability / volume add | `Prism.Grow(amount)`, `ChangeSize()`, `TargetScale` setter | Same manager pass | ❌ |
| Load-gate fast-grow | Connecting screen (`IsLoadGateHolding` budget raise) | Same manager pass at higher budget | ❌ (obsolete under the law — behind the veil the stamp can simply set t₀ in the past or swap instantly) |
| `CompleteGrowthImmediately` | Loading gate settle sweep | One-shot snap + bookkeeping | ✅ (becomes trivial: re-stamp) |
| `HoldColliderAtFullSize` | Boost rings / joust rings / Squirrel tube | Per-frame coroutine compensating `BoxCollider.size` against animated transform scale | ✅ DELETED 2026-08-25 (Prompt 7) — transform final at stamp; BoostRingBuilder applies all kinds at lay |

### 3.2 Color / material state

All of these funnel through `MaterialPropertyAnimator.UpdateMaterial(...)` → a
multi-frame CPU lerp in `MaterialStateManager.ProcessAnimationFrame` (default 0.8 s,
per-tick `smoothstep` color lerp → `PrismRenderService.SetColors` or MPB write,
`MaterialStateManager.cs:77-110`), ending in the conforming `sharedMaterial` swap.

| Path | Trigger | Verdict |
|---|---|---|
| Domain paint at spawn | `PrismTeamManager.SetInitialTeam` | ❌ (lerp) → ✅ (end swap) |
| Steal / ChangeTeam repaint | `PrismTeamManager.Steal/ChangeTeam` → `HandleTeamChange` | ❌ (lerp) |
| Danger state | `PrismStateManager.MakeDangerous` | ❌ (lerp) |
| Shield engage/disengage repaint | `PrismStateManager.ApplyShieldState/ApplyNormalState/ActivateSuperShield` | ❌ (lerp) |
| Transparency toggle | `MaterialPropertyAnimator.SetTransparency` | ✅ one-shot `sharedMaterial` swap |
| Timed shield drop | `ActivateShield(duration)` → `PrismTimerManager.ScheduleShieldDeactivation` | ✅ scheduler (the deactivation itself then runs the ❌ lerp) |

### 3.3 Destruction / restoration

| Path | Trigger | Mechanism today | Verdict |
|---|---|---|---|
| Explosion debris | `Prism.Damage` → `Explode` → `PrismExplosion` | `PrismEffectsManager.ProcessExplosions`: per-frame Burst job computing `pos = p₀ + t·v`, `amount = speed·t`, `opacity = 1 − t/dur` → per-frame `transform.position` + `SetExplosionParams`/MPB writes (`PrismEffectsManager.cs:242-331`). Every output is linear in t. | ❌ |
| Implosion / consume | `Prism.Consume` → `Implode` → `PrismImplosion` | `ProcessImplosions`: per-frame progress `±t/dur` + per-frame moving-target `RefreshConvergence()` → `SetImplosionParams`/MPB | ❌ (progress) · ⚠ (moving target — see §1) |
| Destruction state | `SetupDestruction` | One-shot: collider off, render off, spatial `MarkDestroyed`, volume zeroed | ✅ |
| Restore | `Prism.Restore` | One-shot re-show (`SetRenderVisible(true)`) plus, since 2026-10-29, `PrismScaleAnimator.RearmAfterRestore`: the animator `SetupDestruction` turned off is re-armed (a restored prism used to be unable to grow ever again, so the Urchin's restore-then-grow payoff never grew anything) and ONE clock grow stamp blooms it from zero to the size it died at | ✅ by this law; the pop-in gap is closed by the clock bloom (`PrismRestoreTests`) |

### 3.4 Shields (exotic geometry)

| Path | Trigger | Mechanism today | Verdict |
|---|---|---|---|
| Octahedron engage bloom | `PrismStateManager.ApplyShieldState` → `PrismOctahedronShield.Engage` | ONE stamp (`StampShieldMorph`); the vertex stage blooms the 8 faces out of their centroids off the shader clock, on the cache-shared settled mesh | ✅ shipped 2026-08-15 (was: per-frame CPU morph-mesh rebuild on the un-batched GameObject renderer) |
| Shatter overlay (disengage) | `Disengage` | ONE batched pure-entity spawn per frame — since §4.8.1 as ORDINARY explosion debris (`PrismShieldShatter` → `SpawnExplosionDebrisBatch`, grouped per shield mesh); retired by a flat time sweep | ✅ shipped 2026-08-15, re-based onto the explosion pipeline 2026-08-24 (was: a per-prism child GameObject rebuilding a shatter mesh every frame) |
| Stella engage/disengage | `ActivateSuperShield` → `PrismStellatedOctahedronShield` | Same two paths, same shader function — 24 faces instead of 8 | ✅ shipped 2026-08-15 |
| Settled shield state | Engage (t = 0, not morph completion) | Swap to cache-shared mesh (`GetSharedShieldMesh`) + return to instanced path — now applied at the START, since the morph runs on that same shared mesh | ✅ — the reference end-swap, retimed to the stamp |

### 3.5 Spawn / pool / trail paths

| Path | Mechanism today | Verdict |
|---|---|---|
| Pool pull + `Initialize` | `ResetState` + property stamps, then `CreateBlockCoroutine` (spawn-stagger wait + per-frame creation-budget polling loop, `Prism.cs:667-758`) | ⚠ the budget loop is scheduling, not animation — but under the law it collapses to a stamp with a staggered t₀ |
| Spawn stagger (`waitTime`) | `WaitForSeconds` per prism | ⚠ same — becomes part of the stamped start time |
| Creation-completion budget | Static per-frame counter + retry loop | ⚠ same |

*(Trail lay, boost rings, segment/track spawners, spawnable shapes, painting regrow,
conveyor recycle — all inventoried in §3.7 lenses A, F, G, J, K.)*

### 3.6 Movers (gameplay data — not animation)

| Path | Mechanism | Classification |
|---|---|---|
| Gyroid bonding movers | Steer transform + `NotifyPositionChanged` | live gameplay data — out of the law's scope, keeps its contracts |
| Fauna body prisms | Creature locomotion moves prisms | live gameplay data |
| Cell swap drain / conveyor suction | Batched retire/relocate passes | must use clock-material suction/bloom for the *visuals*; the batch bookkeeping itself is one-shot per prism |

### 3.7 Full path inventory (all 10 lenses + critic)

> ⚠ **This table's `file:line` references are a SNAPSHOT of the sweep and have rotted — treat
> every one as a hint, not an address.** Measured 2026-09-25: **24** cite paths that no longer
> resolve and **9** are out of range in files that still exist. Both are expected and mostly
> *correct as history* — the migration's whole point was deleting `PrismScaleManager.cs`,
> `MaterialStateManager.cs` and `ClearPrisms.cs`, so a row whose path is gone is a row that
> LANDED — but the out-of-range ones on live files (`PrismEffectsManager.cs`,
> `PrismOctahedronShield.cs`, `PrismStellatedOctahedronShield.cs`,
> `AOEDangerHemisphereBlocks.cs`, `PrismExplosionPoolManager.cs`) point at nothing in particular
> and read as precise. Re-anchoring them on SYMBOLS rather than numbers is the fix (the rule
> `VESSEL_CONSTRUCTION_FOLLOWUP`-style docs already use: name the method, demote the line to a
> parenthesised hint); the sweep that measures it is ~20 lines over the extracted references.
> **Do not spend a branch's time on it in passing** — it is a whole-table pass, and a
> half-re-anchored table is worse than a uniformly stale one.

<!-- AUDIT_TABLE_START -->
#### A. Grow-in / scale

| Path | Cadence | Verdict | Where | Migration |
|---|---|---|---|---|
| PrismScaleManager sliced grow-in pass (the shared CPU engine) | per-frame CPU | ❌ | `Controller/Managers/PrismScaleManager.cs:54-196` | Replace with a clock material on the companion entity: at spawn write per-instance _GrowStartTime (t0), _GrowRate (k, computed once from GrowthRate exactly as line 146), and rely on the entity's LocalToWorld already holding FINAL scale; vertex shader scales positions by clamp01(1−exp(−k·(t−t0))) — i… |
| PrismScaleAnimator trigger surface + end-of-animation side effects | per-frame CPU | ❌ | `Controller/Environment/Prisms/PrismScaleAnimator.cs:92-124` | Keep as the data holder (TargetScale/GrowthRate/min-max are the initial conditions the pool-pull loads into the material). Move ExecuteOnScaleComplete to spawn: UpdateVolume already reads TargetScale, so the SOAP raise + IsLargest/IsSmallest checks are start-safe verbatim. |
| Universal pool-spawn bloom: Prism.Initialize → CreateBlockCoroutine | per-frame CPU | ❌ | `Controller/Vessel/Prism.cs:534-555` | Pool-pull configures everything at spawn in one pass: transform.localScale = TargetScale (final), collider enabled at authored size (world footprint final at start — one scheduled callback at t0+waitTime only if the 0.6s no-collide spawn window must survive), spatial Register + RefreshVolumeCache im… |
| Vessel trail lay (all 11 vessels) | per-frame CPU | ❌ | `Controller/Vessel/VesselPrismController.cs:215-303` | No caller change beyond the engine migration: TargetScale remains the initial condition the pool-pull loads into the clock material. CreateBlock's computed scale becomes the final transform write at spawn. Nothing else moves. |
| Environment lay: PrismTrailBuilder + spawnable consumers | per-frame CPU | ❌ | `Controller/Environment/Spawning/PrismTrailBuilder.cs:65-89` | Inherits the engine migration wholesale. ConfigureLaid's TargetScale write becomes the final-transform + clock-material configure. The arena-ready gate simplifies: IsSettledForReveal = IsCreationComplete && now >= t0+settleTime, and behind the veil the builder can stamp t0 = now − settleTime to rend… |
| Load-gate force settle (CompleteGrowthImmediately) | one-shot | ✅ | `Controller/Environment/Spawning/PrismTrailBuilder.cs:327-357` | Becomes a single t0 rewrite per prism (stamp the clock into the past) or disappears entirely — with GPU-clocked growth a 25k cohort settles with zero CPU regardless of frame budget, so the load-gate grower/creation boosts and the settle sweep are all deletable. |
| Boost ring / Squirrel tube: BoostRingBuilder + HoldColliderAtFullSize | per-frame CPU | ❌ | `Controller/Environment/Spawning/BoostRingBuilder.cs:83-120` | With transform final at spawn the entire coroutine deletes: collider enabled at authored size = full-size world footprint from frame 0 with zero per-frame work. |
| Boost pool spawn config (PrismFactory.SpawnBoostPrism) | one-shot | ✅ | `Controller/Prisms/PrismFactory.cs:208-230` | Unchanged in spirit: SetGrowthRate becomes 'write k into the clock material at pull'. The dedicated-pool pattern (per-behavior pools carrying their own initial conditions) is exactly what the target architecture generalizes. |
| Assembler-driven growth (WallAssembler / GyroidAssembler) | per-frame CPU | ❌ | `Controller/Assemblers/WallAssembler.cs:270-326` | Grow-on-bond and ConvertBlock retargets become one-shot clock-material retargets (write new _TargetScale/_StartScale + restamp t0; gameplay volume snaps to new target immediately via one RefreshVolumeCache). |
| Flora leaf growth (growPeriod loop → new health prisms) | scheduling CPU / visual stamp | ✅ visual (C7) | `Controller/Environment/FloraAndFauna/Flora.cs:297-305` (`AddHealthBlock`) + `:570` (`GrowCoroutine`); `PhyllotacticFlora.cs:432-440` | Visuals ride the engine: each new leaf stamps `leafSize` as its clock-material target via `EnvironmentPrismPool.Get` → `AddHealthBlock` → `Initialize` → `BeginGrowthAnimation` → `StampClockGrowth` (C7 closes with C6; C13b 2026-08-25 folded the HealthPrism Instantiates). Grow-period scheduling stays CPU. Volume is final at start (flora mass counts in Cell.LiveVolume the moment the leaf is laid — PhaseThresholds re-baselined ✅ 2026-08-02). |
| Fauna body-prism shaping + Boid feeding mass transfer (Grow ±) | per-frame CPU | ❌ | `Controller/Environment/FloraAndFauna/Fauna.cs:340-357` | Retarget = one write: _StartScale := current displayed scale (computed analytically from the old (t0,k,start,target) — no transform read), _TargetScale := new target, t0 := now. |
| Turret prism bloom (FullAutoBlockShootActionExecutor) | per-frame CPU | ❌ | `Controller/Vessel/R_VesselActions/Executors/FullAutoBlockShootActionExecutor.cs:128-147` | Engine migration covers it: pull with blockScale as clock target, transform final at spawn (the projectile system keeps writing position — unrelated to scale). The raw-localScale fallback branch (:146) becomes the only branch and is a legal one-shot. |
| Fired trail-block projectile (FireTrailBlockActionExecutor) | per-frame CPU | ❌ | `Controller/Vessel/VesselActions/FireTrailBlockActionExecutor.cs:49-94` | Engine migration for the bloom; move to the factory/pool channel with ProjectileScale as an initial condition; replace the Destroy timer with the projectile-end effect chain (or a scheduled swap to an end-state), per the continuity law. |
| AOE double-growers: AOERadialBlocks + AOEDangerHemisphereBlocks GrowToScale | per-frame CPU | ❌ | `Controller/Projectiles/AOERadialBlocks.cs:200-222` | Immediate pre-migration cleanup: delete both GrowToScale loops and the localScale=0 rewrites (the engine already grows from zero), replace the growthRate field writes with prism.SetGrowthRate(config.GrowthRate), replace r.material with the kind/state pipeline. |
| Clean AOE / painting / microscene one-shot lays | per-frame CPU | ❌ | `Controller/Projectiles/AOEBlockCreation.cs:104-141` | Engine migration only. Microscene's recycle becomes the canonical 'pull from pool with initial conditions': one configure call (pose + kind + domain + clock target, t0=now) with no ordering trap, since the clock material has no disabled-animator state to re-arm. |
| Prism.Restore (destroyed → live reappear) | one-shot | ✅ | `Controller/Vessel/Prism.cs:1089-1128` | Keep the one-shot gameplay writes exactly as-is (already final-at-start); add a bloom for continuity by stamping the clock material (t0=now, start=0, target=retained scale) in the same write — zero CPU follow-up, and the disabled-animator special case (CurrentVolume fallback, ResetState re-arm) diss… |
| Pre-spawn scale parameterization (writes vessel state, never live prisms) | one-shot | ✅ | `Controller/Vessel/TrailPassives/ScoutTrailPrismScaler.cs:86-148` | None required. Under the target architecture these remain the producers of the initial conditions each pool-pull loads. |

#### B. Color / domain / state

| Path | Cadence | Verdict | Where | Migration |
|---|---|---|---|---|
| UpdateMaterial → MaterialStateManager fused color lerp (the central violation) | per-frame CPU | ❌ | `Controller/Environment/Prisms/MaterialPropertyAnimator.cs:159-223` | Add per-instance transition inputs to the prism shader + entity overrides: _FromBrightColor/_FromDarkColor/_FromSpread + _TransitionStartTime + _TransitionDuration. |
| Domain paint at spawn / recolor — ChangeTeam → HandleTeamChange | per-frame CPU | ❌ | `Controller/Managers/PrismTeamManager.cs:54-60` | Split spawn from mid-life recolor. SPAWN: the prism grows in from scale zero, so no color transition is visible or needed — make the spawn paint a pure one-shot: SetMaterial(domain material, refreshColors:true) with zero-duration (add an UpdateMaterial fast-path or a SetTeamImmediate that skips the… |
| Steal / capture repaint | per-frame CPU | ❌ | `Controller/Managers/PrismTeamManager.cs:62-96` | Already 'collider/gameplay final at start' — gameplay needs zero change. Visual: SetMaterial(new domain's state-appropriate end material) + one BeginColorTransition(from = old domain colors) write; GPU clock runs the 0.8s blend. No pool swap needed (same prism, same mesh). |
| MakeDangerous repaint | per-frame CPU | ❌ | `Controller/Managers/PrismStateManager.cs:51-79` | SetMaterial(GetTeamDangerousBlockMaterial one-shot) + BeginColorTransition(from = current colors). For spawn-time danger (Prism.Initialize / PrismKinds.Apply on fresh spawn) skip the transition entirely — prism is at scale zero; pull from a danger-state pool or immediate paint. |
| ActivateShield / ApplyShieldState repaint + octahedron engage | per-frame CPU | ❌ | `Controller/Managers/PrismStateManager.cs:81-92` | Color: as path 1 (shielded end material one-shot + GPU from→to). Morph: bake box→octahedron as a vertex-shader morph (two vertex streams or a morph texture) driven by per-instance _EngageStartTime on the INSTANCED path — no exotic-visual handoff during engage, prisms stay batched; schedule ONE callb… |
| ActivateSuperShield repaint + stellated engage (self-Update violation) | per-frame CPU | ❌ | `Controller/Managers/PrismStateManager.cs:94-121` | Same as path 5: one-shot opaque end material + GPU color clock; stellation morph as GPU vertex morph off _EngageStartTime; scheduled single callback swaps to StellatedOctahedronMeshGenerator.GetSharedShieldMesh. |
| DeactivateShields / ApplyNormalState repaint (+ PrismTimerManager scheduled path) | scheduled | ❌ | `Controller/Managers/PrismStateManager.cs:123-143` | Keep PrismTimerManager as the generic end-frame scheduler (rename/generalize: it is exactly the 'at the right frame, swap for the end-state prism' mechanism). |
| SetTransparency — one-shot material swap (CONFORMING) | one-shot | ✅ | `Controller/Environment/Prisms/MaterialPropertyAnimator.cs:225-233` | None required. (If a fade-in/out is ever wanted for continuity-of-existence polish, do it as a GPU clock via the same _TransitionStartTime inputs — not by reintroducing a lerp manager.) |
| ClearPrisms per-physics-tick _Alpha MPB fade (rogue, and blind on the instanced path) | per-frame CPU | ❌ | `Controller/Vessel/ClearPrisms.cs:117-127` | Pure shader solution, zero per-prism writes: publish the camera→vessel line (two float4 globals) once per frame via Shader.SetGlobalVector; the prism shader computes distance-from-line per vertex/pixel and derives _Alpha itself. |
| MaterialBlendUtility.BeginBlend — rogue per-object coroutine blend (overheat danger trail + skim overcharge ma… | per-frame CPU | ❌ | `Controller/ImpactEffects/EffectsSO/Skimmer Prism Effects/MaterialBlendUtility.cs:31-128` | Delete MaterialBlendUtility. Overheat: VesselPrismController._dangerMode already sets IsDangerous — route the visual through prism.MakeDangerous()/PrismStateManager so it inherits the migrated GPU transition (and spawn-time danger needs no transition at all — the prism grows from zero). |
| Initial domain paint via Prism.Domain setter (SetInitialTeam) | per-frame CPU | ❌ | `Controller/Vessel/Prism.cs:129-136` | Fold into the pool-pull contract: Initialize/factory pull writes the final domain material one-shot (refreshColors:true) before the prism becomes visible — no transition, since the grow-in from scale zero already satisfies continuity. |
| ThemeManager domain material set generation (end-state material pool source) — CONFORMING | one-shot | ✅ | `Controller/Managers/ThemeManager.cs:14-110` | Extend, don't change: the BaseMaterialSet block shaders gain the transition inputs (_FromBright/_FromDark/_FromSpread/_TransitionStartTime/_TransitionDuration, defaulting to no-op), making every generated end-state material also a transition-accepting material — no new material count, batching prese… |
| PrismFactory.ConfigureForTeam — effect-prism team colors — CONFORMING | one-shot | ✅ | `Controller/Prisms/PrismFactory.cs:293-334` | None for the color write — it already matches the target pattern (pull from pool, load initial conditions once). |

#### C. Instanced render path (PrismRenderService)

| Path | Cadence | Verdict | Where | Migration |
|---|---|---|---|---|
| Companion entity creation (prototype instantiate + initial stamp) | one-shot | ✅ | `Controller/ECS/Rendering/PrismRenderService.cs:391-413` | This IS the pool-pull primitive. Extend: Create() gains the animation-stamp payload (or a follow-up Stamp* call in the same frame) — grow/color clock components live in the prototype archetype so the stamp stays non-structural; RenderBounds parameter added for animations that displace geometry beyon… |
| Grow-in transform sync (PrismScaleManager → SetTransform) | per-frame CPU | ❌ | `Controller/Managers/PrismScaleManager.cs:165-172` | Stamp LocalToWorld ONCE at FINAL scale at creation; add _GrowStartTime/_GrowRate/_GrowStartFrac to the Prism override set (prototype archetype); BlockGraph vertex stage computes s(t)=1−(1−s₀)·exp(−k·(t−t₀)) about the prism origin; analytic t_end = t0+ln(Δ₀/ε)/k scheduled on PrismAnimationScheduler f… |
| Color/state transition lerp (MaterialStateManager → SetColors) | per-frame CPU | ❌ | `Controller/Managers/MaterialStateManager.cs:84-117` | Stamp {_ColorStartTime, _ColorDuration, _StartBrightColor, _StartDarkColor, _StartSpread} once (color-space-converted at the service boundary); target = the swapped-to material's authored constants; fragment lerp on smoothstep((t−t₀)/dur); scheduled SetMaterial(refreshColors:true) at t0+dur is the s… |
| Explosion per-frame parameter feed (PrismEffectsManager.ProcessExplosions) | per-frame CPU | ❌ | `Controller/Managers/PrismEffectsManager.cs:296-307` | Every output is f(t, stamp): stamp {_ExplodeStartTime, _Velocity, _ExplodeSpeed, _ExplodeDuration} once at TriggerExplosion (which already writes the exact initial-condition set — extend it); entity LocalToWorld stamped once at p₀; vertex shader offsets by (t−t₀)·_Velocity; RenderBounds expanded at… |
| Implosion per-frame parameter feed (PrismEffectsManager.ProcessImplosions) | per-frame CPU | ❌ | `Controller/Managers/PrismEffectsManager.cs:346-431` | Stamp {_SuctionStartTime, _SuctionDuration, _SuctionDirection, _GrowDelay} once; progress computed in-shader; _Location snapshotted at stamp time. The MOVING convergence target is the audit's one documented-exception candidate (live gameplay data per PRISM_ANIMATION.md §1): if play-testing shows tra… |
| Effect initial-condition stamp (TriggerExplosion / ApplyInitialVisualState) | one-shot | ✅ | `Utility/Effects/PrismExplosion.cs:208-224` | Extend in place: add the clock params (start time/speed/duration/direction/delay) to this same stamp; expand RenderBounds here; make the effect visible immediately (correct params exist at t0). This becomes the complete touchpoint-1 for effects. |
| Base material swap (SyncRenderMaterial → SetMaterial) | one-shot | ✅ | `Controller/Vessel/Prism.cs:476-496` | Keep as the scheduled settle swap's engine. The refreshColors gate becomes the clock predicate (now < colorEndTime); the scheduled end-swap calls SetMaterial(refreshColors:true) AND re-stamps clock overrides to rest values so the material constants display verbatim. |
| Mesh swap for settled shields (SetRenderMeshOverride / ClearRenderMeshOverride → SetMesh) | one-shot | ✅ | `Controller/Vessel/Prism.cs:443-462` | Unchanged; when shield morphs migrate to vertex-shader bloom/shatter (tracker item 7) this same SetMesh is the scheduled end swap, and the exotic GameObject fallback for shields can retire. |
| Visibility — immediate (SetVisible) | one-shot | ✅ | `Controller/ECS/Rendering/PrismRenderService.cs:419-433` | Keep for handoffs; the per-frame EnableVisual caller in ProcessExplosions disappears under stamps. New code should prefer QueueVisible unless same-instant matters. |
| Visibility — batched queue + LateUpdate flush (QueueVisible / FlushVisibility) | one-shot | ✅ | `Controller/ECS/Rendering/PrismRenderService.cs:442-509` | Unchanged — this is the model the design keeps: stamps are non-structural and need no batching; visibility remains the only structural op and is already amortized. The GPU-clock end swap (in-place re-stamp + SetMaterial/SetMesh) adds zero structural changes. |
| Exotic-visual handoff color continuity (SyncRenderColorsFromAnimator) | one-shot | ✅ | `Controller/Vessel/Prism.cs:503-529` | Under GPU-clock stamps this becomes either unnecessary (the entity's stamped clock overrides survive the handoff untouched — the animation was never CPU-tracked) or an analytic evaluation f(clock, stamp) for the MPB twin on the GameObject side. |
| Movers — NotifyPositionChanged → SyncRenderTransform (gameplay data, law-exempt) | per-frame CPU | ✅ | `Controller/Vessel/Prism.cs:1142-1160` | No migration — keeps the existing NotifyPositionChanged contract. Boundary rule for reviewers: if a mover's path IS expressible from initial conditions (a scripted conveyor glide along a fixed curve), it is animation and must move to a stamped clock path instead of riding this exemption. |
| Pool-return / teardown lifecycle (OnDisable hide, OnDestroy destroy) | one-shot | ✅ | `Controller/Vessel/Prism.cs:1162-1203` | Unchanged, plus one addition: pool return must also cancel any outstanding PrismAnimationScheduler entry for the instance (or the scheduler re-validates the handle + a generation counter at fire time) so a scheduled end swap can never fire on a reused prism. |
| Load-gate snap (PrismScaleAnimator.CompleteImmediately → SyncRenderTransform) | one-shot | ✅ | `Controller/Environment/Prisms/PrismScaleAnimator.cs:143-161` | Becomes trivial under the stamp architecture: behind the veil the stamp simply sets t₀ in the past (or duration 0), so the shader is already at rest — the snap and the load-gate grower-budget raise (PrismScaleManager.cs:90-92) both dissolve. |
| Dev-only zombie audit (periodic entity-visibility sweep) | scheduled | ✅ | `Controller/Managers/PrismEffectsManager.cs:186-246` | Keep; under the scheduler design its detection predicate changes from IsActive flags to 'now > scheduled end + grace', and it doubles as the watchdog for missed scheduled swaps. |
| Stress harness churn (PrismRenderStressTest) | per-frame CPU | ❌ | `Controller/ECS/Rendering/PrismRenderStressTest.cs:238-283` | Keep as the measurement tool, and ADD a third mode: stamp-once GPU-clock animation over the new clock components with zero Update writes — the A/B (per-frame churn vs stamped clock at equal visual motion) is the acceptance benchmark proving the infrastructure and validating the Hybrid-Per-Instance c… |

#### D. Shields (exotic geometry)

> **All four ❌ rows below SHIPPED 2026-08-15** — see §4.8 for the design as built and
> §5 B4 for the record. The table is left as the 2026-07-31 audit found it, including the
> migration sketches, because two of them were superseded in a way worth keeping visible:
> no separate "anim variant" mesh was needed (the settled shared mesh carries the
> centroids, so it IS the morph mesh), and no scheduled end-callback was needed (the
> shader clamps at t = 1, which is the settled shield).

| Path | Cadence | Verdict | Where | Migration |
|---|---|---|---|---|
| Octahedron shield engage bloom (per-face morph) | per-frame CPU | ❌ | `Controller/Vessel/PrismOctahedronShield.cs:259-287 (Engage)` | Bake the bloom into a vertex shader on the SHARED cached mesh: extend OctahedronMeshGenerator.GetSharedShieldMesh to emit one 'anim' variant per quantized geometry carrying per-vertex face-centroid in TEXCOORD1 (normals are already flat per-face). |
| Octahedron shield shatter overlay (disengage) | per-frame CPU | ❌ | `Controller/Vessel/PrismOctahedronShield.cs:294-330 (Disengage)` | Same shared anim mesh as the engage bloom, second shader path (or second material) driven by _ShatterStartTime: t = saturate((_Time.y - _ShatterStartTime)/_ShatterDuration); pos = centroid + (1-t)*(v - centroid) + t*_ShatterMaxOffset*normal. |
| Stellated (super-shield) engage bloom — plus a persistent idle per-prism Update() | per-frame CPU | ❌ | `Controller/Vessel/PrismStellatedOctahedronShield.cs:255-280 (Engage)` | Same GPU-clock migration as the octa bloom (shared anim mesh with per-vertex face-centroid in TEXCOORD1, _EngageStartTime per-instance property, shader clamp to settled shape, optional scheduled swap to the plain settled stellation from StellatedOctahedronMeshGenerator.GetSharedShieldMesh). |
| Stellated (super-shield) shatter overlay | per-frame CPU | ❌ | `Controller/Vessel/PrismStellatedOctahedronShield.cs:287-320 (Disengage)` | Identical to the octa shatter migration: pooled shatter ghost + shared anim mesh + _ShatterStartTime/_ShatterMaxOffset per-instance properties, one scheduled pool-return callback at t=1. |
| Instant engage / instant disengage (instant:true or duration<=0) | one-shot | ✅ | `Controller/Vessel/PrismOctahedronShield.cs:274-279, 314-317` | No change needed for correctness. Under the target architecture this becomes 'write _EngageStartTime = _Time.y - _EngageDuration' (already-settled clock value) — same one-shot write as the animated case, unifying the two code paths. |
| Settled-state shared-mesh swap (ApplyShieldedPose → SetRenderMeshOverride handoff) — ALREADY the 'swap to end-… | one-shot | ✅ | `Controller/Vessel/PrismOctahedronShield.cs:422-457 (ApplyShieldedPose)` | Keep this code nearly verbatim; retime its trigger. Under GPU-clocked bloom, schedule ApplyShieldedPose's render-handoff portion via a single callback at engageStart+engageDuration (PrismTimerManager already provides exactly this scheduled-callback shape for shield deactivation — reuse it), or elimi… |
| SetExoticVisualActive render-path handoff + color-continuity flush | one-shot | ✅ | `Controller/Vessel/Prism.cs:503-517 (SetExoticVisualActive)` | Under the GPU-clock migration the bloom runs on the companion entity itself (shared anim mesh + per-instance _EngageStartTime), so the shield never leaves the instanced path and these calls are deleted from the shield code. |
| Gameplay/collider/flag state on shield transitions | one-shot | ✅ | `Controller/Managers/PrismStateManager.cs:145-162 (ApplyShieldState — flags + spatial index at engage START)` | Move the rb.mass = _shieldMass write from ApplyShieldedPose into Engage() (both shield classes), next to the flag writes — gameplay fully final at t=0. Everything else in this path is already correct and becomes the template for the migrated engage: one synchronous gameplay commit, then a fire-and-f… |
| Shield material swaps (state-change material feed + shield material override) | per-frame CPU | ❌ | `Controller/Managers/PrismStateManager.cs:63-66,105-108,150-153,168-171 (materialAnimator.UpdateMaterial on every state change)` | When MaterialStateManager migrates to GPU-clocked color transitions (per-instance _ColorLerpStartTime + from/to colors in the existing _BrightColor/_DarkColor/_Spread sink family), the shield system needs no change beyond passing the target material/colors once — the one-shot UpdateMaterial call sha… |
| Pool-return / disable snap-to-clean | one-shot | ✅ | `Controller/Vessel/PrismOctahedronShield.cs:171-194 (OnDisable — Unregister + ApplyUnshieldedPose + StopShatter + ClearRenderMeshOverride + SetExoticVisualActive(false))` | No change. Under GPU-clock the cleanup shrinks: no ticker to unregister, no morph mesh to reset — just ClearRenderMeshOverride + resetting the per-instance _EngageStartTime/_ShatterStartTime properties to the sentinel 'no animation' value on pool reuse (fold into Prism.Initialize alongside the exist… |
| Test-harness toggles (triggers only, not prism update paths) | per-frame CPU | ✅ | `Controller/Vessel/PrismOctahedronShieldTester.cs:41-62 (Update polling Space / auto-toggle timer)` | No migration needed; they exercise whatever the shields do. After the GPU-clock migration they double as the in-editor verification rig for the shader bloom/shatter. |

#### E. Destruction / restoration

| Path | Cadence | Verdict | Where | Migration |
|---|---|---|---|---|
| Explosion debris flight + shatter + fade (ProcessExplosions) | per-frame CPU | ❌ | `Controller/Managers/PrismEffectsManager.cs:172-184` | Pool-pull is already right (dedicated PrismExplosionPoolManager, 64 prewarm). Change TriggerExplosion into a pure stamp: write {_ExplodeStartTime = Time.timeSinceLevelLoad, _Velocity (already exists), _ExplodeSpeed, _ExplodeDuration = 5} as per-instance overrides on the companion entity (PrismRender… |
| Implosion / consume suction (ProcessImplosions, 0→1) | per-frame CPU | ❌ | `Controller/Managers/PrismEffectsManager.cs:346-431` | Stamp {_SuctionStartTime, _SuctionDuration = 2, _SuctionDirection = +1, _Location} once at StartImplosion (SuctionGraph computes progress in-shader — Docs/PRISM_ANIMATION.md §4.1); one scheduled pool-return callback at t0+2s. |
| Grow (reverse suction, StartGrow 1→0) — LIVE 2026-08-09 (Sparrow ReverseSuction) | stamp (STRICT) | ✅ visual; pooled path required | `Utility/Effects/PrismImplosion.cs` (`StartGrow`); dispatched `PrismFactory.SpawnGrow` | Same SuctionGraph stamp with `_SuctionDirection = −1`. **D4 2026-08-25 kept this surface** — Sparrow ReverseSuction (`FullAutoBlockShootActionExecutor`) is a live producer; batched implosion has no completion callback. |
| Effect initial-condition stamp + team colors + scale | one-shot | ✅ | `Utility/Effects/PrismExplosion.cs:75-80` | Keep as-is; under the clock shader the stamp also sets visibility immediately (t=t0 evaluates to the unexploded state by construction), deleting the deferred EnableVisual contract. SetTeamColors/_pendingTeamColors machinery is untouched — it is already the per-instance-override pattern. |
| Destruction gameplay state (SetupDestruction) | one-shot | ✅ | `Controller/Vessel/Prism.cs:890-929` | No change. This is the reference for the swap discipline; the migration only replaces the VFX twin's driver (paths above). |
| Restoration (Prism.Restore) | one-shot | ✅ | `Controller/Vessel/Prism.cs:1089-1134` | Keep gameplay finality exactly as-is (collider on, index restored, volume reweighed at frame 0). Add a grow stamp at the reveal: StampGrow(handle, t0 = now, rate, startFrac = 0) so the shader blooms the visual from zero while the collider is already live — one extra one-shot write, no scheduler entr… |
| Per-frame VFX spawn caps + concurrency ceiling | one-shot | ✅ | `Controller/Prisms/PrismFactory.cs:32-38` | After the clock migration the marginal cost of a live effect is zero CPU, so MAX_ACTIVE_EFFECTS stops being a CPU guard — the remaining bound is pool size / instance count (GPU instancing absorbs thousands). |
| PrismImplosion wall-clock watchdog (per-instance Update) | per-frame CPU | ❌ | `Utility/Effects/PrismImplosion.cs:120-124` | Retire with the manager pass: under the target architecture the scheduled end callback at t0+dur IS the single completion authority, and the failure modes this watchdog hunts (state-reset bugs starving the polled completion) cannot occur. |
| Zombie-VFX safety audit (editor/dev builds only) | per-frame CPU | ✅ | `Controller/Managers/PrismEffectsManager.cs:92-97` | Retires naturally with paths 1-3: once completion is a scheduled callback keyed to a stamp, 'zombie with enabled renderer but no manager entry' has no mechanism to occur. Keep during the transition; delete (with the EnabledInstances registries) when the manager passes go. |
| Effect pool lifecycle + scene teardown | one-shot | ✅ | `Utility/Effects/PrismExplosionPoolManager.cs:12-55` | Unchanged except the caller of OnEffectComplete moves from the per-frame completion queue to the PrismAnimationScheduler entry created at stamp time. Prewarm sizing can be revisited once the 64/frame cap is lifted (path 7). |
| Event routing: OnBlockImpactedEventChannel → PrismFactory (context, one-shot) | one-shot | ✅ | `Controller/Vessel/Prism.cs:56` | Unchanged. PrismEventData is already the stamp payload; if the moving-sink buffer option is chosen for implosions, TargetTransform maps to a sink index allocated per eater at this seam. |
| Wither/devour prism-side routing (cross-reference) | stamp (spindle fade) / per-frame (devour) | ✅ spindle / ❌ devour | `Controller/Environment/FloraAndFauna/LifeForm.cs` (`WitherToSkeleton`); `LightFauna.cs` (`WitherCoroutine`); `Spindle.cs` (`StampDeathFade`) | ✅ SHIPPED 2026-08-25 (C11 / Prompt 13). Prism side: inherited from explosion/implosion. Spindle fade: `_DeathStartTime`/`_DeathDuration`/`_DeathDirection` stamped once; `PrismDeathClock` on SpindleGraph / AnimatedSpindleGraph; ordered wither is `ForceWither(i * interval)` offsets. Devour/graze suction still C6 remainder. |

#### F. Spawn / pooling / trail lay

| Path | Cadence | Verdict | Where | Migration |
|---|---|---|---|---|
| Pool pull + placement (factory dispatch) | one-shot | ✅ | `Controller/Prisms/PrismFactory.cs:40-56 (one InteractivePrismPoolManager per PrismType: dolphin/serpent/sparrow/manta/squirrel/rhino/interactive/boost)` | The pull itself is already one-shot and stays. To reach 'right prism with the right material from the right pool': either widen pool keying to (type × domain-material × kind) — the Boost pool at PrismFactory.cs:48-52 is the shipped precedent for a state-dedicated pool — or keep type-keyed pools and… |
| Vessel trail-lay spawn contract (CreateBlock) | one-shot | ❌ | `Controller/Vessel/VesselPrismController.cs:172-199 (SpawnLoopAsync: UniTask loop, wavelength/speed delay)` | Keep the loop and the one-shot writes, change what they mean: pull from a (type × domain × kind) pool or stamp per-instance properties at spawn — _BrightColor/_DarkColor sinks already exist (PrismRenderService.SetColors) — plus a _SpawnTime/_BloomDuration property; GPU shader scales/blooms off the c… |
| Spawn-time domain recolor (ChangeTeam → 0.8s CPU color lerp) | per-frame CPU | ❌ | `Controller/Managers/PrismTeamManager.cs:42-52 (SetInitialTeam), 54-60 (ChangeTeam), 98-128 (HandleTeamChange → per-state material pair)` | Pool-pull with the material already right (domain-keyed pools), or one-shot: at spawn write start=previous-life colors (or target colors directly for fresh spawns — nothing was visible yet, no continuity to preserve), target=domain colors, plus _TransitionStart/_TransitionDuration per-instance prope… |
| Grow-in scale animation feed (TargetScale → PrismScaleManager sliced pass) | per-frame CPU | ❌ | `Controller/Vessel/Prism.cs:175-183 (TargetScale setter → SetTargetScale + BeginGrowthAnimation), 235-242 (ChangeSize), 250-254 (SetGrowthRate), 592-596 (ResetState re-zero scale on pooled reuse)` | One stamp at spawn: transform.localScale = TargetScale immediately (physics/gameplay final at start — colliders, spatial index, volume cache all correct from frame 0, killing RefreshVolumeCache-during-growth and the O(growing) cell churn); per-instance properties _GrowStartTime/_GrowDuration/_GrowOr… |
| CreateBlockCoroutine spawn window (waitTime stagger + creation budget + deferred collider/renderer enable) | per-frame CPU | ❌ | `Controller/Vessel/Prism.cs:31 (waitTime 0.6s default), 36-37 + 680-685 (cached WaitForSeconds), 648 (MaxCreationCompletionsPerFrame=6), 655 (LoadGateCreationCompletionsPerFrame=512), 667-758 (coroutine: stagger → budget spin-wait → SetRenderVisible(true) + blockCollider.enabled=true → BeginGrowthAnimation → SOAP created raise → spatial Register + collider-LOD notify)` | Under the law, collider and gameplay state go FINAL at spawn: enable the collider at authored size on the spawn frame (owner-clearance via layer/ignore-collision instead of a timer, or at most ONE scheduled enable callback at waitTime — no coroutine polling), register with the spatial index immediat… |
| HoldColliderAtFullSize per-frame collider compensation | per-frame CPU | ❌ | `Controller/Vessel/Prism.cs:272-322 (HoldColliderAtFullSize + coroutine: per-frame BoxCollider.size = authored*target/current inverse-compensation, per-frame localScale floor at 1% target, restore authored size on settle, onGrown callback)` | The whole coroutine evaporates under the law: transform goes to final scale at spawn (collider at authored size is automatically full world size, zero writes), the bloom is a GPU vertex-scale off the clock. |
| Boost prism pool overrides (SpawnBoostPrism) | one-shot | ✅ | `Controller/Prisms/PrismFactory.cs:48-52 (dedicated boost pool rationale), 58-64 (boostPrismGrowthRate=8, pinned to PrismScaleManager's clamp ceiling), 208-230 (SpawnBoostPrism: waitTime=0, SetGrowthRate, kind-flag leak clear)` | Keep the dedicated pool. GrowthRate becomes a per-instance _GrowDuration material property (e.g. 0.15s fast bloom vs 0.8s trail bloom) — freeing the value from PrismScaleManager's [0.05,0.1]/frame clamp so 'fast' is an authored duration, not a saturated rate. |
| BoostRingBuilder ring lay + deferred shield-kind engage | scheduled | ❌ | `Controller/Environment/Spawning/BoostRingBuilder.cs:55-76 (LayRing geometry), 83-120 (LayOne: pool spawn → ChangeTeam:99 → TargetScale:101 → Initialize:105-106 → immediate Danger kind:111-113 → HoldColliderAtFullSize(deferredKind ? apply-shield-onGrown : null):115)` | With transform-at-final-scale-from-spawn, the octahedron MeshCollider is full-size at frame 0, so PrismKinds.Apply runs for ALL kinds inline in LayOne — shield state, spatial-index shell registration, and materials final at start. |
| Environment trail lay (PrismTrailBuilder LayOne/LaySync/LayGradual/LayBatched/LayBudgetedAsync) | per-frame CPU | ❌ remaining grow-in / arena; ✅ pooling (C13b) | `Controller/Environment/Spawning/PrismTrailBuilder.cs` (`LayOne` → `EnvironmentPrismPool.Get`; `CloneBatchAsync` → `GetBatchAsync`; `ConfigureLaid`: ChangeTeam → pose → TargetScale → Initialize → PrismKinds.Apply → WatchForReveal; LaySync / LayGradual / LayBatched / LayBudgetedAsync unchanged cadence) | ✅ SHIPPED 2026-08-25 (C13b): dedicated unbounded prefab-keyed `EnvironmentPrismPool` — snap Blue materials, then `ChangeTeam` clock-lerps Blue→domain. Remaining: grow-in stamps / arena-ready poll / gradual+budgeted cadence. Do not route through `GenericPoolManager` (overflow Destroy) or wire `OnReturnToPool` (would vacuum Wanderway). |
| Arena-ready gate: reveal watch, poll, force-settle (grow-in compensation layer) | per-frame CPU | ❌ | `Controller/Environment/Spawning/PrismTrailBuilder.cs:98-103 (WatchForReveal list), 239-254 (SetLoadGateHolding), 264-312 (PollArenaReady: stall cap, all-clear hold), 327-357 (SettleGrowWatch: CompleteGrowthImmediately snaps, 2000/poll), 364-377 (SweepGrowWatch)` | Under GPU-clocked grow-in, reveal-readiness is arithmetic, not observation: arena ready = all lays drained (existing counters) AND now >= max(_GrowStartTime + _GrowDuration) — one comparison against a running max stamped at lay time, no per-prism watch list, no force-settle pass (or trivially: stamp… |
| Danger-trail overheat material blend (MaterialBlendUtility) | per-frame CPU | ❌ | `Controller/Vessel/VesselPrismController.cs:79-82 (_dangerMode fields), 272-285 (CreateBlock danger branch: IsDangerous flag + BeginBlend or direct sharedMaterial swap), 312-329 (Enable/DisableDangerMode)` | Danger blocks pull from the pool already wearing the danger state: set IsDangerous pre-Initialize (already done) and let PrismStateManager/PrismTeamManager select the danger material pair as the SPAWN material (one sharedMaterial write + SyncRenderMaterial). |
| SegmentSpawner / SpawnableBase orchestration (+ super-shield diagnostic) | one-shot | ✅ | `Controller/Environment/MiniGameObjects/SegmentSpawner.cs:132-187 (Initialize: seeded selection, per-domain cycling, SpawnAndLayout), 272-288 (SpawnAndLayout → spawnable.Spawn → LayoutSegment), 316-325 (NukeTheTrails: Destroy container — despawn path, no animation), 214-245 (SuperShieldSpawnedPrisms diagnostic: AddComponent + shield.Engage(instant or bloom) + flag pokes, bypassing PrismStateManager per PrismKinds.cs:19-20 note)` | No change needed for the orchestration itself. When paths 3/4 migrate, this file is untouched — it inherits conforming lays through PrismTrailBuilder. Route the diagnostic through PrismKinds.Apply/ActivateSuperShield so it exercises the same state machine gameplay uses, and give NukeTheTrails a pool… |
| Trail.TrailRenderer visual (vestigial) + Trail list bookkeeping | one-shot | ✅ | `Controller/Vessel/Trail.cs:12 (public TrailRenderer field), 39-46 (Clear → TrailRenderer.Clear()), 25-37 (Add), 58-176 (LookAhead/Project/GetBlock — read-only queries over prism transforms)` | None required. If the field is confirmed dead (no prefab wires it), delete it and the two Clear() call sites to shrink the pooled-reuse path. |
| Destruction handoff: prism to final state one-shot + pooled VFX prism (the law's model, already shipped) | one-shot | ✅ | `Controller/Vessel/Prism.cs:890-929 (SetupDestruction: scale animator OFF, collider OFF, render OFF, spatial MarkDestroyed, volume zeroed — ALL final state on the destruction frame), 955-1000 (Explode/Implode raise factory event)` | Keep the handoff shape as the template for SPAWN: mirror it so birth = pull display prism with initial conditions (timepoint, colors, scale) exactly as death already pulls debris. The VFX component's own CPU animation migrates in the effects area; once it is GPU-clocked, delete the per-frame caps. |
| Pool buffer maintenance / async incubated refills | per-frame CPU | ✅ | `Utility/PoolsAndBuffers/GenericPoolManager.cs:56-63 (inactive incubator staging), 223-244 (Prewarm), 296-343 (BufferMaintenanceAsync: EarlyUpdate loop, rate-controlled), 354-421 (RefillAsync: InstantiateAsync batches, deactivate-before-reparent), 251-264 (CreateFunc/CreateInstance miss attribution)` | No change required by the law. If pools become (type × domain × kind)-keyed, the maintenance loop generalizes per keyed sub-pool; alternatively per-instance stamping at Get keeps a single pool per type and this file fully unchanged. |
| Spawn-parameter easing lerps (XScaler / danger scale multipliers) | per-frame CPU | ✅ | `Controller/Vessel/VesselPrismController.cs:154-163 (SetNormalizedXScale), 201-212 (LerpXScalerAsync: per-frame XScaler lerp over 1.5s), 332-358 (LerpScaleMultipliers: per-frame X/Y/ZScaler lerp for danger-mode enter/exit)` | None required. Optionally replace the two ad-hoc lerp tasks with an analytic evaluation at spawn time (value = f(now - rampStart)) to drop the always-running tasks, but this is hygiene, not law. |

#### G. Ecosystem movers

| Path | Cadence | Verdict | Where | Migration |
|---|---|---|---|---|
| Fauna locomotion body-prism movement (movers contract) | per-frame CPU | ✅ | `Controller/Environment/FloraAndFauna/LightFauna.cs` (`Update` → `NotifyBodyPrismsMoved`); `Boid.cs` same; `WormFauna.cs` (`SyncBodyPrismsToIndex`) | No migration required — this is live gameplay data, explicitly out of the law's scope (Docs/PRISM_ANIMATION.md §1 'Animation vs. live gameplay data', §3.6). The value each frame depends on live steering/physics and could not have been computed at a start stamp. Also the sink that makes parent-scale visible on the instanced path (row below). |
| ~~Fauna level-up body bloom (GrowToScale root-scale lerp)~~ **GONE 2026-08-26** | — | ✅ | ~~`Fauna.cs` (`GrowToScale`)~~ **DELETED** | ⚠ **The path no longer exists.** `Docs/ECOSYSTEM.md` §40 retired lifeform LEVELS outright, and `Fauna.GrowToScale` / `GrowCrystalWithPop` went with them — a lifeform is sized at spawn and never re-sized mid-life, so there is no body bloom to animate. The C6 ruling below survives as doctrine for the surviving parent-scale animation (`WormFauna.GlideScales`): parent scale is mover-contract, same class as locomotion; do not re-open it as a per-prism grow stamp, which cannot express a parent transform. **The Squirrel Space-5 playtest this row asked for is void** — that joust now `Nourish()`es (breeds) rather than growing anything. |
| Fauna wither-from-extremities (starvation/joust death) | one-shot stamp | ✅ | `Controller/Environment/FloraAndFauna/LightFauna.cs` (`WitherCoroutine`); `LifeForm.cs` (`WitherToSkeleton`); `Spindle.cs` (`StampDeathFade`) | ✅ SHIPPED 2026-08-25 (C11). Distance-sorted once at death; `ForceWither(i * interval)` StartTime offsets; `LeaveSkeleton` still before stamps; heart at `count × interval`. GPU fade; zero per-frame spindle writes. |
| Fauna devour / no-spindle wither — suction-to-mouth consume loops | per-frame CPU | ❌ | `Controller/Environment/FloraAndFauna/LightFauna.cs:253-278` | Stamp _SuctionStartTime/_SuctionDuration/_Location per implosion instance and let the shader compute progress — retires the per-frame _State write. The moving mouth is the documented exception candidate (Docs/PRISM_ANIMATION.md §1): first try snapshotting the mouth position at bite time (bites are 2… |
| Boid starvation fade-out (root scale to zero) | per-frame CPU | ❌ | `Controller/Environment/FloraAndFauna/Boid.cs:520-536` | Gameplay final at death (prism MarkDestroyed/collider off/volume zero at t0 — a dying boid should not be edible/collidable anyway), stamp a per-instance shrink (_GrowStartFrac inverted: scale 1→0 over 0.4s, or reuse the SuctionGraph toward the boid centre), schedule the husk Destroy at t0+0.4s via t… |
| Herbivore grazing / forager consumption (the ecosystem's bulk suction channel) | per-frame CPU | ❌ | `Controller/Environment/FloraAndFauna/LightFauna.cs:724-843` | Same as the devour entry (it is the same PrismImplosion path — one migration fixes both): SuctionGraph stamp with start time/duration/sink; sink snapshotted at bite (the creature already brakes-to-hover and holds facing for consumeHoldSeconds ≈ the suction duration, so a snapshot is likely visually… |
| Flora growth (grow tick + paced instantiation drain) | scheduling CPU / visual stamp | ✅ visual (C7) | `Controller/Environment/FloraAndFauna/Flora.cs:297-305` (`AddHealthBlock`) + `:570` (`GrowCoroutine`); `PhyllotacticFlora.cs:432-440` | Flora-side visuals are done by construction (C7): `EnvironmentPrismPool.Get` → `AddHealthBlock` → `Initialize` → `BeginGrowthAnimation` → `StampClockGrowth` (C13b folded Phyllotactic / Branching / Assembled HealthPrism Instantiates). Decision tick and drain pacing stay CPU; collider/index/volume final at stamp (`TryReserve` already claims the site up-front). Named, not folded: `Boid.cs` body Instantiates, `SpawnableBase` non-prism `leafPrefab`, `SpawnableCord`. |
| Gyroid bonding movers (mound knitting — steered prisms) | per-frame CPU | ✅ | `Controller/Assemblers/GyroidAssembler.cs:377-386` | Out of the law's scope today — keep the NotifyPositionChanged contract. Opportunistic future migration IF the parent structure is verifiably static for the pull duration: snapshot bondSite at PrepareMate, stamp an exponential-approach clock animation (analytic: p(t)=target−(target−p₀)·e^−t), set col… |
| Wall bonding movers (drift-course wall assembly) | per-frame CPU | ✅ | `Controller/Assemblers/WallAssembler.cs:330-357` | Same as gyroid movers: keep the contract; if/when wall roots are static, a MoveTowards at fixed speed from a snapshot is exactly linear-in-t (analytic arrival time = dist/speed) — stamp start/velocity, gameplay state (index position, collider, Steal) final at stamp, schedule the snap. |
| Microscene conveyor recycle — container suction-out / bloom-in (Wanderway) | per-frame CPU | ❌ | `Controller/Toys/Microscene.cs:113-140` | Purest win in the area: (1) suction = per-prism SuctionGraph stamp (_SuctionStartTime=now, _SuctionDuration, _Location=container anchor) written once — colliders/index go final at stamp (unregister or move to destination immediately; the scene is off-screen and logically in transit, matching gamepla… |
| Batched lay + bloom-in (microscene first population, cell environment build) | per-frame CPU | ❌ remaining stamps | `Controller/Toys/Microscene.cs:84-102` | C13b 2026-08-25: `PrismTrailBuilder` now pool-Gets. Remaining: a lay is N stamps with staggered start times (t₀ᵢ = now + i·Δ) issued in one or few frames — the veil/load-gate fast-grow special case disappears (stamp t₀ in the past = already settled). |
| Cell swap — retiring-world suction (GPU stamp + rider-scale wait) | one-shot stamp | ✅ | `Controller/Environment/Cell.cs` (`StampRetiredWorldSuction` / `SwapCellConfigRoutine` / `RetireWorldIntoSuctionRoot`) | ✅ SHIPPED 2026-08-25 (C9 / Prompt 4). Per-prism `StampSuctionToward` at retire time (GPU converges on cell centre). Root `localScale` wait kept for non-prism riders only — instanced prism entities ignore parent scale. Drain cadence unchanged (row below). |
| Cell swap — hidden drain (500/frame) + pooled returns | one-shot | ✅ | `Controller/Environment/Cell.cs` (`ReleaseRetiredWorld`) | Keep the slicing. C13b 2026-08-25: issued environment/flora prisms `EnvironmentPrismPool.TryRelease` (inactive stack, never overflow-Destroy); remainder still `Destroy`. Vessel trail still `ReturnToPool` *before* this drain (`OnReturnToPool` discriminator in `RetireWorldIntoSuctionRoot` unchanged — Wanderway stock is not gathered). Rebuild is pool Get + Blue snap + ChangeTeam stamp. |
| Worm colony locomotion (kaiju rebuild — the legacy make-room shift is DELETED) | per-frame CPU | ✅ | `Controller/Environment/FloraAndFauna/WormFauna.cs` (Update → SyncBodyPrismsToIndex) | RESOLVED as option (a), Aug 2026: the legacy `Worm.cs` (its `LerpUtilities` make-room shift and dormant `MoveWorm`) was deleted with the worm-colony rebuild. The new `WormFauna` drives follow-the-leader gameplay motion under the standard `NotifyBodyPrismsMoved` movers contract — same class as fauna locomotion; segment insertion is absorbed by the follow springs (no bespoke shift animation exists to migrate). |
| Worm colony segment-scale glide (GlideScales) | per-frame CPU | ✅ | `Controller/Environment/FloraAndFauna/WormFauna.cs` (`GlideScales`) | ✅ SHIPPED 2026-08-25 (C6 remainder, **(b)**). Scale twin of `FollowChain` — live taper that moves on growth/split/death, not a one-shot stamp. `Update` already `SyncBodyPrismsToIndex` after the glide; no extra notify. |
| Prism.NotifyPositionChanged sink (the movers contract itself) | one-shot | ✅ | `Controller/Vessel/Prism.cs:1142-1160` | None — this is the sanctioned mechanism. Post-migration it remains the gameplay-mover contract (fauna locomotion, bonding steering); visual-transition callers (Microscene suction) stop calling it per-frame because their gameplay state goes final at stamp. |

#### H. Timers / coroutines / tweens

| Path | Cadence | Verdict | Where | Migration |
|---|---|---|---|---|
| PrismTimerManager scheduled shield deactivation (THE swap-scheduler primitive) | scheduled | ✅ | `Controller/Managers/PrismTimerManager.cs:56-121` | Keep and PROMOTE: this is exactly the 'swap at the right frame' primitive. Generalize TimerAction beyond DeactivateShield (creation-complete, projectile-anchor, morph-settled, end-state pool swap); replace the O(n) per-frame scan with a min-heap on EndTime if timer counts grow. |
| Prism.CreateBlockCoroutine — per-prism spawn-hold + creation-budget spin | scheduled | ❌ | `Controller/Vessel/Prism.cs:551` | Pool-pull writes initial conditions once: _SpawnTime, _GrowDuration/rate, target scale, colors into per-instance properties (extend the SetColors sink); GPU clock runs invisible→bloom with zero further writes. |
| Prism.HoldColliderAtFullSizeCoroutine — per-frame collider inverse-compensation | per-frame CPU | ❌ | `Controller/Vessel/Prism.cs:272-322` | Dissolves completely under the target architecture: with GPU-clocked growth the TRANSFORM never animates (it sits at final scale from frame 0; the shrink lives in the shader), so the authored collider is already full-size at spawn — enable it and do nothing. |
| MaterialBlendUtility.BlendRoutine — per-frame material lerp on prism renderers | per-frame CPU | ❌ | `Controller/ImpactEffects/EffectsSO/Skimmer Prism Effects/MaterialBlendUtility.cs:31-128` | Delete the utility for prisms. The per-instance color sink already exists (SetColors: _BrightColor/_DarkColor/_Spread): one-shot write of {fromColor, toColor, _BlendStartTime, _BlendDuration} instance properties, shader lerps off the clock; end state needs no swap because the target colors are alrea… |
| FireTrailBlockActionExecutor — per-frame projectile-prism movement + timed Destroy | per-frame CPU | ❌ | `Controller/Vessel/VesselActions/FireTrailBlockActionExecutor.cs:38-47` | Straight-line constant speed is the ideal GPU-clock case: pool-pull with instance props {origin, direction, speed, _SpawnTime}; shader displaces the rendered instance, zero CPU writes in flight. |
| FullAutoBlockShootActionExecutor.MoveAndAnchorAsync — per-frame MoveTowards to anchor | per-frame CPU | ❌ | `Controller/Vessel/R_VesselActions/Executors/FullAutoBlockShootActionExecutor.cs:277-346` | Deterministic flight (fixed dir, speed, travelDistance chosen at fire time): instance props {muzzlePos, dir, speed, _FireTime, stopDistance}, GPU animates the flight. |
| AOERadialBlocks.GrowToScale — detached fallback grower racing the real grow path | per-frame CPU | ❌ | `Controller/Projectiles/AOERadialBlocks.cs:214` | Delete GrowToScale outright — Prism.Initialize already owns grow-in; there is no path where the prism 'doesn't auto grow'. Under the target architecture the whole question disappears: growth is a per-instance initial condition (_SpawnTime, duration) and no spawner ever needs a fallback animator. |
| AOEDangerHemisphereBlocks.MakeDangerousAsync + GrowToScale — deferred restyle + duplicate grower | per-frame CPU | ❌ | `Controller/Projectiles/AOEDangerHemisphereBlocks.cs:205-258` | Set IsDangerous/IsShielded BEFORE Initialize (the ResetState contract explicitly supports spawner-requested pre-Initialize state — Prism.cs:579-580), killing the one-frame defer; pull from a danger-styled pool (PrismKinds already maps kind→state, PrismKinds.cs:37) so the danger palette is an initial… |
| Octahedron shield engage/shatter morph — centrally ticked per-frame CPU mesh rebuild | per-frame CPU | ❌ | `Controller/Vessel/PrismOctahedronShield.cs:259-330` | The morphs are closed-form in t: face-vertex = centroid + (v-centroid)*faceScale (+ normal*offset for shatter). Bake face centroid + face normal into the SHARED octahedron mesh (color/UV2 channels), add _MorphStart/_MorphDuration/_MorphMode instance props; a vertex shader runs the bloom/shatter off… |
| Stellated super-shield engage/shatter morph — per-prism Update() | per-frame CPU | ❌ | `Controller/Vessel/PrismStellatedOctahedronShield.cs:336-401` | Identical GPU vertex-morph migration as the octahedron shield (shared mesh + per-face centroid/normal attributes + _MorphStart/_MorphDuration instance props, PrismTimerManager one-shot at settle for the shared-mesh handoff). |
| ~~SkimmerOvercharge BlowUpPrismsOverTime — staggered detonation ripple~~ | scheduled | **RETIRED** | (file deleted) | The Manta's overcharge kit was retired with the spec remake (`R_VesselActions/MANTA_STING_KABLOOM.md`), taking `SkimmerOverchargeCollectPrismEffectSO` with it. The row is kept struck through rather than deleted because its finding still applies to the next staggered ripple somebody writes: a live await-loop on a ScriptableObject does not survive a scene teardown, so schedule the N callbacks through `PrismTimerManager` (t0 + 0.1·i) instead. |
| Shield/danger trigger sites — one-shot state writes (complete conforming inventory) | one-shot | ✅ | `Controller/Vessel/Prism.cs:875-888` | No cadence change. When the shield morphs go GPU-clocked, these calls become: one-shot instance-prop write (_MorphStart=now + state palette) + optional PrismTimerManager settle/deactivation callbacks — same call sites, same signatures. |
| Next-frame deferral shims (SeedAssembler bonding, AssembledArchBurst scale enforce) | scheduled | ✅ | `Controller/Vessel/VesselActions/SeedAssemblerConfigurator.cs:60-71` | Both shims dissolve when initial conditions move into pool-pull material properties (nothing zeroes the transform anymore, nothing needs a next-frame rewrite). |
| AOE spawn-stagger loops (spawn scheduling, one-shot per prism) | scheduled | ✅ | `Controller/Projectiles/AOEBlockCreation.cs:56-85` | Keep as spawn scheduling. Under the target architecture the de-spike motivation weakens (spawn = a few instance-prop writes, no coroutine, no mesh work), so several of these staggers can collapse to single-frame batch spawns with staggered _SpawnTime props — the visual stagger moves onto the GPU clo… |
| Spawner-parameter lerps (never touch spawned prisms) | per-frame CPU | ✅ | `Controller/Vessel/TrailScaleModulator.cs:33-61` | No migration required by the prism law (prisms receive only initial conditions). Optional tidy-up: evaluate scaler(t) analytically at spawn time instead of running a lerp loop, which also removes the fire-and-forget async on the controller. |
| Skimmer.DrawCircle sweet-spot markers (prism-adjacent, prisms read-only) | scheduled | ✅ | `Controller/Vessel/Skimmer.cs:195-247` | Out of scope for prism updates. If the shards ever become prisms, the 8s release must become a suction/fade with a scheduled end-swap. |

#### I. Shaders & materials (GPU side)

| Path | Cadence | Verdict | Where | Migration |
|---|---|---|---|---|
| BlockGraph — the live-prism rest-state shader (static, clockless) | one-shot | ✅ | `_Graphics/Materials/Graphs/BlockGraph.shadergraph:626 (_Spread, hlslDeclarationOverride:3 = Hybrid Per Instance)` | This is the graph to extend for the clock-material architecture. Add DOTS-instanced (Hybrid Per Instance) properties: _AnimStartTime f1, _AnimDuration f1, _StartBrightColor f4, _StartDarkColor f4, _StartSpread f3, _StartScale f1 (or f3). |
| MaterialStateManager per-tick color/spread lerp → BlockGraph (the flagship violation this area enables) | per-frame CPU | ❌ | `Controller/Managers/MaterialStateManager.cs:84-85 (per-tick progress advance), :108 (PrismRenderService.SetColors per animated frame, entity path), :116 (MeshRenderer.SetPropertyBlock per animated frame, legacy path), :11-17 (header already declares this a KNOWN VIOLATION of the clock-material law)` | Pure GPU-clock replacement using the BlockGraph extension above: at transition start do ONE write — stamp _Start* = currently displayed colors (already tracked as MaterialPropertyAnimator.CurrentBrightColor/CurrentDarkColor/CurrentSpread for interruption support), _AnimStartTime = now, _AnimDuration… |
| ExplodingBlockGraph — parametric shatter shader, CPU-ticked parameters | per-frame CPU | ❌ | `_Graphics/Materials/Graphs/ExplodingBlockGraph.shadergraph:686,1268,2008,2351,2510,2625 (_DarkColor/_ExplosionAmount/_Velocity/_BrightColor/_Opacity/_Spread all Hybrid Per Instance :3); :823,1533,1816 (_ExplosiveRotation/_ExplosiveSpead/_SqrDistance material constants, not instanced)` | Closest-to-done migration in the project. Add instanced _AnimStartTime f1, _Speed f1, _AnimDuration f1 (keep _Velocity, already instanced). In-graph: e = max(0, Time − _AnimStartTime); _ExplosionAmount := _Speed*e; _Opacity := saturate(1 − e/_AnimDuration); translation moves into the vertex stage: p… |
| SuctionGraph — parametric implosion/growth shader, CPU-ticked _State + per-frame moving-sink _Location | per-frame CPU | ❌ | `_Graphics/Materials/Graphs/PrismGraphs/SuctionGraph.shadergraph:1260,1289,1458,2138,2192 (_State/_DarkColor/_Location/_BrightColor/_Spread Hybrid Per Instance :3); :1318 (_Move bool, not instanced); :2402 (_SqrDistance constant)` | Two-part. (1) _State goes GPU-clock exactly like the explosion: instanced _AnimStartTime/_AnimDuration/_GrowDelay/_Direction; in-graph _State := direction-signed saturate((Time − _AnimStartTime − _GrowDelay)/_AnimDuration). |
| UnstablePrismGraph — the existing GPU-clock prism precedent (flicker runs with ZERO CPU updates) | GPU clock | ✅ | `_Graphics/Materials/Graphs/PrismGraphs/UnstablePrismGraph.shadergraph — node census: 1 TimeNode, 1 SineNode, 1 VoronoiNode, 3 BlendNodes; edge chain: Time → Add → Sine → Multiply(SqrDistance) → Voronoi(angle offset) → Blend(_UnstableColor over bright/dark) → PrismSubGraph → BaseColor + vertex Position` | Already conforming as animation. Two hygiene items when touched: (1) its 6 properties need hlslDeclarationOverride:3 if overcharged prisms should ever draw through the companion entity with per-instance colors (today a GameObject-renderer material append on an entity-rendered prism is also exposed t… |
| DOTS per-instance property plumbing — PrismRenderProperties + PrismRenderService (the stamp carrier) | one-shot | ✅ | `Controller/ECS/Rendering/PrismRenderProperties.cs:19-35 ([MaterialProperty] _BrightColor f4 / _DarkColor f4 / _Spread f3), :42-58 (_Velocity f3 / _ExplosionAmount f1 / _Opacity f1), :64-74 (_State f1 / _Location f3)` | To add {_AnimStartTime, _AnimDuration, _StartScale, _StartBright, _StartDark, _StartSpread}: (1) declare each as an exposed Shader Graph property with hlslDeclarationOverride:3 (pattern-match the working _Velocity per Docs/PRISM_ECS_MIGRATION.md §7, then Reimport so DOTS_INSTANCING_ON variants recom… |
| ThemeManager runtime material generation — the domain × state material census | one-shot | ✅ | `Controller/Managers/ThemeManager.cs:14-31 (Awake: 4 domain sets), :33-110 (GenerateDomainMaterialSet — new Material() clone of all 18 set entries + one-shot SetColor of _BrightColor/_DarkColor per domain)` | No behavioral change needed — this IS the 'right pool with the right material' half of the target architecture: pools keyed (domain × state × transparency) over these 36. |
| SpreadFresnelShader / TriangleFresnelShader HLSL family — legacy static prism-look shaders (non-instanced) | one-shot | ✅ | `_Graphics/Materials/Shaders/SpreadFresnelShader.shader:48-71 (plain CGPROGRAM/UnityCG: _Spread vertex displacement + fresnel lerp of _BrightColor/_DarkColor; properties NOT in a UnityPerMaterial CBUFFER → not SRP-Batcher compatible; no DOTS instancing; no _Time)` | Do not extend. If DartBlock/TriBlock/TriangleBlock prefabs are still spawnable prisms, rebase their materials onto BlockGraph theme materials during the migration so they inherit the clock properties; otherwise mark the family decor-only. Delete the dead PrismShader.shader stub. |
| Spindle phase-variant materials + `_DeathAnimation` fade (adjacent flora path) | one-shot stamp (fade) / shared materials (phase) | ✅ fade / ✅ phase | `Controller/Environment/FloraAndFauna/Spindle.cs` (`StampDeathFade`; phase buckets unchanged); `_Graphics/Materials/Graphs/SpindleGraph.shadergraph` + `AnimatedSpindleGraph.shadergraph` | ✅ SHIPPED 2026-08-25 (C11). Phase still quantized shared materials (SRP Batcher). Fade stamps Hybrid `_Death*` once; `PrismDeathClock` off `_PrismClock`. MPB still unbatches DURING the fade (~1s); batcher recovers at settle via `SetPropertyBlock(null)`. |
| Wider GPU-clock precedent inventory (crystal/effect graphs) — patterns ready to copy | GPU clock | ✅ | `36 shader graphs contain a TimeNode (full list from grep): notably _Graphics/Materials/Graphs/ShepardGraph.shadergraph (Time→Modulo(_Period)→looping vertex ripple bounded by _Start/_Stop, with _Ease/_velocity — a material-parameterized, endlessly-looping clock animation with zero CPU writers: no script in the repo sets _Start/_Stop/_Period), CrystalGraph.shadergraph and SkimmerGraph.shadergraph (TimeNode AND already Hybrid Per Instance — cited as the pattern source in Docs/PRISM_ECS_MIGRATION.md:369), ExplodingCrystalGraph, AnimatedSpindleGraph, ForceFieldGraph, RippleGraph, LaserGraph, WispGraph, SkyBoxGraph, + 13 Lifeform_World graphs` | No action; reference material. ShepardGraph is the copy-paste template for windowed clock behavior (start/stop/period params), CrystalGraph/SkimmerGraph for Hybrid-Per-Instance flags, Spindle phase buckets for quantized initial-condition materials when a per-instance prop is not warranted. |

#### J. Discovery sweep

| Path | Cadence | Verdict | Where | Migration |
|---|---|---|---|---|
| ClearPrisms camera-occlusion transparency | per-frame CPU | ❌ | `Controller/Vessel/ClearPrisms.cs:84-105` | This is view-dependent (live camera+vessel line) so it can never be stamp-once per prism — but it needs ZERO per-prism CPU: write the camera→vessel segment + capsule radius as 2-3 GLOBAL shader uniforms once per frame and compute the occlusion alpha in the prism shader from world position vs the lin… |
| MaterialBlendUtility per-renderer coroutine blends | per-frame CPU | ❌ | `Controller/ImpactEffects/EffectsSO/Skimmer Prism Effects/MaterialBlendUtility.cs:31-70` | Delete the utility. Overcharge mark: stamp per-instance blend params through the existing PrismRenderService color sinks (_BrightColor/_DarkColor/_Spread) — {_BlendStartTime, from/to colors} — and let the shader lerp off the clock; at blend end the prism is already in the end-state colors (no swap n… |
| VesselPrismController danger-material stamp on spawn | one-shot | ❌ | `Controller/Vessel/VesselPrismController.cs:272-285` | One-shot in shape but wrong in mechanism: a bare sharedMaterial swap without Prism.SyncRenderMaterial() is invisible under the companion-entity path (the documented renders-nothing anti-pattern), and it bypasses PrismStateManager.MakeDangerous (which owns danger state + shield mutual-exclusion). |
| CloakSeedWall cloak/uncloak (Serpent) | one-shot | ❌ | `Controller/Vessel/R_VesselActions/Executors/CloakSeedWallActionExecutor.cs:360-398` | The triggers are one-shot but they feed the multi-frame CPU color-lerp manager. Migrate the blend itself to the clock-material: stamp {_CloakStartTime, _CloakDirection, from/to color pairs} per instance via PrismRenderService sinks, GPU runs the dissolve; at the scheduled end swap the prism to the t… |
| WallAssembler / GyroidAssembler magnet-steering of mate prisms | per-frame CPU | ❌ | `Controller/Assemblers/WallAssembler.cs:330-357` | Once a mate is chosen the trajectory is deterministic: reserve the bond site immediately (PrismSpatialIndex.TryReserve — occupancy/gameplay to FINAL state at start), stamp {startPose, targetPose, _StartTime, duration} into per-instance params and let the GPU interpolate the matrix (entity-side, same… |
| Sparrow FullAutoBlockShoot turret prisms (launch + anchor) | per-frame CPU | ❌ | `Controller/Vessel/R_VesselActions/Executors/FullAutoBlockShootActionExecutor.cs:136-147` | The flight is a pure function of time: p(t) = muzzle + dir·min(speed·t, stopDistance). Stamp {_StartTime, _Velocity, _StopDistance} per instance; the GPU moves the visual and eases the grow-in on the same clock (no per-frame CPU position writes). |
| AOERadialBlocks bespoke parallel grower | per-frame CPU | ❌ | `Controller/Projectiles/AOERadialBlocks.cs:200-221` | Delete the fallback GrowToScale entirely — Prism.Initialize's CreateBlockCoroutine + scale animator already own grow-in (the 'fallback' actively races the manager and stomps its slice writes). |
| AOEDangerHemisphereBlocks danger prisms (material clone + bespoke grower) | per-frame CPU | ❌ | `Controller/Projectiles/AOEDangerHemisphereBlocks.cs:200-216` | Three fixes in one: (1) state via PrismStateManager.MakeDangerous (owns danger/shield mutual exclusion + routes material with SyncRenderMaterial — the raw .material clone is both a leak and likely invisible under the entity path); (2) delete the bespoke GrowToScale — grow-in belongs to the (future G… |
| Microscene conveyor suction/bloom recycle (Wanderway) | per-frame CPU | ❌ | `Controller/Toys/Microscene.cs:112-132` | Scale-about-a-pivot is a pure function of time: stamp {_PivotWorldPos, _TransitionStartTime, _Duration, _FromScale, _ToScale} per instance (or one shared per-scene constant block) and compute the collapsed matrix in the shader — zero per-frame CPU, no per-frame entity matrix writes. |
| Cell.RequestCellSwap world suction + sliced drain | one-shot stamp + sliced drain | ✅ suction / ✅ drain | `Controller/Environment/Cell.cs` (`StampRetiredWorldSuction` + rider-scale wait; drain `ReleaseRetiredWorld`) | ✅ SHIPPED 2026-08-25 (C9). GPU suction stamps + rider root-scale wait; drain still 500/frame gameplay de-registration. Inventory G rows above own the sites. |
| ShapeDrawingManager environment shrink-to-outline (Phase 2, dormant) | per-frame CPU | ✅ deletion | `Controller/Environment/MiniGameObjects/ShapeDrawingManager.cs` (DELETED, C15 2026-08-25) | ✅ resolved by deletion (C15 / Prompt 15), the C4/C10 outcome. Unreachable after `MinigameFreestyle.unity`. Do not migrate — that would ship an untested clock path. |
| Fauna parent-scale over body prisms (worm-colony taper glide) | per-frame CPU | ✅ | `WormFauna.cs` (`GlideScales`) — ~~`Fauna.cs` (`GrowToScale`)~~ **DELETED 2026-08-26 with lifeform levels, `Docs/ECOSYSTEM.md` §40** | ✅ SHIPPED 2026-08-25 (C6 remainder, **(b)** mover-contract). See G. Ecosystem movers. Do not re-open as a grow-clock stamp — a per-prism grow cannot express a parent transform. Only the worm glide remains: no creature grows with age any more, so this row is now about one species' taper, not about level-ups. |
| Boid despawn shrink + boid prism Grow feeders | per-frame CPU | ❌ | `Controller/Environment/FloraAndFauna/Boid.cs:565-576` | Shrink-out: stamp {_ShrinkStartTime, duration} and let the GPU run it; scheduled callback at the end pool-returns the boid (Destroy in a gameplay loop is already an anti-pattern). |
| TrailViewer sliding transparency window (dormant legacy) | per-frame CPU | ✅ | `Controller/Vessel/TrailViewer.cs` (DELETED, D2 2026-08-02 — component excised from Urchin.prefab) | If the feature returns: pass the attachment world position + window radius as global shader uniforms and fade in the prism shader — zero per-prism CPU, no material churn. |
| TrailBlockBufferManager pre-instantiation buffer (dormant legacy) | one-shot | ❌ | `Controller/Projectiles/TrailBlockBufferManager.cs:63-76` | Delete. PrismFactory's pools + team material sets already own this; any resurrection must pull pooled prisms whose domain material is the pooled initial condition (sharedMaterial + SyncRenderMaterial, never .material). |
| GunVesselTransformer slide Grow/Steal trigger | one-shot | ✅ | `Controller/Vessel/GunVesselTransformer.cs:91-103` | Trigger is already one-shot and event-driven — conforming. It inherits whatever the Grow/Steal pipelines become: Grow restamps {_GrowStartTime, from→to scale}, Steal restamps the color-blend clock params (see PrismTeamManager entry). |
| PrismStateManager / PrismTeamManager state + team changes (the MaterialStateManager feeder mouths) | one-shot | ❌ | `Controller/Managers/PrismStateManager.cs:63` | These are the highest-value migration point: the entire color animation is start-color→target-color over a fixed duration — a textbook clock material. Stamp {_BlendStartTime, _FromBright,_ToBright,_FromDark,_ToDark,_FromSpread,_ToSpread} per instance at the trigger (the UpdateMaterial call site beco… |
| Prism.SetTransparency instant swap | one-shot | ✅ | `Controller/Vessel/Prism.cs:1055` | Already the target shape (pool-state material + one-shot swap + entity sync). Under the full law, callers that want a VISIBLE fade (continuity) pair it with a stamped dissolve (see CloakSeedWall entry) and keep this as the end-state swap. |
| PrismColliderLodManager (collider LOD, gameplay state) | per-frame CPU | ✅ | `Controller/Managers/PrismColliderLodManager.cs:27-31` | Not an animation path — the locked decision's collider clause ('gameplay state may go to final state at start') is orthogonal to and compatible with LOD culling. No migration; just ensure future animation migrations set collider state once at animation start and let LOD own it thereafter. |
| PrismTimerManager scheduled expiries | scheduled | ✅ | `Controller/Managers/PrismTimerManager.cs:20` | Already conforming — and it is exactly the 'at the right frame, seamlessly swap to the end-state prism' scheduling primitive the target architecture needs. Reuse it as the swap scheduler for every migrated path. |
| SkimFxRunner ship→prism stretch beam | per-frame CPU | ✅ | `Controller/ImpactEffects/EffectsSO/Helpers/SkimFxRunner.cs:35-93` | **Out of clock-law scope (Prompt 7 / C12, 2026-08-25).** Verified: writes only the beam particle transform (`:83`/`:85`), never a prism. The UniTask loop is vessel FX. Optional follow-up (not clock): one loop per skim contact + Instantiate/Destroy per contact instead of pooling. |
| Spindle evaporate fade (flora/fauna limb rods — prism-adjacent) | one-shot stamp | ✅ | `Controller/Environment/FloraAndFauna/Spindle.cs` (`StampDeathFade` / `StampEvaporate` / `StampCondense`) | ✅ SHIPPED 2026-08-25 (C11). Stamp `_DeathStartTime` (+ duration + direction) once; `PrismDeathClock` computes `_DeathAnimation`; `PrismTimerManager` settle. Same recipe as prism color; not on the prism entity prototype. |
| Fauna variant tuning spindle material swap + body prism retarget | one-shot | ✅ | `Controller/Environment/FloraAndFauna/Fauna.cs:353-368` | Already conforming (initial conditions at spawn). Under the GPU-grow migration, TargetScale retarget becomes part of the spawn stamp. |
| Flora/assembler spawn feeders (AssembledFlora, BranchingFlora, WallAssembler conversion) | one-shot | ✅ | `Controller/Environment/FloraAndFauna/AssembledFlora.cs:253-273` | Spawn-time writes are the conforming half; they inherit the GPU grow-in when the spawn pipeline migrates. The non-conforming halves are itemized separately (assembler steering). |
| PrismFactory team-color MPB stamp (spawn path detail) | one-shot | ✅ | `Controller/Prisms/PrismFactory.cs:312-334` | Already the target pattern (initial conditions loaded at pull). Ensure the entity path mirrors via PrismRenderService color sinks (it does — SetColors). |
| PaintingRunner toy-station transitions (prism-material geometry, not prisms) | per-frame CPU | ❌ | `Controller/Toys/PaintingRunner.cs:278-313` | Optional under the prism law but same recipe: stamp {_TransitionStartTime, from/to scale} and run the ease in-shader (the prism material already ships per-instance color properties; adding the clock scale would cover all toy geometry), or accept as UI-class animation if toys are explicitly out of sc… |
| Test/editor scaffolding (classify-only) | per-frame CPU | ✅ | `Controller/ECS/Rendering/PrismRenderStressTest.cs:238-286` | Exempt (test scaffolding; never ships in gameplay scenes). Keep the stress test as the regression harness FOR the migration: its 'movingFraction' mode measures exactly the per-frame-write cost the clock-material work eliminates. |

#### K. Completeness-critic additions

| Path | Cadence | Verdict | Where | Migration |
|---|---|---|---|---|
| GAP: SpawnableCord cord-wave prism mover (SeaweedFlora) | per-frame CPU | ❌ | `Controller/Environment/FloraAndFauna/SpawnableCord.cs:206-230 (Update: driven-vertex sine + energized-queue propagation, up to 300 vertex checks/frame)` | This is exactly the SpindleGraph precedent: bake the sway into a GPU clock material (per-instance _Phase/_Amplitude/_Axis stamped once at lay from the cord parameterization, TimeNode-driven sine in the shader). Colliders stay at rest pose (gameplay state = final state at start). |
| GAP: SpawnableFlower bespoke branch lay (AOEFlowerSpawner) | one-shot | ❌ | `Controller/Projectiles/SpawnableFlower.cs:101-119 (CreateBlock: raw Instantiate + ChangeTeam + TargetScale + Initialize — bypasses PrismTrailBuilder and pooling)` | Same recipe as the other environment lays: pool-pull via the PrismFactory channel (BoostRingBuilder.LayOne or PrismTrailBuilder.LayOne) with a bloom-clock material stamped with spawn timepoint + target scale + domain colors; collider enabled at final size on frame 0; scheduled swap to the rest-state… |
| GAP: SpawnableDartBoard ring lay | one-shot | ❌ | `Controller/Environment/MiniGameObjects/SpawnableDartBoard.cs:60-96 (per-ring Instantiate loop: ChangeTeam(Jade/Ruby alternation) + TargetScale + Initialize + WatchForReveal, bypasses PrismTrailBuilder.LayOne per its own comment)` | Identical to SpawnableFlower: route through the shared conforming lay primitive (pool pull + initial-conditions bloom material + end-state swap). The WatchForReveal load-gate integration already models 'snap to end state' — under the new architecture the gate simply stamps the material clock to its… |
| GAP: AstroLeague ball per-tick prism sweep (shield / unshield / eat) | per-frame CPU | ✅ | `Controller/Arcade/AstroLeague/AstroLeagueBall.cs:570-640 (ProcessPrismInteractions: PrismSpatialIndex.QuerySphere sweep over the segment travelled each physics tick, on EVERY peer)` | No change to the ball itself — gameplay state already goes final immediately. The load it generates migrates for free once shield engage/disengage becomes a material-clock swap: ActivateShield = pool-swap (or mesh+material override) to a shielded prism whose engage-bloom clock starts at the stamp; D… |
| GAP: AstroLeague arena edge lining lay + field-reset devastate sweeps | one-shot | ✅ | `Controller/Arcade/AstroLeague/AstroLeagueArena.cs:149-220 (RebuildEdgeLining: super-shielded Blue lining laid per peer via BoostRingBuilder.LayOne on the PrismFactory channel)` | Lay side: inherits the BoostRingBuilder migration (pool-pull, full-size collider frame 0 — already the law's collider model — bloom on the material clock). |
| GAP: NudgeShard cytoplasm steal trigger | one-shot | ✅ | `Controller/Environment/Cytoplasm/NudgeShard.cs:28-47 (OnTriggerEnter: Squirrel vessel → foreach prism in Prisms: prism.Steal(player, domain))` | Nothing to change here — one-shot state write. It conforms fully once the repaint it triggers becomes a color-transition clock material (stamp old+new domain color pairs + transition start time, GPU lerps, swap to the flat end-state material on the scheduled tick). |
| GAP: SquirrelTubeActionExecutor — tube lay trigger + pool-return pop-out teardown | one-shot | ❌ | `Controller/Vessel/R_VesselActions/Executors/SquirrelTubeActionExecutor.cs:141-151 (SpawnTubeAsync: rings-per-frame UniTask loop into BoostRingBuilder.LayRing — Boost pool, danger kind)` | Lay inherits the BoostRingBuilder migration. Teardown: swap each tube prism to a pooled fade/suction prism (SuctionGraph-style clock material stamped with start time + sink), disable the collider immediately (gameplay to final state at start), schedule one callback (PrismTimerManager) to pool-return… |
| GAP-DETAIL: ShapeDrawingManager captured-trail shrink bypasses the render bridge (+ pool-detach and event-driv… | per-frame CPU | ✅ deletion | `Controller/Environment/MiniGameObjects/ShapeDrawingManager.cs` (DELETED, C15 2026-08-25 — `ShrinkPrismsIntoShape` was per-frame `transform.position` + `localScale` Lerp, no `SyncRenderTransform` / `NotifyPositionChanged`) | ✅ resolved by deletion (C15). Same ruling as the inventory row: unreachable; migrating would ship an untested clock path. |
| GAP-MINOR: HealthPrism Explode/Implode overrides + effect-SO trigger mouths not enumerated | one-shot | ✅ | `Controller/Environment/HealthPrism.cs:73-98 (Explode/Implode overrides: spindle + LifeForm bookkeeping wrapped around base — one-shot, conforming)` | No behavioral change. Migration caveat: the end-state-swap primitive must dispatch through the prism's virtual Explode/Implode (or replicate HealthPrism's unhook-before/notify-after ordering) so lifeform bookkeeping and the LifeFormCrystal drop guarantee survive the swap. |
<!-- AUDIT_TABLE_END -->

### 3.8 Latent bugs & findings surfaced by the sweep

Fix these DURING the migration (most disappear by construction under stamp+clock):

1. **Cell swap suction is invisible on the instanced path** — `Cell.RequestCellSwap`'s
   1.1 s retiring-world suction scaled a root transform but never synced child prisms'
   companion entities (zero `PrismRenderService`/`NotifyPositionChanged` references in
   `Cell.cs`), so entity-rendered prisms stood at full size then vanished at the drain.
   **Closed 2026-08-25 (C9 / Prompt 4):** prisms GPU-converge on the cell centre via
   `Prism.StampSuctionToward` (`PrismSuctionConverge` on both live graphs). The root
   `localScale` wait is **kept for non-prism riders** (membrane / nucleus / cytoplasm /
   lifeform spindles) — one write/frame on one transform, not the C9 inventory item.
   (C8 shipped the Wanderway recycle on grow-clock re-stamps + `HideForTransport` —
   `Microscene.AnimateScaleAsync` was deleted; do not re-migrate the conveyor.)
2. **Rogue color writers are blind on the instanced path**: `ClearPrisms`' per-physics-tick
   `_Alpha` MPB fade, `MaterialBlendUtility`'s `_Color`/`_EmissionColor` coroutine blends
   (also the wrong property names for the prism shader), and bare `sharedMaterial` swaps
   without `SyncRenderMaterial` in `VesselPrismController`/`TrailViewer` — all write the
   disabled MeshRenderer.
3. **AOE double-growers**: `AOERadialBlocks.GrowToScale` + `AOEDangerHemisphereBlocks.GrowToScale`
   run bespoke per-frame scale loops RACING `PrismScaleManager` on the same prisms, without
   `SyncRenderTransform`/`RefreshVolumeCache` — their writes never reach the screen between
   manager steps on the instanced path. Also: `growthRate` FIELD writes there are dead on
   pooled prisms (`SetGrowthRate` exists for this), and `AOEDangerHemisphereBlocks` uses
   `renderer.material` (banned clone).
4. **Stellated shield idles a per-prism `Update()` forever** — `PrismOctahedronShield`
   was migrated to the central `PrismOctahedronShieldManager` ticker (registered only
   while morphing) but `PrismStellatedOctahedronShield` still self-ticks; a super-shielded
   track carries thousands of standing early-return Updates. Cheapest interim fix in the
   area even before the GPU migration.
5. **`FireTrailBlockActionExecutor`** bypasses pooling, moves its projectile prism per
   frame, and `Destroy()`-timers it — a clock-law violation AND an imposed-despawn
   ecosystem-law violation.
6. **`PrismImplosion` wall-clock watchdog** — ✅ DONE 2026-08-25 (C12 / Prompt 7):
   per-instance `Update()` retired; armed from `OnEnable` via `PrismTimerManager`,
   re-armed after stamp (which cancels prior schedules), cancelled on complete/disable.
   Deliberately does **not** gate on `IsActive` (covers pool re-activation where
   `StartImplosion` never runs).
7. **Orphans**: `TrailBlockBufferManager` — confirmed unreferenced, DELETED
   2026-08-01. `TrailViewer` — the sweep's "no references" claim was WRONG:
   `Urchin.prefab` carried it (GUID check). Component excised from the prefab by
   fileID + file DELETED (D2, 2026-08-02).
8. **Live producer (2026-08-09)**: `PrismType.Grow` / `PrismImplosion.StartGrow` —
   the Sparrow turret's `ReverseSuction` visual
   (`FullAutoBlockShootActionExecutor.cs:476`, dispatched via `PrismFactory.SpawnGrow`
   at `:198` → `:448`). The pooled `PrismImplosion` path is therefore a gameplay
   consumer for reverse suction as well as fauna implosion — D4 cannot assume Grow is
   unreachable.
9. **Spindles** (flora/fauna limb rods — prism-adjacent, same law family): ✅ SHIPPED
   2026-08-25 (C11). Per-frame MPB `_DeathAnimation` fade migrated to `PrismDeathClock`
   on SpindleGraph / AnimatedSpindleGraph. Ordered wither is per-spindle StartTime
   offsets. SRP Batcher still excluded DURING the fade; recovered after settle.
10. **✅ FIXED 2026-08-02 — the shield engage-morph ate the grow stamp of every
    shielded environment prism** (the C13 live repro: `[PrismClock] STRICT MODE: no
    companion render entity to stamp (grow:SpawnablePrism (Clone))`). Two independent
    defects compounded, both now closed — see §4.5:
    - `Prism.ApplyRenderPath` only created the companion entity on the frame it wanted
      to SHOW the prism, and refused while `_exoticVisualActive`. A shield `Engage()`
      runs a 0.35 s per-face bloom, but `CreateBlockCoroutine` reveals the prism after
      `waitTime` = 0.1 s (**one frame** under the load gate) — so the reveal landed
      *inside* the exotic window, `EnsureRenderEntity` was skipped, and the ONE-SHOT
      grow stamp had no target. Deterministic, not a race.
    - Nothing suppressed the morph at spawn. Every `ShieldedSpawnablePrism`
      (`prismProperties.IsShielded` baked true → `Prism.Initialize` calls
      `ActivateShield()`) and every environment prism carrying `PrismKind.Shielded` /
      `SuperShielded` via `PrismKinds.Apply` (Yggdra, Orrery, Zephyr, Caldera, Geode,
      Atlantis, the Wanderway conveyor's palette) hit it — i.e. the SkimRace track and
      the freestyle six.
    Collateral now gone with it: those prisms drew from the un-batched GameObject
    MeshRenderer for the whole morph, each registered with
    `PrismOctahedronShieldManager` and rebuilt a per-prism morph mesh **every frame**
    during the heaviest frames of an arena build, and each fired a `ShieldActivate`
    SFX at lay time.
11. **`ShapeDrawingManager` shrink-to-outline** — ✅ CLOSED 2026-08-25 (C15 /
    Prompt 15) **by deletion**. Flagged here with **no §5 row**, which is why
    every sweep missed it. `ShrinkPrismsIntoShape` snapped `localScale` then
    per-frame `Lerp`d `transform.position` and `transform.localScale` — no
    `SyncRenderTransform` / `NotifyPositionChanged`. GUID
    `d375b1129a0a4e29b505296c9e510bdc` lived only on its own `.meta` after
    `MinigameFreestyle.unity` was removed. Exclusive dependents deleted with
    it (`ShapeDrawingCrystalManager`, `EndShapeDetailHUD`, `ShapeScoreDisplay`,
    `ShapeScoreData`). SOAP event assets `EventOnShapeGameModeStarted` /
    `EventOnShapePrismReturnToPool` are kept; their `EventListenerNoParam`
    listeners on 8 prism prefabs were **stripped 2026-09** (they were only ever
    raised by the deleted manager, and every prism instantiate paid to
    serialize their UnityEvent lists — `Docs/archive/PERFORMANCE_LOG_2026.md` §0.11.6),
    superseding the earlier "do not strip" note, which was a scope boundary
    rather than a functional rule. Do not reintroduce as a clock migration of
    unreachable code.

**Verified clean (no prism update path — do not re-audit)**: Rewind system, warp/flow
fields, `SkimmerAlignPrismEffectSO` (reads prisms, writes the vessel), network sync
(prisms are per-peer local), PhotoBooth/Recording tools, mines, cell phase transitions
(no recolor), DOTween (zero prism usage — all UI), Animator/Animation components on
prism prefabs (none).

---

## 4. Target architecture

### 4.1 Shader side

Four Shader Graphs own the prism look today (audit lens I):

- **`BlockGraph`** — ALL live-prism rest states (normal opaque, shielded ×2,
  super-shielded ×2, danger ×2, cloak). Static — no Time node. Its vertex stage
  already runs `SpreadSubGraph` (object-scale-compensated normal offset), so a
  clock scale multiplier slots in cleanly.
- **`ExplodingBlockGraph`** — explosion VFX pool AND (quirk) the transparent live
  prism (`TransparentPrismMaterial` rests at `_ExplosionAmount = 0`).
- **`SuctionGraph`** — implosion/growth VFX pool.
- **`UnstablePrismGraph`** — overcharge flicker: **the existing GPU-clock precedent**
  (Time → Sine → Voronoi, runs with ZERO CPU updates). The law asks every animated
  state to work the way this one already does.

(Plus a legacy hand-HLSL family — `SpreadFresnelShader`/`TriangleFresnelShader`, 14
materials on old trail prefabs — and a dead stub `BlockMaterials/PrismShader.shader`.)

Each animated graph gains clock inputs, all **Hybrid Per Instance**
(`hlslDeclarationOverride: 3` — the §7 recipe in `Docs/PRISM_ECS_MIGRATION.md`):

| Graph | New per-instance properties | Behavior |
|---|---|---|
| `BlockGraph` | `_GrowStartTime`, `_GrowRate` (k), `_GrowStartFrac` (scale fraction at t₀); `_ColorStartTime`, `_ColorDuration`, `_StartBrightColor`, `_StartDarkColor`, `_StartSpread` | Vertex: scale factor `s(t) = 1 − (1−s₀)·exp(−k·(t−t₀))` about the prism origin (the entity's `LocalToWorld` is at FINAL scale from the start). Fragment: colors = `lerp(start, material's authored values, smoothstep((t−t₀)/dur))` — **the target is the bound material's authored colors, so no `_Target*` properties are needed** and the settle swap is just `SetMaterial` (already one-shot). Authored defaults (`_GrowStartFrac = 1`, `_ColorDuration = 0`) make every existing material render the settled end state unstamped. |
| `ExplodingBlockGraph` | `_ExplodeStartTime`, `_ExplodeSpeed`, `_ExplodeDuration` (the flight velocity is the graph's existing world-space `_Velocity` — ONE stamped vector shared with the shatter-spin axis chain) + the grow trio and color five, because transparent LIVE prisms rest on this graph: they bloom via the same `PrismGrowScale` cluster and fade colors via the same `PrismColorLerp` cluster as BlockGraph (bright/dark intercepted at the Prism Sub Graph feeds, spread at the explosion spread-chain Add) | Vertex: object-space offset computed **on the GPU inside `PrismExplosionClock`** as `mul((float3x3)GetWorldToObjectMatrix(), _Velocity·(t−t₀))` — a raw, unnormalized inverse-model multiply. **Never Shader Graph's Direction-mode Transform node**: it emits `TransformWorldToObjectDir`, which NORMALIZES — magnitude destroyed, direction re-skewed by the prism's non-uniform scale (the wrong-vector bug). No CPU-side matrix math on the animation path. `amount = _ExplodeSpeed·(t−t₀)`; `opacity = 1 − (t−t₀)/_ExplodeDuration`. Entity transform never moves after the stamp; **`RenderBounds` are reset to the mesh then expanded at stamp time to cover the whole flight envelope** (`ResetBoundsToMesh` + `ExpandBoundsForClockAnimation` — bounds are the one CPU-side consumer, because frustum culling itself runs on the CPU; without this, debris culls against the unexploded box). Defaults render the rest state (the transparent-prism quirk keeps working unstamped). |
| `SuctionGraph` | `_SuctionStartTime`, `_SuctionDuration`, `_SuctionDirection` (grow=−1 / implode=+1), `_GrowDelay` (keeps `_Location`) | `progress(t)` computed in-shader; `_Location` stamped once (moving-target exception per §1 if retained). |

Implementation constraints (verified by the capability audit):

- New `[MaterialProperty]` structs must be added to the **prototype archetypes** in
  `PrismRenderService.GetPrototype` so every stamp stays non-structural
  `SetComponentData` — `AddComponentData` on a live entity is a per-prism structural
  change, the exact cost the prototype pattern kills. Fold the clock params into the
  three EXISTING override sets (Prism / Explosion / Implosion).
- float/float4 sizes are safe; float3 works today (`_Spread`/`_Velocity`/`_Location`)
  but `PRISM_ECS_MIGRATION.md` §7 documents the size-mismatch fallback to float4.
- Instanced rendering is ON in the shipped config
  (`Assets/Resources/PrismRenderConfig.asset`, `useInstancedRendering: 1`); per-instance
  values live in Entities Graphics' persistent GPU buffer — a stamp is genuinely
  write-once.
- **The clock path rides the instanced renderer, with NO fallback (strict mode)**: a
  prism without a usable companion entity (no ECS world / tool scenes / pre-first-show
  / exotic-morph windows) gets its one-shot gameplay-final state and NO visual
  transition — silent where that is a normal transient (fresh spawn paint, morph
  overlay windows), screaming via `PrismClockDiagnostics.WarnNoRenderEntity` where the
  render path is genuinely down. There are no MaterialPropertyBlock twins and no CPU
  animation tier; the former managers are DELETED (tracker D2, 2026-08-02). **One exception
  (2026-10-15, §4.11): on a device where Entities Graphics cannot run at all (no compute — a
  WebGL2 browser), the same one-shot stamps go to the prism's property block.**
- Currently NON-instanced properties that must not be driven per-instance without
  flipping the flag first: `_SqrDistance`, `_Alpha` (BlockGraph),
  `_ExplosiveRotation`/`_ExplosiveSpead` (ExplodingBlockGraph), `_Move` (SuctionGraph),
  and ALL of UnstablePrismGraph.
- **Minting a BlockGraph material at runtime: CLONE a shipped one, never
  `new Material(Shader.Find("Shader Graphs/BlockGraph"))`.** A Shader Graph property's
  authored DEFAULT is not the value the shipped material carries, and here the gap is
  fatal rather than cosmetic: `_Alpha` defaults to **0** while `PrismMaterial.mat` sets
  **1** alongside `_AlphaClip: 1` / `_AlphaToMask: 1` and the `_ALPHATEST_ON` keyword —
  so a bare mint is a correctly-tinted prism that **alpha-clips to nothing**. `new
  Material(template)` carries every render-state property *and* the shader keywords
  across; a synthesised material has to restate them and can only restate the ones the
  author happened to know about. Two runtime minters exist: `ToyFactory.PrismShaderMaterial`
  (switch rings, prefers a `BaseMaterialSet.BlockMaterial` clone and restates `_Alpha`,
  `_AlphaClip`, `_ALPHATEST_ON`, `_Spread`, `_GrowStartFrac` when it cannot) and
  `AstroLeagueBall` (sets `_Spread` only — **latent**, see
  `Docs/ToySystem/BACKLOG.md` § "The Domain Changer is a switch").

### 4.2 CPU side

- **Stamp APIs** on `PrismRenderService` (one `SetComponentData` bundle each):
  `StampGrow(handle, t0, rate, startFrac)`, `StampColorTransition(handle, t0, dur, startBright, startDark, startSpread)`,
  `StampExplosion(...)`, `StampSuction(...)` — plus MPB twins for the legacy path.
- **Analytic end times** computed at stamp: growth `t_end = t0 + ln(Δ₀/ε)/k`; color
  `t_end = t0 + dur`; etc.
- **`PrismAnimationScheduler`** — `PrismTimerManager` generalized to schedule the end
  swap (settle material/mesh, clear overrides, completion callbacks such as
  `ExecuteOnScaleComplete`'s shield/largest checks) at `t_end`.
- **Interruption = re-stamp**: the current visual value is analytic
  (`f(clock, stamp)`), so retargeting mid-flight computes the value on demand for the
  new stamp's start conditions. No per-frame "current color" tracking
  (`CurrentBrightColor` et al. become computed properties).
- **Gameplay finality at stamp**: collider enabled at authored size on `Initialize`;
  volume/`CachedVolume`/spatial shell stamped final; `IsGrowing`/`IsSettledForReveal`
  become clock predicates; `HoldColliderAtFullSize` deleted. `PrismScaleAnimator.
  ExecuteOnScaleComplete` (volume SOAP raise + IsLargest shield engage) moves to the
  stamp — `UpdateVolume` already computes from `TargetScale`, so it is start-safe
  verbatim. **PhaseThresholds re-baselined ✅ 2026-08-02** against volume-final-at-spawn
  (six freestyle configs re-authored from measured baselines — `Docs/ECOSYSTEM.md` §18,
  `PRISM_CLOCK_WIRING_CHECKLIST.md` Phase 6). New cells still need the measuring tool;
  the migration-wide re-baseline is done.
- **Three whole compensation subsystems existed ONLY to patch CPU-clocked grow-in**:
  `HoldColliderAtFullSize` ✅ DELETED 2026-08-25 (Prompt 7 — BoostRingBuilder applies all
  kinds at lay; transform final at stamp), the arena-ready gate's force-settle sweep ✅
  rewritten 2026-08-25 (waits on `AnalyticGrowSettleTime` / `IsSettledForReveal`; no
  `CompleteGrowthImmediately` snaps), and the `CreateBlockCoroutine` waitTime window —
  **kept** until trail/env lays claim-before-spawn (`TryReserve` is growth-only today).
  Creation-budget spin is scheduling, not animation.
- **The shipped structural template**: `SetupDestruction` + pooled VFX twin is
  already exactly the law's shape — gameplay state one-shot final at frame 0, a
  pooled effect prism seeded with initial conditions, swap at completion. Cite it;
  copy it.
- **Retirements when migration completes**: `PrismScaleManager`,
  `MaterialStateManager`, `PrismEffectsManager`'s per-frame passes,
  `AdaptiveAnimationManager`'s frame-skip machinery for these paths, and the
  `MAX_ACTIVE_EFFECTS`/64-per-frame VFX caps (they exist purely to bound the
  per-frame CPU apply; the 64/frame skip is itself a continuity-law breach under
  burst load that the migration removes).

### 4.3 Pools

"The right prism from the right pool" = the pool hands out instances whose material
already accepts the stamp: prism pools keyed by prefab as today, with the material
chosen at stamp time from the theme set (domain × state × opacity) exactly as now —
the difference is that the material choice + override stamp happen ONCE, at
touchpoint 1, never per frame. Effect pools (explosion/implosion) likewise: the
pulled instance's material is the animated graph; the stamp is its initial
conditions; `OnEffectComplete` (the scheduled end) returns it to the pool.

Audit findings to fix here: pools are keyed by prism TYPE only (one
`InteractivePrismPoolManager` per vessel type + Interactive + the Boost pool) —
"right material from the right pool" is currently true only when a pooled prism is
reused into the same domain (`ChangeTeam` no-ops); every cross-domain reuse runs the
0.8 s CPU repaint today. Under the law that repaint becomes a stamped clock lerp
(or an instant swap where no transition is wanted — spawn-paint of a *vessel-pooled*
reuse is a recolor of existing mass). Environment lays are the opposite case:
`PrismTrailBuilder.LayOne` used to raw-`Instantiate` a prefab whose MeshRenderer
already wore the **final domain material**, so `ChangeTeam(Blue→Jade)` stamped a
Jade→Jade no-op and the spawn repaint never played. C13b (2026-08-25) pulls from
`EnvironmentPrismPool`, **snaps Blue** (`ResetToNeutralForReuse` +
`BindMaterialsImmediate`), then `ChangeTeam` clock-lerps Blue→domain. Do **not**
restore "final domain material from frame 0" on this path — that is the bug the
row exists to kill. The pool is unbounded and never wires `OnReturnToPool`
(a `maxSize` overflow Destroy is an ecology-law breach; the trail discriminator
would vacuum Wanderway).

---

### 4.4 Phase A infrastructure + in-editor wiring protocol

Shipped 2026-07-31; **made STRICT (always-on, no toggle, no fallback) 2026-08-01 at
the prompter's direction.** `ClockAnimationEnabled` is constant `true`; the former
`UseClockAnimation` opt-in was removed. The pieces:

- **`Assets/_Graphics/Materials/Graphs/PrismClockAnimation.hlsl`** — the four Custom
  Function bodies: `PrismGrowScale`, `PrismColorLerp`, `PrismExplosionClock`,
  `PrismSuctionClock`. Every function treats rate/duration ≤ 0 as "unstamped" and
  returns the settled end state or the legacy CPU-fed parameter, so wiring the graphs
  changes nothing until a stamp arrives.
- **`PrismRenderProperties.cs`** — the 15 clock override structs (Prism / Explosion /
  Implosion sets), added to the **prototype archetypes** in
  `PrismRenderService.GetPrototype` when the toggle is on (stamps stay non-structural).
- **`PrismRenderService`** — `ClockAnimationEnabled` (+ `SetClockAnimationOverride`
  A/B hook, clears the prototype cache), and the touchpoint-1 stamp APIs:
  `StampGrow`, `StampColorTransition`, `StampExplosionClock`, `StampSuctionClock`,
  `ClearPrismStamps`. All return false when dark → callers keep the legacy path.
- **`PrismClock`** (`_Scripts/Utility/`) — the single clock: stamps read `Now`
  (`Time.time`) and a hidden publisher writes the same value to the `_PrismClock`
  global uniform every frame (the graphs' Clock input — never the Time node),
  plus `SettledPast` for behind-the-veil instant settling.
- **`PrismTimerManager.ScheduleAction` / `CancelScheduledActions`** — the generalized
  touchpoint-3 scheduler (a min-heap on the end time; one delegate per animation event, or a cached static one).
- No MPB stamp twins, by decision (§4.1): the clock path rides the instanced
  renderer; GameObject-fallback prisms keep the legacy CPU managers until those
  retire.

**Phase B1/B2 call sites (LIVE — strict, the only path):**

- **Grow-in (B1)** — `PrismScaleAnimator` stamps instead of engaging
  `PrismScaleManager` when the clock path is live: transform/entity matrix/volume go
  FINAL at the stamp, completion side effects (`ExecuteOnScaleComplete`: volume SOAP
  delta + IsLargest shield) run at the START, settledness is the analytic
  `t₀ + ln(d₀/ε)/k` clock predicate (`IsVisuallyGrowing` / `IsVisuallySettled`, read
  by `Prism.IsGrowing` / `IsSettledForReveal`), retargets re-stamp from the
  analytically-current per-axis fraction (shrinks included — fractions above 1
  converge down), and `CompleteGrowthImmediately` becomes a stamp rewrite into
  `PrismClock.SettledPast`. Pre-creation growth requests defer to the
  creation-complete stamp — a **known visual delta**: prisms bloom from zero at
  reveal instead of inheriting the legacy 0.6 s invisible head start (more
  continuity-law-correct, slightly later apparent growth). Created/delta SOAP volume
  accounting is preserved exactly (the created event captures its volume before the
  stamp mutates it).
- **Explosion/implosion (B3)** — `PrismExplosion.TriggerExplosion` stamps
  `{t₀, speed, MaxDuration, velocity, velocityOS}` and shows the entity immediately
  (the stamp IS the correct initial state — no unanimated-mesh flash to hide); the
  entity transform holds the initial pose forever; ONE scheduled `OnEffectComplete`
  returns it to the pool. Two playtest-found fixes are part of the contract:
  the world→object conversion of the flight velocity happens **on the GPU inside
  `PrismExplosionClock`** as a raw `(float3x3)GetWorldToObjectMatrix()` multiply —
  never Shader Graph's Direction-mode Transform node, whose
  `TransformWorldToObjectDir` NORMALIZES (magnitude destroyed, direction re-skewed
  by non-uniform scale — the wrong-vector bug); the CPU stamps ONE world-space
  `_Velocity` shared by the flight offset and the shatter-spin axis chain. And
  `RenderBounds` are **reset to the mesh then expanded to the full flight envelope**
  at the stamp (`ResetBoundsToMesh` + `ExpandBoundsForClockAnimation` — bounds are
  the one legitimate CPU-side computation, because frustum culling runs on the CPU;
  the entity matrix never moves, so unexpanded bounds frustum-cull the debris
  against the unexploded box; reset-before-expand keeps pooled reuse from
  compounding). `PrismImplosion.StartImplosion/StartGrow` stamp `{t₀, duration, ±direction,
  growDelay, location}`; the **moving convergence target stays live** as the §1
  documented exception — `PrismEffectsManager.clockConvergenceTracking` refreshes
  `_Location` only (one float3 per frame per implosion, self-dropping when the target
  dies; the suction then freezes at the last stamped point while the GPU finishes the
  animation). Suction bounds get the same envelope treatment as explosions:
  `ResetBoundsToMesh` + `EncapsulateBoundsPoint` (mesh ∪ convergence point) at the
  stamp, and the location refresh re-encapsulates a wandering sink — a no-op while
  the point stays inside the envelope, so the per-frame cost stays read-mostly.
  Pool return / re-trigger cancels the scheduled completion and retires
  the stamp (`ClearExplosionClockStamp`/`ClearSuctionClockStamp`) so a legacy-path
  reuse of the same entity can never replay a stale clock animation.
- **Batched pure-entity debris (B3 mass-death carrier, 2026-08-02)** — prism-death
  explosion VFX no longer check out a pooled GameObject at all: `PrismFactory.
  SpawnExplosion` routes to **`PrismDebris`**, which queues each death and, once per
  frame at LateUpdate, spawns the whole burst via `PrismRenderService.
  SpawnExplosionDebrisBatch` — ONE `em.Instantiate(prototype, N)`, ONE batched
  `DisableRendering` strip, per-entity `SetComponentData` stamps (pose, colors,
  explode clock, flight-envelope `RenderBounds`), all at **full `DefaultDuration`**
  (no pressure shortening — a live entity effect costs zero per-frame CPU).
  Retirement is a flat time-ordered sweep (`PrismDebris.Sweep`) ending in ONE
  batched `DestroyEntity` — never a per-effect timer entry. Why: profiled on a 30³
  lattice with throttles lifted, 2,408 deaths in one frame were 2,408 pool misses
  and `PrismExplosion.OnDisable` alone cost **1,863 ms** (its `EnabledInstances`
  `List.Remove` was an O(n) scan; now O(1) swap-remove for the surviving pooled
  uses). The pooled `PrismExplosion` path remains ONLY as the fallback when the
  render service is off (and for implosions — their batch port is the Prompt 9
  remainder). Clamp semantics (`minSpeed`/`maxSpeed`/`DebrisSpeedLimit` override)
  are read off the pool prefab so both carriers ship identical debris.
- **Color/state transitions (B2)** — `MaterialPropertyAnimator.UpdateMaterial` binds
  the END-STATE material immediately (its authored values are the lerp targets),
  stamps `{t₀, duration, start colors}` (start = analytic current of any in-flight
  clock transition, else the outgoing material's colors), and schedules ONE settle
  via `PrismTimerManager.ScheduleAction` (clears the stamp — invisible, since at
  t ≥ end the shader already equals the bound material — then fires the caller's
  completion). Every feeder (`SetInitialTeam`, `Steal`/`ChangeTeam`, `MakeDangerous`,
  shield repaints) rides this with zero caller changes. Exotic handoffs pin the
  analytic current colors (`FlushDisplayedColorsToRenderer`); pool return cancels the
  scheduled settle and clears stamps.

**In-editor wiring (REQUIRED for correct visuals — until it lands, every prism
spawn/transition/effect snaps and logs; do all three graphs):**

1. **BlockGraph** — add properties with these EXACT reference names, all marked
   **Hybrid Per Instance** (Node Settings ▸ Shader Declaration; verify
   `hlslDeclarationOverride: 3` lands in the file — the `PRISM_ECS_MIGRATION.md` §7
   recipe): `_GrowStartTime` Float 0 · `_GrowRate` Float 0 · `_GrowStartFrac` Vector3
   (1,1,1) · `_ColorStartTime` Float 0 · `_ColorDuration` Float 0 · `_StartBrightColor`
   Color (1,1,1,1) · `_StartDarkColor` Color (1,1,1,1) · `_StartSpread` Vector3 (0,0,0).
   (`_GrowStartFrac` is **Vector3 (1,1,1)** — per-axis start fraction, so anisotropic
   `Grow()` retargets stay continuous.)
   Vertex stage: Custom Function node (Source = `PrismClockAnimation.hlsl`, Name =
   `PrismGrowScale`, Clock ← the **`_PrismClock` property node** — the unexposed
   global the publisher drives; NEVER the Time node) → multiply the object-space
   vertex position componentwise by the `Scale` (Vector3) output, upstream of the
   existing `SpreadSubGraph` offset.
   Fragment: Custom Function `PrismColorLerp` with `Target*` inputs fed by the
   existing `_BrightColor` / `_DarkColor` / `_Spread` property nodes; route its
   outputs everywhere those properties fed before.
2. **ExplodingBlockGraph** — add `_ExplodeStartTime` / `_ExplodeSpeed` /
   `_ExplodeDuration` (Float 0, Hybrid Per Instance). Custom Function
   `PrismExplosionClock` with `Velocity` ← the existing world-space `_Velocity`
   property (the same node feeding the shatter-spin chain — ONE stamped vector),
   `LegacyAmount` ← `_ExplosionAmount` property and `LegacyOpacity` ← `_Opacity`
   property; its `Amount`/`Opacity` outputs replace the direct property uses;
   `ObjectOffset` **adds directly to the object-space vertex position**. The
   world→object conversion lives INSIDE the HLSL function (raw
   `(float3x3)GetWorldToObjectMatrix()` multiply, unnormalized) — **never a
   Direction-mode Transform node**, whose `TransformWorldToObjectDir` normalizes
   and skews the vector under non-uniform prism scale. The stamp site also
   resets + expands `RenderBounds` to the flight envelope
   (`PrismRenderService.ResetBoundsToMesh` / `ExpandBoundsForClockAnimation`).
3. **SuctionGraph** — add `_SuctionStartTime` / `_SuctionDuration` /
   `_SuctionGrowDelay` (Float 0) and `_SuctionDirection` (Float 1), Hybrid Per
   Instance. Custom Function `PrismSuctionClock` with `LegacyState` ← `_State`
   property; its `State` output replaces the `_State` uses.
4. Save/reimport. There is nothing to enable — the clock path is always on.

**Fail-loud wiring diagnostics (STRICT MODE — no fallback):** every stamp site
checks whether the material actually being bound declares its clock property
(`HasProperty(_GrowStartTime / _ColorStartTime / _ExplodeStartTime /
_SuctionStartTime)`) and whether a companion entity exists to stamp. Neither check
gates behavior — there is nothing to fall back to. They exist to SCREAM
(`PrismClockDiagnostics.WarnUnwiredMaterial` / `WarnNoRenderEntity`, once per
offender) with the exact graph, property name, and doc reference, while the visual
snaps to its end state. Graphs can still be wired **one at a time** — each material
family goes smooth the moment its graph reimports (BlockGraph's grow trio first:
trail/ring/gyroid growth), and the errors enumerate exactly what remains. Note the
transparent-prism quirk: transparent live prisms rest on ExplodingBlockGraph, so
their grow bloom and color fades need the grow trio + color five (and the
`PrismGrowScale` / `PrismColorLerp` clusters) added there too — both are wired
in-branch — or they snap (loudly) while opaque prisms animate.

**Verification protocol (strict mode):**

- BEFORE wiring: every prism spawn/steal/danger/shield transition and every
  explosion/implosion SNAPS to its end state, and the console carries one
  `[PrismClock] STRICT MODE` error per unwired material naming the missing property.
  That is the expected pre-wiring state, not a regression.
- AFTER wiring each graph: its material family animates GPU-smooth (per-vertex,
  per-frame, regardless of CPU load) and its errors disappear. All three graphs
  wired = console clean.
- If something still snaps or looks chunky after wiring, the diagnostics say exactly
  which material/property is wrong (exact reference name + Hybrid Per Instance flag
  are the usual culprits).
- Colliders: a just-laid ring must collide at full size from the frame the collider
  enables, while the visual is still blooming.
- Hitstop/pause: prism animations freeze with `Time.timeScale` (the clock is scaled
  time) — expected and desired.

### 4.5 Two corollaries of "the stamp is one-shot" (shipped 2026-08-02)

A stamp is not retried and not polled: it writes initial conditions at ONE instant and
the GPU runs the rest. Everything upstream of that instant is therefore load-bearing,
and §3.8 #10 is what happens when it isn't. Two rules now hold the line.

**(a) Companion-entity EXISTENCE is independent of which path DRAWS.**
`Prism.ApplyRenderPath` used to create the entity only when it was about to *show* the
prism, and never while `_exoticVisualActive` (the shield morph's per-prism geometry
owns the GameObject renderer). Creation and visibility are now separate concerns: the
entity is created as soon as the prism is renderable at all, hidden if something else
is drawing, and queued visible when the instanced path takes over. Consequences to
respect when adding any future exotic visual:

- `Prism.EffectiveRenderMesh()` is the single definition of a prism's *batchable*
  geometry — settled shield override, else the live mesh, else `_authoredMesh` (cached
  at `Awake`). **Never register `meshFilter.sharedMesh` while an exotic visual is
  animating**: that is transient per-prism morph geometry, and registering it mints a
  unique `BatchMeshID` per prism (a draw-call storm plus a registration leak).
- `Prism.SyncRenderMesh()` is the only writer of the entity's mesh (cached, so the
  no-change case is free) and runs whenever the instanced path re-engages — which also
  closes the case where a shield disengages without ever having set an override, so
  `ClearRenderMeshOverride` had nothing to push.
- Every clock stamp site gets ONE self-heal: `Prism.TryEnsureRenderEntityForStamp()`
  before the strict-mode scream (`PrismScaleAnimator.StampClockGrowth` does this).
  When it still fails, `Prism.DescribeRenderEntityState()` names the exact gate — the
  diagnostics report a *fact*, not the old list of suspects.

**(b) Creation-time state is not a transition — the birth rule.**
`PrismStateManager.IsBirthTransition` (`!prism.IsCreationComplete`) makes a shield
engaged/disengaged during a prism's creation SNAP: no per-face bloom, no shatter
overlay, no state SFX. This is the continuity law applied correctly, not an exemption
from it — the prism has never been on screen, and the grow-in bloom that follows *is*
its transition into existence. It is the same reading `MaterialPropertyAnimator`
already applies to spawn-paint ("a creation, not a recolor"). `ApplyShieldedPose` /
`ApplyUnshieldedPose` correspondingly stop force-enabling the BoxCollider during that
window (`Prism.Initialize` deliberately holds it off until reveal; the non-instant path
already respected this via `KeepGameplayColliderDuringMorph`).

A shield engaged **later**, on live mass — a skim, a steal, an ability — still blooms
its faces exactly as before. `SegmentSpawner.SuperShieldSpawnedPrisms`, which pokes the
shield component directly rather than going through `PrismStateManager`, honours the
same rule explicitly.

**Corollary: a recycled prism re-themes AFTER `Initialize`, never before.** The birth window
opens when `Initialize` clears `IsCreationComplete`. A prism re-posed from the pool is still
`IsCreationComplete` from its previous life until then, so a kind wipe run before `Initialize`
is a live disengage: shatter debris and a `ShieldDeactivate` SFX on every recycled shielded
prism. `Microscene.RearrangeIntoAsync` (the Wanderway conveyor) calls `PrismKinds.Retheme`
once, after `Initialize` (2026-10-26, salvaged from `claude/prism-clock-followup-prompts-two-mhvad9`).

### 4.6 The batched pure-entity debris carrier (both death visuals, shipped 2026-08-02/04)

The clock law says an effect's animation is a stamp plus a scheduled end. It does not
say the *carrier* of that stamp has to be a GameObject — and once the animation stopped
costing per-frame CPU, the carrier was the entire remaining cost. A pooled effect
charges `Instantiate`-or-pool-miss, `OnEnable`/`OnDisable` registry churn, a Transform,
a per-effect `PrismTimerManager` entry, and (for implosions) a per-instance MonoBehaviour
`Update` watchdog — all to hold **one pose and one clock stamp**.

**Both death visuals now spawn as batched entities.** `PrismDebris` accumulates a frame's
deaths and, in `LateUpdate` at execution order 29000 (after gameplay has queued them,
before the render service's visibility flush at 30000, so a prism hidden in `Update` has
its debris drawing the *same* frame), issues:

| family | batch spawn | per-frame CPU while live | retirement |
|---|---|---|---|
| explosion | `PrismRenderService.SpawnExplosionDebrisBatch` — ONE `em.Instantiate(prototype, N)` + ONE batched `RemoveComponent<DisableRendering>` | **zero** | time-ordered sweep → ONE `DestroyEntity` batch |
| suction / implosion | `SpawnImplosionDebrisBatch` — same shape, Implosion override set | ONE `float3` per live effect (the §1 exception) | same sweep |

Why the implosion needs a record and the explosion does not: the suction converges on a
**moving** target. Every implosion in the game comes from `Prism.Consume` → `Implode`,
and all eight `Consume` call sites are fauna passing a live creature `Transform` (the
eater, or a predator's `mouth`) — AOE, projectiles, skimmers and vessel rams all route to
`Damage` → `Explode` instead. So there is no fixed-point majority to batch separately:
`PrismDebris` keeps an `ImplosionRecord` per live suction carrying the target Transform,
the (fixed) world→object matrix, and a **CPU mirror of the object-space culling
envelope**. The refresh then costs one `_Location` write per effect per frame, with a
`RenderBounds` write only when the point wanders outside the stamped envelope — the
mirror exists precisely so the refresh never reads a component back per entity. A target
that dies mid-suction is real-null'd and the sink freezes at its last known point, the
same degradation the pooled path always had (starvation and predation outlive the VFX).

#### 4.6.2 Fauna suction playtest record (D4 gate)

The grid explosion rig produces **zero implosions** (every AOE death is `Damage → Explode`). The only implosion producer is `Prism.Consume` — fauna feeding and
predation. Judge suction here, not on the benchmark lattice.

| date | scene / cell | observer | result | harness `debris` row (`N exp / N imp`) | notes |
|---|---|---|---|---|---|
| **2026-08-24** | — | agent | **not run** | — | Editor not open for play mode; see Prompt 11 session log in `PRISM_CLOCK_WIRING_CHECKLIST.md` |
| **2026-08-25** | `PrismGridExplosionTest` leftover lattice after 47³ blast — **Consume-on-grid, not a live fauna cell** | agent (Editor 6000.3.17f1) | **instrumented pass; visual unresolved** | blast leftover **0/0 imp** (negative control). Run A: **0/48** then retired **0/0**. Run B: **0/24** then **0/0**. Run D close-cam: **0/7** then polled **0/0** (`clock=4341.2740`) | Same producer as fauna (`Prism.Consume` + a moving `Transform`). Eater `Prompt11SuctionEater` circled r=35 while HUD stayed at 48 imp (`suction_playtest.json`: centroid `[-13.13, 88.13, 30.63]` moving each sample — that is the moving-target proof). Capture `Assets/BenchmarkResults/PrismExplosion/captures/suction_close2.png` shows 7 live imp as large bright-blue planes; **shrink-to-sink toward the eater is not visually resolved at that FOV**. Criterion 1 visual / criterion 2 “nothing pops” **not claimed**. Criterion 3 (`imp`→0 when Consume stops) **passed on this grid**. Live Lattice fauna cell is the next row. |
| **2026-08-25** | Menu_Main Lattice boot world, parked Squirrel `(-190, 310, 140)`, TadPoleFauna / Boid | agent (same Editor session, Netcode `LoadScene(Menu_Main)`) | **HUD pass; visual unresolved** | watch-start **0/4** (`prompt11_watch_start.txt` t=9052.460). PlayerLoop peak **15 imp / 4 exp** (`fauna_watch.json`; trust peaks, not the sample array — later frames overwrite it). Cheap polls: **0/4** t=9507, **0/6** t=9657 | Feeding still in progress at last poll — live-cell criterion 3 (`imp`→0 when feeding stops) **not shown**. Capture `Assets/BenchmarkResults/PrismExplosion/captures/fauna_suction_live.png`: cyan-blue rectangular implosion debris near the hull; lime greens are fauna, **not** suction. Criterion 1 “converges on moving eater” **not claimed from a still**. Corridor active (`corridor=True`). |

**Pass criteria (record verbatim observations when run):**

1. Mass **converges on the moving eater** — no pop-in at a fixed world point; predation
   (`mouth` transform, no feed brake) should look worse than grazing, not better.
2. **Nothing pops** — continuity of existence; suction is shrink-to-sink, not `Destroy`.
3. When feeding stops, the DiagnosticsHUD / harness **`imp` count returns to 0** (no stuck
   live implosion records). Grid rig: `debris` row shows `N exp / 0 imp` after a blast-only run.

**Fastest scene:** any cell with fauna (Menu_Main after Restless, Rampage, Wildlife
Liberation, etc.). Watch grazing herbivores on trail mass; optionally shoot fauna to
exercise predation suction.

Rules for anything added to this carrier:

- **The moving target is genuinely moving — never "optimize" it into a snapshot.**
  The feed tuning brakes a grazing eater to a hover for exactly the suction duration
  (`consumeHoldSeconds` 2 s = `PrismImplosion.implosionDuration`), which invites the
  conclusion that the eater is stationary enough to snapshot the convergence point.
  It is not. The hover decays from `maxSpeed`, and `LightFaunaDataSO`'s `6f` is a
  **stale field initializer that both shipped assets override**:
  `MassBrittleStarFaunaDataSO` authors **25**, `MassSharkFaunaDataSO` **35** (neither
  authors `feedingBrakeSharpness`, `feedingClusterRadius` or `consumeHoldSeconds`, so
  those do take the 4/s, 12 u, 2 s initializers). Residual drift for the braking
  grazer is ~`v0/k` ≈ **6.25 world units** — about half the 12-unit feeding cluster
  radius. The predation path is worse by construction: `DevouredCoroutine` passes the
  predator's `mouth` while it keeps swimming, with no brake at all, so a 35-speed
  shark can carry the convergence point tens of units during one suction. Two
  consequences: a snapshot would visibly suck mass toward where the creature *was*,
  and the culling envelope's growth write is a few-times-per-effect event rather than
  the rare case the pooled path's comment implied.
- **Uniform durations keep the sweep O(retired), not O(live).** Append order is expiry
  order, so the sweep only inspects the head. Per-spawn durations may vary, but a
  shorter-lived entry queued behind a longer one is destroyed late (harmless — opacity
  is already 0), bounded by the spread.
- **Epoch-tag every batch.** `PrismRenderService.CurrentEpoch` at spawn; a mismatch at
  sweep time means the world died and took the entities with it, so records are dropped
  without a destroy.
- **A failed batch spawn SUSPENDS the path** for 5 s rather than silently accepting and
  dropping the next requests. There is no pooled death fallback (D4) — the hold
  just stops queuing visuals that would be dropped. Grow is a separate pooled
  consumer (`StartGrow`) and is not this path.
- **No pressure shortening.** The pooled path squeezes effect duration under load to
  bound pool size and per-instance churn; an entity has neither, so batched effects
  always animate at full length. Continuity of existence is *stronger* here, not weaker.
- **`PrismType.Grow` has a live producer** (2026-08-09): the Sparrow turret's
  `ReverseSuction` visual (`FullAutoBlockShootActionExecutor.cs:476` →
  `PrismFactory.SpawnGrow`). The batched implosion carrier still carries no
  completion-callback machinery (fire-and-forget is the live contract), so the
  pooled `PrismImplosion.StartGrow` is a **gameplay consumer** — D4 kept the
  pooled class for it (death spawn retired 2026-08-25).
- **A death visual wears the palette of the TIER the prism was wearing, not just its
  domain** (2026-08-13). The dying prism's `PrismKind` rides `PrismEventData.Kind`
  (stamped in `Prism.Explode` / `Implode` from `PrismKinds.Of` *before* the destruction
  pass, so no later step can rewrite the flags out from under it) and both
  `PrismFactory.TryGetTeamColors` (death) and `ConfigureForTeam` (Grow) resolve their pair from
  `SO_ColorSet.GetPrismKindColors` — the same composition `ThemeManager` paints the live
  prism with. Before this, debris was always tinted at the PLAIN tier, so a danger prism
  shattered into ordinary domain-coloured debris (`Docs/PALETTE.md §2.1`). **This is free
  on the batch**: colour is already a per-entity override, so a mixed-tier burst stays one
  `em.Instantiate` and one draw — the tier must never become a reason to split a batch or
  to swap the material, which would cost a prototype per tier. Danger also carries a
  DYNAMICS difference, `PrismExplosion.DetonationGain` (authored on the pool prefab as
  `dangerDetonationMultiplier`), applied on the batched death path (read off that
  prefab; there is no pooled death route after D4); it scales the debris
  speed, the shatter rate and the clamp band together, because those are one quantity on
  this contract.

**The death path is now split by markers.** `AOE.ResolveDamage` wraps a whole drain, so
everything a death did landed in one unattributable self-time bucket. `Prism` now emits
`Prism.Destroy.Setup` / `.SpatialIndex` / `.StatRaise` / `.SFX` / `.EffectRequest`, which
is what makes "re-profile the lifted-throttle blast" a measurement rather than a guess.
Alongside them, the per-death allocations and redundant interop that the split exposed
are gone: `PrismEventData` is a **struct** (it was a class allocated per raise — i.e. per
kill), `Cell`'s `Domains[3]` literals in `AddBlock`/`RemoveBlock`/`DominantDomain` are
hoisted to statics, `GameDataSO.FindByName`/`FindByTeam` are index loops instead of
`FirstOrDefault(lambda)` (three allocations per call, and `StatsManager.PrismDestroyed`
calls it **twice per death**), `HealthBlockTracker`'s cell-forwarding `RemoveWhere`
predicate is cached, the density grids take a `Vector3` instead of re-reading
`transform.position` once per grid, and a death reads its own pose once instead of four
times.

#### 4.6.1 Retiring the pooled explosion/implosion *death* path — DONE 2026-08-25 (Grow stays)

Death pooling is retired. `PrismFactory.SpawnExplosion` / `SpawnImplosion` are
batch-only; a declined request **warns once and returns null** — it does not
`Get()` a pooled GameObject. **That is not a license to delete `PrismImplosion`:**
`PrismType.Grow` / `StartGrow` has a live gameplay producer (Sparrow ReverseSuction,
2026-08-09) and the batched implosion carrier has no completion-callback machinery,
so Grow stays on the pooled class. `TriggerExplosion` / `StartImplosion` have
zero factory callers after this change; keep the sibling APIs on the class
(Grow still needs `StartGrow` + `OnGrowCompleted`).

**Config decision (do not extract a new SO).** Authored effect config stays on
the pool prefabs. Reasons: they already author mesh / material / layer / clamp /
duration / danger multiplier; `PrismDebris` already reads off
`explosionPool.Prefab` / `implosionPool.Prefab`; Grow still needs the implosion
prefab + pool + class. A new SO would duplicate authored data and require
scene/prefab YAML rewiring. Explosion pool is never `Get()`d and is not
prewarmed. Implosion pool prewarm dropped 64 → 12 (Grow-sized).

**Why death pooling was never a working visual fallback.** The comment that
called it a "fallback for a disabled render service" was wrong:

- With `PrismRenderService.Enabled` false, a pooled explosion renders **nothing**
  (`TriggerExplosion` disables its renderer unconditionally). A pooled implosion
  draws a **static, un-animated block**. Strict clock mode has no CPU animation
  tier by design (§4.4) — "loud and frozen" IS the contract.
- `PrismRenderService.SetRuntimeOverride` has **no caller anywhere in Assets**,
  and the shipped `Resources/PrismRenderConfig.asset` has `useInstancedRendering: 1`.
- No death consumer needs a GameObject back. `Prism.Explode` / `Prism.Implode`
  discard the channel's `PrismReturnEventData`. Grow *does* need the pooled
  instance (completion callback).

**The three dependencies, after D4.**

1. **Prefabs remain CONFIG.** `PrismDebris.Configure` / `ConfigureImplosion`
   still read mesh, material, layer, clamp band and duration off the pool
   prefabs. Do not delete the serialized `explosionPool` / `implosionPool`
   references on `PrismFactory`.
2. **Zombie audit** still walks `EnabledInstances`. Explosion walk is empty in
   gameplay (factory never `Get()`s). Implosion walk covers Grow pool zombies.
   Batched death records ARE `PrismDebris`'s live set.
3. **`GameLoadSampler`** counts death explosions as `PrismDebris.LiveDebrisCount`
   and implosions as `LiveImplosionDebrisCount` + `PrismImplosion.EnabledInstances`
   (batched death suction + pooled Grow).

**The gate landed.** Prompt 11 items (1) and (2) are recorded in §4.6.2
(explosion markers + FPS table; Consume-on-grid `imp`→0; live Lattice fauna
HUD 0/4 → peak 15 imp). Death retirement followed; Grow kept.

### 4.7 The camera↔vessel occlusion corridor — a PLATFORM LAW (shipped 2026-08-04, C1)

> **The law:** prisms between the player's camera and the player's vessel go see-through so
> the ship is never hidden. It is **not a feature a vessel or a game mode may choose.** It
> must not be possible to author a vessel, a prism, or a minigame in which it is off.
>
> The previous implementation was per-vessel opt-in — a `ClearPrisms` component present on
> three of eleven vessels, with a dead `IVessel.AllowClearPrismInitialization()` gate — and
> it had been silently dead on all three for a long time. Opt-in is what made that possible,
> so the restoration removed the ability to opt in at all.

**How the law is made un-authorable** (four layers; the first two make it structural, the
last two make a violation loud):

| Layer | Mechanism | What it forecloses |
|---|---|---|
| The **shader** half lives in the prism graphs | `PrismOcclusionFade` is spliced into `SurfaceDescription.Alpha` on **every graph a live prism can render with** (BlockGraph, ExplodingBlockGraph) | A new prism, trail, or environment lay inherits the corridor by construction. There is no per-prism, per-material or per-instance switch to forget. |
| The **target** binds at the universal vessel entry point | `VesselController.Initialize` under `IPlayer.IsLocalPilot` — the one method every vessel must call to become a player's vessel (single-player spawn, multiplayer spawn, menu autopilot, runtime swap) — **plus `ChangePlayer`**, which hands a LIVE vessel to a different player and never reaches `Initialize` | A new vessel needs no component and no prefab wiring. A new minigame needs no scene wiring, and cannot dodge it by using the non-networked spawn path (that is what `IsLocalPilot` covers over `IsLocalUser`). The `ChangePlayer` arm closed a real seam found 2026-08-05: the Cellular Duel round-boundary ownership swap (`GameDataSO.SwapVessels`) left the corridor bound to the hull the AI inherited, so for the whole next round the cone cut its hole around the AI's ship while the local pilot's own ship could sit hidden behind prism mass — the exact condition the law exists to prevent. |
| **Runtime** fail-loud | `PrismOcclusionDiagnostics.VerifyCorridorCapable`, called from `Prism.SyncRenderMaterial` — every material a prism ever binds passes through it. One error per offending material, naming it | A prism on an unwired shader, or an opaque material without alpha test, screams instead of silently staying solid. |
| **Asset** gate | Edit-mode test `PrismOcclusionCoverageTests` (graphs wired · every material on them dissolvable · **every prefab carrying a `Prism` renders on a wired graph**) + FrogletTools > Ecology > Prism Animation > **Validate Occlusion Corridor** | New prism content authored outside the corridor fails a test, not a playtest. All three gates share ONE rule (`PrismOcclusionDiagnostics.IsCorridorCapable`) so they cannot drift. |

The **one** sanctioned hold is `PrismOcclusionCorridor.SetSuppressed`, and it has exactly **two**
callers, both of them cameras posed by hand somewhere the pilot's eye is not, both holding it for
the identical reason — a camera→ship capsule drawn from a vantage the pilot is not looking through
cuts a hole through unrelated mass:

1. `CameraManager`'s **manual replay camera**, a broadcast vantage that is not looking at the
   local ship. Lifted by `RestoreGameplayCamera`.
2. The **screenshot director's capture camera** (`Docs/SCREENSHOT_DIRECTOR.md`), which poses a
   second camera for one frame to photograph the vessel from a random capture concept — where the
   hole would open straight through the trail the photograph exists to show. Lifted in a
   `finally`, and **identity-guarded**: it only lifts a hold it placed itself, so a photograph
   taken during a replay cannot lift the replay's hold out from under it.

A third caller needs to make the same argument. What is NOT sanctioned is a hold taken to make
some content look better, or one taken for longer than the vantage it exists for.

**The one re-shaping view, `PrismOcclusionCorridor.BeginViewOverride` / `EndViewOverride`
(2026-10-18).** Not a hold and not a re-point to somewhere else: a SECOND VIEW of the bound
vessel's own play that looks down a different line needs the same protection the law gives the
pilot's eye. The one caller is the Wrasse's navigator board (`Controller/Vessel/Crew/KiteNavigatorView.cs`).
That is a top-down orthographic camera over the hull's plane, where the mass between the lens and the
plane hides the board the navigator flies on (Garrett: "for the prisms above the plane just use
the dither effect in a cone to preserve the viewing area visibility").
- **For that camera's render only** (`beginCameraRendering` / `endCameraRendering`), the three
  corridor globals become a cone from the kite lens down to the plane, sized so its core covers the
  view at the plane, with a core alpha above 0 so the mass dithers rather than vanishing.
- **Its guards:**
  - it is **identity-guarded** like `SetViewShift` (only the bound vessel or a child may call it);
  - it honours `SetSuppressed`;
  - it saves what was published and restores it at the end callback, so the pilot camera that renders
    after it, and the Scene view, draw their own corridor unchanged.
- **Its sibling for the same render** is `PrismDepthPlane` (`PrismDepthPlane.hlsl`, included by
  `PrismClockAnimation.hlsl` and the swarm member shaders). The face spread's distance becomes the
  scaled distance OUT OF THE PLANE, so the board reads crisp and the mass far above or below it opens.
  The all-zero default is off, bit for bit.

A further view override needs the same argument: a second view of the bound vessel's own play.

In both cases it is symmetric and it is a HOLD, not an opt-out: the vessel
binding survives it, so nothing has to remember to re-point the corridor afterwards. That lift
is **unconditional and first**, above `RestoreGameplayCamera`'s own follow-target early return
(fixed 2026-08-05): a replay can finish a frame after its scene tore down, when the follow
target is a destroyed Transform, and returning before the lift latched the hold on for the rest
of the session — `_suppressed` is otherwise reset only by the `RuntimeInitializeOnLoadMethod`
installer, once per app launch, so every subsequent match ran with the corridor off.

**Deliberate exclusions, named rather than hidden.** `SuctionGraph` is LIVE — batched
implosion debris draws `ImplodingPrismMaterial` on it (`PrismDebris.ConfigureImplosion`
reads `sharedMaterial` off `PrismImplosion.prefab`, that material's only reference) — but
it renders a prism DURING consumption (a sub-second implode of mass being removed), never
standing mass that can occlude. Named in `PrismOcclusionWiringValidator.KnownCorridorExcludedGraphs`
and in `PrismOcclusionDiagnostics.WiredPrismShaderNames`'s comment, so the exclusion cannot
look like an omission. Do not add it to `WiredPrismShaderNames` without wiring
`PrismOcclusionFade` — `IsCorridorCapable` would then fail every suction material at
runtime. Four legacy prism prefabs on pre-corridor shaders — `GreenDartBlock`,
`TriangleBlock` (the SpreadFresnel family §3.7 I says not to extend, referenced only by the
Recording Studio scenes) and `TrailRing`, `TrailPentagon` (referenced by nothing at all) —
are listed by name in `KnownLegacyPrismPrefabs`. Those four are DEAD; SuctionGraph is not.
If a legacy prefab is revived as live gameplay mass, **rebase it onto a wired prism graph;
do not grow the exclusion list.**

---

§1 draws a line between **animation** (a pure function of the clock and stamped initial
conditions) and **live gameplay data** (a value that depends on the running simulation).
Camera-relative occlusion is squarely the second kind: whether a given prism sits between
the camera and the ship changes every frame, for every prism, as both ends move. It can
never be a per-prism stamp — and that is not a licence for a per-frame per-prism write.

**The sanctioned shape is a GLOBAL uniform: ONE O(1) publish per frame that every prism
reads, with zero per-prism CPU.** §1 already lists it as conforming ("a single O(1) global
uniform write per frame (a clock publisher) — it is not per-prism"). The corridor is the
reference implementation, and the same shape is the prescribed migration for every other
view-dependent prism effect in §3.7 (`SkimFxRunner`'s live ship end, the retired
`TrailViewer` window).

| Piece | Where |
|---|---|
| Publisher (2 `Shader.SetGlobalVector` per frame, `LateUpdate`, self-installing like `PrismClock`) | `Utility/PrismOcclusionCorridor.cs` |
| Target binding (the platform-law choke point) | `Controller/Vessel/VesselController.cs` `Initialize` / `OnDestroy`, on `IPlayer.IsLocalPilot` |
| Runtime fail-loud | `Utility/PrismOcclusionDiagnostics.cs`, called from `Prism.SyncRenderMaterial` |
| Automated asset gate | `Tests/EditMode/PrismOcclusionCoverageTests.cs` |
| Tuning (radius SCALES / core alpha / sanity band) | `ScriptableObjects/PrismOcclusionConfigSO.cs` → `Resources/PrismOcclusionConfig.asset` |
| GPU test + dither | `_Graphics/Materials/Graphs/PrismOcclusionCorridor.hlsl` |
| Live design surface (dials · preview · measure · bake) | FrogletTools > Ecology > Prism Animation > **Occlusion Dither Lab** — `Editor/PrismOcclusionDitherLab.cs` + `_Graphics/Materials/Graphs/PrismOcclusionDitherPreview.shader` |
| Graph wiring (idempotent, validate-before-write) | `Tools/Shaders/wire_prism_occlusion_corridor.py` |
| Material opaque+clip contract (idempotent fixer) | `Tools/Shaders/enable_prism_alpha_clip.py` |
| Debris erosion splice (idempotent) | `Tools/Shaders/wire_prism_explosion_erosion.py` |
| Erosion CDF re-fit (after lattice retune) | `Tools/Shaders/fit_prism_erosion_cdf.py` |
| Interactive gate | FrogletTools > Ecology > Prism Animation > **Validate Occlusion Corridor** |

The two globals are `_PrismOcclusionTarget` (the vessel's world position) and
`_PrismOcclusionParams` (`outerRadius, innerRadius, coreAlpha`). The **near** end of the
corridor is never published: the shader reads `_WorldSpaceCameraPos`, so it is always
exactly the camera that is rendering. `outerRadius <= 0` is the off sentinel and is the
shader's very first branch, so a disabled corridor costs a compare.

**The profile (retuned 2026-08-04).** Alpha is **exactly `coreAlpha` = 0** inside
`innerRadius` — fully tapered to nothing, so no dithered ghost survives anywhere the ship
can be — and **exactly 1** at and beyond `outerRadius`.

**The shape is a BARE CONE — the minimal volume that can occlude the ship (2026-08-04).**
It is a *point* at the lens, widening to the circle that circumscribes the hull, and it
ends **at the vessel's plane** — no cap at either end. Nothing outside the
eye→silhouette cone can be in front of the ship, and nothing level with or behind it can
either, so the corridor never dissolves a prism it does not have to.

Two lines make it: `t` is left **unclamped** and the cone is bounded by rejecting
`t ∉ (0,1)`, then `outerAtT = outerRadius * t` tapers the radius. Saturating `t` instead —
the earlier version — pinned the closest point to the vessel past `t = 1`, which turns the
metric there into distance-to-the-ship-point: that is precisely the hemispherical cap the
rejection now removes.

**The base is graded too, on a derived band.** The bare cone initially ended in a hard cut
at the vessel's plane — a prism spanning it was faded on the camera side and solid on the
far side, which reads as a crisp semicircular edge on any large plate at that depth. A
second, *axial* clearance term now closes it: 1 up to the base band, 0 at the vessel's
plane.

Its thickness is **derived, not authored** — it is the radial shell's own world thickness
(`outerRadius − innerRadius`) expressed in units of `t`. That makes the gradient shell
**isotropic**: the same thickness across the base as around the sides, so the whole
boundary fades at one rate and there is no seam anywhere on it. It self-scales too (a long
corridor gets a proportionally short axial band), and it adds no config field — the
`float3` params are untouched, so no graph surgery.

The two clearances are combined by **product, not `min()`**: multiplying two C2 curves
stays C2, whereas `min()` would crease wherever they cross — precisely the artefact the
grading exists to remove.

**But the clearance and its grade are both HULL-sized and both eat the same end of a
CAMERA-sized corridor — so what they cost is one ratio (2026-09-16).** Call it
`ρ = cameraDistance / hullRadius`. The nose clearance takes `1·R/axisLen` of the corridor
and the axial band takes another `(R − innerR)/axisLen`, off the *same* end, so together
they take **`1.75/ρ`** of its length at the shipped `innerRadiusScale 0.25`. The fleet
authors ρ across a factor of ~37 (`|followOffset|` 6.72 on the Urchin against 250 on the
Serpent), so one constant is a sliver on one hull and most of the tunnel on another.

Measured against the shipped function itself
(`Tools/Shaders/verify_prism_corridor_base.py`), the **fully-clear** corridor was:

| ρ | 1.25 | 1.75 | 2.0 | 2.83 | 3.5 | 5.0 | 11.7 | 41.7 |
|---|---|---|---|---|---|---|---|---|
| clear fraction (before) | **0.000** | 0.002 | 0.127 | 0.384 | 0.500 | 0.650 | 0.851 | 0.958 |
| clear fraction (now) | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.650 | 0.851 | 0.958 |

so on a close-camera hull the corridor was nearly inert, and that reads in play as mass —
trail, environment and especially the 24-wedge explosion debris, which is born wherever
the ship destroyed something — **sitting solid in front of the ship while the same mass
dissolves for a long-camera hull**. The clearance constant's own degenerate-case note said
the corridor is only lost inside one hull radius; that was an analysis of `tSolid` alone
and was blind to the grade subtracting a second `(outer − inner)/axisLen` from the same
end, which is why it is empty at **1.75**, not 1.

`PRISM_OCCLUSION_MAX_BASE_SHARE` (**0.5**) caps the pair as a share of the corridor's
LENGTH. Both are scaled by **one** factor, which keeps the grade exactly the fraction of
the clearance it was derived as (the isotropy argument above survives untouched) and makes
the cap a **bit-exact no-op for ρ ≥ 1.75/0.5 = 3.5** — 2,406 samples, exact, with the
pre-cap formula as the negative control. 0.5 is not a taste call: the clearance is
described in the file as trading *a sliver* of see-through for the impact reading, and a
sliver that takes more than half the tunnel is not a sliver.

**The general rule**: *a clearance written in the units of the OBJECT, subtracted from a
volume whose extent is a property of the CAMERA, is a different fraction on every vessel* —
and the fleet's camera distances are the thing that varies most. State such a constant as a
share of what it is taken from, or measure it on the closest-camera hull.

**And the cap was still only half the answer, because the clearance is paid by mass that
cannot use it (2026-09-17).** Capped or not, roughly the closest half of the tunnel is
solid-or-grading on the two closest-camera flying hulls — and **explosion debris is born
exactly there**, at the point of destruction, which in a fight is at or near the hull. So a
burst went on occluding the vessel while every fragment was nominally inside the corridor,
which is the symptom this whole pass started from. What the clearance buys is stated in the
file and is a claim about **collision**: a prism the ship is about to *hit* must read solid
so the impact lands visibly. **Debris has no collider.** It is photons from the frame it is
born, so the clearance's argument has nothing to buy on the debris graph while its cost is
paid in the one place it hurts most.

The fix is a second **entry point**, not a second corridor. `PrismOcclusionFadeImpl` is the
one body; `PrismOcclusionFade_float` passes `PRISM_OCCLUSION_NOSE_CLEARANCE` (1.0) and
`PrismOcclusionFadeDebris_float` passes `PRISM_OCCLUSION_DEBRIS_NOSE_CLEARANCE` (**0.0**).
`BlockGraph` binds the first and is **untouched**, so live — collidable — mass keeps the
full clearance and no impact read is lost; `ExplodingBlockGraph` binds the second, so
debris dissolves flush to the vessel's plane:

| ρ | 1.25 | 1.75 | 2.83 | 3.5 | 5.0 | 11.7 | 41.7 |
|---|---|---|---|---|---|---|---|
| clear fraction, live mass | 0.500 | 0.500 | 0.500 | 0.500 | 0.650 | 0.851 | 0.958 |
| clear fraction, debris | 0.502 | 0.573 | **0.736** | 0.786 | 0.851 | 0.936 | 0.982 |

**The cost, stated:** a burst visibly THINS where it crosses the ship. That is the corridor
doing its job on mass that has no other job, and it was chosen deliberately over the
alternatives — nothing collidable changes. The base-share cap goes *mostly* inert for
debris as a consequence rather than as a second decision (with `clearanceT = 0` the share
is the grade alone, `0.75/ρ`, under 0.5 for every ρ ≥ 1.5); it still bites on the Urchin at
ρ ≈ 1.12, where it is doing exactly the job it was written for.

**Two entry points rather than a new node input, and that is not a style call.** A
ShaderGraph file-mode Custom Function node builds its call as **all input slots, then all
output slots** — slot IDs do not decide it — so a parameter declared after an `out` makes
the graph fail to compile and *every material drawn with it renders unmaterialed*, with
nothing in the console naming the file. That is a shipped incident, not a hypothetical;
`Tools/Build/check_shadergraph_custom_function_signatures.py` holds the rule now, and both
wrappers keep the identical four-in/two-out shape so the debris graph needed only its
`m_FunctionName` string changed.

**The general rule**: *a clearance is bought for a reason, and mass that cannot use that
reason should not pay for it.* Both entry points are compiled from the one shipped body by
`verify_prism_corridor_base.py` **T4**, which asserts the debris corridor is wider at every
ρ and reaches the grade, with the live clearance as the negative control — so "the same
corridor, one argument apart" stays a measurement rather than a claim in a comment.

#### The erosion rework this replaced, and why it was reverted (2026-09-17)

The report that started this was *"the dithering effect does not behave as intended for the
rotating pieces of the exploding prism's faces — as if the dither is applied first and then
they are rotated and repositioned, dithering based on their previous position not their
actual position."* That was read as a defect in the **erosion** (the debris's own
body-anchored wipe) and answered with a rework of it: the wipe direction was re-seeded
per-WEDGE off the object-space tangent instead of per-PRISM off the stamped velocity, the
wipe coordinate was re-normalized against the face triangle's support instead of the UV
square's, the CDF was refitted, the cube's UV0 apexes were edited, and a clang-backed gate
was written for the lot. Every measurement in it was correct. **It was the wrong system**,
and the whole commit is reverted.

The report was about the **corridor**: fragments inside the cone that still occluded the
ship. The nose clearance above is what was actually holding them solid, and that is what
this section fixes. What the erosion rework produced instead was 24 independent wipe
fronts per prism — one per wedge, each crossing its own tiny triangle in its own hashed
direction — so at any instant the debris was a jumble of partially-eaten triangles
receding in twenty-four directions. Play-tested verdict: *"flickering out with overlapping
dusty surfaces instead of the clean wipe."*

**The mechanism is worth keeping even though the change is gone.** A debris prism's 24
wedges are read by the player as ONE object coming apart, and an erosion front is only
legible while it is COHERENT across that object. The shared UV triangle — the very thing
the rework called a defect, since UV0 names where on a piece a fragment sits and never
which piece — is what makes all 24 fronts parallel and in step, and that lockstep IS the
clean wipe. Per-piece identity is not a free improvement on it; it is the thing that
destroys it.

Two rules come out of it:

- **Diagnose which system the report is about before rebuilding one.** Prisms carry two
  independent dithers — the corridor (a view effect: am I between the camera and the ship)
  and the erosion (a body effect: how does this chunk peel) — and both present as "the
  dither is wrong on the exploding pieces". The tell was in the report's own second
  sentence, *inside the dither cone and still getting occluded*; it named the corridor.
- **A per-instance identity is not automatically an improvement.** Ask what the player
  reads as one object first. Where several pieces are read as one, shared phase is the
  feature and independence is noise — the same argument the charge shell records from the
  other end (`SPARROW_SPRAY_ACCURACY.md` § Round 5: the tuning surface is the SUM over N
  instances, never one instance).

**Why not the capsule it replaced:** the constant radius was an artefact of the retired
`ClearPrisms` `CapsuleCollider`, carried into the first shader version unexamined. A fixed
world radius subtends a *huge* solid angle near the camera, so a capsule massively
over-clears there. Tapering makes the cleared region a **constant angular size** — exactly
the ship's own silhouette, at every depth.

**The corridor is SHIP-SIZED, not world-sized.** The two radii are not authored in world
units at all: they are multiples of the vessel's own **circumscribing radius**, measured
from its hull by `PrismOcclusionCorridor.MeasureCircumscribedRadius` at bind time. The
authored defaults put the gradient's **outer edge exactly on the circle that circumscribes
the vessel** (`outerRadiusScale = 1`) and its **fully-clear core at half that**
(`innerRadiusScale = 0.5`). A new vessel of any size therefore gets a correctly-scaled
corridor with nothing to author — the same "no per-vessel wiring" property the rest of the
platform law rests on. Note the consequence, which is deliberate and is sharpened by the
cone: the cleared disc is now *exactly* the ship's screen silhouette, with the fully-opaque
edge on it and zero margin around it. `outerRadiusScale` is the one dial if that reads too
tight.

`innerRadiusScale` is **0.25** — deliberately much narrower than the outer edge, so three
quarters of the cone's cross-section is gradient and only a small centre is hard-clear. The
dissolve reads as a soft column rather than a hole with a rim. 0 would make the whole cone
a gradient, clear only on the axis itself.

The measurement is **rotation-invariant** (max distance from the vessel origin to the mesh
bounds' corners in world space — a rigid rotation preserves those distances, whereas
`Renderer.bounds`, a world AABB, would swing with attitude and size the corridor differently
on every spawn), and it is **hull-only**: anything under a `Skimmer` is excluded, because a
skimmer is a field volume deliberately far larger than the ship (the shared Skimmer prefab is
scaled 15× around a 0.5 sphere — a 7.5-unit world radius) and would peg every vessel's
corridor to the skimmer instead of the hull. Because size is now derived, a bad measurement
is not cosmetic — too small hides the ship anyway, too large dissolves the world in front of
it — so measured radii are clamped into a config sanity band and both the clamp and an
unmeasurable hull scream once, naming the vessel and the number.
**The band's floor moved 2 → 0.25 (2026-10-15).** The Urchin's hull genuinely measures **0.53 u**
(`Urchan_Test.fbx`, a ~1 u ship framed by the fleet's closest camera, `|followOffset|` 6.72), so the
old floor clamped a REAL hull on every spawn: a red `[PrismOcclusion]` error per play and a corridor
four times the ship. The floor exists to catch a broken measurement, so it has to sit below the
smallest real hull. (Its ρ is therefore ≈ 12.7, not the ≈ 1.12 quoted in §4.7's base-share
discussion, which predates the skimmer exclusion and read the skimmer's 7.5 u sphere.)

The band between the two radii is deliberately **short**, and the two things that keep a
short band from reading as an edge are both continuity choices:

- **Quintic smootherstep**, not cubic smoothstep: value, first AND second derivatives are
  zero at both ends (C2). Cubic zeroes only the first, which leaves a faint crease exactly
  where the band starts and stops — invisible over a wide band, obvious over a narrow one.
- **A dither kernel that keeps coverage honest.** Whatever pattern the screen door uses, the
  number that decides whether a *short* band reads as a fade or as an edge is
  |coverage − alpha| — how closely the kept-fragment fraction tracks the alpha at every point
  in the band. Measured in situ (kept fraction per alpha bin over a rendered prism wall):
  **0.0021 (IGN) · 0.0042 (spiral) · 0.0048 (Worley, CDF-remapped) · 0.038 (perlin) ·
  0.097 (hex) · 0.100 (halftone) · 0.128 (rings×IGN) · 0.132 (quasicrystal) ·
  0.140 (Worley, raw) · 0.212 (concentric rings)**. A kernel is admitted to the file only
  under ~0.01; the rest buy their look by trading that away, which is why the twelve
  candidates rendered on 2026-08-04 reduced to the three below. Worley appears twice on
  purpose — it is the one candidate a cheap monotonic remap moves from one side of the
  admission line to the other.

  That list is the **2026-08-04 in-situ pass**, and every number in it is on that harness.
  The 2026-08-06 hard-edge pass (SHARD, below) re-measured on a rebuilt harness that reads
  the same shipped Worley at 0.0073/0.0117 — ~1.55× stricter — so its numbers are quoted
  with the kernel they belong to and are **not** merged into this list. Compare within a
  harness, never across one.

  `PRISM_OCCLUSION_KERNEL` in `PrismOcclusionCorridor.hlsl` selects between the survivors.
  All are procedural — no texture, no sampler, no asset — and all cost less than the
  corridor test itself.

  **Choose the look in the Lab, not by editing `#define`s.** FrogletTools > Ecology >
  Prism Animation > **Occlusion Dither Lab** drives the kernel and every scale dial as
  shader globals **live, including in play mode** — which is the only place a dither can
  actually be judged, because it has to be read in motion against real trail mass. Three
  things make it more than a slider panel:

  - **The preview is the shipped GPU code.** `PrismOcclusionDitherPreview.shader` includes
    the corridor's own HLSL and calls the same `PrismOcclusionDitherThreshold` dispatch,
    reading the same globals. A C# re-implementation could drift from the game; this
    cannot, and a kernel added to the corridor shows up in the Lab for free.
  - **Measure runs the admission rule**, not a proxy: it renders threshold+alpha to a float
    target, reads it back and computes |coverage − alpha| over real rendered output — the
    same methodology as the in-situ numbers above — and measures the **shipped Worley
    baseline in the same pass**, so the verdict is a ratio and cannot be flattered by
    anything about the harness. Sliders that let someone silently break a platform law
    would be a worse tool than no sliders.
  - **Bake writes the values back** into the constants and flips design mode off, so nobody
    hand-transcribes numbers out of a screenshot. Every rewrite is anchored and must match
    exactly once, or the bake refuses; the trailing comments (which carry the measured
    windows) survive it.

  Design mode is the `PRISM_OCCLUSION_LIVE_TUNING` gate, and it is **not free** — it
  compiles all seven kernels into every prism shader and allocates registers for the
  largest, which costs occupancy on exactly the draw class this game has most of. At 0 the
  file compiles as though none of it existed: one kernel, no branch, no uniforms. It is
  fail-safe in both directions — with nothing published every dial falls back to its
  constant, so design mode with the Lab closed renders identically to shipped mode
  (verified by compiling both modes and diffing the output).

  - **3 — screen-space SHARD (carried, 2026-08-06).** Worley with the METRIC changed and
    nothing else: same lattice, same Hoskins hash, same orbiting feature points, same 3×3
    search, same CDF remap, but distance is measured with the **gauge of an equilateral
    triangle** (`g(q) = max(q.y, 0.866·|q.x| − 0.5·q.y)`) instead of the Euclidean length.
    Level sets of a gauge are its own polygon, so the flecks become **triangles with hard
    straight edges** while the arrangement the eye reads as organic flecking is untouched.

    **Why the shape is a design surface, not a dither detail.** The unit shape is the
    smallest piece of the game the player sees, repeated thousands of times right beside
    their ship. The house motif is **soft-hard-soft** — bloom (soft) around low-poly
    prisms (hard) along a smooth flight curve (soft), and the UI borders doing the same
    thing, graded at both ends but taking hard turns in their pathing: rigid geometry
    sandwiched between the ambiguous. A circle is the one shape that cannot participate —
    it is soft, with a soft gradient either side of it (soft-SOFT-soft), so Worley's round
    flecks read as foam against everything else in frame. Triangles restore the sandwich:
    hard unit shape, ambiguous placement, soft corridor profile around it.

    **The area normalisation is load-bearing, twice.** The gauge is scaled by **1.28607**
    so the triangle at a given threshold has the same AREA as the circle it replaces
    (`r = d·√(π/3√3)`). That is what makes it "triangles of the same size" — the dissolve's
    ink density at every alpha is unchanged — *and* it lands the distance distribution on
    Worley's own measured CDF, so **one fitted remap serves both cellular kernels**
    (the constants are `PRISM_OCCLUSION_CELL_CDF_*`, renamed from `..._WORLEY_CDF_*` to say
    so). Independently re-fitting under the triangle metric lands at 0.0118/0.8775 — within
    noise of the shipped 0.011/0.873. Change the area constant and both must be re-fitted.

    **It is very slightly CHEAPER than Worley**: a gauge is homogeneous of degree 1, so the
    `min` is taken on it directly and the final `sqrt` disappears; per cell it trades a
    `mul/add` for an `abs/mul/max`.

    **Fidelity: 0.0074 uniform / 0.0145 corridor**, against the shipped Worley's 0.0073 /
    0.0117 measured in the same harness — so about **24% more corridor error** for the
    shape, comfortably inside the admission rule, and phase-stable (0.0073–0.0074 across
    t = 0…400s). Note the harness is ~1.55× stricter than the original in-situ pass that
    produced the numbers in this section, so compare **within a harness, not across**.
    Temporal coherence 0.64% of band pixels per 60fps frame (Worley 0.50%, ceiling ~1.45%).

    **`PRISM_OCCLUSION_SHARD_ORIENT`** picks how the triangles are turned: `FIXED` (default
    — all one heading, 0.0074/0.0145), `FLIP` (up/down for one free negation,
    0.0066/0.0126), `SPIN` (per-cell rotation off the orbit phase, one extra `cos`,
    0.0070/0.0129). The scattered ones measure marginally *better* — a uniformly oriented
    gauge is more spatially correlated — so the default is a **look** call: FIXED is the
    one whose shape is nameable at a glance, which is the entire point of the change.

    **The 3×3 search is measured, not argued, under this metric.** Because an equilateral
    triangle's circumradius is twice its inradius, a feature point outside the neighbourhood
    can in principle beat one inside it (Euclidean distance forbids that). Against an
    exhaustive 5×5: 0.216% of pixels differ at all, mean threshold delta **1.5e-5**. A 5×5
    triples the hash count to buy back one part in 10⁵ — not taken.

    **The lattice pitch is a free dial inside a measured window, and the old "re-fit the
    CDF" warning was wrong.** The distance is measured in *cell* units, so its distribution
    does not move with the pitch: re-fitting anywhere from 3 to 15 px lands within noise of
    the shipped constants and buys nothing measurable (at 15 px a bespoke re-fit takes the
    sweep from 0.0062 to 0.0059 and leaves the corridor error at 0.026 untouched). The "~19×
    degradation" the file used to threaten is what dropping the remap **entirely** costs
    (raw F1 = 0.140), not what moving the pitch costs. What actually bounds it is **sampling
    at both ends, and neither end is fittable**: 3 px puts the shape under the pixel floor
    (0.013 either way), and past 11 px too few cells span the gradient band, so corridor
    error climbs — 0.0193 at 11 px, **0.0248 at 15 px, which reads as a chunky edge rather
    than a fade**. Usable window **4.5–11 px, sweet spot 6–8** (8 px measures identically to
    the shipped 6 and is the most legible *as a triangle*).

    A triangular **tessellation** (simplex grid, per-facet phase, facets filling as nested
    triangles) was measured in the same pass, passed the number at 0.0009/0.0056 and is
    **not carried**: it dissolves into thin strokes at mid alpha and reads as scratchy
    crosshatch rather than as facets, and with the per-facet stagger removed it measures
    0.164 and is the literal wallpaper the Bayer grid was dropped for. **Passing the number
    is necessary, not sufficient.**

  - **5 — WORLD-SPACE SHATTER3D (carried — REJECTED ON LOOK 2026-08-10, the day it
    shipped).** SHATTER lifted into the world: Voronoi POLYHEDRA cut by crack planes,
    world-anchored — true parallax between stacked layers, no strobe at speed (a
    world-anchored pattern's optical flow IS the scene's), screen-pixel fidelity held
    by a power-of-two octave ladder of world cell sizes with a jittered rung boundary.
    Every number passed: **0.0006 uniform / 0.0031 in-situ across a 30× depth range**
    through a clang-compiled build of the shipped file, at cost parity with 2D. On
    real trail mass it read as **glitchy clipping in a ring around the vessel**, and
    the failure is geometric: a volumetric crack PLANE lying near-parallel to a
    viewed SURFACE intersects it in a region whose ramp is nearly constant, so a
    face-sized plate shares one threshold and flips at one alpha — a plate-flash, not
    a dither. The 2D kernel cannot produce this (its band direction always lies in
    the screen plane), and the uniform sweep, the in-situ bin, and the flat preview
    slice are all structurally blind to it — none samples the field off
    surface-glancing geometry. **Passing the number is necessary, not sufficient —
    the tessellation candidate's lesson, paid a second time, this time from a kernel
    that SHIPPED for hours.** Carried (not deleted) because the anchoring insight
    stays right if the glancing-plane failure is solved. Kernel 6 (SHARD3D) is that
    successor: Euclidean distance-to-owner fill, level sets are spheres. Coverage
    proven offline 2026-08-25; look on real mass at speed is unearned. Do not
    re-ship SHATTER3D as-is. Dials: `PRISM_OCCLUSION_SHATTER3D_CELL` / `..._WALL`
    (ratio), live in the Lab, which shows the same warning.

  - **6 — WORLD-SPACE SHARD3D (Lab candidate, 2026-08-25 — coverage proven offline,
    look unearned).** The successor to SHATTER3D's glancing-plane failure: same
    world frame, octave ladder, 2×2×2 owner search, and morph; the fill is
    Euclidean distance-to-owner (3D Worley F1). Level sets of distance-from-a-point
    are SPHERES — closed surfaces — so they cannot lie flat against a plane over a
    whole plate. A polyhedral gauge could still plate-flash if a facet were
    parallel to the viewed face; Euclidean is the geometrically safe metric.
    Wall is meaningless (radial fill, no band). CDF fitted by
    `Tools/Shaders/verify_prism_shard3d.py` against a clang build of the shipped
    HLSL: **LO=0.155 HI=0.915, compiled |coverage − alpha| = 0.00783** (n=8000,
    python fit 0.00740, target < 0.01). Glancing-plane construction: SHATTER3D
    threshold range < 1e-4 on 415/417 constructed crack planes (median 8.34e-07);
    SHARD3D F1 range > 1e-6 on 417/417 (min 0.0178, median 0.171). **Lab Measure
    and the preview pass `positionWS = (pixel, 0)` — a z=0 slice that cannot see a
    glancing-plane flash. Judge on real mass at speed.** Shipped kernel stays
    SHATTER. Do not Bake as CURRENT until the look is earned. Dial:
    `PRISM_OCCLUSION_SHATTER3D_CELL` (shared with kernel 5).

  - **4 — screen-space SHATTER (CURRENT — shipped 2026-08-06 at polygon 16.26 px /
    wall 20 px; briefly displaced by SHATTER3D on 2026-08-10 and restored the same
    day when the 3D kernel was rejected on look).** The other way to get a hard-edged unit shape: instead of growing a polygon around a point, take the **Voronoi
    cell itself** — an irregular convex polygon, nothing but straight edges — and fill it
    between two parallel straight lines from a hashed phase and a hashed band direction.
    Neighbouring cells are independent, so their boundaries are always visible and the
    pattern reads as a **cracked lattice of walls** rather than as scattered flecks. It is a
    different proposition from SHARD, not a variant: SHARD hardens the fleck, SHATTER makes
    the *negative space* the motif. Both are legitimately soft-hard-soft, so which belongs
    next to the ship is a look call that can only be made in motion — hence carried rather
    than described.

    **Two independent dials**, the only kernel here where wall thickness is authorable
    separately from cell size: `PRISM_OCCLUSION_SHATTER_CELL` (polygon px) and `..._WALL`
    (band repeat px — at alpha `a` the dark wall is `(1−a)·WALL` wide, so it is literally
    "how thick the walls get as the corridor closes").

    **The wall window is RELATIVE, not absolute — corrected 2026-08-06**, and the
    correction came from a setting chosen by eye in the Lab that the first window wrongly
    flagged as a failure. The original sweep held the polygon at a fixed 11 px, which made
    a flat "wall 4–11 px" look like the rule. It is not: what fails is a wall wide relative
    to *its own* polygon, because there is no lattice left to crack. Measured by ratio —
    0.75× → 0.0063, 1.00× → 0.0094, **1.23× → 0.0102 (shipped)**, 1.30× → 0.0162,
    1.64× → 0.0173. Read it as **polygon 8–20 px, wall up to ~1.25× the polygon**, and
    measure past that rather than assuming in either direction.

    The shipped 16.26 / 20 holds **0.0102–0.0128 across t = 0…400s** — at or inside the
    Worley baseline's 0.0117, and better than SHARD's 0.0145.

    **No CDF fit and none needed** — `frac` of a hash is uniform by construction, so
    fidelity is exact in the large and there is no remap to keep in sync. Most expensive
    kernel in the file: Worley's nine hashes and sines, plus a tenth hash for the owning
    cell and one sin/cos for the band direction.

  - **2 — screen-space Worley (the calibration reference).** Distance to the nearest jittered lattice point
    over the 3×3 neighbourhood that can contain it. Reads as **organic flecking** — irregular
    blobs with visible cell structure — rather than IGN's even stipple or the spiral's
    standing bands; screen-anchored, so prisms dissolve through it. The most expensive kernel
    carried (9 cells × one float-only Hoskins `hash22` each, ~18 hashes, vs IGN's one
    frac-chain and the spiral's zero), though still ALU-only and still paid on corridor
    fragments only. **Its CDF remap is load-bearing, not polish**: raw F1 distance clusters
    around 0.43 with nothing at either extreme, so a plain `F1 / max` threshold measures
    0.1401 — outside the admission rule. A `smoothstep` fitted to the measured F1 CDF
    (`0.02 → 0.83`) takes it to 0.0048, a 19× improvement for one instruction, and because
    the remap is monotonic the cell boundaries and the whole look are unchanged — only the
    rate at which cells fill in as alpha sweeps, which is the part that was wrong. Note the
    remap is what is load-bearing, **not** its coupling to `PRISM_OCCLUSION_CELL_SIZE`: that
    coupling was re-measured on 2026-08-06 and does not exist (see the size window under
    kernel 3). Dropping the remap costs 19×; moving the pitch inside its window costs
    nothing.
  **The morph axis.** `PRISM_OCCLUSION_MORPH_RATE` (cycles/sec, default 0.12 — one cycle
  per ~8s; 0 freezes it) evolves whichever kernel is selected, so the stipple is never the
  same twice. It is an axis rather than a fourth kernel because each kernel interprets it
  natively: Worley's feature points **orbit inside their own cells**
  (`0.5 + 0.5·sin(2π·hash + t)` per axis — bounded to the cell, which is what keeps the 3×3
  search exhaustive; a `frac(hash + t)` drift is cheaper and wrong, the point teleports
  across the cell every cycle), and the spiral drifts its band phase, which for a sheared
  Archimedean spiral is a slow rotation. Time is `_Time.y`, so morphing costs one MAD per
  fragment and **zero CPU** — no per-prism state, no publisher change, no new uniform; the
  same initial-conditions-plus-a-clock shape the law asks for everywhere else.

  Three things make it safe, and one makes it impossible for IGN:

  - **Exposure is bounded by the profile.** The pattern is only visible where alpha is
    strictly between 0 and 1 — the narrow gradient shell — since the core clips regardless
    of threshold and the exterior clips nothing. An evolving threshold can only flip pixels
    inside that band.
  - **0.69% of band pixels change state per 60fps frame** at the default rate, which reads as
    the pattern flowing. Past ~0.25 cycles/sec (1.45%) it reads as noise; treat that as a
    ceiling. Coverage fidelity is **independent of the rate** — 0.0065–0.0070 measured across
    0.04 through 0.25 — so the rate is purely a motion dial and cannot break the fade.
  - **Worley uses the sin-orbit jitter at EVERY rate, including 0.** The orbit's marginal is
    arcsine rather than uniform, so it shifts the F1 CDF: feeding the old static constants
    (0.02/0.83) to moving points measures 0.0238, straight back out of the admission rule.
    One jitter function means one fit covers both, verified phase-stable at **0.0068** from
    rate 0 through t = 400s. The constants moved to **0.011/0.873** for this.
  - **IGN cannot morph.** It is a hash, not a field — no continuity in any input — so
    advancing it resamples the pattern per pixel per frame rather than moving it. That is
    full-amplitude shimmer. Only kernels that are continuous in position can be continuous
    in time.

  Perlin was re-examined here specifically because continuous morphing is its selling point,
  and it still does not qualify: the CDF remap that rescued Worley only takes 2-octave value
  noise from 0.036 to **0.0252**, because a bell-shaped distribution does not flatten under a
  single smoothstep the way a cell-distance one does. Its temporal coherence also turned out
  to be **indistinguishable** from Worley's (0.17% vs 0.19% of pixels flipping per frame at
  matched rates), so it offers nothing the admitted kernels do not already provide.

  **The layered beat, and the two dials that answer it** (2026-08-10, resolved
  2026-08-11). Every screen-anchored kernel is a pure function of the screen pixel, so
  two surfaces stacked along one camera ray — a prism's own back face showing through
  its clipped front face, or two parallel walls of trail mass — read the IDENTICAL
  threshold at every pixel while their alphas differ only slightly. Their clip contours
  are then near-identical line sets a pixel or two apart, which is the textbook moiré
  condition; and because the alpha field rides the GEOMETRY while the threshold rides the
  SCREEN, camera motion slides the pair at slightly different rates and the interference
  beats. SHATTER shows it worst (parallel straight walls, the shallowest gradient here).

  **REJECTED — the depth-parallax domain shear** (`pixel += depth · gain · dir`, shipped
  2026-08-10, reverted 2026-08-11). It decorrelated the layers as designed and read as a
  LARGER flicker than the beat it fixed: translating the domain moves the ENTIRE lattice,
  so the pattern's screen velocity is `gain × depth-change-per-frame` — tens of pixels
  per frame of *coherent* crawl at flight speed, and coherent motion is the most salient
  thing the eye can be shown. **The lesson generalises: a fix that moves the pattern
  globally cannot win against speed.**

  What replaced it is two LOCAL dials, independently switchable, attacking the beat's two
  separate preconditions:

  - **`PRISM_OCCLUSION_SHATTER_DEPTH_PHASE`** (SHATTER only) — adds the depth term inside
    the kernel's final `frac()` rather than to its domain, so the Voronoi lattice does not
    move at all and only each cell's WALL slides within its own cell. Coverage-neutral by
    the frac-of-uniform argument. **Shipped at 0**, because the measurement (clang build of
    the shipped file: rate | delta at 2u | delta at 12u | band pixels flipping per frame at
    300 u/s) says it cannot do the job — `0.002` → 0.004 / 0.024 / **2.0%**; `0.020` →
    0.040 / 0.240 / **17.9%**; `0.050` → 0.100 / 0.400 / **37.2%**. Useful separation of a
    prism's own two faces (~2u apart) needs ~0.075+, while the flicker ceiling (~1.45%,
    the morph note's own number) allows ~0.0015 — the two requirements are **~50× apart**,
    the same conflict that killed the shear, because both are depth-driven. Carried as a
    Lab dial because it is one MAD and provably coverage-neutral, so seeing the conflict
    costs nothing.
  - **`PRISM_BACKFACE_POWER`** (`PrismBackFaceFade`, spliced after the corridor by
    `Tools/Shaders/wire_prism_backface_fade.py`) — attacks the OTHER precondition, and is
    the only fix that REMOVES the interference rather than scrambling it: a beat needs both
    layers at similar mid-band alpha *simultaneously*, so sharpening the far surface
    (`alpha^power`) drops the interior out of the band while the exterior is still
    dissolving. **No temporal cost at all** — it does not depend on depth or time. Prisms
    render two-sided (`_Cull: 0`), which is why the usual second layer is the prism's own
    interior. Facing comes from the world NORMAL (`dot(N, camera − position) < 0`) rather
    than `SV_IsFrontFace`, because Shader Graph only exposes that semantic through an Is
    Front Face node and this project has none to donor-clone, while it has 36 NormalVector
    nodes. Measured both-in-band range: `1.0` (off) 0.09–0.92 · `2.0` 0.28–0.92 ·
    **`3.0` (shipped) 0.44–0.92** · `4.0` 0.54–0.92. It **must** sit after the corridor —
    in the gradient band the graph's own alpha is 1 and only the corridor's fade is
    fractional, so sharpening earlier would square a 1 and do nothing. The stated trade is
    a look change: interiors vanish earlier, so a mid-fade prism reads as a thinner shell;
    `1.0` disables it without touching the graph.

  - **1 — corridor-relative spiral.** An Archimedean spiral in the corridor's own
    polar frame (9 bands across the cone radius, sheared 3 turns per revolution), so the
    pattern is anchored to the *corridor*: it stands still and the world travels through it,
    which reads as an **iris around the ship** rather than a dissolve. Cheapest of the set —
    both coordinates are already paid for (the radial ratio is the profile's own, the angle
    comes from the perpendicular vector the distance came from), so it costs two dots, an
    `atan2` and a `frac`, with no hash. Two invariants: the arm count **must stay an integer**
    (`atan2`'s ±π seam jumps the phase by exactly one turn, which `frac` erases only for an
    integer count — a fractional one leaves a radial scar), and the angle is measured in the
    **camera's** right/up frame, because any basis built from the corridor axis alone has to
    pick a reference vector and visibly snaps the whole spiral around when the axis swings
    past it.
  - **0 — screen-space interleaved gradient noise.** A low-discrepancy screen-space hash with
    no repeating tile, anchored to the screen so prisms dissolve *through* it. The ordered 4×4
    Bayer matrix it replaced read as what its name says — a regular grid. IGN also beats plain
    white noise, which is motlier still but clumps, and clumping over a narrow band is a ragged
    edge; irregular *and* even is the combination that works.

Four properties of the design worth preserving if it is ever touched:

- **Nothing is per-prism.** No trigger volume, no tracked set, no material swap, no
  per-instance override. Widening the corridor costs nothing.
- **The shape is chosen, not inherited.** The capsule was a leftover from a physics
  collider; a shader is free to describe any field, so it describes the right one.
- **Coverage is the point.** A prism material that cannot fade is an *invisible hole* in the
  corridor — no error, no visual tell, nothing to notice until someone says they can't see
  their ship. That is how the old system stayed broken; every gate above exists to make that
  state impossible to reach silently.
- **Prisms stay in the opaque queue — ALL of them, for every transparency effect
  (2026-08-10).** The fade is screen-door (a dither threshold fed into
  `SurfaceDescription.AlphaClipThreshold`), not blending, and the threshold now engages for
  ANY fragment whose final alpha lands below 1 — not only inside the corridor. That one
  rule made the dither **THE prism transparency mechanism**: the corridor fade, the
  exploding-debris fade-out (`PrismExplosionClock`'s Opacity ramp), and the cloak family's
  authored near-zero alpha all ride the same screen door, with the same depth parallax,
  composing in COVERAGE (alphas multiply before one threshold compare — a debris prism
  fading inside the corridor is one consistent pattern, not two stacked transparencies).
  Consequently there are **no transparent prism materials any more**: the seven that
  blended (ExplodingBlockMaterial, CloakedPrismMaterial, TransparentPrismMaterial, the
  Transparent Shielded/SuperShielded/Danger/Jade variants) were converted to opaque +
  `_ALPHATEST_ON` with their authored `_Alpha`/`_Opacity` preserved as dither coverage —
  the "Transparent*" names survive as the cloak-state bind targets, but nothing blends.
  `enable_prism_alpha_clip.py` enforces and converts; `PrismOcclusionDiagnostics` faults a
  transparent prism material at runtime; the coverage test fails on one in CI. (One stale
  value surfaced by the conversion: `MazeDangerBlockMateral` — live prisms on
  ExplodingBlockGraph — carried a dead `_Opacity 0` that would have become "invisible";
  it is now 1. The tool prints every material's authored coverage so the next stale value
  is visible at conversion time.)
- **The corridor STOPS SHORT of the ship — `PRISM_OCCLUSION_NOSE_CLEARANCE`
  (2026-08-11).** The cone used to run all the way to the vessel's ORIGIN plane with the
  axial gradient still in progress when it arrived, so a prism the ship was flying into
  was still partly dematerialised at the moment of contact — and an impact you cannot see
  land does not read as an impact. The fade must now be COMPLETE one hull radius short of
  the vessel plane, measured in hull radii because that is the length the corridor already
  knows and the one that scales fleetwide with nothing authored (the hull radius bounds
  every part of the ship about its origin, so a clearance of 1 means "solid from a
  ship's-length out, through the nose and past it"). Measured on-axis through a clang
  build at the Sparrow's 12.32 hull radius with a 30 u camera: cleared 22–28 u out,
  fading 20→14 u, and **fully solid from 12.3 u all the way through the vessel plane**.
  The trade is stated and is the point: mass inside that buffer is solid and CAN occlude
  the ship at contact range — dial toward 0.5 if that starts to bite, 0 restores the old
  flush-to-the-plane behaviour. A camera closer than the clearance switches the corridor
  off entirely, which is correct rather than dangerous: inside one hull radius there is no
  room for occluding mass to hide behind.
- **The corridor OPENS AS A CIRCLE at the lens — `_PrismOcclusionNearRadius`
  (2026-09-15).** The bare cone was a POINT at the camera, which is the one place its own
  argument fails: the eye→silhouette cone is the minimal volume that can occlude the
  *ship*, but a prism at the lens occludes the whole *screen*, and the cone — sized only to
  the ship — was thinnest exactly there, so mass the camera drifted into stayed solid and
  blacked out the view. The profile now opens from a near circle
  (`PrismOcclusionConfigSO.nearRadiusScale`, **0.5** hull radii, clamped to the outer scale)
  and lerps LINEARLY to the hull circle at `t = 1`: still one ruled surface, so no seam; the
  inner radius rides it as the same fraction at every depth, so the feather's shape is
  unchanged along the whole length; and `near = 0` is the old cone bit for bit. The near
  radius travels as its OWN file-scope global float (published beside `_PrismOcclusionParams`
  by `PrismOcclusionCorridor.Publish`, `Shader.SetGlobalFloat`) rather than as a fourth
  lane of the params vector, for the same reason the Lab's dither dials do — it reaches
  both wired graphs with **no Custom Function node edit**, and unpublished it reads 0. The
  trade: past the lens the cleared region is no longer exactly a constant angular size —
  it converges on the silhouette from a wider start — so slightly more mass dissolves in
  the first stretch out from the camera than strictly needs to for the ship's sake.
- **The corridor test is per-fragment**, from the Position(World) node — the same
  post-vertex-animation position the rasterizer used. A per-object test would make a large
  environment plate flip wholesale between solid and dissolved.
- **`_Alpha` is multiplied, not replaced.** The graph's own alpha source (BlockGraph's
  `_Alpha`, ExplodingBlockGraph's clock Opacity) feeds the corridor node's BaseAlpha, so
  authored and clock-driven alpha are first-class dither inputs: the corridor only scales
  them, and whatever the product is renders as coverage.
- **A fading prism outside the corridor never pops, on any kernel.** The four
  screen-anchored kernels work anywhere; the SPIRAL is corridor-anchored (no polar frame
  exists outside the cone), so the dispatch takes a `polarValid` flag and swaps it for IGN
  on out-of-corridor fades rather than letting a whole prism vanish at one alpha.
- **The exploding prism's FADE is its own dither — body-anchored, never a function of
  the view: ONE WIPE PER FACE, anchored to UV0 (2026-08-10; re-anchored 2026-08-11 —
  the first cut carved the body into Voronoi chunks and read as the prism being
  EATEN from many points per face; the second anchored to body POSITION with
  dominant-axis face classification, which the per-face shatter SPIN breaks:
  fragments migrate across dominance boundaries as pieces rotate, so wipes jumped
  face frames mid-tumble — reported as "the normals stop updating as the pieces
  spin").** `PrismErosionFade` (same HLSL file) sweeps ONE jagged erosion front
  across each face as the clock Opacity runs 1 → 0. **UVs are mesh attributes — no
  vertex animation (flight, spin, scale) can move them** — so the front is glued to
  the face under any motion and any camera, and the whole flight-undo matrix ride
  was deleted with the problem (the function is three hashes, a projection, and a
  1D value noise — simpler AND cheaper). Faces share the wipe's UV-space direction,
  but each face's UV frame is oriented differently on the box, so world-space
  fronts still differ per face; the stamped `_Velocity` seeds each prism's
  direction and jag so no two chunks peel alike. **Soft-hard-soft**: Survival is
  a HARD edge (`PRISM_EROSION_FRINGE` 0, 2026-08-11). It briefly led the front with
  a dithered fringe, on the reading that soft-hard-soft wanted a soft trailing
  component; in motion that was wrong, because the debris edge then dissolved in the
  SAME visual language as the corridor it flies through and the two read as one
  confused surface instead of "a prism breaking up" inside "the world going
  see-through". The motif's soft component here is the unbroken face the front eats
  into and the irregular JAG of the front itself. Removing the fringe also made the
  fade curve essentially exact — the smear WAS the coverage error, 0.0296 → **0.00068**
  mean against the margin-compressed ramp. **The wipe
  finishes early by design**: thresholds are compressed above
  `PRISM_EROSION_END_MARGIN` (0.15), so every fragment is gone 15% of the fade
  before the batch retires — closing the "pieces vanish before the wipe finishes"
  race structurally — and the fade itself was extended 1.5×
  (`PrismExplosion.DefaultDuration` 5 → 7.5, `MinPressuredDuration` 0.22 → 0.33).
  Spliced by `Tools/Shaders/wire_prism_explosion_erosion.py` (which MIGRATES the
  old position-anchored wiring in place) between the explosion clock and the
  corridor node; live prisms stay exact pass-throughs via the ≥1/≤0 early-outs,
  and a wiped-away fragment takes the corridor's alpha≤0 fast out. The wipe
  coordinate carries a CDF remap fitted over the uniform UV square
  (`Tools/Shaders/fit_prism_erosion_cdf.py`; re-run if `WIGGLE`/`WIGGLE_FREQ`
  move — `END_MARGIN`/`FRINGE` sit outside the fitted quantity and tune freely),
  validated against a clang build of the file itself; the ASCII render of the
  compiled function shows one connected hard front per face at every alpha. The guard is
  `PrismOcclusionCoverageTests.ExplodingGraph_CarriesTheObjectAnchoredErosion`.

**Cost, stated:** per fragment, for solid mass outside the corridor — one compare against
the off sentinel, ~10 ALU of segment-distance, two compares, done (no dither, no texture).
The kernel is paid only by fragments whose final alpha is fractional: the corridor's
gradient shell, mid-fade debris, cloaked prisms. Draw calls, batches, render queue and
collider count are unchanged; every prism stays in the same instanced batch (and the
ex-transparent materials now WRITE DEPTH and skip sorting, which is a small win, not a
cost). The one non-zero structural cost is unchanged: `_ALPHATEST_ON` on every prism
material makes prism fragments alpha-tested, which forfeits early-Z rejection for those
draws on tile-based GPUs. Prisms are unlit boxes with a trivial fragment shader, and the
alternative (per-prism transparent material swaps) is strictly worse, but it is a real
trade and it is the thing to measure if prism fill cost regresses. Reverting the corridor
alone is no longer one command — the fade-out and cloak paths now DEPEND on the clip
(their materials no longer blend), so a revert means re-converting those seven materials
to transparent as well.

**What it replaced.** `ClearPrisms` (deleted, with its prefab and the dead
`IVessel.AllowClearPrismInitialization()` opt-out gate): a per-vessel kinematic
Rigidbody + `CapsuleCollider` trigger that swapped each entered prism's `sharedMaterial` to
the team transparent material and wrote a `MaterialPropertyBlock` per tracked prism per
physics tick. It had been dead for a long time in three independent ways — the MPB never
reaches the instanced batch (§3.8 #2), its capsule sat on layer `TrailBlockOcclusion` while
prisms sit on `Default` so the collision matrix never paired them, and the Rhino prefab
still carried an override for a `prismLayer` field the script no longer had. Removing it
also removes 3 trigger colliders + 3 kinematic Rigidbodies from the vessel fleet
(Rhino/Dolphin/Serpent) and the `OnTriggerStay` traffic they generated against every prism
they overlapped.

### 4.7.1 The second citizen of §4.7 — the Dolphin's Echo Sight (shipped 2026-08-14)

The corridor is a platform LAW; this is not. It is one vessel's ability, held on a trigger and off
for everyone else. It is recorded here because it is the **second** use of §4.7's sanctioned shape,
and it demonstrates the shape generalises: a view-dependent prism visual that is a *feature* rather
than a law still gets exactly one global-uniform publisher and zero per-prism CPU.

While a Dolphin's pilot holds the sight, every prism standing inside the volume their next crystal
blast would sweep lights up. `PrismLit` (named `PrismDestructionSight` until the LIT fundamental
promoted it — `Docs/LIT.md`) publishes the viewer's OWN sight as five
globals per frame (apex, sweep axis, gape axis,
`(height, coreRadiusPerUnitDepth, halfLengthPerUnitDepth)`, strength);
`PrismDestructionSight.hlsl` runs the containment test **once per prism** — at the prism's own
origin, read from the object matrix, which is the exact point `AOEConicSweepQueryJob` tests — spliced
into BlockGraph and ExplodingBlockGraph by `Tools/Shaders/wire_prism_destruction_sight.py` — the
same census the corridor covers, for the same reason (a prism material that cannot light up is a
hole in a targeting aid).

Four properties worth carrying to the next one:

- **The tested volume is not re-derived.** `ExplosionHelper.TryResolveConicVolume` builds it from
  the authored scales, the live energy read and the Space multiplier the *detonation* uses, and the
  HLSL transcribes `AOEConicSweepQueryJob.Execute` literally, capsule-segment clamp included. A
  preview carrying its own copy of that arithmetic drifts the first time anyone retunes a scale, and
  a targeting aid that lies is worse than none.
- **It ADDS light, it does not tint.** Replacing colour lands in the domain palette's space and
  reads as "this prism changed team"; adding reads as "this one is lit up", which no tier's palette
  means. The prism graphs are Unlit and carry no Emission block, so additive-into-BaseColor is how
  emission is expressed — which is why it splices exactly like `PrismOcclusionFade`, taking the
  graph's own value in and handing the composed value back rather than overwriting.
- **It composes with the corridor for free.** The corridor dissolves *coverage*, not colour, so a
  highlighted prism standing in the corridor thins out like its neighbours instead of punching
  through the ship. Two §4.7 consumers on the same graph do not interact, because they write
  different channels of the same surface description.
- **N simultaneous publishers are still ONE publish** (added 2026-08-19, when the sight became
  visible to every player). Other pilots' sights ride a fixed bank of four array slots — packed once
  per frame in `LateUpdate` from a frame-stamped registry, four `SetGlobalVectorArray` calls plus a
  count, *regardless of how many are aiming* and skipped entirely when none are. The shape
  generalises from one volume to a small bounded set without becoming per-instance: what §4.7
  forbids is per-PRISM CPU, and a bank of N globals is still O(1) in prisms. Two mechanics fell
  out of the bounded bank that a future one will need too — the array must be declared **at file
  scope in the HLSL** (Shader Graph has no array property type, and this is also why the change
  needed no graph edit at all) and **outside every CBUFFER** (an array inside `UnityPerMaterial`
  breaks SRP batching); and the count uniform must be the master sentinel, since unpublished
  globals read as zero and that has to mean "loop does not execute".

- **A per-PRISM fact the shader needs is a STATE bit, not a stamp** (added 2026-09-28). A
  super-shield inside the own cone glows in the danger colour, because the blast ENDS there — and a
  super-shielded prism wears the plain team material, so no per-material value can say what it is.
  The answer is one Hybrid-Per-Instance float (`_PrismSuperShielded`) written once at the shield's
  engage and once at its drop, owned by `Prism` so it survives the companion entity being re-minted.
  Not a global (it differs per prism), not a per-frame write (it only changes when the state does).

Mechanic and tuning: `_Scripts/Controller/Vessel/R_VesselActions/DOLPHIN_CRYSTAL_SEEDING.md`
(§14 for the peer channel, §16 for the blocker mark).

### 4.7.2 The third citizen of §4.7 — the Urchin's cradle (shipped 2026-09-16, re-cut 2026-09-22)

Like the Echo Sight, not a law: one vessel's ride feel, live only while that vessel is attached.
It is recorded here because it is the first §4.7 consumer that moves **VERTICES** rather than
colour or coverage, and it shows the shape holds for a deformation exactly as it held for a tint.

While an Urchin **rides** a prismscape — attached, with a live ride kernel under it; not launched
off a ribbon's end, not in free flight — the mass around it **DRAPES** over the hull. Every vertex
within `drapeReach` of the hull's SURFACE slides along its own radius toward that surface: mass
INSIDE the hull closes onto it (the wrap — a prism the Urchin is buried in envelopes it instead of
clipping through it), mass just outside RISES to meet it (the lip), and mass past the reach is
perfectly still. The pilot reads it as the mass they are grinding cradling them.

**The two rounds this replaced are the finding.** The first cut moved whole prism FACES; the
second moved individual WEDGES (the four triangles fanned from a face's centre on `Prism.asset`),
with the nearest wedge landing on the hull's surface, its three neighbours coming partway by a
continuous adjacency max, and everything else bit-identical. Both were faithful to the request as
written, both were proven correct by the harness, and both read on screen as **facets hinging** —
*"this looks terrible"*, then, after a 10x tone-down, *"this effect looks really bad to the point i
put this down and let this branch go stale."* The lesson generalises past the Urchin: **a
deformation is only as smooth as the surface it moves, and 24 triangles is not a surface.** No
rigid per-triangle motion and no amount of tuning could have fixed it, because a turning facet is
what 24 triangles can express and nothing else. The fix is more surface and a smoother map.

**So a handful of prisms get more surface.** `HighPolyPrismMesh` builds the identical solid —
a unit cube of the same half-extent, per-face flat normals, the same face-local UV0 — subdivided
into `subdivision²` quads per face (3,072 triangles at the shipped 16 against the authored 24), and
`PrismCradle`'s residency pass hands it to the prisms near a riding hull through the platform's own
shared-mesh handoff (`Prism.SetRenderMeshOverride`). **That is not a §1 violation and the distinction
is the one worth stating: a mesh override is FINAL at the instant it is applied — a state change,
exactly like a shield engaging — not an animation.** The animation is still `f(one global uniform)`
with zero per-prism CPU per frame. Three properties make the swap invisible and affordable:

- it happens where the drape **provably cannot have moved anything** (`residencyMargin` beyond
  `hullRadius + drapeReach`), so a prism changes geometry only while every one of its vertices is
  still exactly where the authored mesh put it;
- the mesh is **SHARED**, so the resident prisms stay in one instanced batch instead of minting a
  mesh and a draw call each (the rule CLAUDE.md's exotic-visual handoff already records);
- it is **BUDGETED** (`maxResidentPrisms`, 24 — ~74k triangles at the shipped subdivision), and the
  nearest prisms win.

`PrismCradle` (`_Scripts/Utility/`) publishes a bank of `PrismCradle.Slots` (4) global slots once
per frame from `LateUpdate` — `_PrismCradleCentre[i]` (hull centre + radius), `_PrismCradleWeight[i]`
(eased strength) and `_PrismCradleParams` (drape reach, exponent, live count) — from a frame-stamped
registry that `PrismCradleSource` (ensured on every Urchin by `GunVesselTransformer.Initialize`,
gated on `GunVesselTransformer.IsRiding`) reports into from `Update`, and reconciles residency in
the same pass. `PrismCradle.hlsl` runs the deformation in the VERTEX stage, spliced **last** on
both live graphs' `VertexDescription.Position` and `.Normal` by `Tools/Shaders/wire_prism_cradle.py`
(the same census as the corridor, the sight, the jiggle and the flight clock, for the same reason;
the three sibling wirers that pinned the old tail walk through the cradle node). Tuning:
`Resources/PrismCradleConfig` (`PrismCradleConfigSO`). Proof: `Tools/Shaders/verify_prism_cradle.py`
compiles the SHIPPED HLSL with clang++ and holds ten properties over randomized inputs under a
(3, 1, 6) model scale, including a negative control.

Six properties worth carrying to the next one:

- **Live data, so a global — even for geometry.** "Where is the hull relative to this prism" fails
  §1's dividing question (the GPU could not have known it at any stamp), so a per-prism stamp is
  impossible and a per-prism CPU pass is the thing the law forbids. The request's "every prism in
  range has its material updated with the vessel position" is satisfied LITERALLY, for all of them
  at once, by publishing the position ONCE. The hull's RADIUS travels beside the centre only
  because a slot is one float4; it is measured once (`PrismOcclusionCorridor.
  MeasureCircumscribedRadius`, the corridor's own hull measurement) or authored, never per frame.
- **The whole deformation is ONE LINE, and that is why it reads as fabric.** With `rad = p − U`,
  `d = |rad|`, `s = d − R`: `p' = U + (rad/d)·(d − s·k(s)·w)`. Inside the hull `k = 1`, so at full
  strength the vertex lands exactly on the surface; outside, `k` falls from 1 at the surface to 0
  at `drapeReach`. No adjacency, no per-triangle case, no facets, no bake, no TEXCOORD — the map
  is a pure function of world position and world normal, so it is correct on ANY mesh: the
  high-poly copy, the authored 24-triangle prism just outside the residency band, the built-in
  cube, the shield octahedra, the exploding debris. There is no geometry it can be wrong about.
- **There is no seam because the falloff is C1 at BOTH ends.** `k = (1 − smoothstep(0,1,t))^e`
  with `t = s/reach`: smoothstep's derivative vanishes at 0 and 1, so the displacement, its first
  derivative AND the normal correction are all exactly zero at `s = drapeReach`. The reach is the
  width of the lip, not a cutoff. (The exponent is floored at 1 because `(1−S)^(e−1)` diverges at
  the far edge below that — the one place the shaping dial can put a crease exactly where the
  effect is supposed to vanish without one.)
- **The normal is the map's ANALYTIC inverse-transpose, and the cheap alternative is a trap.**
  In the radial/tangential frame the differential is `diag(a, b, b)` with `a = f'(d) = 1 − w(k +
  s·k')` and `b = f(d)/d`, so `n' = normalize(dir·(n·dir)/a + (n − dir·(n·dir))/b)`. The obvious
  shortcut — lerp `n` toward `dir·sign(n·dir)` — pops discontinuously wherever `n·dir` crosses
  zero, which on the SIDE faces of the very prism the Urchin is riding is a line straight down the
  middle of the effect. Note `a → 0` at full strength inside the hull is CORRECT rather than
  degenerate: a patch flattened onto a sphere has the sphere's normal, and the guarded `1/a` is
  what delivers it.
- **A differential claim is proven by CONVERGENCE, not by a tolerance.** The harness deforms a tiny
  triangle in a face's plane and compares its geometric normal to the one the shader returns at the
  centroid — but a flat patch of ANY size disagrees at second order in its size, so a single
  tolerance only measures which patch was chosen. (Measured, and it cost a debugging round: at a
  fixed 0.02 u patch the worst disagreement was 0.71, which looks exactly like a broken Jacobian.)
  The assertion is that **halving the patch quarters the error** — shipped: 0.32 → 0.10 → 0.026 →
  0.0058 — which is the signature of an exact first derivative and nothing else. The negative
  control rebuilds the file with the radial term neutered and the error **plateaus** at 0.74
  instead of converging. General rule: *when the claim is "this value is a derivative", assert the
  convergence RATE; a wrong derivative converges to a constant and a tolerance cannot tell them
  apart.*
- **Strength is EASED, never switched** (0.25 s in, 0.4 s out), and the map is affine in the weight,
  so a half-engaged cradle is the same drape at half depth rather than a differently-shaped one.
  A bare on/off would snap every vertex in the band on one frame.

**Three stated limitations.** (1) The ride is simulated on the machine that owns the vessel (the
owner, or the host for an AI): a remote replica's transformer is inactive and never attaches, so a
remote pilot sees no cradle around another player's Urchin — ride state does not replicate today.
(2) The spatial index keys prisms by their CENTRE, so a very long prism whose centre is outside the
residency radius but whose end pokes inside is not made resident. It still drapes — the shader
knows nothing about residency — just at the authored mesh's resolution: **coarse, never wrong.**
The same applies to subdivision, which is in PARAMETER space, so a 60×1×1 lattice strut is 60×
coarser along its length than across it; the prismscapes an Urchin actually rides are modest.
(3) Entities Graphics culls by the prism's `RenderBounds`, which a per-frame global cannot expand,
so a prism whose bounds are just off-screen can carry a draped face that should be on-screen; the
ride camera sits 6.7 u off the hull looking at it and the reach is a few units, so in practice the
band is near the centre of the frame. Neither the look nor the residency cost has been seen on
screen: **nothing here has been run in the editor** — the wiring is machine-validated, the HLSL is
executed by the harness, and the C# is Roslyn-checked against a transcribed stub harness; the LOOK
is a playtest away.

Mechanic and tuning: `_Scripts/Controller/Vessel/R_VesselActions/URCHIN_TRAIL_RIDER.md` § "The
cradle".

### 4.7.3 A fourth citizen was BUILT and is NOT shipped (2026-09-24 → 2026-09-25)

A travelling **ripple** — a thin shell of rippled prisms sweeping outward through the mass
around a source — was built on this shape, carried by four different things over six playtests,
and **removed from the branch** with the paradigm it was proving. Nothing in the project ships
it and no code, asset, graph node or gate refers to it any more; the only thing it left behind
is what it TAUGHT, which lives in `.claude/skills/prism-morph` §13 as a retirement record
because those findings belong to the family rather than to that one effect. The three worth
knowing before building the next member: a **residency selector is a claim about where the
field lives** (the cradle's decays with distance, a travelling shell's does not, and the two
are identical in code); a morph has **three** budgets and not one (how big, how long, and how
much of its life at full size) and the one you may spend depends on who owns the clock; and an
effect **strong enough to be an EVENT stops being one the moment it is continuous**, which no
measurement will tell you.

### 4.7.4 The fifth citizen of §4.7 — the black hole's WARP (built 2026-10-07, not yet playtested)

Not a law: a world object's signature, live only while a black hole is. Recorded here because it is
the second §4.7 consumer that moves VERTICES, and the first whose source is not a vessel — a spawned
`BlackHole` (`Docs/BLACK_HOLE.md`), which also MOVES the prisms around it through the ordinary
movers contract (§1 "Animation vs. live gameplay data", §3.6). The two halves are deliberately
separate systems: the FIELD changes where mass is (gameplay data — colliders, index, entity), the
WARP changes only how it is drawn, so the bend can be tuned, switched off or judged on look without
touching the physics.

Mass near a horizon is drawn TIDALLY STRETCHED — spaghettification, from the physics. The tidal
tensor a freely falling body feels near a Schwarzschild hole is exactly `(GM/r³)·diag(2, −1, −1)`;
a prism that yields to it for a response time τ is drawn with log-stretch `ε = GM·τ²/r³` along the
line to the hole and `−ε/2` across it, applied as ONE affine map per prism about its own centre (its
object origin). Volume is conserved exactly (det = 1), every stretch is positive so it never folds,
the centre stays put (tides deform; the FIELD moves mass), and because it is affine the authored
24-triangle prism represents it exactly — **no residency, no high-poly mesh**. The normal is the
map's inverse transpose, also exact. The harness measures the tensor number for number at 1.5–5 r_s,
the 1/r³ falloff, `ε_h ∝ 1/M²`, volume, the ceiling and the normal, with a negative control that
switches the normal correction off (`Tools/Shaders/verify_prism_gravity_warp.py`).

**Superseded 2026-10-08:** the first cut was the cradle's shape with a STRAIN, `p' = U + dir·d·(1 − w·k(s))`
— every vertex slid toward the singularity by a fraction of its distance. That was a second, invented
pull on top of the real one, and with `k` flat at the horizon its stretch PEAKED mid-reach and was
zero at the horizon — the opposite of a tide. It needed its own 32 × s12 high-poly residency because
a per-vertex radial map bends a flat face.

`BlackHoleWarp` publishes `_PrismGravityWarpCentre[4]` (centre, r_s) / `_PrismGravityWarpWeight[4]`
(GM·τ² eased by the hole's weight, reach) / `_PrismGravityWarpParams` (ln of the stretch ceiling,
live count) once per frame from the registry's one driver (order 29500). The
node (`PrismGravityWarpDeform`, `PrismGravityWarp.hlsl`) is spliced IMMEDIATELY BEFORE the cradle on
both live graphs by `Tools/Shaders/wire_prism_gravity_warp.py`, anchored structurally on "the morph
that feeds the vertex blocks" — the cradle stays last, and all sixteen sibling wirers still pass. A
separate node rather than a map kind inside `PrismCradle.hlsl` (the prism-morph skill's preference),
weighed on ownership: a world object and one vessel's ride feel never legitimately fight over a vertex.

Three things worth carrying: **when the morph depicts physics, derive it — do not shape it** (the
first cut's hand-shaped falloff put the strongest stretch in the wrong place, which no tuning of its
dials could fix, and the derived map turned out cheaper, exact on 24 triangles, and residency-free);
**gameplay motion and the morph can share one source** so long as they are
two systems with two budgets, and the morph never reads anything the field did not already make
true; and **a hole that despawns keeps publishing a falling weight** while the field has already
stopped pulling — only the photons ease.

### 4.8 The shield morph — the last CPU ticker (shipped 2026-08-15, B4)

Both shield tiers animated their per-face **engage bloom** and **disengage shatter** by
rebuilding a mesh on the CPU every frame, driven by `PrismOctahedronShieldManager` — the
one remaining sanctioned per-frame prism ticker, and the last ❌ in Phase B. Both are now
`f(clock, stamp)`; the manager is **deleted**.

**The one thing a vertex shader cannot derive is which face a vertex belongs to.** That is
the whole problem, and the whole fix: `OctahedronMeshGenerator` / `StellatedOctahedronMeshGenerator`
now bake each vertex's own **face centroid** into **TEXCOORD1** (`FaceCentroidUVChannel`,
one constant shared by both tiers). With it, both animations are the same two-term
expression the CPU used, evaluated per vertex:

```
engage  (Direction >= 0):  p = centroid +      t  * (v - centroid)
shatter (Direction <  0):  p = centroid + (1 - t) * (v - centroid) + t * Offset * n
t = smoothstep(0, 1, saturate((clock - StartTime) / Duration))
```

Four properties carry it, all Hybrid Per Instance: `_ShieldMorphStartTime`,
`_ShieldMorphDuration` (0 = unstamped = render the mesh as authored),
`_ShieldMorphDirection`, `_ShieldMorphOffset`. (Since §4.8.1 the DISENGAGE no longer
stamps them at all — the shatter is ordinary explosion debris — so in practice only the
engage bloom drives this morph, plus, since §4.8.3, the QUIET drop's fold, which stamps the
shatter direction with offset 0.) `PrismShieldMorph_float` lives in
`PrismClockAnimation.hlsl`; `Tools/Shaders/wire_prism_shield_morph.py` wires **both**
live-prism graphs (BlockGraph + ExplodingBlockGraph — the same census as the corridor and
the flight clock, because `TransparentPrismMaterial` rests on the latter).

Five properties of the result are worth carrying to the next migration:

- **The settled mesh IS the morph mesh, so the shield never leaves the instanced path.**
  The audit sketched a second "anim variant" mesh per quantized geometry; none is needed,
  because at `faceScale = 1` the expression is the identity. That collapses the whole
  exotic-visual window: `SetRenderMeshOverride(sharedMesh)` at engage is now the *only*
  render call, `SetExoticVisualActive` is driven to **false** and never to true, and a
  batch of same-size shields stays ONE draw through the entire animation instead of each
  prism minting a unique mesh (and therefore a unique draw call) for 0.35–0.7 s. The
  handoff contract itself is unchanged and still load-bearing — a bare `MeshFilter` swap
  still renders nothing.
- **Everything is final at t = 0.** `Engage` applies the whole shielded pose — collider,
  mass, material, shared mesh, render handoff — and only then stamps. There is no
  scheduled completion callback at all: the shader clamps at `t = 1`, which is exactly the
  settled shield, so a finished bloom needs nothing done to it. The stamp is only ever
  *cleared*, and only where it must be — at disengage (the entity has gone back to the
  prism's own box mesh, which carries no centroids, so a live stamp would collapse that box
  toward the object origin) and on pool reuse (`ClearPrismStamps`).
- **The shatter is batched pure-entity debris, not a child GameObject** — and since
  §4.8.1 it is not this morph at all: the shards are ORDINARY explosion debris on the
  §4.6 carrier's explosion family. The prism itself is back on its box the instant the
  shield drops, so the shards are necessarily a separate visual; `PrismShieldShatter`
  queues a frame's disengages per shield mesh and spawns them through
  `SpawnExplosionDebrisBatch` with the debris pipeline's own material, the shield's team
  palette riding per-entity colour overrides. This morph's shatter direction survives in
  the properties, and one caller stamps it: the quiet drop of §4.8.3, with offset 0, on a
  mesh built so that the same stamp opens the prism's box.
- **A shatter is never cancelled.** The old `StopShatter()` deleted visible, mass-shaped
  geometry mid-flight on a re-engage — the thing "nothing pops out of existence" forbids.
  Re-engaging now lets the old shards finish while the new shield blooms.
- **`AnimationCurve` retired — exact for the fleet, a deliberate change on two prefabs.**
  `AnimationCurve.EaseInOut(0,0,1,1)` is a Hermite with **zero** end tangents, which IS
  `3t² − 2t³` = `smoothstep`. That is not an assumption: Unity's own serialization of the
  same constructor writes `inSlope/outSlope: 0` (cross-checked against
  `SpaceCrystalAnimator.shrinkCurve` on `MassSharkFauna` / `MassBrittlestarFauna`). Every
  shield whose component is added at runtime by `PrismStateManager.Awake` — i.e. every
  prism in the game except the two below — is therefore reproduced **exactly**.
  **The exception, stated rather than glossed:** `BlueBlock.prefab` (live in three
  multiplayer scenes + both Recording Studios) and `OctahedronShieldTest.prefab` serialize
  a HAND-ALTERED curve with end tangents **2** — `2t³ − 3t² + 2t`, fast-slow-fast, the
  opposite shape, deviating from `smoothstep` by up to **0.192** at t ≈ 0.2/0.8. Those two
  now ease like the rest of the fleet. Keeping them would have meant a per-instance curve
  parameter for one prefab's drift; and since the C# fields are deleted, the authored
  deviation would not have survived the next save of either prefab anyway. `smoothstep`
  is also what every other clock transition already uses (`PrismColorLerp`).

Gate: `PrismShieldMorphTests` (edit-mode, assets only) checks the baked centroids against
the retired CPU formula, the Hybrid-Per-Instance wiring and UV channel on both graphs, that
the ticker file is gone, and that neither shield has grown an `Update` / coroutine / tween
or a CPU mesh rebuilder. `FrogletTools > Ecology > Prism Animation > Validate Clock Wiring`
covers the same properties from the compiled-material side.

---

### 4.8.1 The shield shatter IS the prism explosion (final form 2026-08-24)

**A dropped shield sheds its faces as ordinary prism-explosion debris.** `Disengage`
spawns ONE explosion-debris entity through the exact path a dying prism's pieces take —
`PrismShieldShatter` groups a frame's disengages per shield mesh and calls
`SpawnExplosionDebrisBatch` with the debris pipeline's own material — so the shards get
the same clock stamps, the same whole-body flight along the breaking impulse
(`PrismExplosionClock`), the same per-face rotate-away (`RotateFacesAlongAxis`), the same
UV0-anchored erosion wipe and fade, at the same `PrismExplosion.DefaultDuration`, with
the same velocity clamp band, as base debris. The only differences are the ones that
SHOULD differ: the mesh (1 triangle per octahedral face where the cube carries 4 per
side) and the palette (the tier the shield was SHOWING, carried per-entity exactly as
death debris carries a dying prism's tier colours). The palette is a
`GetPrismKindColors` LOOKUP passed down by `PrismStateManager.GetShedColors` — the same
source as `PrismFactory`'s death debris — never a read of the renderer at disengage
time: every state change binds its END-STATE material before it disengages
(gameplay-final-at-start), so by then the renderer already wears the INCOMING tier and
reading it painted every shard in plain colours. The octahedron sheds the Shielded
pair; the stellation sheds the Plain pair, because it deliberately wears the opaque
plain team material (a SuperShielded-tier lookup would hand it colours it never wore).
With no pair supplied (the standalone rig, the ContextMenu toggles — where nothing
repaints), `RequestShatter` still reads the renderer, which is correct there. `Prism.Damage`'s shield-shed branch
forwards its impact vector and true-velocity ceiling — `DeactivateShields(impactVector,
debrisSpeedLimit)` — so armour knocked off a prism flies on precisely the terms the prism
itself would have; an impactless disengage (an arena teardown, a herbivore stripping
armour, `Prism.Consume`) degrades through the same `GeometryUtils.ClampMagnitude`
zero-vector fallback to the same quiet up·minSpeed puff an impactless prism death gets.
Nothing is authored per shield any more: no shatter
duration, no fly-out offset, no speed cap — the base effect owns all of it, and the two
death visuals cannot drift apart because they are one visual.

**A TIMED pop is the one disengage with no breaking force, and it carries HALF the blow
that shielded it** (2026-08-24). ⚠ **The explosion is no longer one of its producers**
(2026-09-18): an own-domain blast passthrough is now said with LIGHT rather than with a
2-second shield on every prism (`Docs/LIT.md`), so nothing in the game raises a TIMED
shield with a blow behind it any more and every timed pop takes the impactless
`minSpeed`-in-a-random-direction branch below. The mechanism is kept, and the two timed
producers that remain — a prism leaving a crystal's trigger (`Prism.OnTriggerExit`, 2 s)
and a projectile's `Shield` impact effect (0.5 s) — are exactly the "raised with no blow"
case it already handles. The paragraph stays because the plumbing does, and because it
records why a timed pop must not be silent. The temporary shield existed to stop a blast
reading as clipping: an explosion meeting its own domain's mass shielded the prism instead
of passing through it, so the hit read as ACCEPTED. The pop that ends that shield therefore has to
read as a pop — and it is exactly the case with no impact vector to forward, so on the
zero-vector fallback above every shielded prism in a blast drifted its shards straight up
at `minSpeed`, in lockstep, a beat after the explosion. Both explosion paths now hand the
shield the blow's magnitude and ceiling as they raise it — `ExplosionImpactor.
ExecuteCommonPrismCommands` and its Burst twin `PrismSpatialIndex.ResolveExplosionHit`,
both as `Impulse.Speed × Impulse.Inertia` (`CalculateImpactVector` is `Impulse.Along(unit)`,
so the two are equal by construction and neither spends a root) — `PrismStateManager` holds
them for the life of the shield, and `ExecuteTimerDeactivation` sheds along
`Random.onUnitSphere × (speed × 0.5)` with the blast's own `DebrisSpeedLimit`.

Three things about that are load-bearing. **Half**, because the blow was absorbed: the pop
is an echo of the blast, not the whole blast arriving late. **The ceiling has to ride
along**, or the halving never reaches the screen — every AOE impulse sits far above the
explosion prefab's authored 33.33 u/s clamp (§4.6), so full and half both saturate to one
speed, the same trap `ExplosionImpulse` exists to prevent. **The DIRECTION is randomized
rather than remembered**, because by the time the timer fires the impact vector's direction
is a lie: re-using it fans a whole blast's shields outward in one coherent sheet with no
visible cause. A shield raised with no blow behind it (an ability, a skim, a spawner) still
pops at the debris band's authored `minSpeed`, now in a random direction. Cost is two floats
of state on `PrismStateManager` and one `Random.onUnitSphere` at the pop — the shed itself
is unchanged, still ONE clock-stamped batched debris entity on `PrismTimerManager`'s single
scheduled swap.

**The port lives in the MESH, never in the pipeline.** ExplodingBlockGraph's vertex chain
and fade are pure per-vertex functions of mesh attributes, so making a new shape explode
correctly means authoring the attributes the cube has:

- **UV0** — the face-local frame `PrismErosionFade` wipes across (our isoceles unit-square
  triangle per face; each face's frame is oriented differently in object space, so the
  fronts run in different world directions per face — the cube's own mechanism);
- **flat per-face normals** — one of `RotateFacesAlongAxis`' two rotation axes via
  `cross(velocity, n)`;
- **flat per-face TANGENTS** (`dP/dU` of the UV frame, `normalize(v1−v0)`) — the
  subgraph's other rotation axis. This was the one attribute the shield meshes lacked, and
  its absence is exactly why the original "faces don't rotate away" report existed: a
  missing tangent hands the subgraph a zero axis and the rotation silently degenerates.
  The edit-mode suite (`BothGenerators_BakeTheDebrisAttributeSet`) now gates all three.

TEXCOORD1 (the face centroid) stays for the ENGAGE bloom — the one shield-specific
animation that remains, and it is not a shatter: `PrismShieldMorph` still stamps the
per-face bloom on the prism's own entity, unchanged from §4.8.

**The record of how it went wrong, kept so nobody re-walks it.** Four bespoke shapes
shipped before the port, each fixing the previous one's symptom:

1. *An HLSL re-expression* of drift + tumble inside `PrismShieldMorph_float`, justified at
   the time by "RotateFacesAlongAxis is not on BlockGraph and needs a tangent the shield
   meshes do not carry." Both facts were true; the conclusion was wrong — the answer to a
   missing attribute is to AUTHOR the attribute, and the answer to the wrong graph is to
   put the shards on the right one.
2. *A duration/pressure retune* of that bespoke effect toward the base's numbers —
   convergence by imitation, which drifts, instead of by identity, which cannot.
3. *A mirrored back-face mesh bake* to fix the back-face fresnel the open shards exposed —
   machine-verified per-vertex and still wrong on screen: under `Cull Off` both coincident
   copies rasterize, and reversed-winding coplanar triangles z-fight (per-vertex proofs
   are structurally blind to rasterization phenomena). Reverted.
4. *A BlockGraph erosion splice + a FresnelPower4 two-sided edit* — both deleted with the
   architecture that needed them. The fresnel's authored back-face branch
   (`x = N·V > 0 ? N·V : (N·V+1)·0.2`) is the BASE debris' own back-face look, and the
   base looks right; it was never the defect.

The governing rule, an instance of "favor emergent systems" applied to VFX: **when the
base effect already looks right, port the mesh into the pipeline, never the pipeline into
the mesh.** Every bespoke re-expression is a second implementation of a look that must
never drift from the first.

Net shader delta of the final form: **zero** — BlockGraph, ExplodingBlockGraph,
`PrismClockAnimation.hlsl` and `FresnelPower4.shadersubgraph` are byte-identical to
bleeding-edge. The change is two mesh generators, the debris hand-off
(`PrismShieldShatter` → `SpawnExplosionDebrisBatch`, with `PrismDebris.TryGetExplosionConfig`
exposing the one config both producers must share), and the velocity plumbing from
`Prism.Damage` down. `CSLogChannel.PrismShieldShatter` logs one line per queued disengage
(off by default; FrogletTools > Toolbox > Logging).

### 4.8.2 The face pivot comes from the MESH (shipped 2026-08-25)

§4.8.1 put the shield shards on ExplodingBlockGraph and authored the attribute set the
graph reads. It left one thing un-ported: a **constant inside the pipeline that is itself
a measurement of the cube.**

`RotateFacesAlongAxis` rotates each face about a pivot it derives —

```
Pn    = dot(P, N) * N            the foot of the perpendicular from the object origin
                                 onto the face's plane
slide = 0.5 * (0.5 + Spread) * T a fixed step along the face TANGENT
pivot = Pn + slide               the rotation is rot(P - pivot) + pivot
```

— and the `0.5` in `slide` is not a fact about faces. It is the prism CUBE's geometry: that
mesh carries twice a normal cube's triangles so every face is four isoceles wedges fanned
from a face-centre vertex, and a wedge's own centre sits half a face-half-width along its
tangent. `Pn + 0.25*T` therefore lands on the wedge at age 0 and the prism comes apart the way it is
supposed to. (The wedges do not "spin in place": the slide grows with the explosion's amount,
`(0.5 + Spread + A·ExplosiveSpread)·T/2` with `A = speed·t`, so each wedge slides outward along its
tangent linearly with age while turning by `A·ExplosiveRotation` — measured against the evaluated
subgraph by the Collision Burst Lab's parity gate, `Docs/Studios/COLLISION_BURST_LAB.md`.)

For a mesh whose faces are single triangles it is simply wrong, in two different ways:

| mesh | where the derived pivot lands |
|---|---|
| octahedron, cubic prism | exactly the centroid (the foot IS the centroid on an equilateral face) — then the slide pushes it off |
| octahedron, 20:1 trail slab | inside the face but **0.33 edge lengths** off centre |
| stellated octahedron | **OUTSIDE the triangle on all 24 faces**, up to 0.67 edge lengths |

The stella is the bad one and the reason is structural: its 24 faces are the lateral faces
of eight spike tetrahedra, and each group of three shares ONE tetrahedron-face plane — so
the perpendicular foot is that big triangle's centre, i.e. the hole between the three small
ones. A face spinning about a point outside itself reads as the shard being flung on a
lever rather than tumbling.

**The fix asks the mesh.** Both shield generators already bake the exact per-face centroid
into TEXCOORD1 for the ENGAGE bloom, and ExplodingBlockGraph already samples that channel.
The subgraph now lerps its pivot onto it:

```
pivot' = lerp(Pn + slide, FaceCentroid, CentroidPivotWeight)
```

implemented as a delta subtracted before the rotation and added back after it — which IS a
pivot shift, since the rotation is `rot(P - pivot) + pivot`. This is §4.8.1's own governing
rule applied one level up: **port the mesh into the pipeline, never the pipeline into the
mesh — and when the pipeline has hardcoded a mesh's shape, that constant is part of the
pipeline that has to give.**

**The weight is one Hybrid-Per-Instance float** (`_FacePivotFromCentroid`,
`PrismFacePivotFromCentroidOverride`), stamped 0 by `PrismDebris` and 1 by
`PrismShieldShatter`. It cannot be a material constant, because the two producers share
ExplodingBlockMaterial by design (§4.8.1) — that shared material is exactly what keeps the
two death visuals from drifting, so the mesh's face layout has to travel with the ENTITY
instead. The two alternatives both cost more and buy less: a shader **keyword** doubles the
variant count of a 70-node graph and is still per-material, so it needs a second material
anyway; a **duplicate graph** splits the batch AND forks the pipeline §4.8.1 exists to keep
whole. What shipped costs one float per debris entity and one `mad` in the vertex stage.

Four properties worth carrying:

- **At weight 0 the change is BIT-IDENTICAL.** `0 * finite` is exactly `0`, so the delta
  vanishes and the cube path is the pre-edit graph — measured, not argued
  (`Tools/Shaders/verify_prism_face_pivot.py` evaluates both files over 400 randomized
  vertices and reports max |delta| = 0). No prism retune, nothing to re-approve.
- **At weight 1 the map collapses to an exact rotation about the centroid**, algebraically,
  whatever `Spread` is doing — the delta cancels the whole `Pn + slide` construction. This
  matters because `SpreadValue` is a **Vector3** multiplied COMPONENTWISE by the tangent, so
  the legacy slide is not generally parallel to `T` and the legacy map is not a rigid
  rotation about any point at all. That is pre-existing behaviour, deliberately preserved at
  weight 0; do not "fix" it as a side effect of something else.
- **A SubGraphNode's input slot ids are `Guid.GetHashCode()` of the subgraph's property
  guids** — the XOR of the guid's four little-endian 32-bit words, serialized alongside them
  in `m_PropertyGuids` / `m_PropertyIds`. That is why the two new subgraph property guids are
  PINNED constants in the wirer rather than minted per run: change one and Unity recomputes a
  different id, silently drops the edge on import, and the fix evaporates while the file still
  reads as wired. `PrismFacePivotTests` asserts the shipped ids against the real
  `Guid.GetHashCode()`.
- **Nothing else in the pipeline moved.** Colliders, mass, spatial registration, the erosion
  wipe, the fade, the flight, the velocity clamp band and both shield generators' meshes are
  untouched; this changes which point a face rotates about and nothing else.

Gates: `python3 Tools/Shaders/wire_prism_face_pivot.py --check` (graph topology, idempotent —
so it is also the resolver if either graph hits a merge conflict),
`python3 Tools/Shaders/verify_prism_face_pivot.py` (the shipped subgraph's arithmetic, plus
the face geometry above re-derived from the generators' own construction),
`PrismFacePivotTests` (edit-mode: the per-instance declaration, the slot-id derivation, the
geometry, and both producers), and FrogletTools > Ecology > Prism Animation > **Validate Clock
Wiring**, which now requires `_FacePivotFromCentroid` on ExplodingBlockGraph.

### 4.8.3 The QUIET drop — a shield the world lowers folds back into its prism (2026-12-11, B4b; not yet seen in the editor)

§4.8.1 made every dropped shield explosion debris, which is right when something BROKE it.
A shield the world lowers on its own clock (`PrismStateManager.SetAmbientShield`, used by the
quasicrystal star shields, `Docs/ECOSYSTEM.md` §37.12) has no blow to show, and it happens
many times a second across a colony. Each debris drop costs a second, short-lived entity.
So an ambient drop **folds**: the faces close and the prism's own box opens out of them, in
place, with no second entity.

**The mesh carries both shapes, so the existing stamp does all of it.** `PrismFoldMesh.Get(shieldMesh)`
returns one shared mesh per shield mesh: the settled shield's vertices unchanged, plus the
prism's unit box (24 vertices, the same face basis, corners, normals and UVs as
`HighPolyPrismMesh` at its lowest subdivision) with the two position streams EXCHANGED. A box
vertex stores its face centre in POSITION and its true corner in TEXCOORD1, the channel the
shield keeps its face centroid in. Under the §4.8 expression that gives:

```
unstamped (Duration 0):        shield at its vertices, box collapsed to six points  = the settled shield
shatter direction, Offset 0:   shield  p = centroid + (1 - t) * (v - centroid)      closes
                               box     p = corner   + (1 - t) * (centre - corner)   opens
held at t = 1:                 shield collapsed to its centroids, box at its corners = the prism's box
```

No graph, no HLSL and no per-instance property changed. `PrismShieldMorph.StampFold` is the
existing `StampShieldMorph` call with `ShieldMorphShatter` and offset 0.

**Order of a quiet drop** (`PrismOctahedronShield.Disengage(quiet: true)` → `TryBeginFold`):

1. Stamp the fold on the companion entity. If there is no entity to stamp, nothing has
   changed and the drop falls through to the debris drop.
2. Move the entity to the fold mesh (`SetRenderMeshOverride`). Unstamped, that mesh IS the
   settled shield, so the swap cannot be seen.
3. `ApplyUnshieldedPose`: collider, mass and the renderer's own mesh are final now, exactly
   as on the debris drop. Only the entity's picture is still closing.
4. ONE scheduled settle at `foldDuration + 0.1 s` (`PrismTimerManager.ScheduleAction` with a
   static callback, so it allocates no closure): clear the stamp, then return the entity to the
   prism's own mesh. The stamp is cleared BEFORE the mesh changes, for the reason §4.8 gives.

This is the colour transition's shape (stamp, then one scheduled clear, §3.2), and like it
the settle changes no gameplay state. The entity-path stamp holds at t = 1, so a late settle
shows nothing.

**It falls back to the debris drop, never to a broken picture**, when any of these hold:

- `foldDuration` is 0, or `AmbientDropsFold` is off (`QuasicrystalStarShieldConfigSO.foldDrops`).
- The device has no Entities Graphics (`PrismRenderService.UsesMeshRendererStamps`, §4.11): a
  property-block stamp clears itself at t = 1, which on a fold mesh would put the shield back up.
- The entity's mesh slot is not holding this shield's own mesh (a super-shield or the Urchin's
  cradle has the picture).
- The shield mesh carries no face centroids.

**Overtaken, not cancelled.** A re-engage during a fold ends the fold without releasing the
slot and blooms from the settled shield; a disable or a pooled reuse releases it. The settle
releases the slot only if it still holds the fold mesh.

**Only ambient drops fold.** A shield broken by a pilot, a creature or gunfire sheds debris as
before; `quiet` is passed only from `PrismStateManager`'s ambient transition. The super-shield
(stellated) tier has no fold.

**Ambient danger (2026-12-11).** `PrismStateManager.SetAmbientDanger(bool)` is the same silent path
for the danger state, used by the breathing crystal (`Docs/ECOSYSTEM.md` 37.15), whose cages turn
struts dangerous and back on the world's clock. A shield it covers folds, as above. Not run in Unity.

**Also in this change (CPU only, same picture):** a colour transition with no completion
callback settles through a static callback, with no closure allocated per transition
(`MaterialPropertyAnimator.SettleClockColor`), and the engage bloom no longer builds its
diagnostic key string unless the diagnostic fires.

**Measured, and not measured.** A stand-in harness built `PrismFoldMesh` from the shipped
source for two prism sizes: unstamped it equals the settled shield with a zero-area box;
folded it is the unit cube (area 6, eight corners, faces on their normals, the box's
winding); 48 vertices and 20 triangles; the bounds hold both shapes. Nothing was run in
Unity: the look of the fold, that both swaps are invisible (this assumes the prism's own mesh
is the unit box `HighPolyPrismMesh` matches, as the cradle assumes), the frame cost of a
drop, and allocations per drop are hand tests in `Docs/UNITY_VERIFICATION_CHECKLIST.md`. The
star shields' ration (`maxChangesPerSecond`, 12) is unchanged until a profiler pass says it
can rise.

Gate: `PrismFoldMeshTests` (edit-mode, assets only): shared per shield mesh, the settled
shield when unstamped, the prism's box when folded, bounds across the fold.

---

### 4.9 The super-shield deflection jiggle (shipped 2026-08-15, C14)

Super-shielded mass is **fully invulnerable** — `Prism.Damage`, `Prism.Consume`, the Burst AOE
resolve and the physics-fallback AOE all bail on it, and `devastate: true` does not override that
(it only bypasses the *shielded* tier). The consequence was that a hit on super-shielded mass had
**no visual consequence of its own**: the impactor's sparks and SFX fired, the prism did not move,
and the deflection read as the shot having missed. This is that deflection, made legible.

**It is §1 ANIMATION, so it is a per-instance STAMP — not §4.7's global uniform.** The distinction
is the one §4.7 draws in its own words: a corridor fade is *view-dependent*, changing every frame
for every prism as the camera and ship move, and therefore can never be a stamp. A deflection is
the opposite — it is fully determined at the instant of the hit, so it belongs to the §1 animation
category and rides `_PrismClock` + three Hybrid-Per-Instance properties. The precedents to copy
here are C5 (`PrismFlightClock`) and B1 (`PrismGrowScale`), never `PrismOcclusionFade`.

**The motion is a struck body's free precession, applied per FACE.** Each face rotates about the
prism's **object origin** — so the stella's outer spike tips wag far while the core barely moves,
which is what makes it read as jiggly rather than as a rigid nudge — by an angle `amplitude ×
envelope(t)`, about an axis that lies on a cone about that face's own normal. The axis
**precesses** around the normal and **nutates** (the cone half-angle breathes between 0 and π/2),
at deliberately non-commensurate rates, so the face alternates between an in-plane twist and a
maximum tip while the tip direction revolves, and the pattern never repeats inside one deflection.

**Three things about it are worth not re-deriving:**

- **The randomness needs no stamped seed and no mesh channel.** Prism meshes are hard-edged — the
  box is 24 verts / 6 distinct normals, the super-shield stella 72 / 24, because
  `StellatedOctahedronMeshGenerator` splits per face for its own normals — so the object-space
  **normal IS the face id**. The object-to-world translation is a free per-prism seed (so a track
  lining under one blast does not shimmer in lockstep), and `StartTime` re-rolls every hit. This
  matters because **the stella carries neither tangents nor UVs**: the tangent basis is built
  branchlessly from the normal alone (Duff et al. 2017), never read from the vertex stream, where
  it would be zero.
- **The rotation happens in the locally-ISOTROPIC frame** (`position × objectScale`), because
  prisms are non-uniformly scaled — a trail slab is long and thin — and an object-space rotation
  seen through that scale is a shear that wags the long axis far more than the others. The normal
  is carried through the same frame *inverted*, because a normal transforms by the inverse
  transpose. This is the same correction `RotateFacesAlongAxis` already applies to the shatter
  spin on ExplodingBlockGraph, and the effect composes with it: on that graph the jiggle takes the
  shatter's rotated position and normal as its inputs rather than replacing them.
- **The envelope reaches EXACTLY zero at `t = Duration`** (the `(1 − u)` factor is what guarantees
  it), so the scheduled `ClearJiggleStamp` is invisible and a stamp that never gets cleared is a
  permanent no-op rather than a prism stuck mid-wobble.

**One gate, not four.** The `IsSuperShielded` early-return previously existed as four independent
copies — `Prism.Damage`, `Prism.Consume`, `PrismSpatialIndex.ResolveExplosionHit` and
`ExplosionImpactor.ExecuteCommonPrismCommands`. All four now route through
**`Prism.AbsorbSuperShieldHit(impactSpeed)`**, which returns true when the prism absorbs the hit.
A per-call-site copy is a rule you can forget to apply at the next damage source; route every new
one here. Note the AOE path still keeps its own `PrismFlags.IsSuperShielded` read, because that
flag is also what sets `shouldContinue = false` and stops the blast expanding past the layer.

**Gameplay is untouched.** No collider, volume, spatial registration, shell state, domain or state
flag changes — which is exactly why it is safe to fire from *inside* an invulnerability gate.

**Two scope calls, recorded so they are not mistaken for omissions.** (1) `PrismTeamManager.Steal`
carries a fifth `IsSuperShielded` early-return and is deliberately NOT routed here: a steal is a
different verb — an attempt to change ownership, not a hit that could have destroyed the mass — and
on every vessel whose skimmer container carries `SkimmerDamagePrismEffectSO` the same contact
already reaches `Prism.Damage`, so routing it too would only double-fire into the rate limit.
(2) The AstroLeague ball/field sweeps and `Fauna.IsShieldedMass` read the flag to *skip*
super-shielded mass before any hit is dispatched; those are filters, not gates, and there is no
deflection to show.

**A SKIM never deflects, on any vessel — verified by playtest and re-verified after the energy
sword landed.** Two independent reasons, and both are wiring rather than design:

1. Four of the five skimmer containers (Dolphin, Manta-overcharge, Sparrow, Squirrel) carry **no
   prism-damage effect at all**, so they never call `Prism.Damage` and cannot reach the gate.
2. The fifth — `SwordfishForceFieldSkimmerImpactorDataContainer` — carries
   `SwordfishSkimmerDamagePrismEffectSO`, which handles super-shielded contact in its own branch
   (`PopSuperShield` on an energized blade, `NotifyPopDenied` + `BounceBack` otherwise) and
   **returns before any `Damage` call** either way.

Note what case 2's *denied* path is: a blade striking hardened mass it cannot break — textbook
"hit but not destroyed". It does not currently deflect, because the sword ships its own denial
feedback (a recoil plus a denied cue). Whether those should compose is a design question for
whoever owns the sword, not something to wire in from this side.

This is worth stating explicitly because the opposite reads as obviously true: an effect SO that
funnels into `Prism.Damage` with no shield check does exist, so "a skim is a hit" is a plausible
inference — and it was wrong twice, once about the fleet and once again after a merge replaced the
generic effect asset with a branching one. **Whether a given contact deflects is a question about
that container and that effect SO's branches, never about this feature.** It is the same shape
CLAUDE.md already records for the prism-collision slow, which three docs asserted fleet-wide for
vessels that had no speed effect wired. Check the producer before repeating any such claim.

**Costs.** Zero per-frame CPU: one stamp per hit (rate-limited per prism, default 0.12 s — a swept
piercing projectile re-dispatches the same prism every frame it overlaps, a drone swarm re-queues
its meal every behaviour tick, and N concurrent blasts each resolve independently, so without the
gate a prism under fire would restart its envelope before it could visibly move and read as
*frozen*), one scheduled clear, and one `RenderBounds` reset+expand.

**The culling envelope carries the prism's SCALE RATIO, and that is not a detail.** Padding is
`radius × maxTilt × (max(lossyScale)/min(lossyScale)) × 1.25` (`PrismSuperShieldJiggle.CullingPadding`).
Sizing it off `radius × maxTilt` alone — the obvious formula, and what the first cut shipped —
under-covers every anisotropic prism, because the rotation happens in the world-proportioned
frame and is mapped back through `1/scale`. Measured against the shipped HLSL with a clang
harness, peak displacement as a multiple of `radius × tilt`: **0.98× at uniform scale, 2.73× at
(3,3,10), 4.64× at (12,2,2), 15.97× at (1,1,20)** — bounded by the scale ratio in every case.
The under-covered prism frustum-culls away mid-wobble at the screen edge, which reads as the
mass blinking out. The four rows are pinned by `PrismSuperShieldJiggleTests` so the formula
cannot quietly regress to the uniform one.

**The settle is guarded, not cancelled.** `PrismTimerManager.CancelScheduledActions` was once a
linear scan of a shared list, so cancelling per stamp would have made one blast over N
super-shielded prisms O(N²). It now marks an owner's entries stale without scanning them, apart
from an occasional heap compaction. The guard stays: the callback carries the stamp time it was
scheduled for and no-ops unless `Prism.LastSuperShieldJiggleTime` still matches. That check is O(1)
and also invalidates a settle left over from a previous life (a pooled prism is deactivated, not
destroyed, so the scheduler's destroyed-owner check does not skip it — `Prism.ResetState` clears
the stamp time).

**Tuning** is `PrismSuperShieldJiggleConfigSO` (`Resources/PrismSuperShieldJiggleConfig`): duration,
the tilt floor/ceiling and the impact speed that reaches the ceiling, both wobble rates, and the
spam gate. The *curve shape* stays in the HLSL, matching how C5 splits feel from easing.

---

### 4.10 The Rhino sword's SLICE — a death that is a CUT (shipped 2026-09-26, C18)

A prism the Rhino's energy sword destroys no longer bursts into debris. It is **cut along the plane
the blade swept through it** — the plane containing the blade's own axis and the velocity of the
part of the blade that made contact — and comes apart like fruit under a sharp knife: a crisp
white-hot seam at the instant of the cut, the two halves holding for a beat, then parting along
the cut and opening like a book about the trailing edge, each half showing a hot cut face that
cools to the domain's bright colour, and then each half **dissolving away from its sliced face**,
the cut going first and a ragged ember front marching out to the far end of the piece.

**It is a STAMP, not a §4.7 global, and that is the admission test answered, not dodged.** Every
input is known at the instant of the hit — the plane, the side each half is on, how hard the blade
was moving — and nothing depends on live data after it. So it is §1's ordinary shape: one stamp of
initial conditions per half, the GPU runs the course off `_PrismClock`, one scheduled retirement.
There is no per-frame CPU write to any piece and no §1 exception (contrast the implosion's moving
target). The shape is the explosion debris' (§4.6) exactly — requests queue during the frame, ONE
prototype-instantiate batch per frame spawns them (`PrismRenderService.SpawnSliceDebrisBatch`,
override set `Slice`), ONE batched destroy retires each expired batch (`PrismSlice.Sweep`).

**The high-poly prism is load-bearing, not decorative.** Each half is a pure render entity drawing
the SHARED `HighPolyPrismMesh` (subdivision 10), and a half is made by MAPPING the far side of the
prism's own skin onto the cut plane — the skin beyond the cut folds onto the plane and *becomes*
the cut face (`PrismSliceCut` in `PrismSlice.hlsl`). The map is a **central projection from a point
strictly inside the kept half**, which is what makes it exact for a convex solid: every ray from an
interior point through a far-side surface point crosses the plane inside the cross-section, and
every cross-section point is crossed by exactly one such ray, so the far skin maps BIJECTIVELY onto
the true cut face — no overhang past the real edge (an orthogonal projection's failure on any face
slanted to the cut), no holes, no fold; continuous where it meets the kept skin, so the half is
watertight. A vertex map is only as exact as the triangles it moves, so the one row of triangles
straddling the cut is where the fold is approximate: the rim is exact to ONE grid cell — half a
face on the authored 24-triangle prism (a crude wedge), a tenth of a face at subdivision 10. What
is left of that is closed by two fragment-stage rules: the skin's straddling triangles are clipped
exactly on the cut line (the interpolated REST depth is exact within a triangle), and the sliver
that opens between the skin's edge and the cap looks INTO the half, where every back face is shaded
as cut flesh with the cut face's own normal — the same colour and shading as the cap beside it. A
per-vertex FAR flag tells cap from rim: 1 on every moved vertex, so a triangle made wholly of them
interpolates to exactly 1 (cap) while a straddling one is below it everywhere but its far corner.
**This is the high-poly mesh's second consumer after the cradle (§4.7.2), and the first that is a
stamp rather than a global** — it uses the mesh and nothing else of the morph family (no residency
swap, no bank): the halves are born on the dense mesh, so there is nothing to swap invisibly.

**The plane is stamped UNNORMALISED so a depth is a world distance.** The CPU stamps `m = Mᵀ·n` and
`d = n·(Q − t)` for the unit world normal `n`, which makes `dot(m, x) − d` the WORLD signed distance
of an object-space vertex from the cut, exactly, under the prism's non-uniform scale. So the
dissolve depth, the fresh-cut seam width and the half's full depth are world units with no
per-fragment matrix work, and a long thin slab dissolves like a cube does. Projecting in object
space is identical to projecting in world space because an affine map preserves lines and ratios
along them.

**The motion is rigid and provably non-interpenetrating.** `world = Pivot + Rot(axis, θ·Open(u))·(rest
− Pivot) + Away·sep·Separate(u) + drift·Drift(u)`, the three envelopes exponential approaches (the
drift one is a velocity under linear drag, so the halves are carried along the swing and coast to a
stop). The CPU puts the hinge on the half's most-TRAILING point along the blade's travel, dropped
onto the cut; every point of the half is then at or ahead of the hinge, so a rotation of up to 90°
toward "away" can only carry points further from the twin, never into it. Both properties are
asserted — rigidity and the half-space bound in `verify_prism_slice.py`, the hinge rule against the
C# that stamps it in `PrismSliceTests`.

**The dissolve.** Each fragment's place in the dissolve order is its depth into the half as a
fraction of the half's full depth (0 on the cut face — every cap vertex — 1 at the deepest point),
roughened by world-scale value noise. The front is a HARD edge with an ember band behind it (the
house style; a dithered dissolve reads as the corridor's view effect), leaning toward the fresh-cut
white so it reads as a front against flesh that is already past the bloom clamp. The window ends
`dissolveEndMargin` of the life before retirement and overshoots progress 1, so the retirement never
beats the wipe (continuity of existence).

**It obeys the occlusion corridor (§4.7).** The halves are born exactly where the blade kills —
beside the Rhino's own hull — so they are the one death visual most likely to occlude the ship. The
shader includes `PrismOcclusionCorridor.hlsl` and clips through `PrismOcclusionFadeDebris_float`, the
same entry point ExplodingBlockGraph uses (no collider, so no nose clearance to buy), in all three
passes so depth and colour agree.

**Why a hand-written shader rather than a graph.** Three things the graph cannot give: the face side
(a back face seen through the rim or the dissolve is shaded as flesh), two per-vertex values computed
BEFORE the map moves the vertex (rest depth and the far flag), and a far flag that interpolates
linearly across a triangle. It is DOTS-instanced by hand (`UNITY_DOTS_INSTANCED_PROP` for the six
stamps plus the colour trio every prism entity carries), opaque + alpha-clip like every prism
material, `Cull Off`, three passes (UniversalForwardOnly, DepthOnly, DepthNormalsOnly), no shadow
caster (the entities cast none, like the debris).

**It never costs a death its visual.** `PrismFactory.SpawnExplosion` tries the slice first and falls
through to the ordinary explosion on ANY refusal — the config off or missing, the budget full, a
degenerate cut, the render service down. The slice is photons only: damage, energy, stats, SFX and
the destroyed-channel payload are `Prism.Damage`'s, unchanged (`Prism.Slice` is Damage with the plane
parked in a transient field, the same idiom as `_destroyedByCreature`).

**Budget (the whole cost story).** Triangles `maxLiveSlices × 2 × 12 × s²` = 48 × 2 × 1,200 =
**115,200** at the defaults (a slice lives 1.15 s, so this is a ceiling a very fast blade reaches, not
a steady state); past the ceiling kills explode. **Always-on colliders: ZERO** — the prism's collider
went with its destruction, the halves are photons. **Extra draw calls: ZERO beyond one batch** — every
half shares one mesh and one material. Per-frame CPU: the drain and the sweep, both O(this frame's
kills), nothing that scales with live halves.

**Tuning.** `Resources/PrismSliceConfig` owns everything the CPU needs to stamp and retire (life,
the three time constants, the dissolve window, separation, opening angle, drift, the cut-offset
clamp, the budget); the time constants and window are written onto a runtime CLONE of the material,
so the shared material asset is never written at runtime. `PrismSliceMaterial` owns the look
(fresnel, fresh-cut colour and cooling time, seam width, cut-face glow and shading, dissolve noise,
ember band/glow/whiteness). `SwordfishSkimmerDamagePrismEffectSO.sliceDestroyedPrisms` is the A/B switch.

**Proof.** `Tools/Shaders/verify_prism_slice.py` — (A) clang++ compiles and RUNS the shipped HLSL:
identity unstamped, the kept side bit-identical, every far vertex on the cut and inside the prism,
the cap covering the cross-section once, continuity at the cut (as a convergence: halving the step
halves the displacement), watertight duplicates, outward cap winding, rigid motion, the half-space
bound, the dissolve window finishing before retirement, the cut going first, the rim clip, the
noise; with three negative controls (a cap flag that eats the cap, a zero overshoot, and a centre
outside the half — the broken stamp the CPU's inside-check exists to refuse) that must all FIRE.
(B) glslang front-end-compiles every pass, vertex and fragment, plain and DOTS-instanced, against a
mock of the URP library — it proves the shader's own code, not the library. `PrismSliceTests` holds
the CPU stamps to the promises (A) assumes, and was itself run off-engine against real vector math
with two mutations (hinge on the leading edge; a normalised plane) confirmed to fail it.

**What was NOT proven, stated.** Nothing has run in the editor. Whether it READS as a satisfying
slice is the playtest's answer; the numbers say only that the map is the map. Known imprecision: the
halves' fresnel and flesh shading is the prism look approximated, not the BlockGraph composition;
`UNITY_DOTS_INSTANCED_PROP` / `DOTS.hlsl` are the documented Entities-Graphics custom-shader surface
and were compiled against a mock, not the package.

### 4.11 The no-compute MeshRenderer stamp path (shipped 2026-10-15, the browser Toybox)

**Why.** A WebGL2 browser (the browser Toybox, `Docs/WEBGL_TOYBOX.md`) has no compute shaders, so
Entities Graphics is unsupported, `PrismRenderService` never creates a companion entity, and every prism
draws through its own MeshRenderer. Strict mode then had nothing to stamp: in the shipped browser build
NOTHING animated — no grow-in, no colour lerp, no sway, no shield bloom, no turret flight, no jiggle, no
cell-swap suction — and no death had a visual (`PrismDebris` queued batches that could never spawn, held
for 5 s, and `PrismFactory` reported "this death has no visual"). The owner asked for the animations back.

**The ruling.** On a device where Entities Graphics CANNOT run — and only there — the "no MPB twins" clause
of §4.4 is reversed. The law's core is untouched: one write at the stamp, nothing per frame, one write at
the analytic end, GPU runs the course off `_PrismClock`. Only the CARRIER of the initial conditions changes:
the prism's `MaterialPropertyBlock` instead of its entity's per-instance components. Every other strict-mode
case (tool scenes, pre-first-show, exotic morph windows, a misconfigured `PrismRenderConfig` on a desktop)
still snaps and screams through `PrismClockDiagnostics.WarnNoRenderEntity`, exactly as before.

- **The predicate:** `PrismRenderService.UsesMeshRendererStamps` = `!EntitiesGraphicsSupportProbe.IsSupported`
  (no SRP, no compute, or compute kernels that fail to load) or the dev A/B force. Device-keyed, never the
  `FROGLET_WEB_TOYBOX` define. `PrismMeshRendererStamps.Active` adds `Application.isPlaying` (edit-mode tooling
  keeps settling to the end state). Every new branch is gated on it, so a device with Entities Graphics runs
  bit-for-bit as before.
- **Why it works on the GPU side.** Every clock property the prism graphs read is exposed and Hybrid Per
  Instance (`hlslDeclarationOverride: 3`). In a variant without `DOTS_INSTANCING_ON` — the only variant a
  no-compute device has — Shader Graph declares those properties in the `UnityPerMaterial` cbuffer, which a
  property block overrides. `PrismMeshRendererStampsTests` pins every name the block writes as exposed + Hybrid
  Per Instance in BlockGraph, ExplodingBlockGraph and SuctionGraph, and as the `[MaterialProperty]` name of the
  component the entity stamp writes, with the same float / vector packing. The settled defaults the materials
  carry (`_GrowStartFrac` 1, every duration/rate 0, sway spans 0) are what a REMOVED property falls back to.
- **One writer, mirroring the service.** `Controller/ECS/Rendering/PrismMeshRendererStamps.cs`: `StampGrow`,
  `StampColorTransition`, `StampFlight`, `StampShieldMorph`, `StampJiggle`, `StampSuctionClock`, `StampSway`, the
  super-shield mark, `ClearPrismStamps`, and the culling-envelope twins (`ExpandBounds`, `EncapsulateBoundsPoint`,
  `ResetBounds` on `Renderer.localBounds`). Same arguments as the `PrismRenderService.Stamp*` they mirror;
  colours go through `PrismRenderService.ApplyColorSpace` and `SetVector`, i.e. the entity write's own
  conversion. Get-modify-set, so grow + colour + sway + shield on one renderer coexist.
- **Clearing is removal.** A block takes a renderer out of the SRP Batcher, so a settled prism must end with
  NO block. Unity has no per-property remove: a clear rebuilds the block from the families still present and
  sets `null` when none are (and resets the local bounds). Timed families clear THEMSELVES at the analytic end
  through `PrismTimerManager`, guarded by their stamp time (a re-stamp or pooled reuse makes the stale clear a
  no-op): colour at `t0+dur`, flight at arrival, shield morph at t = 1, jiggle at its end, and grow when the
  largest per-axis remainder is under 0.5% of final size (`GrowClearDelay`: ln(dev/0.005)/k — 4.2 s for a
  from-zero bloom at the default k = 1.25, 2.1 s for boost prisms at k = 2.5; the entity path never clears a grow
  at all, it has no batcher to lose). Sway is permanent while the lifeform lives (cleared at death and on pool
  release); cell-swap suction ends in a pool return (`ClearPrismStamps`), because clearing it would pop the
  collapsed prism back.
- **Population (estimate, not measured).** At steady state the prisms carrying a block are: every LIVING health
  prism on a swaying limb (permanent — the lifeform mass in the cell and the Wanderway belt), plus trail prisms
  for ~4.2 s after they are laid (lay rate × 4.2 s; at a vessel's wavelength 4 and ~50 u/s, ≈ 50), plus a
  Wanderway scene arrival's prisms (≤ 600 per arrival, two concurrent) for ~4.2 s. Trail and environment mass
  that has settled carries none. Read the real number from `prismpath` in a Development WebGL build
  (`prisms with a stamp block N`; `PrismMeshRendererStamps.RenderersWithBlock`).
- **Death visuals.** `Utility/Effects/PrismMeshRendererDebris.cs`: a capped pool (`PrismRenderConfigSO.
  MeshRendererDebrisCap`, 96) of plain MeshRenderer pieces, created on first need and never destroyed. One
  pose + one block write per death (the same `ExplosionDebrisSpawn` / `ImplosionDebrisSpawn` values, computed by
  `PrismDebris` / `PrismShieldShatter` with their own arithmetic), a flat end-time sweep, and for a suction the
  §1 moving-target exception (one `_Location` write per live suction per frame). Past half the cap pieces
  shorten toward 0.33 s (the retired pooled path's pressure reading); past the cap a death has no visual and
  the request still reports success, so the factory's "no visual" error stays for real faults. The Rhino slice
  refuses on these devices (its hand-written DOTS shader has no carrier), so a blade kill explodes instead. The
  pooled `PrismExplosion` / `PrismImplosion` (Grow — the Sparrow's ReverseSuction) stamp their own block too.
- **Diagnostics.** On these devices the strict-mode screams are replaced by ONE `CSDebug.LogVerbose(
  PrismRuntime)` line at first use ("MeshRenderer stamp path (no Entities Graphics)"). The render service's
  one-time "Entities Graphics is unsupported on this device" warning stays.
- **Dev A/B.** `prismpath mpb` (DiagnosticsHUD, editor + development builds): entities off, MeshRenderer stamp
  path forced, live prisms re-synced. `prismpath on|off|auto` drops the force. A stamp made before the switch is
  not re-made (a lifeform's sway shows on the path it was grown on), so compare on a cell grown after it.
- **Not covered.** `ThreatGrove.StampGlow` writes its danger palette with `PrismRenderService.SetColors`, a
  direct colour STATE on the entity, not a stamp; on these devices the glow's colour lerp still does not show.
  `Prism.SetColorShade` is entity-only, as it always was.
- **Verified so far:** compiles in the `webgl`, `player` and `editor` refcompile configs; the edit-mode tests
  above. NOT verified: nothing has run in a browser or in the editor — see `Docs/WEBGL_TOYBOX.md` §4 for the
  in-browser checks.

### 4.12 The prism's interaction DETAIL LEVELS — destruction and stealing (shipped 2026-10-14, C20, C21; the suction on the destruction's ladder, round 15, 2026-10-25)

**Current design (round 2, the designer, 2026-10-14):** *"lets do without the white edge on the dissolves
and the glitter; the interior brighter color will create plenty of contrast already. in this scheme
shatter, glitter and explosion are simply a spectrum that we can use for destruction. unravel and bloom
could be used for stealing as a molting effect that reveals the new color inside. then we have a level of
detail effect for these fundamental interactions across the game. we can probably do other shedding
effects that can look like grading from a distance."*

The prism's two fundamental interactions each have DETAIL LEVELS, picked once at the instant of the event,
for every prism in the game, by how big the prism is on the player's screen (its projected diameter over
the screen height through `CameraManager.ViewCamera`; behind the camera or well off screen: the ordinary
effect) and by the shared budget (`PrismInteractionLod`, config `Resources/PrismInteractionLodConfig`):

| Interaction | Far / over budget | Nearer | Close up |
|---|---|---|---|
| **Destruction** (every explosion death; a collision above motion level 1 asks for plain) | the EXPLOSION — depth 0 of the Sierpinski cut | DEPTH 1 (≥ 5%) → DEPTH 2 (≥ 10%) | DEPTH 3 (≥ 16%) → DEPTH 4 (≥ 24%) |
| **Stealing** (`PrismTeamManager.Steal`) | the GRADE — the 0.8 s smoothstep colour lerp (`PrismColorLerp`) | a SHED (≥ 8%): the ROLL (round 7; bloom, unravel and flake ship at weight 0), on 12 subdivisions | the same shed on 18 (≥ 16%), then 24 (≥ 28%) subdivisions |
| **Suction** (every consumption, `PrismFactory.SpawnImplosion`; round 15) | LEVEL 0 — the suction kind on the cut's depth 0 (the explosion's 24 wedges); refused, the SuctionGraph's implosion | the destruction's DEPTHS 1–2, same lines | its DEPTHS 3–4, same lines |

**Round 15 (Garrett, 2026-10-25) — the suction comes apart on the destruction's cut and ladder:** *"lets use the silver
gnomen triangles that are used on the explosion shader on the suction shader. Use the same LOD system as well."*

- **The SUCTION kind into a black hole: the soliton disk** (2026-12-19, `PrismBurstAccretionPose`, the same program):
  when the eater is a hole with a disk (`BlackHoleWarp.TryGetDisk`, LensLite), the suction's fragments wind round the
  hole's spin axis, are drawn out along the orbit and drain at the shadow, instead of the path below. Same instances,
  caps, life and live sink; the stamp carries the disk in `_SlicePlane.yzw` (axis x rim; zero = the ordinary suction)
  and `_SliceAxis.w` (inner radius), the shape is the global `_PrismAccretionShape`. `Docs/BLACK_HOLE.md` §5.5.2.
- **The SUCTION kind** (kind 7, `PrismBurstSuctionPose`, its own program `_BURST_SUCTION`): a consumed prism is drawn
  on the destruction's own mesh at the destruction's own depth (`PrismInteractionLod.TrySuction` runs `PickDepth`,
  the crowding steps and the triangle fit exactly as `TryDestruction` does), and every silver triangle and gnomon is
  drawn into the eater over the implosion's authored life (`PrismImplosion.prefab` `implosionDuration`, 2 s, read
  through `PrismDebris.TryGetImplosionDuration`). **Round 15b (Garrett, the same day): *"i was thinking it would detatch
  one triangle at a time along the current faces. so we would see the triangle spaced out along their path. so
  instead of one whole face that face simply separates its triangles as it is pulled in."*** Every face stays whole
  and lets go of its triangles ONE AFTER ANOTHER, starting from the face's point nearest the eater and spreading
  across it, over `suctionStagger` (0.7) of the life; the face toward the eater starts first and the face turned
  away `suctionFaceLag` (0.2 of the order) later, the SuctionGraph's face order kept as a lag instead of a block. A
  gradient noise bends the peel front a little (`suctionOrderNoise` 0.03). Each triangle's own trip (the remaining
  quarter of the life) is eased in as u^`suctionAcceleration` (1.4) along a curve lifted `suctionLift` (0.35 R) off
  its face, wound `suctionSwirl` (0.25 turns, its hand per suction) about the line to the eater, tumbling
  `suctionSpin` (0.75 turns, the destruction's size spin and cap), shrinking over the last `suctionShrink` (0.3) of
  the trip so it is gone exactly AT the eater; with the trips overlapping, each face feeds a stream of triangles
  strung out along the path in. Every fragment is in by 95% of the life. (Round 15's first cut ordered the whole
  prism by how far each piece sat toward the eater, so the face toward it went as one block.)
- **The moving target, unchanged**: the eater swims while it feeds, so the sink is RETAINED, not snapshotted — the
  burst carrier's one post-spawn write, `PrismCollisionBurst.RefreshSuctions` → `PrismRenderService
  .RefreshSliceDebrisSinkBatch`, one float4 (`_SliceCentre`, unused by every other burst kind) per live suction per
  frame, the §1 exception exactly as `PrismDebris.RefreshImplosions` writes the SuctionGraph's `_Location`. The
  stamp-time sink rides `_SliceAxis` and fixes the order and the vortex's axis, so a fragment already on its way
  never changes its turn. An eater that dies mid-suction freezes the sink where it was last seen.
- **Level 0 and the budget**: far away, off screen or over the detail budget a suction is the same kind on depth 0
  (`suctionAsFragments`, its own cap `maxLiveSuctions` 1,024, outside the detail budget like the explosions); close-up
  suctions share the detail budget (`maxLiveBursts`, `maxLiveTriangles`) with destructions and sheds. Any refusal —
  config off, budget, the render service down, a device without Entities Graphics — draws the SuctionGraph's implosion,
  so a consumption never loses its visual. **Grow** (the Sparrow's ReverseSuction, `PrismType.Grow`) is untouched: it
  still runs the pooled SuctionGraph, which owns its completion callback.
- **Proved offline**: `verify_prism_collision_burst.py` § S — the first frame is the prism, every fragment rigid up to
  its shrink, every pose inside `PrismBurstSuctionReach` about the LIVE sink (= `PrismCollisionBurst.SuctionReach`, the
  culling box grown when the sink wanders), every fragment at the live sink by 95% of the life; on each face the
  triangles let go from its point nearest the sink outward (S6: every same-face pair in order) and one at a time (S7:
  each face's departures spread over at least half its share, under 2% of consecutive ones at one instant; measured
  0.79 and 15 of 17,784); negative controls: a random order (S6 fires), a face letting go whole (S7 fires), the sink
  snapshotted at the stamp (S5 fires). Every pass compiles with
  `_BURST_SUCTION`, plain and DOTS-instanced. The Collision Burst Lab does not draw the suction yet (its page is rebuilt
  from the shipped HLSL; its JS port has no suction kind).

**Round 14 (Garrett, 2026-10-23) — the skin is the OLD domain on both sides:** *"the stealing effect is supposed to
curl the original domain and reveal the stolen domain underneath, but i am seeing it immediately change domain color
and the peel the changed color to have the changed color also underneath"*; *"the abrupt change on the outside is
wrong"*. The roll winds the skin top side in, so the curl shows its UNDERSIDE, and the steal stamped that underside
with the NEW colour (round 2's "molting reveals the new colour inside"). The new colour showed along the curl from
the first frame, and the curl read as new peeling off new. `TryRequestShed` now stamps no inside colour
(`_SlicePivot.w` 0): the underside is the old bright × `_InnerGlow`. The only new colour on screen is the prism the
roll uncovers. The Collision Burst Lab still draws the round-7 inside colour; it is not yet updated.

**Round 13 (the designer, 2026-10-17): *"triple the amount that they spread"*.** Fragment burst 0.12 → 0.36, drift
0.072 → 0.216: every fragment travels three times as far; level 0's cloud at 2 s is 2.57 R against the old explosion
graph's 1.78 R. Lab round 13: `Docs/Studios/COLLISION_BURST_LAB.md`.

**Round 12 (the designer, 2026-10-17) — more separation, and each death its own:** *"lets add 20% more separation and
speed and some randomization that makes it so adjacent prisms with the nearly identical impacts vectors and initial
orientations don't look like they are playing the same animation, but spherical explosions should still look beautiful
… so there is a balance between not looking noisy and not looking like copies."*

- **+20% separation and speed**: fragment burst 0.1 → 0.12, drift 0.06 → 0.072 (distance and speed both scale).
- **A death's character** (`PrismBurstFragmentVariety`, config `fragmentVariety` 0.5, shader `_FragmentVariety`): drawn
  ONCE per death from its seed (`SeedOf`, the pose's hash), the same for all its fragments — the spread and the opening
  time × (1 ± v/2), the spin rate × (1 ± 0.6 v), the tumble's plane turned about each face's normal by up to ± 0.4 π v,
  the lean tilted off the hit by up to v/2, and the cloud drawn out along a random axis into a smooth ellipsoid
  (distance × (1 + 0.6 v (1.5 cos² − 0.5))). Being one per death it reshapes the cloud and never adds grain. The seed
  is read through triangle waves, not a hash13: the hash multiplies its input's rounding about a hundredfold, so one
  death would differ between two GPUs. Bounds × (1 + v/2)(1 + 0.6 v) (`FragmentVarietyReach`).
- Measured (harness F11): two deaths struck alike differ in shape by 0.33 of their motion against 0.10 with the noise
  alone (3.3 ×); one death's neighbour roughness +0%. Lab round 12 (a Neighbours view): `Docs/Studios/COLLISION_BURST_LAB.md`.

**Round 11 (the designer, 2026-10-17) — the explosion IS level 0, and the performance pass:** *"it was reflected in the
levels not the explosion. lets see what we can do about unifying them and ensure that this is the performance
optimized version we are pushing for both the explosion and the roll effect for the steal."*

- **Level 0 is the FRAGMENT kind on the cut's depth 0** (the explosion's own 24 wedges; `explosionAsFragments`, on):
  every death the finer levels do not take — far, off screen, PLAIN, over budget — runs the same law and dials. Its own
  live queue (`maxLiveExplosions` 4,096), outside the detail budget; any refusal falls back to the explosion's graph
  (`PrismDebris.TryRequestExplosion`, which on a device without Entities Graphics is the MeshRenderer path).
- **One program per kind**: `multi_compile_local _ _BURST_FRAGMENT _BURST_ROLL` — the game draws destructions with a
  fragment-only vertex program and steals with a roll-only one; the lab keeps the every-kind program.
- **The roll draws the welded per-face grid** (`HighPolyPrismMesh.Get`): bit-identical vertices, (n + 1)² instead of 6n²
  a face — 5.5 × fewer vertex-stage runs at 24 subdivisions.
- The designer's *Fragment look* decision adopted (burst 0.1, drift 0.06, lift 2, aim 0.95, speed gain 1.65, travel
  noise 0.48; depth lines 0.05 / 0.315 / 0.52 / 0.6). Lab round 11: `Docs/Studios/COLLISION_BURST_LAB.md`.

**Round 9 (the designer, 2026-10-16) — retires the squint and supersedes the WEDGE motion below:** *"by using the silver
gnomen cut we unsure that there are still a nice size range such that from far away a player could assume that the
small ones are going unseen. thus we do not need to do the squint test anymore. this will allow you to create a more
uniform effect instead of keeping things grouped ... now I just want it to look awesome"*.

- **The FRAGMENT kind** (kind 5, `PrismBurstFragmentPose`, world space; config `fragment*`, shader `_Fragment*`):
  every fragment of the cut bursts out on its OWN direction — its face's radial × how far out it sits plus the normal
  × 1 (the cube seen from its centre: every face fills its sixth of the sphere) plus the hit × 0.35 — eased in and
  drifting on, R × (0.5 (1 − e^(−t/τ)) + 0.2 t) × (1 + 0.8 × its size level), so big chunks stay near the core and
  fine debris flies farthest; tumbles about its direction and cross(velocity, N) at the explosion's own capped angle ×
  min(1 + 0.25 level, 1.6); and shrinks away to its centre (no dissolve), the smallest gone at 45% of the life, the
  largest at 92%, all by 95%. The gradient noise still varies spin, distance and direction. CPU bounds:
  `PrismCollisionBurst.FragmentReach` = `PrismBurstFragmentReach`, proved by the harness.
- **Measured** (lab round 9, the Look scorecard): the travel directions fill 0.78–0.81 of the sphere's entropy
  (256 bins; the explosion 0.32, a face leaving as one 0.53); 0–0.9% of same-size neighbours in step (noise off:
  100%); half the area gone at 3.3–4.6 s, all at 5.5–6.6 s of the 7.5 s life.
- The WEDGE text of rounds 5–8 below is history: the explosion's own law now draws only the explosion.
- **Round 10 (the designer: "they still don't seem to be accepting the velocity vector")**: the velocity was reaching
  the burst (flight, lean, spin axis — traced end to end), but the hit barely shaped the fragments' own motion. Now a
  harder hit bursts wider and leans more along it: distance and lean × (1 + `fragmentSpeedGain` 0.5 × (flight speed ÷
  `fragmentSpeedRef` 10 u/s − 1)) (`PrismBurstFragmentBoost`), aim 0.5. The lab's Velocity tab sets the hit in 3D and
  draws the flight; its Look scorecard measures the lean along v (1.1–1.9 R at 2 s for a 20 u/s hit; reversed −1.9;
  the pose ignoring v −0.03).

**Round 7 (the designer, 2026-10-15) — supersedes the Sierpinski cut as the shipped destruction and the bloom as the
shipped shed:** *"lets add a small amount of perlin noise ... break up the perfectly synchronized triangle rotations
... use this silver ratio gnomen as a way to get a range of triangle sizes"*; *"for the stealing lets use a camera
trick like we do for the mass crystal effect. the peeling can curl into a tight roll and roll along and around the
surface until the prism occludes it ... always peel away from the camera's perspective"*.

- **The silver gnomon cut** (`PrismSilverGnomonTiling`, `HighPolyPrismMesh.GetSilverGnomon`, `destructionCut`,
  `silverDepths` 4 / 6 / 8 / 10): the explosion's wedges cut into silver triangles (45°, 67.5°, 67.5°) and their
  gnomons (45°, 22.5°, 112.5°), each of which cuts exactly into one of each (area √2 − 1 and 2 − √2); the same-shape
  child recursing a level shallower gives Fibonacci counts (24 × 8 / 21 / 55 / 144) and a wide size range. Nested,
  sliver-free; depth 0 is still the explosion.
- **The spin noise**: every fragment's two spin angles × (1 + 0.15 × a 3D gradient noise at its centroid, 3 cycles a
  prism width, seeded per death) — `PrismBurstWedgeSpin`, `_WedgeNoise`. Neighbours turn almost alike, never in step.
  **Round 8: the slide too** (`PrismBurstWedgeSlide`, `wedgeSlideNoise` 0.15): the slide's length × (1 + 0.15 × a
  third field), plus half that across the wedge and off the face; at most 1.3 × the explosion's slide (the reach
  counts it). Measured: silver levels 2–4 now squint as the explosion WITH the inside colour (0.132–0.144).
- **The ROLL** (kind 6, `PrismBurstRoll`): each face's skin rolls up into a tight Archimedean roll AWAY from where the
  camera was at the steal (`_SliceAxis`), crosses the face over the grade's length showing the new colour, rolls over
  the far edge onto a face the camera cannot see and stops where its own prism hides it — down the side face, or round
  onto the opposite face when that is too short; its ends tuck in against a sideways camera. No dissolve, but in the
  last 15% of a 1.6 × grade life. The harness: 98.5% of the camera-facing skin hidden by 70% of the tail.
- **Measured** (lab round 7): silver levels squint 0.152–0.167 against the explosion (round 6's Sierpinski 0.166),
  fade 0.035–0.046; the roll does NOT squint as the grade (0.21–0.24 — a wipe that hides itself, by design); every
  LOD step ≤ 1.4 × its band.

**Round 5 (the designer, 2026-10-15) — supersedes the glitter MOTION of round 4 and the three-way shed pick:**
*"lets use just the bloom for stealing and we can have more noise in how it peels so it looks different each time.
the lets have it peal from more cuts so one peal curls tighter and moves less far off the surface, so it is less
obtrusive while skimming close. for destruction the explosion is tuned. it accepts velocity vectors that send
fragments in the right direction spinning the right way. it limits how fast things rotate so they don't flicker
etc. Each depth should adopt the fine tuning that was put into the base explosion."*

- **Every Sierpinski fragment moves by the explosion's own law** (burst kind `WEDGE` = 5,
  `PrismBurstWedgePose`): RotateFacesAlongAxis' closed form in object space — turned about its tangent and about
  cross(velocity, N) by amount × `_ExplosiveRotation` in the object-scaled frame, slid along its tangent by amount ×
  `_ExplosiveSpead`, amount = the explosion's clamped speed × t (so the spin rate is capped where the explosion caps
  it) — as a wedge scaled to the fragment (tangent = its ROOT wedge's, so it turns about the wedge's own two axes, the
  tangent and cross(velocity, N), and slides with it — round 6; pivot = centroid + the explosion's
  pivot offset × 2^−level). Depth 0 IS the explosion (parity: 144 vertices against the graph evaluated on
  `Prism.asset`). The dials are copied from the explosion pool's live material at runtime
  (`PrismCollisionBurst.TryGetExplosionTuning`). The fade is the explosion's erosion over each fragment's
  WEDGE UV (`PrismSierpinskiTiling.WedgeUV` — `Prism.asset`'s UV is per wedge). Culling: `WedgeReach`, a proved bound.
- **The bloom only, cut finer, peeling with noise**: each quarter into `bloomRings` × `bloomSegments` (3 × 3) pieces,
  each hinged on its own outer edge — a third of the length, so the same `bloomTurns` curls it three times tighter
  and it lifts a third as far (worst rise off its face 0.63 u against 1.66 u for one petal a quarter on a 4 × 0.6 × 2
  slab); `peelNoise` (0.6) gives each piece its own delay, curl and lift; `StealSeed` reseeds every steal.
- **Measured** (lab round 5): destruction size 0.99–1.02 and fade 0.05–0.07 of the explosion's; squint 0.21–0.22
  against a 0.097 band, the remaining gap the brighter inside colour (0.13–0.14 without it — a designer's call);
  every LOD step ≤ 1.19 × its band; the bloom 0.116–0.121 against the grade (one petal a quarter 0.175–0.177).

**Round 4 (the designer, 2026-10-15) — supersedes the shatter and the glitter tiling below:** *"a serpinski
inspired cut would give a nice distribution and range that you could scale with recursion depth without the need
for shatter and using the base explosion as the first depth."* Destruction is one cut scaled by recursion depth
(`PrismSierpinskiTiling`, `HighPolyPrismMesh.GetSierpinski`): depth 0 is the explosion's own four wedges a face (the
same 24 triangles as `Prism.asset`, held by `parity.py`) and the game draws it as the explosion; each deeper depth
splits the corner triangles at their edge midpoints, keeping the middle whole — 24 × 1, 4, 13, 40, 121 triangles at
depths 0–4, a self-similar range of sizes, each depth the next with its finest corners merged. Each triangle is a
glitter shard (shader unchanged). The lines are `depthMinScreen` (an array: its length is the deepest cut). The
shatter kind stays in the shader as the fallback for an unknown kind; no ladder draws it.

**Round 3 (the designer, the same day; its glitter tiling is superseded by round 4):** *"lets have glitter create a range of fragment sizes that are
triangles of different sizes. then from far away it will look like we just aren't seeing the small ones. then
you can grade the effect with more LOD based on distance and amount."* — *"the steal effects are looking
great, but these should have even higher resolution versions that also grade LOD."*

- **The glitter's fragments are triangles of three sizes** (`PrismGlitterTiling`: a 16 × 16 grid a face cut by
  a quadtree of 4-, 2- and 1-cell blocks, each block two right triangles across a hashed diagonal;
  `HighPolyPrismMesh.GetGlitter`). Its three levels are NESTED — LARGE (192 triangles) is MEDIUM (528) with the
  1-cell fragments merged into their 2-cell parents and those into the 4-cell ones; FULL is 1,386 — so every
  level is the whole prism at rest and far away a coarser one reads as the finer with the small ones unseen.
  The shader is unchanged: each triangle is a shard about its own centroid (TEXCOORD2), whatever its size.
- **Sheds at three resolutions** on `HighPolyPrismMesh.GetShed` — the unwelded prism cut UNION-JACK (the
  off-diagonal quadrants take the other cell diagonal) so both face diagonals are triangle edges and the bloom's
  petals tear straight at every resolution. 12 / 18 / 24 subdivisions: multiples of the 6 ribbons and of the
  flake's 6 scales a face edge.
- **Graded by distance and AMOUNT**: once the budget — `maxLiveBursts` entities or `maxLiveTriangles` (80,000)
  triangles, whichever is fuller — is `crowdedFill` (half) full, every new event is one level coarser; at
  `packedFill` (80%) two. A level whose mesh does not fit steps down until one does. One spawn batch per mesh.
- **Measured** (lab round 3): the glitter's three levels squint identically (0.318–0.322); a shed squints the same
  at 12 and 24 subdivisions; at the true pixel size of each line the glitter's merges differ from the finer level
  by half to two-thirds of what two glitters differ, and the shed's resolution steps by a fourteenth and an eighth.

- **No white accents.** The crack flash, the ember front and the glints are gone (`_HotColor`,
  `_EmberGlow`, `_EmberWhite`, `_BurstFade` retired). The contrast is the brighter INSIDE colour on every
  kind's back faces as the surface opens.
- **A destruction level shares the explosion's envelope** (flight, life, palette, size, linear fade), as
  round 1 below describes, so squinted at it is meant to read as the explosion.
- **A SHED is the grade, squinted at.** On an accepted shed the prism takes its new colour AT ONCE
  (`UpdateMaterial` with duration 0) and a skin in its OLD on-screen colours, a hair outside it
  (`shedInflate` radii), comes off it; since round 14 the skin's inside is the OLD colour too (no `_SlicePivot`
  stamp), so only the prism it uncovers wears the new one.
  Its coverage falls on the grade's own smoothstep over the grade's own length (`_SlicePlane.x` = 1:
  `PrismBurstProgress` returns `smoothstep(age / (life/(1+overshoot)))`, the life stamped as
  `DefaultTransitionSeconds × (1 + overshoot)`), so the mean colour runs the grade's course exactly —
  `verify_prism_collision_burst.py` executes the shipped `PrismColorLerp_float` and holds the two equal
  (≤ 1e-4), with a linear-shed negative control. No flight: the prism stays.
- **FLAKE, the new shed** (kind 4): the skin lifts off as rigid scales, a grid twice as fine as the
  shatter's, in a wave that runs the prism's long axis — each scale tips up on its far edge as the front
  nears and is gone when the front reaches it (its dissolve value IS its place in the wave).
- **The carrier** (`PrismCollisionBurst`) keeps its first name; destruction and sheds share its budget
  and batch, and retire from separate expiry queues so a 0.85 s shed never waits behind a 7.5 s death.

**Measured** (Collision Burst Lab round 2, `Docs/Studios/COLLISION_BURST_LAB.md`): without the white the
glitter's colour difference from the explosion fell from 0.187 to 0.109, but neither destruction level yet squints as the
explosion on blurred rendered pixels (shatter 0.346, glitter 0.303 vs a 0.097 band). Against the grade
(band: the grade 10% late, 0.033; negative: the colour snapped, 0.158) the flake is closest (0.120) but
reads as a wipe along the prism; bloom (0.214) and unravel (0.220) grow the silhouette by a third and
read further from the grade than a snap does — kept to the prism (the lab's PROPOSAL: a shed-only lift
and curl), bloom reaches 0.069. **Decision needed (designer):** see the write-up.

#### 4.12 round 1 — the collision burst (superseded where the round-2 text above differs: the four-way kind pick, the white accents)

Prism movement is a fundamental (Docs/PRISM_MOTION.md): a moving prism that runs into another prism
destroys both. At LEVEL 1 of its ladder — few prisms moving, and the budget has room — each of the two
comes apart as a **collision burst** on the slice's ultra-high-res prism instead of as the explosion.
The brief is the whole design: **spectacular when you look at it, indistinguishable from the ordinary
explosion when you squint.**

**It is a STAMP, the slice's neighbour.** Everything is known at the instant of the collision — the
pose, the flight, the kind — so it is §1's ordinary shape: one stamp per prism, the GPU runs the course
off `_PrismClock`, one batched retirement. It rides the slice's carrier unchanged
(`PrismRenderService.SpawnSliceDebrisBatch`, the `Slice` override set, its `_SliceTiming` and
`_SliceDrift` channels) with its own mesh and material, so it added no ECS component and no render-service
code. No per-frame CPU write to any burst, no §1 exception, no residency swap (born on the dense mesh). (Round 15's
SUCTION kind is the one exception since: its live sink, one `_SliceCentre` float4 per live suction per frame through
`PrismRenderService.RefreshSliceDebrisSinkBatch` — see the round-15 entry above.)

**The mesh is the slice's, UNWELDED.** `HighPolyPrismMesh.GetUnwelded(10)`: the identical solid, 1,200
triangles, every triangle owning its own three vertices, plus TEXCOORD2 = the triangle's centroid in
face coordinates. Unwelded is what lets a kind tear the surface along ANY pattern — shard borders, petal
diagonals, ribbon seams — with no triangle stretched across the tear; the centroid makes every vertex of
a triangle choose the same piece, so a triangle can never straddle two. At rest it renders exactly as
the welded mesh does.

**Four kinds** (`PrismCollisionBurst.hlsl`, weights in `Resources/PrismMotionConfig`): **shatter**
(Voronoi shards over the triangle centroids, rigid, tumbling about their seeds, white-hot fracture lines
that cool), **bloom** (four petals per face along the diagonals — the explosion's own wedge layout —
curling open from the cube's edges), **unravel** (ribbons along each face's longer world axis, curling up
from one end, staggered), **glitter** (every triangle its own glinting shard). Rigid pieces rotate in
WORLD space, after the scale, so a shard of a 20:1 slab stays rigid. A bend is exact and isometric: the
strip at arc length s is turned by a = κs about the hinge, and its normal is that same rotation of the
rest normal — the bend's derivative, not the cheap-normal shortcut the cradle rejected (the harness's
negative control proves the shortcut fails).

**Why squinting sees the explosion.** The burst shares the explosion's envelope and differs only at the
fine scale: the cloud's frame flies at `PrismDebris.ResolveExplosionFlight` (the explosion's own clamp
and gain, extracted so the two cannot drift), linearly, for `PrismExplosion.DefaultDuration`; it wears
the tier pair the factory resolved for the explosion; every piece stays within `3.5 + 1.5·spread` prism
radii of the travelling centre (spread ≤ 1) and the cloud's mean within 0.23 radii (measured); and its
coverage falls LINEARLY with age, the explosion's opacity curve, because a fragment's place in the fade
is `frac(piece + grain·noise)` — uniform on [0, 1) whatever the noise. Accents are thin lines and brief
instants.

**It never costs a death its visual.** `Prism.DamageByCollision(burst)` parks the request on the death
event (`PrismEventData.CollisionBurst`, the slice's transient-field idiom); `PrismFactory.SpawnExplosion`
tries the slice, then the burst, then the explosion, and every refusal falls through. **Budget**:
`maxLiveBursts` 48 × 12·10² = **57,600 triangles**, ZERO colliders, one batch per frame.

**Proof.** `Tools/Shaders/verify_prism_collision_burst.py` — (A) clang++ executes the shipped HLSL on
random prisms up to 20:1, every vertex of the unwelded mesh, all four kinds: the first frame IS the
prism; no triangle is torn; rigid pieces stay rigid; bends are isometric and the normal is their
derivative (by convergence rate, the protocol's rule — a fixed tolerance first failed on float noise);
unit normals; every pose inside the envelope the CPU bounds by; the cloud's centre stays put; the fade is
linear; all gone before retirement; Voronoi cells contain their points; an unknown kind falls back to
the shatter. Four negative controls must FIRE: zero overshoot, a non-uniform fade value, a shrunken
envelope, the cheap normal. (B) glslang compiles every pass, plain and DOTS-instanced, against the
slice verifier's URP mock. `PrismCollisionBurstTests` holds the CPU half: the envelope formula against
the HLSL text, the bounds against random points, the kind weights, the unwelded mesh, the config.

**Not proven, stated.** Nothing has run in the editor. Whether a burst reads as spectacular is the
playtest's answer.

**Measured since: the shipped bursts do NOT squint as the explosion** (Collision Burst Lab, round 1,
`Docs/Studios/COLLISION_BURST_LAB.md`, https://claude.ai/artifact/F47yG1UjBkK662rEnhk7m9). The page runs
this HLSL on WebGL2 (parity 4.65e-4 radii against the C++ execution, zero outliers) beside the shipped
explosion subgraph, and scores rendered, blurred pixels: two explosions differ by 0.082; the four kinds
by 0.33–0.47 — more than a prism that never breaks (0.261). A shared envelope is not a shared look: the
accents brighten the cloud (colour Δ 0.11–0.20 against 0.012), the cloud covers 0.69–0.91 of the
explosion's screen, and the explosion's last wedges outlast the burst's linear fade. A proposal (the
detail carried on the explosion's own wedges) plus tamed accents reaches 0.12–0.18. **Decision needed
(designer)** — see the write-up. The parity gate also found three float32 defects in this HLSL, fixed:
bloom petals tied on a face diagonal (`PRISM_BURST_PETAL_TIE`), the unravel bend cancelling at small
angles (now `2 sin²(a/2)/κ`), and the lab's own double-precision centroids.

## 5. Migration tracker (the deduplicated work list)

> **Every ☐ / ◐ row below has a ready-to-paste branch prompt in
> `Docs/PRISM_CLOCK_FOLLOWUP_PROMPTS.md`** — scoped, priority-ordered, and
> re-audited against the tree on 2026-08-15. Start there rather than
> re-deriving a row's scope from this table; several rows are narrower than
> they read (C7 is done by construction, C8 shipped, C9 shipped, C11 shipped,
> and C6 parent-scale closed as mover-contract (b); C6 remainder is
> devour/graze suction + boid husk shrink). When a row here changes status, that
> doc is the other half of the update.

Phase A — infrastructure (everything else rides on it):

| # | Item | Status |
|---|---|---|
| A1 | Shader graphs: clock inputs (BlockGraph grow+color, ExplodingBlockGraph, SuctionGraph) — Hybrid Per Instance, settled-state authored defaults | ✅ ALL FOUR PHASES WIRED PROGRAMMATICALLY IN-BRANCH + PLAYTEST-CONFIRMED 2026-08-02 (donor-clone JSON synthesis, machine-validated; `Docs/PRISM_CLOCK_WIRING_CHECKLIST.md` phases 1–4): grow ✅, colors ✅, explosions ✅ (GPU-side conversion + bounds envelope), suction ✅. Plus the transparent-prism grow + color clusters on ExplodingBlockGraph (steal/repaint fades — wired, pending playtest) |
| A2 | `PrismRenderProperties` clock structs + prototype-archetype additions + `PrismRenderService` stamp APIs | ✅ shipped 2026-07-31; STRICT (always-on, no toggle) 2026-08-01. No MPB twins by design — no fallback tier exists |
| A3 | Swap scheduler: generalize `PrismTimerManager` (ScheduleAction / CancelScheduledActions) | ✅ shipped 2026-07-31 |

Phase B — migrate the engines (each retires a per-frame pass):

| # | Item | Status |
|---|---|---|
| B1 | Grow-in → clock (all ~12 feeder paths ride the one engine); gameplay-final-at-start (volume/spatial stamps, clock predicates, `ExecuteOnScaleComplete` → start) | ✅ LIVE (strict, the only path) 2026-08-01 — `PrismScaleManager` DELETED (D2, 2026-08-02). Graph wiring ✅. **Prompt 7 (2026-08-25) closed the three B1 pendings:** `HoldColliderAtFullSize` DELETED (BoostRingBuilder applies all kinds at lay; transform final at stamp); arena-gate settle no longer force-snaps (`Prism.AnalyticGrowSettleTime` / `PrismScaleAnimator.AnalyticSettleTime` exposed; `SettleGrowWatch` waits on clock predicates; **2026-10-21:** behind the menu's opaque `EnvironmentLoadVeil` only, `PrismTrailBuilder.LoadGateCovered` makes it snap each created prism's bloom with `CompleteGrowthImmediately`, because nobody can see it. The connecting screen's live preview never snaps); `CreateBlockCoroutine` 0.6 s window **kept** — `TryReserve` is growth/assembler-only, so trail/`PrismFactory` still need the disable window. PhaseThresholds re-baseline was already ✅ 2026-08-02 |
| B2 | Color/state transitions → clock lerp (start colors + t₀; target = material authored; end-state material bound at START, settle scheduled) | ✅ LIVE (strict, the only path) 2026-08-01 — `MaterialStateManager` DELETED (D2, 2026-08-02). Graph wiring ✅ (playtest-confirmed smooth on BlockGraph; the transparent-prism color cluster on ExplodingBlockGraph is wired too — 2026-08-02 — so transparent steals/repaints fade instead of snapping) |
| B3 | Explosion/implosion → clock (stamp `{t₀, velocity, speed, duration}` / `{t₀, duration, direction, delay, location}`) | ✅ LIVE (strict, the only path) 2026-08-01 — moving-target DECIDED as the §1 exception (a snapshot would suck prisms toward where the fauna WAS): progress rides the clock, `PrismEffectsManager` refreshes `_Location` only (one float3/frame) while the target lives. Animation passes + Burst jobs DELETED (D2, 2026-08-02 — the manager keeps only convergence refresh + zombie audit). Graph wiring ✅ both graphs, PLAYTEST-CONFIRMED 2026-08-02: explosions ✅ (GPU-side world→object conversion inside `PrismExplosionClock` — raw inverse-model multiply, never the normalizing Direction-mode Transform — + flight-envelope bounds) and suction ✅ (`EncapsulateBoundsPoint` envelope). **Mass-death carrier upgraded 2026-08-02**: prism-death explosions spawn as BATCHED PURE-ENTITY debris (`PrismDebris` + `PrismRenderService.SpawnExplosionDebrisBatch` — no GameObject/pool/per-effect timer; full duration always); pooled death spawn retired D4 2026-08-25 (Grow stays pooled). **Implosion batch port shipped 2026-08-04** (`SpawnImplosionDebrisBatch` + `RefreshImplosionDebrisBatch`): suctions ride the same carrier, and the moving-target §1 exception moved onto it as a per-record `_Location` refresh with a CPU-mirrored culling envelope — see §4.6 for the carrier's rules and the death-path marker split that shipped with it |
| B4 | Shield morphs → GPU (vertex-shader bloom/shatter from per-vertex face data + t₀; settled shared-mesh swap already conforms) | ✅ **SHIPPED 2026-08-15 — Phase B is complete and the LAST sanctioned CPU ticker is DELETED** (`PrismOctahedronShieldManager` + `IPrismShieldMorphTicker`; its active set is empty by construction because no shield registers any more, and an edit-mode test fails if the file returns). Both tiers' engage bloom and disengage shatter are now `f(clock, stamp)` via `PrismShieldMorph_float` + four Hybrid-Per-Instance properties, wired into **both** live-prism graphs by `Tools/Shaders/wire_prism_shield_morph.py`. The mesh generators bake each vertex's FACE CENTROID into TEXCOORD1, which makes the cache-shared **settled** mesh also the morph mesh — so no "anim variant" mesh was needed (the audit's sketch), no scheduled end-callback was needed (the shader clamps at t = 1, which IS the settled shield), the exotic-visual window collapses entirely (`SetExoticVisualActive` is now only ever driven FALSE; `SetRenderMeshOverride` still carries the handoff), and same-size shields stay in ONE batch through the whole animation instead of each minting a unique mesh + draw call. The shatter overlay's per-prism child GameObject is replaced by batched pure-entity debris on the §4.6 carrier (`PrismShieldShatter` → `SpawnShieldShatterBatch`, grouped by mesh × material × layer since shields vary in size and domain) and is no longer cancellable on re-engage — deleting shards mid-flight was a continuity-law breach. `AnimationCurve.EaseInOut(0,0,1,1)` == `smoothstep` (zero end tangents — verified against Unity's own serialization of that constructor), so every runtime-added shield is reproduced EXACTLY; the two prefabs that serialize a hand-altered curve (`BlueBlock`, `OctahedronShieldTest`, end tangents 2) now ease like the fleet, a stated deviation of up to 0.192. Curve fields retired. Design + the five carryable properties: §4.8. **Follow-up 2026-08-24 (§4.8.1, final form):** the DISENGAGE no longer uses this morph at all — a dropped shield sheds its faces as ORDINARY prism-explosion debris on the shield's own mesh (`PrismShieldShatter` → `SpawnExplosionDebrisBatch`; the generators bake the debris attribute set — UV0 + per-face normals AND tangents — so `RotateFacesAlongAxis` and `PrismErosionFade` run unmodified). Net shader delta: zero. Four bespoke intermediate shapes (an HLSL re-expression of the rotation, its retune, a mirrored back-face bake that z-fought under Cull Off, a BlockGraph erosion splice) shipped and were all reverted; the rule they bought — port the MESH into the pipeline, never the pipeline into the mesh — is §4.8.1's record. Only the ENGAGE bloom drives this morph now |
| B4b | Quiet shield drop → fold in place (the §4.8 stamp run backwards on a mesh that holds the shield and the prism's box; no debris entity, one scheduled settle) | 🟡 **BUILT 2026-12-11, not yet seen in the editor** (§4.8.3). Ambient drops only (`PrismStateManager.SetAmbientShield` → `PrismOctahedronShield.Disengage(quiet: true)`); a broken shield still sheds §4.8.1 debris. No graph or HLSL change. Falls back to the debris drop without Entities Graphics, when another claimant holds the mesh slot, or with `foldDrops` off. `PrismFoldMeshTests`; hand tests in `Docs/UNITY_VERIFICATION_CHECKLIST.md` |

Phase C — rogue paths & ecosystem visuals (each is standalone):

| # | Item | Status |
|---|---|---|
| C1 | `ClearPrisms` `_Alpha` fade → GLOBAL-uniform shader corridor, **promoted to a platform law** | ✅ SHIPPED 2026-08-04 — `ClearPrisms.cs` + its prefab DELETED and excised from Rhino/Dolphin/Serpent (−3 trigger colliders, −3 kinematic Rigidbodies), along with the dead `IVessel.AllowClearPrismInitialization()` opt-out. Replaced by `PrismOcclusionCorridor` (2 globals/frame) + `PrismOcclusionCorridor.hlsl` wired into **every graph a live prism can render with** (BlockGraph + ExplodingBlockGraph), bound at `VesselController.Initialize` so no vessel or mode can omit it, with runtime fail-loud (`PrismOcclusionDiagnostics`) and an edit-mode coverage test. Full design, the four enforcement layers, and the stated cost: §4.7 |
| C2 | `MaterialBlendUtility` (overheat danger trail + skim overcharge) → the one color pipeline | ✅ shipped 2026-08-01: utility DELETED. Overheat danger trail: the redundant direct blend removed — `IsDangerous` pre-`Initialize` already runs `MakeDangerous()` through the pipeline (per-domain danger material, clock or legacy transition); `EnableDangerMode`'s material param is legacy-ignored. Skim overcharge: rides `MaterialPropertyAnimator.UpdateMaterial(overchargedMaterial, …)` — visible on both render paths; the multi-material append semantic retired |
| C3 | AOE double-growers (`AOERadialBlocks`, `AOEDangerHemisphereBlocks`) → single engine stamp; fix dead `growthRate` field writes + `renderer.material` clone | ✅ shipped 2026-08-01: both bespoke `GrowToScale` loops deleted (growth = the one engine via `TargetScale` + `SetGrowthRate`); `MakeDangerousAsync` deleted — danger/shield now ride the pre-`Initialize` flag contract so `PrismStateManager` applies the proper per-domain theme materials (the `renderer.material` clone and the instanced-path-blind restyle are gone); hemisphere prisms now get the firing vessel's Domain like the radial sibling |
| C4 | `FireTrailBlockActionExecutor` → pooled + mover-contract or stamped ballistic clock; remove `Destroy()` timer (ecosystem law) | ✅ 2026-08-07: **resolved by deletion**, the C10 outcome. `FireTrailBlockActionExecutor` + `FireTrailBlockActionSO` (and their metas) are gone. They were unreachable — a repo-wide GUID sweep found neither script on any prefab, scene or `.asset`, no `FireTrailBlockAction` asset was ever created from the `[CreateAssetMenu]`, and no C# referenced them outside their own pair. Migrating a path nothing can execute would have shipped an untested one; deleting removes four latent bugs instead: the raw `Instantiate` (line 65, commented `// ADDED TO REMOVE POOL`), **two** racing `Destroy` timers on a visible prism (the deferred `Destroy(go, ProjectileTime)` and `MoveBlockForward`'s tail — the imposed death `Docs/ECOSYSTEM.md` §0 forbids), a per-frame `tf.position +=` with no `NotifyPositionChanged`, so a wired-up version would have drawn at the muzzle for its whole flight and been invisible to `PrismSpatialIndex`, and authored defaults where `friendlyFire = true` → `MakeDangerous` silently clears its own `shielded = true`. The turret path below is the pattern to author from if the ability is ever wanted |
| C5 | `FullAutoBlockShoot.MoveAndAnchorAsync` turret anchor flight → stamped clock translation + one anchor callback | ✅ SHIPPED 2026-08-07 — `MoveAndAnchorAsync` DELETED. `PrismFlightClock` in `PrismClockAnimation.hlsl` (not a separate file) + `_FlightStartTime`/`_FlightDuration`/`_FlightVelocity` (Hybrid Per Instance, wired into **both** live-prism graphs by `Tools/Shaders/wire_prism_flight_clock.py`) + `PrismRenderService.StampFlight`/`ClearFlightStamp`. The prism is spawned at the flight's **END POINT** with everything final and the vertex stage walks the visual in from the muzzle; zero CPU writes between the stamp and the anchor. **The open question in the prompt is answered: gameplay DOES collide mid-flight**, and it is the prism's *carried `Projectile`* that does it — detached at the muzzle, flown by the bullets' own `LaunchProjectile`, which is a projectile and keeps the ordinary gameplay-transform contract. That split is what lets the prism's transform be final at the destination. A stopping impact (SPACE < 5) re-stamps: one `NotifyPositionChanged` to the impact point, then `ClearFlightStamp`. The easing is the BULLETS' `cos(t·π/2T)`, so a turret prism and a bullet released together stay abreast. Also fixed here: the path never called `Prism.Initialize`, so every turret prism lived at `localScale` zero — invisible, with a zero-volume collider. Detail: `_Scripts/Controller/Vessel/R_VesselActions/SPARROW_TURRET_STANCE.md` |
| C6 | Fauna visual transitions → clock: ~~level-up bloom~~ (✅ 2026-08-25 — **(b)** parent scale is mover-contract, same as locomotion; redundant `GrowToScale` `NotifyBodyPrismsMoved` deleted — and **the whole sub-item is MOOT since 2026-08-26**: `Docs/ECOSYSTEM.md` §40 deleted `GrowToScale` with lifeform levels, leaving `WormFauna.GlideScales` as the only parent-scale animation and no playtest to run), ~~wither-from-extremities~~ (✅ C11 2026-08-25 — per-spindle StartTime offsets; visual order LOCKED), devour/graze suction, boid starvation fade | ☐ remainder (devour/graze suction + boid husk shrink; parent-scale and wither closed) |
| C7 | Flora growth tick / paced instantiation → stamped blooms (spawn scheduling stays CPU; visuals ride clock) | ✅ done by construction — closes with C6. Phyllotactic path: `PhyllotacticFlora.cs:432` `EnvironmentPrismPool.Get` (C13b 2026-08-25) → `:439` `AddHealthBlock` → `:440` `leaf.Initialize` → `Prism.BeginGrowthAnimation` → `PrismScaleAnimator.cs:219-237` (`StampClockGrowth`, STRICT-only). No flora-specific clock work remains. |
| C8 | Microscene conveyor recycle + first-population bloom → suction/bloom stamps (kills the per-frame notify storm) | ✅ shipped 2026-08-02 with the Wanderway grand-scale upgrade. `Microscene.AnimateScaleAsync` DELETED: the recycle is now (1) one grow-clock re-stamp per prism toward the animator min scale (budgeted, GPU runs the shrink), (2) `Prism.HideForTransport` + ONE container transform write, (3) a budgeted re-pose whose blooms are the standard creation stamps. The per-frame `NotifyPrismPositions` sweep is gone — it existed only because a container scale is invisible on the instanced path unless every child entity is re-synced every frame (§3.8 #1's failure, paid for rather than fixed). First population moved from `LayBatched` to `LayBudgetedAsync` so it rides the arena gate behind an `EnvironmentLoadVeil`. New: `Prism.BeginBulkTransport`/`EndBulkTransport` raises the creation-completion budget while transported mass re-enters |
| C9 | Cell swap retiring-world suction → per-prism suction stamps (fixes instanced-path invisibility, §3.8 #1) | ✅ SHIPPED 2026-08-25 — true suction on live prisms, not C8's grow-clock collapse-in-place. `PrismSuctionConverge_float` (world→object of the **point**, `w=1`) spliced LAST on `VertexDescription.Position` of BlockGraph + ExplodingBlockGraph (`Tools/Shaders/wire_prism_suction_clock.py`); four `PrismSuction*Override` + `PrismImplosionLocationOverride` on `PrismRenderOverrideSet.Prism` (the stamp-API trap: `StampSuctionClock` returned `false` because only the Implosion set carried them). `Cell.StampRetiredWorldSuction` → `Prism.StampSuctionToward` (collider off, stamp, `ResetBoundsToMesh` + `EncapsulateBoundsPoint`). Root `localScale` wait **kept for non-prism riders** (membrane / nucleus / cytoplasm / spindles) — instanced entities ignore parent scale, which is the bug; one write/frame on one transform is not the inventory item. Drain cadence 500/frame unchanged. Pooled returns `ClearSuctionClockStamp`. C13b 2026-08-25: issued environment/flora prisms `EnvironmentPrismPool.TryRelease` (unbounded inactive stack); remainder still `Destroy`; Wanderway stock is not gathered (`OnReturnToPool` discriminator unchanged). SuctionGraph keeps SequentialFaceConverger (fauna consumption); do not splice Converge there. |
| C10 | Worm segment make-room shift → stamped slide (locomotion stays mover-contract) | ✅ 2026-08-02: resolved by deletion — legacy `Worm.cs` removed in the worm-colony kaiju rebuild; `WormFauna` locomotion rides the mover contract (Docs/ECOSYSTEM.md §23) |
| C11 | Spindle `_DeathAnimation` fade (prism-adjacent) → clock inputs on spindle material | ✅ SHIPPED 2026-08-25 — `PrismDeathClock_float` on SpindleGraph + AnimatedSpindleGraph (`Tools/Shaders/wire_prism_spindle_death_clock.py`); stamp `_DeathStartTime`/`_DeathDuration`/`_DeathDirection` once; `PrismTimerManager` settle; `SetPropertyBlock(null)` recovers SRP Batcher after the fade. Ordered wither is `ForceWither(i * interval)` offsets (`LightFauna.WitherCoroutine` / `LifeForm.WitherToSkeleton`); `LeaveSkeleton` still before stamps; heart at `count × interval`. **SRP honesty:** MPB still unbatches DURING the ~1s fade (unique staggered StartTimes cannot share quantized fade materials without collapsing the ecology-LOCKED order). Do not fade HealthPrisms. Playtest outstanding → Prompt 11. |
| C12 | `PrismImplosion` watchdog → scheduler; orphan cleanup; `SkimFxRunner` stretch beam review; `CloakSeedWall` dead code removal | ✅ DONE 2026-08-25 (Prompt 7). Watchdog → `PrismTimerManager` from `OnEnable` (re-arm after stamp). Orphans: `TrailBlockBufferManager` + `TrailViewer` already deleted earlier. `SkimFxRunner`: vessel FX only (beam particle), not prism animation — recorded so it stops being re-litigated; pooling optional/out of scope. `CloakSeedWallAction.cs` (legacy ShipAction, guid `e4f432f2…`) DELETED; SO + executor + asset **kept** (Serpent.prefab; only live `IsTransparent` producer for checklist Phase 3) |
| C13a | Environment-laid prisms miss the clock path (the live repro: `grow:SpawnablePrism (Clone)`) | ✅ FIXED 2026-08-02 — root cause was NOT the raw-`Instantiate` lay: the shield engage-morph held `_exoticVisualActive` across the creation reveal, so `EnsureRenderEntity` was skipped at the exact instant the one-shot grow stamp fired. Fixed by §4.5 (a) entity existence ⊥ visibility + stamp-site self-heal + fact-based diagnosis, and (b) the birth rule (spawn-time shields snap). §3.8 #10 has the full anatomy. Pooling is orthogonal — a pooled prism with a `Shielded` kind failed identically; `BoostRingBuilder` only escaped because it defers shield kinds to `onGrown` |
| C13b | Environment lay pooling: `PrismTrailBuilder.LayOne` through a dedicated unbounded prefab-keyed pool so prisms **snap Blue** then `ChangeTeam` clock-lerps Blue→domain | ✅ SHIPPED 2026-08-25 (Prompt 14). **Not a clock fix** (C13a was; pooling never caused the miss). Design: `EnvironmentPrismPool` — standalone static + hidden DontDestroyOnLoad host; prefab-keyed stacks; **no capacity cap, never Destroy on Release overflow**. Membership = issued dict + `TryRelease`; **never** wire the prism's pool-return delegate (`Cell.RetireWorldIntoSuctionRoot` would vacuum Wanderway). `PrepareForLay` restores authored kind + scale window, `ResetToNeutralForReuse` (writes `currentDomain = Blue`, no `OnTeamChanged`) + `BindMaterialsImmediate`. `CloneBatchAsync` → `GetBatchAsync` (reuse first, `InstantiateAsync` shortfall only). Flora HealthPrism Instantiates folded (`PhyllotacticFlora` / `BranchingFlora` / `AssembledFlora`). Named, not folded: `Boid.cs`, `SpawnableBase` non-prism `leafPrefab`, `SpawnableCord`. Playtest outstanding → Prompt 11. **Do not restore "final domain material from frame 0"** — that was the Jade→Jade no-op. |
| C14 | Super-shielded prisms absorb hits SILENTLY — a deflection reads as a miss | ✅ SHIPPED 2026-08-15 — new `PrismJiggleClock` (HLSL) + `_JiggleStartTime`/`_JiggleDuration`/`_JiggleParams` (Hybrid Per Instance, wired into **both** live-prism graphs by `Tools/Shaders/wire_prism_jiggle_clock.py`) + `PrismRenderService.StampJiggle`/`ClearJiggleStamp` + `PrismSuperShieldJiggle` (the stamp site) + `PrismSuperShieldJiggleConfigSO` (the feel). Each FACE wobbles about the prism's object origin on an axis that PRECESSES about that face's own normal and NUTATES, decaying to exactly zero at `Duration` so the scheduled clear is invisible. Per-face and per-prism randomness is derived on the GPU from the face normal and the object-to-world translation — no seed stamped, no mesh channel authored, which matters because the super-shield stella carries neither tangents nor UVs (the tangent basis is built from the normal alone). **Not** the §4.7 global-uniform shape: this is §1 animation, not a view-dependent value. The four invulnerability gates that used to each carry their own `IsSuperShielded` early-return now route through ONE `Prism.AbsorbSuperShieldHit`. Design + the measured envelope: §4.9 |
| C15 | `ShapeDrawingManager` shrink-to-outline — per-frame `transform.position`/`localScale` Lerp, no render-bridge / spatial-index sync; **no §5 row**, so every sweep missed it | ✅ 2026-08-25: **resolved by deletion** (Prompt 15), the C4/C10 outcome. Unreachable — GUID `d375b1129a0a4e29b505296c9e510bdc` lived only on its own `.meta` after `MinigameFreestyle.unity` was removed. Exclusive dependents deleted with it: `ShapeDrawingCrystalManager`, `EndShapeDetailHUD`, `ShapeScoreDisplay`, `ShapeScoreData` (all GUID-only-on-own-meta). **Kept:** `ShapeDefinition` (painting toy), `SpawnableShapeBase` + spawnable shapes, `ShapeSign` / `ShapeCollisionTrigger` / `SpawnableShapeSign` / `ModeSelectTrigger`, `SegmentSpawner` (SkimRace live), SOAP events `EventOnShapeGameModeStarted` (`8484be0c8df25b94a9e0ba29131f8dc3`) / `EventOnShapePrismReturnToPool` (`33f47a5e536b78442a7f206db3ad7929`) — still wired on live prism prefabs to `Prism.ReturnToPool`; only the deleted manager `Raise()`d them; **never Raise them**; do not strip the EventListeners. Migrating a path nothing can execute would have shipped an untested clock path. |
| C16 | A LIVING health prism stands still while the limb it is bolted to bends — the lockup that reads as one creature comes apart | ✅ SHIPPED 2026-09-16 — new `PrismSway` (its own `PrismSway.hlsl`, which `#include`s `SpindleSway.hlsl` so the prism and the limb share the two wave constants rather than each carrying a copy) + `_SwaySpanX`/`_SwaySpanY`/`_SwayAxis`/`_SwayTiming` (Hybrid Per Instance, wired into **both** live-prism graphs by `Tools/Shaders/wire_prism_sway.py`, spliced immediately AFTER `PrismShieldMorph` so the two compose) + `PrismRenderService.StampSway`/`ClearSwayStamp` + `PrismSway` (the bake and the stamp site) + `Prism.OnCreationComplete` (a new one-line virtual — the stamp cannot live in `Initialize`, which runs before the companion entity exists and before `AssembledFlora` has re-parented the prism onto its spindle). The prism reads the LIMB'S OWN shear field evaluated at its own vertices, so the two move together **bit-identically** rather than approximately; `verify_prism_sway.py` T3 asserts exactly that against `SpindleSway`, which is why the limb height is folded into the span BEFORE the sine. Everything stamped is a constant of the attachment, so there is no start time, no duration and no per-frame CPU. A ZERO span is the exact no-op and is the default, so trails, authored environments and the skeleton a dead lifeform leaves behind (`HealthPrism.LeaveAsSkeleton` clears the stamp) are unchanged — which is the feature: **living mass is the mass that moves**. Design, the four proof layers and the instance-data cost: `Docs/ECOSYSTEM.md` §47 |
| C17 | The Urchin's CRADLE — the mass around a RIDING Urchin drapes onto its hull (a per-frame, per-prism deformation that a per-prism material write would have made a §1 violation) | ✅ SHIPPED 2026-09-16 as the THIRD §4.7 global-uniform citizen (§4.7.2); **RE-CUT 2026-09-22 from a per-triangle rigid motion to a high-poly radial DRAPE** after the per-face and per-wedge cuts were both rejected on look (*"this looks terrible"* → a 10x tone-down → *"really bad to the point i put this down"*) — a deformation is only as smooth as the surface it moves, and 24 triangles is not a surface. Now: `HighPolyPrismMesh` (the identical solid subdivided 16x per face axis, 3,072 tris, SHARED so the swapped prisms still batch) + `PrismCradle`'s residency pass (`Prism.SetRenderMeshOverride` on the nearest prisms within `hullRadius + drapeReach + residencyMargin` — a STATE CHANGE, final at the instant it is applied, like a shield engaging, and budgeted at 24 prisms; it declines any prism already holding an override and only clears one that is still its own) + `PrismCradle.hlsl` (`PrismCradleDeform`, VERTEX stage, 4 slots — the object-space Tangent Vector the wedge cut needed is GONE, the map reads only world position and normal — spliced LAST on both live graphs by `Tools/Shaders/wire_prism_cradle.py`, whose migration is now written against slot DIRECTIONS so it runs in both directions and sweeps the feeder nodes an old signature orphaned) + `PrismCradleSource` (ensured on every Urchin by `GunVesselTransformer.Initialize`, gated on `IsRiding`) + `PrismCradleConfigSO` (`Resources/PrismCradleConfig`: 6 u drape reach, exponent 1.5, max strength **1**, subdivision 16, 24 resident prisms, 2 u residency margin, 0.25 s in / 0.4 s out). The map is ONE line — `p' = U + dir·(d − s·k(s)·w)` — with a falloff C1 at both ends (no seam) and the ANALYTIC inverse-transpose for the normal (the cheap lerp-toward-the-sphere-normal shortcut pops where `n·dir` crosses zero, which is a line down the middle of the ridden prism's side faces). Proven by `Tools/Shaders/verify_prism_cradle.py` (clang++ over the SHIPPED file: identity off/beyond reach, the wrap onto the surface along the outward radial, the lip never past the surface and never folding, radial purity, the normal proven by CONVERGENCE RATE — halving the patch quarters the error, 0.32 → 0.0058 — no seam at the reach, affine in the weight, dominant slot, plus a negative control that PLATEAUS at 0.74 with the radial Jacobian term neutered). Not run in the editor. |
| C18 | The Rhino sword's kills burst into debris like any other death — a blade reads as a blast | ✅ SHIPPED 2026-09-26 (§4.10) — a blade kill is a CUT: two pure render entities per prism on the shared `HighPolyPrismMesh`, the far skin centrally projected onto the cut plane (`PrismSlice.hlsl`), rigid hinge-opening motion and a dissolve from the cut face, all off one stamp per half; batched spawn/retire (`PrismSlice.cs`, `PrismRenderService.SpawnSliceDebrisBatch`), explosion fallback on any refusal, budget 115k triangles / zero colliders. Proven offline by `verify_prism_slice.py` (execution + glslang) and `PrismSliceTests`; **not run in the editor** |
| C19 | A BLACK HOLE — mass around a spawned gravity well orbits, spirals in and is consumed, and bends on screen as it goes (a per-frame, per-prism deformation and a per-frame, per-prism MOVE) | ✅ BUILT 2026-10-07 (§4.7.4, `Docs/BLACK_HOLE.md`) — the MOVE is live gameplay data under the movers contract (three chained Burst jobs over the admitted bodies — read-only pose read, `IJobParallelFor` integration, transform write-back — + `SetTransformsBatch` + `UpdatePositionsBatch`; `GravityBody` on every prism prototype, disabled until admitted), the BEND is a §4.7 global bank (`PrismGravityWarp.hlsl`, spliced immediately before the cradle on both live graphs) drawing the GR tidal tensor as one affine stretch per prism — no residency since the 2026-10-08 re-cut; captures go through `Prism.Consume` with the hole as the implosion sink. Proven offline by `verify_prism_gravity_warp.py` (thirteen properties + negative control), `BlackHoleTests`, `BlackHolePhysicsTests`; **not run in the editor** |
| C20 | Prism-movement collisions die as the ordinary explosion at every load | ✅ SHIPPED 2026-10-14 (§4.12) — at ladder level 1 a collision death is a COLLISION BURST: one pure render entity per prism on the unwelded `HighPolyPrismMesh` (s10), four kinds (shatter / bloom / unravel / glitter) off one stamp on the slice's carrier, sharing the explosion's flight, life, palette, size and linear fade (the Collision Burst Lab measured that this does NOT yet squint as the explosion — 0.33–0.47 against a 0.08 band; decision open, `Docs/Studios/COLLISION_BURST_LAB.md`); **round 2 (same day): game-wide DETAIL LEVELS** — destruction explosion → shatter → glitter and stealing grade → bloom / unravel / flake shed, by size on screen, no white accents (§4.12, `PrismInteractionLod`); explosion fallback on any refusal, budget 57,600 triangles / zero colliders. Proven offline by `verify_prism_collision_burst.py` (execution, 4 negative controls, glslang) and `PrismCollisionBurstTests`; **not run in the editor** |
| C21 | The five lab-only burst kinds (shatter, bloom, unravel, glitter, flake) still ship in the burst shader's every-kind program | ⬜ OPEN (decision) — since round 11 the game draws destructions with the fragment-only program and steals with the roll-only one (`multi_compile_local _ _BURST_FRAGMENT _BURST_ROLL`); the every-kind program is reached in the game only if a shed weight other than `rollWeight` is raised above 0 (all 0 in `PrismInteractionLodConfig.asset`). The kinds' code (~400 HLSL lines, `PrismBurstShatter` / `Bloom` / `Unravel` / `Flake` and the glitter tiling) stays for the Collision Burst Lab's Archive comparisons. Decide: keep them reachable (design options) or strip them from the game shader and keep them lab-only. Measure first: the every-kind program's register count against the fragment-only one (a shader compile report in the editor). |
| C22 | The destruction cut's meshes still carry the explosion's UV0 (`HighPolyPrismMesh.PopulateCut`, `PrismSierpinskiTiling.WedgeUV`) | ⬜ OPEN (debt this branch created) — no shader reads it since round 9 (the fragments shrink instead of eroding), but `EveryFragmentWearsItsWedgesExplosionUV` and the lab parity check `uv_vs_prism` pin it. Remove the channel, the test and the check together, or keep it as a layout invariant and say why in the mesh's doc. |
| C23 | A settled prism kept paying for its bloom and its (absent) sway: the entity path never cleared the grow stamp (`ClearGrowStamp` ran only on the §4.11 twin and pool reuse), so every prism that ever bloomed evaluated `PrismGrowScale`'s exp() and three per-instance loads per vertex for life, and `PrismSway_float` ran two sines on every prism with a zero span | ✅ BUILT 2026-11-10, not yet compiled in the Unity editor — every `PrismRenderService.StampGrow` pushes ONE entry `(fireTime, handle, stampTime)` on a single shared due-queue, `PrismGrowStampClearQueue` (a preallocated min-heap of structs, 1024 doubling to a 2^18 cap, no per-entry allocation), at `t0 + (ln max\|1-s0\| + 27 ln2)/k`, the first time the shader's float32 factor is exactly 1.0f (threshold 25 ln2, measured; `PrismGrowStampClearTests`). The render service's existing LateUpdate flush host drains it after visibility and transforms: O(1) when nothing is due, O(log n) per pop, at most 1024 clears a frame. Entries are never cancelled: each pop re-reads the entity's current stamp (`Decide`), so a retarget, restore or pool reuse makes an old entry a no-op and a same-instant re-stamp with a later end pushes itself again. No `PrismTimerManager` entry, no delegate. `PrismSway_float` returns `PositionOS` when both spans are exactly zero (`verify_prism_sway.py` T2b: equal to the full path, only a -0 coordinate can come back +0). Offline estimate (unity-standins prism worker, DOTS-modelled SPIR-V): resting-prism vertex path ≈ 415 → ≈ 270 executed instructions. |

Phase D — lock-in:

| # | Item | Status |
|---|---|---|
| D1 | Docs locked (this file + CLAUDE.md anti-pattern + manager banners + cross-refs) | ✅ shipped (2026-07-31) |
| D2 | Delete the retired classes + scene components (`PrismScaleManager`, `MaterialStateManager`, `PrismEffectsManager`'s animation passes + Burst jobs, `AdaptiveAnimationManager` frame-skip machinery, retired animator fields, `TrailViewer`) | ✅ DONE 2026-08-02, programmatically: classes deleted; components excised from `PrismManagers.prefab` + `Urchin.prefab` by fileID (machine-verified reference-free); `PrismEffectsManager` slimmed to convergence refresh + zombie audit; animator dead surface stripped (`IsAnimating`/`IsScaling`/registration/…); `GameLoadSampler` re-sourced to `PrismSpatialIndex.LiveCount` + effect `EnabledInstances` + `PrismDebris.LiveDebrisCount` (most deaths now live on the batched debris carrier); `AdaptivePerformanceSetting` documented INERT. PhaseThresholds re-baseline ✅ 2026-08-02 (`PRISM_CLOCK_WIRING_CHECKLIST.md` Phase 6; `Docs/ECOSYSTEM.md` §18) |
| D3 | In-editor verification pass (all migrated paths, both render paths, load-gate + hitstop + pause) | ◐ 2026-08-25 — Validate Clock Wiring ✅; grid pause froze `PrismClock.Now` (3404.3060 for 1.5 s real). Menu_Main freestyle **ON**; ring bloom+collider ✅ (`visualScale` blooming, `worldBox` already full target, collider enabled). SkimRace **skipped**. Console is **not** zero `[PrismClock]`: `shieldShatter` refused (`ents=26085`). |
| D4 | Retire the pooled `PrismExplosion` / `PrismImplosion` *death* spawn path | ✅ **DONE 2026-08-25 for death pooling; Grow kept.** Factory `SpawnExplosion`/`SpawnImplosion` are batch-only (declined request warns once and drops — no `Get()`). Authored config stays on the pool prefabs (`PrismDebris.Configure` / `ConfigureImplosion`). Explosion pool never Get()d, not prewarmed. Implosion pool prewarm 64→12. `GameLoadSampler` counts batched death + pooled Grow. **Do not delete `PrismImplosion` / `StartGrow` / `OnGrowCompleted`** — Sparrow ReverseSuction is a live producer. Gate (§4.6.2 + this file's benchmark half) landed first. |

---

## 6. Handoff — wiring complete (record, not a live gate)

> Step-by-step checklist: `Docs/PRISM_CLOCK_WIRING_CHECKLIST.md` (phases 1–4 ✅,
> Phase 6 / D2 ✅ programmatically). **Do not tell a fresh session to "wire the
> graphs per §4.4" — that work finished 2026-08-02.**

**STRICT MODE has been the only animation path since 2026-08-01.** All four graph
phases are ✅ wired programmatically in-branch and playtest-confirmed (checklist
Phases 1–4; tracker A1 / B1–B3). D2's programmatic deletion pass landed
2026-08-02 (`PrismScaleManager`, `MaterialStateManager`, animation passes in
`PrismEffectsManager`, `AdaptiveAnimationManager`, `TrailViewer`). PhaseThresholds
re-baseline ✅ 2026-08-02 — six freestyle configs re-authored from measured baselines
(`Docs/ECOSYSTEM.md` §18; checklist Phase 6).

**What remains is verification and playtest debt — not wiring:**

| Remainder | Where |
|---|---|
| **C11** — starve + joust wither look-verify (Prompt 13, shipped 2026-08-25; playtest never run) | `Docs/UNITY_VERIFICATION_CHECKLIST.md` Prompt 13; Prompt 11 item (8) |
| Phase 5 / **D3** — SkimRace still skipped; `[PrismClock] shieldShatter` refusal is live (Menu_Main freestyle + ring bloom + pause recorded) | Checklist Phase 5 |
| **Phase 8** — corridor active on Menu_Main Squirrel (r=5.51); radii audit done (Serpent 50.40 ⚠); steps 1–7 (cone, nose-clearance, SHATTER-at-speed, UV wipe) **not confirmed**; SHARD3D kernel 6 coverage proven offline (0.00783), look-at-speed **unearned** | Checklist Phase 8 |
| **Phase 9** — Engage NRE=0 on Menu_Main; `shieldShatter` overlay refused; bloom-from-centres + steps 3–6 not run; YAML `outSlope: 2` confirmed not “fixed” | Checklist Phase 9 |
| **Phase 10** — super-shield jiggle (C14) first playtest passed; steps 2, 3, 5 still outstanding (2026-08-25: grid + Menu_Main `ActivateSuperShield` + `Damage` confirmed absorb / 0 debris; Squirrel is not the sword vessel) | Checklist Phase 10 |
| **D4** — pooled death spawn | ✅ retired 2026-08-25 (batch-only; declined request dropped). **Grow stays pooled** (Sparrow ReverseSuction). Prefabs remain CONFIG. |
| **C13b** — environment-lay pooling | ✅ shipped 2026-08-25 (unbounded `EnvironmentPrismPool`; snap Blue then ChangeTeam clock-lerps). Playtest outstanding → Prompt 11 item (9): Blue→domain spawn repaint + Wanderway conservation across a cell swap. |
| **C15** — ShapeDrawingManager shrink-to-outline | ✅ resolved by deletion 2026-08-25 (Prompt 15). Unreachable after `MinigameFreestyle.unity`; exclusive dependents gone; SOAP events kept on live prefabs (inert). No clock path to playtest. |

If graphs revert, prisms snap and the console logs one `[PrismClock]` error per unwired
material — run **FrogletTools > Ecology > Prism Animation > Validate Clock Wiring**
and the Phase 5 protocol; do not fall back to CPU animation.

## 7. Enforcement

- **CLAUDE.md ▸ Anti-Patterns** carries the rule; any PR adding a per-frame prism
  visual write is rejected on review.
- Every new prism visual state MUST arrive as: pool material + stamp + clock shader +
  scheduled swap. If a state seems impossible to express that way, that is a design
  discussion (see §1 "animation vs. live gameplay data") — not a license for a
  per-frame loop.
- **Edit-mode suites** (CI via `bleeding-edge-guard.yml` edit-mode test run):
  `PrismClockWiringTests` (iterates `PrismClockWiringValidator.Specs` — grow, color,
  explosion, suction, flight, shield-morph, jiggle, plus erosion / back-face /
  destruction sight, live-graph `PrismSuctionConverge`, and their load-bearing
  edges; corridor is delegated to `PrismOcclusionWiringValidator.CheckGraphWiring`
  so Validate Clock Wiring is not silently partial; a graph revert that drops a
  Hybrid-Per-Instance property fails naming the property and the graph),
  `PrismCellSwapSuctionTests` (prototype suction cluster, graph props, Cell stamp
  sites, HLSL Duration-0 identity),
  `PrismShieldMorphTests`, `PrismOcclusionCoverageTests` (also names SuctionGraph as
  a live corridor exclusion), `PrismSuperShieldJiggleTests`,
  `PrismDeathVisualTierTests`,
  `PrismSpindleDeathClockTests` (SpindleGraph / AnimatedSpindleGraph carry
  `PrismDeathClock` + Hybrid `_Death*`; live prism graphs do **not**;
  `Spindle.cs` has no per-frame fade; ordered wither is `ForceWither(i * interval)`),
  `EnvironmentPrismPoolTests` (C13b: unbounded pool, no pool-return-delegate wire,
  LayOne/CloneBatch do not raw-Instantiate, Cell TryRelease + trail discriminator
  kept, flora HealthPrism Instantiates folded, Boid / SpawnableBase / SpawnableCord
  still Instantiate, `ResetToNeutralForReuse` does not raise `OnTeamChanged`).
- **Python `--check` gates** (CI via `bleeding-edge-guard.yml` + `unity-ci.yml`,
  no Unity licence): `Tools/Shaders/wire_prism_backface_fade.py`,
  `wire_prism_destruction_sight.py`, `enable_prism_alpha_clip.py`,
  `wire_prism_occlusion_corridor.py`, `wire_prism_shield_morph.py`,
  `wire_prism_flight_clock.py`, `wire_prism_explosion_erosion.py`,
  `wire_prism_jiggle_clock.py`, `wire_prism_suction_clock.py`,
  `wire_prism_spindle_death_clock.py`. These cover
  the *node splices* that stay python-owned (Auto-Wire stamps Hybrid-Per-Instance
  properties including `_ShieldMorph*` and the live `_Suction*`/`_Location`
  cluster; it does not re-draw CF nodes or edges) plus opaque+clip, corridor
  topology, and spindle death fade. Ten python gates. Do **not** dump
  `PrismDeathClock` onto BlockGraph Specs.
- **FrogletTools validators** (editor-only; the **Specs** they print are CI-gated
  by `PrismClockWiringTests`): **Validate Clock Wiring** (ANDs the corridor graph
  census), **Validate Occlusion Corridor**, plus the occlusion dither lab for
  kernel tuning.
- The three CPU animation managers (`PrismScaleManager`, `MaterialStateManager`,
  `AdaptiveAnimationManager`) were **deleted in D2 (2026-08-02)**. New registrations
  into their per-frame passes are impossible — any revival is a regression.
