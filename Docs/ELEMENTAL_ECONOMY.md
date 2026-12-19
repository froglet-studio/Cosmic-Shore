# The Elemental Economy

**A vessel debuff MOVES elements; it does not decay them.** Before this change every
vessel-on-vessel elemental debuff in the game was a temporary modifier that faded back to zero
over about four seconds, so a match-long fight over elements changed nothing: what a pilot was
drained they got back, and what an attacker took they never had. A "debuff" was an inconvenience
with a timer on it.

Now every one of them is a **transfer** out of the victim's persistent level, and it lands in
exactly one of three places:

| Form | Who gets the petals | Which verbs | Conserves? |
|---|---|---|---|
| **Steal** | the attacker, immediately | contact — the Squirrel's joust, the Rhino's sword | yes |
| **Eject** | nobody yet: they are knocked out of the hull as free-for-all crystals | ranged — guns, rockets, blasts, the Serpent's rifle; and a rival threading a Butterfly's wormhole (the toll, left on the mouth's surface — `Docs/WORMHOLES.md` §5) | yes |
| **Burn** | nobody, ever — destroyed | a **hostile danger prism**, and nothing else | **no — this is the sink** |

**And every scored hit SILENCES its victim (Oct 2026).** For a time proportional to what the hit is
worth, whether or not they had petals to lose, nothing the victim's abilities do can harm another pilot's vessel, fauna or prisms, and they lay
no new danger: §10 and `Docs/ElementalAbilitySystem/SILENCE.md`.

So elements circulate. Inside a match, lifeform reproduction and spawning are the only **source**,
a hostile danger prism is the only **sink**, and everything in between is pilots trading the same
material back and forth. (Two freestyle TOYS also mint petals - the Wanderway's crystals and the
Element Charger - and both are fenced to Menu_Main; see §2.1.)

---

## 1. The unit: one petal

**One petal = one integer element level = 0.1 normalized = one elemental crystal, of any kind.**

Since 2026-10-26 every elemental crystal is ONE size and worth exactly ONE petal (Garrett;
`Docs/ECOSYSTEM.md` §64), so conservation no longer rests on three numbers agreeing:

- `ResourceSystem.PetalNormalized` is `1f / LevelScale` — the step the HUD flower takes, and the
  step `IncrementLevel` already used.
- `SkimmerAdjustElementLevelByCrystalEffectSO.LevelGainPerCrystal` is `PetalNormalized`, and the
  pickup grants exactly that, reading nothing about the crystal.
- `ElementalCrystalEjector` mints at `ElementalCrystalSetSO.CrystalWorldScale` (3.55), the size of
  every elemental crystal - a heart, an arena scatter, a toy's pickup.

`Tools/Build/check_elemental_economy.py` §2 asserts the flat petal, that the pickup reads no
`lossyScale`, that the retired `levelPerUnitScale` / `maxLevelGainPerCrystal` keys stay off the
pickup asset, and that the ejector mints at the one size; its self-test fires on each.

(Until 2026-10-26 the reward was `lossyScale.x × levelPerUnitScale` (0.1), capped at
`maxLevelGainPerCrystal` (0.5), and the ejector minted at world scale 1 so that `1 × 0.1` was one
petal. Lifeform hearts paid 0.10-0.46 of a level by their authored size, and arena scatters
0.075-0.18.)

**Why the amount is not encoded in the crystal's SIZE.** It never could be now - a crystal is one
petal whatever it looks like. It was always the rule for the ejector: one crystal scaled to what
was taken would have clipped the old 0.5 cap at five petals, a quantity the player can see and a
reward they cannot. Fixed size, variable count.

## 2. The two rules that make it conserve

Both live on the victim (`ResourceSystem.AccrueElementalLoss`), not on the caller, so no call
site can get them wrong.

**Nothing partial ever leaves.** A hit accrues against a pending pool; a petal only comes off the
base level when that pool reaches a *whole* one. The remainder stays pending and is spent by the
next hit, so ten cheap hits take exactly what one dear hit worth the same total takes — proven in
the harness, T2.

This is not tidiness. A Sparrow bullet drains 0.1 of a petal at ninety rounds a second; without
accrual, ejection would have to mint a 0.1-scale speck of a crystal ninety times a second. With
it, emptying a magazine into someone produces **one** crystal. And because a petal is also one
step of the HUD flower, **the flower's step, the crystal, and the loss are the same event** — the
player reads the transfer without being told about it.

**You cannot take what is not there.** The take is clamped to what the victim holds *above resting
level 0*. A stripped pilot has nothing left to give; an attacker can never be handed a petal that
did not exist. The base band **[0, 10] is the pot**, and every transfer is a move inside it.

A consequence worth stating: the deficit band **[−5, 0) is now reachable by transients only** —
the exact mirror of the overcharge rule (only transients reach 10–15), and for the same reason. A
permanent loss bottoms out at empty.
## 2.0 A hull's petals travel with it (2026-10-27)

Element levels are simulated on the machine that OWNS a hull. Any hand-over moves the hull to another machine: the arena
pilot swap (`PilotSwap`), a crew seat change, the Cellular Duel swap. Until 2026-10-27 the new owner simply kept whatever
its own replica held, so crystals the old owner had collected did not come along. Garrett: *"that issue is true for any
vessel swapping situation ... it should be resolved."* It is resolved by `ElementHandover`:
- The owner publishes the hull's **base** levels (`R_VesselActionHandler.NetElementBase`, owner-write, to a hundredth of a
  petal).
- The machine that takes the hull over adopts them, and the latched level-5 unlocks, on gaining ownership, before it
  simulates or publishes anything (`R_VesselElementalAbilityHandler.AdoptHandover`).
- Only the base is petals, so only the base travels, and **the hand-over neither mints nor loses a petal**:
  - a temporary buff ends (a buff is never a transfer);
  - the comeback bonus is recomputed by the new owner;
  - an unsettled fraction of a petal is forgotten, as a re-seed already forgets it (§2), since it was never taken.
- Limit: a crystal collected in the network tick just before the hand-over can miss it.

## 2.1 Where the material comes from — and why a fight can produce none

**The pot starts EMPTY, in every mode.** This is the design, confirmed on the playtest report
below, and it is the direct consequence of *you cannot take what is not there*: a pilot who holds
nothing yields nothing, however hard they are hit.

Measured, so nobody re-derives it:

- **Nothing seeds a pilot's levels at spawn.** `ElementalComebackSystem.ApplyInitialValues` is the
  one path that writes base levels at turn start, and every scene's profile authors
  `InitialMass/Charge/Space/Time: 0` — 21 of the 22 arcade scenes share
  `AstroLeagueComebackProfile`, and SkimRace's own profile is also all zeros. No arcade card
  authors `SO_ArcadeGame.StartingElements` either; that field is the **Arena** per-hull handicap
  (Regatta), and `VesselController.ApplyStartingElements` deliberately leaves a hull with no row
  at rest rather than writing zeros over it.
- **The only base-level GAIN in the game is collecting an ELEMENTAL crystal** (apart from the
  toy, below; the Stoat's feed ships off since 2026-12-19).
  `SkimmerAdjustElementLevelByCrystalEffect` is the single live asset of its type, and it is
  carried by `Resources/ElementalCrystalSet` (so every lifeform heart, and every ejected petal,
  pays it back on pickup) and by the Wanderway toy. `VesselIncrementLevelByCrystalEffect` and
  `VesselAdjustLevelByCrystalEffect` exist as assets and are referenced by **nobody**.
- **The Element Charger toy mints petals directly** (`ResourceSystem.GrantPetals`, 5 per pass,
  `Docs/ToySystem/ARCHITECTURE.md` § "Element Charger"). Like the Wanderway it is a freestyle-only
  source, and the fence is structural rather than a convention: menu vessels are spawned with
  `destroyWithScene: false`, so the menu -> game path despawns every vessel explicitly
  (`SceneLoader.ClearPlayerVesselReferences`) and a match spawns fresh hulls whose levels are
  seeded by that scene. Nothing a pilot charges in the lava lamp reaches a scored match. In a menu
  PARTY those petals are real and stealable - a joust in freestyle moves them like any others -
  which is harmless there because nothing in Menu_Main is scored.
- **The Stoat's feed pays Mass for the prisms its swing holes swallow** (Yash, 2026-12-04;
  `StoatSlingConfigSO.prismsPerFeedLevel`, 10, `feedElement` Mass; `R_VesselActions/STOAT_DIPOLE.md`
  §1b). Every 10 RIVAL prisms a hole swallows (`BlackHole.RivalCapturedCount`: never the Stoat's own
  domain, so its own trail pays nothing) is one whole petal through `ResourceSystem.GrantPetals`, granted
  on the machine that simulates the hull and never while silenced. It is a source in every mode, the
  first in Slingshot, which has no hearts: the petal comes from the arena's prisms, not from a pilot,
  so it mints rather than moves. Queued for Garrett's `/approve`.
  **2026-12-10 (Yash, `Docs/Stoat/MASS_PLAN.md`, `MASS_L5_PLAN.md`):** confirmed at 10 a petal, rival and neutral
  prisms only. A hole that fed on 3 or more also leaves a STONE, one prism of the Stoat's domain sized by its Mass
  petals (×1.5 to ×6.5 a trail prism), shielded; at Mass 5 (Neutron Star) super-shielded, so it is permanent held
  volume no rival can remove short of a sanctioned break. That is an arena-balance effect (net control of space),
  queued for Garrett.
  **2026-12-19 (Yash and Caleb's Brood Rush playtests, `Docs/Stoat/MASS_PLAN.md` last section): the feed ships OFF**
  (`prismsPerFeedLevel` 0). A hole dropped in a dense patch levelled Mass up for free; the Stoat's Mass now comes from
  Mass crystals, as on every other hull. The stones were cut to about 1/100 of their volume the same day.
- **An OMNI crystal grants no levels at all.** It runs the vessel's `vesselCrystalEffects`, and on
  the Sparrow that is `SparrowVesselWardByCrystalEffect` (8 s, warding **every** source) plus
  haptics. Its skimmer container is empty. So in a mode whose only pickups are omni crystals, the
  one thing a crystal does to this economy is make you *immune* to it for eight seconds.

### The on-ramp, per mode

A mode has an on-ramp iff its cell configs' spawn profiles list a lifeform — each drops exactly
one elemental crystal on death (`LifeFormCrystal`). Counts are configs summed across all
intensities, not live populations.

| Heart source | Modes |
|---|---|
| **yes** | Rampage · Wrecking Ball · Bloomrush · The Bends (8 fauna / 36 flora each) · Undertow · Wildlife Liberation (16) · Tollway (12/4) · Dog Fight · Salvo · Broadside (4) · Astro League · Scarab Scramble (3) · Headlong · Redline · Switchback (2) · Brood Rush (1) |
| **NO** | Breakwater · Cleave · Hijack · Regatta · Skein · SkimRace · Joust · Scurry · Freestyle MP · both Duel for the Cell · both Wildlife Blitz |

So the economy is **structurally inert** in the seven "NO" modes — there is no way for a petal to
enter that match — and in the "yes" modes it is inert *until somebody hunts*. Both are the rule
working, not a defect; what they are not is obvious from playing.

### The playtest report this came from

> *"I played a dogfight with the Sparrow and I saw no crystals leave either of our vessels when I
> was hit or hit them with missiles or guns."*

Correct behaviour, end to end. Both pilots sat at 0, so every hit's `AccrueElementalLoss` returned
0 petals and `ElementalCrystalEjector` was never reached. Dog Fight *has* an on-ramp — its Boneyard
scavengers — but a dogfight never uses it, and its crystals are omni.

**The general shape worth carrying: a conserved economy with no starting stake is indistinguishable
from a broken one.** Every piece can be individually correct and the whole thing still does nothing
that a player can see, because the clamp that makes it conserve is also what makes it silent. If a
mode is meant to have a fight over elements in it, its on-ramp has to be something the mode's own
verb reaches — a heart a dogfighter would actually fly through, or crystals that pay levels —
rather than a source that exists in the arena and nothing points at.

## 3. The recovery band: one level per five seconds

`ResourceSystem.elementalRecoveryRate` **0.05 → 0.02**. It still pulls base levels back into
[0, 10] from both ends; it now takes five seconds per level instead of two, so a pilot gets to
enjoy an overcharge and to feel a punishment rather than watching either evaporate.

⚠ **Four prefabs SERIALIZE this field (Sparrow, Squirrel, Rhino, Dolphin) and eight are silent.**
Editing the C# initializer alone splits the fleet in half — the rule-4-i trap, *a silent prefab is
not an unset one*. All five sites moved together and the gate asserts they agree.

## 4. The sink, and the locked rule it does not break

CLAUDE.md's danger-prism rule is **LOCKED**: *danger prisms are not safe to their own domain, and
a danger-prism effect must not GATE on domain.* Nothing here gates. Both branches run for every
vessel that touches the prism; the prism's domain only chooses **how the loss lands**:

- **opposing-domain danger** (someone else's trap, a creature's rods, neutral `Domains.Blue`
  environment mass) → **BURN**. Gone from the match.
- **own-domain danger** (your own trail) → the temporary debuff it always was. You are still
  punished for flying into your own hazard; the arena just does not eat your crystals for it.

It falls this way round because burning is an act of the **world** against a pilot, and a pilot's
own trail is not the world — and because a self-inflicted permanent burn would turn the Squirrel's
Live Wire (Charge 5, 10× energy for skimming danger) into a trap that destroys the levels it pays
out.

**Open question for playtest:** fauna spawn in the cell's *controlling* colour, so a creature's
danger rods burn the pilots who do not control that cell and merely sting the ones who do. That
asymmetry is emergent, not designed. It is either a satisfying reward for territory or a
rich-get-richer problem; only play will say.

**Also worth watching:** the Dolphin's Time-5 Drift Ward wards `DangerPrism` and nothing else,
which now means it wards *the sink*. That is a real and deliberate strengthening of it.

### 4.1 The petal-burn switch: Shipped or Tuned, per cell (Oct 2026, round 11g)

How big the sink bites is now a **per-cell setting**, so the size can be playtested without
overwriting what shipped. Nothing about *who* is punished changes; only *how much*.

| Rule | Where the number lives | Per element, per contact | Per contact (4 elements) |
|---|---|---|---|
| **Shipped** = 0 (default) | `VesselElementalDebuffByDangerPrismEffect.asset` `debuffMagnitude: -0.5` | **5 petals** | 20 petals |
| **Tuned** = 1 | the same asset, `tunedDebuffMagnitude: -0.1` | **1 petal** | 4 petals |

- **The switch is `CellConfigDataSO.PetalBurnRule`** (enum `PetalBurnRule`, `Assets/_Scripts/Data/Enums/PetalBurnRule.cs`).
  The effect reads the live cell through its `cellData` reference (Runtime Cell Data): `cellData.Cell.Config`,
  never `cellData.Config` alone. That field survives a scene load and is cleared only when a Cell enables, so after
  the Swarm cell had been picked, a scene with no Cell would otherwise have kept playing Tuned. It picks the size
  with the pure resolver `PetalBurnRules.Magnitude`. If no cell is live or the reference is unwired, it plays
  Shipped.
- **The Swarm cell (the demo cell) is Tuned.** It is authored by `Tools/Build/author_swarm_fauna.py`
  (`PETAL_BURN_RULE = 1`). The other 61 cell configs author nothing, so they play Shipped.
- **Flip it in one place.** Set `PETAL_BURN_RULE` and re-run the generator, or set the field on
  any Cell Config asset in the inspector (**Stakes ▸ Petal Burn Rule**). If you also change which
  cells are Tuned, update `TUNED_CELLS` in `check_elemental_economy.py` §5. To adopt one rule
  everywhere, change `debuffMagnitude` on the asset; the gate's `EXPECTED_PETALS` and this table move
  with it.
- **The own-domain sting uses the same size.** Under either rule, your own trail applies a temporary
  debuff the same size as the hostile burn (§4). This is the coupling the lab's rules file states.
  The gate fails if the two branches stop sharing one resolved size.
- Settlement is unchanged. The loss accrues in a pending pool and settles in **whole petals**,
  clamped to what is held. While building the switch, the harness found one pre-existing defect.
  `AccrueElementalLoss`'s "nothing left" test had no epsilon, so after nine single-petal losses the
  element held 0.0999999 and its **last petal could never be taken**. Under Shipped's 5-petal bites
  it was rarely reached. Under Tuned it hit every pilot. It is fixed: the test now uses the same
  1e-4 epsilon as the settle. T8 is the negative control: before the fix it counted 9 contacts to
  strip a full element, not 10.

**What each rule does to a pilot.** These numbers come from the Living Ecology lab's stakes
evaluation (`/mnt/project-files/overnight/burn-rules.md`; research branch
`Tools/Ecology/flight/src/60_stakes.js` and `flight/results/stakes_eval.json`). Setup: every
species, 3 pilot styles × 6 seeds × 3 min, starting at 20 petals.

| Petals lost per minute | careless | skilled | aggressive | runs stripped to 0 |
|---|---|---|---|---|
| **Shipped** (5/element) | 3.89 | 0.91 | 10.67 | 42% |
| **Tuned** (1/element) | 3.25 | **0.22** | 6.04 | 21% |

- **Shipped strips a careless pilot fast:** in 5 s against the snap trap, 16 s against the pack,
  20 s against the lurker and 37 s against the stampede.
- **Shipped also strips a skilled pilot:** they lose everything to the lurker in 79 s.
- **Tuned spares skill.** A skilled pilot loses 0.22 petals/min. A careless one still loses 3.25.
- **Most burns were readable either way:** 92-93% were telegraphed. A strike counts as telegraphed
  when the striker showed intent > 0.5 for ≥ 0.25 s before contact.
- **The lab recommends Tuned.** ~~Garrett has not chosen yet, so the shipped value stays and only the
  demo cell plays Tuned.~~ **Decided 2026-10-08: Tuned everywhere.** `CellConfigDataSO.PetalBurnRule`
  defaults to Tuned, so every cell plays 1 petal per element per contact, and so does a scene with no live
  cell. Shipped stays available per cell. `check_elemental_economy.py` §5 requires every cell on Tuned.

QA: `QA-SWARM-ROUND11-7` (Docs/QA/QA_BACKLOG.md).

**Fair burns (Oct 2026).** Two fixes from the lab's fair-burns pass (lab `Tools/Ecology/DISCOVERIES.md`, "Fair
burns", 2026-10-05) took the unread burns left to zero there. Both work the same under Shipped and Tuned.
- **1 s spawn grace.** A danger contact in the first second after a vessel spawns does nothing (no burn, no
  sting, no cooldown started). The clock is `ResourceSystem.SpawnedAt`, stamped by `ResetForPlay` and by the go of
  `StartVessel`. Tune it on the effect asset: `Spawn Grace Seconds` (0 = off).
- **0.4 s wind-up.** A pack hunter's bite, and a pufferfish's puff, lands only after its own intent has shown for
  0.4 s, so a strike never lands in the same moment as its telegraph. Substrate pack:
  `SubstrateSpeciesParams.StrikeWindupS` (Docs/SUBSTRATE_FAUNA.md §9.1). Swarm pack hunter and pufferfish:
  `SwarmFaunaConfigSO.HuntWindupSeconds` / `PuffWindupSeconds`. It composes with the pack's ring hold (6 s,
  decided 2026-10-08): held hunters wind up together after the release.

QA: `QA-FAIR-BURNS-1` (Docs/QA/QA_BACKLOG.md).

## 5. Every hull can now fight for it

The headline requirement — *every vessel needs the ability to debuff other vessels* — was false
for two hulls, in two different ways.

| Hull | Before | Now |
|---|---|---|
| Sparrow | Bullet + 3 missile tiers | eject |
| Urchin | Bullet (spike) | eject |
| Squirrel | Strike (joust overtake) | **steal** |
| Dolphin / Scarab | Debuff (cone / plate, one shared asset) | eject |
| Manta | Debuff (bloom, Mass+Space only) | eject |
| **Rhino** | reported a Strike that **drained nothing** | **steal** — `SwordfishSwordStealBySkimmerEffect` (in the sword's container; runs only for a hit `VesselCombatHitBySword` admits, `stealScale` authored disabled = base magnitude — still true 2026-10-16) |
| **Serpent** | **no anti-vessel verb at all** | **eject** — the sniper cone strips pilots |

The two gaps were not the same kind of gap, and that mattered:

- **The Rhino's was pure wiring.** Its sword already reported a Strike and already called the
  drain; the drain declines Strike (authored per weapon) and no Strike asset named the Rhino. Fixed
  with a second asset of the *existing, proven* `VesselOvertakeBySkimmerEffectSO` type plus one new
  serialized flag, `requireOvertake` — **default true**, so the Squirrel's asset, which does not
  carry the key, deserializes to exactly its old behaviour. The Rhino's authors it off: a blade
  connects on its own terms, and its own combat-hit reporter already prices being faster.
- **The Serpent's was capability.** It has no skimmer, no projectile container and no blast — its
  only weapon is a hitscan that queried *prisms and nothing else*. `StripVessels` sweeps the same
  cone against the live vessel roster, reusing `PrismSpatialIndex.ConeContains` — the same public
  predicate `QueryCone` applies to prisms, with the same apex, axis, range, half-angle and minimum
  path radius. **One cone, one answer**: a pilot the tracer visibly passes through cannot be missed
  by arithmetic that disagrees with the mass around them. It stops where the round stopped, so a
  limited `PierceCount` cannot strip someone standing behind the prism that halted it.

⚠ **The Serpent's magnitude is a placeholder, not a price.** `vesselStripPerElement` (0.1 = one
petal) is authored on `SniperShotAction.asset` rather than derived from Broadside's price table,
because this hull has no priced anti-vessel class yet — *what a sniper round is worth* is part of
the per-vessel Charge pass. Playtest it. Since 2026-12-11 the Serpent's Charge scales it (`stripMultiplierAtFullCharge`,
×1 → ×2: two petals of every element per pilot at Charge 10), read at the shooter's live Charge where the strip is
decided.

## 6. The consequence that will surprise you in playtest

**Losing petals can relock a level-5 upgrade.** `AccrueElementalLoss` goes through `AdjustLevel`,
which emits `OnElementLevelChange`, which drives the HUD flowers, the hull morphs *and* the
replicated `NetElementUnlocks` bits — and those relock below level 4. Under the old decaying
debuff this was nearly unreachable: a temporary modifier faded before it mattered. Now a pilot who
is stripped genuinely loses their upgrade until they earn the levels back.

That is a real escalation of what a debuff *is*, and it is the single most likely source of a
"this feels brutal" playtest note. It is also the thing that makes the economy matter — an element
level is now worth defending — so the dial to reach for is the per-weapon magnitude
(`author_combat_debuff_magnitudes.py`), not the permanence.

Note it interacts with the comeback system in the player's favour: `ElementalComebackSystem`
composites on its own layer and never touches the base, so a stripped pilot who is also losing
still gets their comeback bonus on top.

## 7. What this does NOT do

- **The Charge mapping is untouched, deliberately.** Charge does not yet uniformly own each hull's
  debuff ability; several hulls use one weapon for both destruction and debuff (the Dolphin's
  blast is the clear case), so that is a per-vessel pass rather than a bulk one.
- **The Bends and Undertow** are scored entirely on the Debuff drain, via `requireDebuffableVictim`
  — *the score follows the effect*. That still holds: a warded pilot yields nothing, so no transfer
  and no score, exactly as before. What changed is that a landed bend is now permanent, which makes
  both modes meaningfully harsher. **Wants a playtest.**
- **Ejected crystals are per-peer local objects**, exactly as the food web's crystals are per-peer
  unless a species sets `NetworkSynced`. Two peers can disagree about who collected one. That is
  the platform's existing stance rather than a new compromise; `FloraNetworkSync` is the precedent
  if a mode ever needs them authoritative. **How many** crystals a combat hit ejects is now agreed,
  though. See the next bullet.
- **A combat hit's take is settled once, on the victim's owner (Oct 2026).** Element levels are
  owner state (`NetElementLevels` is owner-write). Every peer replays a combat contact: a human's
  press is replicated, and an AI's guns fire on the server only. So `CombatHitDrain.Apply` routes
  through `ElementalTransfer.ApplyAllAuthoritative`. The machine that owns the SHOOTER (the one
  `StatsManager` scores the hit for) relays the take through `NetworkVesselImpactor` to the
  victim's owner. The owner settles it with `AccrueElementalLoss`, mints the crystals and
  publishes the settled count so every other peer mints the same number. Every other replay moves
  nothing. The route table is `ElementalTransfer.RouteFor` (harness T9,
  `ElementalTransferRouteTests`). Before this, a client shot by an AI kept every petal (the AI's
  rounds never exist on a client), and a human shot by a human lost petals only when their own
  replay of the shot connected.
- **Every anti-vessel transfer is now authoritative, and a steal is paid on the thief's owner (Oct
  2026, follow-up).** The three callers the first pass left settling per peer now go through
  `ElementalTransfer.ApplyAuthoritative` and pass the attacker:

  | Caller | Form | Attacker passed | Elements |
  |---|---|---|---|
  | `SniperShotActionExecutor.StripVessels` | Eject | the Serpent (`_status`); it used to pass none, which routed Local | all four |
  | `VesselElementalDebuffByExplosionEffectSO` | Eject | the blast's `SourceVessel`; an anonymous blast still settles where it ran | the authored list, as a mask (`ElementalTransfer.MaskOf`): the Manta bomb is Mass + Space |
  | `VesselOvertakeBySkimmerEffectSO` (joust, sword) | **Steal** | the thief (the skimmer's vessel) | all four |

  A steal takes two hops, because levels are owner state on BOTH sides. The thief's owner decides
  and relays the take to the victim's owner (`IElementalLossRelay.RelayTakeToOwner`, naming itself
  as the payee). The victim's owner settles it (`ElementalTransfer.SettleTake`: ward, clamp, whole
  petals, masked elements only). It then sends the packed count to the thief's owner
  (`RelayGrantToOwner`), which grants exactly that (`GrantSettled`). No crystals are minted, so
  nothing is published. If the payee despawned in flight, the take ejects instead, so the petals
  stay in play. The one case that does not conserve is an ownership swap (Hijack's pilot swap)
  landing inside that round trip: the grant arrives at a machine that no longer owns the thief and
  is dropped. Before this, every peer took from its own copy of the victim and paid its own copy
  of the thief. Only the victim owner's take and only the thief owner's pay counted, and they were
  decided independently, so a joust could take a petal nobody received or pay one nobody lost.
  **The per-victim anti-spam cooldowns** (`cooldown` on the blast debuff and the overtake) are now
  enforced on the deciding machine, which is the attacker's owner. Two different attackers on two
  machines can therefore each land one inside the same second, where before the victim's own copy
  would have refused the second. The danger-prism burn stays local, and that is correct: prisms sit
  in the same place on every peer, a burn has no attacker, and only the owner's copy of the victim
  counts. Proof: harness T10 (route, payee, mask, grant, offline), with four negative controls
  (steal routed Local again, mask ignored, every replay deciding, a NotOurs replay settling). Each
  one fails T10.
- **The score is decided on the same machine as the drain (Oct 2026).** The three combat-hit
  reporters (`VesselCombatHitByProjectileEffectSO`, `…ByExplosionEffectSO`, `…BySkimmerEffectSO`)
  return early unless `ElementalTransfer.IsDecidedHere(shooter)`. That is the predicate the route
  reads, so a replay of somebody else's shot neither drains nor scores. This closed a real double
  score: see `Assets/_Scripts/Controller/Arcade/DOGFIGHT.md` § Multiplayer.
- **The ally buff stays temporary.** A buff is not a transfer — there is no victim to take it from
  — so making the Squirrel's mirrored overtake buff permanent would mint petals out of nothing and
  break "lifeforms are the only source". Jousting an enemy *moves* material; jousting a friend only
  encourages them.

## 8. Verification

| What | How |
|---|---|
| The transfer arithmetic | `bash Tools/Build/elemental_transfer_harness/run.sh` — compiles the shipped C# against a stub surface and **runs** it. 10 blocks, negative-controlled. T8 is the petal-burn switch (§4.1), on the asset's own numbers. T9 is the networked eject's route table and petal packing (§7). T10 drives the real `ApplyAuthoritative` against fake hulls carrying a fake relay: the steal's route and payee, the element mask, the owner's settle and the thief's grant, and the offline path. The same script type-checks the danger-prism effect SO and `CellConfigDataSO` against `SwitchStubs.cs`. |
| The economy's five invariants | `python3 Tools/Build/check_elemental_economy.py` (`--self-test`: twelve controls, all fire). §5 is the petal-burn switch. |
| The switch's asset half | `python3 Tools/Build/author_petal_burn_rule.py --check` (effect asset) · `python3 Tools/Build/author_swarm_fauna.py --check` (the Swarm cell's `PetalBurnRule: 1`) |
| The drain magnitudes | `python3 Tools/Build/author_combat_debuff_magnitudes.py --check` |
| Standing gates | `check_conditional_compilation` · `check_enum_member_references` · `check_switch_label_collisions` · `check_self_referential_locals` · `check_using_directives` |

**Nothing has been run in the editor.** The harness cannot bind a `MonoBehaviour` base (Roslyn
abandons class-body binding on an unresolved base type), so `ResourceSystem` and the four effect
SOs are type-checked only by the gates above and by reading.

In-editor verification is recorded in the PR body's **Verification status** section, which the
`/qa-backlog` scan picks up — `Docs/UNITY_VERIFICATION_CHECKLIST.md` is superseded and new work
does not get a section there.

**Step 0, and every step below depends on it: GIVE THE VICTIM SOMETHING TO LOSE.** Pilots spawn
at resting level 0 in every mode (§2.1), so a fight between two fresh pilots produces no transfer
at all and that is the clamp working, not a failure. Before testing any of this, have the victim
kill a lifeform and collect its heart until their flowers are visibly off grey — or test in a mode
with flora to graze (Rampage, Wrecking Ball, Bloomrush, The Bends). What a human needs to confirm:

1. **A petal visibly changes hands.** Two pilots, opposing domains. Joust one (Squirrel) — the
   victim's flower steps DOWN one colour and the jouster's steps UP, and neither drifts back
   within five seconds.
2. **A ranged hit ejects.** With a victim holding petals (step 0), shoot them with the Sparrow
   until a flower steps down: exactly one crystal should leave their hull per step, fly along the
   shot, slow to a stop and be collectable by anyone (it wears the lime free-for-all colour). A
   bullet is 0.1 of a petal per element, so ten admitted hits step all four flowers at once and
   eject four crystals; a missile's shockwave tier is a whole petal on each in one go.
3. **The sink burns.** Ram an OPPOSING domain's danger prism — the flower steps down and stays
   down. Ram YOUR OWN danger trail — the flower dips and recovers.
4. **A stripped pilot yields nothing.** Drive a victim back to level 0 and keep hitting them: no
   further crystals, no further steps, and the attacker stops being paid. This is the state every
   pilot STARTS in, so seeing it at spawn is confirmation rather than a bug (§2.1).
5. **The Serpent can fight.** Scope + fire through an opposing pilot: their flowers step down and
   crystals leave their hull.
6. **MPPM two-client**: confirm both peers agree on the flower levels after a joust, and note
   whether they agree on who collected an ejected crystal (they may not — §6).
7. **MPPM host + client, combat (§7, "settled once").** Run Dog Fight with the client's pilot
   holding petals. (a) Let an AI shoot the client: the CLIENT's own flowers step down, and both
   windows show the same number of crystals leave the hull. (b) Host shoots client, then client
   shoots host: in each case the victim's flowers step down on BOTH windows, and only on hits the
   shooter's window scored.

---

## 9. A VESSEL MAY NOT MOVE AN OPPOSING VESSEL, NOR TAKE ITS CONTROLS (Sep 2026)

This is the other half of the economy's design, and it arrived as a playtest call: *"the sparrow
knocks other vessels around. this is not fun to receive. vessels should not be able to move
opponent vessels."*

**The rule.** An offensive act against another pilot may take their **elemental crystals** and
nothing else. The asymmetry is the whole point:

| what a hit takes | can the victim answer it? |
|---|---|
| **petals** (stolen on a contact verb, ejected as free-for-all crystals on a ranged one) | **yes** — the crystals land in the world, so a stripped pilot flies after them, and a thief who banks them is carrying a prize somebody can take back |
| **motion** (a spun heading, a lateral shove) | **no** — flying better cannot undo having been re-aimed, and the pilot's own input is what stops answering |
| **controls** (a muted stick, a shrunk skimmer, a frozen trail spawner) | **no** — same loss, one layer in: the pilot is still flying, and flying no longer does what they asked |

So the economy is not merely *a* thing a weapon may do to a pilot; it is the ONLY thing. The law
landed in two passes and covers both tiers: the MOTION tier went first, on the report quoted
above, and the CONTROL tier went in the same session on *"yes i want all four of those effects
gone as well"*.

### What was removed — the MOTION tier

Four effects broke the rule, across three hulls:

| effect | wired into | what it did |
|---|---|---|
| `VesselSpinBySparrowFullAutoProjectileEffect` | `SparrowFullAutoProjectileImpactContainer`, `SparrowPrismProjectileImpactContainer`, `SparrowExhaustProjectile.prefab` | the Sparrow's guns (both fire modes) snapped a victim's heading onto the impact vector |
| the spin half of `VesselSpinBySkyBurstProjectileEffectSO` | `SparrowSkyBurstProjectileImpactContainer` | the Sparrow's rocket, on a direct hit |
| `VesselSpinByUrchinSpikeProjectileEffect` | `UrchinSpikeProjectileImpactContainer` | the Urchin's spikes |
| `VesselSpinBySkimmerEffect` | `SwordfishForceFieldSkimmerImpactorDataContainer` | the Rhino's sword — a yaw **plus** a lateral `ModifyVelocity` shove |

`VesselTransformer.SpinShip(Vector3)` — a snap re-aim onto a supplied heading — is deleted with
them, because those three effects were its only callers. `VesselGentleSpinByProjectileEffectSO`
and `VesselChangeSpeedByProjectileEffectSO` are deleted too: neither had an asset instance, but
both are the same capability sitting one `[CreateAssetMenu]` away from being wired.

**The rocket could not simply be unwired, and that is worth knowing before touching it.** The spin
and the round's **direct-hit detonation** lived in the SAME effect, and it was the only entry on
that container's `projectileShipEffects` that detonated the round on a vessel — so deleting the
asset would have made a centre-punch, the dearest hit in the game at 30 points, pass through a
pilot without going off. The class is therefore stripped to the detonation and **renamed**
(`VesselDetonateSkyBurstProjectileEffectSO`, asset
`VesselDetonateSparrowSkyBurstProjectileEffect`), because a name that outlives its behaviour is
read as the behaviour. Both `git mv`s carried the `.meta`, so every guid and every container
reference is unchanged.

### What is deliberately NOT removed

- **A vessel deflecting off MASS it flew into.** `Vessel Prism Effects`' bounce and deviation
  (`GentleSpinShip` + `ModifyVelocity`) and the Rhino blade's bounce off a prism it cut are the
  **flight model**, not a weapon. A rival's trail deflecting you is you hitting their wall, which
  a pilot answers by flying around it.
- **A vessel moving ITSELF** — every dash, barrel roll, boost and `SpinAroundAction`. That is
  what an ability is for.
- **The Squirrel's joust explosion and every combat-hit report**, which score and draw without
  touching the victim's motion.

### What was removed — the CONTROL tier

Four more effects took a pilot's **controls** instead of their motion. The motion law did not
reach them, so they were flagged as a separate decision and then removed on the same call:

| effect | wired into | what it took |
|---|---|---|
| `VesselChangeSkimmerSizeBySparrowFullAutoProjectileEffect` | the Sparrow's two gun containers | shrank a **Rhino's** skimmer to 0.7× for 3 s (`vesselTypesToImpact` was Rhino-only) — i.e. its blade |
| `VesselDamageBySkimmerEffect` | `SwordfishForceFieldSkimmerImpactorDataContainer` | muted the victim's `RightStickAction` for 5 s and cancelled the action it was driving |
| `VesselPrismSpawnerCooldownBySkimmerEffect` | `Rhino.prefab` | froze the victim's trail spawner for 10 s |
| `VesselChangeSpeedByExplosionEffect` | `SlowExplosionImpactorDataContainer` → the Rhino's vessel crystal blast (the sword crystal burst stopped spawning a blast 2026-10-08), and the Squirrel's vessel crystal blast | muted `RightStickAction` for 3 s. **Misnamed — it changed no speed at all** |

`ShieldSkimmerScaleConfigSO.ApplyMaxSizeDebuff` is deleted with them (the first row was its only
caller), along with the `_maxScaleMultiplier` / `_isMaxSizeDebuffed` runtime state it wrote, so
`MaxScale` and `PrismMaxScale` are now the authored values.

Three findings came out of the measurement and each is worth more than the removal.

**One of the four had never run.** `VesselPrismSpawnerCooldownBySkimmerEffect`'s only reference
anywhere was a `shipSkimmerEffectsSO` / `vesselSkimmerEffectsSO` prefab-instance override on
`Rhino.prefab` — and **all three of `SkimmerImpactor`'s inline effect lists are commented out**
(the component reads its effects from `skimmerImpactorDataContainer` instead). Unity never prunes
a modification whose property it cannot resolve, so the override survived the refactor that moved
those lists into a container and went on *looking* like wiring for as long as anybody read the
prefab. General rule, the one CLAUDE.md already records for stale `Cell` overrides, met from the
effect side: **a retired serialized key is indistinguishable from live wiring in the YAML, so
"which container holds this?" is the question to ask, never "which prefab mentions it?"**

**A shared config asset made one hit hit everybody.** `ApplyMaxSizeDebuff` mutated the
`ShieldSkimmerScaleConfigSO` instance it was called on, and **ONE asset
(`_SO_Assets/VesselActions/Swordfish/ShieldSkimmerScaleConfig.asset`) drives every Rhino** — so a
Sparrow shooting one pilot shrank every Rhino's blade in the match, and its own doc comment said
so (*"if multiple skimmers share it, they share the debuff too"*). This is the twin of the
`GrowSkimmerActionSO.ApplyMaxSizeDebuff` hazard `Docs/ElementalAbilitySystem/BACKLOG.md` 5.11a
retired, and the reason that row could only delete one of the two: the live one wrote runtime
state rather than a serialized field, which made it *safer* and not *safe*.

**A container can be emptied to nothing, and that is a real gameplay change to state.**
`SlowExplosionImpactorDataContainer` carried exactly one effect and an empty
`explosionPrismEffects`, so it is now empty outright — which means the **Rhino's vessel crystal
blast and the Squirrel's vessel crystal blast have no vessel-facing effect at all** (nor did the
Rhino's sword crystal burst, which stopped spawning a blast 2026-10-08 and is **deleted** outright
since 2026-10-16 — `RhinoSwordCrystalBurstEffectSO`, the effect that also drained ALL the sword's
energy on every elemental petal the blade touched. The sword now collects elemental crystals with
no sword-side effect; the burst LOOK moved to the Rhino's omni-crystal **Surge**,
`SwordfishVesselSurgeByCrystalEffect`, which fills the energy instead of draining it). That is correct under this law and it is a hole rather than a
neutral outcome: if those blasts should reach a pilot, the sanctioned shape is a Debuff-class
combat-hit report plus a drain, exactly as the Dolphin's cone and the Scarab's plate carry
(`ScarabCavitationDebuffByExplosionEffect`), which is a Broadside **pricing** decision through
`Tools/Build/author_combat_debuff_magnitudes.py` rather than a wiring change. The container and
its two prefabs are kept rather than deleted, because a dangling container reference on
`AOESlowExplosion.prefab` / `AOEShieldedRingSpawner.prefab` is worse than an empty one.

What is left behind, reported rather than swept: `ScriptableEventSkimmerDebuffApplied` and
`SkimmerDebuffPayload` now have **no producer** — the channel and `RhinoHUDController`'s
`ShowDebuffTimer` handler were kept, since a SOAP channel with no producer is a wire rather than a
feature and this one is the generic *"a skimmer debuffed you"* vehicle. *(2026-10-16: the channel
ASSET `EventOnSkimmerDebuffApplied` and the HUD handler are now deleted, with the rest of the
Rhino's pre-lockup status cluster — `Docs/ABILITY_LOCKUP.md`. Only the C# event type and payload
survive, with no asset, producer or consumer.)* `ScriptableEventExplosionDebuffApplied` keeps its
producer — the **danger prism**, below.

### Where the line falls: the ARENA is not a weapon

`SparrowDebuffByRhinoDangerPrismEffectSO` muted a pilot's input — the victim's Button2, for 5 s,
on ANY danger prism — on exactly two hulls, the **Sparrow** and the **Grizzly**. It was kept on the
argument below while a danger prism was only ever an arena hazard; the Rhino's Mass L5, **Danger
Afterimages**, made it aimable and so an open design question (2026-10-16), and on **2026-10-17
Garrett deleted it**: *"direct abilities should only steal or strip (for recollection), but if a
player produces danger prisms that is a way for them to remove crystals from the environment."*
Control theft is not an economy form, so the danger prism is **no longer an exception to this
section**: it BURNS petals and nothing takes controls. The effect, its asset and
`EventOnVesselSlowedByRhinoDangerPrism.asset` are gone; the Sparrow's container lost the entry, and
the Grizzly's — which held ONLY the mute and had no danger burn at all — now carries the fleet burn
`VesselElementalDebuffByDangerPrismEffect`. What a danger prism does on contact is now the slow, the
elemental hit (burn if opposing, 4 s debuff if own) and the boost reset. What survives of the
argument is the line itself: a danger prism is a hazard **standing in the world**: it is the risk/reward surface the whole trail
economy is built on (a danger skim pays 10× energy and slams its own owner on contact), and a
pilot answers it by not flying into it. The line this law draws is between the **arena** and a
weapon somebody **aimed at you** — the same line `Vessel Prism Effects`' bounce already sits on.
It is also why the danger prism is the economy's only **burn** sink: the world destroying petals
is a different act from a rival taking them.

### The gate

`Tools/Build/check_vessel_on_vessel_motion.py` (`--self-test`) fails the build if any effect in a
victim-facing family — `Vessel Projectile Effects`, `Vessel Skimmer Effects`,
`Vessel Explosion Effects`, the three whose source is another pilot's weapon — reaches a motion,
attitude **or control** API on the victim (`ModifyVelocity`, `SpinShip`, `GentleSpinShip`,
`FlatSpinShip`, `ApplyRotation`, `SetPose`, `SetInitialSpeed`, `MuteInput`,
`StopShipControllerActions`, `ApplyMaxSizeDebuff`, `StopSpawn`). Deleted members stay on the list
so a revival is caught rather than merely compiling. It is a gate rather than a paragraph because
**the capability is one `[SerializeField]` away from returning**: an effect SO can call the
transformer or the action handler, a designer re-adds it by dropping the asset into a container,
and nothing about that fails to compile or looks wrong on the asset. Each tier was proven against
its own pre-fix tree at **6 findings**, and its self-test carries the prose shapes that must NOT
fire (a commented call, a doc comment naming the API) beside the calls that must — including the
control-theft calls, which moved from the must-NOT list to the must list when the tier fell.

The `Vessel Prism Effects/` family stays outside the gate for the reason above — it is the arena
(the bounce off mass, the danger prism's slow and burn) — so the gate never has to know which hull
laid the prism. Since 2026-10-17 that family holds no input mute either.

### 9b. Opt-in riding: a rival may CHOOSE to ride a Stoat's Skimshell (2026-10-29) — ⚠ FLAGGED FOR GARRETT

**Rule change, proposed by Yash, NOT yet reviewed by Garrett.** The Stoat's Time mode is now the Skim Sling
(`R_VesselActions/STOAT_DIPOLE.md` §1q): the Stoat lays a black/white hole pair and rides the sphere round it (the
Skimshell). Yash's call: *rival vessels CAN choose to ride your Skimshell* — opt-in by the rival, e.g. entering flat and
holding their own input — and it *must never forcibly move an opposing vessel against its will*.

How it stays inside this section's spirit:

| | |
|---|---|
| who decides | the RIVAL. Only a rival that opts in rides (`StoatSkimMath.RivalOptsIn`: the rule is on, the rival holds its own input, and it entered flat, incidence ≤ `grazeAngle`). A rival that does not opt in is never touched — no pull, no pin, no spin. |
| who moves the rival | the rival's OWN executor on its own machine, never the Stoat's and never `BlackHoleVesselPull` (owned holes still move no opposing vessel). Letting go of its own input drops it off at once. |
| what the Stoat gains or takes | nothing from the rival: no petals, no controls. A shared Skimshell is a piece of the arena the Stoat made, used by choice. |

**Status:** the rule ships **OFF** (`StoatSkimConfigSO.rivalRiding = 0`) and is **not wired** — the first playable slice
(branch `stoat/skim-sling`) flies the owner's own vessel only. The hook is `StoatSkimMath.RivalOptsIn` plus the comment at
the owned-hole skip in `BlackHoleVesselPull`. `check_vessel_on_vessel_motion.py` is unchanged and must stay green: a
rival's ride is applied by the rival's own vessel action, never by a victim-facing effect. **Garrett: please confirm or
veto this exception before it is wired.**

---

## 10. SILENCE: a scored hit also buys a window (Oct 2026)

Garrett, 2026-10-20: taking a rival's elements was *"a good deterrent, but it is not protection"*: a
pilot with fewer petals could still strip you back, steal your prisms or break the health prisms of
your ark. So every **scored hit** now silences its victim for what it is worth - its points at ten to
the petal, on four elements, times `secondsPerPetal` (1 s): a bullet 0.4 s, a Strike 3.2 s, a
shockwave 4 s - added to what is left, capped at 8 s (`Resources/VesselSilenceConfig.asset`). It
silences by WORTH, not by the petals that came loose, because the pot starts empty (§2.1): the first
cut silenced only for settled petals, and a Dog Fight between fresh pilots silenced nobody (Garrett's
call, 2026-10-20). While silenced, every ability still works and every control
answers, but nothing the pilot does can harm another pilot's vessel, fauna or prisms, and a prism they
lay or turn dangerous comes out plain. Danger prisms already standing keep their danger, and a burn
never silences.

**It is not a third tier for §9 to forbid.** It moves nothing and mutes no input: the victim flies,
presses and builds their own mass exactly as before. What it removes is the HARM of their abilities,
and it rides on the scored hit itself, never on a separate one.

It is decided where the hit is admitted (`CombatHitDrain.TryAdmit`, on the attacker's owner), so a
warded pilot is never silenced and a hit silences once however many peers replay it. The decider
sends the extension to every peer (`NetworkVesselImpactor.PublishSilence`), because prism damage is
simulated on every peer. A silenced attacker is refused at `TryAdmit` and inside every
`ElementalTransfer` entry point, so the one-to-one between a scored hit and a petal theft holds.

Everything else (the full table of gates, what the player sees, the HUD gap, and **the balancing plan**
that sets these numbers: each hull's AI plateau in its Charge arcade game, then in Broadside (the Charge arena game),
until every hull plateaus at the same score) is in `Docs/ElementalAbilitySystem/SILENCE.md`. Harness
block T11 proves the hit-and-transfer half (`bash Tools/Build/elemental_transfer_harness/run.sh`).
