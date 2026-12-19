# Stoat — the Swing (Space), the Warp (Time), the Heavy Hole (Mass) and the Ripple (Charge)

The Stoat's kit as it ships. The file keeps its old name (it began as the round-15 field dipole) so the links into it
hold; §1b is still the swing's section number.

> **2026-11-21 — ONE SLINGSHOT, EVERY PILOT (Yash: "make sure all AI uses our latest slingshot mechanics, and delete all
> other old pathfinding and other mechanics").** The SWING (§1b) is the Stoat's only slingshot, for a person and for every
> AI in every mode. Deleted from the code, the assets, the tests and the tools: the field dipole and its predicted path
> (Mass mode, removed from the kit 2026-11-02), Time 5's Foresight (the old path drawn in front of every rival: the "dotted
> line on the AI Stoats"), the catch orbit and its aimed exit, the skim sling, the trampoline and the crystal style. What
> each was, and every number it was tuned to, is in this file's history: `git show 4e5df7090a:<this path>` (§6 lists the
> files). **2026-11-22 (Yash: "I dont need to see the drawing line either"): nothing is drawn for any pilot** - the
> swing's reach ring, dotted exit line and fling ring are deleted with `StoatPathfinderWorldDots`.

**Quick read — the four abilities.**

| Element | Ability (map label) | Input | What the element scales | Level 5 |
|---|---|---|---|---|
| **Space** | The swing (Catch Orbit) | LT / RT | the swing's reach ×1 → ×1.4 (`orbitReach`) | **Accretion** — prisms the hole swallows are stolen; each adds 4% to its ripple, to +40% |
| **Time** | The warp (Timed Slingshot) | passive | the flight clock's warp boost ×2.5 → ×4.4 (×3.125 before 2026-12-10; `StoatDipoleConfig.boost`; a swing's warp is ×2.2 → ×3.7, before its 15%) | **Chain** — a swing that starts while the last throw is fading gets that speed back; never more than one swing gives |
| **Charge** | Ripple | passive, each time a swing hole collapses | the ripple's reach ×1 → ×2 | **Siphon** — stripped petals come to you |
| **Mass** | Heavy Hole | passive | the swing hole's pull on prisms ×1 → ×3 (`holePull` on `poleGM`; no vessel feels it); also the second push ×1 → ×2.5 (`launchPower`), **shipped off** (`swingKickShare` 0) | **Neutron Star** (2026-12-10, `Docs/Stoat/MASS_L5_PLAN.md`) — the stone a dead hole leaves is SUPER-shielded (`StoatSlingConfigSO.StoneShield`, `massUpgradeSuperStone`, `IsUpgradeActive(Mass)`); Armoured Wake is retired |

## 1b. The swing (Yash, 2026-11-11; one slingshot 2026-11-19; a hole per trigger and the pair 2026-12-03; swimming and the smooth feel 2026-12-04; the placed hole 2026-12-10)

**2026-12-10, the placed hole (`Docs/Stoat/CONTROLS_PLAN.md`):** the hole is laid at a reticle the right stick moves,
by RT alone; the left stick flies; LT is free. The full input table is in `STOAT.md` §1, "The placed hole"; the swing
described below is unchanged, only where its hole is laid and what lays it. `StoatSlingMath.AimTarget` / `AimEase` / `AimOffset` /
`AimWorld` / `AiAim` / `OppositeSides` / `HolePassed` are the new pure parts.

Yash, 2026-11-11: *"change it to a black hole only as before, then make the slingshot angle dynamic based on our
controller's axis like before... try a better approach this time... the black hole looks more better than the white
hole"*. One black hole, no white hole, no orbit, no shell. `StoatSlingExecutor`, `StoatSlingMath`, `StoatSlingConfigSO`
(`_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset`).

- **The press** lays a lone BLACK HOLE `loneAhead` 100 u ahead and `loneSide` 20 u (Yash, 2026-12-05: a turn hole, laid at once; `swingAhead` 120 u / `swingSide` 60 u before, 150 / 75 before that, side 35 u before 2026-12-04) to the pressed side (RT right, LT
  left; `StoatSlingMath.SwingHole`), its horizon `swingHorizon` 0.8 u, its pull `poleGM` 20 000. It is owned by the Stoat
  that laid it, so it pulls no vessel (`BlackHoleVesselPull`), and it steals prisms for Space 5 Accretion. One hole per
  TRIGGER (2026-12-03): LT's and RT's can be up together; a press over that side's live hole collapses it first.
- **A hole lives while its trigger is held** (Yash, 2026-12-03: "if we press LT, it spawns a black hole instantly. Then
  when we release it, it vanishes after a little cooldown"). Let go, it collapses `swingReleaseSeconds` 0.35 s later
  (`StoatSlingMath.HoleCollapses`); if it has started swinging you inside that time it stays until it lets you go. Held,
  it still collapses at `swingSeconds` 4 s (kept as the upper lifetime, so a held trigger cannot park a hole for good) or
  once passed.
- **The swing.** Pass within `swingReach` 100 u (55 u before 2026-12-04; × Space's reach) with the hole at least `swingCatchDegrees` 90° off your
  nose (level with you, beside it, not into it: `SwingStarts`) and it swings you toward itself: your heading turns about
  the axis fixed at that moment (`SwingAxis`) at your speed over your distance (ω = v / d), never faster than
  `swingDegreesPerSecond` 180°/s (360°/s on 2026-12-03; `SwingRate`). No radius is held and nothing pulls you: only the heading turns. Started
  level with the hole, ω = v / d is a circle round it at your closest distance: **the hole is the centre of the turn**
  (Yash, 2026-12-03: "the black hole need to be the epicenter of the elipse, so that it can rotate more sharply"; it was
  catch 40° and 150°/s, which started the turn early and swung a wide loop beside the hole). 360°/s holds the circle down
  to ~30 u at a swing's ~188 u/s. `StoatSlingTests.ShippedSwing_CirclesTheHole_AndAFullSqueezeTurnsYouRound`: 35 u off, the
  path stays 35 ± 1 u from the hole through the turn.
- **The trigger picks the angle, live** (Yash, 2026-12-03: *"let's make the left trigger amount decide the turn degree"*;
  `SwingTriggerDegrees`, read every frame): its squeeze maps `swingMinDegrees` 15° (a touch) .. 97.5° (half way) ..
  `swingMaxDegrees` 180° (all the way in: turned round). The moment you have turned that far you are let go on that
  heading. Letting go of the trigger while it swings you lets you go at once. A device with no analog trigger ramps the
  squeeze over `holdRampSeconds` 1 s of hold. The stick no longer picks the angle (it did, 2026-11-11 to 12-03: away 15°
  .. at rest 52.5° .. toward 90°); it only flies the hull. *"So default turn takes larger radius to turn, hence we take
  advantage of black holes to morph space-time for faster movement."*
- **The pair (Yash, 2026-12-03).** *"if we press both LT and RT, then spawn two black holes ... maneuver towards the
  middle of those two black holes, and that will pull us faster and then shoot us forward more faster ... if the vessel
  pass from little bit towards left side of the two black holes midpoint, then it will get turned leftwards, and if it
  passes towards right side, then rightwards."*
  - **The sum of two pulls.** Every hole you pass beside pulls the nose toward itself by its own share, ω = v / d about its
    own axis, and the hull turns by the sum (`StoatSlingMath.SwingStep`). On the line midway between two level holes the
    two are equal and opposite: no turn. Off it the nearer hole pulls harder (1 / d) and you turn its way, smoothly more
    the further off; there is no flat band round the middle and no jump across it. One hole pulling is exactly the single
    swing. The cap (`swingDegreesPerSecond`) is on the STRONGEST pull and the other shrinks with it (`PullScale`):
    capping each alone would make every fast pass between two near holes a dead straight line by accident; the straightening
    below does that on purpose, and only while two holes are near.
  - **The pass ends** when a hole has pulled its angle (`PassEnds`); every pulling hole lets go and collapses with it. A
    dampened hole (below) ends it only once it is the one hole still pulling. A hole that never pulled stays up on its own
    rules.
  - **The triggers lean the pair (Yash, 2026-12-03:** *"Pressing both trigger equally (assisted with larger margin of
    error so enhance precision targeting towards forward like now), but if one trigger is pressed more than other, then
    the space time bends in that direction, but also gets dampened by the other trigger's black hole"*). `PairLean` of the
    two squeezes: within `pairTriggerMargin` 0.2 of each other they count as even (lean 0), and the pass is the
    straightened pair below. Past it the lean grows to 1 at one trigger full and the other let go: the softer trigger's
    hole pulls × (1 − lean) (`SwingPull.Dampen`, `SwingTriggers`) and the straightening is taken off by as much, so the
    harder hole bends the pass its way and the softer one eases the bend. `StoatSlingTests` holds it: LT 1 / RT 0.4 bends
    left, less than LT alone; easing RT bends it further; mirrored.
  - **The forward push.** `PairCancel01` = 1 − the turn the hull made / the pull the holes spent: 0 for one hole, 1 through
    the exact middle. `PairClose01` = each hole's mean pull over the cap: 1 on a fast close pass, less on a slow or wide
    one. Their product, 0..1, is paid on the flight clock and nowhere else: `pairSpeedBonus` 25% × it on top of
    `orbitSpeedBonus` while the holes pull ("pull us faster"), and the momentum you leave with is the swing's clock ×
    (1 + `pairFlingShare` 0.3 × it), never past `speedCapShare` 1.6 × the clock ("shoot us forward more faster",
    `PairFlingClock`). No velocity is added.
  - **The pair flies straight (Yash, later on 2026-12-03:** *"the slingshot is actually making the vessel off target most
    of the time... passing through them from an approximate middle position should always slingshot straight rather than
    giving them too much of curves reorientation. Whereas using one black hole should give a more bending effect"*). Raw,
    the sum of two pulls swerved a lot: 11.5° at 5 u off the middle, and 40° when the second trigger came 0.13 s late (the
    holes 20 u apart along the path), because the first hole pulled alone before the second was in reach. Now, with both
    holes up and within `pairPresenceReach` 2 × their reach (pulling or not yet), the turn is cut by
    `PairStraighten` = `pairStraighten` 0.9 × smoothstep(balance / `pairFullBalance` 0.5), balance being how evenly the two
    would pull (`PresenceBalance01`, the weaker over the stronger). `stoat_orbit_sim.py --pair`, holes level: 0.9° at 5 u
    off, 2.3° at 12 u, 19° at 15 u from a hole (raw 52.5° there), and a lone hole 52.5° as before; laid 20 u apart, 2.6°
    instead of 40°. It is continuous and monotone across the middle.
  - **Skill is still paid.** Each hole is laid from where the hull is when ITS trigger is pressed; nothing snaps the second
    to the first. The forward push reads the RAW pulls (before straightening), so a clean line still earns the most:
    100% through the middle of level holes, 83% at 4 u off, 51% with the holes 20 u apart, 15% at 40 u.
  - **The stick in a pair** only flies the hull (that is how you aim for the middle). Each hole's angle goes from its
    trigger's (alone) to the middle of the range as the second hole's (dampened) pull comes to match it
    (`PairPullDegrees` by `PairBalance01`).
  - **Straightening replaced "no assist".** The first version shipped raw (Yash's "for now, let's try making it pure raw");
    play showed the pair swerving off target, so the assist he left room for is now the straightening above. 0 restores
    the raw sum.
- **Swimming strokes (Yash, 2026-12-04:** *"swim into the space time by spawning left right left right ... like
  swimming with both hands"*; the placement: *"mirrored from ... the plane of the up axis and the forward axis ... a little
  bit forward ... Equidistant"*). The other trigger pressed while a hole is up, has had you within its reach and is within
  2 × it (`Strokes`) lays the STROKE hole: that hole reflected across the hull's up-forward plane, leaned `swimLeanDegrees`
  20° toward the nose (never past it), at the same distance capped at `swimMirrorReachShare` 0.9 × reach (`StrokeHole`).
  `swimRule` picks what its catch does to the old hole (`StrokeCatch`): **Hand-over** (default) collapses it, no throw, and
  the swing goes on round the new one; **Both pull** keeps it pulling with its turn counted from the catch, so the pair
  rules decide (the harder trigger wins; even squeezes fly on between them, which is why fast strokes swim straighter),
  a released trigger collapses only its own hole, and a stroke's old hole 2 × reach behind collapses alone
  (`StrokeDropsFar`). Ordinary pairs laid ahead are untouched. The artifact
  (https://claude.ai/artifact/VZYFLzf9hhq4i29ybSAxGj) is the reference for both rules. `swimRule` ships Both pull since
  2026-12-05.
- **Lone turn, paired warp (Yash, 2026-12-05).** One trigger alone lays the close lone hole above and you come out
  turned. The other trigger inside `pairWindowSeconds` 0.1 s, the first still held (`PairPress`), MOVES that hole and lays
  both `swingAhead` 120 u ahead and `swingSide` 60 u aside: the straight warp of the pair. The spawn rate is Charge's
  (`swingLayCooldown` 0.3 s at rest, 0.1 s at 10; `LayReady`); the pair's second hole never waits. The reticle draws the
  pair as one lattice, eased in over `pairMergeSeconds` 0.4 s. STOAT.md §1 "Lone turn, paired warp".
- **Slower, and easier to aim (Yash, 2026-12-05).** Every speed is 20 % slower (`DefaultThrottleScaler` 48, was 60; the
  warp, the pair and the kicks are multiples of it and the swing turns at v / d). A fast thumb turns up to 2 × the stick's
  rate and a slow one the plain rate (`AimGain`, `flickTurnMax`), the sticks turn 2 × as fast while a hole swings you
  (`swingSteerGain`), and the reticle's path and exit arrow fly the sticks as held. A person's thumb only. STOAT.md §1
  "Slower, and easier to aim".
- **The smooth feel (Yash, 2026-12-04:** *"gradual slurping ... buttery"*). The hull's turn rate eases toward what the
  holes ask (`EaseTurn`, exponential, `swingEaseSeconds` 0.2 s, frame-rate independent) and eases out after the throw
  (`StepTurnTail`). `HoldCircle` (`swingHoldGain` 3) keeps the lagging hull on the circle, and the swing is wider and
  slower (75 u, reach 100 u, ≤ 180°/s) so there is room for that hold. The forecast flies the same eased loop and
  reports the SETTLED heading (`Settled`); the autopilot lets go early by the turn still to come (`EaseTail`). Measured in
  the artifact: peak jolt 711°/s² on one swing (37 608 before), 1 256°/s² swimming (47 520), peak rate ~155°/s.
- **The swing reticle (Yash, 2026-12-03:** *"show the player in the least minimal way possible the trajectory of his
  path ... a very faded wireframe space-time curvature reticle"*; *"this reticle will be visible only to the controlling
  player, not to others"*). Design E of https://claude.ai/artifact/RBRCSirr2rnhdoNHWTibLe: a faded lattice round each hole,
  the path the swing will fly with its exit ray and arrowhead, and a fan of the exits the trigger you are moving offers.
  The path is `StoatSlingMath.PredictSwing`: the executor's own frame (`SwingTriggers`, `SwingStarts`, `SwingWants`,
  `PassEnds`, `SwingStep`, the passed collapse) flown forward on copies of its two pulls, so it is the swing you will fly
  (`StoatSlingTests.TheForecast_FliesTheExecutorsOwnLoop` holds it to 0.5°); the stick's own steering on top is not in it.
  Built by `StoatSwingReticle` for the local human pilot only, drawn by `StoatSwingReticlePass` after the black-hole lens.
- **Steering at speed (Yash, 2026-12-03:** *"the faster the vessels move, the more controlled its orientation should be on
  the thumbsticks... so we can actually move faster while orienting ourselves to the right direction rather than
  overshooting it"*). The transformer turns the nose by stick × 48°/s × `FlightDeltaTime`, and that is on the warped clock,
  so at a ×2.6 throw the same thumb turned the nose 2.6× as fast. With the clock the pathfinder writes
  `ExternalTurnRateMultiplier` = clock^-`steerSteadiness` (`StoatSlingMath.SteerScale`, never under `steerFloor` 0.3): at
  1 the stick turns you as many degrees a second at any warp as at cruise, so the turning circle grows with the speed. It
  eases with the clock (no step), reaches pitch, yaw and roll and the AI's reachability test alike, and is handed back at 1
  with the clock. The swing's own turn (`ApplyRotation`) does not read it. 0 restores the old feel; above 1 is steadier.
  **A person's thumb only** (`IsInitializedAsAI` / `AutoPilotEnabled` keep 1), as the input strategy's "no nose lag" is:
  an AI's stick is exact, and its corners are flown on the warped turn. Steadied in the model, the trained Slingshot rows
  went 61.0 -> 140.7 s at I1 with 8 gate misses a race, and the hull rows mostly did not finish
  (`stoat_orbit_sim.py --swing`, the "steadied AI" rows).
- **Nothing is drawn (2026-11-22).** Until then the local pilot saw a faint ring at the reach, a dotted EXIT LINE along
  the heading the stick asked for, and a lime ring at each fling. All three are deleted, for every pilot, with the world
  dots that drew them. What shows a swing now: the black hole's own look, the HUD's Time card, and the Charge ripple.
- **The end.** Passed untouched (moving away beyond the reach), `swingReleaseSeconds` after its trigger is let go, or
  after `swingSeconds` 4 s, a hole collapses; flung, it collapses at once. Either way it throws ITS Charge ripple (§1c) at
  `rippleSeparation` 90 u, with its own Accretion: two holes, two ripples (a pair's are thrown together from either side
  of you; the HUD's ripple and Accretion gauges show the fuller hole). A hull that came within the
  reach lays its trail shielded for `slingBoostSeconds` 1.5 s (Mass 5).
- **The AI** (`StoatSlingExecutor.AutopilotSwing`, the only autopilot) presses toward a turn — its target at least
  `aiSlingMinTurnDegrees` off the nose and `aiSlingMinDistance` away, judged on the race line's bearing at the ring's range
  (`StoatDipoleMath.AutopilotGauge`), every `aiSlingIntervalSeconds` — or for the warp alone on a leg longer than
  `aiWarpMinDistance` (0 = never), and holds the trigger while its hole is up, letting go once it is gone (a tap would
  now collapse the hole in 0.35 s). With `aiWarpPressesPair` on, a press for the warp alone (no turn wanted) lays BOTH
  holes when two wormhole slots are free, and steering for its target it flies between them; it ships OFF because the
  Slingshot and Regatta copies were trained pressing one side (`stoat_orbit_sim.py --swing` prints both). Steering for its target it passes
  beside the hole and is swung; it is let go once it faces its target within `aiSwingFaceDegrees` 8° (after 15°), once its
  target is no longer on the swing's side (`OnSwingSide`: a press for the warp alone), or at 90°. Every edge goes through the
  REPLICATED press path, so every peer runs the swing a person's would. Its numbers come through `AIModeTuning`: the
  hull's own rows (`aiSlingMinTurnDegrees` 20) everywhere, except Slingshot, which flies Stoat run1's trained copy
  (`Resources/AIBoostPolicies/StoatSlingConfig_Slingshot.asset`: 154° / 11.5 u warp presses, `promote_trained_drives.py`).
  The Regatta and Warpline copies carry the same swing rows. Model: `Tools/Build/stoat_orbit_sim.py --swing`.

## 1c. The Ripple — Charge, passive

The design call: *"charge should always be focused on anti vessel/fauna gameplay ... it should look like a cool space time
ripple."* Every time this hull's swing hole collapses, it throws a ripple from where the hole was. Its front expands with an
ease-out over `expandSeconds` (0.9 s) to

```
radius = clamp(rippleSeparation (90) × 0.6, 30, 160) × Charge (×1 → ×2, at the REPLICATED level) × (1 + Accretion)
```

| reached by the front | what happens |
|---|---|
| a **rival vessel** | stripped of **one whole petal of every element** it holds (`ResourceSystem.AccrueElementalLoss`, classed `ElementalDebuffSources.Explosion`, so a ward against blasts stops it), shed as crystals around it — with **Charge 5 — Siphon** the petals go straight to the Stoat |
| a **creature** | killed (`Fauna.Predated`) on the fauna's simulating machine |
| a **prism**, the owner, a teammate | nothing |

**A strip is a scored hit** (2026-11-15, for Shockfront): admitted through `CombatHitDrain.TryAdmitPetals` (Debuff class, a
per-victim cooldown of `StoatRippleConfigSO.hitCooldownSeconds` 0.5 s), raising `Event_CombatHitStats`, so it scores and
silences its victim (`Docs/ElementalAbilitySystem/SILENCE.md`). Every peer runs it from its own copy of the hole, with
Charge and Siphon read off replicated state.

**The drawn wave — a space-time ripple with no colour (2026-11-21).** Yash: *"I want a near-realistic space-time ripple
wave, no domain color, just a wave of disturbance created from the point of annihilation of the black hole diminishing to
distance."* `StoatRipplePass` copies the camera colour after the transparents and redraws every pixel a wave crosses,
**bent** along the wave's radius, the scene's own light raised on a crest and lowered in a trough by `shimmer` (0.05);
nothing is added, so bloom has nothing to blow up. The front is `StoatRippleMath.Profile` (a sharp leading edge, about
three crests `wavelength` 9 u apart); the bend (`bend` 0.012 rad) holds inside `nearRadius` 22 u and then falls as 1/r;
when the front runs through the camera the view swells by `passShare` 0.35. The pass is enqueued only while a ripple
lives. Stated limit: no depth texture, so an opaque in front of the band is bent with what is behind it (D7). Held by
`StoatRippleTests` and `Tools/Shaders/verify_stoat_ripple.py`.

## 1d. The HUD — four cards, four gauges

`StoatHUDVariant.prefab`, `StoatHUDView`, `StoatHUDController` (every signal polled from the Stoat's OWN executors; the
local human pilot's HUD only):

| Card | Gauge |
|---|---|
| Charge | the ripple the open hole would throw now, as a share of the largest (Accretion full) |
| Mass | rests (Heavy Launch keeps its authored icon) |
| Space | Space-5 Accretion: how much of the ripple bonus the open hole has earned |
| Time | how far through the turn the stick asks for the swing is, in the pilot's domain colour while it swings you |

The card parts are drawn for the kit by the icon kit (`Tools/Build/icon_kit/specs/stoat.py`); the Time card's Foresight
part stays hidden since Foresight was deleted.

## 1e. The upgrades and the omni crystal

- **Space 5 — Accretion on the swing.** While the swing's hole is up its `PrismCapture` is `Steal` in the owner's domain
  (every peer), so a rival prism that falls in comes out yours; every capture since the hole was laid adds
  `accretionPerPrism` (4%) to its ripple's reach, to `accretionMax` (+40%).
- **Time 5 — Chain** (Yash, 2026-12-04; the audit's proposal, previewed at
  https://claude.ai/artifact/6mLfE6CxHLtUFyVuc7r2AD). When a hole catches the hull (the swing STARTS) while the last
  throw's momentum is still fading (`momentumSeconds`, 6 s), the momentum is restored to that throw and held through the
  swing; the throw is then the larger of its own and the kept one (`StoatSlingMath.ChainFlingClock`). Its own throw is read
  from the pathfinder's `SwingClock`, the swing's target without the kept speed (`ChainOwnClock`), so a pair after a pair
  does not multiply the kept speed again. What it changes: after a pair pass (≈290 u/s at Time 5) the linked single swings
  keep ≈290 instead of falling back to ≈213; a run of single swings is unchanged, as each already gives the full speed.
  Gated on `IsUpgradeActive(Time)` (`StoatSlingConfigSO.ChainsSwings`, `timeUpgradeChains`), on the simulating machine.
  Foresight, the earlier Time 5, was deleted on 2026-11-21.
- **Mass — the heavier hole** (Yash, 2026-12-04). The swing hole's strength is `poleGM × holePull / gmPerStrength`
  (`StoatSlingMath.HoleStrength`): ×1 at rest (GM 20 000, its pull reaching 184 u) → ×3 at level 10 (60 000, 317 u),
  floored at ×0.5, read at the press from the replicated level so every peer lays the same hole. It pulls more prisms from
  further out and swallows more, which Accretion counts. No vessel feels it: an owned non-smooth hole is skipped by
  `BlackHoleVesselPull`, and the swing's turn (ω = v / d) has no GM in it. The preview measured, on sample fields, about
  2.8× the prisms pulled and 2× the prisms swallowed at ×3; frame time in Slingshot I4 is in §8 D23.
- **The stone** (Yash, 2026-12-10, `Docs/Stoat/MASS_PLAN.md`; preview https://claude.ai/artifact/8Ay8on3vMhRHXQn7EzSUMD).
  When a hole's 0.25 s fade ends, if it fed on `stoneMinSwallowed` 3 prisms or more it leaves ONE prism of the Stoat's
  domain where it was (`StoatStone.Lay`: the hull's prism spawn channel, `AdmitTargetScale`), shielded, its size
  `stoneBaseScale × clamp(stoneScaleAtZero 0.6 + stoneScalePerPetal 0.04 × Mass petals, 0.5, 1.2)`
  (`StoatSlingMath.StoneScale`; the Stoat's own REPLICATED Mass petals at that moment, so every peer lays the same
  size): ×0.6 at Mass 0, ×1 at Mass 10, ×1.2 at the most (2026-12-19, about 1/100 of the volume before: ×1.5, ×4.55 and ×5.6; a super-shielded one is ×0.45 of that, `superStoneScale`). A hole that fed on fewer leaves nothing; a vessel swap or a reset
  (`DropHoles`) leaves nothing. Every peer lays its own copy from its own copy of the hole; the count gate is each
  peer's own, so near the threshold two peers can disagree by a stone (open, see `MASS_L5_PLAN.md` §3.1). At base Mass
  your next hole can swallow your own shielded stone (it feeds nothing). **Mass 5, Neutron Star:** the stone is
  super-shielded (`StoneShield`): no shot, no hole and no thief moves it, and a stone keeps the tier it was laid
  with. `stoneLifetime` 0 = it lives as a trail prism does. The Mass card's gauge shows the feed toward the next petal
  (`StoatSlingExecutor.FeedProgress01`), which is empty while the feed ships off.
- **The feed, SHIPPED OFF since 2026-12-19** (`prismsPerFeedLevel` 0; Yash and Caleb's Brood Rush playtests: a hole
  dropped in a dense patch levelled Mass up for free, so the Stoat's Mass now comes from Mass crystals as on every other
  hull; `Docs/Stoat/MASS_PLAN.md`, last section). The rule is kept behind that number and reads as follows when it is on
  (Yash, 2026-12-04, preview https://claude.ai/artifact/Jss4zvwtZzBPqgANqS8Eot). Every 10 RIVAL prisms the
  swing holes swallow is one whole Mass level, straight into the flower (`prismsPerFeedLevel` 10, `feedElement` Mass,
  `StoatSlingMath.FeedLevels`; the count carries from hole to hole and through a hole's 0.25 s fade). A hole counts only
  prisms not of its `OwnerDomain` as they fall in (`BlackHole.RivalCapturedCount`, read before a steal recolours them),
  so laying holes in your own trail farms nothing. Every peer counts its own copy; only the machine that simulates the
  hull grants (`GrantPetals`; its levels travel from there), and a silenced Stoat takes nothing. With Mass it is a loop:
  a fed hole makes the next one heavier. On the preview's fields a hole in a crowd swallowed about 34 rival prisms at
  Mass 0 (69 at Mass 10), a hole at a random spot about 7 (15). It is a new way into the element economy
  (`Docs/ELEMENTAL_ECONOMY.md` §2.1).
- **Charge 5 — Siphon**, §1c. **Mass 5 — Neutron Star** (2026-12-10): the stone is super-shielded, §1b "The stone". Armoured Wake (the trail shielded after a swing, 2026-11-02) is retired.
- **The omni crystal is FULMEN** (Yash, 2026-10-29; kept 2026-11-20): one bolt from the cell's centre burns every prism on
  its path (`Controller/Environment/Fulmen/README.md`). Overclock (`StoatOverclockByCrystalEffectSO`) is parked: in no
  container, its script and asset kept for the generators' guid.

## 3. Network

The press and release replicate (`R_VesselActionHandler`'s replicated press path), so every peer lays its own copy of
each hole from the replicated press and lets it collapse on the same rules. Since 2026-12-10 the owner also publishes
the AIM: `NetStoatDipoleSink` carries the reticle's offset in the hull's frame (xyz) and the touch place-on-lift flag
(w), written by the owner only when it moves more than 0.25 u, so each peer lays the hole at the same place; the wire
layout and the protocol version are unchanged (the variable was already there, unused). The swing itself (the turn, the fling, the warp) is
flown on the simulating machine only (`MantaStingActionExecutor.IsSimAuthority`: the owner, the host for an AI); the
squeeze and the stick are not replicated. `R_VesselActionHandler.NetStoatDipoleSource` is unused since the dipole was
deleted; it stays so the wire layout (and the protocol version) does not change — remove it with the next protocol bump
(`NetStoatDipoleSink` is the aim's carrier now; rename it then). The hole budget is `BlackHoleConfig.maxBlackHoles` 16: each press needs one free slot (a pair two); a press refused for room lays nothing and the other side's hole is untouched.

## 4. Files

| | |
|---|---|
| The swing: press, turn, fling, collapse, AI | `Executors/StoatSlingExecutor.cs`, `StoatSlingMath.cs`, `Data Containers/StoatSlingConfigSO.cs` → `StoatSlingConfig.asset` (+ the AI copies `Resources/AIBoostPolicies/StoatSlingConfig_{Slingshot,Regatta,Warpline}.asset`), `Data Containers/StoatSlingActionSO.cs` → `StoatSlingLeft/RightAction.asset` |
| The warp | `Executors/StoatPathfinderExecutor.cs` (draws nothing), `Data Containers/StoatDipoleConfigSO.cs` → `StoatDipoleConfig.asset` (`boost`, `boostRise`, `boostFadeSeconds`, `warpEvent`), `StoatDipoleMath.cs` (`AutopilotGauge`, `StepBoost`) |
| The ripple | `Executors/StoatRippleExecutor.cs`, `StoatRipple.cs`, `StoatRipplePass.cs`, `StoatRippleMath.cs`, `Data Containers/StoatRippleConfigSO.cs` → `StoatRippleConfig.asset`, `_Graphics/Materials/Graphs/StoatRipple.shader` |
| The mode | `Executors/StoatModeExecutor.cs`, `Data Containers/StoatModeActionSO.cs` → `StoatModeAction.asset` (Time only; bound to no input) |
| Triggers | `StoatSlingLeft/RightAction` on LT / RT; `StoatHoldAction` on X |
| HUD | `UI/Controller/StoatHUDController.cs`, `UI/View/StoatHUDView.cs`, `_Prefabs/UI Elements/VesselHUD/StoatHUDVariant.prefab` |
| Tests | `StoatSlingTests` (the swing, the registration set, and that no AI flies anything else or draws anything), `StoatRippleTests`, `StoatHullTests` |
| Prefab + assets | `Tools/Build/author_stoat_assets.py` (`--check`, `--self-test`) |
| Studio map | `Tools/Build/studio_to_unity/stoat.json` (25 rows: the warp, the swing's warp share, the black-hole look) |

Audio slots: `holdStartEvent`, `swingStartEvent`, `swingFlingEvent` (sling config), `warpEvent` (dipole config),
`rippleEvent`, `stripEvent` (ripple config), each a listed placeholder in `Docs/AudioSystem/sound_placeholders.json`.

## 5. Element map

`Assets/Resources/ElementalAbilityMaps/Stoat.asset` (labels: Catch Orbit, Timed Slingshot, Ripple, Heavy Hole (Heavy Launch until 2026-12-04); the
descriptions say the swing):

| Element | Input | Scales | L5 upgrade (gate) |
|---|---|---|---|
| **Space** | LT / RT | the swing's reach ×1 → ×1.4 (`StoatSlingConfigSO.orbitReach`) | **Accretion** — `StoatSlingExecutor.StepAccretion`, `IsUpgradeActive(Space)` |
| **Time** | passive | the warp boost ×2.5 → ×4.4 (×3.125 before 2026-12-10; `StoatDipoleConfigSO.boost`); a swing's warp ×2.7 → ×3.4 | **Chain** — `StoatSlingExecutor.StepSwing` / `Fling`, `StoatSlingConfigSO.ChainsSwings`, `IsUpgradeActive(Time)` |
| **Charge** | passive | the ripple's reach ×1 → ×2 | **Siphon** — `StoatRippleConfigSO.Siphons`, `IsUpgradeActive(Charge)` |
| **Mass** | passive | the swing hole's pull on prisms ×1 → ×3 (`StoatSlingConfigSO.holePull`); the second push ×1 → ×2.5 (`launchPower`), shipped off | **Neutron Star** (2026-12-10, `Docs/Stoat/MASS_L5_PLAN.md`) — the stone a dead hole leaves is SUPER-shielded (`StoatSlingConfigSO.StoneShield`, `massUpgradeSuperStone`, `IsUpgradeActive(Mass)`); Armoured Wake is retired |

## 6. What was deleted on 2026-11-21, and where its record is

Every file below is in git at `4e5df7090a` (`git show 4e5df7090a:<path>`); this file's own history there tells each
mechanic's design and play tests.

| Deleted | What it was |
|---|---|
| `Executors/StoatDipoleExecutor.cs`, `Data Containers/StoatDipoleActionSO.cs`, `StoatDipoleLeft/RightAction.asset`, `Resources/AIBoostPolicies/StoatDipoleConfig_{Slingshot,Warpline}.asset`, `Tests/Editor/StoatDipoleTests.cs` | the round-15 FIELD DIPOLE (Mass mode, out of the kit since 2026-11-02): its placement, field flight, path-watching AI and the prefab component (5137264980012345603) |
| `StoatPathfinderDots.cs`; in `StoatPathfinderExecutor`: Foresight, the trampoline's, skim's and catch's rings; in `StoatDipoleMath`: the field, `PredictPath`, the dots; in `StoatDipoleConfigSO`: 61 rows (the dipole, the path, the dots, Foresight, the dipole AI, `openEvent`, `annihilateEvent`) | the PATHFINDER's predicted path and Time 5's Foresight |
| `Data Containers/StoatSkimConfigSO.cs`, `StoatSkimMath.cs`, `StoatSkimConfig.asset`, `Tests/Editor/StoatSkimTests.cs` | the SKIM SLING (2026-10-29) |
| in `StoatSlingExecutor` / `StoatSlingMath` / `StoatSlingConfigSO` (56 rows) | the CATCH ORBIT (2026-10-14) and its inner orbit, flick launch, sweet-spot window and AI hold; the AIMED EXIT (2026-11-03); the TRAMPOLINE (2026-11-04) and its borrowed AI steering; the CRYSTAL style; the `swing` switch (the swing is always on) |
| in `StoatHUDView` | the Skim Sling's SKIP ×N counter |
| **2026-11-22:** `StoatPathfinderWorldDots.cs`; in `StoatPathfinderExecutor`: `DrawRings`, `AddSwingRings`, the camera lookup; in `StoatSlingExecutor`: the exit heading, the fling ring's state, the hole / reach getters; in `StoatSlingMath`: `Ring`, `RingNormal`, `SwingExit`; `StoatSlingConfigSO` `ringDotSpacing`, `ringDotSize`, `detectionRingAlpha`, `orbitRingAlpha`; `StoatDipoleConfigSO` `worldDotMinPixels`, `openColor`, `warpedColor` | everything the Stoat DREW: the swing's reach ring, dotted exit line and fling ring. Kept: `StoatPathDots.shader` / `Resources/StoatPathDots.mat`, because the Angler's marks (`AnglerWorldMarks`) draw with them |
| `Docs/AudioSystem/sound_placeholders.json` | 13 Stoat sounds whose slots went with them (skip, graze, plunk, capture, launch, chain break, both sweet spots, sling, trampoline touch / bounce, dipole open / annihilate) |

Tools that modelled the old kit keep running on its last shipped numbers: `Tools/Build/slingshot_stoat_sim.py` and
`Tools/Compute/evaluators/slingshot_fit.py` (the trampoline), `Tools/Build/stoat_orbit_sim.py` (every kit; `--swing` is the
shipped one). `Docs/Studios/StoatFlightStudio.html`'s `GAME_NAMES` marks the 34 deleted studio keys `lab`.

## 7. Status

2026-12-03 (later still): the pair straightens the pass. Both assemblies compile (0 errors); `stoat_orbit_sim.py
--self-test` holds the straightened numbers `StoatSlingTests` asserts. Not run in Unity.

2026-12-03 (later): steering at speed. Both assemblies compile (0 errors); `stoat_orbit_sim.py --self-test` holds
`steer_scale`. Not run in Unity: the checklist's "Stoat: a hole per trigger, and the pair" lists its hand test.

2026-12-03: a hole per trigger, the release delay and the pair; the hole on the nose line (#2533) reverted. Both
assemblies compile with Unity's Roslyn (0 errors); `stoat_orbit_sim.py --self-test` holds the pair's numbers, the same
ones `StoatSlingTests` asserts. Not run in Unity: checklist entry "Stoat: a hole per trigger, and the pair".

2026-11-22: the drawing removed; both assemblies compile with Unity's Roslyn (0 errors); checklist entry "The Stoat draws
nothing".

2026-11-21: compiled with Unity's Roslyn against the open editor's references (Assembly-CSharp and Assembly-CSharp-Editor,
0 errors). The EditMode run and the hand test are recorded in `Docs/UNITY_VERIFICATION_CHECKLIST.md` ("Every Stoat AI flies
the swing; no AI Stoat draws a line").

## 8. Debt and follow-ups

| # | Kind | Row |
|---|---|---|
| D7 | report | **The ripple bends what is in front of it** (no depth texture). |
| D10 | debt | **The Stoat's sim-authority test lives on the Manta's executor** (`MantaStingActionExecutor.IsSimAuthority`). Move it to a vessel-level home. |
| D13 | report | **`BlackHoleWaves` has no caller now**: its only producer was the deleted dipole. Keep it as an opt-in look or retire the pipeline with its studio rows (Garrett's black-hole system). |
| D14 | walked past | `Tools/Shaders/verify_stoat_ripple.py` fails under glslang 15.1 (its URP mock). |
| D17 | closed 2026-12-04 | ~~Mass scales nothing on the swing, and Time 5 is open.~~ Yash chose the audit's proposals: Mass is the heavier hole, Time 5 is Chain (§1b). |
| D22 | decision | **`aiWarpPressesPair` is off.** The AI can lay the pair for a warp press, but the Slingshot and Regatta copies were trained pressing one side. Turn it on per copy once it is measured in the game (AI plan step permitting). |
| D23 | report | **Mass 10's frame cost, Slingshot I4** (2026-12-04; batchmode editor, Debug code, Burst on, 75 fps cap, three AI Stoats, the HUD's `capture` 15 s after load, two runs each). `BlackHole.Tick` avg / p95: shipped hole (x1) 0.79 / 1.31 and 0.90 / 1.60 ms; Mass 10 (x3) 1.24 / 2.24 and 1.28 / 2.45 ms, so about +0.4 ms avg and +0.9 ms p95, most of it in `BlackHole.Field` and `GravityField.Prune`. CPU busy 8.69 / 8.56 ms against 8.71 / 8.90 ms (+0.2 ms, near the run-to-run noise). No cap and no thinning were added (performance never changes the design). Still to measure: a Release build on a phone. |
| D18 | report | `SlingshotOrrery.PressSide` (45 u, the old catch pair's side) still places Slingshot's moons; the swing lays its hole 35 u aside. |
| D19 | report | `R_VesselActionHandler.NetStoatDipoleSink` / `NetStoatDipoleSource` are unused; remove them with the next protocol bump. |
| D20 | report | **The four ability cards still picture the orbit** (attractor, repulsor, orbit ring, 90-degree window) and carry a hidden Foresight part. They are the icon kit's (`Tools/Build/icon_kit/specs/stoat.py`): redraw them for the swing with `/ability-icon`. |
| D21 | report | `StoatPathDots.shader` / `.mat` keep the Stoat's name but only the Angler uses them. |
