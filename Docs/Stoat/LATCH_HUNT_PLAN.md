# The Stoat's neck latch: the left-trigger hunt (PLAN, 2026-12-09)

**Status: CONFIRMED by Yash on 2026-12-10 and BUILT** (section 13 holds his decisions; the as-built record is
`Assets/_Scripts/Controller/Vessel/R_VesselActions/STOAT_LATCH.md`). The artifact he confirmed:
https://claude.ai/artifact/CBb6Ct31LdHVQmFQRxasz7 (move the aim, press LT, toggle Charge 5). Where the text below says
"open question N", read the decision of that number in section 13.

**Yash's spec (2026-12-09):**
- "Left trigger: the Stoat jumps to the fauna or enemy nearest the centre of the screen (the neck latch's aim point)
  and kills that prey."
- "Charge L5 moves the hunt from small fauna to large fauna."

**How this fits the controls redesign.** The left stick flies the Stoat one-thumbed, the right stick places a
wireframe black-hole reticle and the right trigger drops the hole (planned by the sibling session
`stoat-controls-plan`). That frees the LEFT trigger, which today lays the left hole (`STOAT.md` §1). This plan owns LT
only. Where the two plans touch (a latch during a swing, the Ripple) it says so and leaves the hole side to that plan.

**How it relates to `CHARGE_L5_PLAN.md`** (PR #2644, same branch): that plan was written the same morning for the
older spec, where the Charge ability was the passive Ripple and level 5 made the ripple bite giants. Under this spec
the hunt is an aimed, pressed ability, so **the latch becomes the Stoat's Charge ability and Charge 5 is its prey
switch**. `CHARGE_L5_PLAN.md` is revised to match and now holds only the level-5 half (the giants, the bite, the
`IGiantBody` contract); this file is the whole ability. Its earlier artifact (the ripple bite,
`P9gvFPEGhBepfcH9twEsP8`) is superseded by this one.

## 1. What exists today (read from the code, 2026-12-09)

| Fact | Where |
|---|---|
| No neck latch, latch or lunge exists on the Stoat. "Latch" in the code is the combat-hit dedupe (`VesselCombatHitLatch`), a fauna plate grip (`PlateLatch`) and HUD state; none of them is this. | grep `Latch` |
| The Stoat's Charge ability is the **Ripple** (passive): a collapsing hole throws a wave that strips one petal of every element from each rival it reaches (a scored Debuff hit, `ElementalDebuffSources.Explosion`) and kills every `LiveFauna` creature it reaches with `Fauna.Predated(killer)`. Charge scales its reach x1 to x2. L5 is **Siphon** (stripped petals go to the Stoat). | `StoatRippleExecutor`, `StoatRippleConfigSO`, `Stoat.asset` Element 1 |
| **The closest precedent for "the creature in the middle of the aim":** the Jewel Wasp's sting. Hold RT, the creature nearest the aim line in a 14 degree cone lights up; let go, the wasp flies to it at 1,400 u/s and stings it. Score = `(1 - cos) * 4000 + distance` over the nearest cell's `LiveFauna`. | `JewelWaspExecutor.FindFaunaAhead`, `JewelWaspConfigSO.aimConeDegrees / stingSpeed / stingMaxSeconds` |
| **A predator's kill already has a mouth:** `Fauna.Predated(killer, devourTarget)` drops the heart crystal first (mass conserved), then the body implodes into `devourTarget` (the `Consumed` death style). Only on the fauna's simulating machine; a silenced pilot kills nothing; a corpse or a spawn-immune creature is refused. | `Fauna.Predated` (Fauna.cs ~2069) |
| A pilot's joust kill is `Fauna.Jousted(killer)`: the heart is freed at once and the body unravels. | `Fauna.Jousted` |
| PvP is petals only (LOCKED, Garrett 2026-10-10): the only thing a vessel may do to a rival is move its petals, as a scored hit admitted through `CombatHitDrain.TryAdmit`; a scored hit silences its victim; a silenced attacker neither scores nor takes. No knockback, hold, slow or stun. | `Docs/claude/IMPACT_EFFECTS_AND_AUDIO.md` "PvP is petals only" |
| Teleports cut every ribbon and carry the camera (`TeleportContinuity`). A flown lunge needs none of that. | `TeleportContinuity` |

## 2. The latch in one line

**Press LT: the Stoat lunges at the prey nearest the middle of the screen, bites its neck and lets go. A creature dies
into the Stoat's mouth and leaves its heart; a rival loses one petal of every element. Charge 5 swaps the prey: small
creatures are passed over and the latch bites giants.**

## 3. Choosing the target: nearest the screen centre

- **The aim point is the middle of the screen**: a ray from the Stoat's chase camera along its forward. (The camera,
  not the nose: with one-thumb flight the pilot looks where the camera looks, and "nearest the centre of the screen"
  is the spec's own words.) The AI has no screen: its aim ray is its hull's nose (section 8).
  **Changed 2026-12-19 (Garrett via Yash):** the ray is turned toward the black hole reticle, by the angle the reticle
  sits off the nose, so one reticle aims the bite and the hole. At rest it is still the middle of the screen.
  `Docs/Stoat/CONTROLS_PLAN.md` decision 21.
- **Candidates**, all within `latchRange` of the Stoat and inside `latchConeDegrees` of the aim ray:
  - creatures in the nearest active cell's `LiveFauna` that are alive, not dying, not spawn-immune
    (the Jewel Wasp's pool and filters);
  - rival vessels: opposing domain, alive, not the Stoat, never a teammate (the ripple's `StoatRippleMath.Strips`
    rule);
  - at Charge 5: giant bodies instead of small creatures (section 6).
- **Which one wins**: the smallest angle off the aim ray, then the nearest, by the Jewel Wasp's score
  (`(1 - cos) * latchAngleWeight + distance`). No type priority: a rival and a creature compete on the same score
  (open question 6).
- **Line of sight**: none in the first build (the Wasp has none either, and prisms are thin); open question 9.
- **Range and Charge**: `latchRange` 300 u at rest, x1 to x2 with Charge (600 u at level 10), the same dial and curve
  the Ripple's reach uses today, so Charge keeps one job: how far the Stoat can hunt.

### The lock indicator

- **Always on while a candidate exists** (nothing to hold): a 3D wireframe ring round the candidate's heart (round a
  rival's hull), drawn only for the pilot flying this Stoat, like the swing reticle. In 3D, in the world, because
  world facts are shown in 3D (LOCKED, `SHADERS_AND_PERFORMANCE.md`).
- **Colours from the colour set** (LOCKED): the pilot's domain colour for a creature, the danger signal
  (`SO_ColorSet.GetDangerSignalColor`) for a rival, so a press that will score reads differently from one that feeds.
- **Ready and cooling**: the ring is solid when LT will jump, dashed while the latch cools, and absent when nothing is
  in the cone. The ring tightens as the target nears the middle of the screen.
- One ring, one target. No ring on anything else.

## 4. The jump

- **A flown lunge, not a teleport**: the Stoat flies straight at the target's heart at `jumpSpeed` 1,400 u/s (the
  Wasp's sting speed), steering every frame onto where the target is now. 300 u takes about 0.21 s, 600 u about
  0.43 s. Its ribbon is laid all the way (continuity: nothing is drawn that was not flown), so no ribbon cut is
  needed.
- **The lunge gives up** when the target is still more than `biteDistance` away after `jumpMaxSeconds` 0.5 s (it fled
  or died): the Stoat keeps flying on the lunge's heading at its pre-lunge speed, and the latch cools as if it had
  bitten.
- **Arrival** = within `biteDistance` 8 u of the heart (of the hull for a rival): the bite (section 5).
- **After the bite** the Stoat leaves along the lunge's line at its pre-lunge speed (no speed gained or lost), the
  left stick taking over at once (open question 5).
- **Cooldown**: `latchCooldown` 1.2 s from the bite or the give-up.
- **During a swing**: pressing LT lets go of the swing at once (the swing's own release), then lunges. The controls
  plan owns the hole; this plan only asks that LT is free (open question 7).
- **Who moves**: only the Stoat. Moving yourself is allowed (the Grizzly's blast moves only the Grizzly); nothing about
  the jump touches the target.

## 5. The kill and its reward

### A creature (Charge 1 to 4: small fauna)

- **One bite kills.** `Fauna.Predated(killer, stoatMouth)`: the heart crystal drops first where the creature was
  (mass conserved), then the body implodes into the Stoat's mouth (the `Consumed` style, already built for predators).
  Nothing pops (ecosystem: continuity of existence).
- **Reward: the heart.** One petal of the creature's element, dropped at the bite, which the Stoat is flying through,
  so it is usually collected on the way out. No new reward is invented (ecosystem: endogenous, no scripted outcome).
- The kill credits the Stoat's pilot through the ordinary kill report (`LifeformsKilled`); a mode that pays kills pays
  it with no new code.
- Refused (no kill, the latch still cools) when the creature is spawn-immune, already dying, or the Stoat is silenced.

### A rival vessel: what "kill" means under the PvP rule

**A rival is never killed, moved, held or slowed.** The latch on a rival is a **scored hit that takes petals**, the one
thing the LOCKED rule allows:
- one whole petal of every element it holds (`PetalsPerElement` 1, the Ripple's price today), shed round the rival as
  crystals, through `ResourceSystem.AccrueElementalLoss`;
- admitted through `CombatHitDrain.TryAdmitPetals` as a `CombatHitClass.Debuff` hit, under
  `ElementalDebuffSources.VesselContact` (a bite is contact; open question 4), so a ward that keeps its petals also
  keeps the Stoat from scoring, and the hit silences the rival for what it is worth (SILENCE.md);
- decided on the Stoat's owning machine (`ElementalTransfer.IsDecidedHere`), each peer taking the petals off its own copy,
  exactly the path the Ripple's `Strip` / `ReportHit` uses today, moved into the latch;
- a silenced Stoat lunges but takes nothing and scores nothing;
- the Stoat does not attach: it bites and passes, so it never becomes a structure in the rival's path.

Shockfront (the Stoat's Charge game) scores rival hits: a latch hit is the same Debuff hit, so its scoring rule works
unchanged, but its rungs were tuned for a passive ripple (open question 10).

## 6. Charge 5: small fauna to large fauna ("Big Game")

- **At Charge 5 the latch's creature pool switches** from small creatures to giants. A creature that belongs to no
  giant is passed over (not ringed, not bitten): "moves from" in the spec. Rivals stay targets at every level.
- **What a giant is** (from authored data, no new field, `CHARGE_L5_PLAN.md` §2): a swarm (every swarm grows a body
  plan: the Mass whale, Charge pufferfish, Space jellyfish, Time dragonfly), a substrate population whose species has a
  body plan (today only the leviathan), and a worm colony. Each anchor implements the small `IGiantBody` contract
  (`CHARGE_L5_PLAN.md` §4).
- **Aim on a giant**: per frame the cone tests each giant's body sphere (`BodyCentre`, `BodyRadius`), a handful of
  spheres, never its members. The ring is drawn on the body's point nearest the aim ray.
- **The bite** (recommended; open question 1): on arrival the latch kills the giant's members nearest the latch point,
  `giantBiteShare` 12.5 % of its live members, at least 1, at most `giantBiteMax` 24, each through its own forced proxy
  and `Predated(killer, stoatMouth)`. About 8 latches fell a giant: a giant is a hunt, not a one-shot. A worm loses at
  most `wormBiteMax` 2 segments a latch, so it splits once or twice and regrows by its own rules.
- **The giant answers by its own rules**: a swarm that loses enough of its majority element morphs; a worm splits and
  regrows; a leviathan's assembly decides what is left. Nothing scripted.
- **Reward**: every bitten member drops its own heart: a ring of up to 24 crystals round the latch point.
- The level-5 gate reads the replicated `IsUpgradeActive(Charge)` bit, like Siphon does today.

## 7. Numbers (all in a new `StoatLatchConfigSO`, one header per job)

| Field | Proposed | Why |
|---|---|---|
| `latchConeDegrees` | 12 | half-angle off the screen centre; the Wasp's 14 is a held aim, a press wants it a little tighter |
| `latchAngleWeight` | 4000 | the Wasp's score: the aim line first, then the distance |
| `latchRange` | 300 u | at rest; x `reach` |
| `reach` (`ElementalFloat`, Charge) | x1 to x2 | Charge's one dial, the Ripple's curve |
| `jumpSpeed` | 1,400 u/s | the Wasp's sting |
| `jumpMaxSeconds` | 0.5 | the give-up |
| `biteDistance` | 8 u | arrival |
| `latchCooldown` | 1.2 s | from the bite or the give-up |
| `petalsPerElement` | 1 | a rival's price, the Ripple's today |
| `hitCooldownSeconds` | the Ripple's value | the combat-hit dedupe |
| `bigGameOnChargeUpgrade` (bool) | true | the level-5 switch |
| `spareSmallFaunaOnBigGame` (bool) | true | "moves from"; false hunts both at L5 |
| `giantBiteShare` / `giantBiteMin` / `giantBiteMax` | 0.125 / 1 / 24 | about 8 latches a giant |
| `wormBiteMax` | 2 | segments are big |
| `ringEvent`, `lungeEvent`, `biteEvent`, `missEvent` | empty `EventReference` | every sound is an exposed field (LOCKED); shipped empty |

## 8. The AI

- **No new trainer and no learner run by a person** (AI learning is automatic, LOCKED). The AI uses the same executor
  and presses the same LT; input-only, like every AI.
- **Its aim ray is its nose.** A target-choice belief picks the candidate (same score, same cone, same range), turns the
  nose onto it with the left stick and presses LT when the candidate is the one in the cone. Difficulty edits belief
  only: how soon it notices a candidate and how wide a cone it accepts before pressing, never the stick.
- It hunts in the Stoat's own Charge game (Shockfront), never in Regatta. Commits name `Plan step: charge-arcade`
  (`Docs/AI_SYSTEM/AI_PLAN.md` §4); petals taken is that step's score, and hearts and rival petals are both petals, so
  the existing score pays the latch.
- The AI Diagnose panel (F2) draws the AI's chosen candidate in the shared AI-thinking colours.

## 9. The HUD (the four-icon row, LOCKED)

- **The Charge card becomes the latch**: label **Neck Latch**, chip **LT** (from the binding's own input, no override),
  the cooldown veil from `latchCooldown`. Placeholder icon until `/ability-icon` draws it (a stoat's jaw on a neck
  line); the Charge flower above it as on every card.
- **Level 5 is shown on the same card**: upgrade label **Big Game**; the icon gains the giant's silhouette in its jaw.
- Every word is in `Stoat.asset` (`AbilityLabel`, `AbilityDescription`, `UpgradeLabel`, `UpgradeDescription`), never a
  C# string (player-facing text rule). The fleet codex and `element_ability_table.py` read it from there.
- The lock ring is world-space, not HUD (section 3).

## 10. What it replaces (each needs Yash's yes, section 13)

- **The Ripple** leaves the Charge slot: its two jobs, stripping rivals and killing creatures, move into the aimed
  latch. Recommended: retire it (`StoatRippleExecutor`, `StoatRipple*`, `StoatRippleConfigSO`), its record kept in git
  and `STOAT_DIPOLE.md`, as was done for the dipole in 2026-11. The alternative is to keep it as a base effect of a
  hole's collapse with no element; that is the controls plan's call, since the hole is its (open question 2).
- **Siphon** (Charge 5 today) is replaced by Big Game: one level-5 upgrade per element (open question 3).
- **Approvals**: the Ripple and Siphon are Yash's own work, so no `approvals.py add` is needed beyond Yash; Shockfront's
  rungs and the swarm / substrate / worm anchors get an "Affects:" line when built.

## 11. Performance (the design is fixed; these are the costs to meet, not dials to cut)

- **Aim, per frame, on the owner and on an AI Stoat only**: one pass over the nearest cell's `LiveFauna` (hundreds at
  most, the Wasp's pass), the rival list (up to 8) and the giants' spheres (a handful). No allocation, no physics query.
  If the profiler says the pass is heavy, run it every other frame; the design does not change.
- **The lunge**: the Stoat's own motion. No colliders, no spawns.
- **A small kill**: one `Predated`. The heart and the implosion are the creature's existing death.
- **A giant bite**: up to 24 forced proxies, each a network spawn (`FaunaNetworkSync.ServerSpawn`) in one frame on the
  host. Measure it in a two-machine run before tuning; if it costs too much the answer is a data death path for members
  (`CHARGE_L5_PLAN.md` open question 5), never a smaller bite without Yash's yes (performance never changes the design,
  LOCKED).
- **Network**: the owner sends one request per press (the target's network id, or the giant's id and the latch point);
  the fauna's simulating machine validates it (the Stoat's replicated position within `biteDistance` plus a latency
  margin of the target, the target alive, the Stoat not silenced) and kills there; every peer sees the death through the
  existing fauna replication. No per-frame traffic.
- No logging per frame or per kill; bring-up telemetry on a `CSLogChannel`. Gates: `check_perf_design.py`,
  `check_agent_first.py`, `check_console_logging.py`, `colour_trace.py --check`.

## 12. Tests

EditMode, `Assets/_Scripts/Tests/Editor/StoatLatchTests.cs`, on a pure `StoatLatchMath` (no scene):
- Pick: the smallest angle wins; equal angles, the nearer wins; outside the cone or past the range, nothing.
- Pool: a teammate and the Stoat itself are never picked; a dying or spawn-immune creature is never picked.
- Charge: the range at Charge 0, 5 and 10 (300, 450, 600 u on a linear curve; the curve is the SO's).
- Charge 5: small creatures are passed over and giants picked; `spareSmallFaunaOnBigGame` false picks both; below 5 a
  giant's member is an ordinary small creature to the latch (as today) and the giant is not ringed.
- The lunge: arrival time for 300 and 600 u; the give-up after `jumpMaxSeconds`; the cooldown starts at the bite or the
  give-up.
- The bite: 8 members give 1, 192 give 24, 1 gives 1; nearest the latch point first; a worm never loses more than 2.
- PvP: a rival latch takes `petalsPerElement` of each element and raises one Debuff hit; a warded rival is neither
  scored on nor robbed; a silenced Stoat takes nothing and scores nothing.

Hand tests (into `Docs/UNITY_VERIFICATION_CHECKLIST.md` once built): the ring follows the middle of the screen in the
Toybox; LT on a tadpole (it implodes into the Stoat, its heart is collected on the way out); LT on a rival AI in
Shockfront (its petals shed, the hit scores, it is silenced); Charge 5 in the Swarm cell (small creatures are passed
over, a latch on the whale leaves a ring of hearts, about 8 latches fell it); a worm summoned by a Jacks omni crystal;
two machines, the guest sees the same deaths and the same petals; frame time and spawn count from the existing
instruments.

## 13. Decisions, Yash 2026-12-10

Yash confirmed the artifact and said "all recommended, let's play it". Every recommended answer is accepted:

1. **A giant: a bite.** 12.5 % of its live members a latch, at least 1, at most 24 (about 8 latches a giant). A worm
   loses at most 2 segments a latch. No whole-giant kill.
2. **The Ripple is retired.** The latch takes both its jobs. Its executor is off the Stoat's prefab; the `StoatRipple*`
   classes are deleted in a follow-up once the controls build has landed (its executor still names them).
3. **Siphon is replaced by Big Game** (one level-5 upgrade per element).
4. **A rival latch is `ElementalDebuffSources.VesselContact`** (PvP is petals only).
5. **After the bite** the Stoat leaves along the lunge's line at its pre-lunge speed.
6. **A rival and a creature in the cone**: nearest the middle of the screen wins. No type priority.
7. **LT during a swing** lets go of the swing (the swing's own release), then lunges.
8. **The numbers**: a 12 degree cone, 300 to 600 u, a 1.2 s cooldown.
9. **Line of sight**: none.
10. **Shockfront**: its rungs are re-tuned once the latch flies. A first pass ships with the build (the card's words,
    the rungs' giant); the rest is flagged in `SHOCKFRONT.md` and the verification checklist.
11. **The names**: Neck Latch (Charge) and Big Game (Charge 5).

**Built 2026-12-10** (`R_VesselActions/STOAT_LATCH.md` is the as-built record: files, numbers, the network path, the
hand tests). Where the build differs from this plan it says so there.
