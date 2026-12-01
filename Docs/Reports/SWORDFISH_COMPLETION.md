# Swordfish: what is done and what is left

Second edition, 2026-11-27, of `origin/Ys-bleeding-edge` at `1de131d837`. It replaces the 2026-11-26 audit (in git at
`fb040cf73e`). Read from the shipped files, the four game docs, the checklist and the Swordfish sessions' reports.
Nothing was run in Unity for this report.

States: **flown** = seen working by a person; **machine-verified** = compiled in Unity, its tests pass there and an
all-AI match ran; **built** = in the tree only; **missing**.

**Short answer.** In two days the Swordfish went from "built, mostly never run" to machine-verified in all four
games: each compiles in Unity, its tests pass there, and an all-AI match ran on every rung at real speed. The small
missing pieces are closed (sound slots, card art, gate tests, Riposte's held seats). What is left is almost all a
person's: nobody has flown the vessel or any of its games, so no loop step is signed (`STATUS.md` line 30 is still
`b b b` four times), and five decisions are open.

Most of this is on `Ys-bleeding-edge` only. PR #2403 took the work up to 2026-11-26 into `bleeding-edge`; the
2026-11-27 Unity runs, the sound slots, the Cleave targets and the offline boot fix are not there yet.

## 1. What changed since the first audit

| First audit's TODO | Now | Rests on |
|---|---|---|
| 1 Compile and run the tests | **done**: Spearline 33/33, Riposte 31/31, Palisade 18/18, Cleave 21/21, level-5 gates 3/3 | `fb8b67b09a`, `34e1b0cfb4`, `855cd26727`, `edc1a749f3` |
| 2 One all-AI match per rung at 1x | **done** in all four games (section 3) | same commits, `46c85ba2ed`, `0cb1aedaac` |
| 3 Decisions | **open** (section 5) | - |
| 4 Fly each ability and upgrade | **open** | - |
| 5 Fun cards | **open** | `loop.json` |
| 6 Fly I1-I4 | **open**; Palisade's score problem is gone, Cleave's targets are re-set, Spearline's ladder is still flat | `07ada7c6bf`, `1de131d837`, `c05031289c` |
| 7 Riposte AI on human seats it holds | **done**, compiled and seen armed on the host seat in the editor; a mid-match hand-over is not tried | `126073453e`, `RIPOSTE.md` 5 |
| 8 Re-judge Palisade, Cleave pace, watch the AIs | Palisade re-judged; Cleave re-targeted; **nobody has watched an AI** | `07ada7c6bf`, `a7a530d779`, `1de131d837` |
| 9 Sound slots | **done, empty**: six slots; not confirmed in the Inspector | `9900b53475` |
| 10 Bake Riposte's arena | **open** (Linux only) | `RIPOSTE.md` 5 |
| 11 Card art | **done**, all four re-rendered 2026-11-27 | `81fb470183`, `1a30c0aff0`, `b1d4d29754`, `f3da650f20` |
| 12 Level-5 gate tests | **done**, 3/3 pass in Unity | `447518919d`, `CLEAVE.md` |
| 13 Left-overs | **open** | - |

Also fixed on the way: the offline boot died after the data-init timeout, which stopped the smoke matches
(`23dd974a86`); the card art harness now runs on Windows (`b1d4d29754`).

## 2. Abilities, upgrades, HUD, sound

| Item | State | Rests on |
|---|---|---|
| Energize, Afterimage, Blade Reach, Quickdraw, Surge | built, not flown | `Assets/Resources/ElementalAbilityMaps/Swordfish.asset` |
| Sword Steal (Charge 5), Danger Afterimages (Mass 5), Shield Breaker (Space 5) | wired; a test fails if the gate is removed; 3/3 in Unity | `SwordfishLevelFiveGateTests.cs` |
| Flurry (Time 5) | wired; covered by `SwordfishQuickdrawTests` (not confirmed run in Unity) | `SwordfishShieldSwipeConfigSO.cs:142` |
| HUD, 14 icon parts, Surge icon, authored text | built, not looked at in play | `SwordfishHUDVariant.prefab` |
| Sound: energize, swipe, afterimage, Surge, shield break, steal | slots exist, **empty** by rule; listed in the ledger with targets | `9900b53475`, `sound_placeholders.json` |
| Sound: 24 combos, drift release | listed placeholders | same ledger |
| Engine sound, crystal hull fusion bakes | still the Rhino's | `Swordfish.prefab`, `SWORDFISH.md` |
| The vessel's own edit-mode tests (HUD, Quickdraw, afterimage, Surge ring, combos, bill pose) | not confirmed run in Unity | checklist lines 1086, 1106 |

The seven hand steps in `SWORDFISH.md` "In-editor verification" and the checklist's four Swordfish kit sections are
still open.

## 3. The four games

All four: registered, card seats exactly 4, card art current, compiled in Unity, tests pass in Unity.

| | Spearline (Time) | Riposte (Charge) | Palisade (Mass) | Cleave (Space) |
|---|---|---|---|---|
| Unity tests | 33/33 | 31/31 | 18/18 | 21/21 |
| All-AI match per rung at 1x, I1-I4 | 129.6 / 133.1 / 118.0 / 140.6 s | 84 / 139 / 48 / 187 s (Hard, 2v2) | 91 s each (the clock) | 165 / 154 / 110 / 94 s on targets 300 / 400 / 550 / 600 |
| Every match ended with a winner, no match error | yes | yes | yes | yes |
| Arena checked against its model | garden parts placed, none missing | 480 / 1,110 / 2,090 / 3,410 prisms, equal to the census | 11 arena tests | lances in `CleaveLadderTests` |
| Flown by a person | no | no | no | no |

What is still wrong or unknown, per game:

- **Spearline.** The ladder is flat for the AI and I3 is its fastest rung. Three garden changes were measured and
  none moved a rung by more than the spread: the sword cuts anything near the line and every cut is ramp fuel, so a
  pillar is fuel, not a cost (`c05031289c`). A steeper ladder needs Spearline's own corner profile or fewer seals at
  the low rungs; both wait for Yash. The I4 five-seal question is also still open.
- **Riposte.** No baked layout for the Lists (Linux-only tool), so they are laid live with a warning. Match length
  swings (48 to 187 s). Nobody watched a hull use a rail or a lane. 3v3 and three-domain matches are not judged. The
  duelist is hand-set.
- **Palisade.** Afterimage is 88-91% of what stands at the whistle on every rung, so the game does score the Mass
  ability (`PALISADE.md` 5, 7.1). The generator's model is wrong by about ten times on trail and is not corrected.
  Not known: whether the lanes and frames read from a pilot's eye.
- **Cleave.** I1 and I2 were re-targeted to 165 / 235 after the run above and **not re-played**. 2v2 or three teams
  is undecided. No UGS stats reporter and no end-game controller of its own, left out on purpose because of the merge.
- **Palisade and Cleave** are still due to merge into one Mass-Space game (Garrett, 2026-11-17).

## 4. AI and loop sign-offs

| Element | AI | State |
|---|---|---|
| Time | trained boost policy + coach | machine-verified on I1-I4 in Unity; not watched |
| Charge | `RiposteDuelist`, hand-set | machine-verified on I1-I4 in Unity (Hard); not watched |
| Mass | sword hand + lane runs | re-judged headless 48 of 48, played I1-I4 in Unity; not watched |
| Space | sword hand + stations | played I1-I4 in Unity; I1-I2 on the newest targets not re-played |

`loop.json` holds the same five "built" entries as before (Time 1 and 3, Charge 3, Mass 3, Space 3). No step is
"done", no fun card is answered, and steps 1 and 2 of Charge, Mass and Space still have no entry.

## 5. What is left, in order

| # | What | Done when | Editor | Who |
|---|---|---|---|---|
| 1 | Fly the vessel in the Toybox: each ability, each level-5 upgrade at level 5 | all eight seen working; `SWORDFISH.md` and checklist sections closed | yes | a person flies |
| 2 | Fly each game at one intensity and answer its fun card | four fun cards in `loop.json` | yes | a person flies |
| 3 | Decide: Spearline's ladder (own corner profile, or fewer seals low) and I4 seals (4 or 5) | written in `SPEARLINE.md` | no | Yash |
| 4 | Decide: Cleave 2v2 or three teams | `MaxDomainsAllowed` set | no | Yash |
| 5 | Decide: seats per mode (queued), Quickdraw in a race, when Palisade and Cleave merge | answered in `/approve` | no | Garrett |
| 6 | Re-play Cleave I1 and I2 on 165 / 235 | two matches near 90 s | yes | Yash's go |
| 7 | Fly I1-I4 of each game and sign step 2 | each rung harder than the last for a person | yes | a person flies |
| 8 | Watch each AI once and sign step 3 | four step-3 sign-offs | yes | a person watches |
| 9 | Bake Riposte's arena and run the clip audit | no live-lay warning | no (Linux) | anyone with Linux |
| 10 | Run the vessel's own edit-mode tests in Unity; look at the six sound slots in the Inspector | results in the checklist | yes | Yash's go |
| 11 | Get the 2026-11-27 work into `bleeding-edge` | a PR from `Ys-bleeding-edge` | no | Yash |
| 12 | Real sounds for the six slots and 25 placeholders | events in the FMOD bank | no | the sound person |
| 13 | Left-overs: own hull fusion bakes, own engine sound, toast copy read in play | closed or dropped | mixed | Garrett / Yash |

Items 1, 2, 7 and 8 are the real remaining work and only a person can do them. Items 6 and 10 are the only machine
runs left.

The six-vessel view is in [`SIX_VESSEL_MATRIX.md`](SIX_VESSEL_MATRIX.md).
