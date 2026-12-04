# The Stoat: what is done, and what would make it one of the most attractive vessels (2026-12-01)

Asked by Yash: "let's inspect how much of stoat is done? and what more can be done to make it one of the most
attractive vessel". This is for planning, not a build order: the Stoat is not on the 2026-11-27 focus list. No game
code or assets were changed.

Measured on `origin/Ys-bleeding-edge` `bf594801f2`, against `origin/bleeding-edge` `3d70358531`. **The Stoat is the
same on both branches.** The only differences in its files are the network object ids in its three game scenes
(Slingshot, Shockfront, Fulmen; `2de2242710`). Nothing was opened or played in Unity. Marks: **done** means built and
its check passes, **partial**, **missing**, **unverified** means built but there is no record of it being played.

**In short:** the mechanics are built. Three things are unfinished: the design (Mass does nothing to the swing, and
Time 5 is empty), the presentation (old text and icons, stand-in sounds, weak feedback during the swing) and the
proof (no Stoat step is signed off as fun, and no hand test of today's kit is recorded).

## 1. How much is done

| Area | State | Evidence |
|---|---|---|
| Elemental loop, Time (Slingshot) | partial | `elemental_loop.py vessel Stoat`: fun, I1-I4 and AI are all "built", none "done". The I1-I4 sign-off is "pending his playtest" (Garrett, 2026-11-17) |
| Elemental loop, Charge (Shockfront) | partial | fun and I1-I4 built; AI todo |
| Elemental loop, Mass / Space (Fulmen) | partial | Space: fun and I1-I4 built, AI todo. Mass is excused (`loop.json` `no_game_ok`), so the game kit counts as complete |
| Mass-Space game | missing | Mass and Space become one game where fauna born under your claim score. Fulmen still scores burnt prisms. `Docs/ArcadeRestructure/PLAN.md` ruling 7: "Stoat later, after its rework" |
| Arenas | partial | The Broadside and Brood Rush cards list it. **It is not back on Regatta**: `ArcadeGameRegatta.asset` does not list it. `63a6f1e319` removed it "for now, because it will be reworked a lot" (Garrett, 2026-11-17) |
| Space: the swing (Catch Orbit) | done | `element_ability_table.py Stoat`: LT / RT, reach x1 to x1.4. Level 5 Accretion is wired (`StoatSlingExecutor.StepAccretion`) |
| Charge: Ripple | done | Reach x1 to x2. Level 5 Siphon is wired (`StoatRippleConfigSO.Siphons`). Each rival stripped counts as a scored hit |
| Mass: Heavy Launch | partial | **Mass does nothing to the swing.** Its only dial feeds the second push, which is off (`swingKickShare: 0`). The table tool calls it wired because the code still reads the dial. Level 5 Armoured Wake does work |
| Time: the warp (Timed Slingshot) | partial | Works, but **there is no level 5 upgrade** (Foresight was deleted 2026-11-21). The warp at level 10 is about **x3.4**: 1 + (3.125 - 1) x 1.15, before the 15% swing bonus. The ability map says x5.6 and `STOAT_DIPOLE.md` gives the boost as x5; both predate `0b98addad3` (2026-11-17), which set the boost to 3.125 |
| Omni crystal: Fulmen | unverified | Wired (`StoatImpactorDataContainer` to `FulmenByCrystalEffect`). `FulmenMathTests` passed 18 of 18 on 2026-11-20. Checklist hand tests 2-6 are still open. Overclock is parked |
| Old mechanics removed | done | No old slingshot or drawn line is left. Kept on purpose: `StoatPathfinderExecutor` (an old name, now only the warp), the dot material (the Angler uses it) and two unused network fields that wait for a protocol change |
| Hull, morphs, animation | unverified | `Stoat.fbx` (2026-10-18): 15 bones, four element morphs, 10,324 triangles, a bounding lope. `STOAT.md` 2.1 keeps the old placeholder "until it is accepted", and no acceptance is recorded. No model dossier. `build.py --check` could not run here (`bpy` is not installed). In `stoat_after.jpg` the tail segments look separated in the two turn poses; not checked in the game |
| Ability row (HUD) | partial | It has its own HUD. The Space, Charge and Time gauges are wired; the Mass gauge never moves |
| Ability icons | partial | They still picture the old orbit and repulsor (`STOAT_DIPOLE.md` D20). The 2026-11-07 set is marked not editor-verified |
| Class card and game card art | done | Class images exist, and Slingshot, Shockfront and Fulmen each have a card background. Whether the pictures match today's kit was not checked |
| Text players read | partial | **Three places describe deleted controls.** The class description has Mass mode and a "wormhole dipole"; Slingshot's card has a white hole to come out of; Shockfront's card and hint say "orbit, let go to sling" and speak of a pair. In the swing, letting go early *cuts the turn short*. The ability map also has the wrong warp number |
| Sounds | partial | All 6 slots play **listed placeholders**, and those 6 share 4 recycled events (`sound_placeholders.json`). Fulmen's bolt and the black hole have **no sound slot at all**: no `EventReference` in their code |
| Haptics and camera | partial | One haptic, when the swing starts (`StoatSlingExecutor`). None on the fling, or when the ripple hits. `VesselCameraFeel` has no swing or fling event |
| Phone controls | unverified | `TouchControlProfiles.asset`, vessel 15: buttons for LT and RT. **There is deliberately no Hold button** (Yash, 2026-11-02, in `author_touch_profiles.py`). `STOAT.md` 4a still describes a thumb-lift prototype, `MOBILE_VESSELS.md` still says there are no bindings, and the icons still show an orbit |
| AI, Slingshot | partial | It uses the swing. Its numbers (run1, `ad52fcc7a1`, 2026-11-17) are **older than today's flight**. Later that day the warp was cut (`0b98addad3`), and on 2026-11-19 the second push was turned off (`5a3e041341`). It presses to turn only for targets at least **154 degrees** off the nose, so most presses are for speed. The loop's note still credits the older 2026-11-08 training |
| AI, Shockfront and Fulmen | missing | No trained AI (loop step 3 is todo). Shockfront's AI hunts the nearest rival, and it flies the hull's own sling numbers |
| AI, Regatta | partial | It has a tuned copy and a race line, but the card does not seat it |
| Automated tests | partial | The session that asked for this audit reports Stoat 65/65 and BlackHole 40/40 EditMode tests passing. This audit did not rerun them, and the checklist still says the 2026-11-21 set was not run. Nothing tests Shockfront's rules; of the test files, only `EnumIntegrityTests` names it |
| Generator and studio checks | done | Run for this audit: `author_stoat_assets.py --check` OK; `studio_to_unity.py --check` Stoat 25 of 25 match; `colour_trace.py --check` OK |
| Hand tests | unverified | `swimlanes.py --lane stoat` lists 27 open hand tests. Most are for deleted versions. Five cover today's work: the swing and no drawn lines (2026-11-21), Shockfront and Fulmen (11-15), Fulmen's burn path (11-20), the omni crystal (10-29), and black holes and the ripple on phones (10-29, which needs checking against the 11-21 ripple) |
| Bug Ledger | unverified | A search of 7 collaborators' ledgers for Stoat, Fulmen and black hole issues found one open: `E-79952bd865`, a prefab import error. It was seen once, on 2026-10-13. The part it names now points to an object that exists in `Skimmer.prefab`, so it looks out of date. Only a clean import can close it |
| Swim lane | open | Nobody is in it; the owner is Yash. The board also says all three games are missing, which is wrong: the loop tool and `STATUS.md` list them. Ignore those three "build the game" items |

**A setting that does nothing.** `swingHorizon: 0.8` has no effect below 1, because `BlackHoleConfig.minHorizonRadius`
is 1 and `HorizonRadius` takes the larger value. So the hole's radius is 1.0 u. At `shadowSize` 2.6 its dark disc is
5.2 u across. That is about **24 px** on a 1080p screen when the hole is laid, about 170 u from the camera. This is
calculated from the config, assuming a 68 degree vertical view; it was not measured on screen. The shipped
look is Mobile (`BlackHoleConfig.look: 0`, every platform): a dark disc, a thin light ring and a faint halo, all on
one shape that always faces the camera (`BlackHoleGlow`). It does **not** bend the view or stretch the hull (Yash,
2026-10-29: "make sure we are not warping space"). Only the Charge ripple bends what you see (Yash, 2026-11-21). The swing can start
from 55 u away, and nothing shows that distance. That is the main readability problem now that no line is drawn.

## 2. Compared with the Squirrel, Sparrow and Dolphin

These three are ahead on the kit and arenas, but they are not finished either. The loop has one sign-off from a
person across all four vessels: fun for the Dolphin's Switchback (Garrett, 2026-11-13). The Squirrel and Sparrow are
also missing their Mass game.

| | Stoat | Squirrel / Sparrow / Dolphin |
|---|---|---|
| Elements with a working dial | **3 of 4** | 4 / 4 / 4 |
| Level 5 upgrades wired | **3 of 4** | 4 / 4 / 4 |
| Regatta | **off the card** | all on it |
| Entries in the placeholder sound ledger | **6** | 1 / 0 / 0 (having no entry does not prove a sound is finished) |
| Ability sounds set on the prefab, besides the engine | none (its 6 are in its configs) | Squirrel: drift, skim, boost. Dolphin: drift loop, trigger off. Sparrow: none on its prefab; its other assets were not checked |
| Model dossier | **none** | all three |
| Trained AI | Time only, on older flight numbers | Time for all three; the Dolphin also has its Space game, Rampage |

What the Stoat has and they don't: a black hole it lays and swings round, a turn you aim with the stick, a ripple that
visibly bends space, and chain lightning. Nothing here needs a new gimmick. The improvements make these easier to
see, feel and hear.

## 3. Ranked improvements

**#1 is done (2026-12-01).** The class description, the Slingshot and Shockfront cards, Shockfront's hint, the ability
map's warp number, and a line this audit had missed (Slingshot's intro tagline, "Your poles do the steering") now
describe the swing, with their generators. Not read in the game yet. Section 1 is the audit as it was measured, before
that fix.

All of these follow the LOCKED rules. No line or ring comes back. Cues are light and shape on objects in the 3D world,
and colours come from the colour set. The ripple stays colourless. Kit changes are made on the vessel for every mode.
No effect or prism is cut for speed. Sizes are estimates.

| # | Improvement | What the player sees or feels | Size | Where | Whose area |
|---|---|---|---|---|---|
| 1 | **Correct the text.** Rewrite the class description, the Slingshot and Shockfront cards, Shockfront's hint and the warp number | The game teaches the controls it has: press, pass beside the hole, pick the exit with the stick | small | `/vessel`, `/arcadegame`; change the generators with the assets | Yash; Garrett (Shockfront), Shombith (generators) |
| 2 | **Make the hole show the swing.** Its ring of light brightens as you come within reach and peaks when the swing starts. The light then falls inward just before the ripple. **The view is not bent**, as Yash decided on 2026-10-29. The light must read as 3D: today's hole is one shape that always faces the camera, so check it against the rule that nothing in the world looks flat. Choose its size on purpose: 0.8 does nothing, and the minimum of 1 is shared | You can see when it will catch you, with no line drawn | medium | `/world-look`, `/vessel`; `BlackHoleGlow`, the look every platform uses | Yash; Garrett (the black hole system, shared with other vessels). Change only the Stoat's holes |
| 3 | **Make the swing physical.** The spine curls toward the hole, the tail whips out at the fling, and the engines grow with the warp. Add a camera push, a pulse through the turn, a kick at the fling and a tap when a ripple hits. First check the tail gaps. Today the body follows its lope and the stick, but not the swing's stages (its stretch near black holes is off in the Mobile look, and stays off). `VesselJet` does not react to speed | The turn builds, then snaps free. Rivals can see it too | medium | `/vessel`; `/vessel-model` if the tail gaps are real; `StoatAnimation`, `VesselJet`, `VesselCameraFeel`. Respect the camera-shake setting. For rivals to see the swing, its state must reach other players: today only the machine flying the Stoat knows it | Yash; shared jets, camera and multiplayer code (run `who_works_where.py` first) |
| 4 | **Finish Mass and Time 5.** Proposals only. **Mass: a heavier hole.** Mass scales its pull on prisms (`poleGM`), never on vessels, which also feeds Accretion. **Time 5: Chain.** A new swing started while the last one's speed is fading keeps that speed instead of losing it. The speed must not stack | Mass makes a hole that visibly swallows more. Good pilots link swings into a flowing run | medium | `/vessel`, `/element-ability-table`; test speed and frame time. A bigger pull moves more prisms, so measure it, and don't add a cap to pay for it | **Yash decides**; Garrett (fleet element rules, Regatta balance) |
| 5 | **Give it its own sound.** Replace the 6 placeholders. Add empty slots for the hole's hum, its collapse and Fulmen's thunder. Let the swing sound rise as the turn completes | You hear the turn build, the release and the thunder without looking at the HUD | medium, plus audio work | `/sound-brief`, `/vessel`; the ledger | Yash; Garrett (ledger); whoever makes the audio. The Meerkat also uses Fulmen |
| 6 | **Redraw the icons for the swing.** The four ability cards and both phone buttons: hole beside you, the turn, the exit. Remove the Foresight part, and show #4's Mass and Time ideas once decided | The icons teach today's controls | small to medium | `/ability-icon`, `touch_glyph_art.py`; do it after #4 | Yash; Garrett (icon kit and touch controls) |
| 7 | **Train the AIs on today's flight.** Slingshot first, then Shockfront and Fulmen, on I1-I4. Review the 154 degree threshold: should the AI swing round corners where a person would? | Rivals show off the swing and race you fairly | large | `/vessel-ai`, `/elemental-loop`; plan step `time-arcade` for Slingshot, and look up the others in `ai_plan.json`. **Compute is paused**, so nothing is queued. Do it after #4 | Yash; Garrett (AI plan), Shombith (the pause) |
| 8 | **Finish its games.** Playtest Slingshot and Shockfront on I1-I4. Turn Fulmen into the Mass-Space game, keeping the lightning forest. Then ask for its Regatta place back, with balance results | Three games that each show off a different strength, and a place in the main race | large | `/elemental-loop`, `/arcadegame`, `/arenagame`, `/regatta-balance` | Garrett (Mass-Space, Regatta), Yash |

## 4. Start with these three

1. **#1, correct the text.** It is the smallest job, and today the game teaches new players the wrong controls. Do the
   five current hand tests in the same visit, and record what passes. Close the tests for deleted versions separately.
2. **#2, make the hole show the swing.** Nothing marks the 55 u reach since the line went, so this should help most.
   Try it on the Stoat's holes only, and judge it in real play on desktop and phone.
3. **#3, make the swing physical.** Start with what the pilot sees and feels on their own screen. Showing rivals the
   swing's stages is a separate multiplayer step.

Meanwhile, Yash can decide #4. It is the largest gap in the design, and #6 and #7 should wait for it so that work is
not done twice.

## 5. How this was checked

- **Run:** `elemental_loop.py vessel` (Stoat, Squirrel, Sparrow, Dolphin), `element_ability_table.py`,
  `swimlanes.py --lane stoat --no-github`, the generator and studio checks in the table, `approvals.py check` on this
  file (no collision), git history, and a search of the seven `origin/bugledger/*` branches.
- **Not run:** Unity, any EditMode test, play on a desktop or phone, sound playback, the Blender model check, and
  frame-rate measurements. The studio check as a whole has one drift, on the Shrike; the Stoat has none. The Bug
  Ledger search was by name, so an issue that does not name the Stoat, Fulmen or black holes would not appear.
- **Where the files disagree:** this report follows the shipped assets and code, not the older docs. `STOAT_DIPOLE.md`
  is also wrong about the AI configs. It names a Warpline copy that was deleted on 2026-11-23, and says the Regatta
  copy carries the same swing rows. Neither AI copy has the rows for the hole and the turn. This does not change how
  the AI's swing turns: that code reads the hull's own config, and the one missing AI row has the same value (8) as
  its default.
