# Stoat Mass level 5: the super-shielded remnant (PLAN, not built)

Written 2026-12-09. Plan only: no game code, asset or prefab is changed by this doc. Nothing here is built until Yash
confirms the comparison artifact (https://claude.ai/artifact/6j1NH2CF5nKJwcdRLeCEFh: shielded vs super-shielded under a
shot, a black hole, a thief and a bite, plus the petal-size slider) and the open questions in §9.

**Yash's spec.** When a black hole dies, it leaves a **SUPER-shielded** prism (instead of a shielded one), whose size
is proportional to the hole's mass petal count.

**The base it upgrades** (planned in `Docs/Stoat/MASS_PLAN.md` by the sibling session stoat-mass-plan, not yet on
bleeding-edge when this was written): black holes suck in prisms and gain mass petals; when a hole dies it leaves a
**shielded** prism. Mass 5 changes only the kind (shielded → super-shielded) and the size (a fixed size → one that
grows with the hole's petals). Everything else (when a hole dies, where the remnant lands, whose domain it is, how the
petal count is kept and replicated) is the base plan's, and this plan reuses it.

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
The stranded commit `5294fdc832` is left unmerged: whether a hole's petals go to the HOLE (sizing its remnant, this
spec) or to the PILOT (that commit) is the base plan's call (§9 Q1). If the base plan wants its capture tally,
`BlackHole.OwnerDomain` / `RivalCapturedCount` and the three capture-path counters in `BlackHoleGravityField` from that
commit are the code to cherry-pick, not to rewrite.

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

**What it means for the remnant.** A shielded remnant is a one-hit wall that the NEXT hole (yours or a rival's) can
pull in and swallow. A super-shielded remnant is a fixed anchor: nothing shoots it down, no hole moves it, no one steals
it. That is the whole of the upgrade's power, and the comparison artifact shows exactly this.

---

## 2. The design

1. **When:** a swing hole COLLAPSES (`StoatSlingExecutor.EndSwing`: flung, passed close, or passed untouched). The
   cases that leave no remnant are the base plan's; the expected answer is `DropHoles` (vessel swap, despawn, reset)
   and a pair hole that is MOVED rather than collapsed (`ResolveSiblings`), which leave none.
2. **Kind:** with Mass 5 active (`IsUpgradeActive(Element.Mass)`, the replicated bit) the remnant is laid
   `PrismKind.SuperShielded`; without it, `PrismKind.Shielded` (the base). One branch, one line of difference.
3. **Size:** the remnant's edge grows LINEARLY with the hole's mass petal count `n`:

   `edge = clamp(remnantEdgePerPetal × n, remnantEdgeMin, remnantEdgeMax)`, laid as a uniform scale.

   "Size proportional" is read as the edge length (what a pilot sees as size). The alternative, volume ∝ n
   (edge ∝ ∛n), grows much slower at the top; see §9 Q3.
4. **Where, whose:** at the hole's centre, in the owner's domain; the base plan's choice (it lays the shielded one).
5. **Armoured Wake goes:** the trail is no longer shielded after a swing at Mass 5. `ForceShielded` is not written by
   the Stoat at all once the upgrade moves.
6. **Nothing per game mode** (locked: a mode never changes the vessel).

### 2.1 Numbers (in `StoatSlingConfigSO`, never in code)

Under a new `[Header("Mass 5 - the super-shielded remnant (Yash, 2026-12-09)")]`:

| Field | Type | Proposed | Why |
|---|---|---|---|
| `massUpgradeSuperRemnant` | bool | `true` | the gate; replaces `massUpgradeShieldsLaunchTrail` |
| `remnantEdgePerPetal` | float, Range(0.05, 2) | `0.5` | 2 petals = a trail-prism-sized remnant |
| `remnantEdgeMin` | float, Range(0.1, 5) | `1` | the Stoat's own `minBlockScale` (Stoat.prefab) |
| `remnantEdgeMax` | float, Range(1, 20) | `8` | above the trail's `maxBlockScale` 5, so a fat hole reads as a landmark; under the prism's default `maxScale` 10 |

If the base plan already authors `remnantEdge` for the shielded remnant, the base remnant keeps its own size and only
the Mass 5 branch reads these three numbers; that is Yash's choice in §9 Q2. The scale is laid through
`PrismTrailBuilder.LayOne(..., admitAuthoredScale: true, watchForReveal: false)`, so the prism's own clamp admits the
stated size and a continuous source never holds the arena-ready veil.

---

## 3. Code (when it is built)

| File | Change |
|---|---|
| `StoatSlingConfigSO.cs` | the Mass 5 header and three floats above; `SuperRemnant(IVesselStatus)` like `ChainsSwings`; `massUpgradeShieldsLaunchTrail` and `ShieldsLaunchTrail` retired (field kept with `[FormerlySerializedAs]` only if the asset needs it) |
| `StoatSlingMath.cs` | `RemnantEdge(int petals, float perPetal, float min, float max)`: pure, testable |
| `StoatSlingExecutor.cs` | `EndSwing`: the base plan's remnant lay picks `PrismKind.SuperShielded` and `RemnantEdge(...)` when `config.SuperRemnant(_status)`; the `ForceShielded` line in `Update` and `_launchShieldUntil` go (and the reset at line ~790) |
| `StoatSlingConfig.asset` | the three numbers |
| `Stoat.asset` (ability map) | Mass `UpgradeLabel` + `UpgradeDescription` (§9 Q5 names it) |
| `StoatModeActionSO.cs`, `StoatModeExecutor.cs` | comments that still name Armoured Wake |
| `STOAT.md`, `STOAT_DIPOLE.md` (§1b "The end", the L5 line ~239) | the new L5 |
| `Docs/ElementalAbilitySystem/FLEET_MAPS.md`, `Docs/FleetCodex/abilities.json` | the new L5; refresh the Fleet Codex |
| `Tools/Build/author_stoat_assets.py` | its Mass 5 check and negative control |
| `Tools/Build/check_hangar_ability_kinds.py` spot entry | only if it names the Mass 5 label |

No new file is needed if the base plan's remnant lay lives in `StoatSlingExecutor` (799 lines). If the base plan puts
it in a helper (`StoatHoleRemnant`), the branch goes there instead.

### 3.1 Multiplayer (the part that must be right)

Holes collapse on **every peer** (each runs its own copy from the replicated release), but captures are simulated per
peer, so peers can disagree on a hole's petal count by a prism or two. A super-shielded remnant is permanent and cannot
be broken by play, so a size mismatch would never heal. The count that sizes it must therefore be the **simulating
machine's**, carried with the replicated collapse (the release that is already sent per side), and every peer lays from
that number. The base plan has the same need for its shielded remnant; Mass 5 reuses whatever it sends. If the base
plan does not replicate the count, this plan must add it before Mass 5 ships. (A Stoat RPC worktree,
`claude/b59-stoat-rpc-d0b33c`, exists; read it before adding a field to the swing's RPC.)

---

## 4. Interactions to check

- **Your next hole cannot eat it.** `IsAdmissible` rejects super-shielded prisms, so a Mass 5 remnant is never fed back
  into the next hole. At base Mass a shielded remnant can be (that may be the base plan's intended loop: §9 Q4).
- **The Charge ripple** thrown from the same point (`StoatRippleExecutor.Detonate`) is anti-vessel and anti-creature;
  `StoatRipple.cs` touches no prism, so the remnant is untouched by its own ripple at either kind.
- **Arena balance.** Brood Rush is balanced on net control of space. A permanent, unstealable wall up to 8 u per swing
  in the owner's domain is a direct gain in held volume. Queue the change for Garrett (`approvals.py add --to Garrett`)
  with the arena note, as #2587 did.
- **AI.** Rival AIs skip super-shielded prisms as targets and treat them as obstacles; the Stoat's own autopilot swing
  should not be steered into its remnants. Check `StoatPathfinderExecutor` and the AI swing in a play test, and add it
  to the AI plan step if it needs a change.
- **Performance never changes the design.** One prism per collapse at up to edge 8, and no new collider kind. If the
  count grows past what the frame can take in a long match, the fix is Yash's to choose (lifetime, cap): never a cap
  added on the quiet. Measure with the #2587 bench (Slingshot I4, three AI Stoats, `BlackHole.Tick` and CPU busy) plus
  the live remnant count at 5 minutes.

## 5. Tests

- `StoatSlingTests`:
  - `RemnantEdge` is linear in petals, clamped at both ends, `0` petals → `remnantEdgeMin`
  - the Mass map entry's `UpgradeLabel` is the new name (replaces the Armoured Wake assertion at line ~188)
  - `SuperRemnant` is false without the unlock bit and false with the bool off (the `ChainsSwings` test pattern)
- `author_stoat_assets.py --check` and `--self-test` (the negative control flips the new bool).
- The verify rule: `Tools/Build/unity_refcompile/run.sh` + `.claude/skills/ship/gates.sh`, a Unity compile, and
  `check_perf_design.py`, `colour_trace.py --check` (no new colour: the stellation uses the team material),
  `check_console_logging.py`, `check_agent_first.py`.
- Hand tests (to `Docs/UNITY_VERIFICATION_CHECKLIST.md`): at Mass 5, swallow 0 / 4 / 20 prisms and see three remnant
  sizes; shoot a remnant (it wobbles, stays); lay a second hole beside it (it does not move); a rival Stoat's hole beside
  it (it does not move); two players see the same size; Mass falls to 4 → the next remnant is shielded again.

## 6. Order

1. Base Mass (`MASS_PLAN.md`) is confirmed and built: the remnant lay, the per-hole petal count, its replication.
2. Yash confirms the artifact and §9.
3. Mass 5 is built on its own branch as one small PR (config + one branch in `EndSwing` + text), with the bench.

## 7. Who is affected

Every Stoat file here is Yash's (`who_works_where`, 30 days). Armoured Wake is Yash's own (2026-11-02), so retiring it
needs no approval entry. Garrett gets an entry for the arena effect (§4).

## 8. Loop and goals

The Stoat is parked behind the six-vessel focus (Squirrel, Sparrow, Dolphin, Swordfish, Thresher, Tiger Moth). This
serves the loop's step 1 (fun) for the Stoat's Mass element, not the Beta six.

## 9. Open questions for Yash

1. **Whose petals?** Does the hole keep its petals (they size the remnant), or do they also go to the pilot
   (`5294fdc832`, stranded)? Both can be true; the base plan decides.
2. **Base size.** Does the base shielded remnant also grow with petals, or is growth what Mass 5 adds? (Recommended:
   only Mass 5 grows, so the upgrade is visibly two things: harder and bigger.)
3. **Proportional how?** Edge ∝ petals (recommended: what a pilot sees) or volume ∝ petals (edge ∝ ∛petals, gentler).
4. **Feeding loop.** At base Mass your next hole can swallow your own shielded remnant; at Mass 5 it cannot. Is that
   wanted? (Recommended: yes, the super remnant is meant to stay.)
5. **Name.** Recommended **Neutron Star** (what a dead star leaves). Alternatives: Diamond Core, Heavy Remnant.
6. **Lifetime.** Permanent like every super-shielded prism, or fade after N seconds? This is a design choice, not a
   performance one; if Yash says permanent, the bench in §4 decides whether we need to come back and ask.
7. **Zero petals.** A hole that swallowed nothing: a minimum-size remnant, or none?
