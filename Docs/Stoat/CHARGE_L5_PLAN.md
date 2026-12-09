# The Stoat's Charge level 5: Big Game, the latch hunts giants (PLAN, 2026-12-09, revised the same day)

**Status: CONFIRMED by Yash on 2026-12-10 and BUILT** (section 10 holds his decisions; the as-built record is
`Assets/_Scripts/Controller/Vessel/R_VesselActions/STOAT_LATCH.md`). Where the text below says "open question N", read
the decision of that number in section 10.

**Revised 2026-12-09 for Yash's newer spec.** This file was first written for "the Charge ability moves from hunting
small fauna to hunting giant fauna", with the passive Ripple as the Charge ability (a ripple that bit giants, working
name Deep Wave; its artifact `P9gvFPEGhBepfcH9twEsP8` is superseded). Yash's spec of the same day makes the hunt a
pressed ability: "Left trigger: the Stoat jumps to the fauna or enemy nearest the centre of the screen (the neck
latch's aim point) and kills that prey. Charge L5 moves the hunt from small fauna to large fauna." So:

- **The whole ability, the neck latch, is in [`LATCH_HUNT_PLAN.md`](LATCH_HUNT_PLAN.md)** with its artifact (https://claude.ai/artifact/CBb6Ct31LdHVQmFQRxasz7): target
  choice, the jump, the kill, rivals under the PvP rule, the AI, the HUD, numbers, tests and open questions.
- **This file keeps the level-5 half**: which fauna are giants, how a latch bites one, and the `IGiantBody` contract
  the three giant anchors implement. Sections 1 and 2 are the record of what the code does today (the Ripple is still
  the shipped Charge ability) and what the giants are. Fulmen (the omni crystal) is not part of this.

## 1. What the Charge does today (read from the shipped assets and code)

| Fact | Where |
|---|---|
| The Stoat's Charge ability is the **Ripple**, passive. Every black hole of the Stoat's that collapses (a swing passed, let go or out of time) throws a colourless space-time wave from where the hole was. | `Assets/Resources/ElementalAbilityMaps/Stoat.asset` (Element 1), `StoatRippleConfigSO`, `StoatRippleExecutor`, `StoatRipple` |
| Its radius is the swing's ripple separation x 0.6, clamped 30 to 160 u, then x Charge (x1 at rest to x2 at level 10, the replicated level). The front grows to it in 0.9 s. | `StoatRippleConfigSO.radiusPerSeparation / minRadius / maxRadius / reach / expandSeconds` |
| Where the front passes, **rival vessels lose one whole petal of every element** (shed as crystals; a ward against blasts stops it). Each rival stripped is one scored Debuff-class combat hit; Shockfront (the Stoat's Charge game) pays 1 per hit. | `StoatRippleExecutor.Strip / ReportHit`, `Assets/_Scripts/Controller/Arcade/SHOCKFRONT.md` |
| **How it hunts small fauna:** every creature in any active cell's `LiveFauna` that the front reaches is killed through the platform's predation death, `Fauna.Predated(killer)`: the heart drops, the body withers, mass is conserved. One hit kills, any size. Only on the fauna's simulating machine (`FaunaNetworkSync.IsSimAuthority`); a silenced Stoat kills nothing. | `StoatRippleExecutor.Sweep` (the `cell.LiveFauna` loop), `Fauna.Predated` |
| It touches no prism. It never hits the Stoat or a teammate. | `StoatRippleConfigSO` summary |
| **Charge level 5 today is Siphon**: the petals the ripple strips go straight to the Stoat. Wired, gated on the replicated `IsUpgradeActive(Charge)`. | `StoatRippleConfigSO.Siphons`, `siphonOnChargeUpgrade` |

What "small fauna" means in practice: the ripple's loop only reaches GameObject creatures registered in `LiveFauna`.
Those are the ordinary tadpoles, boids and grown fauna, plus the few members of a data population that happen to have
a proxy near a vessel. **It cannot reach a giant as a whole**, because the giants below are mostly data.

## 2. The giant fauna in the game

| Giant | What it is | How it is spawned | How it is damaged today |
|---|---|---|---|
| **Swarm** (Mass whale, Charge pufferfish, Space jellyfish, Time dragonfly) | One population of up to ~1,000 tadpole members that grows the body plan of its majority element; a whale is about 265 u long. Members are DATA on a worker thread and drawn from one GPU buffer. | `SwarmFauna` anchor, through the cell's ordinary spawner (the Swarm cell, Tandava, bench configs). `Docs/SWARM_FAUNA.md` | Only through a member's **proxy** (`SwarmTadpoleFauna`, a real heart and body prism made only when a vessel is near, `TrySpawnProxy`). A proxy's death reaches the core as `HandleMemberDeath` then `QueueKill`. Killing enough of the majority element **morphs** the swarm into another animal. |
| **Substrate leviathan** | A substrate species whose members ASSEMBLE into one body (the only substrate species with a `BodyPlan`); Space hearts, 96 seeded, cap 128; touching an assembled member is dangerous; it gulps pilots ahead of its mouth. | `SubstrateFauna` anchor with `Substrate Leviathan Species.asset`, through the cell's spawner. `Docs/SUBSTRATE_FAUNA.md` §9.4 | Same pattern: data members, a proxy near a vessel (`SubstrateFauna.TrySpawnProxy`), `SubstrateCore.Kill(i)` when the proxy dies. |
| **Worm colony kaiju** | Head, body and tail segments, each a real `Fauna` with its own heart; the colony brain (`WormFauna`) cannot be preyed on. Killing a body segment SPLITS the colony; killing an end makes it regrow one. | Summoned by the **Jacks' omni crystal** (`JacksOmniWormByCrystalEffect` in `JacksImpactorDataContainer`). No spawn profile references `WormColonyFaunaConfig` today. `Docs/ECOSYSTEM.md` §23 | Segments are in `LiveFauna`, so **today's ripple already one-shots every segment its front reaches**, splitting the worm many times at once. |

Not giants for this plan: builder colonies (they build structures, not one body), the Ark (a world vehicle, not
fauna), and NCA creatures (single bodies; revisit if one is authored at giant size).

**The rule for "giant", from authored data, no new field:** a population whose members make up ONE body: a swarm
(every swarm grows a body plan), a substrate population whose species has a body plan (today only the leviathan), and
a worm colony. Proposed as a small interface the three anchors implement (`IGiantBody`, section 4), not a name lookup.


## 3. What "hunt" means at level 5 (Big Game)

**At Charge 5 the latch's prey switches from small creatures to giants. A latch on a giant takes a BITE out of its
body where the Stoat bites.**

### Targeting
- The Stoat aims as the latch always does: the giant nearest the middle of the screen, inside the latch's cone and
  range (`LATCH_HUNT_PLAN.md` §3). Per frame the cone tests each giant's body SPHERE, never its members.
- **Small creatures are passed over** at level 5 (not ringed, not latched): "moves from" in the spec
  (`spareSmallFaunaOnBigGame`, open question 2).
- Rivals stay targets at every level; a latch on a rival is a scored petal hit, never a kill (PvP is petals only,
  `LATCH_HUNT_PLAN.md` §5).

### Damage: a bite, not a kill (recommended; open question 3)
- On arrival the latch kills the giant's members nearest the latch point: `giantBiteShare` of its live members
  (12.5 %, at least 1, at most `giantBiteMax` 24).
- Each bitten member dies through the platform's sealed death: its proxy is forced into being on the simulating
  machine (`TrySpawnProxy(i, force: true)`, the path the swarm and substrate already own), then
  `Predated(killer, stoatMouth)`. The heart drops, the body implodes into the Stoat's mouth; nothing pops, mass is
  conserved.
- About 8 latches fell a giant: a giant is a hunt, not a one-shot. A whole giant in one latch is the alternative; it
  needs a data death path for members first (open question 5).
- The worm: the bite is counted in segments (at most `wormBiteMax` 2 a latch), so one latch splits a worm once or
  twice instead of shredding it, and the worm's own rules (split, regrow the missing end) carry on as they are.
- **The giant answers with its own rules, nothing scripted**: a swarm that loses enough of its majority element
  morphs; a worm splits and regrows; a leviathan's body loses members and its own assembly rules decide what is left.

### Reward
- **The hearts.** Every bitten member drops its own heart (one petal each, the one crystal size): a ring of up to 24
  crystals round the latch point. No new reward is invented (ecosystem rule: endogenous, no scripted outcome).
- Each death credits the Stoat's pilot through the ordinary kill report (`LifeformsKilled`) (open question 4).

## 4. Wiring at level 5 (for when it is approved)

All of it inside the Stoat's latch and the three giant anchors; no shared system grows a Stoat-only knob.

1. **`IGiantBody`** (new, small, in `FloraAndFauna/`): `bool IsGiant`, `Vector3 BodyCentre`, `float BodyRadius`,
   `int LiveMembers`, `int PickBite(Vector3 at, int max, List<GiantBiteTarget> into)` (nearest the latch point first,
   no allocation), `bool KillMember(int index, string killer, Transform mouth)` (forces the proxy and calls
   `Predated`, or returns false). Implemented by `SwarmFauna`, `SubstrateFauna` (`IsGiant` = its species has a body
   plan) and `WormFauna` (members = segments; `KillMember` predates the segment).
2. **Finding giants without a scene search:** the giant anchors are ordinary lineage-registered fauna, so they are in
   their cell's `LiveFauna`; the latch's aim pass (which already walks `LiveFauna`) keeps those that are `IGiantBody`
   with `IsGiant`. A population collapsed to its macro state (`IMacroPopulation`, no pilot near) is skipped: a death
   needs a body (macro contract clause 3), and the Stoat is always near what it latches.
3. **The latch executor** (`LATCH_HUNT_PLAN.md`): when `config.BigGame(_status)` is true, giants replace small
   creatures in the aim pool, and on arrival the fauna's simulating machine asks the giant for its bite and kills it.
4. **The level-5 gate** reads the replicated bit (`IsUpgradeActive(Charge)`), as Siphon does today. Kills happen only
   on the fauna's simulating machine, so every peer sees the same deaths through the existing proxy replication.
5. **Ability map** (`Stoat.asset`, Element 1): Charge becomes **Neck Latch**, its upgrade **Big Game** (replacing
   Ripple and Siphon, `LATCH_HUNT_PLAN.md` §10). The fleet codex and `element_ability_table.py` read it from there.
6. **Docs:** `R_VesselActions/STOAT.md`, `STOAT_DIPOLE.md` §1c, `SHOCKFRONT.md`, `Docs/ECOSYSTEM.md` (a short entry: a
   vessel bite that kills giant members through their own proxy deaths, no carve-out needed).

## 5. Numbers (in `StoatLatchConfigSO`, header "Charge 5 - Big Game")

| Field | Proposed | Why |
|---|---|---|
| `bigGameOnChargeUpgrade` (bool) | true | the level-5 switch |
| `spareSmallFaunaOnBigGame` (bool) | true | "moves from small to large"; false = level 5 hunts both |
| `giantBiteShare` (0-1) | 0.125 | about 8 latches fell any giant, whatever its size |
| `giantBiteMin` | 1 | a nearly felled giant can still be finished |
| `giantBiteMax` | 24 | bounds forced proxies and network spawns per latch (section 7) |
| `wormBiteMax` | 2 | segments are big: two splits a latch at most |

Charge keeps its one dial: the latch's reach (x1 to x2). The bite does not scale with Charge, so one number per job.

## 6. AI

- No new trainer and no learner run by a person (AI learning is automatic, LOCKED). At Charge 5 the AI's latch belief
  sees giants instead of small creatures in its pool (`LATCH_HUNT_PLAN.md` §8); no stick change.
- It rides the plan step `charge-arcade` (`Docs/AI_SYSTEM/AI_PLAN.md` §4), whose score is petals taken: hearts from a
  bite are petals, so the existing score already pays the hunt. Commits name `Plan step: charge-arcade`.

## 7. Performance (the design is fixed; these are the costs to meet, not dials to cut)

- **Aim, per frame:** a handful of giant body spheres, never their members.
- **Per latch on a giant, once at arrival:** one walk of the giant's members to pick the bite, O(members), about
  1,000 at worst for a swarm, seconds apart (the latch cools 1.2 s). Never per frame.
- **Colliders:** up to 24 forced proxies per latch, each one heart collider and one body prism, alive only for the
  death. No standing colliders added.
- **Network:** a forced proxy is a network spawn (`FaunaNetworkSync.ServerSpawn`), so a bite is up to 24 spawns in one
  frame on the host. Measure it in a two-machine run before tuning; if it costs too much, the answer is a data death
  path for members (open question 5), never a smaller bite without Yash's yes (performance never changes the design).
- No logging per frame or per kill. Gates: `check_perf_design.py`, `check_agent_first.py`, `check_console_logging.py`.

## 8. Tests

EditMode (`StoatLatchTests.cs`, `LATCH_HUNT_PLAN.md` §12, and a new `GiantBiteTests.cs`):
- Bite size: share, min and max clamp (8 members -> 1, 192 -> 24, 1 -> 1).
- Nearest first: given member distances from the latch point, the bite is the nearest N.
- The gate: level 4 latches small creatures and never rings a giant; level 5 rings giants and passes small creatures
  over; `spareSmallFaunaOnBigGame` false latches both.
- `IsGiant`: swarm yes, substrate leviathan yes, other substrate species no, worm colony yes, a plain tadpole no.
- Worm: a bite never exceeds `wormBiteMax` segments.
- A silenced Stoat bites nothing.

Hand tests (into `Docs/UNITY_VERIFICATION_CHECKLIST.md` once built): the Swarm cell with the Stoat at Charge 5
(a latch on a whale leaves a ring of hearts, about 8 latches fell it, a swarm morphs when its majority falls);
a leviathan cell; a worm summoned by a Jacks omni crystal; two machines, the guest sees the same deaths; frame time
and spawn count measured with the existing instruments.

## 9. Ecosystem principles (checked)

Continuity of existence: every bitten member dies by the sealed death and implodes into the Stoat's mouth, nothing
pops. No imposed death: this is predation by a pilot, the predator's own devour death. Mass conservation: every member
drops its own heart. No domain asymmetry: any team's giant; the latch never reads a creature's colour. Endogenous
selection: the giant's response (morph, split, regrow) is its own rules. Collider budget: section 7. No carve-out is
needed.

## 10. Decisions, Yash 2026-12-10

Every recommended answer is accepted ("all recommended, let's play it"); the two with no recommendation are decided too:

1. **Siphon** is replaced by Big Game.
2. **Small creatures at level 5** are passed over.
3. **The bite**: 12.5 % a latch, 24 at most (about 8 latches a giant). Not the whole giant.
4. **Kill credit**: a 24-member bite is 24 `LifeformsKilled`.
5. **Forced proxies**: the proxy death path is reused (one death path). A data death path only if the two-machine
   measurement asks for it.
6. **Where the player meets it**: a giant is added to a Shockfront rung (and the Swarm cell still shows it).
7. **The worm** is a target.

Also decided for the latch as a whole (`LATCH_HUNT_PLAN.md` §13): the Ripple is retired, a rival latch is
`VesselContact`, and Shockfront's rungs are re-tuned once the latch flies (a first pass ships with the build).

**Built 2026-12-10**: `R_VesselActions/STOAT_LATCH.md` is the as-built record. The contract shipped as `IGiantBody`
with one `Bite(at, count, killer, mouth)` call in place of the planned `PickBite` + `KillMember` pair (the anchor picks
and kills in one walk, so no index crosses the interface).
