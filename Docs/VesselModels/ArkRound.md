# The round Ark: model dossier

`ArkRound.fbx` is built from `Tools/Build/vessel_model/specs/ark_round.py`. Since 2026-11-25 it is the Ark every
voyage draws (`Wander_WithArk.asset` -> `ArkRoundModel.asset`). It replaces [ArkReverse](ArkReverse.md), whose files
and definition stay unchanged and unused.

## The brief (Shombith, 2026-11-24 / 25)

The design was settled on the concept board (https://claude.ai/artifact/DhVb8uuZekpv6yj1KRcuNM), where Shombith picked
concept D, round 13. Its features:

- glass at the front;
- a solid back wall in the mouth, with the omni crystal centred in the open gap;
- the pods moved out onto cables;
- no turret shapes;
- one big tube, straight from its lip in the gap down the axis and out of the middle of the booster, ringed by eight
  bells (round 17; round 13 had a junction hall with three exits, round 16 one);
- the real omni crystal, neutral (the lime call to action, never a team colour);
- the in-game look.

The engines use Trail 3, "Eight streams": every engine leaves its own straight stream in the domain colour.

Standing rules:

- The body is black, and the prisms carry the game's tiers.
- Nothing glows except the trails.
- Every piece is the game's block prism.
- Prisms never animate on their own. They ride turning parts that alternate direction.

## How it is built

The geometry is the artifact's own code, not a copy of it. `specs/ark_round_geometry.js` is the concept page's
geometry, verbatim, plus one number: `PC`, the prism cell scale. At `PC=1` it reproduces the page exactly. Run under
node, it exports polygons, prism records, motions and the omni crystal's place as JSON, and `ark_round.py` builds the
FBX from that.

**Frame.** Artifact (x is the nose axis, y is up) maps to Unity as (az, ay, ax - CentreX) * Scale:

- Scale = 1.154979, chosen so the nose-to-jets length is 196.
- CentreX = -19.45.

The rig table stores both numbers (`artifactScale`, `artifactOrigin`). `ArkRoundModelTests` holds the C# solid to them.

**Size in the game.** `ArkRoundModel.asset` draws the model at `scale: 2.3`, so the Ark is about 451 long. That keeps
the artifact's proportion against its Squirrel for scale (2.42 long there, 6.451 in the game): about 70 Squirrels. At
scale 1 it was 30 Squirrels, and Shombith's playtest (2026-11-26) found it too small and too short against the artifact.
`Definition_DrawsTheArkAtTheArtifactsSize_AgainstASquirrel` holds it there. Everything the model carries scales with it:
sockets, prisms, solid, streams, crystal and launch tubes. The tube's open radius is 17 world units (inside its turning rings), from its lip to its
mouth in the booster (round 15 narrowed it, below). The voyage reads the Ark's half length from the model (`Ark.HalfLengthOr`), not from the spindle's
`arkHullLength`, for the intro's framing, the squad's slots and the crystals a raid sheds.

**Prism budget and layout.** Since 2026-12-07 the game lays **Broken rows** (`PRISM_CELL = 1.7`, `LAYOUT = "broken"`):
**724 hull prisms**. Shombith picked it on the layout comparison page (https://claude.ai/artifact/61rqRWqoM2nyZ2Y8HKHLVN,
source `/mnt/project-files/ark-prisms/`), because the in-game Ark had lost the artifact's uneven look: at 2.2 the page's
rows grew 2.2 times longer and wider but no taller, so they became 625 flat slabs. Broken rows lays smaller cells, heights
from 0.35 to 1.85 (artifact units), widths that vary by a third, and a gap in about one block in three so the black hull
shows between them (`LAYOUTS` and `layoutRows` / `layoutPod` in `ark_round_geometry.js`; at PC 1 the page's own rows run).
Only the rig table's sockets change: the model's mesh is the same.

| Tier | Count |
|---|---|
| Plain | 371 |
| SuperShielded | 169 |
| Shielded | 134 |
| Danger | 50 |

The artifact draws 1,846. Danger prisms
sit only at the mouth's front lip and the stern.

**Turning parts** are in the rig table under `spins`. `ArkModel` turns them; their prisms ride the bones.

| Bone | Speed | Direction |
|---|---|---|
| `deck.0`..`deck.4` | 5.73°/s | each turns against its neighbour |
| `gate.0`, `gate.1` | 8.02°/s | opposed to each other |
| `pods` | 6.88°/s | turn about the nose axis |

**Engines.**

- `engine.0`..`7` are eight equal bells in a ring round the tube's mouth (radius 12.6 artifact units). Until round 17
  `engine.0` was a big bell on the axis and the other seven ringed it; the bore took its place. The model's size and
  origin still use the old big bell's length as their reference, so `ArkRoundSolid.Scale` and `CentreX` did not move.
- Each bell is puppeted by the turn takes: pitch, yaw, and roll (roll as a differential).
- Each bell carries a stream under `trails`, drawn by `ArkEngineTrails`. A stream's colours are the domain's
  `TrailCoreColor` -> `TrailHighlightColor`, and it fades out over 7 s.

**Omni crystal.** It is the game's own mesh and material (`OmniCrystalExport`, `CrystalMaterial`), on the `omni` bone
inside the turning `omni.ring` collar. A property block gives it the colour set's environment CTA (bright and dark),
the same neutral as every other omni crystal.

**Launch tube.** Round 17 (Shombith, 2026-11-28: "One exit should be the one big tube that we did in the older
variations"): the exit is the big tube itself, as rounds 8 and 9 drew it. It runs straight down the axis from its lip in
the gap and out of the middle of the booster (`BORE` in the geometry; `booster(M,{bore:true})`), so from the stern you look
straight up the tube to the gap. The junction hall and the side exits are gone; the hall's outer skin stays as the waist
between the last deck and the stern, closed round the tube. The three seats keep their own pads and mouths, so
`ArkFormation.Hangar` is unchanged: `hangar.slot.0..2` wait in the tube's stern end at artifact x -64, -70 and -76
(port deepest), `hangar.exit.0..2` sit 3 units aft of the mouth, and both are set off sideways by 0.35 of the tube's
radius (0 port, 1 starboard, 2 on the axis), so the three launches leave side by side without meeting. Round 16 had
kept one of round 13's three exits (the top one) for a day.

**The turning rings** (concept page round 15, 2026-11-26; Shombith: "I want the inside to be cooler and the radius can
be a bit smaller", then "Let's do B"). The tube's wall radius went from 9.2 to 8 artifact units (24 to 21 in game) and the
exits' from 8.2 to 7.13 in proportion. Inside, the tube is a stack of short black drums (4.2 long, 11 in game; twenty since round 17 runs it to the booster) on
a dark lining, each lined with eight prisms raked the way it turns; neighbouring drums turn opposite ways at 9.2 degrees
a second, the one at the lip the way deck.0 does (`tubeLining` in `ark_round_geometry.js`). The even drums ride
`ring.0` and the odd ones `ring.1`, so the rig has ten spins. `ArkRoundSolid.TubeLining` (1.5) keeps the drums and
their prisms solid, so a vessel flies the tube's middle. The page's other two insides (rifled, a gallery of windows into
the deck rooms) were not built.

**Solid.** `ArkRoundSolid` is a signed distance over the hull. It carves out the passage: the tube from the lip, the
straight out through the booster. The gap between the mouth and the hull is open water. The pods' solid turns with
them. `ArkHullSolid` dispatches to it when the definition's `hullShape` is `Round`.

Since 2026-11-26 (Shombith: "I can literally go inside the ark's model while boosting"):

- The slots between the turning decks are closed. They were open down to the tube's wall, so a vessel could sit inside
  the model.
- A vessel's centre is held 3 world units off the surface (`RoundVesselMargin`; ArkReverse keeps 1.2), so its wings and
  the chase camera stay out of the plating.
- Every move is swept. `ArkHullSolid` traces each vessel's path since the last frame (`FirstContact`) and meets the
  hull where the path first does, so a boost cannot step over a wall between two frames. A jump longer than 25 world
  units (a launch, a reset) is held out only where it lands. A vessel the launch holds (`IsStationary`) is not swept.
- A swept vessel is never stopped dead (Shombith's playtest, 2026-11-26: "once the vessel sticks to the ark ... we get
  stuck"). Only the part of its move that points into the hull is taken away; the rest slides along the surface
  (`Slide`, traced again so it cannot cross a corner). The nose turns along the hull only on a real contact or push,
  no longer every frame it flies near the plating.

Since 2026-11-28 (Shombith: "the arks collider is completely messed up, vessels get stuck in etc."):

- The slide never ran. A vessel the hold-out had pushed out was left on the margin, and as often as not a float's width
  inside it; the next frame's sweep started inside the margin and stopped the move at its start, so the vessel was
  frozen where it was. And a glancing slide whose first trace step (0.25) already crossed the margin gave back
  nothing. Now a move that starts inside the margin is stopped only where it goes `Skin` (0.02) deeper than it started,
  a blocked step is narrowed by halving to the furthest clear point (`Refine`), and a push sets the vessel `2 Skin` past
  the margin.
- The groove under the front gate (between the mouth's deck stack and the gate's slabs, closed by the back wall) is
  solid to the gate's far face: a dead end two hulls deep and one wide.
- Measured outside Unity in a flight simulation of the real `ArkRoundSolid` and the hold-out's trace (260 vessels at
  four speeds, round the Ark and down the tube, the pods turning): of the frames a vessel met the hull at a glance,
  98.5% stalled before and 19.6% after, all of them at the steps where it flies into a face (the hull's head over the
  first deck, the deck steps). Frames stalled flying down the tube: 11,610 before, 160 after. No vessel ended a frame
  inside the hull in either. There is no pocket of open water a vessel cannot leave (a flood fill of the solid at
  0.6 artifact units).

The see-through hull (option C on the concept page, PR #2410) was built and taken out the same day: Shombith, "C is
not good". The tube stays opaque; the bigger Ark (B) is what lets the camera follow a vessel inside.

## Numbers

- 143,676 triangles and 76,548 vertices, FBX 3.0 MB.
- Polygons per slot: Domain 21,504, Body 49,572, Window 186, Engine 576.
- The slots are the same as ArkReverse's; the `.meta` remaps Domain and Body to `ArkRoundHull.mat` (below).

## The look

Round 16 (Shombith, 2026-11-28: "why cant it look exactly like the artifact one with the black shader realistic one",
then "change into a better material set, you can add more"). Until then the Body slot wore `BlueBaseVesselMaterial`
and the Domain slot the domain's ship material, which the game's lighting drew pale and white. Now both slots wear
`Assets/_Graphics/Materials/ArkRoundHull.mat` on the shader `CosmicShore/Ark Round Hull`
(`Assets/_Graphics/Materials/Shaders/ArkRoundHull.shader`), which is the concept page's fragment shader, term for term:

- a key light (0.45, 0.8, 0.55) and a fill (-0.6, -0.3, -0.5) from fixed world directions, a hemisphere ambient
  (0.16 + 0.1 n.y), a rim (f^4) and a specular (power 36);
- one line per material, from the page: hull, panel, steel, dark and the domain trim, with the page's colours
  (stored in the material as sRGB of the page's linear values);
- double sided, lit from the side you see.
- the page writes its colour straight to the screen, and this project renders in linear space and encodes to sRGB,
  so the shader undoes that encoding at the end (`SRGBToLinear`); without it the near-blacks would come out grey.
- nothing glows: the gameplay post profile blooms everything above 0.2 linear (intensity 2.5), which turned the
  domain trim and the bright rims to neon in the first playtest (2026-11-28). Above `_GlowKnee` (0.12) the shader eases
  each colour's brightness toward `_GlowCeiling` (0.19), keeping its hue, so the hull stays under the bloom.
- it obeys the camera-to-vessel occlusion corridor the prisms obey (`PrismOcclusionCorridor.hlsl`, the globals
  `PrismOcclusionCorridor.cs` publishes): where the hull stands between the chase camera and the pilot's vessel it
  dissolves, in the forward and the depth pass alike. A pilot who turns round in the tube swings the camera outside its
  wall; the wall in between now opens instead of hiding the vessel (Shombith, 2026-11-28).

The model says what each face is in its vertex colour (`ArkKind`, a byte colour per corner written by `ark_round.py`):
red is the kind / 4 (0 hull, shell and gold; 1 panel and truss; 2 steel; 3 dark; 4 trim and glow) and green the
page's per-panel tone. The body stays black in every domain. Only the trim carries the domain: `ArkModel.PaintHullTrim`
sets `_TrimFace` and `_TrimRim` from the worn colour set's plain prism tier (`GetPrismKindColors`, dark face and bright
rim) through a property block, so the trim follows the set like the prisms do. `domainReplacesMaterials` is empty: the
domain's ship material no longer replaces anything on the Ark.

`colour_trace.py` does not see the material yet (its scanner does not follow the FBX `.meta`'s material remap, so it
lists the material as unreachable). Its colours are the page's near-black greys, the same in every colour set; the
trim, the only domain colour, comes from the set.

## Rebuild

```
<bpy python> Tools/Build/vessel_model/build.py Tools/Build/vessel_model/specs/ark_round.py            # writes FBX + rig.json
<bpy python> Tools/Build/vessel_model/build.py Tools/Build/vessel_model/specs/ark_round.py --check    # drift gate
```

## Not yet seen in Unity

All of it, so it is listed in `Docs/UNITY_VERIFICATION_CHECKLIST.md` ("The round Ark replaces ArkReverse in the
voyages"). The offline renders beside the artifact are in `/mnt/project-files/ark-round/`.
