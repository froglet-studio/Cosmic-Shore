# The Dolphin's arcade kit: three core games now, a Party game later

2026-12-01. In Yash's account of that day (not confirmed by Garrett), every vessel's kit is **Charge, Time and one
Mass-Space game** first, a **Party game** later. The repo's record is Yash's core game rule of 2026-12-02
([`PLAN.md`](../ArcadeRestructure/PLAN.md), "Yash's core game rule"). A core game teaches the vessel's ability for its element; a Party game teaches nothing.
This page is the plan for the Dolphin, what was read to make it, what was built without waiting, and what waits for an
answer. The Dolphin's Time ladder is [`DOLPHIN_TIME_LADDER.md`](DOLPHIN_TIME_LADDER.md).

| Core game | Card today | Verdict |
|---|---|---|
| Time | Switchback (45) | Keep. The course suits the sling; four things work against it (section 1). Two are changed here, not yet compiled. |
| Charge | The Bends (42) | Keep. A bend does stop the victim's blast for 4.8 s, but nothing in the game says so (section 2). |
| Mass-Space | Rampage (2), Space only | Rebuild on Brood Rush's rule as the restructure's pilot (section 3). Needs a yes. |
| Party | none | Later. Candidate: today's Rampage rule, the 2,000-prism derby (section 5). |

## 1. Time: Switchback

The aim, from Yash's account of 2026-12-01 (not confirmed by Garrett): the Dolphin slingshots by drifting, so the
targets must sit where drifting is fun and carries it faster.

### What the sling is, from the shipped numbers

`py Tools/Build/dolphin_sling_model.py` reads the Dolphin's assets and Switchback's course tables and prints this. It
is a perfect pilot on paper with no prism hits: a reading of the geometry, not a lap time.

- A drift freezes the course and the speed it began at; the nose turns free at 165 deg/s; the bank fills.
- A release snaps the course to the nose and spends the bank: cruise 68 u/s, **peak 781 u/s** off a full bank
  (`maxBoostMultiplier` 3.3885, squared at the top of a discharge), drained in 2.5 s.
- Drift again at the top of the discharge and that speed is kept for the whole next drift. Yash did so on 19 of his 21
  re-drifts in his one recorded race and drifted 83 % of it. So the fast line is **one slide per leg, ring to ring,
  with the corner turned by the nose and taken at the ring.**

| Rung | Start | Bank fills in | Legs | The chain settles at | A leg lasts | Nose can swing | One sling carries | Aim: ring / door eye / bore |
|---|---|---|---|---|---|---|---|---|
| I1 | Time 0 | 2.64 s | 420-620 u | 361 u/s | 1.44 s | 238 deg | 353 u | 7.9 / 2.0 / 3.3 deg |
| I2 | Time 5 | 1.76 s | 400-650 u | 452 u/s | 1.16 s | 192 deg | 518 u | 5.2 / 2.0 / 2.8 deg |
| I3 | Time 5 | 1.76 s | 460-720 u | 482 u/s | 1.22 s | 202 deg | 577 u | 3.1 / 1.7 / 2.1 deg |
| I4 | Time 5 | 1.76 s | 360-520 u | 410 u/s | 1.07 s | 177 deg | 440 u | 2.6 / 2.3 / none |

"Aim" is how far off the release may be and still pass the thing one leg away. A slide cannot be steered.

### Where gates and targets should stand

1. **A ring at every corner**, so the turn is a release at a ring. The course already does this: it is a chain of
   straight legs and the heading only changes at a gate.
2. **A ring faces the line you slide in on.** A hairpin ring already does. Every other ring faced the middle of its own
   corner, twisted by up to 25 / 30 / 40 deg more (I2 / I3 / I4), so the ring a sling is aimed at stood up to 50-60
   deg side-on and showed about half its mouth.
3. **A long leg into a hairpin and a long leg out.** Measured: the leg out already holds 94 % of the sling a pilot
   arrives with, so the legs are long enough. Nothing to change.
4. **The target on the sling line.** A target a pilot must steer to mid-leg ends the slide, and the bank with it. A
   target on the line out of a hairpin is taken by the pilot who drifted the hairpin and released on the next ring.

### What in the course works against the sling

| # | What | Number | Status |
|---|---|---|---|
| 1 | The ring after a hairpin stands side-on to the sling | up to 47 / 55 / 60 deg off the line at I2 / I3 / I4 | **changed here, unchecked** (section 1.1) |
| 2 | I3 and I4's team Time crystals stand 1.5-3 ring radii BESIDE a random ring: a detour, and a slide cannot detour | 48-96 u off the line at I3 | **changed here, unchecked** (section 1.1) |
| 3 | Behind every blocked ring hangs a door with the same 18 u eye at every rung, in danger bars | the ring asks 7.9 deg at I1, its door 2.0 deg | open: the door is Breakwater's builder (the Sparrow's game) |
| 4 | The key stands mid-leg and its blast goes down the nose, so the nose must stay on the leg until the key | the nose is not round by the ring on 53 % of I2 hairpins, 22 % at I3, 95 % at I4 (overrun 44 / 16 / 53 u, where the door hangs) | open: a "corner key" needs a playtest |
| 5 | The offline simulator and the course tests still fly a 347 u/s Dolphin | `Sim.cs` `MaxM` 2.259 and rest fill x1; the game is 3.3885 and x1.375 since 2026-11-17 and 11-19 | open: every AI band in SWITCHBACK.md was fitted to the old hull |

Number 5 matters for every time in the ladder doc: at 781 u/s the Dolphin's turning circle without a drift is 407 u,
so no corner on any rung can be taken at full boost by steering. The drift is the only way to carry speed. That is
what the aim above asks for, and no test says so (`EveryCornerClearsTheDolphinsTurningCircleAtBoost` checks 180.7 u).

### 1.1 Built on this branch (no decision needed) - NOT compiled, tested or flown

- **The ring after a hairpin faces the line you arrive on** (`SwitchbackCourseSettings.SlingRingFacesArrival`, on for
  Switchback I2-I4). Gate positions are unchanged, so every seed keeps its course; only those rings turn, and the door
  behind one turns with it. Scarab Rally sets its own course settings and is unchanged.
- **I3 and I4's team Time crystals stand on the sling line** (`SwitchbackSling.CrystalPoints`): four a team as the
  ladder says, each on the line from a hairpin ring to the next thing the pilot flies at (the leg's first key, or its
  ring), the teams in a row along it (40, 60 and 80 % of the way), all teams at the same four
  hairpins, and the order of the row turns at each one so no team is always nearest. A Time crystal makes the next drift bank faster, so the pilot who slings the
  hairpin is paid in the Dolphin's own Time ability.

Numbers and what to measure in a flight: section 6.

### What the AI must learn here before Regatta

Today's Dolphin AI does not sling. Its nose follows its command late (1.5-6 /s by level), so a drift-carve was measured
slower for it (SWITCHBACK.md "Step 4") and it flies the plain gate steering with a learned charge drive.

1. **Hold the drift down a leg and release on the next ring**: the release aim inside the mouth (5 deg at I2, 3 at I3).
2. **Re-drift at the top of the discharge** (`ChargeBoostAIPolicySO` already has the rule).
3. **Bank against leg length**: a short leg banks less; when to ride a discharge out instead.
4. **Drop a slide** when a prism is on the line, and what a hit costs (half the bank).

Step 1 needs the simulator on the shipped numbers first (number 5 above). The elemental loop's order then holds
([`PLAYBOOK.md`](PLAYBOOK.md)): Switchback fun, the AI moves well in it, the AI is brought to Regatta.

### The standard ladder on Switchback

| Rung | Ladder says | Switchback today |
|---|---|---|
| I1 | nothing | Time 0. 6 key crystals a course (one a blocked gate, every third gate). No omni field: the keys replace it. |
| I2 | level 5 in the game's element | Time 5 (the card authors no table, so the default applies). 8 keys. Hairpins begin. |
| I3 | team crystals, 4 a team, regrow 12 s | 4 Time crystals a team (`ladderCrystalsPerTeam` 4, regrow 12 s); 17 keys. Now on the sling lines. |
| I4 | fauna of the element in the cell's colour | Time fauna from `ElementLadderFauna` (the cell applies it to any one-element card); 26-29 keys, the gauntlet. |

Departures: keys are neutral crystals any team may take, on every rung (the ladder has no crystals before I3); the
Dolphin also seeds an omni crystal every 15 s on every rung (its Mass ability, no mode gate).

## 2. Charge: The Bends

The Charge idea in Yash's account of 2026-12-01 (not confirmed by Garrett; `PLAN.md` lists Charge as still open): a
Charge hit takes away the victim's Charge and Space abilities for a moment, which on the Dolphin stops its blast
(Space-Charge).

**Does a Charge hit stop the victim's blast for a moment? Yes, as silence.** A bend is a `CombatHitClass.Debuff` hit
worth 12 points, admitted through `CombatHitDrain.TryAdmit`, which calls `VesselSilence.OnHitAdmitted`: 12 / 10 x 4
elements x 1 s a petal = **4.8 s**, capped at 8 s for stacked hits (`VesselSilenceConfig.asset`). While silenced the
victim's blast still fires, and nothing it touches is harmed: `Prism.Damage` deflects it and `TryAdmit` refuses its
hit, so it can neither bend back nor clear a prism (SILENCE.md sections 1 to 3, Garrett 2026-10-20: "We want vessels to
still use their abilities, but those abilities can not harm").

**Is that what the game teaches? Not yet.** The Bends was written in August, before silence, and nothing in it knows:

| # | Missing | Where |
|---|---|---|
| 1 | The card says a hit "strips every element" and "four seconds of being worse". It does not say the bent pilot's blast is dead | `ArcadeGameBends.asset` (**changed here, unchecked**, section 2.1) |
| 2 | The pilot who lands a bend gets no sign that the rival is silenced. Only the victim's own screen shows it | SILENCE.md section 5: "a rival's or an AI's silence changes nothing on your screen" |
| 3 | A silenced Dolphin that flies into a crystal still spends the crystal and its whole banked energy on a blast that does nothing | `VesselExplosionByCrystalEffectSO.Execute` reads no silence. By the 2026-10-20 ruling this is intended; it is harsh on a hull whose only weapon costs a crystal |
| 4 | Echo Sight (the Dolphin's Charge ability) lights targets for a silenced pilot as if the blast would work | `EchoSightActionExecutor` reads no silence |
| 5 | The AI does not know either: a silenced AI still races for the crystal, and no AI presses a silenced rival | **changed 2026-12-27**: the aim provider reads `VesselSilence` (a silenced AI stops aiming at pilots; a silenced rival is preferred by `aiAimSilencedFocus` 2). A silenced AI still flies to crystals. BENDS.md "the AI reads silence" |

Number 4 and number 3 are changes to what an ability does: the vessel's, and Garrett's to rule (decision 2).
Number 5 is the AI's skill, not the vessel: next piece (size S-M).

**What The Bends teaches on each rung, on the standard ladder:**

| Rung | Ladder | The Bends today (Rampage's four cell configs, read-only) |
|---|---|---|
| I1 | nothing | Charge 0: no Pilot Echo. Omni crystals 2 a player. Forest x5, wildlife x1. |
| I2 | Charge 5 | Pilot Echo: the sight lights the pilots the next blast will catch. This is the rung that teaches the Charge ability. Crystals 1 a player. Forest x3.67, wildlife x2. |
| I3 | + 4 team Charge crystals a team, regrow 12 s | scattered through the cell (the platform default). Crystals players - 1. Forest x2.33, wildlife x3. |
| I4 | + Charge fauna | plus Rampage's own wildlife x4 (24 tadpoles, 8 sharks). ONE crystal for the lobby. Forest x1. |

Departures: the arena is Rampage's, so three things move that the ladder does not name (forest size, crystal count,
wildlife on every rung, not only I4). The crystal count is the one that matters here: at I4 one crystal for nine
pilots means one blast in the whole arena at a time.

### 2.1 Built on this branch

The card's description now says what a bend does to the rival's blast. Text only, on the card asset.

### 2.2 The AI for The Bends: what it takes to train it, in order (2026-12-31)

The board says step 3 is to do. No AI match of this game has been recorded in the real game, and none has been flown by
the judge. **The 2026-12-27 version of this list said the headless game does not boot. That no longer holds**: it boots on
a 16 GB cloud machine (row 3), and Undertow, the same shape of game, was trained that way. On 2026-12-31 rows 2, 3 and
4 reached `Ys-work`. Worked out by reading; no match of The Bends was run.

| # | Step | State | Whose |
|---|---|---|---|
| 1 | A person flies I2, then I1, I3 and I4, and answers the Fun Cards (steps 1 and 2 come before 3) | open | Yash |
| 2 | The AI's numbers in an asset a search can set (`BendsSettings.asset`, BENDS.md) | on `Ys-work` since 2026-12-31 (`3f9a4c2894`); reference compile and `BendsSettingsTests` 7 of 7 outside Unity in the session that merged it; NOT opened or played in Unity | done |
| 3 | The headless game boots: three .NET memory settings (`PLAYER_HEAP_ENV`, `Tools/Compute/evaluators/regatta_judge.py`) | on `Ys-work`; about 10 GB and 150 s to the menu, so one match at a time on 16 GB (Bullrush also needed a 12 GB swap file for 300 s matches) | done |
| 4 | A judge for any combat-point game (`charge_judge.py`, `charge_ai_search.py`; `"combat": true` in `RaceJudge.cs`, Shombith's engine) | on `Ys-work`; has flown Undertow, Bullrush and others | done |
| 5 | One line in `charge_judge.py`: `"Bends": ("Dolphin", G + "BendsSettings.asset")`, so the search finds the four genes | written on `claude/project-thread-gui37w`, no match flown on it; not on `Ys-work` | Yash's yes to merge |
| 6 | Baseline on I1-I4, then `charge_ai_search.py run`, `confirm` on fresh seeds, `write`, all with `--game Bends` | waits for Yash's yes to start, best after row 1 | a session on its own 16 GB cloud machine with .NET 10 |
| 7 | One hand comparison the search cannot make: the drift boost is off for the AI here (`DolphinAIBoostPolicy.disabledInModes` holds 42). Taking Rampage off that list, with more throttle, made its AI faster and raised its volume score 6-15 % | waits for 5 | a session |

Four genes: how often the AI picks a rival, its extra lead, its range, and how much it prefers a silenced rival. **Try
the extra lead first** (`aiInterceptLeadSeconds`, 0.35 s here): Undertow's confirmed winner is a longer lead (0.6 to
1.8 s) with a longer dash range, 17.20 against 6.77 on fresh seeds. That is a different hull and weapon, so it says where
to look, not what to write. The settings may also not be the lever, as in Bullrush, Shockfront and Corona: fly the
baseline first and stop there if the AI barely bends anyone. A match is a race to 3 bends, so each one says little: use
more seeds than the other Charge games.

## 3. Mass-Space: one game

**Creator or destroyer? Destroyer.** Echo Obliteration (Space) removes volume. Crystal Seeding (Mass) makes crystals,
which are ammunition, not volume: the Dolphin's Mass ability feeds its Space ability. On the volume books
(`VolumeLedger`) its score is nearly all VD. In Yash's account of 2026-12-01 (not confirmed by Garrett) it is the example of a kit with no real mass-making.

**The one game: Rampage rebuilt on Brood Rush's rule**, as `Docs/ArcadeRestructure/PLAN.md` rulings 2, 7 and 10 name
it (the Dolphin is the pilot vessel): three teams, a brood every 30 s hatches in the colour that holds the nucleus, the
first team to 3 broods wins, scored on the volume books.

- **How a destroyer holds a nucleus.** Brood Rush's claim is the volume of each colour inside the nucleus (trail and
  flora, `Cell.DominantDomain`). Brood Rush's own cell has no flora, so the claim is trail. The Dolphin's cell is
  Rampage's forest, which already seeds in all three colours: let it grow into the nucleus, and a team holds the
  nucleus by blasting the other two colours out of it. Nobody plants; everybody prunes. The forest regrows, so the
  claim has to be kept.
- **The two abilities and their level 5s then mean something.** Space 5, Clean Blast, spares your own colour: the
  blast that prunes rivals without touching your claim. Mass 5, Claimed Seed, makes your seeded crystals yours alone:
  ammunition near the nucleus that a rival cannot fire.
- **Reuse.** `BroodRushController`'s wave scoring, `BroodRushWaveTurnMonitor`, `BroodRushScoringRuleSO` and the volume
  books as they are (Caleb claimed that code on 2026-11-26: reuse only; stop and report if it needs a change). New:
  a scene from Rampage's, four cell configs from Rampage's with the nucleus zone planted, the card, a generator. The
  Rampage AI was trained on the volume books on 2026-11-21 and carries.

| Rung | Ladder for a two-element game | Proposed |
|---|---|---|
| I1 | nothing | Mass 0, Space 0: the blast eats your own colour too, and seeds are anyone's. Forest x5, crystals 2 a player. |
| I2 | Mass 5 and Space 5 (`ElementLadder.LevelFiveIn` takes two elements) | Clean Blast and Claimed Seed. |
| I3 | team crystals | **gap in the platform**: `ElementLadderCrystals` lays nothing for a two-element game. Every vessel's Mass-Space game needs this answered once. |
| I4 | ruling 8: the brood hatches as fierce Mass and Space creatures that graze the exterior and hunt | as ruled. |

**The Rampage card.** Recommended: the card keeps its name, id 2 and scene and takes the brood rule, so nothing is
retired and the trained AI, the forest and the four configs carry. Its present rule, first domain to smash 2,000 rival
prisms, is then the Party candidate (section 5). The other way is a new card and Rampage deleted (ruling 6: retired
cards are deleted, not parked). **Not built: this is decision 1.**

### 3.1 Decision 1, checked against today's code (2026-12-27)

**What Rampage scores now.** The first team to smash 2,000 / 1,700 / 1,300 / 1,000 prisms (I1-I4) that are not its own
colour. Plants count, and so does rival trail.

**What Brood Rush's rule would change for a player.**

| | Now | On the brood rule |
|---|---|---|
| Win | first team to the prism target | first team to 3 broods |
| Where the match is | the forest, all over the cell | the centre |
| Breaking plants | the score | charges the blast, scores nothing |
| Your own trail | worth nothing | laid in the centre, it holds the centre for your team |
| The blast | aim out, at the thickest plants | aim in, at a rival team's trail |
| Clock | none | every 30 s the team holding the centre scores |

**Garrett has already ruled most of it** (`PLAN.md`): one Mass-Space game a vessel on Brood Rush's rule (row 2), the
Dolphin as pilot (row 7), and on 2026-12-09 that only team mass inside the nucleus counts. What is open is whether
Rampage's own card becomes that game, and when.

**What this section 3 gets wrong today.** It lets the forest grow into the nucleus and be pruned. `Flora.ResolvePlantRadius`
plants nothing inside a nucleus that is a control zone, and flora is not on the volume books, so pruning it would pay no
pilot. Leave the forest outside, as fuel, and let trail hold the centre, as in Brood Rush.

**What has to be built.**

| Piece | Size | Note |
|---|---|---|
| Scene: Brood Rush's controller, monitor and rule in place of Rampage's | S | reuse as they are (Caleb's code) |
| Four cell configs: full waves, one creature kind instead of tadpoles and sharks | S | Rampage's cells are shared by The Bends and others, so these are new copies |
| The wave clock beside a forest | S-M | **the real blocker.** The four-intensity clock (`UseScoredWaveClock`) refuses a profile that has plants, because the restart at GO plants the first batch again. It needs a restart of the creature clock alone: shared ecology code, Garrett's area |
| Card, toasts, preview, generator, tests | M | from the unmerged prototype (PR #2653), which has the rule on one intensity and no forest |
| The AI | M, then training | it flies to crystals and aims at plants; it must lay trail in the centre and aim at rivals' trail. Blocked with the rest (section 2.2, row 3) |

About 2 to 3 sessions, as section 7 says, without the AI's training.

**Recommended: yes.** Rampage keeps its card and takes the brood rule; today's rule is kept as the Party candidate
(section 5). The cost is that smashing the forest, the loudest thing the Dolphin does, stops being the score. So fly
Rampage I2 first: if it is the most fun of the three as it stands, keep it as the Party game from day one and give the
brood game its own card.

## 4. Omni crystals, and level 5 earned instead of given

An idea in Yash's account of 2026-12-01, not a ruling and not confirmed by Garrett: level 5 might be earned by
collecting omni crystals.

Where omni crystals are today in the Dolphin's games:

| Game | Omni crystals |
|---|---|
| Switchback | the key crystals (neutral, 6 / 8 / 17 / 26-29 a course) and the Dolphin's own seeds, one every 15 s, up to 8 live |
| The Bends, Rampage | the arena's contested crystals in the nucleus: 2 a player / 1 a player / players - 1 / exactly 1, plus the seeds |

On the Dolphin an omni crystal fires the blast ("triggers its blast" is its omni ability), and the Dolphin makes its
own. So "collect omni crystals to reach 5" would arrive in about 75 s at rest from its own seeds alone, sooner in
Switchback where a key is taken every blocked gate, and almost never at The Bends I4 where there is one crystal.

What it would take:

- A platform rule in `ElementLadder`: from I2 a hull starts at rest and each omni crystal raises the game's element one
  level, to 5. Size M. It replaces `AppendDefaultStartingElements`' I2-I4 rows.
- A count the player can see on the HUD's element bar. Size S.
- Every AI trained at level 5 from the start (Switchback's I2-I4 drives, Rampage's) is re-fitted, and every ladder
  bar in `rung_bars.json` moves. Size L, fleet-wide, and Compute is paused.
- Per game, enough omni crystals that level 5 arrives in the first third of a match. For the Dolphin that means a
  crystal floor at The Bends I4.

Nothing built. It changes every vessel's ladder, so it is Garrett's.

## 5. A Party game later

Candidate: **today's Rampage, as it is**: Dolphins only, first domain to smash 2,000 prisms. It is already fun, it
teaches no element once the brood game owns Mass-Space, and its exception is easy to say on the card
(`PARTY RULES: ...`). A second candidate if that reads too close to the core game: a **crystal chain**, a cell with
strings of crystals, which breaks the HyperSea's one-crystal rule the way Scurry does, each crystal firing the cone
into the next.

## 6. The numbers behind what was built, and what to measure

Measured outside Unity on this machine: the shipped C# through `Tools/Build/switchback_sim_harness/run.sh` (the layout,
planner and course tests; the AI raced by the offline simulator). The simulator flies the old 347 u/s Dolphin (number 5
in section 1), so its seconds can only compare two courses run the same way; they are not lap times.

**What has run, and what has not (2026-12-01).** The ring change, the crystal placement and their three new tests have
never been compiled. Two runs were made before those changes were written, without the machine slot this session was
told to ask for. The sync session was told, and nothing more is run until it gives a slot. It found no other measured
run at the same time (22:39:20 to 22:40:58), but it can only see runs that left files. Peak memory was not recorded,
and the 59 s run time is not a benchmark.

**These are earlier results, not a matched "before".** No copy or hash of the source was kept when they ran. The code is
believed to be `f79b9988c4` plus a path fix in the harness's `run.sh`, from file times, the order of edits and the git
diff. A before-and-after claim needs `f79b9988c4` and this branch each run in a slot, with the same seeds, settings and
machine, and the source hashes of both recorded.

- Earlier result: 148 Switchback tests passed, 0 failed (59 s).
- Earlier result: the AI simulator, 12 courses a cell (seeds 45501-45504 and 1-8), 26 gates. All 96 races finished.

| Rung | Medium median s (misses) | Legendary median s (misses) |
|---|---|---|
| I1 | 82.9 (5) | 60.4 (1) |
| I2 | 120.2 (6) | 100.7 (2) |
| I3 | 120.0 (6) | 102.3 (0) |
| I4 | 164.9 (4) | 148.3 (0) |

The full command, for both runs of that pair: `run.sh eval i=1,2,3,4 level=2,4 nseeds=12`. The first simulation in a
slot is 3 races (`i=2 level=2 seeds=45501,45502,45503`), with time, peak memory and lowest free commit recorded. I1 has
no hairpin, so its two runs should match; if they do not, something besides the rings changed. At I2-I4 watch the misses: a ring turned to face the sling is turned away from the leg after it, and a door
turns with its ring, so some blocked gates may gain or lose their door. The simulator lays no team crystals.

`dolphin_sling_model.py` ran once, at a time that was not recorded: one Python process doing paper arithmetic. It reads
the course tables, which these changes do not touch.

| Measure in a flight | Paper number to compare |
|---|---|
| Speed held from ring to ring on clean slings (I2 / I3 / I4) | 452 / 482 / 410 u/s |
| Top speed off a full bank | 781 u/s |
| Share of hairpins where the ring after it is threaded on the first try | none yet; write it down |
| Team Time crystals taken a race at I3, and how many without leaving the slide | none yet; 4 a team stand on the line |
| Finish time a rung, human and each AI | the table above is the old 347 u/s model, not a target |

## 7. Build order

| # | Piece | Size | Waits for |
|---|---|---|---|
| 1 | Switchback: rings face the sling, Time crystals on the sling line | S | written here, unchecked |
| 2 | The Bends: the card says it; then the AI reads silence | S, then S-M | both written (AI 2026-12-27), not flown in Unity |
| 3 | Simulator and course tests on the shipped Dolphin (781 u/s, x1.375), bands re-read | M | nothing; do before any AI work |
| 4 | Switchback AI learns the sling (hold, release aim, re-drift), then Regatta | L | 3, and Compute or a hand run |
| 5 | Mass-Space: Rampage on the brood rule, four rungs, generator, tests | L (2-3 sessions) | decision 1 |
| 6 | Switchback's door eye by rung, and a corner key | M | a flight on piece 1 first |
| 7 | Party game | S if it is today's Rampage rule | 5 |

## 8. What is a guess

- The 8 deg twist left on a ring after a hairpin, and the 40-80 % stretch the crystals stand on: picked, not tuned.
- That a person flies one slide a leg. It rests on one recorded race of Yash's and on the code.
- Every number in section 1's table: a perfect pilot, no hits, no camera. The aim angles are geometry and should hold.
- That a forest grown into the nucleus gives a readable claim. Brood Rush kept flora out of its nucleus because
  "center-planted flora would randomize the nucleus claim"; here the randomness is the starting position and the
  pruning is the game. It needs one play to know.
- That a silenced pilot wasting a crystal is wanted (decision 2).

## 9. Decisions

1. **Yash or Garrett: Rampage's card takes the brood rule** (keeps its name, id 2, scene and AI), and its 2,000-prism
   rule waits as the Party candidate. Yes, or a new card with Rampage deleted?
2. **Garrett: a silenced Dolphin and its crystal.** Today the blast fires, harms nothing, and the crystal and banked
   energy are spent; Echo Sight still lights targets. Keep it (the fleet rule, and I recommend it, with the sight
   showing nothing while silenced), or should a silenced Dolphin's crystal not fire and stay for later?
