# Fleet elemental gaps — what is INCOMPLETE, and what merely looked it

**Measured 2026-09-18** with `python3 Tools/Build/element_ability_table.py --gaps`, after the
element-scaling unification (`ELEMENT_SCALING_UNIFICATION.md`), its follow-up pass, and the merge
of the Serpent scope + rifle branch — which filled two of the slots this report first listed while
it was in review. **Re-run the tool before acting on any row here**; every count below is a
transcription with a date on it.

This is the vessel-**incompleteness** report the refactor asked for. Everything here is a
DESIGN gap: a slot nobody has filled. Every wiring inconsistency the same pass found was fixed
rather than reported, and §3 lists those so the two are never confused again.

---

## 1. The open design slots (3 rows, 2 vessels — ALL FILLED as of 2026-10-16)

Each was `(open design slot)` in its own map asset — the entry exists, names no ability, binds no
input, and nothing in code reads that element on that hull. None is a regression; none has ever
been filled.

| Vessel | Element | State | What filling it costs |
|---|---|---|---|
| ~~**Rhino**~~ | ~~Charge~~ | **FILLED 2026-10-16:** Sword Energy (`chargeEnergyGainMultiplier` ×1 → ×2, floored ×0.5, on `SwordfishSkimmerDamagePrismEffect.asset`) + **Live Wire** (`ShieldSkimmerScaleConfigSO.liveWireUpgradeElement`) | |
| ~~**Rhino**~~ | ~~Space~~ | **FILLED 2026-10-16:** Blade Reach (`Skimmer.Scale` 30 → 50 on `ForceFieldSkimmer Variant`) on the row whose L5 **Breaker** had shipped 2026-10-13 | |
| ~~**Serpent**~~ | ~~Mass~~ | **FILLED 2026-10-09:** Seed Wall + Lockdown (`R_VesselActions/SERPENT_SEED_WALL.md`) | |

This report opened at **five** such rows. The Serpent's **Charge** and **Space** were two of them
and were filled upstream, by the scope + rifle branch, while this one was in review — see "What
the two vessels DO have" below. That is the reason the header says to re-run the tool: a gap list
is a snapshot, and another branch closing a gap looks exactly like this report being wrong.

With the Rhino's two rows filled, **this section has no open row left** (`--gaps` on 2026-10-16
lists only the Grizzly, a different shape: all four of its rows still carry the retired generic map
multiplier, its Mass changes no number and its Charge L5 is prose — `FLEET_MAPS.md §1`).
`Docs/ElementalAbilitySystem/FLEET_MAPS.md §2` carries the approved maps and any remaining
un-approved PROPOSALS. A proposal is not a backlog: **do not implement one without sign-off**, and
do not invent a mapping to make the audit green — an invented mapping is worse than an honest
hole, because the next reader cannot tell it from a designed one.

### What the two vessels DO have

| Vessel | Element | Ability | Live scaling | L5 |
|---|---|---|---|---|
| Rhino | Charge | Energize *(2026-10-26; was Sword Steal, before that Sword Energy)* | `stealScale` ×1 → ×2.5, floored ×1 (`SwordfishSwordStealBySkimmerEffect.asset`) — petals a sword hit takes | **Sword Steal** *(2026-10-26; was Live Wire)*: the hit's petals land on the Rhino instead of being ejected (`stealUpgradeElement`) |
| Rhino | Mass | Afterimage *(2026-10-16; was Trail Slabs)* | `massVolumeMultiplier` ×1 → ×2.5, floored ×0.25 (`SwordfishSwordAfterimageConfig.asset`) — afterimage VOLUME, at the replicated level | **Danger Afterimages** |
| Rhino | Space | Blade Reach *(2026-10-16; Space ALONE since 2026-10-26)* | `Skimmer.Scale` 24 → 40 (the Rhino's own `ForceFieldSkimmer Variant` instance in `Rhino.prefab`) — the blade's only length source; the camera follows it | **Shield Breaker** *(2026-10-26; was Breaker)*: the sword can pop super-shielded prisms at all, still with an energized blade (`ShieldSkimmerScaleConfigSO.superShieldUpgradeElement`) |
| Rhino | Time | Ramp Spool | `timeAccelerationMultiplier` ×1 → ×2.5, floored ×0.5 (`RhinoRampBoostAction.asset`), read live since 2026-10-16 | **Momentum** *(2026-10-16)* |
| Serpent | Charge | Sniper Shot | `stripMultiplierAtFullCharge` 2 on `SniperShotAction.asset` (petals per hit; since 2026-12-11 — the recovery, `cooldownMultiplierAtFullTime` 0.45, moved to Time), read through `ElementalScaling.Multiplier` in the executor | **Pierce** |
| Serpent | Mass | Seed Wall | `massSizeMultiplierAtFull` 2 on `SeedWallAction.asset`: brick size AND lattice spacing, snapshotted at placement (`SeedAssemblerActionExecutor.SnapshotWallShape`) | **Lockdown** |
| Serpent | Space | Scope | `zoomDepthAtFullSpace` 2 on `SniperScopeAction.asset`, same channel | **Deep Focus** |
| Serpent | Time | Solid Fuel Pellets | `timeDurationMultiplier` ×1 → ×1.6, floored ×0.25 (`ConsumeBoostAction.asset`) — burn DURATION per pellet | — |

*Trail Slabs is gone (2026-10-16), and was never a live ability: `GrowTrail`'s grow loop never
ran (`Begin` cancelled itself) and its shrink loop never ran either (every scaler already sat at its
1.0 floor), so the `massMaxSizeMultiplier` ×1 → ×1.5 this table used to list scaled a number nobody
saw. Deleting it changed nothing on screen.*

The Serpent's two new rows scale through `ElementalScaling.Multiplier(status, element, atFull,
minMul)` — a per-executor read of an authored endpoint on the ability's own asset — rather than
through an `ElementalFloat`. Both shapes are parameter-addressed and both are fine; the retired
channel was the generic one keyed on the ELEMENT (`handler.Multiplier(element)`), which reached
every reader of that element at once. Nothing on this branch needs to change for them.

⚠ The Rhino's **Time** and the Serpent's **Time** each lost an undeclared SECOND application of
Time when the generic channel was removed (ramp ceiling ÷2.5, boost speed ÷1.6 at Time 10).
Neither number was ever authored as a design. **Both still need a playtest** — BACKLOG 5.2.

---

## 2. Level-5 slots deliberately left unfilled (1 row)

These vessels' abilities are complete; the qualitative UPGRADE is the open slot. Each says so
in its own map asset, and the table prints `L5 -` with no disagreement flag.

| Vessel | Element | Ability | Why there is no upgrade |
|---|---|---|---|
| **Manta** | Time | Soar | "Wake Highway" was built and **cut** in 2026-09 after its first playtest — a boost ring read as an unexplained launcher. Nothing replaced it. |

Both Scarab rows that sat here were FILLED on 2026-10-29 (Garrett's recut, `SCARAB.md §7`): Mass 5 is **Sun Cores** (a
scored switch's dais rises with its super-shielded suns) and Space, now Nucleus Seeding, is **Core Breaker** (your balls
destroy super-shielded prisms).

The Scarab's Mass row, while it was open, was the one worth reading twice. The map went on **declaring** Armored
Switch for three weeks after the code retired it, and the entry's `AbilityDescription` still
described the prism fill as a thing Mass grows. Every surface that asks the map — the HUD
lockup, the launch panel's controls block, this documentation set — reported a wired upgrade.
It was corrected on 2026-09-18 to a `(open design slot)` entry that records the retirement.

> **The general rule: retiring a MECHANIC is not finished until the DECLARATION that names it
> is retired too.** A map entry is not documentation, it is data several live surfaces read.

---

## 3. What was NOT incompleteness — fixed, not reported

The same audit first reported **12** disagreements: seven were the tools and the data lying
about the code rather than the code being unfinished (all seven fixed, below), and five were the
design gaps §1 opened with. They are listed because each is a shape that will recur.

| # | Looked like | Actually was |
|---|---|---|
| 1 | Manta / Rhino / Squirrel each had a stray Scarab "Snap Dash" gate | `follow_static_calls` matched a bare `TypeName.` **inside a doc comment and two `[Tooltip]` strings**. Un-indexed scripts were read RAW, so comments were live text. Now comment- AND string-blanked. |
| 2 | **Manta Charge + Manta Space: "UPGRADE IS PROSE — no live gate"** | Both upgrades are fully implemented (`MantaStingActionExecutor.cs:295-296`). The executor writes `IsUpgradeActive(CosmicShore.Data.Element.Charge)` — **namespace-qualified** — and the tool's pattern was anchored on the bare `Element.X` spelling, so it read "Charge" as a serialized field name and dropped the gate. |
| 3 | **Squirrel Space: "NO SCALING — this element changes no number"** | `Skimmer.Scale` is authored 15 → 30 on Space, as a **nested-prefab-instance override** — scattered `m_Modifications` entries rather than a contiguous block. Six of twelve vessel prefabs author a float this way and all six were invisible. |
| 4 | Scarab Space named the skimmer radius, not the ball | `ScarabBallForge.BallSizeScale` is a C# `static readonly` (that class is static and can hold no serialized field), so its endpoints exist only in a field initializer. The tool now reads those too — which also covers the rule-4-i case where an asset predates the field. |
| 5 | Rhino Mass / Scarab Mass "gate exists but the map names no upgrade" | Both gates are branches guarded by `massUpgradeShieldsTrail` / `turnUpgradeShieldsTrail`, **absent from those prefabs' YAML and initialized `false` in C#**. `guard_state` only read authored YAML, so an unauthored bool counted as live — on ten of twelve hulls. |
| 6 | Rhino Mass appeared to scale twice | `GrowTrailActionSO.maxSize` was authored `Enabled` with a 4 → 8 Mass ramp **that had never run once**: it is declared on a ScriptableObject and read as `.Value`, and the binder reflects over MonoBehaviours only. Two more shipped the same way (`GrowSkimmerAction.shrinkRate` Charge 6 → 2, `FullAutoAction.speedValue` Space 375 → 4875). All three authored `Enabled: 0`; behaviour is byte-identical. *(2026-10-16: `GrowTrail` and `GrowSkimmer` were then deleted outright — neither action ever ran on the Rhino, so the removal is behaviour-neutral.)* |
| 7 | — (found while auditing 6) | `ElementalFloatBinder` was dead AND broken: it set a property named `"Ship"` that does not exist (`?.SetValue` → silent no-op) and its "clone" copied only `Value`, dropping `Min`/`Max`/`element`/`Enabled`. Its one reference was a commented-out call. Deleted. `AOERadialBlocks.depthScale` was a `private` ElementalFloat with **no `[SerializeField]`** — unserializable, permanently 1, and multiplying pooled instance fields, so a non-1 value would have compounded on reuse. Deleted. |

A footnote on #1 that is worth more than the fix: **the same defect then appeared in the new
gate**, within the hour. `check_elemental_floats.py` scanned raw C# for `ElementalFloat <name>`
declarations, and the comment recording #7's deletion quotes the deleted declaration verbatim —
so the removed field was back in the tool's inventory, from its own obituary. Both scanners now
blank comments and string literals. *A tool that matches code by pattern must not read prose,
and prose quotes code constantly — including the prose you write to explain the deletion.*

The standing guard against #6 is **`Tools/Build/check_elemental_floats.py`** (`--check`,
`--self-test`). It fails the build on any ElementalFloat that is authored `Enabled` with
`Min != Max` on a ScriptableObject nothing evaluates. It is keyed on the asset's own
`m_Script` guid, because a field NAME is not an identity — `maxSize` is declared on two
ScriptableObjects *and* on the MonoBehaviour `GrowActionBase`, and a name-keyed first cut
exempted both SOs. It also **states how many blocks it scanned**: its first version computed
`ROOT` one directory too high, scanned nothing, and reported OK.

---

## 4. One thing that was reported as a defect and is NOT

`ResourceSystem.GetLevel` is `FloorToInt(effective * 10)`, and `BACKLOG 5.5` recorded the
classic worry: `0.7 * 10` is `6.999999999999999`, so the floor is 6 and a pilot on level 7
reads as 6 — which would move the level-5 unlock test and the HUD petals together.

**Measured, in real C#: it does not happen.** The arithmetic is float32, not double. `0.7f` is
`0.699999988`, and `× 10` rounds to *exactly* `7f` (the error is under half an ulp at that
magnitude). Crystal progression also accumulates `+= 0.1f`, which drifts **upward**, away from
the boundary. All 26 cases — 15 accumulated steps and 11 direct ones — land on their integer.

Locked as `ElementalScalingUnificationTests.CrystalProgressionLandsOnEveryIntegerLevel`, as a
**standing refutation**: the hypothesis is refuted once rather than re-derived by the next
person who reads `FloorToInt` and reasons in double.

> **When a model and a build disagree, find out which one is wrong before recording it as a
> defect.** This one cost a backlog row and nearly cost an unlock-threshold change.

---

## 5. Still open, tracked in `BACKLOG.md`

| # | Item | Kind |
|---|---|---|
| 5.2 | Rhino + Serpent playtest (each lost an undeclared second Time application) | balance |
| 5.4b | **Six** ElementalFloat fields on five MonoBehaviour actions under `VesselActions/` (the pre-`R_` generation, still live on Falcon, Shrike and **Urchin**) read `.Value` and rely on the legacy bound path. Converting them to `EvaluateLive` is behaviour-neutral and needs the editor. | cleanup |
| 5.7 | ~~**Nine** SO-hosted `ElementalFloat` fields are only ever read as `.Value` and should be plain `float`s~~ — **SHIPPED 2026-09-20.** All nine are now `float` (`depthScale` 1, `boostMultiplier` 3, `projectileTime` 3, `speedValue` 375, `maxSize` 120, `shrinkRate` 6, `boostMultiplier` 1.25, `maxSize` 4, `shrinkRate` 1), each scalar equal to the block's authored `Value`. Two corrections to this row as written: **four of the nine exposed the whole `ElementalFloat` as a public property**, so it was an API change and not a field rename (`FullAutoActionSO.SpeedValue` turned out to have zero consumers and is deleted); and **it did not need the editor** — the hazard is the serialized DATA, because changing the type turns the YAML from a mapping into a scalar and Unity falls back to the C# initializer for a key it does not find (rule 4-i), which on `GrowSkimmerActionSO.maxSize` would have been a 40× blade-length change with nothing to report it. The migration rewrote every block in the same commit, asserting the old `Value` against the new scalar before writing. | **SHIPPED** |

Nothing in this document has been run in the Unity editor.
