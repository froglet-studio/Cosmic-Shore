# Stoat Mass: the hole eats, then leaves a stone (plan)

**Status:** confirmed by Yash on 2026-12-10 and being built (section 9 holds his decisions). The swing's controls
changed on the same day (`CONTROLS_PLAN.md`): the hole is placed at the reticle, which this plan does not depend on.
The preview artifact: https://claude.ai/artifact/8Ay8on3vMhRHXQn7EzSUMD (click to lay a hole;
sliders set the numbers below; toggles switch Q1's reading and the L5 super-shield).

**Yash's spec:**
1. The Stoat's black holes suck in prisms, and each prism swallowed increases its Mass petals.
2. When a black hole dies, it leaves a shielded prism whose size is proportional to the Mass petal count.

**What stays fixed:** the swing, its reticle and its feel (PR #2565, settled 2026-12-04). Nothing in this plan changes
where a hole is laid, how it turns the hull, the warp, or the fling. Mass still never pulls a vessel.

## 1. What exists today (bleeding-edge 82e00ab684)

| Piece | Where | Reuse |
|---|---|---|
| Heavy Hole: Mass scales the hole's GM on prisms (x1 to x3) | `StoatSlingConfigSO.holePull`, `StoatSlingMath.HoleStrength`, `StoatSlingExecutor.LaySwing` | Kept. It is the loop's engine: more Mass, a heavier hole, more prisms eaten |
| Every capture counted per hole, on every peer | `BlackHole.CapturedCount`, incremented in all three capture paths of `BlackHoleGravityField` (vanish, throat, consume) | Kept as the count source |
| A lone swing hole consumes what crosses its horizon (`PrismCaptureRule.Default`, devastate) | `BlackHoleGravityField` ~line 600 | Unchanged: the eaten prisms already die today |
| Space 5 Accretion reads each hole's captures since it was laid | `StoatSlingExecutor.StepAccretion` (`CapturedCount - CapturedAtLay`) | Same counting pattern for Mass |
| Petal grant to a vessel | `ResourceSystem.GrantPetals(element, petals)` (one petal = one level) | The Mass grant |
| A hole's death | `StoatSlingExecutor.EndSwing` (every peer, from replicated release edges), then a 0.25 s fade (`BeginDespawn(0.25f)`) | The stone is laid when the fade ends |
| Lay one prism of your own anywhere | `StarlingSwarmExecutor.LayPrism`: `VesselPrismController.PrismSpawnChannel.RaiseEvent(PrismEventData)`, then `Initialize`, `AdmitTargetScale`, `TargetScale` | The stone's spawn path |
| A stated prism size that survives the scale clamp | `Prism.AdmitTargetScale` (widens the window; pooled prisms restore it with `RestoreAuthoredScaleWindow`) | The stone's size |
| Shield tiers | `Prism.ActivateShield()` (no duration = stays), `Prism.ActivateSuperShield()`; `SeedWallActionSO.ShieldMode { None, Shield, SuperShield }` | The stone's shield, and the Mass L5 hook |
| Mass 5 today: Armoured Wake (launch trail shielded) | `StoatSlingConfigSO.ShieldsLaunchTrail(status)` | The pattern for the L5 hook (a config method that reads `IsUpgradeActive(Mass)`) |
| The Ripple on each collapse | `StoatRippleExecutor.Detonate` | Touches no prism, so it never hits the stone |

### The "Feeding Hole" from #2587 never reached bleeding-edge

PR #2587 merged on 2026-12-04 at 02:02 UTC. The feed commit **5294fdc832** ("the swing hole feeds you, one Mass level
per 10 rival prisms") was pushed to `claude/stoat-mass-chain` about 15 hours later and is **not on bleeding-edge**
(`git merge-base --is-ancestor 5294fdc832 origin/bleeding-edge` fails). It is spec item 1, already written:

- `BlackHole.OwnerDomain` and `RivalCapturedCount`, counted in all three capture paths, read before a steal recolours
  the prism (so your own trail pays nothing);
- `StoatSlingConfigSO.prismsPerFeedLevel` (10) and `feedElement` (Mass);
- `StoatSlingExecutor.StepFeed`: counts each hole's new rival captures through its fade, carries the remainder from
  hole to hole, grants whole levels with `GrantPetals` on the simulating machine only, never while silenced;
- `StoatSlingMath.FeedLevels` and two `StoatSlingTests`; `ELEMENTAL_ECONOMY.md` §2.1 (a new petal source, queued
  for Garrett).

**Step 1 of the build is to cherry-pick 5294fdc832 onto a fresh branch**, re-resolve it against today's executor (the
swimming strokes, lone turn and 20%-slower commits landed since), and land it. Nothing in step 1 needs new code
beyond that.

## 2. The mechanic

**Step 1, the hole feeds you (salvaged).** Every prism a Stoat swing hole swallows counts toward the Stoat's Mass.
Every `prismsPerFeedLevel` swallowed prisms is one Mass petal, granted through `GrantPetals`. The remainder carries
from hole to hole. Prisms of the Stoat's own domain do not count (no farming your own trail). The heavier hole
(Heavy Hole) then eats more, so the loop is: eat, gain Mass, pull harder, eat more.

**Step 2, the dead hole leaves a stone.** When a swing hole's fade ends, if it swallowed at least
`stoneMinSwallowed` prisms, one prism of the Stoat's domain is laid where the hole was, shielded, at a size set by
the Stoat's Mass petal count at that moment:

```
scale = TrailBaseScale × clamp(stoneScaleAtZero + stoneScalePerPetal × massPetals, stoneScaleMin, stoneScaleMax)
```

Linear in petals, as the spec says. With the proposed numbers (section 3) a stone is 1.5× a trail prism at Mass 0
and 4.55× at Mass 10 (cut to 70% on 2026-12-10, Yash: "growing way too big"; 0.5 a petal, a most of 8 and 6.5x at Mass 10 before). The stone is a solid marker of where you fed: it blocks rivals, and it holds space for the
Mass-Space game (Fulmen's rework scores controlled volume).

**Why the vessel's petals, and not a count on the hole (open question Q1).** "Its Mass petals" reads most directly as
the Stoat's Mass. It also keeps multiplayer simple: the Mass level is already replicated (`EvaluateReplicated`), so
every peer lays the same-size stone from its own copy of the hole. A per-hole count would differ between peers
(each peer simulates its own prisms' fall), so it would need its own replication. The artifact shows both readings.

**The L5 seam (for the sibling session's super-shielded Mass 5).** The stone's shield tier comes from one config
method, the same shape as `ShieldsLaunchTrail`:

```csharp
// StoatSlingConfigSO
public SeedWallActionSO.ShieldMode StoneShield(IVesselStatus status)  // Shield today; the L5 plan returns SuperShield
```

and the spawn is one static helper that takes the tier, so L5 changes one method and adds no spawn code:

```csharp
// StoatStone.cs (new, ~80 lines, plain static class beside StoatSlingMath)
public static Prism Lay(IVesselStatus status, Vector3 at, Quaternion rot, float scaleFactor, SeedWallActionSO.ShieldMode shield)
```

`Lay` follows `StarlingSwarmExecutor.LayPrism` (spawn channel, team, owner, `Initialize`, `AdmitTargetScale`,
`TargetScale`) and ends with `ActivateShield()` or `ActivateSuperShield()` by tier. If the shared `ShieldMode` enum
is felt to be Seed-wall-specific, move it to a neutral `PrismShieldTier` in the build; the plan does not need it.

## 3. Numbers (all in `StoatSlingConfigSO`, header "Mass - the hole eats, the stone stays")

| Field | Proposed | What it does |
|---|---|---|
| `prismsPerFeedLevel` | 10 (from 5294fdc832) | swallowed rival prisms per Mass petal |
| `feedElement` | Mass (from 5294fdc832) | the element fed |
| `feedOwnDomain` | false | whether your own prisms count (Q2) |
| `stoneEnabled` | true | the stone at all |
| `stoneMinSwallowed` | 3 | a hole that ate fewer leaves nothing (so empty swings leave no litter) |
| `stoneScaleAtZero` | 1.5 | stone scale at Mass 0, × `TrailBaseScale` |
| `stoneScalePerPetal` | 0.305 (0.5 before 2026-12-10) | added per Mass petal (linear) |
| `stoneScaleMin` / `stoneScaleMax` | 1 / 5.6 (1 / 8 before 2026-12-10) | the clamp |
| `stoneLifetime` | 0 (lives as a trail prism does) | seconds until it withers; 0 uses the normal prism life (Q4) |
| `massUpgrade...` | `StoneShield(status)` | Shield below L5; the L5 plan sets SuperShield |

No number lives in the executor. The pure math (`StoneScale(petals, ...)`, `LeavesStone(swallowed, min)`) goes in
`StoatSlingMath` so tests run without the engine.

## 4. Files to touch (the build, not this PR)

| File | Change |
|---|---|
| cherry-pick of 5294fdc832 (15 files) | step 1 as written, conflicts re-resolved |
| `StoatSlingConfigSO.cs` | the stone fields and `StoneShield(status)` |
| `StoatSlingMath.cs` | `StoneScale`, `LeavesStone` |
| `StoatStone.cs` (new) | `Lay` (the spawn and shield) |
| `StoatSlingExecutor.cs` | keep each fading hole's position, swallowed count and the replicated Mass petals when `EndSwing` runs; when its fade ends, `StoatStone.Lay`. About 30 lines, using the fade tracking 5294fdc832 already adds for the feed count. `DropHoles` (mode end, disable) lays nothing |
| `StoatSlingConfig.asset` | the new values |
| `Stoat.asset` (ability map) | Heavy Hole's description: the feed and the stone, as authored text |
| `StoatHUDController.cs` | the Mass gauge shows progress to the next petal (it "never moves" today, STOAT_STATUS §1) |
| `Tools/Build/author_stoat_assets.py` | check the new fields |
| `STOAT.md`, `STOAT_DIPOLE.md` §1b, `FLEET_MAPS.md`, `Docs/FleetCodex/abilities.json`, `ELEMENTAL_ECONOMY.md` | the doc trail |
| `StoatSlingTests.cs` | section 7 |

`StoatSlingExecutor.cs` is 799 lines; the new file keeps it well under the 1,500-line gate.

## 5. How the parts meet

- **Heavy Hole (#2587):** unchanged; it makes holes eat more, which feeds Mass, which makes the next hole heavier.
  The feed is capped by the Mass ceiling, so the loop has a top.
- **Space 5 Accretion:** a stealing hole carries the prism through instead of destroying it, but it is still counted
  (`CapturedCount` and, after 5294fdc832, `RivalCapturedCount` read before the recolour). A steal still feeds Mass.
- **Charge, the Ripple:** fires at the same collapse; it touches no prism, so it never breaks the new stone.
- **Mass 5 today (Armoured Wake):** untouched. The sibling L5 plan may replace it with super-shielded stones through
  `StoneShield`; this plan needs no other change for that.
- **Time 5 Chain, the swing feel:** untouched.
- **Multiplayer:** the feed grants on the simulating machine only (5294fdc832's rule) and the Mass level replicates.
  Every peer lays its own copy of the stone at its own copy of the hole's position, sized by the replicated Mass,
  as Armoured Wake's trail is laid today. The `stoneMinSwallowed` gate reads each peer's own count, which can differ
  by a prism or two near the threshold; if that shows in a two-machine test, gate on the owner's count sent with the
  release edge instead.

## 6. AI

- The autopilot already flies the swing; the feed and the stone are passive, so the AI gets both with no code.
- The AI does not aim holes at prism crowds today. A bias toward dense prisms (read from `PrismSpatialIndex` near the
  lay point) is a later AI plan step, not part of this build. AI learning is automatic (locked rule); no person runs
  a learner. The AI commit names its `Plan step:` from `Docs/AI_SYSTEM/AI_PLAN.md`.
- Stones are shielded obstacles in the AI's own path. Watch the AI Diagnose panel for swings that end in a stone
  laid by the previous swing; if it happens, the AI's avoidance already treats shielded prisms as solid.

## 7. Performance (perf-design rule)

- The feed adds an integer compare per hole per frame. Free.
- A stone is one prism per hole death that ate at least `stoneMinSwallowed` prisms. The prisms it ate were already
  destroyed (lone holes consume), so the scene ends each swing with **fewer** prisms than it started, not more. No
  cap, no thinning, no fewer prisms is proposed, so no `Design-approved-by:` is needed; run
  `python3 Tools/Build/check_perf_design.py` anyway.
- Measure before and after on Slingshot I4 with three AI Stoats (the #2587 bench): `BlackHole.Tick`, CPU busy, live
  prism count. A large stone changes the spatial index's bucket spread; record it.

## 8. Tests (EditMode, `StoatSlingTests`)

- `StoneScale`: linear in petals, clamped at both ends, 1.5 at 0 and 4.55 at 10 with the shipped numbers.
- `LeavesStone`: false under the minimum, true at it.
- `FeedLevels` (from 5294fdc832): remainder carries; own-domain prisms count only when `feedOwnDomain`.
- `StoneShield`: Shield without the Mass upgrade; the L5 plan adds its own case.
- `author_stoat_assets.py --check` fails on a missing stone field (negative control).
- Not runnable outside the editor: the spawn itself. Hand test on the checklist: fly Slingshot I2, swing through a
  prism crowd, see the Mass gauge fill and a stone left where the hole was; at Mass 10 the stone is plainly larger;
  two machines lay the same stone.

## 9. Decisions, Yash 2026-12-10

1. **Whose petals:** the Stoat's own Mass petals size the stone (replicated; no count kept on the hole).
2. **Own prisms:** only rival and neutral prisms count. Your own trail feeds nothing.
3. **Rate:** 10 swallowed prisms per Mass petal.
4. **Stone life:** the stone lives as a trail prism does (`stoneLifetime` 0).
5. **Empty swings:** a hole that swallowed fewer than 3 prisms leaves nothing.
6. **Garrett:** the new petal source and the stone are queued for Garrett when the build lands
   (`ELEMENTAL_ECONOMY.md` 2.1). Step 1 salvages commit `5294fdc832`, which never reached bleeding-edge.

## The largest stone is 70% of what it was (Yash, 2026-12-10)

"The shielded and super shielded prisms are growing way too big, reduce their max size to 70%."

| Number (`StoatSlingConfig.asset`) | Was | Now |
|---|---|---|
| `stoneScalePerPetal` | 0.5 | 0.305 |
| `stoneScaleMax` | 8 | 5.6 |
| `stoneScaleAtZero` / `stoneScaleMin` | 1.5 / 1 | unchanged |

| Stone, × a trail prism | Was | Now |
|---|---|---|
| Mass 0 (shielded, the smallest) | 1.5 | 1.5 |
| Mass 4 (the largest shielded) | 3.5 | 2.72 |
| Mass 5 (the smallest super-shielded) | 4 | 3.03 |
| Mass 10 | 6.5 | 4.55 (70%) |
| the most (Mass 14 or more, was 13) | 8 | 5.6 (70%) |

The growth was cut, not the whole curve: it is still linear in Mass petals from the same 1.5 at Mass 0, so the
smallest stone is unchanged and only the growth Yash named is less. (Scaling every number by 0.7 instead would put
a Mass 0 stone at 1.05, barely larger than a trail prism.) The omni crystal's super prism
(`StoatOmniHuntConfig.prismUsesStoneScale`) reads the same numbers, so it shrinks the same. The size is one
transform scale on the prism (`StoatStone.Lay`: `AdmitTargetScale`, `TargetScale`), so the collider and the look
shrink together. Not seen in the editor.

## 2026-12-19: the rebalance. Stones about 1/11 of their volume, and the feed off

Yash and Caleb, Brood Rush playtests: the stones "are far too big; make them about 100x smaller", the Stoat
"easily just wins by far", and dropping a hole where prisms are dense to level Mass up is "very no brainer".
Both are vessel numbers in `StoatSlingConfig.asset`, so they hold in every game (a mode never changes the vessel).
No code path changed.

| Number (`StoatSlingConfig.asset`) | Was | 1/100, measured, not shipped | **Ships** |
|---|---|---|---|
| `prismsPerFeedLevel` | 10 | 0 | **0 (the feed is off)** |
| `stoneScaleAtZero` | 1.5 | 0.6 | **1.0** |
| `stoneScalePerPetal` | 0.305 | 0.04 | **0.1** |
| `stoneScaleMin` / `stoneScaleMax` | 1 / 5.6 | 0.5 / 1.2 | **0.5 / 2.5** |
| `superStoneScale` | 0.4 | 0.45 | **0.45** |

**Why not the full 1/100 (Yash's decision, 2026-12-19).** "100x smaller" was first built as 1/100 of the volume and
measured (below): the Stoat's AI became the weakest builder in Brood Rush (index 0.07 to 0.19). A middle point measured
the same way put a Mass 10 Stoat at the field's level, and Yash chose it: "Middle point (field level)". The stones are
about 1/11 of their old volume, not 1/100.

The stone's scale is one number on all three axes of its base slab (`stoneBaseScale` 20 x 0.75 x 5.5, volume 82.5), so
its volume, which is what the volume books score, goes with the cube. Mass levels run 0 to 15 (the rule's "petals").

| Stone | Scale was | Scale now | Volume was | Volume now | Ratio |
|---|---|---|---|---|---|
| Mass 0, shielded | 1.5 | 1.0 | 278 | 82.5 | 1/3.4 |
| Mass 4, the largest shielded | 2.72 | 1.4 | 1,660 | 226 | 1/7.3 |
| Mass 10, shielded rule | 4.55 | 2.0 | 7,771 | 660 | 1/11.8 |
| the most (Mass 15), shielded rule | 5.6 | 2.5 | 14,488 | 1,289 | 1/11.2 |
| Mass 5, super-shielded | 1.21 | 0.675 | 146 | 25 | 1/5.8 |
| Mass 10, super-shielded | 1.82 | 0.9 | 497 | 60 | 1/8.3 |
| the most, super-shielded | 2.24 | 1.125 | 927 | 117 | 1/7.9 |

One Stoat trail prism holds about 12 (1.5 x 0.75 x 5.5 x `trailVolume` 1.94), so every stone is above one trail prism:
a Mass 0 stone is about 7 of them, the smallest super-shielded stone about 2. The low end is cut least because the
Mass slope carried most of the old size. `superStoneScale` is 0.45 (0.4 before), set with the 1/100 numbers and kept
because the middle point was measured with it; a super stone is still under half a shielded one. The omni crystal's
super prism reads the same numbers.

**The feed is off, not capped.** `prismsPerFeedLevel` 0 is the switch the rule already had. On the feed's own preview a
hole in a crowd swallowed about 34 rival prisms at Mass 0, three levels from one press. The Stoat's Mass now comes only
from Mass crystals, the source every hull has. The hole still counts what it swallows (the stone's `stoneMinSwallowed`
gate and Space 5 Accretion read it), and `FeedLevels`, `StepFeed` and `feedElement` stay for whoever turns it back on.
The Mass card's gauge (`FeedProgress01`) reads empty while it is off. No AI code reads the feed.

### Measured: Brood Rush, the headless judge

`Tools/Compute/evaluators/brood_judge.py`, the real game's C# headless (Amoebius player built from da78f933b9), 3v3,
Legendary AI, intensity 2, hulls Stoat + the card's seven, 6 rounds = 12 matches a set, the same deal and seeds in every
set. Index = the hull's VC + VD over the match's mean; 1.00 is the field, the bar is 0.90 to 1.10. The Stoat sat in 8
matches of each set. The 1/100 and middle sets passed their numbers as in-memory overrides; the shipped sets read
`StoatSlingConfig.asset` itself.

| Set | Stoat mean VC | Stoat index | Stoat rank of 8 | Field mean VC+VD (others) |
|---|---|---|---|---|
| Before, card start (Mass 0) | 2,904 | 0.62 | 4 | 5,511 |
| 1/100, card start | 248 | 0.07 | 8 | 5,823 |
| Middle (overrides), card start | 999 | 0.28 | 6 | 4,921 |
| **Shipped, card start** | 1,044 | **0.29** | 6 | 5,075 |
| Before, Stoat starts at Mass 10 | 46,886 | 3.88 | 1 | 4,904 |
| 1/100, Stoat starts at Mass 10 | 711 | 0.19 | 6 | 5,178 |
| Middle (overrides), Mass 10 | 5,408 | 1.11 | 3 | 5,278 |
| **Shipped, Stoat starts at Mass 10** | 6,176 | **1.37** | 3 | 4,705 |

Before, a Stoat at Mass 10 made 9.6x the field's mean and twice the next hull (Swordfish 1.78); one seat made 80,638.
At the card's start the AI's Stoat was mid-field because the AI takes few crystals; the feed was lifting it during the
match (its stones grew as it ate). Shipped, a Mass 10 Stoat sits near the field's level (see below), and at the card's start (Mass 0,
the AI taking few crystals) it is a weak builder, as the Dolphin, Manta and Rhino AIs are (0.08 to 0.30), so the AI
measure is rough at the low end. The Stoat's win share did not move across the sets (3 or 4 of 8): a Brood Rush win is
the team's broods, not one pilot's volume.

**The same numbers measured twice do not give the same index.** The middle and shipped sets hold the same six numbers
and the same seeds, yet a Mass 10 Stoat read 1.11 (se 0.10) and then 1.37 (se 0.16): the judge is not repeatable run to
run, and 8 seats is a small sample. Read together, a Mass 10 Stoat is at about 1.1 to 1.4 of the field, third of 8
behind the Swordfish (2.9 to 3.0) and the Serpent (1.7) in both runs, where before it was first at 3.88. That is at or
a little above the 0.90 to 1.10 bar, so the stone numbers may need one more small step down once it is hand played.

The shipped sets ran on the game as it was before `bleeding-edge` was merged into the branch (engine 01fd347484, with
the shipped `StoatSlingConfig.asset`): after the merge the Amoebius player no longer builds (29 compile errors in the
fauna stream code, `FaunaStreamWire.cs`, `FaunaPopulationSync.cs`, `VirtualBodyWire.cs`, against the port's Netcode
stand-ins), so the judge cannot run on current `bleeding-edge` until that is fixed.

Not measured: a human Stoat (a player places holes in denser spots than the AI), Fulmen, and any other hull's Mass
game.

Verified outside the editor only (Roslyn compile of both assemblies, `StoatSlingTests` 61 pure tests through a
reflection runner, `author_stoat_assets.py --check`); the hand checks are in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.
