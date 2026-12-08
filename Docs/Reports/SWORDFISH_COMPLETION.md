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

## 6. The kit plan (2026-12-01)

Yash's account of 2026-12-01 (not confirmed by Garrett): every kit is Charge, Time, ONE Mass-Space game and, later, a
Party game; the repo's record is Yash's core game rule of 2026-12-02
([`PLAN.md`](../ArcadeRestructure/PLAN.md), "Yash's core game rule"). A core game teaches the vessel's ability for its element. The plan was sent to Yash in the session chat. Nothing is merged,
retired or renamed, and no ability changed. Read from code and assets; nothing was played.

**Time, Spearline.** The fun: slice for ramp fuel, wind up on a straight, stroke into a sealed pane at speed. The seals
make cutting the fast line, because a sealed ring counts only through a hole. Speed is not settled: the first lap takes
the AI about 50 s near the 125 u/s empty-tank cap, and it peaks near 500 of 840 u/s. Time already matters, through the
slice fuel (`SPEARLINE.md` 1, corrected). Before Regatta the AI must learn to keep the tank fed from slices, hold a
straight, read the armour and stroke once.

**Charge, Riposte.** A scored sword hit already silences the victim, so the Charge idea in that account is in the code. The game did not
teach it; now the text does. Still missing: a cue on the silenced hull (`RIPOSTE.md` 4a).

**Mass-Space (waits for a yes).** My read: a destroyer whose cuts leave walls. In Palisade about 90% of what stands is
afterimage, but the sword lays them only after a lit blade goes out (or in a Surge). Garrett decides.
- *Rule:* Brood Rush's (first to 3 broods), three teams, the volume books on the board. Its wave code is reused as it
  is (Caleb's area); if it would have to change, stop and report.
- *Place:* the nucleus starts full of neutral mass. `Cell.DominantDomain` counts Blue too, so no team should hold the
  claim until it outweighs the neutral mass: cut that down (Space) and let afterimages take the claim (Mass). **A
  guess, not run:** whether mass laid this way counts as neutral nucleus mass, and whether a match still ends in good
  time.
- *Keeps:* Palisade's picket lanes and frames as the way in; Cleave's cage and lances as the core; the sword hand both
  games trained. *Goes:* the 90 s clock, the prism target and both scoring rules.
- *Cards:* Palisade and Cleave stay until the new game is flown and approved, then both are deleted (`PLAN.md` ruling
  6). It needs a new mode id, at least 129 (128 is the Squirrel's Treeline), checked again before it is claimed.

**The ladder.** No card has its own starting levels, so all four use the standard table (`ElementLadder`):

| Rung | Starting levels | Team crystals | Fauna | Where the cards differ |
|---|---|---|---|---|
| I1 | rest | none | none | Riposte and Palisade also lay their own element crystals; Spearline's cells have fauna |
| I2 | 5 in the game's element | none | none | Spearline's cells have fauna |
| I3 | as I2 | 4 a team, 12 s regrow | none | Riposte's were mostly outside the heap (moved, below); Cleave places its own; Spearline's cells have fauna |
| I4 | as I2 | as I3 | the game's element | Spearline keeps the Thresher's species, with their element pinned |

**Omni crystals** (scene settings, four players): Spearline 5 on every rung; Riposte and Palisade 8 / 4 / 3 / 1; Cleave
1. *If level 5 were earned from omni crystals (an idea in Yash's account of 2026-12-01, not a ruling):* the I2 start would go, and the upgrades
would need another unlock, because today they latch on the element's level. The AIs would have to collect omni
crystals, and every game would need enough of them. That is a fleet-wide change: about a day for the rule, plus
placement and AI work per game (a guess).

**Party later (candidates):** a Surge chain, with omni crystals in lines that keep the ring of swords up; or
Swordfish-only sword ball (Astro League already lets the blade strike the ball).

**Build order.** Sizes are guesses.

| # | Piece | Size | State |
|---|---|---|---|
| 1 | Riposte: team crystals in the clearings, the strike explained, a match record. Spearline: a match record, the Time correction | small | on this branch; the crystal placement passes tests outside Unity; the controller changes have not been compiled |
| 2 | The Mass-Space game | large, about 3 sessions | waits for a yes |
| 3 | Spearline's own cells and corner profile | medium, needs judge runs | waits for Yash |
| 4 | The Party game | later | - |

Neither game's environment changed beyond where Riposte's I3 and I4 team crystals float. Spearline's course and cells
wait for Yash.

**Decisions.** Yash or Garrett: yes or no to the merge, and the new game's name. Garrett: is it a destroyer; should
Riposte's own crystals be Charge only and absent at I1; should a silenced hull show a cue. Yash: Spearline's cells and
corner profile. Section 5's open decisions still stand.

**Guesses:** creator or destroyer, the neutral core, 1.4 levels a strike, x2.75 fuel at Time 5, and every size. All
race and match times are the AI's, never a person's.

### Ready to fly, after a Unity compile and passing tests

| Game | Rung | What changed | What to measure |
|---|---|---|---|
| Riposte | I1, then I2 | the card, the hint and the struck toast; a match record line | is the toast understood; seconds to 6 strikes; silences and petals lost a hit |
| Riposte | I3, then I4 | team Charge crystals in the clearings (at I4 the fourth has no lane) | crystals taken against I2; does a struck pilot run to them |
| Spearline | I1-I4 | a match record line only; the race is unchanged | lap times (the first one above all), mean and top speed, seals opened on the first pass, closed passes |
| Palisade, Cleave | - | nothing | section 5 |
