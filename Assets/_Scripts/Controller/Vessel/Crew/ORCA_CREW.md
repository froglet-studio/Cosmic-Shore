# The Orca: the 4-seat vessel

The Orca (`VesselClassType.Orca = 20`, card **Orca · 4 seat**) is a multiplayer vessel with four seats on one hull.
One **helm** flies it and three **gunners** fight from it. The seats are always full: a person takes one, and an AI
flies each of the others (Garrett, 2026-10-20: "this vessel always has 4 players (AI if not people)").

The design is the Crew of Four Lab, rounds 3 to 8: `Docs/Studios/CrewOfFourLab.html`, written up in
`Docs/Studios/CREW_OF_FOUR_LAB.md` (artifact https://claude.ai/artifact/UaJcpaXzgkza2eHSQCZwmb). Garrett asked for
the port on 2026-10-20: "stabilize the gunners guns as best you can. you can place them outside the vessel to do this.
then bring this into unity".

**Status: a stub (Garrett, 2026-10-21: "this is a good stub of a vessel").** It is in the Toybox Vessel Changer
with all four seats, its three guns, per-seat missiles, the helm's shield, its own hovering-assembly model, the
missiles' look and the bomb's lit blast. Garrett flew it through round 7; rounds 8 and 9 are compiled, not flown. Every round's steps are in
`Docs/UNITY_VERIFICATION_CHECKLIST.md` ("Orca round 5" to "Orca round 9"). What a full vessel still needs is the
Follow-ups list at the end: networking, level-5 upgrades, sounds, a prefab fitted to the model (its own HUD art landed 2026-11-13).

**Seats, not names.** "We can start referring to multiplayer vessels by their seats. this is a 4 seat vessel. that lets
players know it supports four players or brings in 4 AI" (Garrett, 2026-10-20). Two new `SO_Vessel` fields carry this:
- `SeatCount` (1 on every one-seat hull);
- `SeatLabelTemplate` (`{name} · {seats} seat`).

`CardName` uses them, so every card the Wrasse's crew names reached now reads **Orca · 4 seat**, and the Wrasse's reads
**Wrasse and Grouper · 2 seat**.

**Round 5 (Garrett, 2026-10-21):**
- Every gunner seat has **a gun and its own missiles**. Each gun is different: a long-cooldown sniper that kills
  super-shielded prisms, a fast gun like the Brittle Star's, and a bomb like the Grizzly's that never knocks the hull
  about.
- An omni crystal gives **each** seat a missile.
- The helm's shield now **rides with the hull as super-shielded prisms, then drops in place as danger prisms**.
- The gunner camera (and the Wrasse's kite camera) now draws with the game camera's post-processing (bloom, tonemap,
  volume, anti-aliasing, shadows).

**Round 6 (Garrett, 2026-10-21):**
- **Every seat is an element**, and the person's seat **lights its ability icon**: the helm is Time, the sniper Space,
  the fast gun Mass, the bomb Charge (`seatElements`). Each gunner icon shows **its own seat's missiles**; its veil is
  its seat's recharge (the boost tank, the sniper's cooldown, the fast gun's heat; the bomb has none).
- **The sniper is always scoped** (`sniperScopeFov` 22, the Serpent's full zoom).
- **The bomb has no cooldown, one at a time**: a press throws it, the next press bursts it (the AI bursts its own when a
  rival is inside the blast or the bomb has reached or passed its target). The fuse is only a 10 s safety now.
- **The fast gun writes prisms like a pen** ("like a sparrow does when stopped but less than a sparrow does, and with a
  clean precision of calligraphy"): see *The pen* below.
- **Better gunner views**: the fast gun and the bomb look **over their turret** (behind and above it, at the gun's line
  180 u out), so the rounds stream away instead of filling the eye.
- **Bespoke crosshairs**: a scope, a pen nib, a blast ring (`OrcaCrosshairGraphic`).

**Two buttons per gunner, no seat line (Garrett, 2026-10-21):** "each of the orca turrets needs two buttons: fire gun,
fire missiles. it does these with the right thumb and aims with the left. it has all the info it needs now. it no longer
needs the ui breaking top row of text, unique to that vessel."
- **On a phone**, a gunner seat shows two buttons round the right thumb: **Fire** (held; it wears the seat's element
  colour) and **Missile** (launch, or burst the one in flight). Fire stands down while the seat flies a missile, as the
  lab's Fire button does. The left thumb's drag aims the turret, or steers the missile from where it landed. The buttons
  use the fleet's `TouchButtonView` and `TouchButtonLayout` (millimetres, inside the safe area) and press the crew
  directly (`OrcaCrew.SetGunnerButton`), because the AI flies the hull while a person aims and an `InputStatus` press is
  dropped under autopilot. A touch that starts on a button never aims (`FlightTouchClaims`), and a thumb on a button is
  never half of the two-finger seat swap. The finger-down fire and double-tap missile are gone.
- **On a pad**, both buttons are under the right thumb too: **X** fires the gun (RT still does), **A** launches and
  bursts the missile. The left stick aims (the right stick still turns the turret too).
- **The seat line is retired**: the four seat cards already show the seat (lit), its gun's state (the veil), and its
  missiles (the count). The config's `seatLineTemplate`, seat names and gun words went with it.
- **Its own hull** ("use the vessel modeling tools and really step up the vessel"): `Orca.fbx`, built by `/vessel-model`
  (see *The model* below). It replaces the drawn Sparrow and the faceted pods.

**Round 7 (Garrett, 2026-10-21, after flying round 6):**
- **Every shot flies where it is aimed.** Round 6 gave each round and bomb the hull's whole velocity, so at the Orca's
  speeds the shots slewed off the barrel and the crosshair. A shot now keeps only the hull's velocity along its aim
  (`OrcaCrewCore.ShotVelocity`, `shotInherit`): it flies exactly down the aimed line, and a forward shot still outruns
  the hull.
- **The model, the crosshair and the shot are one line.** The gunners aim and fire in `LateUpdate`, after the hull has
  moved that frame. Each turret is posed the moment it fires (`OrcaHullRig.PoseSeat`). Rounds, bombs and the sniper's
  beam leave the barrel tip, missiles leave the missile tube, and the crosshair is projected from the barrel tip along
  the aim.
- **The sniper looks over its turret** like the other gunners, at the normal field of view, with the **Serpent's pip
  scope always open** in the upper left (`SniperScopeOverlay`, the eyepiece a Serpent opens with the left trigger). The
  scope looks from the barrel tip down the aim at 22°, and its cone reticle also sits over the main view.

**Round 8 (Garrett, 2026-10-21, after flying round 7):**
- **The minigun's odd angle was a rest-pose bug.** `OrcaHullRig` took each turret's rest from its bones as found, so
  after a re-bind (an AI crew at spawn, then a person boarding) it took an AIMED turret as rest and drew it at that
  angle off its aim for good. Rest now comes from the skin's bind poses, which no pose can change, and the bones go
  back to rest when the crew lets go.
- **The model is a hovering assembly** ("free floating parts that are associated and animated together but clearly
  distinct parts of a hovering assembly"): the core, a floating dorsal fin, a chain of floating outrigger plates out to
  each side turret, floating engines and flukes, every part on its own bone (see *The model*). The rig animates them
  together: the outrigger plates swing as a chain between the hull and the lagged turret frame, every part bobs on its
  own phase, and the engines lean into turns.
- **The jets burn from the model's engine mouths.** The prefab's six `VesselJet`s name the hidden Sparrow's tail bones;
  the rig remounts each on the mouth on its side (`VesselJet.Remount`, new), keeping where its plume points.
- **How vessel models are made changed with it** (`/vessel-model` SKILL 0.5, LESSONS 49, gate
  `assembly_report.py --floating`). Every from-scratch hull welds its parts; their rebuild is `T-20261021-ab48`.

**Unverified:** nothing has been flown in the Unity Editor yet (`Docs/UNITY_VERIFICATION_CHECKLIST.md`, and the team
task in "Try it"). The crew runs on one machine, as the Wrasse's seat does (see Follow-ups).

## Level 5 (the fundamentals pass, Garrett, 2026-11-12)

Garrett: polish the fleet vessel by vessel as the Rhino was (#1927). The Orca's four element channels already scale one
number each (Charge the missiles' speed and turn, Mass how long the shield rides, Space both blasts, Time the tank's
refill; since 2026-12-11 Charge both blasts, Space the skim reach, Time the tank's refill and the missiles' speed and turn), so the pass fills its four empty level-5 slots. All four are game only (the lab models no upgrades; `parity.cjs`
still passes), each gated on its own element in `OrcaCrewConfigSO` (`RearmActive`, `BulwarkActive`, `ChainBurstActive`,
`AfterburnerActive`):

| Element | Level 5 | What it does |
|---|---|---|
| Charge | **Rearm** | Every gunner's magazine regains a missile every `rearmSeconds` (12 s), up to its size: the crew never runs dry between omni crystals (`OrcaCrew.StepRearm`). |
| Mass | **Bulwark** | The shield is laid twice, a second shell `bulwarkGap` (14 u) further out, carried and dropped with the first: the wall is twice as thick (`LayBulwark`). |
| Space | **Chain Burst** | A missile or bomb burst sets off every other missile of the crew, and its bomb, inside its blast; each chains on in turn (`ChainFrom`). |
| Time | **Afterburner** | The boost tank keeps refilling while the helm burns, so a burn lasts longer and an empty tank recovers under a held trigger (`StepHelm`). |

Tests: `OrcaUpgradeTests`.

**Its own HUD (2026-11-13).** The Orca no longer draws the Sparrow's HUD: `OrcaHUDVariant` (written by
`Tools/Build/author_orca_hud.py`, `--check`) carries `OrcaHUDView`, and each card is the icon kit's picture of its seat
(`Tools/Build/icon_kit/specs/orca.py`), with the level-5 card swapped in when the upgrade unlocks: Flown Missiles /
Rearm, Danger Shield / Bulwark, Burst / Chain Burst, Boost Tank / Afterburner. Tests: `OrcaHUDTests`.

## The helm's charge (Garrett, 2026-11-20)

"The helm seat should be able to join the fight by charging things like a real orca ... it should give the helm some
more fun, allow it to race, and give it more orca identity." The helm's boost (RT) is a **charge** now:

- **Its own speed.** `chargeMultiplier` is the hull's boost multiplier while the helm charges (0 = the prefab's x5, the
  burn before the charge). It is on the config, not the prefab, so a judge can tune it, and Breach's course reads it.
- **A ram.** A rival hull the charging nose passes within `chargeRamReach` of (past the hull's radius, the charge's one
  radius; the path since last frame is tested, so a fast charge cannot step over a hull) is rammed: a scored **Strike** (Strike only, Garrett 2026-11-20: no refill, no plough through prisms),
  `chargeRamPetals` petals per element, petals only and no shove (the LOCKED PvP rule; `ThresherExecutor.TryHitVessel`
  is the pattern), once per rival every `chargeRamCooldown`, decided on the machine that owns the hull
  (`OrcaCrew.StepRam` / `Ram`). `chargeRamSound` ships empty.
- **The AI helm charges prey.** With a rival inside `aiRamRange` and the nose within `aiBurnAlignDegrees` of it, the AI
  helm charges however near it is (`OrcaCrewAI.RivalInRamLine`); the course burn rule is unchanged otherwise.

Every field at 0 is the shipped burn. The tuned values and what they measured are in the PR that set them.

## The seats

The swap gesture (D-pad left / right, the left / right arrow keys, a two-finger swipe) steps helm -> gunners -> the next hull
(`Docs/CREW_STATIONS.md`). A free gunner seat can be manned by a
second person (a rider) while someone else flies.

| Seat | What it does | Controls |
|---|---|---|
| **Helm** (1) | Flies the hull with two thumbs: the Sparrow's hull on its base `VesselTransformer`, at the lab's share of the Sparrow's numbers (below). **Boost**: held on the right trigger while a tank lasts; the tank refills by itself. **Shield**: 144 prisms (`DangerHemisphereConfig`'s 12 × 12) stand on a 50–70 u shell round the hull, with the forward cone left open so the helm can see and fly out. It works in two phases (round 5): (1) **carried**, the prisms ride with the hull as **super-shielded** prisms for `shieldSeconds` (4 s × Mass), a wall that only a sniper breaks; (2) **dropped**, each turns into a **danger prism where it stands** (`PrismKinds.Retheme`) and stays for `shieldLinger` (20 s). | Two sticks (or the keyboard); right trigger / right Shift to boost; left trigger / left Shift, E or pad B to shield. On a phone: lift the left thumb to boost (held while the tank lasts), the right thumb to shield |
| **Sniper, Fast gun, Bomb** (2–4) | Each gunner has a turret on an outrigger: the sniper (Space) on a dorsal mast, the fast gun (Mass) on the port boom and the bomb (Charge) on the starboard boom. The turrets are **gyro-stabilized** (lab round 4). Each seat has **a gun** (the table below) **and its own magazine** of missiles: 2 to start, 4 at most, and an omni crystal gives every seat one (`OrcaOmniCrystalEffectSO`). **Missile** launches one and hands the gunner its controls; the gunner flies it with one thumb. It bursts on contact, after 5 s, or on a second Missile press. A burst is the game's `AOEExplosion`, which spares our domain; its own vessel effect (`VesselCombatHitByMissileBlast`) takes a rival hull's petals and scores the hit. A missile **collects crystals** it flies through for the hull: elemental crystals through the hull's skimmer, as a hull contact does, and omni crystals through the race ring's sweep entry. | Turret: mouse look (the cursor locks), a pad's left stick, W A S D, or the left thumb's drag on a phone. Two buttons under the right thumb: **Fire** (the gun): left mouse, Space, pad X or RT, the phone's Fire button. **Missile**: right mouse, F, pad A, the phone's Missile button. In flight: the left stick, W A S D, the mouse, or the left thumb's drag; Missile again bursts it |

### The three guns (round 5; round 6 made each an element)

| Seat | Gun | Copies | Numbers |
|---|---|---|---|
| Sniper · Space (dorsal mast) | **Sniper**, with the pip scope always open | The Serpent's sniper shot (`SniperShotActionExecutor.ResolveShot`), from the turret along its aim. | **Everything hostile in the cone dies**: a 1.5° cone at least 6 u wide, 3000 u long, with unlimited pierce. **Super-shielded prisms included** (`DeactivateShields`, then a devastating `Damage`, the sanctioned order). Every rival hull in the cone loses 0.1 of each element, ejected as crystals (`ElementalTransfer.ApplyAllAuthoritative`), a scored hit (`CombatHitDrain`, `onCombatHitLanded`). The tracer is `SniperBeam.Fire`. The cooldown is **12 s**, the Serpent's, on the Space icon's veil and as a ring round the scope. |
| Fast gun · Mass (port boom) | **Fast gun**, and its pen | The Brittle Star's rounds: a real `Gun` firing the Sparrow's projectile from its own pool (`OrcaFastGun` on the prefab). | **30 rounds/s** while held (the Brittle Star's gun fires 90; the lab uses 30). Rounds fly at 135 u/s plus the hull's velocity for 4.5 s, slowing as they go (387 u range), and grow ×3 in flight. The round's own impact container damages prisms and scores bullet hits; our own domain's prisms are spared (`spareOwnDomain`). It **overheats after 6 s** of fire and is locked out for 5 s (`OrcaFastGun`); the heat is the Mass icon's veil. Up to 10 rounds a second also **lay prisms like a pen** (below). |
| Bomb · Charge (starboard boom) | **Bomb**, one at a time | The Grizzly's trigger bomb: a real `Gun` firing `GrizzlyBomb.prefab` from its own pool (`OrcaBombGun`), cruising (`Projectile.Cruises`), with `GrizzlyBombVisual.Arm`. | 90 u/s plus the hull's velocity. **No cooldown, one bomb at a time** (round 6): a Fire press throws it and the next press bursts it, so the gunner must burst a bomb to throw another. It also bursts on a rival hull (`VesselStruck`, frozen there) or a hostile prism, and at a 10 s safety. The blast is `AOEGrizzlyExplosion.prefab`, radius **50 u** at rest × Space; its own vessel effect takes a rival's petals. **It never knocks our own hull about**: the Grizzly's self-launch is `GrizzlyTriggerBombExecutor.LaunchSelf`, which the Orca never calls, and the blast spares its owner (`AffectSelfOverride` off). |

**The missile's burst (world-look round R3, 2026-12-09).** The body and motor used to go out in one frame at the
burst. Now the body breaks into six prism-cut plates of its seat's element (the sniper's Space darts, the fast gun's
Mass triangles, the bomb's Charge pentagons, the omni crystal's plates, as the crystal capture's shards are) thrown on
along its course and gone in 0.32 s, before the warhead's blast is full (`blastSeconds` 0.5). One burst per seat is made
once and replayed (`missileBursts`, written by `Tools/Build/look_kit/wire_orca_grizzly.py` from
`look_kit/specs/orca_missile_burst.json`); the plates draw the seat's trail material. The plume tube is now the shared
`FacetedWake` (unchanged in look), which the Grizzly bomb's braided comet also draws. NOT EDITOR-VERIFIED.

### The pen (round 6)

The fast gun "shoots prisms like a Sparrow does when stopped, but less, and with a clean precision of calligraphy". The
Sparrow's turret stance makes every round a prism that stops where its flight ends (`FullAutoBlockShootActionSO`). The
Orca's pen makes **at most 10 rounds a second** (`fastGunPenRate`; a third of the rounds) leave a prism where they reach
the pen's **paper**, 120 u out (`fastGunPenReach`), and lays those prisms as **strokes** (`OrcaPen`, the lab's `penLay`):
- one prism every **5 u** along the stroke (`fastGunPenSpacing`, the Sparrow turret prism's length), each laid **along**
  the stroke, so a sweep reads as one unbroken line. Prisms are 0.8 × 0.5 × 4.6 (the Sparrow's turret prism);
- a stroke's first landing waits for the second, so it lies along the stroke too;
- a landing nearer than the spacing lays nothing (a pen never blots), and a quick sweep fills up to 2 prisms per landing;
- a longer jump, or a 0.35 s pause, lifts the pen. A stroke with one landing is a dot, laid at the nib's 45°;
- the hull keeps 150 pen prisms (`fastGunPenCap`); the oldest goes first.

Where and when a pen round lays is fixed at the press, on the round's own eased path (`OrcaPen.Landing`), so the stroke
is the gunner's sweep whatever the round meets. The prisms are ordinary prisms of our domain, one `Trail` per stroke.
Measured in the lab (12 seeds, I2, Hard): 105–187 pen prisms a minute.

**Why the paper is 120 u, not the round's end.** At 387 u a turret sweep moves a landing ~100 u between pen rounds, so
every landing started a new stroke and the pen drew loose sticks. At 120 u a deliberate sweep is a steady stroke.

### The views and the crosshairs (round 6)

| Seat | View | Crosshair |
|---|---|---|
| Sniper | Over the turret: 12 u behind, 6 u up (round 7), plus the Serpent's **pip scope always open** in the upper left (`sniperScopeFov` 22, from the barrel tip) | The Serpent's own two reticles (`SniperScopeOverlay`): the cone at its true size with posts and a dot inside the pip, the recharge ring round it, and the same cone over the main view at the shot's point |
| Fast gun | Over the turret: 14 u behind, 8 u up, looking at the gun's line 180 u out | A pen nib: a dot, a slanted 45° stroke, a lime tip while the next round is a pen round, the heat as an arc under it |
| Bomb | Over the turret: 22 u behind, 10 u up | A chevron and two side ticks where the gun's line meets the view, dimmed while a bomb is out. No ring: what the live bomb will break is **lit in the world** (round 9, below) |
| Any, flying a missile | Behind the missile | A small ring |

The crosshair sits where the gun's line meets the view: projected from the barrel tip along the aim, not the screen
centre (round 7), on a screen-space canvas under the HUD. Its words and colours are config fields.

### The missiles and the bomb's lit blast (round 9)

Garrett, 2026-10-21, after flying round 8: "increase the fidelity on the fly by wire missiles. they feel cheap. the bomb
should not have a ring that says burst. it should use a lit state to show what it will destroy. always go for the 3d in
world solution over the 2d flat text solution." Lab round 8 (`Docs/Studios/CREW_OF_FOUR_LAB.md` §4) drew it first.

- **A flown missile** (`OrcaMissileVisual`, one per gunner seat) is the Sparrow's skyburst rocket (`Sparrow
  Missile.fbx` and its materials, as `SkyBurstProjectile.prefab` draws it), 7 u long. A lit, faceted motor cone in the
  domain's colour ignites over 0.15 s with a bright pulse, then flickers, and a point light throws the colour on the
  mass it passes. The body **banks** into the turn its gunner's stick asks for (45° at full yaw, eased over 0.12 s).
- **Its trail is a plume**: a lit, faceted six-sided tube in the firing pilot's trail colours, nothing at the nozzle,
  1.4 u across half way through its 3 s life, nothing again at the end. It keeps tapering after a burst. It is a volume
  because nothing in the world looks flat (LOCKED), so not the fleet's `TrailRenderer` ribbon. Its numbers are the
  config's "Missiles: the look" header: game-side, not held by parity, mirrored in the lab's `MLOOK`.
- **The bomb's pending blast is lit** (`OrcaCrewView.LightBomb`). While the person holds the bomb seat and a bomb is
  out, PrismLit's light bank lights a sphere of the blast's radius round the bomb in the gunner's colour, gated to each
  domain the blast breaks: each fielded rival (`GameDataSO.RequestedDomainCount`) and the neutral Blue mass, never
  the gunner's own. That is two bank slots in a two-domain match and three in a three-domain one, only while a bomb is
  out. It cannot use the aimed channel: that channel is cone-only (the Echo Sight's). `bombLitStrength` (1) scales it;
  0 turns it off.

### Missiles thread race rings (Garrett, 2026-12-09)

"The guided missiles fired by the weapon seats could go through the rings so the orca doesn't have to slowly fly
through them itself. That would make its time arcade games interesting and give it a chance in regatta."

- **A flown missile threads a race ring for its hull** (`OrcaCrew.RingProbes.cs`). Each gunner seat is one slot of an
  `IRingThreadProbeSet` (`Arcade/Racing/RingThreadProbe.cs`), the several-body form of the Thresher's ball. Every ring
  system tests each missile's path with the hull's own mouth test: `GateRaceController` (Breach, Regatta, every gate
  race), `CrystalRaceRing` and the arcade preview.
  - The ring must be the hull's next one, and it is credited once, by the same owner-detects / server-records path as
    the hull.
  - The missile flies on, so a gunner who steers it on can take the ring after too.
- **Nothing about the missile changed.** A ring does not stop, burst or refill it. A hostile prism (a Breach wall)
  still bursts it. The magazine is the limit: 2 a seat at the start, 4 at most, +1 a seat for an omni crystal.
- **A new missile is a new body**: its launch moves the seat's epoch on, so the line from the last burst to the next
  launch threads nothing.
- **A missile never stands in for the hull.** Wrasse Run's "the kite threads instead of the hull" rule reads only the
  hull's own second body.
- **AI gunners take ring shots** where a race's coach names the rings (`IOrcaRaceCoach.TryGetRingAhead`: Breach,
  Regatta):
  - The hull's next ring comes first while it is inside the missile's reach, unless it is nearer the hull than
    `aiRingShotMinDistance` (150 u).
  - A ring missile in the air follows the next ring as each one is threaded.
  - One ring missile at a time a crew.
  - `aiRingShots` off restores the fighting-only gunners.
- **Not yet:** a rider's missile (a person manning a gunner seat from another machine) flies on their machine, where
  the rings do not test this hull, so it threads nothing. The Wrasse kite's path replay (`RingProbeReplay`) is the
  shape of the follow-up.
- **Not yet:** AI gunners on a person's own helm are not coached, so they do not take ring shots for them. The person
  can step to a gunner seat and fly a missile through the ring themselves.

**Changing seat.** The **D-pad**, the **left / right arrow keys** and a **two-finger swipe** on a touch screen
(`PilotSwapGesture`) step helm -> gunners -> the next hull, round the domain's one list of seats (`Docs/CREW_STATIONS.md`,
2026-10-23; the two-finger tap and keys 1-4 as direct picks went then, and the turret turns on A / D, not the arrows).
While the person holds a gunner seat:
- the hull's own `AIPilot` flies the hull;
- the person's flight input is paused (`InputController.SetPause`), as the Wrasse's navigator seat does;
- the camera looks down the scope or over the turret, or from behind the flying missile;
- the hull's chase camera shrinks to a square in the lower left, so the gunner always sees where the helm is going.

**The AI seats** are the lab's, and they press only inputs:
- **AI gunners** turn toward a target (`OrcaCrewCore.LeadAim`, with the skill's aim error and lead at the chosen
  weapon's speed).
  - They fire the **gun** when the target is within its range and the gun is ready: aligned within 4° for the sniper,
    8° for the fast gun and 15° for the bomb. A sniper steadies its aim error to 0.4 ×. The bomb seat bursts its bomb
    when a rival hull is inside the blast, or the bomb has reached (half the blast radius) or passed its target.
  - Otherwise they launch a **missile**: always for a crystal (only a missile collects), and beyond 60% of the gun's
    range.
  - They fly the missile at the target and burst it close enough.
- **Targets**, re-picked every 0.4 s: in a coached race the hull's next ring (above), else an omni crystal when the
  seat's magazine is down to one, else the nearest rival hull or hostile prism, else any crystal.
- **The AI helm** raises the shield when a rival Orca's missile closes on the hull.
- **The AI helm burns** (2026-11-07; before that it never did, so an AI Orca flew every mode at cruise). A race's coach
  says when (`RaceCoach`, `IOrcaRaceCoach`, Breach); everywhere else `HelmAIWantsBurn` (`AI/Orca/OrcaCrewAI.cs`) burns
  with the nose within `aiBurnAlignDegrees` (8) of the AI pilot's target, the target at least `aiBurnMinDistance`
  (250 u) off, and a burn started only on `aiBurnMinTank` (1 s) of tank. `aiBurns` off restores the cruise-only AI. `BoostTankSeconds` and `Boosting` are read-only accessors for it. Nothing about the tank or the burn changed. Breach
  (`Arcade/BREACH.md`) also found that **holding the burn on an empty tank keeps it empty** (the tank refills only while
  the burn is let go), which a person learns at its I1.
- The default skill is **Hard** (`aiSkill`).

## The model (round 6)

`Assets/_Models/Vessel Models/Orca.fbx`, built by `/vessel-model` from `Tools/Build/vessel_model/specs/orca.py` (dossier
`Docs/VesselModels/Orca.md`, contact sheets `Docs/VesselModels/sheets/orca_after.jpg` and `orca_turrets.jpg`). A
spaceship inspired by the killer whale, built (round 8) as a **hovering assembly** like the artist hulls: a deep
gunmetal hull core with domain armour plates and the eye patches as sensor lenses; a dorsal fin blade hovering 1.6 u
over the back with the sniper hovering above it; on each side a chain of three floating paddle plates out to a pod
nacelle, with the fast gun (port) or the bomb (starboard) hovering over its pod; two engine pods with glowing bells
between two floating fluke blades. Every part is its own closed shell on its own bone; nothing is mated. 17 / 17 parts
float 1.55-2.26 % of the diagonal clear (`assembly_report.py --floating`). 49 × 24 × 37 u, 16,280 triangles.
- **Three bespoke turrets**, each a YAW / PITCH / MUZZLE bone chain at exactly the code's mounts
  (`OrcaCrewCore.Mounts` × `hullRadius`): the sniper a long railgun with coil rings and a scope, the fast gun a
  six-barrel rotary "pen", the bomb a fat mortar drum. Each also carries a missile tube.
- **The floating parts' bones** (all children of `hull`): `fin`, `wing.L.1..3` / `wing.R.1..3`, `pod.L` / `pod.R`,
  `engine.L` / `engine.R` (with `jet.L.mouth` / `jet.R.mouth`), `fluke.L` / `fluke.R`. The turret yaw bones are
  children of `hull` too.
- **Four element morphs**: Charge 4.6% (the turrets swell), Mass 4.3% (the hull bulks; the plate chain rides out so its
  gaps stay open), Space 9.3% (the barrels and flukes reach), Time 5.6% (the nose sharpens, the chain sweeps back).
  Slots: Domain, Body, Window, Engine.
- **Nested by `author_orca_assets.py`** (`model_retrofit`, the Grouper's pattern) under the root as `Orca`: it is the
  ship geometry the domain paints (`_shipGeometries`, slot 0), and the Sparrow's mesh is switched off. The Sparrow's
  bones, jets, colliders and Animator stay, so the hull still flies on them.
- **`OrcaHullRig`** finds the turret bones by name. Every frame it stands each turret at its lagged mount and points it
  along its seat's stabilized aim, relative to the bone's rest. Rounds, bombs and the sniper's beam leave from the
  barrel's tip; the scope looks from it. Without the bones the view draws its faceted pods, so the crew never depends on
  the art.

## How the guns are stabilized (lab round 4)

The order matters: each step removes what the one before leaves (`CREW_OF_FOUR_LAB.md` §4d).
1. **The aim lives in the world** (`OrcaTurret.Aim`). The gunner's input turns it; the hull's turns never reach it.
2. **The horizon is held, then eased** (`OrcaTurret.HoldHorizon`). The view keeps its own up, square to the aim, and
   drifts to the hull's up over `horizonSmooth` (3 s). A roll does not spin the picture, and a long inverted run still
   ends with the gunner's up matching the ship's.
3. **The mounts sit outside the hull**, on outriggers (`OrcaCrewCore.Mounts`, in hull radii). This keeps the view clear
   of the ship and the launch point clear of it.
4. **The outriggers ride a lagged frame** (`OrcaFrame.Follow`, `mountSmooth` 0.35 s), so a snap turn swings the eye
   point through a soft arc. The aim is not lagged.

Measured in the lab, 12 seeds, every game: a gunner's view sways **3–6 °/s** unsteered, against **47–54 °/s** for the
round-3 hull-locked turrets. The AI's points are unchanged.

## Where the numbers come from

**The lab owns the numbers.** `OrcaCrewConfig.asset` was seeded once from the lab's SHIPPED block by
`Tools/Build/author_orca_assets.py`, and `Tools/Build/orca_crew_lab/parity.cjs` holds it there key by key.
- To change a number, tune it in the lab, record the decision, then re-seed. Never tune these fields in Unity.
- The flight and the shield shell are the game's own numbers.

**The element channels.** The lab scales four numbers by an element: an element's effect at level 15 is 1 + k. That is
the same straight line an `ElementalFloat` draws through its rest value and its level-10 value, with
level-10 = rest × (1 + 2k/3). So each channel is an `ElementalFloat`, read at use time:

| Lab | Field | Rest → level 10 |
|---|---|---|
| `boostRefill` × `kTime` 0.6 | `boostRefill` (Time) | 0.25 → 0.35 tank s/s |
| `bombBlastR` × `kSpace` 0.8 | `bombBlastRadius` (Charge since 2026-12-11) | 50 → 76.7 u |
| `shieldTime` × `kMass` 0.8 | `shieldSeconds` (Mass) | 4 → 6.13 s |
| `blastR` × `kSpace` 0.8 | `blastRadius` (Charge since 2026-12-11) | 30 → 46 u (`AOEExplosion` MaxScale twice it) |
| `kCharge` 0.6 | `missileScale` (Time since 2026-12-11), on missile speed and turn | 1 → 1.4 |

**2026-12-11, the element grammar (canon `finding:tempo-leaks`, `finding:strike-in-space`):** the numbers stay the lab's
(its k keys are unchanged, so `parity.cjs` still holds), but the game reads each channel on the element whose verb it is:
a wider blast is Charge's strike (as on the Sparrow, Dolphin and Brittle Star), so both blasts moved from Space to Charge
and land on the bomb's own Charge seat; faster, sharper missiles are speed, so `missileScale` moved from Charge to Time.
Space keeps the hull's skim reach (`Skimmer.Scale` on `Orca.prefab`, 20 → 40). `author_orca_assets.py` writes the new
elements.

**The hull** is the lab's share of the Sparrow's numbers. `author_orca_assets.py` writes these values once, over the
Sparrow's untouched ones, so a value tuned in Unity afterwards stays:

| Field | Sparrow | Orca (lab) |
|---|---|---|
| `DefaultMinimumSpeed` | 10 | 8.5 (`hullSpeedMul` 0.85) |
| `DefaultThrottleScaler` | 25 | 21.25 |
| `PitchScaler`, `YawScaler` | 80 | 44 (`hullTurnMul` 0.55) |
| `RollScaler` | 30 | 16.5 |
| `RotationThrottleScaler` | 0.1 | 0.055 |

The roll will feel slow: the Wrasse found 30 "especially slow" on two sticks and went to 120. That is a feel question
for the first playtest.

**From the game's own weapons** (the lab took them from there): the sniper's cooldown, cone, range, strip and beam
(`SniperShotAction.asset`); the fast gun's round speed, flight time and growth (`BrittleStarConfig`); the bomb's speed and
blast (`GrizzlyTriggerBombConfig`, mid-charge). The parity gate also checks `sniperStripPerElement` × 40 = the lab's
`sniperPetals` (4).

**Lab only** (no game source): the boost tank, shield timing, opening and linger, missile speed, turn and fuse, the
per-seat magazines, the fast gun's rate (30), heat and pen, the bomb's safety fuse, turret rates, cameras, crosshairs and AI skill. The flight formulas, the danger shell's count and size, the blast radius at rest and
the explosion's effect are the game's.

## Files

| File | What |
|---|---|
| `OrcaCrewCore.cs` | The rules with no engine: `OrcaFrame` (turn, follow), `OrcaTurret` (stabilized aim, held horizon, buffered Release), `OrcaMissile` (fly-by-wire step, fuse), `OrcaMagazine` (one per seat), `OrcaFastGun` (rate and heat, the lab's `rapidStep`), `OrcaPen` (the pen's strokes and where a pen round lands, the lab's `penLay` / `penFlush` / `penLanding`), the shield's shape (Fibonacci sphere, forward cone open), the AI's stick and lead. Ported line for line from the lab, using `System.Numerics`. |
| `OrcaCrewConfigSO.cs` | Every number; each tooltip names its lab key. Asset: `Assets/_SO_Assets/VesselActions/OrcaCrew/OrcaCrewConfig.asset`. |
| `OrcaCrew.cs` (+ `Controller/AI/Orca/OrcaCrewAI.cs`, the seat AIs: a partial of the same class, moved 2026-10-25) | The crew on the hull. The seats and the swap. The helm's boost tank and shield: laid super-shielded with `BoostRingBuilder.LayOne`, posed every frame by the prism mover contract, re-themed to danger at the drop, retired by the pooled-prism identity test. The gunners' input and AI, the three guns (the bomb with no cooldown and the AI's burst; the pen's queued landings, laid with `BoostRingBuilder.LayOne`), the missiles' contacts, crystal collection and bursts. Readers for the HUD: `SeatElement`, `SeatVeil01`, `BurstAt`, `MissilesAt`, `PenReady`. |
| `OrcaCrewView.cs` | The gunner's camera (the scoped sniper, the over-the-turret fast gun and bomb, the missile) and the crosshair canvas (with the game camera's post-processing, `OffscreenCameraSetup.AdoptGameCameraImage`), the picture-in-picture chase view, the bomb's lit blast (`LightBomb`, round 9), and, when the model has no rig, the faceted lit pods and struts (`Graphics.RenderMesh`, `Resources/OrcaCrewLit.mat`). |
| `OrcaMissileVisual.cs` | One seat's flown missile (round 9): the skyburst rocket, the igniting motor and its light, the bank into the stick, and the faceted plume trail rebuilt from a ring buffer each frame. A look only. |
| `OrcaHullRig.cs` | The model posed by the crew: the three turrets aimed (rest read from the skin's bind poses, stood at the lagged mounts), the floating plates swung as a chain between the hull and the lagged turret frame, every part's hover bob, the engines' lean, and the prefab's jets remounted on the engine mouths. Barrel tips and missile tubes are where the guns fire from. |
| `Assets/_Models/Vessel Models/Orca.fbx`, `Tools/Build/vessel_model/specs/orca.py` | The hull model and its spec (`build.py specs/orca.py --check` is its drift gate). |
| `UI/View/OrcaCrosshairGraphic.cs` | The bespoke crosshairs as generated uGUI geometry (nib, bomb chevron, missile ring), feathered and haloed. The sniper's is the Serpent's `SniperScopeOverlay`, which gained an explicit-eye `Tick` (eye, rotation, flight camera) for it. |
| `UI/Controller/OrcaHUDController.cs` | The four cards are the four seats (round 6): the person's seat's card is lit (re-asserted every frame), each card's veil is its seat's recharge, each gunner card counts its own seat's missiles, and a card flashes when its seat's missile or bomb bursts (Time also when the shield goes up). On a phone with no pad, a gunner seat's Fire and Missile buttons round the right thumb (`TouchButtonView`, laid out by `TouchButtonLayout`). The seat line across the top was retired 2026-10-21. |
| `ImpactEffects/.../OrcaOmniCrystalEffectSO.cs` | An Omni crystal gives every seat a missile (asset `OrcaOmniCrystalEffect`, in `OrcaImpactorDataContainer`). |
| `Assets/_Prefabs/Spacevessels/Orca.prefab`, `Tools/Build/author_orca_assets.py` | The hull and the tool that authors and registers it. The hull is the Sparrow with no Sparrow kit, two sticks and this crew, plus `OrcaFastGun` and `OrcaBombGun`: a `Gun`, `ProjectileFactory` and `ProjectilePoolManager` each, cloned from the Brittle Star's and the Grizzly's. Pools: 160 / 320 rounds (rate × flight = 135 alive) and 2 / 4 bombs. The tool imports `author_wrasse_assets.py`'s helpers and never edits the Wrasse. |
| `Assets/_Scripts/Tests/Editor/OrcaCrewCoreTests.cs` | The core's rules, stated as sentences. |
| `Tools/Build/orca_crew_lab/parity.cjs` (+ `TraceDriver.cs`, `trace.sh`) | Compiles the shipped C# core and diffs it against the lab page's own functions step by step: 600 turret steps, 300 missile steps, 60 AI sticks, the shield, 1500 fast-gun steps, 400 pen landings, 21 pen reaches and 40 shot velocities. Also diffs the asset against the page. Planted controls must be caught. |

**Registrations:**
- `SO_Class_Orca`: owned from the start, `SeatCount` 4, in both class lists.
- The Vessel Prefab Container and `DefaultNetworkPrefabs`, with a fresh Netcode hash.
- `ElementalAbilityMaps/Orca`: four passive cards, no level-5 upgrades yet.
- Four `CrystalHullFusionConfig` entries, the Sparrow's.
- `ToyVesselRoster.Default` and `EnumIntegrityTests`, in code.

## Try it

**In the Toybox:**
1. Open the Toybox (menu freestyle) and fly into the **Vessel Changer**. Fly the **Orca · 4 seat** station.
2. You hold the **helm**. Fly with two thumbs.
   - The right trigger (right Shift; on a phone, lift the left thumb) boosts until the Time card's tank runs dry.
   - The left trigger (left Shift, E, pad B; on a phone, lift the right thumb) rings the hull in white super-shielded prisms, open ahead. After ~4 s they
     turn into danger prisms where they stand and stay ~20 s. The Mass card shows the recharge.
   - Three AI gunners fire their guns and missiles at whatever is near.
3. Press **2**, **3** or **4** (or the D-pad) to take a gunner seat. You look out of the turret, the hull's view drops
   to the lower left, and the AI flies the hull.
   - Aim with the mouse, the left stick, or (on a phone) the left thumb; turn the hull under you and the aim holds.
   - Your seat's icon in the ability row lights (2 Space, 3 Mass, 4 Charge) and shows your missiles.
   - **Fire** (left click, Space, pad X or RT, the phone's Fire button) shoots your seat's gun:
     - seat 2, the sniper: you look over the turret, and the pip scope stays open in the upper left; a long beam, then
       12 s of cooldown round the scope and on the Space icon;
     - seat 3, the fast gun: you look over the turret; hold it and sweep slowly: a clean line of prisms draws itself
       120 u out. Hold until the Mass card's veil fills (overheated);
     - seat 4, the bomb: press to throw; the prisms its blast will break glow lit round it as it flies; press again to
       burst it, then throw the next.
   - **Missile** (right click, F, pad A, the phone's Missile button) launches one of your seat's missiles: a rocket whose motor lights up and whose
     plume trails behind it. Fly it with W A S D or the stick (it banks into your turns); Missile again bursts it.
   - Fly a missile through an omni crystal: every seat's count goes up by one.
4. Press **1** to take the helm back.

## Where the game differs from the lab

- **The AI helm is the hull's own `AIPilot`**, not the lab's helm AI, so it flies the game's AI routes. The crew adds
  only the shield. (The lab's helm AI gained a throttle in round 5; the game's `AIPilot` has its own.)
- **The fast gun's and the bomb's rounds are the game's real projectiles**, so their contacts, damage and scoring are the
  game's: the lab modelled a bullet as 0.4 of a petal and a bomb as bursting on any hostile prism. In the game a bomb
  also bursts on a hostile prism (the crew sweeps its path, as for missiles).
- **A sniper hit on a hull** is the Serpent's strip: 0.1 of every element ejected. The lab counts that as 4 petals.
- **Missiles collide with rival hulls, hostile prisms (`PrismSpatialIndex.QuerySegment`), and rival Orcas' missiles.**
  The lab also burst missiles on rival shields; here a rival's shield is hostile prisms, so the same rule holds.
- **The burst is the real `AOEExplosion`**, timed by the lab's `blastSeconds` (0.5 s). It decides what a caught hull
  loses (`VesselCombatHitByMissileBlast`), not the lab's 2 petals.
- **The hull keeps two Sparrow element channels:** Space scales the trail (`Scale` 20 → 40) and Time the boost speed
  (`BoostSpeedMultiplier` 1 → 1.5). `element_ability_table.py Orca` lists them beside the crew's.

## Gates

```
node Tools/Build/orca_crew_lab/parity.cjs          # core vs page, asset vs page, planted controls
python3 Tools/Build/author_orca_assets.py --check  # the hull, the crew's assets, the registrations
python3 Tools/Build/author_orca_assets.py --self-test
python3 Tools/Build/vessel_model/build.py Tools/Build/vessel_model/specs/orca.py --check   # the model's drift gate
python3 Tools/Build/vessel_model/assembly_report.py "Assets/_Models/Vessel Models/Orca.fbx" --floating fin,wing.L.1,wing.L.2,wing.L.3,wing.R.1,wing.R.2,wing.R.3,pod.L,pod.R,engine.L+jet.L.mouth,engine.R+jet.R.mouth,fluke.L,fluke.R,SniperYaw+SniperPitch+SniperMuzzle+SniperMissile,FastGunYaw+FastGunPitch+FastGunMuzzle+FastGunMissile,BombYaw+BombPitch+BombMuzzle+BombMissile
bash Tools/Build/unity_refcompile/run.sh           # the player compile
python3 Tools/Build/element_ability_table.py Orca  # four cards, four channels
```

## Follow-ups

- **The bomb's lit blast shows prisms, not hulls.** PrismLit lights prisms only, so a rival hull inside the blast is not
  lit; marking it needs a vessel highlight of its own (`BlastVolume` is cone-only today).
- **The missile's look and the bomb's light are the local machine's.** The look follows the crew's own missiles, so it
  goes wherever the crew runs (see Networking).
- **Networking.** The crew runs on one machine: the local person's hull, or an AI hull on the authority. Missiles, the
  shield's poses and the AI gunners are that machine's. The burst is an `AOEExplosion` spawned there only, and prism
  destruction does not replicate. **Since 2026-10-23 a person on another machine can man a free gunner seat**
  (`Docs/CREW_STATIONS.md`): that seat runs on THEIR machine (`OrcaCrew` `Mode.Rider`: turret, gun, missiles, bomb), and
  the hull's machine leaves it alone. What their rounds do is seen on their machine only, and nobody else sees their
  turret turn; replicating the turrets' aim and deciding the bursts on one machine for everyone is the open part.
- ~~**Level-5 upgrades**~~ Done 2026-11-12: Rearm, Bulwark, Chain Burst, Afterburner (*Level 5* above).
- **Sounds:** all eight `EventReference` slots ship empty: launch, burst, shield, omni refill, empty magazine, sniper
  shot, bomb throw, bomb burst. (The fast gun's rounds and the bomb carry their prefabs' own sounds, if any.)
- **Touch:** the helm's lifts are the Orca's ThumbLifts row in `Tools/Build/author_touch_profiles.py`; a gunner seat's
  Fire and Missile buttons are the crew's own (`OrcaHUDController`), since a profile's scheme is per hull and not per
  seat. Not flown on a phone yet (`T-20261021-723e` covers the Orca's phone playtest). On a gunner seat the Time and
  Mass cards still show the helm's lift glyphs, which do nothing there.
- **Super-shielded prisms are 3× their box** (`/vessel` 4.x): the carried shell's 144 prisms look denser and wider
  than the danger shell they become. If it reads as too solid, shrink `shieldBlockScale` (a lab dial).
- **The HUD is the Sparrow's view under an Orca controller**, as the Wrasse's was. A prefab variant with the crew's four
  icons would replace the Sparrow's art (the seats are elements now, so each card could carry its gun's own art).
- **Fit the hit box, jets, skimmer and chase camera to the model.** They are still the Sparrow's, sized for a 12 u hull;
  the Orca is 36 u long and 49 u across. The jets burn inside the hull (the model's engine mouths are bones
  `jet.L.mouth` / `jet.R.mouth` at z -14.75), and the convention puts the chase camera ~113 u back, against the lab's 50
  (a lab dial, `camBack`). The Grouper has the same task (`T-20261020-a9f5`).
- **Space moves the barrel tips** (the sniper's 6.1 u at full Space) but the muzzle bones stay at rest, so at high Space a
  round leaves from inside the longer barrel. `BrittleStarHullModel.ReadMouthTravel` reads that offset if it matters.
- **Anchorage scores lower in round 6** (73 ± 16 against round 5's 119.5 ± 7.6, 12 seeds): the no-cooldown bomb trades
  about twice the hits both ways, and every crew's blasts break the other's trail. Mass-game balance is a lab question.
- ~~**The shield on a touch screen**~~ **closed 2026-10-21** (with the boost, which had the same gap): the helm read
  `InputStatus`'s analog triggers, which no phone writes. The hull now binds `RightStickAction` → `CrewTriggerRT` and
  `LeftStickAction` → `CrewTriggerLT` (`CrewTriggerActionSO` → `OrcaCrew.SetTrigger`), the events a pad's triggers, the
  keyboard's shifts and a phone's thumb lifts all raise; the Boost Tank card names RT and Danger Shield LT, and
  `TouchControlProfiles`' Orca row shows the lift glyphs on them. `author_orca_assets.py --check` holds the bindings and
  the card inputs (KITE_NAVIGATOR.md "The phone boost" has the why). Not flown on a phone.
- **The duo-vessel system** (`cece/sharp-tesla-j0kd7z`, `/duo-vessel`) moves seat swapping into `CrewSeat`. Fold the
  Orca's seats into it when it lands.
- **`EnumIntegrityTests` count:** 23 after the merges with the Starling (21) and the Marlin (22). bleeding-edge itself asserted 19 against 21
  members, so the test was red before this branch. The Goby (`cece/sharp-tesla-j0kd7z`, 18) makes it 24 when it lands.
