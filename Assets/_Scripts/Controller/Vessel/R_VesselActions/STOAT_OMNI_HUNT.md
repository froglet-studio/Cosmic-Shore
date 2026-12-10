# The Stoat's omni crystal: the Lookout hunt (as built, 2026-12-10)

Built from `Docs/Stoat/OMNI_HUNT_PLAN.md`, which Yash confirmed on 2026-12-10 with every assumed answer ("Yes, all
assumed"). It replaces Fulmen as the Stoat's omni crystal ability. **Not flown in the Unity editor yet**: see
"Verification" below.

## 1. What the player does

- **Take an omni crystal.** One super-shielded prism of your domain stands where the crystal was. Its size is the
  hole's stone rule (1.5 x a trail prism plus 0.305 per Mass petal, between 1 and 5.6; 0.5 and 8 before 2026-12-10). It is super-shielded at every Mass
  level.
- **The view pulls back** over 0.35 s to 1,000 u behind and 35 degrees above the Stoat, which stays in the middle of the
  screen. The camera keeps the heading it had at the pickup. The world runs at full speed.
- **The Stoat's own autopilot flies** for the length of the view. It presses nothing: no hole, no bite. The Stoat can
  still be hit.
- **The right stick moves a reticle** across the screen at 1.2 screen heights a second. The mouse places it on desktop.
  A touch places it on a phone. The reticle is a ring in the world, and its ring drains over the 5 seconds.
- **Every allowed prey on screen wears a faint ring**: the Neck Bite's prey, by the Neck Bite's rules. Creatures below
  Charge 5, giants at Charge 5, rivals always. Domain colour on a creature or giant, the danger colour on a rival.
- **The prey under the reticle** (inside 4 degrees of its ray, within 1,500 u of the Stoat) wears a bright turning ring.
- **LT bites it.** The view ends and the Neck Bite's own lunge flies at it at 1,400 u/s, however far it is. The bite
  is the Neck Bite's: a creature dies and leaves its heart, a giant loses a bite, a rival loses one petal of every
  element and is never killed, moved or slowed. The latch's cooldown is not waited for, and the latch cools from this
  bite.
- **LT with nothing under the reticle** does nothing and the view stays.
- **After 5 seconds** the view returns to flight over 0.3 s and the prism stays.
- **A second omni crystal during the view** lays its prism and starts the 5 seconds again.
- **Keyboard**: the arrow keys move the reticle, Left Shift or a click bites. **Touch**: lifting the finger bites.

## 2. Files

| File | What it holds |
|---|---|
| `StoatOmniHunt.cs` | The ability: the prism, the view, the autopilot hand-over, the pilot's input, the rings, an AI Stoat's bite |
| `StoatOmniHuntMath.cs` | The pure arithmetic: the clock, the reticle, its ray, the camera pose, on-screen, ring sizes, the lunge's time |
| `StoatOmniHuntReticle.cs` | The reticle ring with its draining arc |
| `Data Containers/StoatOmniHuntConfigSO.cs` | Every number, three empty FMOD slots |
| `Executors/StoatLatchExecutor.Hunt.cs` | What the latch lends: its aim pass along any ray, its lunge on that aim |
| `ImpactEffects/EffectsSO/Vessel Crystal Effects/StoatOmniHuntByCrystalEffectSO.cs` | The omni effect on the Stoat's container |
| `_SO_Assets/VesselActions/Stoat/StoatOmniHuntConfig.asset` | The shipped numbers |
| `_SO_Assets/Effects/Vessel Crystal Effects/StoatOmniHuntByCrystalEffect.asset` | The effect, in `StoatImpactorDataContainer.vesselCrystalEffects` |
| `Tests/Editor/StoatOmniHuntTests.cs` | 16 pure tests |

`StoatOmniHunt` is not on the prefab. The effect adds it beside the latch executor the first time the Stoat takes an
omni crystal, and it holds no serialized state. This keeps `Stoat.prefab` untouched by this build.

## 3. The numbers (`StoatOmniHuntConfig.asset`)

| Field | Value | Meaning |
|---|---|---|
| `viewSeconds` | 5 | the view's longest stay |
| `zoomOutSeconds`, `zoomInSeconds` | 0.35, 0.3 | the camera's ease out and back |
| `viewDistance`, `viewPitchDegrees` | 1,000 u, 35 | behind and above the Stoat |
| `holdHeading` | on | the camera keeps the pickup's heading |
| `restartOnSecondCrystal` | on | a second crystal restarts the clock |
| `leftStickAims` | off | the right stick aims |
| `reticleSpeed`, `reticleConeDegrees` | 1.2 screen heights / s, 4 | the reticle |
| `markMinScreenRadius` | 0.018 | no ring looks smaller than this share of the screen's height |
| `huntMaxRange` | 1,500 u | measured from the Stoat |
| `huntJumpMaxSeconds`, `huntJumpSlackSeconds` | 1.5, 0.4 | the long lunge's give-up: its flight time plus the slack, capped |
| `ignoreLatchCooldown` | on | the hunt's bite does not wait |
| `prismUsesStoneScale` | on | the hole's stone size rule |
| `aiBites`, `aiConeDegrees` | on, 60 | an AI Stoat's one bite |

## 4. Who does what on the network

- The omni dispatch runs on every peer. **Every peer lays its own copy of the prism** and lets go of the swing, the
  way every peer lays the hole's stone.
- **The view exists only on the machine of the person flying the Stoat.** No other camera moves and nothing about the
  view is sent.
- **The autopilot runs on that same machine**, which is the one that simulates the hull. Other peers see the hull fly
  through its network transform.
- **The bite is the latch's**: the lunge is flown where the hull is simulated, a creature or giant dies on the machine
  that simulates fauna, a rival's bite is broadcast and scored once. The longer lunge time is local.
- **An AI Stoat** has no view. On the machine that simulates it, after the latch's `aiNoticeSeconds`, it bites the
  best allowed prey inside 60 degrees of its nose and 1,500 u, with the same replicated LT its latch presses.

## 5. The hand-over to the autopilot

It is the hand-over the game already uses when a hull is given to the AI (`PilotControl.TrySetAIFlies`): the pilot's
input is paused and `AIPilot` is started, then both are undone. Three things keep the autopilot from pressing anything:
every bound ability is taken off its cycler for the view (`AIPilot.SetAbilityCycleSuppressed`), the latch holds back its
own autopilot press while the view is up, and the swing holds back its autopilot hole (section 6).

Because the game's input is paused, **the reticle and LT are read from the devices directly** (`Gamepad.current`,
`Keyboard.current`, `Mouse.current`, `Touchscreen.current`). A rebound LT is therefore not followed during the view.

The autopilot is the platform autopilot (it seeks crystals). A mode's own AI steering is not armed for the 5 seconds.

## 6. The hooks into existing Stoat code

- `StoatLatchExecutor` became `partial`. Its aim pass moved into `Sweep(ray, range, cone)`, which `UpdateAim` calls
  with the latch's own values, so the latch behaves as before. `Press` and `Update` stand down while the view is up.
  The lunge's give-up time is a field set at the lunge's start (the latch's 0.5 s, or the hunt's).
- `StoatSlingExecutor`: one condition. Its autopilot places no hole while `StoatOmniHunt.ViewUpFor(status)` is true.
  The hole reticle was already hidden whenever an autopilot flies. Nothing else of the swing or its reticle changed.

## 7. What it replaced

- **Fulmen is off the Stoat's omni slot.** `StoatImpactorDataContainer` lists the hunt's effect in its place and
  `Stoat.asset` says `omniAbilityLabel: Lookout`. `FulmenByCrystalEffectSO`, `FulmenSystem` and the Meerkat's use of
  them are unchanged.
- **The Fulmen arcade game is parked.** It scores prisms the bolt burns, and the Stoat no longer throws the bolt. Its
  card is off `ArcadeGames`, `OrganicRematchGames` and both lists in `MaelstromData`. Its scene, controller, scoring
  rule, toasts and generator are kept; `author_fulmen_assets.py` has `PARKED = True` so a regeneration does not list it
  again. It waits for the Stoat's Mass-Space game to be settled.

## 8. Verification

Ran on 2026-12-10, outside the editor (the editor on B: was in use): Unity's own Roslyn compiled `CosmicShore.Data`,
`Assembly-CSharp` and `Assembly-CSharp-Editor` from this branch with the editor's references and defines, 0 errors. On
a reflection runner `StoatOmniHuntTests` ran 13 of its 16 tests and `StoatLatchTests` all 16, all passing; the other 3
hunt tests use `Quaternion` or `ScriptableObject` calls that only run inside Unity.

Not run: no Unity editor compile, no EditMode run inside Unity, no Play test. Nobody has seen the view. The hand tests
are in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.

## 9. Not built, and follow-ups

1. **The omni icon** is still Fulmen's (`Stoat_Fulmen.png`). A Lookout icon is `/ability-icon` work.
2. **Audio**: `openEvent`, `pickEvent` and `closeEvent` ship empty.
3. **The rings are drawn before the black-hole lens**, like the latch's ring.
4. **A rebound LT or aim stick is not followed in the view** (section 5).
5. **The loop board** (`Docs/ElementalLoop/STATUS.md`, generated) still lists Fulmen as the Stoat's Space game until it
   is regenerated.
6. **The draw cost of the pulled-back view** in a forest cell is not measured. Measure it with the existing
   instruments; if it is heavy the finding goes to Yash, and nothing is hidden to pay for it.
7. **`StoatOverclockByCrystalEffectSO`** is still in the repo, wired to nothing.
