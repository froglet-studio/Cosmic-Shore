# Fleet Elemental Ability Maps — status + level-5 upgrade proposals

**Status of this doc:** the quantitative layer and the flower display are LIVE fleet-wide
(see §1). Five vessels have an **APPROVED + SHIPPED** map with all four level-5 upgrades
implemented — **Sparrow, Dolphin, Squirrel, Urchin, Manta** (the Manta via the 2026-08 spec
remake; its superseded "Reaper Ray" table is kept below as history); their rows below are the
record, not a proposal, and are not to be re-litigated from the superseded tables kept beside
them. The **Serpent's Charge and Space rows joined that set on 2026-09-16** (the scope + rifle
re-cut; its Mass row and its Time L5 are still proposals). The **Rhino joined it on 2026-10-16**:
all four rows — Sword Steal / Live Wire (was Sword Energy until 2026-10-26), Afterimage / Danger Afterimages, Blade Reach / Breaker
(Breaker shipped first, 2026-10-13), Ramp Spool / Momentum — are **APPROVED + SHIPPED** (Garrett's
design calls in the 2026-10-16 session; nothing on that branch has run in the Unity editor yet). Its
old forcefield/slab proposals are kept below as superseded history. For any row still a proposal,
approve/edit per row; implementation follows the Sparrow pattern (per-shot/per-use
snapshot, gated on `IsUpgradeActive(element)` in the executor, replicated unlock bits, no new
fundamentals).

## 1. What is live on every vessel now

- **Display (required, structural):** any vessel without an authored `ElementalBarsView`
  auto-creates one on its HUD canvas (`ElementalBarsController.CreateDefaultElementBars`), and a
  view with no authored bindings self-populates the standard four flowers
  (`ElementalBarsView.Build`). Placement is stamped fleet-wide from `ElementalBarsConfig`
  (the Squirrel's reference spot). A vessel literally cannot ship without the display.
- **Level economy (vessel-agnostic):** element levels rise by collecting the elemental
  crystals dropped by lifeforms (the adjust effect rides the crystal side), plus comeback
  bonuses. No per-vessel wiring involved.
- **Comeback (REQUIRED in every party game):** `ElementalComebackSystem` is auto-created by
  `MultiplayerMiniGameControllerBase` when a scene lacks one. ALL FOUR elements rise EQUALLY
  by `deficit × SO_ArcadeGame.ComebackRatePerScoreDeficit` (the per-game dial, synced to
  clients via `GameDataSO`; deficit = first-place team aggregate minus yours in the mode's
  scoring stat). The comeback layer can never lift an element above level 10
  (`ResourceSystem.ComebackCeiling`) — earned progression alone reaches the overcharge band.
  The old per-vessel/per-element profile weights are retired; the profile only seeds
  optional initial levels.
- **Quantitative scaling (PARAMETER-addressed):** every element→number mapping is an
  `ElementalFloat` serialized on whatever asset or component owns that number, read through
  `EvaluateLive(status)`. The map asset carries the QUALITATIVE half only — the ability's name
  and description, its input binding, and the level-5 unlock/relock thresholds. The generic
  `ElementalAbilityMapSO.MultiplierAtFullLevel` / `handler.Multiplier(element)` channel was
  **removed on 2026-09-18** (`ELEMENT_SCALING_UNIFICATION.md`), so nothing in this document
  should ever again say "map pinned to 1" — there is no longer a generic multiplier to defend
  against.

**Do not hand-maintain a table of who scales what here.** Ask the tool, which reads the assets
and the code the prefab reaches:

```
/element-ability-table                 # the whole fleet
python3 Tools/Build/element_ability_table.py Squirrel --verbose
python3 Tools/Build/element_ability_table.py --gaps      # only the disagreements
```

It prints, per element: the ability label and its input, every live scaling channel **named by
its field and host asset**, and the level-5 upgrade **with the source line that gates it**. A
hand-written copy of that drifts — this section carried "map pinned 1" for four vessels for a
day after the channel it referred to had been deleted.

### Coverage, 2026-10-16 (measured, `element_ability_table.py`; first taken 2026-09-18)

| Vessel | abilities | scaling wired | L5 gates wired |
|---|---|---|---|
| Dolphin | 4/4 | 4/4 | 4/4 |
| Sparrow | 4/4 | 4/4 | 4/4 |
| Squirrel | 4/4 | 4/4 | 4/4 |  *(Charge scaling filled 2026-09-28 — the joust's STEAL; since 2026-11-11 the least speed a joust needs, `SquirrelJoustSpeed.asset`; see the re-cut below)*
| Urchin | 4/4 | 4/4 | 4/4 |
| Manta | 4/4 | 4/4 | 4/4 |  *(re-measured 2026-11-10: Charge scaled the fuse, `fuseScale` on `MantaStingConfig.asset`, which the tool reads; since 2026-12-11 the fuse is Time's and Charge scales `blastScale`; Soar fills Time L5 since the 2026-11-07 overhaul)*
| Serpent | 4/4 | 4/4 | 3/4 |  *(Mass filled 2026-10-09 — Seed Wall / Lockdown; Time L5 still open)*
| Scarab | 4/4 | 4/4 | 4/4 |  *(recut 2026-10-29: Sun Cores and Core Breaker fill Mass and Space)*
| Rhino | 4/4 | 4/4 | 4/4 | *(was 2/4 · 3/4 · 1/4 — Breaker landed 2026-10-13 on a row with no ability; the other three rows and both missing abilities were designed and shipped 2026-10-16, 0 disagreements)* |
| Grizzly | 4/4 | 3/4 | 3/4 | *(the one vessel `--gaps` still lists — see below)* |
| **Butterfly** | **4/4** | **4/4** | **4/4** | *(added 2026-09-22; `Butterfly.prefab` shipped afterwards and its one-shot builder was retired 2026-10-14)* |
| **Thresher** | **4/4** | **4/4** | **4/4** | *(added 2026-10-08, measured on the branch — prototype; see `R_VesselActions/THRESHER.md`)* |
| **Stoat** | **4/4** | **4/4** | **4/4** | *(own vessel 2026-10-13; the swing alone since 2026-11-21, nothing drawn since 2026-11-22 — Space = **Catch Orbit** (the swing; L5 **Accretion**: stolen prisms grow the ripple +4% each, to +40%), Time = **Timed Slingshot** (the warp; L5 **Chain**, 2026-12-04: a linked swing keeps the last throw's speed, never more than one swing gives; Foresight was deleted 2026-11-21), Charge = **Ripple** (L5 **Siphon**), Mass = **Heavy Hole** passive (the swing hole's pull on prisms ×1 → ×3, every 10 rival or neutral prisms it swallows is one Mass petal, and a hole that fed leaves a shielded stone sized by Mass, 2026-12-10; L5 **Neutron Star**: the stone is super-shielded, which replaced Armoured Wake); omni = **Fulmen**; `R_VesselActions/STOAT.md`, `STOAT_DIPOLE.md` §1e)* |
| **Goby** | 4/4 *(its own, 2026-10-22)* | 4/4 | 3/4 *(Charge has no upgrade yet: open)* | *Garrett, 2026-10-22 (the Goby & Pistol's own kit, no longer the Squirrel's): Charge **Vortex Sting** (ring petals 1 -> 3), Mass **Dens** (x1 -> x2.5; L5 **Fortress**: danger and super-shielded den prisms), Space **Undertow** (pull reach 40 -> 200 u; L5 **Deep Undertow**: shielded too), Time **Quick Jump** (jump 9 s -> 3 s; L5 **Phase Dart**: darts pass through prisms). Written by `author_goby_assets.py` (GOBY_KIT).* |
| **Brittle Star** | **4/4** | **4/4** | **4/4** | *(added 2026-10-14 from the Notion class document — Charge = Ring Detonation, Mass = Creation Mode (a trail per ring corner), Space = Destruction Mode (the five arms) + Fire, Time = Speed Mode (×6); level 5 designed by Shombith 2026-11-03 and wired: Charge Thrown Sabers, Mass Shielded Trail, Space Explosive Rounds, Time Speed Roll — `Docs/Studios/BRITTLE_STAR.md` "Level-5 upgrades")* |
| **Wrasse** | 4/4 | 4/4 | 4/4 | *(added 2026-10-17 as the Kite, renamed the Wrasse, card "Wrasse and Grouper", 2026-10-18 — `ElementalAbilityMaps/Wrasse.asset`, the Sparrow's map unchanged: the Wrasse is the Sparrow hull with the navigator seat, `Controller/Vessel/Crew/KITE_NAVIGATOR.md`; the navigator's own elements are its motes, not this map)* |
| **Meerkat** | **4/4** | **4/4** | **4/4** | *(approved + shipped 2026-10-28: Garrett's design, approved by Yash 2026-10-28 - Space = **Soliton** on RT (the wormhole: its surface area by Space; it swallows prisms at its way in and fires them out as moving prisms; L5 **Steal**), Time = **Faster Ride** passive (every soliton's rush; L5 **Boost Out**), Mass = **Exit Portal** passive (six prisms on a hexagon; L5 **Danger Portal**), Charge = **Sentinel Mode** on Y (sentinels that zap rivals and shield their own prisms; L5 **Six Sentinels**). `R_VesselActions/MEERKAT.md` §8)* |

Everything the tool still flags (`--gaps`, 2026-10-16) is on **one vessel, the Grizzly** — all four
of its rows: every one still carries the RETIRED generic map multiplier (`ELEMENT_SCALING_UNIFICATION.md`),
its Mass (Weapon Systems) changes no number, and its Charge L5 (Battle Sight) is prose with no live
`IsUpgradeActive` gate. The Rhino's Charge and Space rows and the Serpent's Mass, which this paragraph
used to list as the open design gaps, are filled (Rhino 2026-10-16, Serpent 2026-10-09). The open
slots the tool does NOT flag — an `L5 -` on the Serpent's and Manta's Time (the Scarab's Mass and Space were
filled 2026-10-29) — are declared-empty upgrades, not disagreements. The full list, with what each one would cost
to fill, is **`FLEET_GAPS.md`**.

**Re-run the tool rather than reading this table** — it is a transcription and it went stale
inside one merge. The Serpent was 1/4/1/4/0/4 when the table was first written and the scope +
rifle branch landed two abilities, two scaling channels and two L5 gates while this branch was in
review. A count in prose describes the tree on the day it was taken.

### Flight model (not an elemental mapping, but it changes what the Time rows *feel* like)

`VesselTransformer` carries two movement models since 2026-08-15, selected per vessel by
`vectorFlightModel` (default **off**). The scalar model integrates a speed **scalar** along
`Course`, so during a drift the throttle pushes along the SLIDE — squeezing mid-drift digs you
deeper into it. The vector model integrates a world-space velocity and applies thrust along the
**NOSE**. Outside a drift the two are provably the same computation (proof + numeric verification:
`_Scripts/Controller/Vessel/R_VesselActions/SQUIRREL_DRIFT.md` §3.2), so the flag changes behaviour
only inside the drift window.

| Vessel | Model | Drift throttle policy |
|---|---|---|
| **Squirrel** | vector | **Live** — thrust along the nose; aiming out of a slide and squeezing recovers |
| **Dolphin** | **scalar** | — (`holdSpeedWhileDrifting` instead: the drift pins the speed it starts at, so entering a drift at speed costs nothing; vector + `Locked` is the documented alternative, `DOLPHIN_ENERGY_ECONOMY.md` §2a, decided for now 2026-10-17) |
| **Scarab** | vector | Live, own policy (integrator + hard ceiling + Snap Dash) |
| everyone else | scalar | — (bit-identical to before the flag existed) |

Relevant to this document because three Time rows are speed rows: the Squirrel's Time→top-speed
mapping is retired (`ThrottleScalerMultiplier` disabled), the Dolphin's Time reaches speed only via
`CurrentBoostAmount`, and the Scarab's Time IS its throttle ceiling. None of those mappings changed
here — only the direction thrust is applied in.

## 2. Level-5 upgrade proposals (NOT implemented — mark up)

Ground rules used: reuse existing primitives (regular shield, piercing/stop-on-impact,
domain-sparing, steal, danger, the roll) — never SuperShield (no food-web sink), never
timers/decay, gate strictly in the acting system's layer.

### Sparrow — shooter (guns + turret + rockets + afterburner) — SHIPPED

The Sparrow's map has been live since the system landed; only its **TIME** row changed in the
boost redesign (2026-08). Mechanics detail, tuning knobs and the in-editor verification table live
beside the code: `_Scripts/Controller/Vessel/R_VesselActions/SPARROW_AFTERBURNER.md` (TIME) and
`SPARROW_TURRET_STANCE.md` (MASS).

| Element | Quantitative (LIVE) | L5 upgrade (LIVE) |
|---|---|---|
| Charge | skyburst blast radius (authored on the skyburst effect assets, 100→170) | **Domain-Safe Skybursts** — explosions spare your own domain's prisms, and the warhead spares your own domain's wildlife and pilots (one friendly-fire decision for the whole detonation) |
| Mass | turret-fired prism stretch (2.5) | **Shielded Prisms** — prisms fired in the turret stance arrive shielded, with a wider hit sphere (lived at Space 5 in 2026-08 round 4, returned here by design sign-off: MASS owns the substance of what you fire; `Sparrow.asset`, read 2026-10-26 with `element_ability_table.py Sparrow`) |
| Space | **HOLE (2026-09-28)** — gun range is now FIXED (1350 u/s, 257.8 u = 2x the old Space-1 range); SPACE scales nothing on the guns until the row is re-cut (`SPARROW_SPRAY_ACCURACY.md` Round 7) | **Piercing Bullets** — bullets and turret-stance prism rounds pierce through prisms; SPACE owns reach, the armour is Mass 5 |
| Time | boost SPEED (1.5), consumed by `VesselTransformer.CurrentBoostAmount()` | **Elemental Ward** — while boosting, negative `ApplyElementalEffect` calls are dropped, for every debuff source class (`VesselElementalImmunity.wardedSources: All` → `ResourceSystem.IsImmuneTo`) |

**TIME row, changed 2026-08 — do not restore the old design:**

- **Overheat is removed.** The heat resource, `OverheatingActionSO`, `OverheatingActionExecutor`,
  the legacy `OverheatingAction`, and `VesselStatus.IsOverheating` are all deleted; input 7 binds
  straight to the shared `BoostAction.asset`. The boost is now unlimited in duration.
- **The strafing roll dropped to BASE kit** (was the TIME-5 upgrade). `BarrelRollController` lost
  its `IsUpgradeActive(Element.Time)` gate. Still one roll per boost press — and since the boost is
  indefinite, that press only arms the roll for a **0.3 s window** (`rollArmWindowSeconds`), so a
  stick that reaches full deflection later in a long hold no longer spins the vessel. The roll also
  owns the **roll axis** for its duration (`VesselTransformer.BankIntoTurnSuppressed`) so its
  authored `rootRollDegrees` bank is the tilt the pilot actually sees — un-suppressed it landed
  under ~20-25° of opposing bank-into-turn and read backwards.
- **The roll also works in the stationary stance** (2026-08, a later branch). It lost its
  `IsTranslationRestricted` gate too: stopped, the boost gives no speed but the roll still arms on
  the press and still strafes — the stopped Sparrow's dodge. The displacement survives the
  restriction through a narrow per-modifier opt-in
  (`ShipVelocityModifier.ignoresTranslationRestriction`, default false; only the roll sets it), and
  the same stance triples pitch/yaw (`VesselTransformer.restrictedTurnMultiplier`). Neither touches
  the element map. Detail: `R_VesselActions/SPARROW_AFTERBURNER.md` §2.1–2.2.
- **TIME-5 is now Elemental Ward**, and the immunity behind it is a **platform state, not a Sparrow
  feature** — `ResourceSystem.SetElementalDebuffImmunity` /
  `IVesselStatus.IsImmuneToElementalDebuff(source)`, driven declaratively by the shared
  `VesselElementalImmunity` component. The **Serpent holds the same state while stopped, ungated**
  (`WhileTranslationRestricted`). Any vessel or mode can hold it; grants are keyed on the grantor
  so holders can't clear each other. A ward also declares **WHAT it wards** — a mask of
  `ElementalDebuffSources` (`DangerPrism` / `Explosion` / `VesselContact` / `Other`) — because
  "immune to the arena" and "immune to another pilot's weapon" are different promises. The
  Sparrow's and Serpent's wards are `All`; the **Dolphin's is `DangerPrism` alone**
  (`SPARROW_AFTERBURNER.md` §1.1).
- **The danger-trail machinery survives.** `VesselPrismController.EnableDangerMode` /
  `DisableDangerMode` lost their only caller with the overheat executor. Keep them — the Serpent's
  proposed "Venom Wake" below is exactly that machinery reused.


**CHARGE row, changed 2026-09 — the rocket's ECONOMY and its FUZE:**

- **Missiles are no longer crystal-stocked.** They recharge by DESTROYING MASS WITH GUNFIRE
  (**0.01** per prism, so **25 prisms per BASE rocket**, 50 per heavy one, and 100 for a full
  rack — halved from 0.02 later in the same pass) through `VesselRearmOnPrismDestruction` on the
  vessel root, which listens on the prism-destroyed SOAP channel — the only producer that sees all
  five ways a Sparrow destroys a prism, which is what makes it possible to DECLINE four of them in
  one line. Only direct gunfire pays, and its DOMAIN does not matter: a rocket's own blast funding
  the next rocket closes the shoot-to-reload loop on itself, while a colour gate dried the reload
  up in arenas whose mass wears the pilot's own.
- **The omni crystal changed jobs**: it now grants **8 s of elemental-debuff immunity**
  (`VesselTimedElementalWard`, the event-driven sibling of `VesselElementalImmunity`). Checked
  against the mono-vessel-mode rule — none of Dog Fight, Salvo or Wildlife Liberation scores on an
  event a debuff ward can deny, so a warded Sparrow is still fully scoreable.
- **The missile carries a PROXIMITY FUZE** at 20× its own live hit radius (76 u at resting MASS),
  tripping only on an opposing VESSEL or a living FAUNA's heart — never a prism, never flora, never
  its own domain — and a **WARHEAD** blast at 25× the same base (95 u) that debuffs pilots and
  jousts creatures while touching no mass. The arming delay is emergent: the fuze is a multiple of
  the round's CURRENT size and the missile leaves the bay at a twentieth of its grown one.
  Mechanics, geometry table and the balance consequences for Dog Fight and Salvo:
  `_Scripts/Controller/Vessel/R_VesselActions/SPARROW_SKYBURST_BAY.md`.

**MASS row, clarified 2026-08 — the element map is unchanged, the stance beneath it is not:**

The turret stance is now defined as *"a turret shot IS a bullet — you just see a prism flying, and
where the bullet would have been destroyed the prism stays"*. That parity is structural:
`FullAutoBlockShootActionSO` holds a reference to `FullAutoActionSO` and **adopts** its fire rate,
muzzle speed (SPACE-scaled, via the shared `FullAutoActionSO.ResolveSpeed`) and flight time rather
than authoring its own. It had drifted to 14 shots/s at 150 u/s against guns at 30 shots/s at
1500 u/s. **Pierce is the bullets' SPACE-5 gate, on both modes** — below it the shot stops at the
first prism it hits and anchors there, at 5+ it pierces to the end of its path and anchors there;
piercing is not a turret perk. Turret shots also run the bullets' own `ProjectileDamagePrismEffect`;
the self-destroying `DomainCheckProjectilePrismHitEffectSO` that used to sit on that path is deleted.

Two things worth knowing beyond the element map. First, the stance had been firing **invisible**
prisms: the path never called `Prism.Initialize`, so `IsCreationComplete` stayed false,
`BeginGrowthAnimation` early-returned, and every shot lived at `localScale` zero — no visual, and a
zero-volume collider that could not register a hit. Second, the flight is now GPU-side
(`Docs/PRISM_ANIMATION.md` §5 C5 — SHIPPED): the prism is stamped at its end point and the vertex
stage walks it in from the muzzle, while the prism's *carried* `Projectile` does the travelling and
the colliding. MASS itself is untouched: quantitative stretch on the prism's long axis, L5
*Shielded Prisms* — now applied as a pre-`Initialize` flag so the shield is part of the prism's
birth rather than a morph on arrival. Budget note: the cadence fix roughly doubles anchored mass to
~60 prisms/s while held. Detail: `R_VesselActions/SPARROW_TURRET_STANCE.md`.

### Manta — Sting / Kabloom (the bomb ray) — APPROVED + SHIPPED (2026-08-26)

The spec remake replaced the "Reaper Ray" overcharge kit outright (the proposal table below is
kept as history — superseded, do not re-litigate). The shipped map is
`Assets/Resources/ElementalAbilityMaps/Manta.asset`; mechanics detail lives beside the code in
`_Scripts/Controller/Vessel/R_VesselActions/MANTA_STING_KABLOOM.md`, and the mode built on it in
`_Scripts/Controller/Arcade/BLOOMRUSH.md`.

The map as it stands (the 2026-11-07 overhaul, Charge re-cut 2026-11-10; `MANTA_STING_KABLOOM.md` §0 and §0a):

| Element | Ability | Quantitative (authoring home) | L5 upgrade (shipped) |
|---|---|---|---|
| Charge | Sting (passive) | how big every bloom of a bomb is: ×1 at rest → ×1.5 at Charge 10 (`blastScale`, `MantaStingConfig.asset`, snapshotted per bomb at plant). The fuse length it scaled 2026-11-10 → 2026-12-11 moved to Time (`fuseScale`, 20 s → 30 s at Time 10; canon `finding:tempo-leaks`). Until 2026-11-10 it was the petals a bloom knocks out of a rival (×2 at Charge 10), retired as too coarse to tune | **Contagion** — anything caught in a bloom is itself bombed, free |
| Mass | Decoy (passive) | how long a decoy stands (`decoyLifetimeAtFullMass` 2×, `MantaStingConfig.asset`) | **Omni Decoy** — the omni crystal leaves a decoy too |
| Space | Skim (passive) | the skimmer's size (`Manta.prefab` `Skimmer.Scale`, 20 → 40) | **Shield Breaker** — skimming a shielded rival prism pops its shield and makes it explosive |
| Time | Yawstery (Input 12) | cruise ×1.5 (`ThrottleScalerMultiplier`) and soaring ×1.3 (`BoostSpeedMultiplier`) at Time 10, and the shared bomb fuse a plant resets, 20 s → 30 s at Time 10 (`fuseScale`, `MantaStingConfig.asset`, from Charge 2026-12-11) | **Soar** — the boost stays dark until Time 5 |

The table the remake shipped with (2026-08-26), kept as history:

| Element | Ability | Quantitative (authoring home) | L5 upgrade (shipped) |
|---|---|---|---|
| Charge | Sting (passive) | bomb-bay capacity 3→5 at Charge 15 + skim-charge rate (`MantaStingConfig.asset`) | **Contagion** — anything caught in a bloom is itself bombed, free |
| Mass | Yawstery (Input 12) | trail prism VOLUME (`trailVolume` 1→2.5 on the prism controller); turn rate deliberately unscaled | **Shielded Turn Trails** — hard-turn prisms come out shielded |
| Space | Kabloom (passive) | every bloom's scale (`blastScaleAtFullSpace` 1.6) | **No Friendly Fire** — blooms spare allies and allied prisms |
| Time | Soar (Input 13) | max soaring speed (map 1.3 — the authoring home) | *(open)* — **Wake Highway** (boost rings laid while soaring, allies ride them at L5) shipped and was CUT 2026-09 on design direction |

Sting and Kabloom are PASSIVE (Input 0 by design, not unset): planting is grazing, detonation is
a crystal pickup.

*(Filled 2026-11-07: Soar is now the Time L5, so this list is history.)* Open Time L5 — candidates, none approved: **Slipstream** (Soar's wake is a drag-free corridor
allies gain speed inside for a few seconds — the highway idea without a laid ring), **Afterglow**
(a Kabloom cashed while soaring pays a short Soar top-speed surge), or reinstating Wake Highway
once the ring reads as a Manta artefact rather than a track feature. Superseded history:

| Element | Quantitative (old kit) | Old proposed L5 (never implemented) |
|---|---|---|
| Charge | overcharge detonation blast | Domain-Safe Detonation |
| Mass | harvest capacity | Deep Harvest |
| Space | Yawstery turn rate | Wide Wake |
| Time | *(open)* | Held Charge |

### Dolphin — "DolphinDarts" (charge and release) — APPROVED + SHIPPED

The proposal table below was superseded by Garrett's design; the shipped map is
`Assets/Resources/ElementalAbilityMaps/Dolphin.asset`. **The asset is the record — do not
re-litigate from the superseded proposal.**

Mechanics detail lives beside the code, in two files:
`_Scripts/Controller/Vessel/R_VesselActions/DOLPHIN_ENERGY_ECONOMY.md` (energy economy, drift
boost, the four gauges, the skimmer traps) and `DOLPHIN_CRYSTAL_SEEDING.md` (the passive seeding
and the Echo Sight, added 2026-08-14 when the right trigger was freed).

**2026-08-14 — the two abilities swapped which one carries an input.** Charge's crystal seeding
became PASSIVE (a cooldown loop that seeds team crystals into the cell's cytoplasm), which freed
the right trigger for the **Echo Sight**: hold it and every prism inside the blast's current
destruction volume lights up (a zoomed first-person view shipped alongside it and was cut the same
day — the highlight alone carries the ability and it leaves the speed tunnel untouched).
Rationale, placement rules and the FOV-vs-speed-tunnel resolution: `DOLPHIN_CRYSTAL_SEEDING.md`.

**2026-08-17 — the map was re-cut so each element owns one DIMENSION of the one weapon.** The
Dolphin has essentially a single offensive act (bank energy by skimming, fly into a crystal,
release a cone), so the elements were re-assigned to the orthogonal axes of that act rather than
to four loosely-related mechanics:

- **Charge took the Echo Sight AND the blast's THICKNESS** — the capsule's diameter across the
  beam, 0.75× the authored core at the resting level rising to 1.5× at level 10
  (`_coreMultiplierAtRestCharge` / `_coreMultiplierAtFullCharge`). Note this is the fleet's first
  use of `ElementalScaling.MultiplierFromRest`: the pair does NOT anchor at 1 at rest, so the
  authored core is what a MID-charge Dolphin fires and a fresh pilot's beam is deliberately
  thinner. Sight and thickness share the slot because the profile you are widening is the profile
  the sight draws. Its L5 became **Pilot Echo** (vessels inside the volume light up in their own
  domain colour), replacing Twin Seed.
- **Mass took crystal seeding** from Charge — the recharge multiplier moved with it, and on
  2026-12-11 (canon `finding:tempo-leaks`) moved again to **Time** (`cooldownMultiplierAtFullTime`,
  `[FormerlySerializedAs]` on both old names); Mass now scales crystals per seeding
  (`crystalsPerSeedAtFullMass`, 1 → 2). Its L5 is
  **Claimed Seed**: below it the seed is a free-for-all OMNI crystal wearing the lime CTA (your
  own ammunition, standing in open space, for whoever reaches it first); at Mass 5 it lands
  TEAM-locked. **Twin Seed is retired** — the yield is one crystal per cycle at every level.
- **Mass gave up the trail entirely.** `trailVolume` is disabled and `massUpgradeShieldsTrail` is
  off on `Dolphin.prefab`; the Dolphin no longer grows its drift prisms or shields them. (The
  machinery stays. It was the Squirrel's Heavy Trail until the 2026-09-24 re-cut, where the shield
  half became BASE and the flag was renamed `driftShieldsTrail`; the VOLUME half is now live only
  on the Manta.)
- **Space narrowed to REACH only.** It still scales the blast self-similarly through
  `_heightMultiplierAtFullSpace`; what changed is that Charge now moves the capsule diameter on
  top of that, so the three elements own three orthogonal dimensions and none can steal what
  another bought: **energy → gape · Charge → thickness · Space → reach**.
- **Time keeps its quantitative half** (charge fill rate) and its L5 was **re-scoped**
  (2026-08-18) from *Live Current* — 3× energy on danger skims — to **Drift Ward**: while
  drifting the Dolphin holds the general elemental-debuff immunity state **scoped to
  `ElementalDebuffSources.DangerPrism`**, so a danger prism's all-element drain does not land and
  an opposing pilot's blast still does. The drift is already the vessel's signature act and its
  `driftThrottlePolicy` is **Locked** (no acceleration for the drift's duration), so the ward
  is paid for in control rather than in speed. The retired bonus's machinery survives —
  `SkimmerChangeResourceByPrismEffectSO._dangerBonusElement` is simply set back to `None` on
  `DolphinSkimmerChangeResourceByPrismEffect`, so nothing grants it and Time 5 grants exactly
  one upgrade.

The HUD row was re-cut to match — see the table below and `DOLPHIN_CRYSTAL_SEEDING.md`.

The Dolphin's spine is an ENERGY economy: skimming banks energy, hitting a prism halves it,
and hitting a crystal spends it ALL at once to release a blast. Energy sets the blast's GAPE,
and the hull's jaws open to that same angle so the blast is readable before it fires.

The blast's destruction volume is a **capsule sweep**, not a circular cone: its cross-section is
a stadium whose radius is fixed (the width across the beam) and whose LENGTH is what energy
buys, extended along the very axis the jaws open across. So a charged blast is a **fan** — wide
in the jaw plane (4.76° → 23.43°), narrow across it (3.81°) — and the hull's silhouette is
literally the blast's silhouette in that plane, at every charge. Geometry, numbers and the
exact jaw-angle curve: `DOLPHIN_ENERGY_ECONOMY.md` §1 and §3.

| Element | Quantitative (LIVE) | L5 upgrade (LIVE) |
|---|---|---|
| Charge | crystal-blast capsule **THICKNESS** — the width across the beam, `0.75×` the authored `_coreExplosionScale` at the resting level rising to `1.5×` at level 10 (`VesselExplosionByCrystalEffectSO._coreMultiplierAtRestCharge/_coreMultiplierAtFullCharge`, floored by `_minCoreMultiplier`). Total extent across the gape is set by ENERGY, so Charge does not enlarge the blast — it redistributes that extent, trading a long thin beam for a fat round one. Carries the **Echo Sight** on the right trigger (`EchoSightActionSO`) | **Pilot Echo** — the sight lights up VESSELS caught in the same volume, each brightened in its own domain's colours (`EchoSightVesselHighlighter` drives `_ColorMultiplier` on `VesselGraph`; `BlastVolume.Contains` is the CPU transcription of the same predicate the sweep job and the prism shader run) |
| Mass | crystals per seeding ×1 → ×2 at level 10 (`DeployTeamCrystalActionSO.crystalsPerSeedAtFullMass`, fraction carried between cycles, never below 1, `maxLiveSeeded` still caps). The ability is **PASSIVE** — no input; it seeds into the cell's cytoplasm on a loop. Its recharge (×0.5 at level 10, floored by `minCooldown`) is scaled by **Time** since 2026-12-11 (`cooldownMultiplierAtFullTime`, canon `finding:tempo-leaks`) | **Claimed Seed** — the seed lands TEAM-locked instead of as a free-for-all omni crystal (`upgradedCrystalPrefab` = `TeamCrystal.prefab`, plus the `ownDomain` stamp that IS `Crystal.CanBeCollected`'s gate). Below it your ammunition is anyone's |
| Space | crystal-impact blast **REACH** ×2 at level 10 (`VesselExplosionByCrystalEffectSO._heightMultiplierAtFullSpace`). Scales the blast self-similarly (reach and base diameter together) because the half-angle IS baseRadius/height; Charge's thickness multiplier composes on top of it and moves only the capsule diameter | **Clean Blast** — the blast spares the pilot's own domain (`_spaceUpgradeSparesAllies` → `InitializeStruct.AffectSelfOverride`). Below the unlock the cone is indiscriminate, which is what makes sparing allies worth earning |
| Time | boost charge RATE while drifting ×1.5 at level 10 (`ChargeBoostActionSO.chargeRateMultiplierAtFullTime`); since 2026-12-11 also the crystal-seeding recharge ×0.5 at level 10 (`DeployTeamCrystalActionSO.cooldownMultiplierAtFullTime`) | **Drift Ward** — while DRIFTING the vessel holds the general elemental-debuff immunity state **against DANGER PRISMS ONLY** (`VesselElementalImmunity` on the Dolphin root, `condition: WhileDrifting`, `upgradeGate: Time`, `wardedSources: DangerPrism`), so a danger prism's all-element drain does not land. It denies ONLY the elemental drain, and only from the ARENA: an opposing pilot's crystal blast (`ElementalDebuffSources.Explosion`) debuffs a drifting Dolphin normally, which is what keeps The Bends scoreable — unscoped, this ward cancelled that mode's only scoring event for whichever pilot was losing (`BENDS.md`, `SPARROW_AFTERBURNER.md` §1.1). **Verified against the Dolphin's own containers at ship time** (2026-08-18), what still lands on a danger ram is: the slow (`DolphinVesselChangeSpeedByPrism`, `maxSlowStrength 0.5 × dangerSlowMultiplier 3`, duration `1 × 3`), and the halving of banked blast ENERGY (`DolphinVesselChangeResourceByPrismEffect`, `retainedFraction 0.5`) — the ammunition for the cone, so the ward is not a free pass. Banked BOOST is halved too (`DolphinVesselChangeBoostByPrismEffect`), but that effect deliberately skips its pinned-snapshot correction *while drifting* because the running charge loop refills the meter — so inside the ward's own window a ram costs drift-seconds rather than a bank. There is no input mute to deny: `SparrowDebuffByRhinoDangerPrismEffectSO` (which muted the victim's Button2 for 5 s on ANY danger prism, wired only into the Sparrow's and Grizzly's containers, never the Dolphin's) was **deleted 2026-10-17** by Garrett's ruling that control theft is not an economy form — a danger prism BURNS petals and nothing takes controls (`ELEMENTAL_ECONOMY.md` §9, `BACKLOG.md`). The vessel-agnostic state is the extension point; nothing here is Dolphin-specific |

All four map `MultiplierAtFullLevel` **no longer exist** (retired 2026-09-18,
`ELEMENT_SCALING_UNIFICATION.md`) — every scaling above is authored on its
own SO field. That is not cosmetic: `ChargeBoostActionExecutor` was already consuming the generic
Charge multiplier for the boost peak and the generic Time multiplier for the charge rate, while
`VesselTransformer` consumes generic Time for boost SPEED. Reading the map's generic multiplier for
the new abilities would have driven two unrelated parameters off one element. The boost peak is now
flat (Charge was reassigned to crystal seeding); give it its own element + field if it should scale
again.

Superseded proposal (kept for the record): Charge→charge-boost peak / "Shockwave Release",
Mass→trail scale while discharging / "Solid Wake", Space→skimmer scale / "Slipstream",
Time→charge fill rate / "Instant Draw".

### Rhino and Swordfish — the split — APPROVED + SHIPPED 2026-11-07 (unplayed)

Garrett, 2026-11-07: "split the rhino into two vessels: the rhino and a swordfish. the sword fish will be all about
the sword. the rhino will be all about the plow." The **Swordfish** (class 30) carries the whole sword kit of the
section below, unchanged (Energize / Sword Steal, Afterimage / Danger Afterimages, Blade Reach / Shield Breaker, Ramp
Spool / Momentum, the Surge); its hull rams instead of ploughing. The **Rhino** (class 3) is the plough, approved the
same day from the proposal Garrett picked:

| Element | Ability | Parameter | L5 |
|---|---|---|---|
| Charge | **Carry** | how far past its landing point a thrown prism still strikes (0 → 40 u) | **Avalanche** — a strike throws the next prism down the line on, up to 3 more |
| Mass | **Blade** | the plough blade's width across the nose (14 → 40 u) | **Berm** — ploughed prisms land shielded |
| Space | **Furrow** | added to every throw (0 → 20 u); LT / RT steer it (a pull shoves, a hold steers) | **Unstoppable** — the plough moves super-shielded mass |
| Time | **Ramp Spool** | unchanged | **Momentum**, unchanged |

Design + files: `R_VesselActions/RHINO_PLOUGH.md` § "The plough kit", `R_VesselActions/SWORDFISH.md`. Gates
(`element_ability_table.py Rhino` / `Swordfish`): 4/4 scaling and 4/4 L5 gates on both.

**The section below describes the SWORDFISH since 2026-11-07** (it was written for the Rhino).

### Rhino — "Bulldozer" (sword + afterimages + plough + ramp) — APPROVED + SHIPPED 2026-10-16

Garrett's design calls, 2026-10-16 (Breaker on Space 5 was approved and shipped first, 2026-10-13).
All four abilities are passive or gesture-driven. Since 2026-10-17 Charge, Mass and Space are
authored `Input: 13` (`BothSticksAction` — hold both triggers to energize; the swing; the
afterimages follow the energize) so their cards draw the two-trigger chip, and the energize press
lights Charge (the first map entry bound to that input); Time stays `Input: 0` (the passive
sentinel) and its sticks-apart chip is set by `RhinoHUDController`. Nothing here has run in
the Unity editor yet. Detail: `R_VesselActions/RHINO_ENERGY_SWORD.md`,
`RHINO_SWORD_AFTERIMAGE.md`, `RHINO_RAMP_BOOST.md`, `RHINO_PLOUGH.md`.

| Element | Quantitative (LIVE) | L5 upgrade (LIVE) |
|---|---|---|
| Charge | **Energize** (2026-10-26; was *Sword Steal*, and *Sword Energy* before it) — the both-triggers energize, plus how many petals a sword hit takes from a rival vessel, ×1 at rest → ×2.5 at level 10, floored ×1 (`SwordfishSwordStealBySkimmerEffect.stealScale`) | **Sword Steal** (2026-10-26, replaced *Live Wire*) — a sword hit on a rival vessel STEALS its petals; without the upgrade the same petals are ejected as crystals at the strike, so the hit still scores (`VesselOvertakeBySkimmerEffectSO.stealUpgradeElement` = Charge on the Rhino's asset, gated on `IsUpgradeActive`) |
| Mass | **Afterimage** — for 5 s after the energized blade goes out the sword lays prisms in its own shape and pose (one per ≥ 0.3 s and ≥ 6 u of tip travel, ≤ 16 per window, the blade cut into ≤ 6 segments of ≤ 10 u covering 90% of it; `SwordfishSwordAfterimageConfig.asset`, first pass, never played). Mass scales their VOLUME ×1 → ×2.5, floored ×0.25 (`massVolumeMultiplier`), read at the REPLICATED level so every peer lays the same mass. Since 2026-10-17 the Rhino's own blade cuts its own afterimages like any prism once the fleet's 1 s self-trail grace is past, banking 0.04 × Charge each (Garrett: *"not immune to our destruction"*); the hull still ploughs them. Tuning watch: one energize (0.1) plus self-cuts (≤ 16 × ≤ 6 × 0.04) can refill the meter — if playtest finds the loop too strong the lever is energy-per-own-afterimage, not immunity | **Danger Afterimages** — the afterimages are laid as DANGER prisms (`SwordfishSwordAfterimageConfigSO.dangerUpgradeElement`, gated on `IsUpgradeActive(Mass)`, snapshotted per afterimage). A pilot flying into them takes what any danger prism does — the slow, the burn (opposing domain) or 4 s debuff (own), the boost reset; the input mute this row once flagged was deleted 2026-10-17 (`BACKLOG.md`) |
| Space | **Blade Reach** — Space ALONE grows the blade: 24 at rest → 40 at level 10 (`Skimmer.Scale` ElementalFloat on the Rhino's own `ForceFieldSkimmer Variant` instance, eased in by `ShieldSkimmerScaleDriver`); nothing else resizes it since 2026-10-26 (no energy length, no surge burst), and the local pilot's camera pulls back in proportion (`cameraFollowsBladeLength`) | **Shield Breaker** (2026-10-26, replaced *Breaker*, which cut a shielded prism in one slice) — the sword can pop super-shielded prisms at all, still with an energized blade; without it the blade binds (`ShieldSkimmerScaleConfigSO.superShieldUpgradeElement` = Space, gated on `IsUpgradeActive`) |
| Time | **Ramp Spool** — ramp wind-up `accelerationPerSecond` 220 at rest → 550 at level 10, 110 at the −5 floor (`RampBoostActionSO.timeAccelerationMultiplier`, ×1 → ×2.5, floored ×0.5, read live since 2026-10-16 — it was snapshotted at first engage). Time does not raise the ceiling: cruise 50 × `maxBoostMultiplier` 16.8 = 840 u/s | **Momentum** — above 70% of top speed (588 u/s) danger prisms cannot drain the Rhino's elements (`VesselElementalImmunity` on the root, `condition: WhileAboveTopSpeedFraction`, `upgradeGate: Time`, `wardedSources: DangerPrism`), so an opposing pilot's blast still lands. The Time card lights while the ramp is boosting and flashes once when Momentum takes hold (2026-10-17; it was lit only while the ward held) |

**The bulldozer ignores mass — a design statement, not a gap.** The hull carries no
`VesselChangeSpeedByPrismEffect`: ramming costs the Rhino no speed. The hull destroys nothing either
— it PLOUGHS prisms aside (`RhinoPloughPrismEffect`, 2026-10-13) and the ramp keeps climbing
through them. This is recorded in the Time row's description on the map, so it reads as intent.

**Omni crystal — the Surge** (`SwordfishVesselSurgeByCrystalEffect`, replaced
`RhinoVesselChangeResourceByCrystalEffect` 2026-10-16): fills sword energy to 1, bursts the blade,
holds it ENERGIZED for 6 s with no stance and no cost (overriding a cooldown), lends +0.2 normalized
(two levels) to all four elements decaying over the 6 s, and lays afterimages throughout. When it
ends the blade goes out (unless Live Wire and the stance hold it) and the normal 5 s afterimage window
follows. The Rhino crystal EXPLOSION (`RhinoVesselExplosionByCrystalEffect`) is unchanged.

**Superseded proposals (kept for the record, retired 2026-10-16).** The first-pass table proposed
Charge → *forcefield shrink rate* (`GrowSkimmerAction.shrinkRate`, 6→2) / **Unyielding Field**,
Mass → *trail slab max size* / **Armored Slabs**, Space → *forcefield max size*, and Time's
**Fast Pour** (slab growth rate; retired earlier, when Time took the ramp). They were not rejected on
taste: every one of them scaled a mechanic that no longer existed. `GrowSkimmerAction` grew the
retired FORCEFIELD — nothing referenced it once the energy sword replaced the forcefield, and it
was deleted 2026-10-16 with `GrowTrail` / `ZoomOut`. The Trail Slabs (`GrowTrail`) were dead too:
the grow loop never ran (`Begin` cancelled itself) and the shrink loop never ran either (every
scaler already sat at its 1.0 floor), so "slab max size" scaled a number nobody saw — the trail
prism is laid at `BaseScale` (3, 3, 0.5) with `Gap` 2. An upgrade proposed against an ability must
first establish that the ability runs.

### Serpent — scope + rifle (was "Wall-Weaver") — CHARGE + SPACE APPROVED + SHIPPED

Garrett's markup, 2026-09-16: *"when the serpent hold the left trigger it should take on a first
person perspective. the analog control should allow it to zoom in. while in first person mode the
right stick should fire a sniper shot that can destroy supershielded prisms on a long cooldown."*
Element assignment and the right-trigger resolution were confirmed in the same session.

| Element | Quantitative (LIVE) | L5 upgrade (LIVE) |
|---|---|---|
| Charge | **Scope** on LT (the eyepiece; one fixed 12° zoom, no element scaling) — Charge sets the SNIPER's STRIKE: the petals a round knocks out of each opposing pilot, 1 → 2 of every element at Charge 10 (`stripMultiplierAtFullCharge`, `SniperShotAction.asset`). Recut by Garrett 2026-10-30; the recovery it carried until 2026-12-11 (12 s → 5.4 s) moved to Time (canon `finding:tempo-leaks`) | **Hunter's Sight** — while scoped, every rival in range leaves afterimages (one per 0.25 s, each standing 1 s); a sniper round through one strips the real pilot (`ScopeAfterimages`, gated on `IsUpgradeActive(Charge)`). Replaces Pierce: armour is a target from the start |
| Mass | **Seed Wall** — the cloak's super-shielded seed (or the stopped stance's plain-shielded one) grows a symmetric herringbone of 2:1 bricks spaced so shielded octahedra point long vertex at short vertex with half a short side of air; it steals from its EDGE (Space sets the reach; the Space upgrade takes shielded prisms) and keeps growing until the cloak seed's super-shield breaks, or, for the stance's wall, until the Serpent flies again; MASS sets brick SIZE and SPACING together, snapshotted at placement (`SeedWallAction.asset`, ×2 at Mass 10). Every crystal beams to every growing wall's seed and ripples a shield through its wall. Garrett, 2026-10-09 (`R_VesselActions/SERPENT_SEED_WALL.md`) | **Lockdown** — every square hole whose four surrounding bricks have closed is sealed with a flat danger panel the moment its fourth brick lands, an even crack short of the shields (Garrett 2026-10-29; crystals only shield the wall now; replaces the Fortified Wall proposal) |
| Space | **Cloak / Sniper Shot** on RT — the card shows the cloak unscoped and the sniper while the scope is held. The round destroys every hostile prism in its 1.5° cone, super-shielded mass included. Space sets the Seed Wall's steal reach (×1 → ×2) | **Shield Steal** — the Seed Wall also steals opponents' SHIELDED prisms (kept from Deep Focus, whose zoom step was retired; the Space 5 choice is open with Garrett, 2026-10-30) |
| Time | **Solid Fuel Pellets** on A — burn DURATION per pellet: ×1 at rest → ×1.6 at Time 10 (`ConsumeBoostAction.asset`); and, since 2026-12-11, the Sniper Shot's RECOVERY, 12 s → 5.4 s at Time 10 (`cooldownMultiplierAtFullTime`, `SniperShotAction.asset`). Restored 2026-09-25: one press burns one pellet, burns overlap additively, the fuel tank refills at a fixed rate and holds four (`R_VesselActions/SERPENT_FUEL_PELLETS.md`) | **Fifth Pellet** — the pellet costs 0.2 of the tank instead of 0.25, so it holds five; each burns and boosts as before (`ConsumeBoostAction.asset` `upgradeResourceCost`, gated on `IsUpgradeActive(Time)`; Garrett 2026-10-30) |

Retired with the re-cut: the Charge proposal *boost stack potency* / **Venom Wake**, and the Space
proposal *skimmer scale* / **Coil Reach**. `VesselPrismController.EnableDangerMode` is still
caller-less and still worth keeping for a future ability.

**The right trigger is CONTEXTUAL.** It already carried `CloakSeedWallAction`; both actions are now
bound to it and each asks `SniperScopeActionExecutor.IsScoped` whether the context is its own —
scoped fires the rifle, unscoped still cloaks. Neither ability learns about the other's wiring.

**Two platform surfaces came with it and BOTH were unwound on playtest**, which is the part worth
carrying (`_Scripts/Controller/Vessel/R_VesselActions/SERPENT_SNIPER_SCOPE.md` round 4).
`VesselFirstPersonView` — a sibling of `VesselRearView`, the cockpit pose applied at the point of
use, the eye MEASURED off the hull radius — is **deleted**, and
`VesselSpeedTunnel.SetHomeFieldOfViewOverride` is **kept with no caller**, as a guard rather than a
feature. The reason is one finding: *a magnified view is a lever on every motion that reaches it*,
so magnifying the camera the pilot FLIES with multiplies their own turn, the hull's roll and the
speed tunnel's narrowing by the same factor it multiplies the target, and it read as nauseating.
The magnification now lives in a panel beside the flight view (`ScopePipView`, the
`ConnectingArenaPreview` shape), and the zoom is a pure function of the
trigger's own depth — which is also why **Space 5 was re-cut from Steady Eye to Deep Focus**: the
old upgrade existed to switch off a stick-driven zoom bleed that no longer exists. Rule 21's test
sharpens with it: an ability earns the FOV surface only when magnifying the FLIGHT VIEW is the
mechanic, not merely when magnification is.

**One fleet-wide UI fix came out of the same round.** `AbilityLockupView.SetAbilityCooldown`
refused a LOCKED card, so this vessel's recharge — pushed correctly from
`SerpentHUDController` from the day the ability shipped — landed nowhere for three rounds of
playtest, because the Serpent binds 0/4 icons. It now draws (the veil sizes itself on the ability
PLATE, which a locked card has). *An indicator that refuses to draw because its decoration is
missing is indistinguishable from an indicator nobody is driving.*

**It is also the fleet's SECOND force that can break a super-shield**, after the Rhino's energised
blade, using the same sanctioned `DeactivateShields` → `Damage(devastate: true)` sequence.

Drive-by: the Time entry's `Input` was `0` (`FullSpeedStraightAction`) while `ConsumeBoostAction`
rides `Button1Action`. The ability lockup DRAWS each card's control chip from that field, so it was
a wrong glyph, not a stale comment. Corrected to `6`.

### Squirrel — racer (drift + tube) — APPROVED + SHIPPED, **RE-CUT 2026-09-24**

The original proposal table below was superseded by Garrett's markup; the shipped design:

| Element | Quantitative (LIVE) | L5 upgrade (LIVE) |
|---|---|---|
| Charge | skim energy per prism-skimmer collision (map 2.0, `SkimmerBoostPrismEffectSO`) | **Live Wire** — danger prisms grant the 10× energy bonus (the bonus was always-on before; it is now EARNED — below Charge 5 danger prisms pay base energy) |
| Mass | trail prism VOLUME (`trailVolume` ElementalFloat 1→2.5, cube-root per axis) | **Heavy Trail** — trail prisms arrive shielded ONLY while drifting (`massUpgradeShieldsTrail` + `IsDrifting` gate on `VesselPrismController`) |
| Space | skimmer reach (skimmer `Scale` ElementalFloat 15→30 — this mapping predates the doc and was restored to the record). BASE joust (ungated): jousting any lifeform's embedded crystal while moving FASTER than it withers opposing-domain lifeforms (`ILifeFormEntity.Jousted`; rooted flora sit at speed 0 so they're trivially joustable) | **Shepherd** — jousting an OWN-domain lifeform's crystal NOURISHES it (`ILifeFormEntity.Nourish`): a creature's starvation clock resets and its birth counter advances, a plant's growth quota moves toward its next seeding. It pays out as a POPULATION — more of the thing you protected — through every gate an ordinary feed passes, rather than as a bigger individual (it levelled the lifeform up until `Docs/ECOSYSTEM.md §40` retired lifeform levels; see §40.4) |
| Time | boost-ring cooldown ×0.5 at level 10 (`SquirrelTubeActionSO.cooldownMultiplierAtFullTime`) | **Twin Rings** — the tube deploys a second ring (baseline reduced 2→1 ring; `upgradeExtraRings`) |

Removed: Time→top speed (prefab `ThrottleScalerMultiplier` disabled — one parameter per element).

#### The 2026-09-24 re-cut — **SHIPPED**

Every row moved. The organising idea is that each element now owns the thing it is *named* for on
this hull: **Mass creates mass, Time makes you faster, Charge is the threat you carry into a
lifeform, Space is how far your steal reaches.**

| Element | Ability | Input | Quantitative (LIVE) | L5 upgrade (LIVE) |
|---|---|---|---|---|
| **Charge** | **Crystal Joust** | passive | **Since 2026-11-11: the least speed a joust needs, vessel or lifeform, 90 u/s at rest → 45 u/s at level 10** (`SquirrelJoustSpeed.asset` `minimumSpeed`, read at the replicated level; the Charge card's speed gauge marks it; `SQUIRREL_ELEMENT_RECUT.md`). The steal is flat (`stealScale` disabled). Before that: **petals stolen per overtake ×1 → ×2.5** (`VesselOvertakeBySkimmerEffectSO.stealScale`, added 2026-09-28 by design request). Read off the THIEF's REPLICATED level, so every peer moves the same petals. ×1 at rest keeps the priced Strike (0.8 petal per element); ×2.5 at level 10 is 2 whole petals per element. Opponent branch only — the ally buff keeps the base. The Rhino's sword shares the type and authors it disabled | **Shepherd** (moved from Space) — `SquirrelVesselWitherLifeformByCrystalEffect.allyUpgradeElement: 3 → 1`. The upgrade now sits on the ability it upgrades |
| **Mass** | **Boost Ring** (moved from Time) | RT | **Since 2026-12-11 (canon `finding:tempo-leaks`): prisms per ring ×1 → ×1.5, 8 → 12** (`SquirrelTubeActionSO.segmentsMultiplierAtFullMass`, replicated level); the deploy cooldown ×1 → ×0.5 went back to **Time** (`cooldownMultiplierAtFullTime`). Before that: deploy cooldown on Mass | **Twin Rings** — `IsUpgradeActive(Element.Time)` → `Element.Mass` in `SquirrelTubeActionExecutor` |
| **Space** | **Steal** | passive | skimmer `Scale` ElementalFloat 15 → 30, **unchanged** — the sphere IS the steal reach, so the number did not have to move with the label | **Iron Grip** (NEW) — a shielded prism is stolen OUTRIGHT and keeps its armour, instead of only being stripped of the shield |
| **Time** | **Skimming** (moved from Charge) | passive | skim energy per collision ×1 → ×2 (`SkimmerBoostPrismEffectSO.energyMultiplier`, renamed with `[FormerlySerializedAs]`, `element: 1 → 4`) | **Live Wire** — the danger 10× bonus, now element-addressed by the new authored `dangerBonusElement: 4` instead of a hardcoded `Element.Charge` |

**Mass's old row is retired to BASE, not moved.** `trailVolume` is now a fixed **1.35×** on
`Squirrel.prefab` (`Enabled: 0, Value: 1.35` — `ElementalFloat.EvaluateLive` returns `Value`
when disabled, so this needed no code), and the shield gate lost its L5 term:
`massUpgradeShieldsTrail` → **`driftShieldsTrail`** (`[FormerlySerializedAs]`), so **drifting lays
shielded prisms for every pilot at every level**. The Manta's `turnUpgradeShieldsTrail` branch
**keeps** its `IsUpgradeActive(Element.Mass)` gate — that is the Manta's shipped level-5 and
nothing here touches it.

**Four things worth carrying off this branch:**

1. **`superSteal` already existed and nobody passed it.** `PrismTeamManager.Steal`'s third
   parameter had been in the tree the whole time: `!superSteal && IsShielded` → shed the shield
   and return, versus a flip that never clears `IsShielded`. Iron Grip is therefore ~6 lines
   rather than a new mechanic. Super-shielded mass is still refused at every level.
2. **Both effect assets were already Squirrel-only** — `SkimmerBoostPrismEffect.asset` and
   `SkimmerStealPrismEffect.asset` are each referenced by exactly ONE container
   (`SquirrelSkimmerImpactorDataContainer`), *measured*, so rule 8's fork-before-changing was
   satisfied without forking. Both new element fields still default to the old behaviour, so a
   second vessel adopting either asset type is unchanged.
3. **A moved ability drags its HUD gauge with it**, and on this hull every icon carried a second
   binding: `boostFill` (skim gauge) Charge → **Time**, `tubeCooldownIcon` Time → **Mass**,
   `impactIcon` (joust + crystal flash) Space → **Charge**. `SetTubeCooldownReady` also had to
   move its `SetAbilityCooldown(Element.Time, …)` to `Element.Mass` — the veil is addressed by
   ELEMENT, so a moved ability with an un-moved cooldown call draws its recharge on a stranger's
   card.
4. **Two bindings were retired rather than re-homed.** `driftButtonIcon` (the drift sprite/lean)
   was sitting on the card the Boost Ring now occupies, and the drift is core flight with no
   element — so it goes, along with its three SOAP subscriptions. `overheatIcon` went with it:
   `SetOverheatHeat`/`JuiceOverheat*` have had **no callers** since the Sparrow's overheat
   mechanic was deleted, so that card had been showing a gauge nothing drove. ⚠ **Stated cost:
   the Squirrel now has no drift readout on the HUD at all** — `ElementalBarsView.JuiceDriftStart`
   exists, is fully written and is ALSO dead (no callers anywhere), so if drift feedback is wanted
   back it is one line in `SquirrelHUDController` pointing at the petal flowers instead of
   at an ability icon.

HUD: the shared upgrade-highlight system (`VesselHUDView.abilityIcons` + base
`VesselHUDController` subscribing `OnUpgradeStateChanged`) is wired on the Squirrel's four
icons (joust impact / ring cooldown / steal / skim gauge); other vessels adopt by filling their
view's `abilityIcons` bindings — no code.

### Urchin — chain spikes + trail rider — APPROVED + SHIPPED (2026-08-15, RE-CUT 2026-08-18)

The Urchin's revival. Both of its signature mechanics survived in the tree **unwired rather than
deleted**, and the map was approved this session against what they actually do. The shipped map is
`Assets/Resources/ElementalAbilityMaps/Urchin.asset` — **the asset is the record.**

Mechanics detail lives beside the code, in two files:
`_Scripts/Controller/Vessel/R_VesselActions/URCHIN_CHAIN_SPIKES.md` (the cascade, its three brakes,
the 2023 historical record, the determinism fix, the collider budget) and `URCHIN_TRAIL_RIDER.md`
(attach/ride/slip, and the platform attach-guard it required).

The Urchin's spine is **conversion, never destruction**: a spike embeds in a prism, *steals* it
(domain flip, mass conserved), then fires its own `LoadedGun` out of the converted mass — and the
ride does the same thing on contact, growing your own trail under you and stealing an enemy's as
you pass. So SPACE and CHARGE are the two axes of the cascade (how far it reaches, how deep it
runs), MASS is what a ridden prism gains, and TIME is the escape.

**The 2026-12-11 rework (rw-urchin-1xe8jv, Garrett; design `URCHIN_REWORK.md`).** The table below this
one is history. The Urchin now flies the one-thumb sphere (RT/LT throttle, left stick, face buttons) and its
kit is:

| Element | Ability (Input) | Quantitative (LIVE) | L5 upgrade (LIVE) |
|---|---|---|---|
| Charge | **Burst** (`Button4Action` 14, Y) | spike counts: the burst and every chain volley (`UrchinSpikeActionSO.ChargedSpikeCount`, `ResolveChainVolley`, by the replicated Charge level) and chain depth | **Lime Sense** - the local pilot's screen edge glows lime while a rival vessel or creature is in shot range (`UrchinSnipeActionExecutor.TickLimeSense`, `PostProcessingManager.SetSenseVignette`) |
| Mass | **Make Trail** (`Button2Action` 7, B) | profile growth of your own prisms as you ride (`GunVesselTransformer.growthAmount` with `growProfile`) | **Mend** - pressed while riding with a gap ahead, it restores the gap instead of laying a track; the gap shows as ghosts first (`GunVesselTransformer.MendGapAhead`, `Prism.SetGhostPreview`) |
| Space | **Snipe** (`Button3Action` 8, X, riding only) | reach of every spike, Snipe and Burst (`UrchinSpikeActionSO.chargeRangeMultiplier`, element Space) | **Turncoat** - an omni crystal a spike touches is the shooter's team crystal for 10 s (`UrchinTurncoatByProjectileCrystalEffectSO`, `OmniCrystalImpactor.TurnCoat`) |
| Time | **Roll** (`Button1Action` 6, A; latch by contact) | ghost duration and ride speed | **Slipstream** - unchanged |

Omni crystal: fires the energy volley that steals and hits stored (`UrchinEnergyVolleyByCrystalEffectSO`).
Reinforced Wake (Mass 5 shields) and Long Haul (Space 5) are retired.

**The 2026-08-18 re-cut.** The two spike abilities were MERGED onto one trigger (a tap is the
aimed shotgun, a hold-and-release is the omni burst, sized by the hold), which freed the left
trigger for a new ability — the **Track Projector**, a straight stretch of rideable trail laid in
front of the nose so the Urchin has something to grind in open space. Element ownership moved with
them: CHARGE now owns the whole weapon (a charge-up mechanic on the charge element, with the reach
dial it inherited from SPACE), and SPACE — reach — owns the track's LENGTH. Mass and Time are
unchanged.

| Element | Ability (Input) | Quantitative (LIVE) | L5 upgrade (LIVE) |
|---|---|---|---|
| Charge | **Chain Spikes** (`RightStickAction` 1) | the WEAPON — cascade **DEPTH** (`UrchinSpikeActionSO.ResolveGenerations`, linear in `GetLevel(Element.Charge)` between the asset's authored pair, clamped `[0, 4]`) and spike **REACH** (muzzle speed × the map multiplier, 2.5 at level 10, floor 0.4, carried down the whole cascade by `Projectile.ChainRangeScale`) | **Overcharge** — the cascade gains a generation (`chainsOnChargeUpgrade`) AND `ChainRangeFalloff` becomes 1, so it runs deeper and stops losing reach as it spreads. The merge merged the upgrades too: this is the old CHARGE-5 "Overcharge" and SPACE-5 "Deep Cascade" as two halves of one idea |
| Mass | **Trail Rider** (`Input 0` — **PASSIVE**, contact-driven) | volume each friendly prism gains as you ride over it (`GunVesselTransformer.growthAmount`, `ElementalFloat` 0.6→1.2, read with `EvaluateLive`) | **Reinforced Wake** — prisms grown while riding arrive **shielded**; since a shielded prism pays double ride-ammo, a fortified lap funds the next one |
| Space | **Track Projector** (`LeftStickAction` 2) | track **LENGTH** — world units of single-lane trail laid ahead of the nose (`UrchinTrackActionSO.ResolveLength`, authored 100 u × `lengthMultiplierAtFullSpace` 2 at level 10, floored 0.4) | **Long Haul** — the projection runs a further authored 100 u (`upgradeExtraLength`). A longer rail is a longer grind: more ammo recharged, more prisms grown, more speed carried off the far end |
| Time | **Slip** (`Button2Action` 7) | ghost duration — how long the hull phases out after letting go (`UrchinSlipActionSO`, 0.6 s→1.6 s, extrapolated across `[-5, 15]`) | **Slipstream** — hostile trail is ridden at **friendly** speed. `Urchin.prefab` authors `FriendlyTerrainSpeed 150` against `HostileTerrainSpeed 10`, so this is the largest single number in the vessel |

Notes that matter when retuning:

- **Trail Rider is bound to no input event on purpose.** It fires on contact, so
  `R_VesselActionHandler.CollectBoundActions` can never resolve it — the same lesson the Dolphin's
  passive Charge seeding records from the other side. Its behaviour lives in `GunVesselTransformer`
  and `VesselAttachPrismEffectSO`, which the vessel holds directly.
- **CHARGE's depth does NOT come off the map multiplier.** It reads the integer level; the map's
  2.5 is the REACH multiplier. Two dials on one element is a deliberate exception the merge
  forced — the weapon is one ability now, and "how far it reaches" and "how deep it runs" are the
  two coordinates of one cascade, not two unrelated parameters. Retune them apart: depth on the
  asset's authored pair (`generationsAtRestingCharge` / `generationsAtFullCharge`), reach on the
  map entry.
- **CHARGE's reach is the only quantitative value that has to travel.** A cascade can outlive the
  pilot who started it (dead, respawned, across the cell), so the reach is stamped onto the gun →
  onto each projectile → onto that spike's own `LoadedGun`. Nothing in a cascade ever looks back up
  at the vessel. (It was read off SPACE until the merge; the read moved, the plumbing did not.)
- **The two spike abilities are now ONE asset** (`UrchinSpikeAction.asset`). `UrchinSpikeVolleyAction`
  and `UrchinSpikeBarrageAction` are retired — the same SO type still carries both patterns, but the
  tap pattern and the charged pattern are two fields of one ability rather than two assets bound to
  two triggers.
- **The track's cooldown is deliberately NOT elemental.** TIME is Slip's on this vessel, and a
  second Time consumer would be a double-dip on one parameter. It is authored 20 s —
  the Squirrel boost ring's cooldown, matched so the fleet's two "place a structure" abilities
  share one cadence.
- **All four L5 gates read `IsUpgradeActive(element)`** — the replicated unlock bit. Every one of
  them changes the prismscape (reach, depth, shielded prisms, ride speed), so a local level read
  desyncs it.

Shipping it also required one **platform** change, recorded here because it is not Urchin-only:
`VesselDamagePrismEffectSO` declines while `IVesselStatus.IsAttached` (`skipWhileAttached`,
default on). Riding a trail and ramming it are the same collision through one flat effect list, so
any attaching vessel destroys the prism it latched onto — the 2023 "urchin destroys the first
block" bug. See `URCHIN_TRAIL_RIDER.md` § "The platform change".

### Scarab — the Rocket League vessel (throttle + drift + dash + ball/switch economy) — AUTHORED (2026-08-15)

`VesselClassType.Scarab = 12` exists and `Assets/Resources/ElementalAbilityMaps/Scarab.asset` is
**authored** — this table is the shipped map, not a proposal. Full design — controls, the
player-generated multi-ball model, the switch, the crystal→ball economy, the four-lane
"quadrality" rationale, ecology retune and registration checklist — lives in
`_Scripts/Controller/Vessel/R_VesselActions/SCARAB.md`. Rows come from Garrett's markup of
2026-08-15, when the pattern was still "pin the map multiplier to 1 wherever an authored field
carries the scaling" (the Dolphin pattern) — that generic channel is gone as of 2026-09-18, so
every row below is simply an authored field now; **Space is the exception** — `ScarabBallForge` is a `static class` and can hold
no serialized field, so its carrier is a `static readonly ElementalFloat` in C#
(`BallSizeScale`, ×1 → ×4 floored ×0.5). It is the one row `element_ability_table.py` cannot see,
because that tool reads assets.

> **RECUT 2026-10-29 (Garrett).** The table below is the shipped map now; the 2026-08-15 rows it replaced
> (Charge = blast cooldown + Cavitation Shear, Space = forged ball size, Mass 5 = Armored Switch) are in git history.
> The Ball Forge is the OMNI crystal ability (no element sizes a forged ball) and the Drift has a core card.

| Element | Ability | Quantitative | L5 upgrade |
|---|---|---|---|
| Charge | **Shove** (the dash's plate; the class is still `ScarabCavitationBlast`) | **since 2026-12-11 the plate's WIDTH**, ×1 → **×1.5 at L10** (`plateRadiusScale` on `Scarab.prefab`, read at the replicated level when the plate fires; canon finding:tempo-leaks). From 2026-11-11 to 2026-12-10 Charge was the shove's cooldown, which now reads **Time** with the same numbers: 4.25 s at rest → **2.125 s at L10** (2.5 → 1.25 until 2026-11-19, when the Broadside judge put the knee at 4.25 s) (`cooldownSeconds` × `cooldownScale` ×1 → ×0.5, floored ×0.25, on `Scarab.prefab`'s `ScarabCavitationBlast`, read at the replicated level and snapshotted when the plate fires); the debuff is the flat price. 2026-10-29 to 2026-11-10 it was the debuff, ×1 → ×2.5 (`magnitudeAtFullCharge`), retired as too coarse to tune | **Backdraft** — the plate claims its mirror image behind the hull: push AND pull, the cylinder doubled (`ScarabCavitationBlast.PlateMirrors`, per fire) |
| Mass | **Switch** | the payout **dais** size (`switchScale` ElementalFloat 1→2.5 on the radius the rosette is built on; the ring's mouth is flat since 2026-12-11, canon finding:scarab-swapped — it was the ring aperture before) | **Sun Cores** — a scored switch's dais rises WITH its super-shielded suns (`ScarabSwitch.LaysDaisElement`, snapshot at placement) |
| Space | **Nucleus Seeding** (balls of your domain embedded in the nucleus membrane) | seeded **ball size**, ×1 → **×4 at L10** (`ScarabBallForge.SizeScaleFor`, a `static readonly ElementalFloat`) | **Core Breaker** — your balls destroy super-shielded prisms and fly on (`AstroLeagueBall` replicated stamp, set when the ball is seeded or forged) |
| Time | **Throttle** | top speed of the throttle ramp (`ThrottleScalerMultiplier` 1→1.5; shipped band 216 → 324); since 2026-12-11 also the **shove's recharge**, 4.25 s → 2.125 s at L10 (`ScarabCavitationBlast.cooldownScale`, moved from Charge) | **Snap Dash** — 500 u/s along the nose (5× the old 100), 5 s cooldown. Since 2026-12-31 a full-wind launch fires it (LT back roll, then RT; `SCARAB.md` §3.12, for play test); a double-tap in the "Unity Today" style |

**The right-stick dash is base kit and has no cooldown** — it is not a map row. Only the
cavitation blast riding it is paced, by Time since 2026-12-11 (it was the Charge row). Snap Dash is the *throttle's*
upgrade, not the dash's; do not conflate them.

Superseded passes (kept for the record): the vessel was "Mantis", Astro-League-only, with a single
mode ball launched by a cavitation cone and a braking wall on the A button — Surgical Strike /
Ablative Wake / Deep Wall / Hair Trigger. A second pass proposed Charge = ball-generation energy
with **Split Shot**, Mass with **Second Pass**, and Space = juke reach. **The 2026-08-15 markup is
the record; do not re-litigate from a superseded pass.**

### Thresher — the wrecking ball (chain + ball + plant) — APPROVED + SHIPPED (2026-10-08)

Approved by Garrett on 2026-10-08 (element map and all four level-5s). A prototype hull; the
mechanic and every dial are in `Assets/_Scripts/Controller/Vessel/R_VesselActions/THRESHER.md`.
One parameter per element, each an `ElementalFloat` on `ThresherConfigSO` read with
`EvaluateReplicated` (every peer simulates the ball):

| Element | Ability (input) | Scales | Level 5 | Gated at |
|---|---|---|---|---|
| Charge | **Wrecking Ball** (passive) — the ball and chain also reach enemy vessels: a scored Strike that steals petals | smash speed ×1 → ×0.6 (turns red on a lazier swing) and, since 2026-12-11, the largest blast the chain's bank can buy ×4 → ×8 diameter | **Magnet** — the free ball is drawn toward the nearest enemy vessel | `ThresherExecutor.MagnetActive` |
| Mass | **Mass Mode** (A, toggle; spawns on) — the ball steals rival prisms, shields its own, lays a trail and banks the chain's energy instead of exploding | Mass Mode trail prism size ×1 → ×2 | **Armoured Trail** — those trail prisms are laid shielded | `ThresherExecutor.ArmouredTrailActive` |
| Space | **Winch** (RT) — the chain, taut or slack, slices rivals and shields own mass; the Space card shows the banked explosion radius | how far the slack chain lets the ball out ×1 → ×1.4 (since 2026-12-11; was the largest blast) | **Breaker** — a red ball's direct hit destroys super-shielded prisms | `ThresherExecutor.BreakerActive` |
| Time | **Plant** (LT) — a fast spin hands the camera to the launch view; LT up launches from the chosen point | orbit spin-up rate and cap ×1 → ×1.75 (how fast it winds up to launch) | **open (design needed)** — "Perfect Release" retired 2026-10-13: every aimed launch now leaves ×4.8 (`launchBoost`), so the timing reward it was is gone | — (gate deleted) |

Re-cut 2026-10-13 (round 3, Garrett's spec). Retired with their gates: Charge "Lit", Mass "Wrecker",
Space "Reaper Chain", Time "Slingshot"; Charge no longer scales the explosion, Mass the ball's weight,
or Space the chain's reach.

**One L5 per element** (rule 26): the hull is a Squirrel clone, and the Squirrel's skimmer and
vessel containers gate their own upgrades on Charge/Space/Time (steal, overtake, crystal blast,
lifeform wither, danger skim bonus). The Thresher runs forked containers
(`ThresherImpactorDataContainer`, `ThresherSkimmerImpactorDataContainer`,
`ThresherSkimmerBoostPrismEffect`) without them, and its skimmer's Space scaling is off.

### Stoat — the field dipole + pathfinder (round 15) — ALL FOUR APPROVED + SHIPPED (2026-10-13)

> **Removed 2026-11-02 (Yash): the Stoat flies the orbit alone; Mass and Gate mode are gone from the kit** (`Docs/Studios/STOAT_FIELD_TRAJECTORY_PARKED.md`). Today's map: Space = Catch Orbit (orbit radius ×1 → ×1.4), Time = Timed Slingshot (the warp ×2.7 → ×5.6), Charge = Ripple (reach ×1 → ×2), Mass = **Heavy Launch** (the launch's kick ×1 → ×2.5; L5 Armoured Wake shields the launch's trail). Space's L5 Accretion is re-homed onto the orbit (`stoat/complete`, 2026-11-02): rival prisms that fall into the attractor while you orbit are stolen, each +4% to that pair's ripple reach, to +40% — **awaiting Garrett's sign-off**. The omni crystal is Fulmen (Overclock's code and asset are parked, not deleted: `author_stoat_assets.py` / `author_angler_assets.py` still reference its guid). This section is the removed kit's record.

Approved 2026-10-09: **Space = Field Dipole** (LT/RT; Space sizes both poles ×1 → ×2), **Time = Pathfinder**
(passive; Time scales the warp boost ×2.5 → ×5). The rest was decided by Garrett on 2026-10-13 against the
proposals below, and shipped the same day (`_Scripts/Controller/Vessel/R_VesselActions/STOAT_DIPOLE.md` §1a–§1e):

| Slot | Proposed | **Decided (2026-10-13)** |
|---|---|---|
| Mass ability | Accretion; Ballast on X; trail size | **Mass / Time Mode** on B: Mass mode = the dipole + a THICK trail (Mass ×3 → ×6 height); Time mode = (2026-10-14) the studio's catch-sling on the triggers — a lighter pair laid ahead, detection and orbit rings in place of the path, caught as you pass, its kick TIMED to a 90° release. "Accretion is great for a space ability and upgrade" — it moved to Space 5 |
| Charge ability | Annihilation blast; throat shear | **Ripple** — the blast, re-scoped: "charge should always be focused on anti vessel/fauna gameplay … only kill fauna and strip elements from vessels … a cool space time ripple". No prisms. Charge scales its reach ×1 → ×2 |
| Omni crystal | **Overclock**; Lodestone; ward | **Overclock** (the recommendation, 6 s of full boost) |
| Time L5 | Slipstream; Foresight | **Foresight** — rivals' predicted paths, in their domain colours |
| Charge L5 | Pair production (prisms) | **Siphon** — the ripple's stripped petals come to the Stoat (anti-vessel, per the Charge brief; pair production was a prism effect) |
| Mass L5 | Event horizon (with Accretion) | **Armoured Wake** — Mass-mode prisms arrive shielded (the Butterfly's Mass-mode L5 shape) |
| Space L5 | Theft (shipped) | **Accretion**, with Theft fused in: swallowed prisms are stolen AND grow the poles (rule 28: one element, one L5) |

Claude's calls inside those decisions, each recorded in STOAT_DIPOLE.md and open to retune: the 90° window's width
(±15°, 30° falloff, a fifth of the kick outside it), the Mass-mode thickness numbers, the ripple's reach formula and
its one petal per element, B as the mode button, Siphon and Armoured Wake as the two L5s the brief left open.

### Brittle Star — modes + five turrets + ring detonation — ABILITIES SHIPPED, L5 WIRED (designed by Shombith 2026-11-03; the proposals below predate it)

The four abilities are the class document's (Notion "Class - Brittle Star"), mapped by its own element personas:
**Charge = Ring Detonation** (Rolling Thunder: "larger projectile size and larger AOE on support ring detonation"),
**Mass = Creation Mode** (Fabricator: "increased block size in creation mode"), **Space = Destruction Mode + Fire**
(Hunter: "increased shot range"; its "nudge intensity" retired with knockback under the LOCKED PvP rule), **Time = Speed
Mode** (Zephyr: "increased movement speed bonus in speed mode"). The document names **no level-5 upgrades**, so all four
slots are open (empty `UpgradeLabel`) — proposals, NOT implemented, for mark-up:

| Slot | Proposal A | Proposal B |
|---|---|---|
| Charge L5 | **Chain Reaction** — the disk's edge sets off a second, smaller ring explosion where it ends | **Domain-Safe Ring** — the disk spares your own domain's mass (the Sparrow's Charge 5 shape) |
| Mass L5 | **Shielded Corners** — the corner trails arrive shielded | **Webbing** — every fifth block bridges to the next corner |
| Space L5 | **Piercing Arms** — the arms' rounds pass through the first prism (the Sparrow's Space 5) | **Long Arms** — the arms' range ×1.25 |
| Time L5 | **Afterburner Ring** — a thrown ring inherits Speed Mode's speed and fuses later | **Quick Build** — instant ring rebuild |

### Meerkat ("Meerkats") — the soliton maker, a dynamic-seat crew vessel — element definition LOCKED (Garrett, 2026-10-28); building it is Yash's

Garrett, 2026-10-28: *"lock in the elemental definition so yash builds upon them."* The element → ability → level →
L5 rows below are decided (`Docs/Studios/MEERKAT.md` § Garrett's direction). How each is built, tuned and drawn, every
number, and the seat machinery stay Yash's. **Shipped 2026-10-28** (below, "approved + shipped"): the map
(`ElementalAbilityMaps/Meerkat.asset`) carries the four rows; the surface area and the swallow are Yash's round 23; the
seats, the hop and the element-holder rule are not built yet.
- **Space · Soliton**: the wormhole makes a soliton; the level sets its surface area. It swallows prisms, shielded ones
  included, and fires them out. L5 **Steal**: what passes through is stolen, the steal starting as each prism starts
  its run.
- **Time · passive**: faster through every soliton. L5 **Boost out** of every soliton.
- **Charge · Sentinel mode** (Y / F, an active toggle): new tunnels leave a sentinel at their entrance, from a pool of
  3; with the pool used up, the oldest retires with its soliton.
  - A sentinel guards 1.5 × the opening radius, zaps enemy vessels' elements (Charge sets the petals per zap) and
    shields same-domain prisms.
  - It is a seat any teammate can take: tap or click, with no cooldown, to shield any prism or attack. The empty seat's
    AI zaps a little slower than an average person taps.
  - The button hops: the sentinel rides through its soliton and takes the flyer, and the old flyer becomes a sentinel
    at a new soliton where it was.
  - A zap is a sub-petal tick (0.1 → 0.25 of a petal by Charge, through `AccrueElementalLoss`).
  - One element meter, held by the person seated longest aboard the Meerkats. Only that person's meerkat takes element
    damage; any other dies instead. A dead flyer is replaced by the next hop's hopper.
  - A soliton lasts as long as its sentinel. The vessel enters with one seat and never adds players.
  - L5 **Six sentinels**.
- **Mass · passive**: a minimal exit portal, a few low-mass prisms in a hexagon round the outside of the exit, once
  per soliton, sized by Mass. L5 **Danger prisms**.

Yash's round-8 proposals (Lookout, Hardened Bridge, Cave-in, Chain Dig) are archived in the same doc, and the round-18
Mix's L5 swaps (Chain Dig on Time, Cave-in on Space) give way to these rows.

#### Meerkat — APPROVED + SHIPPED (Garrett's design, Yash 2026-10-28)

Yash, 2026-10-28: *"Garrett has already defined all the elemental abilities, so we're gonna implement those, and it also
has the Space ability, which pulls prisms inside the tube."* Garrett's direction (`Docs/Studios/MEERKAT.md` § Garrett's
direction, on `cece/lucid-brown-ykcmhu`), ported from the artifact's Kit "Garrett's kit" (`R_VesselActions/MEERKAT.md` §8-§9):

| Element | Ability (input) | What the level scales | L5 (gate) |
|---|---|---|---|
| **Space** | **Soliton** (RT): the wormhole is a standing tunnel any Meerkat may ride; it swallows prisms (and crystals) at its way in and fires them out of its way out as moving prisms (`MeerkatSwallow`, round 23) | `areaL0` / `areaL10` 6,000 → 18,000 u²: throat b = A / (2π L g(k)), floor 0.25 u (`SolitonTunnelShapeMath.SurfaceAreaThroat`, round 23) | **Steal**: what it swallows is stolen into the Meerkat's domain as its run starts (`MeerkatSolitonKit.StealUnlocked`, stolen in `MeerkatSwallow.Swallow`) |
| **Time** | **Faster Ride** (passive): the ride through every soliton, its own or anyone's | `rush` 1 → 1.4 × the throat's multiplier | **Boost Out**: every soliton is left at `boostOut` 1.5 × the exit (`BoostOutUnlocked`) |
| **Mass** | **Exit Portal** (passive): six prisms on a hexagon at 1.5 × the exit radius, once per soliton (`MeerkatExitPortal`) | `portalSize` 0.4 → 0.9 × the hull's trail prism | **Danger Portal**: danger prisms (`DangerPortalUnlocked`) |
| **Charge** | **Sentinel Mode** (Y, `Button4Action`): each new soliton leaves a sentinel that holds it, zaps rivals in its guard (1.5 × the opening) at 5 a second and shields its own prisms there (`MeerkatSentinels`); pool 3 | `zapPetals` 0.1 → 0.25 of a petal a zap, each element, ejected, a scored hit that silences | **Six Sentinels**: the pool is 6 (`SixSentinelsUnlocked`) |

Not built: the sentinel seats and the hop (they need dynamic crew seats), a sentinel zapping another's sentinel, and a
non-Meerkat hull riding a soliton. Yash's round-8 proposals (Lookout, Hardened Bridge, Cave-in, Chain Dig) and the Mix
stay in the artifact only.

## 3. Implementation notes for approved rows

- Executor-side gate on `IsUpgradeActive(element)` at use time; per-use snapshot; AI gets it
  free through the same executors.
- Shield grants: regular shield only, flag-before-`Initialize` or `ActivateShield()` at rest.
- Domain-sparing: explosion/collection layer only — never `Prism.Damage`, never danger effects.
- Fill in each map's `UpgradeLabel`/`UpgradeDescription` when a row is approved; the HUD reads
  the map.
- The `Input` fields are filled on Sparrow (4/4), Dolphin (3/4), Squirrel (2/4), Urchin (3/4 —
  Trail Rider is deliberately 0 because it is **passive**, not because it is unset) and Manta
  (2/4 — Sting and Kabloom are deliberately 0: passive). The Rhino was 0 across the board
  (2026-10-16); since 2026-10-17 Sword Energy, Afterimage and Blade Reach are `Input: 13`
  (`BothSticksAction`, the both-triggers energize they all follow from) so they draw the two-trigger
  chip, and Ramp Spool stays a deliberate passive 0 (it engages on a full-throttle straight; its
  sticks-apart chip is set in code). Its four-icon row binds 4/4 (placeholder icons) all the same. A genuine 0
  and a passive ability are indistinguishable in the asset, so say which it is in the row.
