# The Meerkat: the wormhole vessel (`VesselClassType.Meerkat = 28`)

Cloned from the Vessel Studio (2026-10-27, `/artifact-to-unity`): the Meerkat page of the one Vessel Studio artifact
(https://claude.ai/artifact/3igBJJbNvJjsfJoBJnAMPa, source `Docs/Studios/VesselStudio/meerkat.html`, design
`Docs/Studios/MEERKAT.md`). The artifact is the source of truth: tune there, then clone (`studio_to_unity.py`).

**Where it stands (updated 2026-11-01, Ys-bleeding-edge):**
- **Cloned from the artifact:** rounds 1-26.
- **Changed in Unity since (Yash, 2026-10-29 to 11-01), see the paragraphs below:**
  - the wormhole is a **Soliton Tunnel**, an environmental fundamental, and the omnicrystal grows a **Soliton Network**;
  - both ride as a **slip-and-slide** (`SolitonTunnelRider`, no left stick; this replaced round 24's left-stick slide);
  - the look is the **plain wormhole** of `Docs/Shaders/WORMHOLE_SHADERS.md` §16 (2026-11-01).
- **2026-11-20 (Yash: "the visual will be like a wormhole ... anything inside a wormhole won't interact with anything
  outside the hole"):**
  - the look is a **real wormhole** (`WORMHOLE_SHADERS.md` §17): a mouth shows the place round its other mouth, its
    ring flares as it forms, and leaving throws one ripple;
  - **riding, the camera sees only the tube's inner wall** (2026-11-22, Yash: "players should not be able to see outer
    world that time, it's like gliding through the inner surface of the space-time hole, and exiting to the universe
    again"; `WORMHOLE_SHADERS.md` §18): a grid on bent space that follows the tube's path, the riders in it, and the way
    out as a light that opens onto the world;
  - **nothing inside a tube touches anything outside it**, on every machine: §11 is the audit.
- **Still as built here:**
  - inside any tube the hull is phased (§9, round 25; widened to every machine and every kind of contact in §11);
  - Space's surface area sizes a wormhole (§8, round 23), and the swallow carries things first in first out;
  - Mass sizes the network (§7a, round 26);
  - Garrett's four abilities are in (§10).
- **The artifact and the game agree again (round 27, 2026-11-03):** the slip-and-slide, the plain wormhole and Yash's 14
  Unity numbers are in the artifact; `studio_to_unity.py --vessel meerkat --check` reads 80 mapped, 0 drift.
- **The Rift (round 28, cloned 2026-11-03, round 28b):** the omni crystal's ultimate is a Wraith-style void run that
  lays a rift (§7b); the Soliton Network is one selector away (`omniMode`).
- **Its own hull, HUD, icons, class cards and phone profile (2026-11-03):** §5.
- **Nothing here is editor-verified yet.** The open hand tests are the Meerkat entries in
  `Docs/UNITY_VERIFICATION_CHECKLIST.md`; two of them are marked SUPERSEDED. The report is `Docs/Reports/MEERKAT.md`.

**Wormhole look, 2026-10-29 (`feat/wormhole-pc-unified`, PR #1624, the calm-jelly round):** ONE look ships, the same
for the trunk (a formed tunnel) and the root (an omnicrystal network's channel), each with its own numbers. It is a clear,
calm, slightly jelly-like hollow in space: bent space, a slow breath and a faint white rim, with no water and no tint.
Comfort settings keep the ride calm. The config's look groups are Comfort, Trunk Look / Shape / Ride, Root Look / Shape /
Ride, Kit, and Miscellaneous (`SolitonTunnelLook.cs`, `SolitonTunnel.shader`). The contour-field knobs, YASH'S /
GARRETT'S presets (`MeerkatWormholeHQ`), and the earlier bridge, warp, calm wall, water pipe, tree and root inside are all
gone. Sections below that mention them are history. Every field, default and comfort tip:
`Docs/Shaders/WORMHOLE_SHADERS.md` §14. Restore steps: §13 (from `0c8c5218c`) and §12.

**The look now, 2026-11-01 (Yash: "I want the wormhole effect back, that looks realistic ... plain worm hole with wider mouth
looking cool from outside and inside, bending and warping of space time"):** a plain wormhole, one full-screen pass
(`SolitonTunnel.shader`, `SolitonTunnelLensPass`). It has a wall bend, a gravitational-lens mouth with an Einstein ring and
a throat shadow, and a throat stretch inside. Wider mouths: `mouthDiameter` 44 and `networkMouthDiameter` 18. The network
shimmer and pulses and the spindle bridge over formed tubes are removed; the reticle keeps its frame. Every field and the
tuning tips: `Docs/Shaders/WORMHOLE_SHADERS.md` §16. This supersedes the jelly-look paragraph above and the "jelly lens
plus the additive spindle bridge" in the next one.

**Bent space only, 2026-12-03 (Yash, after flying it: "It's just like an opaque tunnel ... don't keep those glowy
rings in the opening. Rather, the distortion itself should be an indication that there is a tunnel"):** riding a tunnel
looks out through clear, slightly jelly glass, like an aquarium tunnel (Yash, the same day: "It's too distorted inside
the tunnel ... just a refraction of tunnel's glass surface"; `WORMHOLE_SHADERS.md` §20). The Einstein ring and the forming flare at a mouth are removed, and the wall's edge
light and glint fade out at each opening. The ride camera stays inside the tube (`MeerkatSolitonMath.RideCameraAlong`,
`KeepInsideWall`). A tunnel still closes 10 seconds after its maker comes out (`staySeconds`); one nobody finished riding
now closes too (`unriddenSeconds`, 20); a sentinel-held tunnel stands as before. Every field, what was removed and how
to restore it: `Docs/Shaders/WORMHOLE_SHADERS.md` §19 and §20. This supersedes "an Einstein ring" in the paragraph above.

**Soliton Tunnels, 2026-10-29 (Yash; supersedes the trunk / root / labyrinth wording below, which is history):** the
Meerkat's wormhole is a **Soliton Tunnel**, an environmental fundamental (`Assets/_Scripts/Controller/Environment/SolitonTunnel/`,
`Docs/Shaders/WORMHOLE_SHADERS.md` §15). RT forms a **single tunnel**; an omnicrystal grows a **Soliton Network**. Each
kind's look, shape, life and ride is a `SolitonTunnelConfigSO` (`Assets/_SO_Assets/Environment/SolitonTunnel/SolitonTunnel.asset`
and `SolitonNetwork.asset`), which `MeerkatSolitonConfig` references (`tunnelConfig`, `networkConfig`); edit them in
**FrogletTools > Environment > Environmental Fundamentals** (`Docs/TOOLING.md`). The look is the clear jelly lens plus the
additive spindle bridge, with a configurable domain tint. The ride is a **slip-and-slide** (`SolitonTunnelRider`): radial
gravity pulls you onto the inner wall, which you slide along with an occasional bounce; no nose lock and no left stick; RT
gives a small push (`thrustOn` / `thrust`); you leave at the speed you actually carry (the slingshot, × `exitMultiplier`).
Garrett's kit (swallow, exit portal, sentinels, the rush) is unchanged in behaviour and runs on the Soliton types. The
Lavalamp lab is deleted (restore: §15 of the shader doc). Anything can place tunnels without a maker:
`SolitonTunnelPlacer`.

Yash, 2026-10-27: *"This will be Meerkat, a new vessel ... with all its things similar to the Stoat. Just rename to
Meerkat and keep only one ability of the wormhole."* It is the Stoat studio's Gate mode, made its own vessel.

**Its four abilities are Garrett's kit** (§10, with §8's surface area and swallow, 2026-10-28; Garrett's design, approved by Yash 2026-10-28: *"Garrett has
already defined all the elemental abilities, so we're gonna implement those, and it also has the Space ability, which
pulls prisms inside the tube"*): Space **Soliton** (the wormhole, RT), Time **Faster Ride** (passive), Mass **Exit
Portal** (passive), Charge **Sentinel Mode** (Y).

## 1. How it flies

**One thumb** (`MeerkatVesselTransformer : SingleStickVesselTransformer`). The left stick's Ease(2 × stick) yaws and
pitches at full throttle and banks into the turn, which leaves the right thumb always free. The studio's flight is on
the prefab:
- `PitchScaler` = `YawScaler` = 120 (`pitchYaw`);
- `RollScaler` 15.6 (`bankShare` 0.12 × `roll` 130);
- `DefaultThrottleScaler` 60 (`cruise`).

**The wormhole, its one ability** (`MeerkatSolitonExecutor`, numbers on `MeerkatSolitonConfig.asset`):

| Input | What it does |
|---|---|
| Right stick | The bend's direction (any way) and angle, as far as it is pushed, up to `bendMaxDegrees` (150°) |
| LT (`LeftStickAction`) | The straight shaft before the bend: `shaftMin` released to `shaftMax` squeezed. A pad's analog trigger is read live; a key or touch ramps to full in `keyRampSeconds` |
| RT (`RightStickAction`) | Forms the tunnel once the reticle is 60% grown, and dives in. The last tunnel collapses at once |
| X (`Button1Action`) | The stance (`StoatHoldAction`), kept from the Stoat; forming a tunnel ends it |

- **The shape** (round 22, Yash: *"it should always bend from the center rather than bending from one of the ends to a
  small knot"*): the tunnel is still S (LT's shaft) + `bendRadius` × θ (the stick's turn) long, but its centreline is ONE
  conic arc, symmetric about its middle, the conic's vertex where it turns sharpest (`SolitonTunnelShapeMath.Conic`,
  `OvalOf`, `At`, `BendAngle`).
  - How oval it is grows with its length: `ovalShortest` (0.2, nearly a circle) at the shortest tunnel to `ovalLongest`
    (1.1, a little hyperbola) at the longest.
  - Its middle never turns more than `ovalMaxSharpness` (8) × as sharply as its ends, so a long, sharply turning tunnel
    stays a smooth oval and never a knot at its centre; gentle long turns are hyperbolas, with nearly straight arms.
  - Round 7's straight shaft, then a hook at the far end, is gone. The reticle, the bridge, the tree, the warp tube, the
    ride, the AI's plan and the water pipe's lens all follow the same arc.
  - The throat (`throatDiameter`, 8 u) and the entry and exit (`mouthDiameter`, 26 u since round 10) are fixed: set on the
  config at edit time, never by the sticks.
- **The reticle** is always on the nose, `reticleAhead` ahead. Only its pilot sees it.
  - It eases toward what the right stick and LT ask for over `reticleSmoothSeconds`, so it glides rather than snaps.
  - It is the wormhole's own wireframe (round 9, Yash: *"the reticle is the silhouette of the geometry"*): the bridge's
    `bridgeRings` × `bridgeSpindlesPerRing`, `bridgeRibs` and `bridgeSpindleThickness`, in the same places, condensing
    the same way (`SolitonTunnelView.BridgeFrame`), with no glass and no path.
  - It is dim at its way in, by your nose, and brightest at its far end, so the bend stands out
    (`reticleNearLight` 0.25, round 11).
  - Its own controls are its brightness (`reticleIdleAlpha` at rest, full while you shape it) and its colour: your
    domain colour toward white by `reticleWhite`. The bridge's spindles take `bridgeWhite` the same way.
- **The slide** (round 24, Yash: *"make the main tube as same as the roots ... we can slide through the main tube rather
  than making it an automated special move ... Both are same things. One single, one a network"*). The tunnel is a
  network of ONE channel (`SolitonTunnelMath.Single`, through `SolitonTunnelMath.ITubePath`: its centreline the exact conic
  arc, its wall the hyperboloid), flown by the roots' own flight (`SolitonTunnelMath.Step`, §7), read the same way:
  - the hull dives straight to the mouth, then carries its speed in (up to `rootMaxSpeed`);
  - it cruises along the tube at `rootCruise` (45) on its own, its nose following the tube;
  - **RT** pushes it faster by `rootThrust` up to `rootMaxSpeed` (90);
  - the **left stick** moves it round the tube (`rootMove`, calmed by `rootDrag`); the wall bounces it (`rootBounce`);
  - it comes out of the far mouth on the tunnel's last heading, or back out of the way in, at `rideExitMultiplier` (1.2)
    × its speed before the tunnel, and eases back to cruise.
  - Round 6's `rideEntryMultiplier` and `rideMidMultiplier` (the automatic ride) are retired.
- **Out.** The reticle comes back after `reticleDelaySeconds`, growing out of its centre over `reticleGrowSeconds`.
- **The camera** (round 10, Yash: "the cameras, why offset should always be zero, the vessel should be in the center of
  the screen and this way we don't need to lerp the camera during entering into the tunnel. It is like a sparrow"):
  - `MeerkatCameraSettingsSO` (forked from the Stoat's, which is unchanged): offset (0, 0, -21), no look lift,
    `chaseEaseRate` 0 with mode 0, so `CustomCameraController` hard-attaches it. The hull is always at the centre of the
    screen. `author_meerkat_assets.py --check` fails if the asset gains a height offset or a lag.
  - Riding (`MeerkatSolitonExecutor.StepRideCamera`): the camera stays the follow camera's own distance behind the hull,
    but ON the tube's centreline, looking at the hull, through `CustomCameraController.Spectate` with no blend. On the
    straight run in it is where the follow camera already was, so the hand-over is a cut nobody sees. Round the bend it
    never cuts the chord out of the tube.
  - Out of the far mouth it keeps to the tunnel's line until it is past the mouth itself, so it does not jump sideways.
  - The page measured: the hull exactly at screen centre, flying and riding; the camera within 0.29 u of the line, in
    the tube and past the exit; its step at RT and at the exit no larger than a normal frame's.
  - Round 8's `rideCameraBack`, `rideCameraLookAhead` and `rideCameraBlendSeconds` are retired.
- **The dolly zoom.** While a tunnel flies the hull, the game's speed tunnel (`VesselSpeedTunnel`: the narrower field of
  view and relaxed Panini every vessel gets with speed) is `rideSpeedTunnelScale` (5) × its normal strength
  (`Docs/SPEED_TUNNEL.md` § The ride scale). The push-in follows the slide's speed (round 24).
- **Its life.** It forms out of its centre over `formSeconds` (never longer than 0.9 × the dive), stays `staySeconds`
  after its rider is out, then collapses to its centre over `collapseSeconds`. It then fades over 0.7 s.

## 2. What everyone sees

- **The bridge** (`SolitonTunnelView`): rings of spindles round the throat (`bridgeRings` × `bridgeSpindlesPerRing`)
  and ribs along it (`bridgeRibs`), over a glass surface (`bridgeGlass`), in the maker's domain colour.
  - They condense in from the centre as the tunnel forms and evaporate as it collapses.
  - A shimmer runs from the way in to the way out (`bridgeShimmer`).
  - Spindles fade within 30 u of the camera.
  - `bridgeVisibility` 0 hides it.
  - A spindle is a six-sided bipyramid drawn additively. The studio's note that the game would build it from `Spindle`
    prefabs is not done: a prefab per spindle is ~280 objects per tunnel.
- **The bent space** (off since round 4: `warpStrength`, `dentStrength` and `rippleStrength` ship at 0, and the pass
  then never runs; `SolitonTunnelLensPass`, `SolitonTunnel.shader`, `MeerkatWormholeWarp.shader`):
  - Each tube's wall bends the world behind it (`warpStrength`).
  - Each mouth dents space as wide as the mouth (`dentStrength`), fading within 3 mouth radii of the camera.
  - A collapse ripples the screen's EDGES only (`rippleStrength`, from `rippleEdge` out past the corners, over
    `rippleSeconds`).
  - The pass is injected from script while a tunnel or ripple is live, the `BlackHoleLensPass` route, and draws nothing
    otherwise.
- **The network.** The owner publishes each tunnel it forms, and its rider's way out, through
  `MeerkatSolitonNetworkRelay` (one `NetworkVariable`, protocol version 18: round 7 added the shaft and the bend radius). Every peer runs the same life from
  there.

### 2.1 Before and after RT (Garrett, 2026-10-27, from the Tube Lens Lab)

**One-click swap** (Yash, 2026-10-27): the config's Inspector has **YASH'S LOOK** (`formedLook` Bridge: the spindle
bridge after RT) and **GARRETT'S LOOK** (ContourField), from `Editor/Studios/MeerkatSolitonConfigSOEditor.cs`. They set
that one switch. Round 9 retired `reticleLook`: the reticle is always the wormhole's wireframe. The contour field
measures the tunnel's centreline (`SolitonTunnel.shader` `MWTube`; round 22: 25 points along the oval arc, with circle
arcs between them, within 0.07 u of the exact arc).

Garrett flew the Tube Lens Lab (https://claude.ai/artifact/PEScFn528pACfFq2KVNJRF, source
`Docs/Studios/StoatTubeLensLab.html`) and picked a look: *"this looks so good it doesn't need the grid or anything else,
lets the lensing alone sell the effect."* Two switches on the config hold it, and both old looks are one setting away:
- **Before RT** (his `reticleLook` Bridge; since round 9 the only reticle): the reticle draws as the formed tunnel's
  bridge: its spindles (`bridge*` counts and thickness) and shimmer, in its pilot's domain colour. It condenses out of its
  centre as it emerges, at the reticle's own brightness. No lime path. Round 9 also took its glass away (a bare
  wireframe).
- **After RT, `formedLook` = ContourField:** a formed tunnel draws nothing: no bridge, no glass. It is only bent space.
  `SolitonTunnelLensPass` ray-marches each pixel through a thin shell on the wall, from `fieldInner` × r inside to
  `fieldOuter` × r outside, graded to zero at its edge (`fieldProfile`). Inside the shell the ray is turned by a field
  whose lines on the wall are the tube's own contours: `fieldPitch` 0° runs along the long lines, 90° round the rings.
  - `fieldDrag` pulls rays along the lines, `fieldTwist` turns them round, and `fieldGlass` × `fieldGlassIndex` refracts.
  - `fieldStrength` is about the bend, in degrees, of a head-on wall crossing; `fieldGrazing` evens out skimming rays.
  - `fieldFlow` In then out bends in at the way in and out at the way out.
  - `fieldRibs` gathers the field on `fieldRibRings` × `fieldRibLines` grid lines, which travel toward the exit at
    `fieldRibTravel` rings a second.
  - The tube is measured over its LIVE window, so the field ripples in from the centre and collapses with the tunnel.
  - The four tunnels nearest the camera take part. A vessel in front of the first shell a ray meets is not bent.
  `Bridge` brings back round 3's bridge and glass.
- **Numbers, round 11** (Yash, 2026-10-28: "a pleasant water ride experience through a water pipe. Transparent pipe
  ... I should not feel too much of warping ... performant"): a clear pipe of gentle glass, rendered against round 10
  in the Tube Lens Lab before choosing (`Docs/Studios/MEERKAT.md` Round 11).
  - strength 6, pitch 0 (along the flow, not round it), drag 0.5, twist 0;
  - glass 1 at Δn 0.05, grazing 0.9 (a ray skimming the wall from inside bends little, so the ride does not swirl);
  - flow Even (no sign flip mid-ride);
  - inner 0.1, outer 0.15, profile Smoother;
  - ribs 0.25 at sharpness 3 (soft ripples that travel toward the exit at 1.2 rings/s, 16 × 12): softer ribs also
    let the march take larger steps.
  - Garrett's pick was strength 18, pitch 90, drag 1, glass 0.4 at Δn 0.04, grazing 0.6, flow In then out, outer 0.12,
    ribs 0.9 at sharpness 8. Yash's round-8 tune was glass 1.579 at Δn 0.078, grazing 0.883, ribs 0.155 at 11.12,
    9 rings.
- **Not in the studio yet.** These 18 fields are not on the Meerkat page and not in `studio_to_unity/meerkat.json`, so
  `--check` neither maps nor drifts them. Bringing them onto the page (a Before/After panel) and mapping them is Yash's
  next step; the lab's GLSL (`tube`, `prof`, `ribF`, `fieldDir`, `trace`) is what `SolitonTunnel.shader` ports.
- **Cost.** Up to 256 march steps per covered pixel, at full resolution, in the existing lens draw. While a tunnel is
  ridden, every pixel is covered. Not profiled yet: profile before tuning (`/perf-hunt`), and move the march to a
  half-resolution offset target (as the tube warp does) if it shows.

## 3. The AI (input only, `/vessel-ai`)

The platform `AIPilot` flies the line. `MeerkatSolitonExecutor.Autopilot` adds the studio's `aiInput` / `aiGatePlan`,
line for line:
1. It waits until its reticle is back and its ring is more than `aiBentMinDistance` away. Only a bent tunnel is planned
   inside `aiStraightMinDistance`.
2. It tries 21 bends × 9 shafts (LT), and among those whose way out heads within 0.26 rad of the ring with 60 u to
   spare keeps the one that reaches the ring soonest: the slide at `rootMaxSpeed` (round 24: it holds RT), the flight on, and the turn left at
   the hull's `YawScaler` (round 7).
3. It holds its line (no left stick) while the right stick bends the reticle and LT squeezes for `aiShapeSeconds`.
4. It waits for its eased reticle to catch up (within 0.03, 1 s at most).
5. It presses RT through the REPLICATED press path.
6. Inside (round 24) it holds RT and keeps to the middle of the tube with the left stick (`SlideAutopilot`, the
   roots' `AiStick`).

`aiNoise` bends it off the mark (0, Hard, by default). Easy and Medium race on the gate race's own handicap
(`GateRaceHandicap`) in its gate race. `aiWormhole` off flies without tunnels.

## 4. Where it is offered

- **The Toybox Vessel Changer (lava lamp):** `ToyVesselRoster.Default` + `Vessel Prefab Container`.
- **Its Time mini-game:** Warpline (`GameModes.Warpline = 65`, `Arcade/WARPLINE.md`), its only one since 2026-11-22
  (Yash). Burrow Run (71), which was built as this hull's race, now seats the Jewel Wasp (`Arcade/BURROWRUN.md`).
- **Its Charge, Mass and Space games** (2026-11-15, `Arcade/MEERKAT_GAMES.md`): Sentry (`GameModes.Sentry = 105`, Sentinel Mode), Warren (`Warren = 106`, the exit portal) and Cave-in (`CaveIn = 107`, the soliton swallow and fire), in the arcade list. Each changes nothing about the kit and steers the AI only.
- **Its class card** (`SO_Class_Meerkat`, the Stoat's icons as placeholders) is in `SO_Classlist_All` / `_Classes`.

## 5. Stand-ins and open slots

- **Hull (its own since 2026-11-03):** `Meerkat.fbx` (`Docs/VesselModels/Meerkat.md`, `vessel_model/specs/meerkat.py`), a
  new hull on the Stoat's borrowed rig (the Goby's pattern): the same bones, rests, slots, shape keys and takes, so
  `StoatAnimation` still drives it and `author_meerkat_assets.py` swaps it in by the model guid alone (`--check` fails on
  a prefab still drawing `Stoat.fbx`). The class cards are rendered from it (`render_cards.py Meerkat`).
- **HUD (its own since 2026-11-03):** `MeerkatHUDVariant` (a copy of `StoatHUDVariant` with the same internal fileIDs,
  built by `author_meerkat_assets.py`, the Angler's pattern), `MeerkatHUDView` and `MeerkatHUDController` (the LOCKED
  four-icon row, charge → mass → space → time). One plate gauge per card: Charge, the sentinels standing out of the pool,
  in the ready colour while Sentinel Mode is on; Mass, the last exit portal's prisms still standing (of six); Space, the
  reticle growing back, in the ready colour once RT would form; Time, what is left of the ride, in the ready colour while
  riding.
- **The element map** (`ElementalAbilityMaps/Meerkat.asset`): Garrett's four rows (§10; Space's area and swallow are §8), written by
  `author_meerkat_assets.py`. `element_ability_table.py Meerkat`: 4/4 abilities, L5 gates 4/4; it prints Space as "NO SCALING"
  because Space's surface area is a direct level read the table cannot attribute (`MeerkatSolitonExecutor.SpaceLevel`), not
  because it does not scale.
- **The ability icons (its own since 2026-11-03, round 1):** `Assets/_Graphics/Icons/AbilityIcons/Meerkat/` from
  `Tools/Build/icon_kit/specs/meerkat.py` (guids in `Tools/Build/meerkat_icon_ids.py`): Sentinel Mode (the hull on sentry
  over the mouth it guards), Exit Portal (the way out ringed by six prisms), Soliton (the wormhole, an arch from one mouth
  to the other), Faster Ride (the hull shooting out of a mouth). Single white sprites; Garrett picks from the sheet
  (`Docs/Icons/sheets/meerkat.png`) per the `/ability-icon` round.
- **No `[CliCommand]`, no Unity tuning window:** tune in the artifact and clone. In play mode the
  `MeerkatSolitonConfig` asset's inspector changes are read live, for a quick look.
- **Touch (prototype, 2026-11-03, Yash; needs Garrett's sign-off and a phone test):** a ThumbLifts profile
  (`Tools/Build/author_touch_profiles.py`). The Meerkat steers off the left stick alone, so two thumbs are the pad's two
  sticks: the left flies, the right bends the reticle. Lift the left thumb to form the soliton (RT; held while riding it is
  the slide's push), lift the right to lengthen the straight shaft (LT, ramped over `keyRampSeconds`). Sentinel Mode is the
  Charge card's tap (a lift waits 0.12 s). A bend needs the right thumb down, so a long shaft forms straight.

## 6. Files

| Piece | File |
|---|---|
| Arithmetic (held to the page's goldens) | `SolitonTunnelShapeMath.cs`, `Tests/Editor/SolitonTunnelShapeMathTests.cs` |
| Config, actions | `Data Containers/MeerkatSolitonConfigSO.cs`, `MeerkatSolitonActionSO.cs` |
| Executor (reticle, form, ride, life, AI) | `Executors/MeerkatSolitonExecutor.cs` |
| Flight and ride | `Controller/Vessel/MeerkatVesselTransformer.cs` |
| Network | `Controller/Vessel/MeerkatSolitonNetworkRelay.cs` |
| Look | `SolitonTunnelView.cs`, `SolitonTunnelLensPass.cs` (with the contour field, §2.1), `_Graphics/Materials/Graphs/SolitonTunnel*.shader`, `Resources/SolitonTunnel*.mat`, `Controller/Environment/SolitonTunnel/` |
| The contour field's lab | `Docs/Studios/StoatTubeLensLab.html` (https://claude.ai/artifact/PEScFn528pACfFq2KVNJRF) |
| HUD | `UI/Controller/MeerkatHUDController.cs`, `UI/View/MeerkatHUDView.cs`, `_Prefabs/UI Elements/VesselHUD/MeerkatHUDVariant.prefab` |
| Ability icons | `Tools/Build/icon_kit/specs/meerkat.py`, `Tools/Build/meerkat_icon_ids.py`, `_Graphics/Icons/AbilityIcons/Meerkat/` |
| Phone controls | `Tools/Build/author_touch_profiles.py` (the Meerkat's row), `Resources/TouchControlProfiles.asset` |
| Prefab and registrations | `Tools/Build/author_meerkat_assets.py` (`--check`, `--self-test`) |
| The roots (§7) | `SolitonTunnelMath.cs`, `SolitonNetwork.cs`, `MeerkatOmnicrystalField.cs`, `Tests/Editor/SolitonTunnelMathTests.cs` |
| ~~The tree and the roots' look (§7)~~ deleted 2026-10-29 (`2ad5882115`; restore: `Docs/Shaders/WORMHOLE_SHADERS.md` §12) | `MeerkatTreeMesh.cs`, `MeerkatTreeView.cs`, `_Graphics/Materials/Graphs/MeerkatTree.shader`, `MeerkatRootInside.shader`, `Resources/MeerkatTree.mat`, `Resources/MeerkatRootInside.mat` |
| ~~The network's tube look (§7a)~~ deleted 2026-10-29 (`2ad5882115`; the look now: `WORMHOLE_SHADERS.md` §16) | `MeerkatTubeWallView.cs`, `MeerkatTreeMesh.BuildTubeWall`, `_Graphics/Materials/Graphs/MeerkatTubeWall.shader`, `Resources/MeerkatTubeWall.mat`; the channels in `SolitonTunnelView.Tube` and `SolitonTunnelLensPass` (`MWChannel`) |
| The swallow (§8) | `Executors/MeerkatSwallow.cs` (run by the executor; its arithmetic is `SolitonTunnelShapeMath.PullVelocity` / `CarryDistortion` / `SurfaceAreaThroat` / `TubeAdvance`) |
| The ride (round 24's one flight; since 2026-10-29 a slip-and-slide) | `Controller/Environment/SolitonTunnel/SolitonTunnelRider.cs` (`SlidePath`), `SolitonTunnelMath.ITubePath` / `Single` / `Step` (a tunnel is a network of one), `SolitonTunnelShapeMath.NearestAlong`, `MeerkatSolitonExecutor.StepRide` / `StepNetwork`; numbers per tube in `SolitonTunnelConfigSO` (Ride: Slip and Slide) |
| Phased inside a tube (§9, round 25) | `MeerkatVesselTransformer.Phased` (the hull's `IHullContactGate`), `SkimmerImpactor.HullTakesPrisms`; the game's omni crystal arms the network through `OmniCrystalImpactor.CollectedByVessel` |
| Studio map | `Tools/Build/studio_to_unity/meerkat.json` (69 mapped; `--check` 14 drift on 2026-11-01: Yash's Unity tuning, `Docs/Reports/MEERKAT.md` §5) |
| Garrett's kit (§10) | `Executors/MeerkatSolitonKit.cs` (the kit, its four L5 gates, the zap), `MeerkatSentinels.cs`, `MeerkatExitPortal.cs`, `MeerkatSolitonMath.cs` + `Tests/Editor/MeerkatSolitonMathTests.cs` (run outside Unity: `Tools/Build/meerkat_kit_harness/run.sh --self-test`), `Data Containers/MeerkatSentinelModeActionSO.cs`, `_SO_Assets/VesselActions/Meerkat/MeerkatSentinelModeAction.asset`; Space L5 Steal hooks `MeerkatSwallow` |

## 7b. The Rift, the omnicrystal's ultimate (round 28, cloned 2026-11-03)

Yash, 2026-11-03: "Yes, prototype the Rift" (after Apex's Wraith); then "the ability is not vanishing after certain time,
also make it in unity". The artifact's rounds 28 and 28b (`Docs/Studios/MEERKAT.md`), line for line where the game has
the same pieces:

| Piece | In the game |
|---|---|
| Into the void | An omnicrystal taken with `omniMode` = Rift starts a run (`MeerkatSolitonExecutor.StartRift`): phased (`MeerkatVesselTransformer.Phased`), heading for `riftSpeed` x cruise x the Time rush (`ComputeThrottleTarget`), steering as ever; no reticle, no soliton entry |
| Its end | `riftSeconds` (5), the length budget (the network's Mass reach x the cell's radius, `NetworkShare`, at least 100 u) or RT (a person only; the AI never ends one early) |
| The rift | The path sampled every 12 u, smoothed and laid as ONE channel with a mouth at each end (`SolitonTunnelMath.PolyFrom`, `SolitonNetwork.LayRift`), with RT's tunnel config (its look and slide), sized as a soliton of its length (Garrett's surface area by Space). Under 20 u lays nothing |
| Its life | `riftLife` (45 s) from the lay, then it collapses and fades (`SolitonNetwork.StayOverride`); nothing holds it for good (round 28b) |
| Riding it | Any Meerkat at its way in slides it as a network (`TryRideAnySoliton`, `SolitonNetwork.RiftStanding`), out of its way out on the slingshot |
| HUD | The Time card counts the run down in the ready colour (`MeerkatHUDView.SetRide`) |
| Tests | `Tests/Editor/MeerkatRiftTests.cs` |

**Not in the game yet:** Garrett's kit on a rift (the swallow at its way in, the exit portal at its way out, a sentinel in
Sentinel mode): `MeerkatSolitonKit` and `MeerkatSwallow` are bound to the conic `SolitonTunnel`. Rifts are not replicated
(`MeerkatSolitonNetworkRelay` publishes RT's tunnels and seeded networks; a rift's path would need a new payload and a
protocol bump), so other players see the hull fly but not the rift. The omni card's icon is still the network's.

## 7. The tree and the roots (cloned 2026-10-28 from the artifact's rounds 13-21)

Yash, 2026-10-28: *"in our YS bleeding edge, we already have a effect created. That's the very subtle watery tube. So that
one you need to keep in the project. Then the second one is this tree and this root ... the tree is just you get to travel
faster, but the OmniCrystal collection will actually trigger the root creation, the network of roots, just like in the
artifact. And we can navigate the root ... it need to be easily navigable. Our controls inside the root will be controlled
by left thumbstick."*

- **The water pipe stays.** `formedLook` ContourField and its round-11 numbers (§2.1) are unchanged: a formed tunnel is
  still the subtle watery tube, and the bridge is still one switch away.
- **The tree** (the artifact's rounds 13-15 and 20; `MeerkatTreeMesh.BuildTree`, `MeerkatTreeView`, `MeerkatTree.shader`):
  - Every formed tunnel, everyone's, wears a dead tree: a trunk round the whole tunnel, `trunkTop` × the mouth at the way
    in (its top cut) to `trunkBase` × at the way out (its bottom cut), ridged (`trunkBark`, `trunkRidges`) and gnarled
    (`trunkGnarl`).
  - Its bore is the tunnel's own wall (round 20: the trunk is the wormhole): a smooth sheen with no lines, a little
    denser than the bark (`tubeInner`). Its cut faces carry `trunkRings` tree rings.
  - Up close (15-90 u from the camera) the bark's lines fade, so the ride is calm (Yash: "the outer part can be very rough
    and edgy, the inner tube need to be very soft ... calming, inviting").
  - `branchCount` bare branches grow out of its top `branchZone`, in pairs (`branchSymmetry`), leaning `branchUp`,
    `branchLength` × the mouth long, forking `branchForks` times.
  - It is drawn in the wall's watery glass (`trunkGlass` face-on, `trunkRim` at the `trunkFresnel` silhouette, the bark's
    fissures `trunkGrain` × `trunkGrainLines`), the maker's domain colour toward white, flowing slowly.
  - It shows exactly the tunnel's live window, so it ripples out with the tunnel and collapses with it. Each branch grows
    over `branchGrowSeconds` once the tunnel's front reaches its root. `trunkVisibility` 0 hides it.
  - The ride is unchanged: the tree is the tunnel's look, and the tunnel is how you travel faster.
  - Not ported: `trunkWarp` (the tree bending space would need the lens pass).
- **The Omnicrystal ability, the roots** (rounds 16-21; `SolitonTunnelMath`, `SolitonNetwork`, `MeerkatOmnicrystalField`,
  the executor's roots half):
  - **Omnicrystals** (`omniCount`, gold; `omniOn` 0 switches the ability off):
    - In no race since 2026-11-22: Burrow Run laid them half way between the rings of a lap (`ForCourse`) and now
      seats the Jewel Wasp, so nothing calls `ForCourse`. Whether Warpline lays them is open.
    - In a scene with no course (the Toybox's Vessel Changer), the local Meerkat lays them ahead of itself, 300 u on and
      200 u apart. It lays them again 6 s after the last is taken.
    - Fly within 18 u of one and it is yours.
  - **The roots grow at once** from the hull, spreading every way (`labyrinthSpread`). Taken inside a tunnel, they grow
    the moment you are out (round 21, the artifact does the same).
  - **Their size is your last trunk's**: its shaft against the longest LT digs. The smallest trunk gives
    `labyrinthBranchPointsMin` forks, `labyrinthOpeningsMin` tips and `labyrinthRadiusMin` reach; the biggest gives the
    `...Max` numbers.
  - The roots are `labyrinthDiameter` wide, flaring to `labyrinthMouthDiameter` at the source and the tips, and taper to
    `rootTip` × toward the tips. They wander (`rootGnarl`) and dig out from the source over `labyrinthFormSeconds`.
  - They stay `staySeconds` once you are out, then collapse like a tunnel. A new omnicrystal's roots, or a new tunnel,
    collapse the last ones.
  - **Inside you fly on the left stick** (`MeerkatVesselTransformer` hands the move to `MeerkatSolitonExecutor.StepRoots`):
    - you cruise along the root on your own (`rootCruise` 45 u/s), your nose following it;
    - the left stick moves you round the root, the way it turns your nose outside (right is right; up is nose-up, so
      Invert Y applies), by `rootMove`, and `rootDrag` calms the drift;
    - RT pushes you faster (`rootThrust`, up to `rootMaxSpeed` 90);
    - the walls bounce you off (`rootBounce`); `rootGravity` (0 = off) can draw you to the floor;
    - move into a root at a fork to go down it; fly back past a fork and you are in the root before it;
    - out of a tip you fly on along it at your entry speed × `rideExitMultiplier`; back out of the source you leave
      facing out.
  - **The camera** rides the root's centreline 12 u behind you (into the root behind you when that is behind), half your
    way out to the wall, so it is always inside the root.
  - **From inside, a soft inner tube** (`MeerkatRootInside.shader`; Yash, 2026-10-28: "there should not be any black
    colored fill"): while you are in a network, its roots draw their inside as one slow warm tone, a little dense
    (`rootOpacity` 0.32), denser at its silhouette, lit by your lamp (`rootLamp`). The world outside still shows through,
    and far walls fade to clear `rootFog` (240) u off. Each root's ends stay open. From outside the roots are bark in the
    watery glass (`rootGlass`, `rootRim`, `rootGrain`).
  - **The AI** (input only): in the roots it holds RT and steers across the root with the left stick, toward the middle,
    or at a fork toward the side of the root that leads nearest its ring. A rookie (`aiNoise`) sometimes picks wrong.
  - **The network**: the owner publishes each network (seed, trunk size, the hull's frame, the omnicrystal taken) and its
    rider's way out through `MeerkatSolitonNetworkRelay.n_roots` (protocol version 22). Every peer grows the same roots,
    because `SolitonTunnelMath` is double precision and ported from the page bit for bit (its `rng` included).
  - Not ported: the soil (`soil*`: strata walls, stones, hanging roots), `omniAtOnce` 0 (an omnicrystal arming the next
    RT), the labyrinth reticle's wireframe (`labyrinthRing*`, `labyrinthRibs`, `labyrinthRoughness`), and the fork call-out
    (`forkHintSeconds`, a HUD line). No HUD text was added (player-facing text needs authored fields first). The roots'
    sound is the empty `rootsEvent` slot.
- **The shaders** are a recipe now: `Docs/Shaders/WATERY_GLASS.md`.
- **Tests**: `Tests/Editor/SolitonTunnelMathTests.cs` holds the rng, four layouts, the built roots and a 500-step flight
  (forks and bounces) to the page's own numbers. All 40 Meerkat math tests pass outside Unity (dotnet, with Unity
  stubs). The tree, the field, the camera and the look have not been opened in the Editor yet
  (`Docs/UNITY_VERIFICATION_CHECKLIST.md`).

## 7a. Round 26: the network of wormholes (cloned 2026-10-28 from the artifact's round 26)

Yash, 2026-10-28: *"We will use two terminology. One is wormhole, another is network. Wormhole is what we get by just
normally pressing triggers and right thumbstick ... the simple tube visual. The network of wormhole tubes will come by
collecting omnicrystals ... it will also look same as the single wormhole tube ... it will always be large, despite the last
wormhole's length or anything. Depending on mass, it can increase, decrease its size ... if it has full mass, then it will be
the largest, covering the entire cell."* §7's tree and roots are switched off and the network is a network of wormholes.

- **Off, kept:** `trunkVisibility` 0 (the tree round a wormhole), `rootBarkVisibility` 0 (new: the network's bark skin),
  `rootOpacity` 0 (its old inside wall). `MeerkatTreeView` builds and draws nothing while they are off; the meshes, shaders
  (`MeerkatTree.shader`, `MeerkatRootInside.shader`) and materials stay in the project, unreferenced at these values, so the
  look can come back from the config.
- **One tube, a wormhole's and each of the network's** (`SolitonTunnelView.Tube`: the conic arc or a channel's polyline):
  - the contour field's water pipe (`formedLook` ContourField, shipped): `SolitonTunnelLensPass` takes the channels as 3D
    polylines (`MWChannel` in `SolitonTunnel.shader`, 25 points at even steps of s with their radius, the channel's
    carried normal in `_MWTubeNorm`), the four tubes nearest the camera, wormholes and channels alike. A channel's distance
    is to the nearest point of its dug window, a wormhole's to its middle, as before. The pass now also runs while only a
    network is live;
  - the Bridge look (YASH'S LOOK): the bridge and its glass on every channel too, through the same `BridgeFrame` / `Fill`;
  - the warp tube (`warpStrength`, shipped 0): every channel too;
  - the calm inner wall: `MeerkatTubeWallView` + `MeerkatTubeWall.shader` (`Resources/MeerkatTubeWall.mat`), round 21's bore on
    its own (`tubeInner`, the Fresnel at `trunkFresnel`), built once per tube (`MeerkatTreeMesh.BuildTubeWall`). Cost: a
    wormhole 57 × 25 vertices; a channel a ring every 4 u, at most 64 rings, so at most 1,625 vertices and 3,072 triangles a
    channel and about 127,000 vertices for the largest network (78 channels). Not profiled yet.
  - A tube still wrapped in the old look (tree or bark switched back on) has no bridge and no wall of its own, as rounds
    20-22.
- **Mass sizes the network** (`MeerkatSolitonConfig.networkReach`, an `ElementalFloat` on Mass: Min 0.5 at Mass 0, Max 1 at
  Mass 10, floored at 0.05; the page's `networkReachAtZero` / `networkReachAtFull`, written by hand because
  `studio_to_unity.py` cannot write an elemental block). When the omnicrystal is taken the owner reads it with `EvaluateLive`
  (`NetworkShare`) and publishes it in the relay's size float (the payload layout is unchanged, so protocol 22 stays; both
  machines must run this build, or a peer reads the share as round 17's trunk size). Every peer grows the same network
  from it (`SolitonNetwork.Grow`):
  - the cell (`SolitonNetwork.ResolveCell`): the nearest active `Cell`'s centre and the larger of its `SenseRadius` and,
    in a race, `RaceCourseSource.DefaultOuterRadius` (1,080 u, the race shell) and the farthest ring + 60 u; with neither,
    the race shell;
  - `SolitonTunnelMath.NetworkSize`: reach = share × the cell's radius, never under `labyrinthRadiusMin`; the centre that
    share of the way from the hull to the cell's centre (inside the cell; the whole cell at Mass 10); its forks and openings
    from `labyrinth*Min` to `labyrinth*Max` as its reach goes from `labyrinthRadiusMin` to `labyrinthRadiusMax`;
  - `SolitonTunnelMath.BuildNetwork` / `NetPlace`: every opening on the network's sphere, every fork on the straight line
    toward its openings (Garrett's Omnicrystal Network Lab's layout rule: the way to an opening runs close to the straight
    line, median 1.13-1.22 ×).
  - The executor's only change: `GrowRootsHere` passes `NetworkShare` where it passed the last trunk.
- **Kept:** the omnicrystal pickup (`StepOmni` on the simulating machine, AI or human: `MeerkatOmnicrystalField.TryTake`,
  then `GrowRootsHere` at once, or the moment the hull is out of a wormhole; the artifact's `omniAtOnce` 1), left-stick
  flight inside (`StepRoots`), the AI in the network (`RootAutopilot`: RT held, the fork leading nearest its ring), the camera
  on the channel's centreline, the life and collapse.
- **Tests:** `SolitonTunnelMathTests`: `NetworkSize_IsThePages` and three `Network_*_MatchesThePage` layouts from the page's own
  `labLayout` / `netPlace` (12/12 under dotnet with an NUnit stub; a 0.45 → 0.40 mutant of the fork step fails all three).

## 8. Garrett's soliton: the surface area and the swallow (cloned 2026-10-28 from the artifact's round 23)

Yash, 2026-10-28: *"first we're gonna revert the mass ability as Garrett has said. So the width of the tubes shell will be
dependent on this mass ability. The longer the tube, the thinner the tube gonna be ... make sure you follow Garrett's rules
... we also need to make so that the prism gets sucked in from this one side and gets sucked out on the other. And the
prisms will be distorted while traveling through this wormhole. The prisms and all the environmental materials that are
destructible or interactable ... sucked in. From a certain radius. And sucked out from the other side."*

**The size: Garrett's surface area** (`Docs/Studios/MEERKAT.md` § "Garrett's direction: the soliton kit"). At a given
**Space** level a soliton keeps one surface area A, so a longer tube is thinner and a shorter one fatter. Garrett puts the
area on Space and gives Mass the exit portal, so Mass no longer sizes the tunnel in the artifact's kits; round 17's
Mass sizing was never ported here, so in the game "revert" is only the area.
- `SolitonTunnelShapeMath.SurfaceAreaThroat` (the page's `kitThroat`): b = A / (2π L g(k)), g(k) = (k + asinh(√(k²−1)) /
  √(k²−1)) / 2, with k the authored mouth / throat (26 / 8 = 3.25), a 0.25 u safety floor and the mouth k·b.
- A = `areaL0` (6,000 u²) to `areaL10` (18,000 u²) by the hull's Space level (`ResourceSystem.GetLevel(Element.Space)`,
  read every frame the reticle is shaped, so a crystal taken mid-flight resizes the next tunnel; the AI plans with it
  too). A hull with no element levels keeps the authored fixed size.
- At Space 5 (A = 12,000 u²): the shortest tunnel (60 u) has a 33 u throat and a 108 u mouth; a 200 u tunnel 9.9 u and
  32 u; the longest (757 u) 2.6 u and 8.5 u. Remote peers get the owner's b and M with the tunnel, so everyone draws the
  same size.

**The swallow** (`MeerkatSwallow`, run by `MeerkatSolitonExecutor` for its tunnels, on every peer):

| Stage | What happens | Keys |
|---|---|---|
| Pull | Every prism (shielded too, never super-shielded) and every crystal (an omni crystal, or an elemental one not yet collected) within `suckRadius` of a standing tunnel's way in is drawn to it: `suckSpeed` × `suckRadius` / distance, up to `rootMaxSpeed`, swirling round the axis at a third of that. Four looks a second. A plant's prism is plucked first (`HealthPrism.LeaveAsSkeleton`); a creature's body, a prism still growing in and our own fresh trail are left alone | `suckRadius` 90, `suckSpeed` 30 |
| Swallow | Within `swallowShare` × the opening radius it enters, its place across the mouth kept as a share of the radius | `swallowShare` 1.5 |
| Carry | Along the centreline at the slide's top speed (`rootMaxSpeed`; round 25 retired `carrySpeed`), never nearer than 6 u behind the rider ahead of it (`TubeAdvance`: first in, first out), held to the wall's narrowing, stretched along the tube to 1 + `carryStretch` at the middle (none at the mouths), squeezed across by 1 / √ of that so its volume is kept, and twisted `carryTwist` turns mouth to mouth (`CarryDistortion`) | `rootMaxSpeed` 90, `carryStretch` 2, `carryTwist` 0.5 |
| Fire | Out of the way out along its last heading at `fireSpeed` (a crystal at half), its own scale back, gliding to rest over `fireGlideSeconds`. A tunnel that collapses fires out all it holds at once | `fireSpeed` 120, `fireGlideSeconds` 3 |

- **A moving prism** (`Docs/PRISM_MOTION.md`): a pulled or gliding prism that runs into a plain prism destroys both,
  scored to the tunnel's maker (`PrismMotion.Annihilate`); a shielded collision bounces (`PrismBounce`, the shared
  `shieldBounceRestitution` 0.6 = the page's `bounceRestitution`). Everything one Meerkat moves is a mover of the same
  step (`PrismMotion.MoverSteps`), so what it pulls in together never breaks itself, as the Jacks' net's catch does not.
  Carried prisms are not contact-tested (they are inside the tube).
- **Crystals** move on each machine, as the Jacks' net carries them; the machine that decides the hull relocates the
  cell's omni crystal where it comes to rest (`CrystalManager.RelocateCrystal`). A crystal another hull picks up or
  something else moves (more than 15 u from where the swallow left it) is let go.
- **Caps:** `swallowPrismCap` (256, a performance cap, not in the artifact) prisms per Meerkat; the prism-motion ladder
  picks boxes or spheres by the count.
- **Not modelled:** the Meerkat's own omnicrystals (`MeerkatOmnicrystalField`) are not swallowed; a carried prism is not
  hit by a rider in the same tube.

## 9. Inside a tube is another dimension; the game's omni crystal grows the roots (round 25, 2026-10-28)

Yash, 2026-10-28: *"anything that passes through the tunnel doesn't interact with the outer world ... It's like going
through another dimension, without interacting with real objects. When it comes out of the hole, then it interactable
again"*; *"the prisms that get sucked in that same wormhole ... hits my vessel inside the hole ... Make sure the prisms
and the vessels both travel in the same speed variations. So that anything that enters the wormhole at first will get out
of the wormhole also without clashing"*; *"I am collecting omnicrystals in lava lamp, yet I don't see the network
wormholes getting created"*.

- **Phased.** While a tunnel or the roots fly the hull, `MeerkatVesselTransformer` (the hull's `IHullContactGate`) says
  its touch takes no prism and no crystal. That is read by both halves of every contact: the hull's
  (`VesselImpactor`), the prism's (`PrismImpactor`), the crystals' (`ElementalCrystalImpactor`, `OmniCrystalImpactor`)
  and now the skimmer's prism skim too (`SkimmerImpactor.HullTakesPrisms`). Out of the mouth, it is solid again.
  - 2026-11-20: that gate only ever covered prism and crystal touches, and only on the machine that flies the hull.
    §11 lists what it left open and what closes each one.
  - A race ring threaded inside still counts: rings are a sweep (`CrystalRaceRing`), not a touch.
- **First in, first out.** A carried prism or crystal moves at the slide's top speed, never nearer than
  `SolitonTunnelShapeMath.TubeGap` (6 u) behind this Meerkat's rider ahead of it (`TubeAdvance`). So a stream that went in
  after you stays behind you, and nothing inside overtakes anything. Carried prisms are posed, not contact-tested
  (§8), and the phased hull ignores them anyway.
- **The game's omni crystal.** Any omni crystal this hull collects arms the roots, as a Meerkat omnicrystal does: the cell's,
  the freestyle conveyor's, Lava Lamp's, any mode's. It comes through `OmniCrystalImpactor.CollectedByVessel`, raised where
  the crystal's vessel effects run: on the machine that resolves the collect, and on the pilot's machine when it replays
  them. The executor acts on it only on its hull's simulating machine, so the player's machine for a player and the
  server for the AI. Before this, only the Meerkat's own gold omnicrystals did it, and those are laid for the local human
  pilot only, so in Lava Lamp nothing grew.

- **Its own impactor container (2026-10-29).** The Meerkat shared `StoatImpactorDataContainer` from b8d6ef57a, so once Fulmen
  went on the Stoat, a Meerkat's omni crystal also fired Fulmen and Overclock. It now has `MeerkatImpactorDataContainer`
  (the same prism effects; crystals: haptics only), so the Soliton Network is its one omni-crystal ability (Yash: "I want
  Soliton Network as Omni-crystal ability of Meerkat").

## 10. Garrett's kit: the four abilities (2026-10-28)

**Garrett's design, approved by Yash 2026-10-28.** The design is Garrett's (`Docs/Studios/MEERKAT.md` § "Garrett's
direction: the Meerkats and the soliton", on `cece/lucid-brown-ykcmhu`); the artifact models it under the Kit dropdown's
"Garrett's kit" (`Docs/Studios/VesselStudio/meerkat.html`, round 18), and this is a port of the page's kit functions and
numbers (`kitOverrides`, `kitAddSentinel`, `kitZaps`, `kitPortal`, `kitTryRide`; `kitThroat` and the swallow are §8's
round-23 port). The arithmetic is `MeerkatSolitonMath` (6 tests on the page's own numbers); the kit is
`MeerkatSolitonKit`, a component beside the wormhole executor, which (with `MeerkatSwallow`) carries only small hooks
marked `[Garrett's kit hook]`.

| Element | Ability | Input | Scales with the level | L5 |
|---|---|---|---|---|
| Space | Soliton | RT (`RightStickAction`) | the surface area `areaL0` / `areaL10` 6,000 → 18,000 u² (§8) | Steal |
| Time | Faster Ride | passive | the rush `rush` 1 → 1.4 | Boost Out |
| Mass | Exit Portal | passive | the portal's size `portalSize` 0.4 → 0.9 | Danger Portal |
| Charge | Sentinel Mode | Y (`Button4Action`, F on a keyboard) | the petals a zap takes `zapPetals` 0.1 → 0.25 | Six Sentinels |

Every number is the page's shipped value, by the page's own key (`MeerkatSolitonConfig`, its "Garrett's kit" headers):
the plain keys are mapped in `studio_to_unity/meerkat.json`; each ElementalFloat is the page's L0 / L10 pair.

### 10.1 Space: the Soliton (RT)

- **The wormhole IS the soliton**: a standing tunnel in space that anyone may ride.
- **Its surface area (the Space level) and its swallow and fire are §8** (round 23: `SolitonTunnelShapeMath.SurfaceAreaThroat`,
  `MeerkatSwallow`). This kit's own surface-area function and swallow (`MeerkatSolitonPrisms`) were removed in the merge
  with round 23, which is the one port: the numbers were the same (6,000 → 18,000 u², the 0.25 u floor, at least 10 u), and
  round 23 reads the integer Space level (0-10) where the kit read an ElementalFloat.
- **L5 Steal** (`MeerkatSolitonKit.Stamp` sets the tunnel's steal bit, published with it; `MeerkatSwallow.Swallow` steals):
  each prism the soliton swallows is stolen into the Meerkat's domain (`Prism.Steal`) the moment its run through the tube
  starts, so it leaves the way out already theirs. Super-shielded mass is never moved, so it is never stolen.
- **Shielded prisms bounce** (`PrismBounce`, rule 1a): on Ys-bleeding-edge since commit e6b5c988ec (2026-10-27).
- **Anyone rides it** (the page's `kitTryRide`, `MeerkatSolitonExecutor.TryRideAnySoliton`): a Meerkat, its maker or any
  other, that flies into a standing soliton's way in (1 u before the mouth to 10 u past it, inside the mouth, the nose
  within 72° of the tunnel) is carried through it at the speed it went in with, out on its last heading. A rider leaves
  another's soliton untouched (only the maker's ride starts its stay). Not re-entered within 1.5 s. **Only Meerkat hulls
  can ride**: the ride is flown by `MeerkatVesselTransformer`, and giving every other hull a ride needs a hook in the
  fleet's `VesselTransformer`, which is not contained (a follow-up for the transformer's owners).
- A fired prism plays `prismFiredEvent` (§10.6), hooked on `MeerkatSwallow`'s fire.

### 10.2 Time: Faster Ride (passive)

- **The ride through every soliton** (its own or anyone's) rushes faster: the throat's multiplier `rideMidMultiplier`
  (2.5) × `rush` (1 at Time 0, 1.2 at 5, 1.4 at 10), the page's `kitOverrides`.
- **L5 Boost Out**: every soliton is left at `boostOut` (1.5) × the exit multiplier (1.2 → 1.8 × the speed before the
  tunnel), and the hull eases back to cruise from there.

### 10.3 Charge: Sentinel Mode (Y)

- **Y toggles it** (`MeerkatSentinelModeActionSO`, a press-and-forget toggle: release does nothing, vessel rule 37).
  Off, no new sentinels; the standing ones stay.
- **While on, each new soliton leaves a sentinel** just back from its way in: an AFTERIMAGE of the hull, standing up (its
  nose to the sky, its back to the way in), baked once from the hull's own renderers and drawn with its materials, with no
  collider (a simple visual, as asked).
- **The pool is `sentinelPool` (3)**; with it used up the oldest sentinel retires, and its soliton with it.
- **A soliton with a sentinel lasts as long as the sentinel**: it is HELD (its stay never runs out, and a new tunnel or a
  root network does not collapse it).
- **The guard is a sphere of `guardShare` (1.5) × the opening radius** round the way in.
- **It zaps** at `aiZapRate` (5 a second; every sentinel is AI-guarded, seats are not built): the nearest RIVAL hull in
  the guard, or failing that the nearest of its own domain's unshielded prisms there, which it SHIELDS (so the soliton
  fires them out as bouncing ammunition). Nothing in the guard, it looks again in 0.2 s.
- **A zap on a rival hull** is a scored hit inside PvP-is-petals-only (`MeerkatSolitonKit.ZapVessel`): decided on the
  Meerkat's owner (`ElementalTransfer.IsDecidedHere`), admitted through `CombatHitDrain.TryAdmit` as a Bullet
  (`zapCooldownSeconds` 0, so every zap is admitted; a warded victim is neither scored on nor robbed; a silenced Meerkat's
  zaps are refused; the admitted hit SILENCES the victim, `SILENCE.md`), then `zapPetals` (0.1 at Charge 0 → 0.25 at 10)
  of a petal on each element through the economy's accrual (`ElementalTransfer.ApplyAllAuthoritative`, Eject:
  `ResourceSystem.AccrueElementalLoss` settles only whole petals), EJECTED as free crystals, and the hit on
  `Event_CombatHitStats`. The Sparrow's bullets take the same path at 0.1 of a petal. The zap is priced as a Bullet
  (1 point), so its score and its silence are a bullet's while its take grows with Charge.
- **L5 Six Sentinels**: the pool is `sentinelPoolL5` (6).
- **The AI** presses Y once (through the replicated press path, as a person would) to turn Sentinel mode on, and leaves
  it on.
- **Not built, and why:** the sentinel SEATS (taking a sentinel with the D-pad, the perched 2.5D view, tap to shield or
  zap) and the HOP (the sentinel and the flyer change places) need dynamic crew seats, which the crew system does not have
  yet (`Docs/CREW_STATIONS.md`); "one meerkat holds the elements, any other dies of an element hit" rides on those seats
  too. A sentinel zapping another Meerkat's sentinel (the page's "sentinels zap sentinels") and danger prisms killing
  sentinels are not ported either: sentinels end only by retiring or with their soliton.

### 10.4 Mass: Exit Portal (passive)

- **Once per soliton, when it forms**, it sets down six prisms on a regular hexagon square to the exit heading, its
  corners `portalShare` (1.5) × the exit radius out, each at its edge's midpoint and laid along the edge, so the six close
  into one outline (the page's `kitPortal`, `perpBasis`).
- **Their size** is the hull's own trail prism (x halved, as the fleet's single trail lays it) × `portalSize` (0.4 at
  Mass 0 → 0.9 at 10, read at the replicated level). They are the Meerkat's domain and its pilot's.
- **L5 Danger Portal**: they are danger prisms (a silenced Meerkat's come out plain). A rival touching one takes what the
  platform's danger-prism effects take (the page's `dangerPetals` is lab-only).
- Mass is conserved: a portal is never taken back.

### 10.5 The network

- The owner decides each soliton's kit when it forms it (`MeerkatSolitonKit.Stamp`: a sentinel or not, the Charge / Mass /
  Space L5 bits, the portal's size) and publishes it with the tunnel: `MeerkatSolitonNetworkRelay.TunnelState.Kit` and
  `PortalSize` (**protocol version 23**). The throat and mouth were already published.
- Every peer then lays the same portal, stands the same sentinels (and holds the same solitons) and steals the same
  swallowed prisms from the same tunnels, on its own prisms: prisms are per-peer, as every mover of the prism-motion fundamental is
  (`Docs/PRISM_MOTION.md` §4), so two peers can disagree on a collision at the edge of a contact.
- A zap's petals are decided on the Meerkat's owner and settled on the victim's owner (`ElementalTransfer`'s relay); a
  peer's own copy of a sentinel only plays the zap's sound and shields its own prisms.
- The ride (anyone's) and Time's two numbers run on the rider's simulating machine; the hull's pose replicates as every
  vessel's does.

### 10.6 Sound

Five empty `EventReference` slots on `MeerkatSolitonConfig` (the FMOD rule: shipped EMPTY until sound design wires
them): `zapEvent` (a zap on a rival, about five a second at most), `sentinelPlacedEvent`, `sentinelLostEvent` (lost or
retired), `portalEvent` (at the way out) and `prismFiredEvent` (one per tube fired at once). The artifact's synthesized
sounds are their brief.

### 10.7 Testing

- `Tests/Editor/MeerkatSolitonMathTests.cs` (6 tests): the ride's rush and Boost Out, the way in, the sentinel pool retiring the oldest, the zap's petals per Charge and its clock, the hexagon (three
  page goldens, the edges closing). The surface area's goldens are §8's (`SolitonTunnelShapeMathTests`). `Tools/Build/meerkat_kit_harness/run.sh --self-test` runs them under
  dotnet and proves three wrong ports fail.
- Hand tests: `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "Meerkat: Garrett's kit".

### 10.8 Follow-ups

- The sentinel seats and the hop (dynamic crew seats), and the element-holder rule that rides on them.
- A non-Meerkat hull riding a soliton (a ride hook in `VesselTransformer`).
- The Meerkat's own HUD view and four icons (`/ability-icon`); a ready colour on the Charge and Space cards.
- A zap's look in the world (today its cues are the victim's ejected crystals and the empty `zapEvent`).
- The AI does not yet seek a soliton to ride (the page's `kitAiSoliton`); it only rides one it flies into.

## 11. Nothing inside a tube touches anything outside it (2026-11-20)

Yash, 2026-11-20: *"travelling through it without hitting any outside objects. So yes, anything inside a wormhole won't
interact with anything outside the hole."*

**The rule** (`SolitonIsolation`, `Controller/Environment/SolitonTunnel/`): two things interact only when they are in the
same place. The world is one place; each tube is another. A rider and a rival outside are apart. So are two riders in
different tubes. Two riders in the same tube are together, as before.

**Who says where a thing is:**
- **A hull:** `MeerkatSolitonExecutor.InsideTube`. The machine that flies the hull knows: the tunnel it slides, the
  network it slides, or the void (a place of its own). A peer is not told a hull is riding (only its pose and the tubes
  replicate), so a peer reads the hull's place against the tubes it has (`SolitonIsolation.TubeAt`, once a frame, with
  a 4 u margin because the slide presses the hull to the wall).
- **Cargo:** `MeerkatSwallow` seals a prism (`Prism.SetSealed`) and a crystal (`SolitonIsolation.Seal`) from the moment
  it enters the tube until it is fired out, set down, or its tunnel is gone.

**Who asks:** each place where one thing lands on another, with one line. In a match with no Meerkat every question
answers "not apart" at once (`SolitonIsolation.Idle`).

| # | What could interact | Before | Now | Where |
|---|---|---|---|---|
| 1 | The rider's hull and skimmer touching prisms and crystals, on the machine that flies it | closed (round 25) | unchanged | `IHullContactGate`, `MeerkatVesselTransformer.Phased` |
| 2 | The same touches on every other machine. The server collects omni crystals for a client's hull | **open**: a peer's copy of a rider was never phased, because the riding flag is not replicated | closed: `Phased` is `InsideTube`, which a peer reads from the hull's place | `MeerkatSolitonExecutor.InsideTube`, `SolitonIsolation.TubeAt` |
| 3 | Every scored hit and petal theft (rounds, blasts, rams, zaps, sniper shots: all pass `CombatHitDrain.TryAdmit`) and every elemental debuff (danger prisms, a wormhole toll) | **open** | closed: the hull holds a full ward while inside, on every machine | `MeerkatSolitonExecutor.StepWard` (`ResourceSystem.SetElementalDebuffImmunity`) |
| 4 | A blast's other vessel effects (the knock, the slow, the camera rock) | **open** | closed | `ExplosionImpactor` asks `Apart(source, victim)` |
| 5 | A round, by its trigger or its sweep. It also stopped on the hull | **open** | closed: it passes through | `ProjectileImpactor` |
| 6 | A mine | **open** | closed | `MineImpactor` |
| 7 | A rival's skimmer on the rider's hull, and the rider's skimmer on a rival's hull (jousts, overtakes, the Rhino's sword) | **open** | closed, both halves | `SkimmerImpactor`, `VesselImpactor` |
| 8 | The rider's hull on an elemental crystal or a lifeform's heart. The crystal's half was gated; the hull's half was not | **open** | closed | `VesselImpactor` |
| 9 | A sentinel zapping a rival that rides through its guarded mouth | **open** | closed: a rider is not picked, and row 3 refuses the hit | `MeerkatSentinels.NearestRival` |
| 10 | Fulmen. It strikes prisms and crystals, never hulls. A bolt chained off a carried crystal | **open** | closed | `FulmenSystem` (candidates) |
| 11 | A carried prism rammed or skimmed by a hull outside | **open**: it kept its collider | closed: the collider is held off while sealed | `Prism.SetSealed` |
| 12 | A carried prism damaged from outside: a blast's batch pass, a swept round, a blade, a burn, a creature's bite, a consume, a vanish, a steal | **open** | closed: `Damage` (the funnel every damage source passes), `Consume`, `GnawArmour`, `Vanish` and `Steal` ignore a sealed prism; a swept round passes through it | `Prism.cs`, `ProjectileImpactor` |
| 13 | A carried prism taken by another Meerkat's tunnel | **open** | closed | `MeerkatSwallow.CatchPrisms` |
| 14 | A carried crystal collected by a hull or a skimmer outside. The swallow used to let it go | **open** | closed | `OmniCrystalImpactor`, `ElementalCrystalImpactor`, `VesselImpactor`, `SkimmerImpactor` |
| 15 | A carried crystal pulled by something else | closed already: the swallow re-poses it every frame in the tube | unchanged. A move of more than 15 u (a respawn) still lets it go | `MeerkatSwallow.MoveCrystals` |
| 16 | A carried crystal taken by another Meerkat's tunnel | **open** | closed | `MeerkatSwallow.CatchCrystals` |
| 17 | Flora and fauna. They reach a hull only through their prisms and hearts (rows 1, 8) and their danger (row 3), and carried prisms through bites (row 12) | **open** where those rows were | closed with those rows | none of their own |
| 18 | Riders in different tubes | not asked | apart: each tube is its own place | `SolitonIsolation.ApartPlaces` |
| 19 | Riders in the same tube | together | unchanged; cargo still keeps first in, first out behind its maker's rider (§9) | |
| 20 | A race ring threaded inside a tube | counts (a sweep, not a touch) | unchanged: every crystal gate lets a sweep through | `IsSweepDispatch` |

**Still open, and why:**
- **The Jacks' net** can still catch a sealed prism or a carried crystal, because it moves things it finds in the spatial
  index and the crystal list. One line in `JacksNet` (Garrett's) would close it; it is not in the Meerkat's code.
- **A rival's AI still aims at a rider.** Its shots pass through.
- **A peer's read is by place.** A Meerkat that crosses a tube's hollow without riding it reads as inside on other
  machines for those frames. Replicating the riding flag would be exact; it needs a protocol version bump.
- **The Rift's void** counts as a place of its own on the machine that flies it only (rifts are not replicated, §7b).

**Shared code touched (the trail):** one guarded line each in `ExplosionImpactor`, `ProjectileImpactor` (two),
`MineImpactor`, `SkimmerImpactor` (two), `VesselImpactor` (three), `OmniCrystalImpactor`, `ElementalCrystalImpactor` and
`FulmenSystem`; `Prism.SetSealed` / `IsSealed` and five guards in `Prism.cs`. Queued for Garrett's `/approve`.

**Tests:** `Tests/Editor/SolitonIsolationTests.cs` (6): places are apart unless the same, the hollow's wall, window and
margin, finding the tube a point is in, a dying or unformed tube holds nobody, cargo is sealed only while carried, a hull
nobody flies through tubes is in the world.

**Hand tests:** `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "Meerkat: a real wormhole, and nothing inside touches outside".
