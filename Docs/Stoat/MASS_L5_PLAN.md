# Stoat Mass level 5: the super-shielded stone, Neutron Star

Written 2026-12-09; confirmed by Yash on 2026-12-10 and being built (§9 holds his decisions). The comparison
artifact: https://claude.ai/artifact/6j1NH2CF5nKJwcdRLeCEFh (shielded vs super-shielded under a shot, a black hole, a
thief and a bite, plus the Mass-size slider).

**Yash's spec.** When a black hole dies, it leaves a **SUPER-shielded** prism (instead of a shielded one), whose size
is proportional to the hole's mass petal count.

**The base it upgrades** is `Docs/Stoat/MASS_PLAN.md` (stoat-mass-plan, PR #2645, not merged when this was revised on
2026-12-09). Its choices, which this plan now follows:
- Swallowed rival prisms feed the **Stoat's** Mass (every `prismsPerFeedLevel` = 10 is one petal, the salvaged
  commit `5294fdc832`).
- A hole that swallowed at least `stoneMinSwallowed` (3) prisms leaves a **stone**: one shielded prism of the Stoat's
  domain, laid where the hole was when its fade ends.
- The stone's scale = `TrailBaseScale × clamp(stoneScaleAtZero + stoneScalePerPetal × massPetals, stoneScaleMin,
  stoneScaleMax)`, read from the Stoat's **own** Mass petals, which are already replicated. So the base stone already
  grows with Mass.
- Its shield tier comes from one config method, `StoatSlingConfigSO.StoneShield(status)`, and the lay is one helper,
  `StoatStone.Lay(..., shield)`. That is the seam for Mass 5.

**So Mass 5 changes one thing: the stone's tier goes from shielded to super-shielded.** The size scaling Yash asked
for is the base plan's formula, unchanged. One consequence: Mass 5 is only active at Mass 5 or more, so every
super-shielded stone is at least `(1.5 + 0.305 × 5) × 0.4 = 1.21×` a trail prism, and up to `1.82×` at Mass 10 (`superStoneScale` 0.4
since 2026-12-12, the last section; 3.03× and 4.55× before it, and 4× and 6.5×
before 2026-12-10, when Yash cut the largest stone to 70%: `MASS_PLAN.md`, last section).

**2026-12-19 rebalance (`MASS_PLAN.md`, last section):** the stone rule is now `1.0 + 0.1 × petals`, between 0.5 and
2.5, and `superStoneScale` is 0.45, so a super-shielded stone is `0.675×` the base slab at Mass 5, `0.9×` at Mass 10
and `1.125×` at the most (about two to ten trail prisms of volume). The feed is off: Mass 5 is reached by Mass crystals.

---

## 1. What is on bleeding-edge today (read from the code, 82e00ab684)

### 1.1 How a level-5 upgrade is wired

- `Assets/Resources/ElementalAbilityMaps/Stoat.asset` holds one entry per element: `AbilityLabel`,
  `AbilityDescription`, `UnlockLevel: 5`, `RelockBelowLevel: 4`, `UpgradeLabel`, `UpgradeDescription`. The map is
  text only; it gates nothing (`Docs/ElementalAbilitySystem/ARCHITECTURE.md`).
- The behaviour is gated in code on the replicated unlock bit,
  `status.ElementalAbilityHandler.IsUpgradeActive(Element.X)`, behind a bool on the ability's config SO. The Stoat's
  pattern (`StoatSlingConfigSO`):
  - `massUpgradeShieldsLaunchTrail` + `ShieldsLaunchTrail(status)` → Mass 5
  - `timeUpgradeChains` + `ChainsSwings(status)` → Time 5
  - Space 5 (Accretion) reads `IsUpgradeActive(Element.Space)` in `StoatSlingExecutor` (line ~280)
  - Charge 5 (Siphon) is `StoatRippleConfigSO.siphonOnChargeUpgrade`
- Because the bit is replicated and every peer runs the replicated swing release, every peer reaches the same verdict.

### 1.2 What Mass 5 is right now: Armoured Wake

`UpgradeLabel: Armoured Wake`: for `slingBoostSeconds` (1.5 s) after a swing the trail is laid SHIELDED
(`StoatSlingExecutor.Update` sets `VesselPrismController.ForceShielded`; `EndSwing` sets `_launchShieldUntil`). Yash
built it on 2026-11-02 (`4c070c9689`). **This spec replaces Armoured Wake.**

### 1.3 PR #2587: what it is, and the correction

The brief says #2587 "currently makes Mass 5 the Feeding Hole". The record says otherwise, so this plan works from the
record:

- **#2587 was MERGED on 2026-12-04** (`8c440f631e`, `0b7ee4ec3d`). It made base Mass **Heavy Hole** (`holePull`, the
  hole's pull on prisms ×1 → ×3) and **Time 5 Chain**. It did not touch Mass 5: the map still says Armoured Wake.
- The "hole feeds you" change (every 10 rival prisms the swing holes swallow = one whole Mass level, granted to the
  pilot through `ResourceSystem.GrantPetals`) is commit **`5294fdc832`**, pushed to `claude/stoat-mass-chain` **after**
  the merge. It is **not on bleeding-edge**; it is stranded on that branch. It is base-Mass petal income, not a level-5
  upgrade.
- No label "Feeding Hole" exists in any branch.

**What happens to #2587:** nothing is reverted. Heavy Hole (`holePull`) stays as base Mass; Chain stays as Time 5.
The stranded commit `5294fdc832` is step 1 of the base plan (#2645), which cherry-picks it onto a fresh branch.

### 1.4 Shielded vs super-shielded today

| | Shielded (`PrismKind.Shielded = 2`) | Super-shielded (`PrismKind.SuperShielded = 3`) |
|---|---|---|
| Look | octahedron shell (`PrismOctahedronShield`) | stellated octahedron (`PrismStellatedOctahedronShield`), opaque team material |
| A hit (`Prism.Damage`) | the shield pops (shed as explosion debris) and the prism survives as plain mass: **one hit** | `AbsorbSuperShieldHit` deflects with the wobble; **no state change**. Only a sanctioned break (Rhino sword, arena teardown: `DeactivateShields()` then `Damage(devastate)`) removes it |
| Creature bite (`GnawArmour`, only where `ArmourIsFood`) | cracks at 1 armour point | cracks at `SuperArmourPoints` = 2 |
| Black holes | admitted: pulled, captured, can be swallowed | **never admitted** (`BlackHoleGravityField.IsAdmissible` rejects it): no hole moves or eats it |
| Steal / hijack | can be taken | refused (`HijackOwnershipLedger`: a super-shielded prism cannot change hands) |
| Timed | can be temporary (`ActivateShield(duration)`) | permanent until broken |
| AI | ordinary target | skipped by the Orca, Swordfish, gate-race and Urchin target scans; the skim-race AI treats it as a 1.5× shell (`SkimRaceShell.SuperShieldHalfScale`) |
| Ecology | armoured mass: never food, leaves the fauna grids | the same |
| Colliders | the same `BoxCollider` as a plain prism: a kind costs no collider (`PrismKind.cs`) | the same |

**What it means for the stone.** A shielded stone is a one-hit wall that the NEXT hole (yours or a rival's) can
pull in and swallow. A super-shielded stone is a fixed anchor: nothing shoots it down, no hole moves it, no one steals
it. That is the whole of the upgrade's power, and the comparison artifact shows exactly this.

---

## 2. The design

1. **When, where, whose, how big:** all the base plan's. A swing hole that swallowed at least `stoneMinSwallowed`
   prisms leaves a stone where it was, in the Stoat's domain, when its 0.25 s fade ends; a vessel swap, despawn or
   reset (`DropHoles`) and a pair hole that is moved rather than collapsed leave none. Its scale follows the base
   formula from the Stoat's Mass petals.
2. **The tier:** `StoneShield(status)` returns `SuperShield` when `massUpgradeSuperStone` is on and
   `IsUpgradeActive(Element.Mass)` (the replicated bit) is true; otherwise `Shield`. `StoatStone.Lay` then calls
   `ActivateSuperShield()` instead of `ActivateShield()`. That is the whole upgrade in code.
3. **Armoured Wake goes:** the trail is no longer shielded after a swing at Mass 5. The Stoat stops writing
   `ForceShielded`.
4. **Nothing per game mode** (locked: a mode never changes the vessel).

### 2.1 Numbers (in `StoatSlingConfigSO`, never in code)

One new field under the base plan's Mass header:

| Field | Type | Proposed | Why |
|---|---|---|---|
| `massUpgradeSuperStone` | bool | `true` | the L5 gate read by `StoneShield`; replaces `massUpgradeShieldsLaunchTrail` |

The size numbers are the base plan's (`stoneScaleAtZero` 1.5, `stoneScalePerPetal` 0.305, `stoneScaleMin` / `Max` 1 /
5.6, `stoneMinSwallowed` 3). If Yash wants the super stone to grow on its own curve (§9 Q1), add
`superStoneScalePerPetal` beside them; the plan does not need it.

## 3. Code (when it is built, after the base plan)

| File | Change |
|---|---|
| `StoatSlingConfigSO.cs` | `massUpgradeSuperStone`; `StoneShield(status)` returns `SuperShield` behind it and `IsUpgradeActive(Mass)`; `massUpgradeShieldsLaunchTrail` and `ShieldsLaunchTrail` retired |
| `StoatSlingExecutor.cs` | the `ForceShielded` line in `Update`, `_launchShieldUntil`, and the reset at line ~790 go. The stone lay itself is the base plan's and does not change |
| `StoatSlingConfig.asset` | the one bool |
| `Stoat.asset` (ability map) | Mass `UpgradeLabel` + `UpgradeDescription` (§9 Q5 names it) |
| `StoatModeActionSO.cs`, `StoatModeExecutor.cs` | comments that still name Armoured Wake |
| `STOAT.md`, `STOAT_DIPOLE.md` (§1b "The end", the L5 line ~239) | the new L5 |
| `Docs/ElementalAbilitySystem/FLEET_MAPS.md`, `Docs/FleetCodex/abilities.json` | the new L5; refresh the Fleet Codex |
| `Tools/Build/author_stoat_assets.py` | its Mass 5 check and negative control |
| `Tools/Build/check_hangar_ability_kinds.py` spot entry | only if it names the Mass 5 label |

No new file.

### 3.1 Multiplayer

The base plan sizes the stone from the Stoat's Mass level, which is already replicated (`EvaluateReplicated`), and the
L5 bit is replicated too. So every peer lays the same tier at the same size from its own copy of the hole, and Mass 5
adds no network field. Two things to check in the build:
- **Whether the hole leaves a stone at all** (`stoneMinSwallowed`) is decided per peer from that peer's captures, and
  captures are simulated per peer. Near the threshold one peer can lay a stone another does not. A shielded stone can
  be shot away, but a super-shielded one is permanent, so at Mass 5 the gap never heals. The fix belongs to the base
  plan: carry the simulating machine's "leaves a stone" verdict with the replicated collapse. Flag it to the base
  build before Mass 5 ships.
- Read `claude/b59-stoat-rpc-d0b33c` (a Stoat RPC worktree) before adding anything to the swing's RPC.

## 4. Interactions to check

- **Your next hole cannot eat it.** `IsAdmissible` rejects super-shielded prisms, so a Mass 5 stone is never pulled into
  the next hole. At base Mass a shielded stone can be (§9 Q3).
- **The Charge ripple** thrown from the same point (`StoatRippleExecutor.Detonate`) is anti-vessel and anti-creature;
  `StoatRipple.cs` touches no prism, so the stone is untouched by its own ripple at either kind.
- **Arena balance.** Brood Rush is balanced on net control of space. A permanent, unstealable stone (1.2× to 1.8× a trail prism since 2026-12-12; 3× to 4.55× before it, 4× to 6.5× before 2026-12-10) per feeding swing
  in the owner's domain is a direct gain in held volume. Queue the change for Garrett (`approvals.py add --to Garrett`)
  with the arena note, as #2587 did.
- **AI.** Rival AIs skip super-shielded prisms as targets and treat them as obstacles; the Stoat's own autopilot swing
  should not be steered into its stones. Check `StoatPathfinderExecutor` and the AI swing in a play test, and add it
  to the AI plan step if it needs a change.
- **Performance never changes the design.** One prism per feeding hole, as at base Mass, and no new collider kind. If the
  count grows past what the frame can take in a long match, the fix is Yash's to choose (lifetime, cap): never a cap
  added on the quiet. Measure with the #2587 bench (Slingshot I4, three AI Stoats, `BlackHole.Tick` and CPU busy) plus
  the live stone count at 5 minutes.

## 5. Tests

- `StoatSlingTests`:
  - `StoneShield` returns `Shield` without the unlock bit, `Shield` with the bool off, and `SuperShield` with both (the
    `ChainsSwings` test pattern)
  - the Mass map entry's `UpgradeLabel` is the new name (replaces the Armoured Wake assertion at line ~188)
  - the base plan's `StoneScale` tests stand unchanged
- `author_stoat_assets.py --check` and `--self-test` (the negative control flips the new bool).
- The verify rule: `Tools/Build/unity_refcompile/run.sh` + `.claude/skills/ship/gates.sh`, a Unity compile, and
  `check_perf_design.py`, `colour_trace.py --check` (no new colour: the stellation uses the team material),
  `check_console_logging.py`, `check_agent_first.py`.
- Hand tests (to `Docs/UNITY_VERIFICATION_CHECKLIST.md`): at Mass 5 and at Mass 10, a hole that eats enough leaves a
  stellated stone of two sizes; shoot it (it wobbles, stays); lay a second hole beside it (it does not move); a rival
  Stoat's hole beside it (it does not move); two players see the same stone; Mass falls to 4 → the next stone is
  shielded again, and the super stones already laid stay super.

## 6. Order

1. Base Mass (`MASS_PLAN.md`, #2645) is confirmed and built: the feed, the stone, `StoneShield`, `StoatStone.Lay`.
2. Yash confirms the artifact and §9.
3. Mass 5 is built on its own branch as one small PR (one bool, `StoneShield`'s branch, Armoured Wake removed, the
   text), with the bench.

## 7. Who is affected

Every Stoat file here is Yash's (`who_works_where`, 30 days). Armoured Wake is Yash's own (2026-11-02), so retiring it
needs no approval entry. Garrett gets an entry for the arena effect (§4).

## 8. Loop and goals

The Stoat is parked behind the six-vessel focus (Squirrel, Sparrow, Dolphin, Swordfish, Thresher, Tiger Moth). This
serves the loop's step 1 (fun) for the Stoat's Mass element, not the Beta six.

## 9. Decisions, Yash 2026-12-10

1. **Same size curve** as the base stone: one formula, the upgrade is the tier. No `superStoneScalePerPetal`.
2. **Whose petals:** the Stoat's own Mass petals, as the base plan.
3. **Feeding loop:** accepted. At base Mass your next hole can swallow your own shielded stone (it feeds nothing);
   at Mass 5 no hole moves a stone.
4. **Lifetime:** the same as the base stone (lives as a trail prism does).
5. **Name:** Neutron Star.
6. **Stones already laid stay super** when Mass falls below 4: a prism's tier is set when it is laid.

## The super-shielded stone is 40% of the size it was (Yash, 2026-12-12)

"man those super shielded prisms are so big, they need to be reduced by 60%"

The shielded and the super-shielded stone share one size rule, so the super stone gets a number of its own:
`superStoneScale` 0.4 in `StoatSlingConfig.asset` (new; it multiplies the rule's size when the stone is laid
super-shielded). The plain shielded stone (Mass 0 to 4) is untouched.

| Stone, × a trail prism | Was | Now |
|---|---|---|
| Mass 4 (shielded, the largest) | 2.72 | 2.72 |
| Mass 5 (super-shielded, the smallest) | 3.03 | 1.21 |
| Mass 10 | 4.55 | 1.82 |
| the most (Mass 14 or more) | 5.6 | 2.24 |
| the omni crystal's super prism at Mass 0 | 1.5 | 0.6 |

- **The step down at Mass 5.** A Mass 5 stone (1.21) is now smaller than the Mass 4 shielded stone (2.72), and smaller
  than the Mass 0 one (1.5): reaching the level-5 upgrade makes the stone less than half the size it was a petal
  earlier. No super stone, at any Mass, is as large as a Mass 3 shielded one (2.42). Whether that reads as wrong is
  Yash's call after flying it; `superStoneScale` 0.9 is the least that keeps Mass 5 at or above Mass 4.
- **The omni crystal's super prism** is super-shielded at every Mass level, so it takes the same 0.4: under Mass 4 it is
  now SMALLER than a trail prism (0.6 at Mass 0, 0.97 at Mass 3). The multiplier is applied after the clamp, so
  `stoneScaleMin` (1) does not hold it up.
- The size is one transform scale on the prism, so the collider and the look shrink together. Not seen in the editor.
