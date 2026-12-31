#!/usr/bin/env python3
"""
Authors every serialized asset Scarab Rally needs (GameModes.ScarabRally, the id READ from GameModes.cs).
The shared work is hull_time_race.author; this file is the Scarab's spec.

Run from the repo root:  python3 Tools/Build/author_scarab_rally_assets.py [--check]

WHAT THIS MODE IS. The Scarab's TIME card: a ring race with no ball (Garrett, 2026-10-27: "a proper
ring race for scarab that doesn't rely on the ball at all but has the scarab racing around the map
using the throttle drift and juke mechanics"). Since 2026-12-29 (Yash) its four intensities are built
like Skim Race's: a closed circuit per rung (ScarabRallyCircuit: 8x3, 10x3, 14x2, 13x2 rings, Skim
Race's 24 / 30 / 28 / 26), a road of prisms the rings stand on (ScarabRallyRoad: kerbs, chevrons,
berms and the juke walls), Skim Race's scenery round it in Blue with a tint (ScarabRallyScenery), and
NEEDLE in the seat (CallsignSet.objectiveSights), whose sight marks the rings. Scarab Scramble stays the Scarab's ball game.

THE DONOR IS SWITCHBACK'S SCENE (barren race cell, equatorial spawn ring, the I3/I4 features
prefab). The clone swaps the controller script (ScarabRallyController : SwitchbackController keeps
every serialized field the donor has), the scoring rule asset, the detection clamp, and the Netcode
ids; the card's Vessels list clamps every seat - AI included - to the Scarab.
"""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcade_mode_lib as lib  # noqa: E402
import hull_time_race as htr  # noqa: E402

MODE_DIR = "Assets/_Scripts/Controller/Arcade/ScarabRally"
FEATURES = "  featuresPrefab: {{fileID: 5330000000000103, guid: 29ec5eb8fa7cb3fd1d816c63b5b39687, type: 3}}\n"
FIELDS = """  rule: {{fileID: 11400000, guid: {rule}, type: 2}}
  cellData: {{fileID: 11400000, guid: 8d4e8398eedc76c4dadb8604f89b9e1b, type: 2}}
  courseOuterRadius: 1080
  courseInnerRadiusFallback: 480
  innerRadiusNucleusFactor: 1.22
  firstGateDistance: 620
  gateBloomSeconds: 0.9
  courseSeed: 0
  aiCommitDistance: 260
  aiApproachLead: 300
  aiThroughDistance: 220
  aiCrystalDetourSlack: 220
  aiCrystalScanSeconds: 0.5
  maxPlausibleSpeed: {speed}
  reportResyncSeconds: 3
""" + FEATURES
# The prism the road, the scenery and the I4 garden ruins are laid in (SCARABRALLY.md): the same SpawnablePrism
# Spearline's seals and ruins use. scarabRuinDomains is left to the controller's initializer (Blue with a tint).
SPAWNABLE_PRISM = lib.existing_guid("Assets/_Prefabs/Trails/SpawnablePrism.prefab")
# The switch that races the Track Forge laps: on once their recipe is confirmed. The scene states it (2026-12-31), and
# author_scarab_rally_track_forge_assets.py keeps it in step when the recipe changes.
with open("Tools/Build/track_forge/scarab_rally_recipe.json", encoding="utf-8") as _recipe:
    TRACK_FORGE_FIELD = f"  raceTrackForgeLaps: {int(json.load(_recipe)['confirmed'])}\n"
RUIN_FIELDS = f"  scarabRuinPrismPrefab: {{fileID: 4563009547826722997, guid: {SPAWNABLE_PRISM}, type: 3}}\n"
# The paint the scenery and the ruins wear (Yash, 2026-12-29: Blue with a slight tint): Skim Race's scenery look.
# On the controller, not the cell config, because the scene's cell config is shared with other races.
SCENERY_LOOK = lib.existing_guid("Assets/_SO_Assets/Cell Configs/Time Game Scenery Look.asset")
RUIN_FIELDS += f"  scarabSceneryLook: {{fileID: 11400000, guid: {SCENERY_LOOK}, type: 2}}\n"

htr.author(dict(
    member="ScarabRally", display="Scarab Rally", hull="Scarab", class_id=lib.VESSEL_CLASS_ID["Scarab"],
    scripts={
        "ScarabRallyController":   f"{MODE_DIR}/ScarabRallyController.cs",
        "ScarabRallyCourse":       f"{MODE_DIR}/ScarabRallyCourse.cs",
        "ScarabRallyCourseSource": f"{MODE_DIR}/ScarabRallyCourseSource.cs",
        "ScarabRallyRuins":        f"{MODE_DIR}/ScarabRallyRuins.cs",
        "ScarabRallyCircuit":      f"{MODE_DIR}/ScarabRallyCircuit.cs",
        "ScarabRallyRoad":         f"{MODE_DIR}/ScarabRallyRoad.cs",
        "ScarabRallyScenery":      f"{MODE_DIR}/ScarabRallyScenery.cs",
        "ScarabRallyRoadTests":    "Assets/_Scripts/Tests/Editor/ScarabRallyRoadTests.cs",
        "ScarabRallyRuinsTests":   "Assets/_Scripts/Tests/Editor/ScarabRallyRuinsTests.cs",
        "ScarabRallyCourseTests":  "Assets/_Scripts/Tests/Editor/ScarabRallyCourseTests.cs",
    },
    doc="Assets/_Scripts/Controller/Arcade/SCARABRALLY.md",
    donor_scene=f"{lib.SCENES_DIR}/MinigameSwitchback.unity",
    donor_controller_guid=lib.guid("script/SwitchbackController"),
    donor_rule_guid=lib.guid("asset/SwitchbackScoringRule"),
    donor_fields=FIELDS.format(rule=lib.guid("asset/SwitchbackScoringRule"), speed=400),
    # The detection clamp: the Scarab tops out at 324 u/s (Time 10) and its snap dash is a burst on top;
    # 1400 covers twice anything it flies, a ~47 u step at 60 fps - still under a respawn's jump.
    new_fields=FIELDS.format(rule="__RULE__", speed=1400),
    new_field_lines=TRACK_FORGE_FIELD + RUIN_FIELDS,
    max_speed=600,
    # The race length is the circuit's (ScarabRallyCourseSource.AuthoredGateTarget: 24 / 30 / 28 / 26 by rung, laps x
    # the rung's rings a lap); scarabRallyGateTarget keeps I1's 24 and no longer shapes the course. laps = I1's.
    target=24, laps=3, target_key="scarabRallyGateTarget", target_after="wrasseRunGateTarget",
    # A quarter-of-race deficit (6 rings) x 0.4 = 2.4 element levels; the Scarab's Time raises its
    # throttle ceiling x1 -> x1.5, so the buff lands on the race's own axis.
    comeback=0.4,
    description="""Scarabs only, no ball - just you, your throttle and a road of rings.
    Hold the throttle to wind up speed, drift the corners to keep it, and juke across
    the road when a wall closes your half of it. A wide circle to learn on, a star of
    hairpins and live walls on the hard levels. First team to finish its laps takes it.""",
    preview_objective="Hold the throttle, drift the corners, juke round the walls",
    preview_notes="A closed circuit laid at match start from the intensity alone (ScarabRallyCircuit), with a road of prisms, juke walls from I2 and scenery in Blue. It teaches the throttle, the drift and the juke.",
    build_after="MinigameSwitchback",
))
