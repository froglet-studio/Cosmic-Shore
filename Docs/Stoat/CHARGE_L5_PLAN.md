# The Stoat's Charge level 5: the ripple hunts giants (PLAN, 2026-12-09)

**Status: a plan for Yash to confirm. Nothing here is built.** Spec (Yash): "the Charge ability moves from hunting
small fauna to hunting giant fauna." The idea is shown in an artifact for confirmation:
https://claude.ai/artifact/P9gvFPEGhBepfcH9twEsP8 (click the field to collapse a hole at level 4 and level 5). No game code,
asset or test changes until Yash says yes. The swing and reticle (PR #2565) are final and this plan does not touch
them. Fulmen (the omni crystal) is not part of this: it still burns every prism on its path.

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

## 3. What "hunt" means at level 5

**The idea in one line: at Charge 5 the ripple's wavelength grows long. A long wave slips past small creatures and
catches big bodies: the front takes a BITE out of every giant it crosses.**

### Targeting
- The Stoat aims the way it already does: by where it lays and collapses its black holes. Nothing new to press.
- When a level-5 ripple is born, every giant whose body the full radius reaches is a target (its members within the
  radius, read once at birth from the population itself).
- **Small creatures are spared** at level 5: a creature that belongs to no giant is passed over (that is the "moves
  from" in the spec; see open question 2).

### Damage: a bite, not a kill
- Each giant the front crosses loses a **bite**: `giantBiteShare` of its live members (12.5 %, at least 1, at most
  `giantBiteMax` 24), taken nearest to the ripple's centre first, each one dying **when the front reaches it**, so the
  bite is drawn as a ring eaten out of the body.
- Each bitten member dies through the platform's sealed death: its proxy is forced into being on the simulating
  machine (`TrySpawnProxy(i, force: true)`, the path the swarm and substrate already own) and then `Predated(killer)`.
  The heart drops, the body withers; nothing pops, mass is conserved.
- About 8 ripples fell a giant. A giant is a hunt, not a one-shot.
- The worm: the bite is counted in segments (at most `wormBiteMax` 2 a ripple), so one ripple splits a worm once or
  twice instead of shredding it, and the worm's own rules (split, regrow the missing end) carry on as they are.
- **The giant answers with its own rules, nothing scripted**: a swarm that loses enough of its majority element
  morphs; a worm splits and regrows; a leviathan's body loses members and its own assembly rules decide what is left.

### Reward
- **The hearts.** Every bitten member drops its own heart (one petal each, the one crystal size). A 24-member bite
  leaves a ring of up to 24 crystals for the Stoat to fly through. No new reward is invented (ecosystem rule:
  endogenous, no scripted outcome).
- Each death credits the Stoat's pilot through the ordinary kill report (`LifeformsKilled`), so a mode that scores
  kills pays it with no new code (open question 4: whether a bite of 24 should count as 24).
- Rivals: unchanged. The level-5 ripple still strips rivals exactly as level 1 to 4 does (one petal of each element,
  a scored hit). Whether Siphon stays alongside is open question 1.

## 4. Wiring at level 5 (for when it is approved)

All of it inside the Stoat's ripple and the three giant anchors; no shared system grows a Stoat-only knob.

1. **`IGiantBody`** (new, small, in `FloraAndFauna/`): `bool IsGiant`, `Vector3 BodyCentre`, `float BodyRadius`,
   `int LiveMembers`, `int PickBite(Vector3 centre, float radius, int max, List<GiantBiteTarget> into)` (nearest
   first, writes index + distance, no allocation), `bool KillMember(int index, string killer)` (forces the proxy and
   calls `Predated`, or returns false). Implemented by `SwarmFauna`, `SubstrateFauna` (`IsGiant` = its species has a
   body plan) and `WormFauna` (members = segments; `KillMember` predates the segment).
2. **Finding giants without a scene search:** the giant anchors are ordinary lineage-registered fauna, so they are in
   their cell's `LiveFauna`. The ripple's birth walks `LiveFauna` once (it already does every frame) and keeps those
   that are `IGiantBody` with `IsGiant` and whose body sphere meets the ripple's radius. A population collapsed to its
   macro state (`IMacroPopulation`, no pilot near) is skipped: a death needs a body (macro contract clause 3), and the
   Stoat is near anything its ripple reaches, so this is the rare edge of a 320 u ripple.
3. **`StoatRippleExecutor`**: when the wave is born and `config.HuntsGiants(_status)` is true, ask each giant for its
   bite and store it on the `Wave` (pooled list, like `Candidates`). `Sweep` then kills each bite target as the front
   passes its distance, and skips every non-giant creature. Below level 5 nothing changes.
4. **The level-5 gate** reads the replicated bit (`IsUpgradeActive(Charge)`), like Siphon. Kills happen only on the
   fauna's simulating machine, so every peer sees the same deaths through the existing proxy replication.
5. **Ability map** (`Stoat.asset`, Element 1): new `UpgradeLabel` / `UpgradeDescription` (working name **Deep
   Wave**), and the base description says "creatures" stay as they are below level 5. The fleet codex and
   `element_ability_table.py` read it from there.
6. **Docs:** `R_VesselActions/STOAT_DIPOLE.md` §1c, `SHOCKFRONT.md`, `Docs/ECOSYSTEM.md` (a short entry: a vessel
   weapon that bites giants through their own proxy deaths, no carve-out needed).

## 5. Numbers (all in `StoatRippleConfigSO`, a new header "Charge 5 - Deep Wave")

| Field | Proposed | Why |
|---|---|---|
| `giantHuntOnChargeUpgrade` (bool) | true | the level-5 switch, like `siphonOnChargeUpgrade` |
| `spareLoneFaunaOnHunt` (bool) | true | "moves from small to giant"; false = level 5 hunts both |
| `giantBiteShare` (0-1) | 0.125 | about 8 ripples fell any giant, whatever its size |
| `giantBiteMin` | 1 | a nearly felled giant can still be finished |
| `giantBiteMax` | 24 | bounds forced proxies and network spawns per ripple (section 7) |
| `wormBiteMax` | 2 | segments are big: two splits a ripple at most |
| `siphonOnChargeUpgrade` | open question 1 | today true |

Charge keeps its one dial: reach (x1 to x2). The bite does not scale with Charge, so one number per job.

## 6. AI

- No new trainer and no learner run by a person (AI learning is automatic, LOCKED). The Stoat AI flies the swing
  (`SLINGSHOT_STOAT_AI.md`); the hunt needs one belief, not a stick change: when the AI's Charge upgrade is live and
  a giant is within reach, the giant's body becomes a candidate swing anchor, so its holes collapse on the body.
- That candidate is a target-choice term the Charge genome can weigh; it rides the plan step `charge-arcade`
  (`Docs/AI_SYSTEM/AI_PLAN.md` §4), whose score is petals taken: hearts from a bite are petals, so the existing score
  already pays the hunt. Commits name `Plan step: charge-arcade`.
- Difficulty keeps editing belief only (how soon the AI notices the giant), never the stick.

## 7. Performance (the design is fixed; these are the costs to meet, not dials to cut)

- **Per ripple, once at birth:** one walk of each in-range giant's members to pick the bite, O(members), about 1,000
  at worst for a swarm. Ripples come seconds apart. Never per frame, never per member per frame.
- **Per frame while the front grows (0.9 s):** a walk of at most `giantBiteMax` stored targets per giant.
- **Colliders:** up to 24 forced proxies per giant per ripple, each one heart collider and one body prism, alive only
  for the death (the proxy's own death visuals take over). No standing colliders added.
- **Network:** a forced proxy is a network spawn (`FaunaNetworkSync.ServerSpawn`), so a bite is up to 24 spawns in
  under a second on the host. Measure it in a two-machine run before tuning; if it costs too much, the answer is a
  data death path for members (open question 5), never a smaller bite without Yash's yes (performance never changes
  the design).
- No logging per frame or per kill; any bring-up telemetry on a `CSLogChannel`.
- Gates: `check_perf_design.py`, `check_agent_first.py`, `check_console_logging.py`.

## 8. Tests

EditMode (`Assets/_Scripts/Tests/Editor/StoatRippleTests.cs` and a new `GiantBiteTests.cs`):
- Bite size: share, min and max clamp (8 members -> 1, 192 -> 24, 1 -> 1).
- Nearest first: given member distances, the bite is the nearest N and each dies at its distance on the front's clock
  (`StoatRippleMath.Front`).
- The gate: level 4 kills small creatures and bites nothing; level 5 bites giants and spares small creatures;
  `spareLoneFaunaOnHunt` false bites and kills both.
- `IsGiant`: swarm yes, substrate leviathan yes, other substrate species no, worm colony yes, a plain tadpole no.
- Worm: a bite never exceeds `wormBiteMax` segments.
- A silenced Stoat bites nothing.

Hand tests (into `Docs/UNITY_VERIFICATION_CHECKLIST.md` once built): the Swarm cell with the Stoat at Charge 5
(a ripple across a whale leaves a ring of hearts, about 8 ripples fell it, a swarm morphs when its majority falls);
a leviathan cell; a worm summoned by a Jacks omni crystal; two machines, the guest sees the same deaths; frame time
and spawn count measured with the existing instruments.

## 9. Ecosystem principles (checked)

Continuity of existence: every bitten member dies by the sealed death and withers, nothing pops. No imposed death:
this is predation by a pilot's weapon, the same death the ripple already deals. Mass conservation: every member drops
its own heart. No domain asymmetry: any team's giant, the ripple never reads colour. Endogenous selection: the giant's
response (morph, split, regrow) is its own rules. Collider budget: section 7. No carve-out is needed.

## 10. Open questions for Yash

1. **Siphon.** Charge has one level-5 upgrade. Replace Siphon with Deep Wave (recommended: one upgrade per element,
   the four-icon row), or keep Siphon too?
2. **Small creatures at level 5.** Spared (recommended, the spec says "moves from"), or still killed alongside?
3. **The bite.** 12.5 % a ripple, 24 at most (about 8 ripples a giant): right feel, or should a giant fall faster?
4. **Kill credit.** A 24-member bite is 24 `LifeformsKilled`. Fine, or count a bite as one kill?
5. **Forced proxies.** Reuse the proxy death (recommended first; it keeps one death path), and only if the
   two-machine measurement says so, add a data death path?
6. **Where the player meets it.** No Stoat game has a giant today (Shockfront scores rival strips only). Show it in
   the Swarm cell for now, or add a giant to a Shockfront rung?
7. **The worm.** It is only summoned by the Jacks today. Count it as a target (recommended, it is the clearest giant)?
