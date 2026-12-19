# The Stoat's omni crystal: the Lookout hunt (PLAN, 2026-12-10)

**Status: CONFIRMED by Yash on 2026-12-10 and BUILT** (section 14 holds his decision; the as-built record is
`Assets/_Scripts/Controller/Vessel/R_VesselActions/STOAT_OMNI_HUNT.md`). The artifact he confirmed:
https://claude.ai/artifact/29RSoZQKmHCBf9mJ6Q3AWU (fly into the crystal, move the reticle, press LT). Where the text
below says "assumption, question N", read it as decided.

**Yash's spec (2026-12-10):** "on hitting omni crystal, you get to create the super shielded prism in it's place, and
we get a zoomed out view of the scene where we can point with our left thumb stick (stoat will be controlled by AI that
time), and we can do neck bite to any allowed fauna / enemy vessel on which we point target our reticle using right
thumbstick and LT. This view of zoomed out centering the vessel, will stay for 5 seconds max, while will go back to fly
view once 5 seconds over or some target is aimed with reticle and LT pressed to start neck bite."

**Working name: Lookout** (a stoat stands upright to scan for prey before it runs it down). Question 10.

## 1. What exists today (read from the code, 2026-12-10)

| Fact | Where |
|---|---|
| The Stoat's omni effect is **Fulmen**: a branching bolt from the cell centre that burns hostile prisms. The Stoat's container lists two omni effects, the shared haptics and `FulmenByCrystalEffect`; `Stoat.asset` says `omniAbilityLabel: Fulmen`. | `StoatImpactorDataContainer.asset` (`vesselCrystalEffects`), `FulmenByCrystalEffectSO`, `FulmenSystem` |
| **The Stoat's Space game is named Fulmen and is built on that effect**: "every omni crystal it takes throws a branching bolt ... the race is for the crystals and the forest is the score." The loop board lists it as the Stoat's Space game. | `FulmenController` (class summary), `Docs/ElementalLoop/STATUS.md` |
| The Meerkat's container lists `FulmenByCrystalEffect` too, so the effect and `FulmenSystem` stay in the game whatever the Stoat does. | `MeerkatImpactorDataContainer.asset` |
| An omni pickup is dispatched on **every peer**: the retirement first (the Stoat's is the shared absorb morph), then the effect list. The effect gets the crystal's collect pose (`CrystalImpactData.Origin.Position`). | `VesselImpactor.ExecuteOmniCrystalImpact`, `CrystalImpactData` |
| An older Stoat omni effect, Overclock, exists in code and is wired to nothing. | `StoatOverclockByCrystalEffectSO` |
| **A stone already has one spawn path**: `StoatStone.Lay(status, at, rotation, scaleFactor, shield)` lays one prism of the Stoat's domain through the hull's prism spawn channel, at a stated size, with `ShieldMode.SuperShield` when asked. The hole's stone is 1.5 x the trail prism plus 0.5 per Mass petal, between 1 and 8, and is super-shielded at Mass 5 (Neutron Star). | `StoatStone`, `StoatSlingConfigSO` (`stoneScale*`, `StoneShield`), PR #2695 |
| **The Neck Bite** (LT): the prey nearest the middle of the screen inside a 12 degree cone and 300 u (x2 at Charge 10) wears a ring; LT lunges at 1,400 u/s, gives up after 0.5 s, cools 1.2 s. A creature dies by `Fauna.Predated`; a rival loses one petal of every element as a scored Debuff hit (`VesselContact`); at Charge 5 small creatures are passed over and giants are bitten (Big Game). | `StoatLatchExecutor`, `StoatLatchMath`, `StoatLatchConfigSO`, `STOAT_LATCH.md`, PR #2693 |
| The bite's network path sends the kind of prey and the bite point, and the server checks the Stoat is within 160 u of it. A lunge ends 8 u from the prey, so a long lunge passes the same check. | `StoatLatchNetworkRelay`, `STOAT_LATCH.md` section 4 |
| The latch's own autopilot presses LT when `AIPilot` flies the hull; the AI's ability cycler presses the other abilities. A mode can take an ability off the cycler (`AIPilot.SetAbilityCycleSuppressed`). | `StoatLatchExecutor.Autopilot`, `AIPilot` |
| The autopilot can be switched on and off on a live hull (`VesselController.ToggleAIPilot`). A hull whose OWNER is flown by its autopilot on a client has a precedent (the Jewel Wasp publishes it). | `VesselController`, `AIPilot.StartAIPilot / StopAIPilot`, `JewelWaspNetworkRelay.PublishOwnerAutoPilot` |
| The chase camera takes a follow offset and a distance from code. | `CustomCameraController.SetFollowOffset / SetCameraDistance`, `CameraManager.GetActiveController` |
| The right stick aims the hole reticle and RT places the hole. A sibling session is editing that reticle now. | `StoatSlingExecutor`, `StoatSwingReticle`, PR #2694 |
| Nothing in gameplay slows the clock; `Time.timeScale` is used only by previews, drills and soak runners. | grep `timeScale` |

## 2. The ability in one line

**Take an omni crystal: a super-shielded prism of your colour stands where the crystal was, the camera pulls back to
show the scene round the Stoat, the autopilot flies, and for up to 5 seconds the right stick moves a reticle over
anything the Neck Bite may hunt. LT on a marked prey starts the bite from any range in view and the camera returns.**

## 3. The prism

- **One prism, where the crystal was** (`CrystalImpactData.Origin.Position`; the hull's position when the pose is not
  valid), turned to the Stoat's heading at the pickup, in the Stoat's domain, credited to its pilot.
- **Super-shielded at every Mass level**: the spec says so. (The hole's stone is super-shielded only at Mass 5; this one
  does not wait for it.)
- **Size: the hole's stone rule** (assumption, question 3): 1.5 x the trail prism plus 0.305 per Mass petal, between 1 and
  5.6 (0.5 and 8 before 2026-12-10), x `superStoneScale` 0.4 since 2026-12-12. One size rule for every stone the Stoat leaves, read from `StoatSlingConfigSO`, so Mass grows both. (2026-12-19 rebalance, `MASS_PLAN.md` last section: the rule is 0.6 plus 0.04 a petal, between 0.5 and 1.2, x `superStoneScale` 0.45, so this prism is 0.27x the base slab at Mass 0 and 0.54x at the most.)
- Laid through `StoatStone.Lay`, on the machine and by the rule the hole's stone follows. No new spawn code.
- It lasts like any super-shielded prism (no timer).
- It scores as laid volume wherever a mode scores volume, like the hole's stone.

## 4. The view

- **Only for the pilot who took the crystal**, on that pilot's machine. Nobody else's camera moves.
- **Pull back**: over `zoomOutSeconds` 0.35 s the camera moves from the chase position to `viewDistance` 1,000 u behind
  and above the Stoat (`viewPitchDegrees` 35), looking at the Stoat, which stays in the centre of the screen. It is the
  same perspective camera in the same world: 3D, lit, nothing flattened and no map (nothing in the world looks flat,
  LOCKED).
- **The heading is held** (assumption, question 6): the camera keeps the direction it faced at the pickup while its
  position follows the Stoat. The autopilot's turns therefore do not swing the screen under the reticle.
- **The world keeps running at full speed** (assumption, question 5). Rivals, creatures and the Stoat all move.
- **Up to 5 seconds** (`viewSeconds`). The time left is shown on the reticle itself: its ring drains as an arc. No HUD
  number.
- **Return**: over `zoomInSeconds` 0.3 s the camera eases back to the chase position. With a bite, the return follows
  the lunge.
- **It ends early** when the round ends or the Stoat is removed.
- **A second omni crystal during the view** (the autopilot may fly through one): its prism is laid and the 5 seconds
  start again (assumption, question 9).

## 5. Who flies

- **The Stoat's own autopilot**, switched on at the pickup and off when the view ends (`AIPilot.StartAIPilot /
  StopAIPilot`), on the machine that simulates the hull. It is input-only like every AI: it moves the stick.
- **It presses nothing.** For the length of the view the hole (RT) and the latch (LT) are off the AI's cycler
  (`SetAbilityCycleSuppressed`) and the latch's own autopilot press is held back. The only bite is the pilot's.
- **A swing in progress is let go at the pickup** (the swing's own `ReleaseAll`, the call the latch already makes).
- **The left stick does nothing during the view** (assumption, question 1). The pilot gets the left stick back the
  moment the view ends.
- **The Stoat is not protected**: it can be hit, silenced or lose petals while the pilot looks.

## 6. The reticle and the target

- **The right stick moves the reticle** across the screen (assumption, question 1), at `reticleSpeed` 1.2 screen
  heights a second, held inside the screen. It starts on the Stoat, in the centre. The mouse moves it on desktop; a
  drag on the right half of the screen moves it on touch.
- **The reticle is a wireframe ring in the world**, on the ray from the camera through the reticle's screen point,
  facing the camera (world facts are shown in 3D, LOCKED). It is its own small object. The hole reticle is hidden
  during the view and is not changed by this plan.
- **What may be hunted is exactly what the Neck Bite hunts** (assumption, question 4), by `StoatLatchMath`'s rules:
  - creatures in the nearest active cell's `LiveFauna` that are alive, not dying, not spawn-immune;
  - rival vessels: opposing domain, alive, never a teammate;
  - at Charge 5 (Big Game): giants instead of small creatures. Rivals stay prey.
- **Every allowed prey on screen wears a faint ring** for the length of the view, so the pilot sees what the hunt
  offers at this distance. Domain colour on a creature or giant, the danger colour on a rival, both from the colour set
  (LOCKED). These are the latch ring's mesh and material.
- **The pick**: the allowed prey nearest the reticle's ray inside `reticleConeDegrees` 4, by the latch's score
  (`(1 - cos) x weight + distance`). Its ring goes bright and tightens, as the latch's ring does today.
- **Range: anything in view**, up to `huntMaxRange` 1,500 u from the Stoat (a bound, so a prey at the far edge of the
  cell is not picked through the whole scene). Charge does not change it. No line-of-sight test (the latch has none).

## 7. The bite

- **LT with a prey picked** ends the view and starts the Neck Bite on that prey: the latch's own lunge, bite and
  results, unchanged. The Stoat flies straight at it at the latch's 1,400 u/s, laying its ribbon all the way.
- **The lunge may run longer** than the latch's 0.5 s: `huntJumpMaxSeconds` 1.5 s (1,500 u takes 1.07 s). If the prey
  dies or is not reached in that time the lunge gives up as it does today.
- **A creature** dies by `Fauna.Predated` and leaves its heart. **A giant** loses a bite (one eighth of its members, 24
  at most, 2 worm segments). **A rival** loses one petal of every element as a scored Debuff hit under
  `VesselContact`, admitted through `CombatHitDrain`, and is never killed, moved, held or slowed (PvP is petals only,
  LOCKED). A silenced Stoat lunges and takes nothing.
- **The latch's cooldown** (assumption, question 8): the hunt's bite is allowed while the latch cools, and the latch
  cools 1.2 s from this bite as from any other.
- **LT with nothing picked** does nothing and the view stays, as a press with no prey does nothing today.
- **RT does nothing during the view.** No hole is placed.
- **5 seconds with no bite**: the view ends, the prism stays, nothing else happens.

## 8. Online

- **Other players see**: the prism appear, the Stoat flying on (its autopilot), and, if the pilot bites, the lunge and
  its result. They see no reticle, no rings and no camera change.
- **The prism** is laid by the rule the hole's stone follows, so every peer has the same prism.
- **The autopilot** runs where the hull is simulated (its owner). The build checks this on a client-owned hull in a
  two-machine run; the Jewel Wasp's owner autopilot is the precedent.
- **The bite** uses the latch's existing path: creatures and giants die on the machine that simulates fauna, a rival's
  bite is broadcast and scored once on the Stoat's owner. Nothing new crosses the network except the lunge's longer
  time, which no peer needs to know.
- **No time change**, so nothing to reconcile between peers.
- **An AI Stoat** (a backfill seat) has no screen (assumption, question 7): its crystal lays the prism, and it gets one
  bite on the best allowed prey within `huntMaxRange` of its nose after the latch's `aiNoticeSeconds`, pressed through
  the same path. No new trainer; difficulty edits belief only. Commits name `Plan step: charge-arcade`.

## 9. What it replaces, and what that touches

- **Fulmen leaves the Stoat's omni slot** (assumption, question 2): `FulmenByCrystalEffect` comes out of
  `StoatImpactorDataContainer.vesselCrystalEffects`, the new effect goes in, and `omniAbilityLabel` in `Stoat.asset`
  becomes the new name. `FulmenByCrystalEffectSO`, `FulmenSystem` and the Meerkat's use of them are untouched.
- **The Stoat's Space game, Fulmen, stops working as designed if Fulmen is replaced.** Its loop is "take the crystal,
  the bolt burns the forest, the forest is the score", and a mode may not give the Stoat an ability the vessel does not
  have (a game mode never changes the vessel, LOCKED). With the replacement the same card still runs, and an omni
  crystal there gives a prism and a hunt, which destroys no prisms, so nobody scores. Three ways forward, Yash's call:
  1. **Replace, and park the Fulmen card** until the Stoat's Mass-Space game is settled (`MASS_PLAN.md` already says
     Fulmen is to be reworked to score controlled volume; the core rule is one Mass-Space game per vessel). The prism
     this ability lays is controlled volume, which suits that rework.
  2. **Add**: the crystal fires the bolt AND opens the view. The Fulmen game keeps working with no change.
  3. **Replace, and re-point the Fulmen game** at something the Stoat still does. That is a game redesign of its own.
- **`StoatOverclockByCrystalEffectSO`** stays unwired; deleting it is a separate cleanup.
- **Approvals**: the Stoat, Fulmen and the latch are Yash's own work. The build's PR carries "Affects: the Fulmen
  arcade game" and, for the two hooks below, "Affects: the Stoat swing reticle (stoat-reticle-straight)".

## 10. The build (after Yash's yes)

| File | What it holds |
|---|---|
| `EffectsSO/Vessel Crystal Effects/StoatOmniHuntByCrystalEffectSO.cs` | The omni effect: finds the hunt executor on the hull and hands it the crystal's pose |
| `R_VesselActions/Executors/StoatOmniHuntExecutor.cs` | The state: prism, view up, reticle, pick, LT, view down; the autopilot hand-over |
| `R_VesselActions/StoatOmniHuntMath.cs` | Pure: the view's clock, the reticle's step and clamp, the pick, the camera's eased pose |
| `R_VesselActions/StoatOmniHuntReticle.cs` | The reticle ring with its draining arc, and the faint rings |
| `Data Containers/StoatOmniHuntConfigSO.cs`, `StoatOmniHuntConfig.asset` | Every number below, the materials, empty FMOD slots |
| `Tests/Editor/StoatOmniHuntTests.cs` | The pure tests |

**Two small hooks into existing Stoat code, nothing more:**
- `StoatLatchExecutor`: a public call that starts the lunge on a prey the hunt picked, with the longer give-up time,
  and a check that holds back its autopilot press while the view is up.
- `StoatSlingExecutor`: one early return so RT places no hole and the hole reticle is hidden while the view is up.
  Agreed with the reticle session before it is made, or made after its PR merges.

**The camera** is driven through `CustomCameraController`'s existing offset calls where they are enough. Holding the
heading may need one small addition there (a held look rotation); the build says so in its PR if it does.

**Numbers (`StoatOmniHuntConfigSO`)**

| Field | Proposed | Meaning |
|---|---|---|
| `viewSeconds` | 5 | the spec |
| `zoomOutSeconds`, `zoomInSeconds` | 0.35, 0.3 | the camera's ease out and back |
| `viewDistance`, `viewPitchDegrees` | 1,000 u, 35 | behind and above the Stoat |
| `holdHeading` | true | the camera keeps the pickup's heading |
| `reticleSpeed` | 1.2 screen heights / s | the right stick at full push |
| `reticleConeDegrees` | 4 | how near the reticle's ray a prey must be |
| `huntMaxRange` | 1,500 u | the far bound, from the Stoat |
| `huntJumpMaxSeconds` | 1.5 | the long lunge's give-up |
| `ignoreLatchCooldown` | true | the hunt's bite does not wait for the latch |
| `restartOnSecondCrystal` | true | a second crystal restarts the 5 seconds |
| `prismUsesStoneScale` | true | the hole's stone size rule |
| `aiBites` | true | an AI Stoat gets one bite |
| `openEvent`, `tickEvent`, `closeEvent` | empty `EventReference` | every sound is an exposed field (LOCKED) |

Player-facing words (the omni label and its description) are fields in `Stoat.asset`, never C# strings.

**Performance** (the design is fixed; these are costs to measure, not dials to cut): the pick is the latch's pass over
the cell's `LiveFauna`, the rival list and the giants' spheres, once a frame for at most 5 seconds on one machine. The
pulled-back camera sees more of the cell than the chase camera does, so the frame's draw cost during the view is
measured in the forest cells with the existing instruments. If it is heavy the finding comes back to Yash; no prism,
creature or effect is hidden to pay for it.

**Verification**: Unity batch-mode compile and the EditMode tests (the Windows notes), `author_stoat_assets.py --check`,
the gates that run on this machine, and hand tests added to `Docs/UNITY_VERIFICATION_CHECKLIST.md`: the view in the
Toybox; a bite on a creature, a rival AI and (Charge 5) a giant; the 5 second timeout; a second crystal; two machines.

## 11. Tests (pure, `StoatOmniHuntMath`)

- The clock: the view ends at 5 s; a second crystal restarts it when the switch is on.
- The reticle: full stick for 0.5 s moves 0.6 of a screen height; it never leaves the screen; it starts in the centre.
- The pick: nearest the reticle's ray wins; outside the cone, behind the camera, off screen or past `huntMaxRange`,
  nothing; a teammate, the Stoat itself, a dying or spawn-immune creature are never picked.
- Charge 5: small creatures are not ringed and giants are; below 5 the reverse.
- The lunge: 1,500 u arrives inside `huntJumpMaxSeconds`; the give-up after it.
- The cooldown: a bite is allowed while the latch cools when the switch is on; the latch cools from the bite.
- The camera: the eased pose at 0, half and full time; the heading is the pickup's when held.

## 12. Questions for Yash (each with what this plan assumes)

1. **Which stick moves the reticle?** Your text names both. Assumed: the **right** stick (it aims in normal flight),
   and the left stick does nothing while the autopilot flies.
2. **Does this replace Fulmen or add to it?** Assumed: **replace**. That breaks the Stoat's Space game, Fulmen, as it
   is designed (section 9). Recommended with it: park the Fulmen card until the Mass-Space game is settled. The other
   choice is to add, which keeps that game working.
3. **How big is the prism?** Assumed: the hole's stone size (1.5 x the trail prism plus 0.5 per Mass petal, 1 to 8),
   super-shielded at every Mass level.
4. **What may be hunted?** Assumed: exactly the Neck Bite's prey. Creatures below Charge 5, giants at Charge 5, rivals
   always, and a rival only loses petals.
5. **Does time slow during the view?** Assumed: **no**. It cannot slow online, and one rule for both keeps solo play
   honest practice for online play.
6. **Does the camera hold its heading or turn with the Stoat?** Assumed: it holds the heading it had at the pickup.
7. **What does an AI Stoat get?** Assumed: the prism and one long-range bite, no view.
8. **Does the hunt's bite wait for the latch's cooldown?** Assumed: no, and the latch cools from it.
9. **A second omni crystal during the view?** Assumed: another prism, and the 5 seconds start again.
10. **The name.** Assumed: **Lookout**.
11. **The numbers**: 1,000 u back at 35 degrees, a 1,500 u bound, a 4 degree reticle cone. Judged in the artifact and
    again in the editor.

## 13. What the artifact does not show

It is a flat top-down sketch with stand-in colours and its own scale. It does not show the real camera angle, the
prisms and forest between the Stoat and its prey, the real autopilot, the colour set, the latch's real ring or the
network. Those are judged in the Unity editor after the build.

## 14. Decision, Yash 2026-12-10

Yash answered "Yes, all assumed". Every assumption in section 12 is the decision:

1. The right stick moves the reticle. The left stick does nothing during the view.
2. The Lookout replaces Fulmen on the Stoat. The Fulmen arcade card is parked until the Mass-Space game is settled.
3. The prism is the size of the hole's stone and is super-shielded at every Mass level.
4. The hunt's prey is the Neck Bite's prey.
5. Time does not slow.
6. The camera holds the heading it had at the pickup.
7. An AI Stoat gets the prism and one long-range bite, with no view.
8. The hunt's bite does not wait for the latch's cooldown, and the latch cools from it.
9. A second omni crystal during the view lays another prism and restarts the 5 seconds.
10. The name is Lookout.
11. The numbers are as proposed, to be judged again in the editor.

**Built 2026-12-10.** Where the build differs from this plan:
- The ability is a component the omni effect adds to the hull (`StoatOmniHunt`), not an executor on the prefab, so the
  prefab is untouched.
- The pilot's reticle and LT are read from the devices directly during the view, because the game's input is
  paused while the autopilot flies.
- The camera uses `CustomCameraController.Spectate`, which already blends a held vantage over the chase pose, so the
  camera controller did not change.
- The long lunge's give-up time is its flight time plus 0.4 s, capped at 1.5 s.
- The swing needed one condition (its autopilot places no hole during the view), not an early return on RT.
