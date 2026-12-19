# The Stoat's Neck Latch (Charge; the player reads "Neck Bite") and Big Game (Charge 5)

The ability's label in the game is **Neck Bite**: Garrett's name from rework `rw-stoat-xjdn21` (his draft PR #2692,
"this ability should reflect the real life stoat's attack"), taken on Yash's word on 2026-12-10 so the two agree. The
code, the assets and the plan docs call the mechanic the neck latch.

As built on 2026-12-10 from `Docs/Stoat/LATCH_HUNT_PLAN.md` and `Docs/Stoat/CHARGE_L5_PLAN.md` (both confirmed by Yash,
their decisions are in each plan's "Decisions" section). It replaces the Ripple and Siphon as the Stoat's Charge
ability. **Not flown in the Unity editor yet**: see "Verification" below.

## 1. What the player does

- **A ring marks the prey.** The creature or rival nearest the aim line, inside a 12 degree cone and 300 u of the
  hull, wears a ring in the world. **The aim line follows the black hole reticle** (Garrett via Yash, 2026-12-19): it
  turns from the middle of the screen toward the line from the camera through the reticle, by how far the right stick
  is pushed (`StoatLatchMath.ReticleAxis`; through the reticle at full tilt), so the stick aims the bite and the hole
  alike. With the stick at rest the reticle is on the nose and the aim is
  the middle of the screen, as before. An AI has no reticle: it aims with its nose. The ring is the pilot's domain colour on a creature or a giant and the
  danger colour on a rival. It tightens as the prey nears the centre. It is dashed while the latch cools.
- **Left trigger lunges.** The Stoat flies straight at the prey at 1,400 u/s (300 u in about 0.21 s), laying its ribbon
  all the way, stops 8 u short and bites. It then flies on along the lunge's line at the speed it had before the press.
- **A creature dies** by the platform's own predation (`Fauna.Predated`): its heart drops first, its body goes into the
  Stoat's mouth. Nothing pops and mass is conserved.
- **A rival loses one petal of every element it holds**, shed round it as crystals. This is a scored Debuff hit under
  `ElementalDebuffSources.VesselContact`, so a ward against contact stops it and the hit silences its victim. A rival
  is never killed, moved, held or slowed (PvP is petals only, LOCKED).
- **Pressing during a swing lets go of the swing first.**
- **1.2 s between latches.** A lunge whose prey dies or leaves, or that has not arrived in 0.5 s, gives up and still
  costs the cooldown. A press with no prey in the ring does nothing and costs nothing.
- **Charge scales the reach**, x1 at rest to x2 at level 10 (300 u to 600 u). A Charge deficit never shortens it.
- **Charge 5, Big Game.** The ring passes over small creatures and marks giants: a swarm, a substrate population with
  a body plan, the worm. A latch takes a bite: one eighth of the giant's living members, 24 at most (2 segments of the
  worm). Every member bitten dies by the same predation and leaves its own heart. Rivals are still prey.

## 2. Files

| File | What it holds |
|---|---|
| `Executors/StoatLatchExecutor.cs` | The press, the aim, the lunge, the bite, the ring's state, the autopilot's press |
| `StoatLatchMath.cs` | The pure arithmetic: what is hunted, the score, the lunge step, the cooldown, the checks |
| `StoatLatchRing.cs` | The lock ring: one tube mesh in the world |
| `Data Containers/StoatLatchConfigSO.cs` | Every number, the ring's material, four empty FMOD slots |
| `Data Containers/StoatLatchActionSO.cs` | The stateless action on LT |
| `../StoatLatchNetworkRelay.cs` | The bite across the network (on the prefab's root) |
| `Environment/FloraAndFauna/IGiantBody.cs` | What a giant answers: its centre, radius, live members, and `Bite` |
| `_SO_Assets/VesselActions/Stoat/StoatLatchConfig.asset`, `StoatLatchAction.asset` | The shipped numbers and the action |
| `_Graphics/Materials/Graphs/StoatLatchRing.shader`, `.mat` | The ring's lit-facet look (the swing reticle's, in URP's forward pass) |
| `Tests/Editor/StoatLatchTests.cs` | 16 pure tests |

`SwarmFauna`, `SubstrateFauna` and `WormFauna` implement `IGiantBody`. A substrate population is a giant only when its
species has a body plan (`SubstrateSpeciesSO.HasBodyPlan`).

## 3. The numbers (`StoatLatchConfig.asset`)

| Field | Value | Meaning |
|---|---|---|
| `latchConeDegrees` | 12 | half-angle of the aim cone |
| `latchAngleWeight` | 4000 | the Jewel Wasp's score: `(1 - cos) x weight + distance`, lowest wins. 10 degrees off costs what 61 u further costs |
| `latchRange`, `reach` | 300 u, x1 to x2 on Charge | measured from the hull |
| `latchReticleShare` | 1 | how far toward the reticle the aim turns, times the stick's tilt (1 = through the reticle at full tilt, 0 = the middle of the screen only). Full tilt is 22 degrees off the nose (85 ahead, 35 out) |
| `jumpSpeed`, `jumpMaxSeconds`, `biteDistance` | 1,400 u/s, 0.5 s, 8 u | the lunge |
| `latchCooldown` | 1.2 s | from the bite or the give-up |
| `petalsPerElement`, `hitCooldownSeconds` | 1, 0.5 s | the rival's price |
| `giantBiteShare`, `giantBiteMax`, `wormBiteMax` | 0.125, 24, 2 | Big Game |
| `biteTolerance`, `biteSnap` | 160 u, 40 u | the network check (section 4) |
| `aiNoticeSeconds`, `aiAcceptConeDegrees`, `aiLatchIntervalSeconds` | 0.5 s, 9, 2.5 s | the autopilot's belief |

## 4. Who does what on the network

- The press reaches every peer (the action handler's replicated path). Every peer lets go of the swing.
- Only the machine that simulates the hull (its owner; the server for an AI seat) aims and flies the lunge. While it
  lunges it sets `IsStationary`, so `VesselTransformer` stands down, and writes the hull's position, rotation, `Speed`
  and `Course` itself. Other peers see the lunge through the hull's network transform.
- **A creature or a giant** dies only on the machine that simulates fauna (`FaunaNetworkSync.IsSimAuthority`). When
  that is another machine, the relay sends the kind of prey and the bite POINT to the server. No creature id crosses
  the network, because a giant's members have none. The server bites the nearest prey of that kind within `biteSnap`
  of the point, and only if it sees the Stoat within `biteTolerance` of it and the Stoat hunts that kind at its
  replicated Charge.
- **A rival's bite** is broadcast to every peer. Each strips its own copy of the rival (petals are simulated per peer).
  The scored hit is decided once, on the machine that owns the Stoat.

## 5. The one call into the swing

`StoatLatchExecutor.LetGoOfSwing` calls the swing's existing public `StoatSlingExecutor.ReleaseAll()` when `IsSwingUp`
is true: the trigger lets go and the holes collapse without a fling, so the lunge starts from the Stoat's own speed.
Nothing else of the swing is read or written, and `StoatSlingExecutor` was not edited. (Before the controls build of
2026-12-10 merged, this was `Release(Side)` for both sides; that build made `Release` parameterless.)

## 6. The Ripple is retired

`StoatRippleExecutor` left the prefab (the latch executor took its slot, file id `5137264980012345606`). The swing's
call into the ripple is null-guarded, so it now does nothing. The ripple's files (`StoatRipple*.cs`,
`StoatRippleConfig.asset`, `StoatRippleTests`) are still in the repo.

## 7. The HUD

The Charge card's gauge is the latch's cooldown: full when LT will jump. The card's rings light while a prey is in the
ring. The card still wears the ripple's icon parts (the Stoat, its prey, the rings); the hole pair is not drawn.

## 8. The autopilot

It presses the same LT through the replicated path. Its aim ray is its nose. It presses once a prey has stayed in the
cone for `aiNoticeSeconds` and sits inside `aiAcceptConeDegrees`, at most once every `aiLatchIntervalSeconds`. It
never touches its stick. In Shockfront the mode already steers each AI's nose at a rival
(`ShockfrontController`, `SetExternalTargetProvider`), so the cone finds one.

## 9. Verification

Ran on 2026-12-10, outside the editor: Unity's own Roslyn compiled `CosmicShore.Data`, `Assembly-CSharp` and
`Assembly-CSharp-Editor` from this branch with the editor's references and defines, 0 errors. `StoatLatchTests` ran
on a reflection runner: 16 passed. `author_stoat_assets.py --check` and `author_shockfront_assets.py` are green.

Not run: no Unity editor compile, no EditMode run inside Unity, no Play test. Nobody has flown the latch. The hand
tests are in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.

## 10. Not built, and follow-ups

1. **No giant on a Shockfront rung.** Shockfront runs Dog Fight's Boneyard, which has no flora. A swarm put there
   starves down (`SwarmFauna.Starving`). A rung with a giant needs a forked cell with food for it, which is an ecology
   decision to make by flying it. Big Game can be met today in the Swarm cell.
2. **Shockfront's rungs are not re-tuned.** Its card, hint, toast and preview now describe the latch. The target (10),
   the comeback rate and the AI's retarget numbers are the ripple's.
3. **The Charge icon** is the ripple's parts. A latch icon is `/ability-icon` work.
4. **The ring is drawn before the black-hole lens**, so a hole between the camera and the prey bends it. Drawing it
   after the lens needs the swing reticle's render pass.
5. **The autopilot has one belief for every difficulty** and does not steer toward creatures. Per-difficulty notice
   time and a hunting steer belong to the AI plan's `charge-arcade` step.
6. **Delete the ripple's files** once the swing no longer names `StoatRippleExecutor`.
7. **Accretion (Space 5)** still says it widens the ripple. Its wording and effect are the swing's to change.
8. **Audio**: `ringEvent`, `lungeEvent`, `biteEvent` and `missEvent` ship empty.
