"""The skies: what stands behind a cell. Each is the game's own procedural sky (HyperSeaSkybox) with other numbers: the
same shader, and every colour untouched, so a colour set repaints them all alike. A sky here is {float: value} and
{direction: (x, y, z)}; what it does not name stays as the shared sky has it.

The shader skips what is off (a strength of 0) and most of the sky's empty star cells, so keep _StarBaseProb low and
_GalacticWidth under 0.15: those two decide what a sky costs."""
from __future__ import annotations

NO_NET = {"_CellOverlayStrength": 0.0}
# a sky with everything put out: what is lit in it is named beside it
ALONE = {**NO_NET, "_NebulaStrength": 0.0, "_GalacticBrightness": 0.0, "_CoreBrightness": 0.0, "_AndromedaBrightness": 0.0, "_AtmosphereStrength": 0.0,
         "_StarBaseProb": 0.004, "_StarBrightness": 0.3, "_AmbientStrength": 0.05}

SKIES = {
    # nearly nothing out there: the world is alone
    "Abyss": {**NO_NET, "_NebulaStrength": 0.10, "_GalacticBrightness": 0.10, "_CoreBrightness": 0.2, "_AndromedaBrightness": 0.0,
              "_AtmosphereStrength": 0.0, "_StarBaseProb": 0.012, "_StarBrightness": 0.5, "_AmbientStrength": 0.05},
    # clouds as big as the sky, kept under half strength: any brighter and they are the prisms' own cyan and purple, and hide them
    "Nursery": {"_CellOverlayStrength": 0.0, "_NebulaStrength": 0.45, "_NebulaScale": 1.15, "_GalacticBrightness": 0.12,
                "_CoreBrightness": 0.5, "_StarBaseProb": 0.01},
    # many small stars and nothing else
    "Starfield": {**NO_NET, "_NebulaStrength": 0.12, "_StarBaseProb": 0.07, "_StarDensity": 46.0, "_StarBrightness": 1.1,
                  "_StarGalacticBoost": 0.12, "_GalacticBrightness": 0.16, "_CoreBrightness": 0.5},
    # a galaxy seen from inside, wide and torn, right across the sky
    "River": {**NO_NET, "_GalacticWidth": 0.13, "_GalacticBrightness": 0.48, "_CoreBrightness": 0.6, "_GalacticNoiseScale": 5.0, "_GalacticNoiseStrength": 1.0,
              "_DustScale": 2.6, "_DustStrength": 1.0, "_NebulaStrength": 0.22, "_StarGalacticBoost": 0.14, "_StarBrightness": 0.6,
              "_GalacticNormal": (0.72, 0.42, -0.55), "_CoreDirection": (0.35, 0.45, 0.80)},
    # the net alone, with cells as wide as a hand held out
    "Lattice": {"_CellOverlayStrength": 0.27, "_CellOverlayScale": 4.2, "_CellEdgeSharpness": 9.0, "_NebulaStrength": 0.16,
                "_GalacticBrightness": 0.10, "_CoreBrightness": 0.3, "_AndromedaBrightness": 0.0},
    # the net so fine that it reads as tissue
    "Tissue": {"_CellOverlayStrength": 0.19, "_CellOverlayScale": 27.0, "_CellEdgeSharpness": 7.0, "_NebulaStrength": 0.55,
               "_NebulaScale": 1.6, "_GalacticBrightness": 0.10, "_CoreBrightness": 0.3},
    # the galaxy's heart, near and warm: the one sky with a side the light comes from
    "Hearth": {**NO_NET, "_CoreBrightness": 1.5, "_CoreSize": 0.10, "_CoreHaloSize": 0.62, "_GalacticWidth": 0.14, "_GalacticBrightness": 0.34,
               "_NebulaStrength": 0.25, "_GalacticNormal": (-0.35, 0.60, 0.72), "_CoreDirection": (0.80, 0.55, -0.07), "_AndromedaBrightness": 0.0},
    # another galaxy hanging outside, seen whole
    "Spiral": {**NO_NET, "_AndromedaBrightness": 1.05, "_AndromedaSize": 0.40, "_AndromedaDirection": (0.62, 0.30, -0.72),
               "_NebulaStrength": 0.16, "_GalacticBrightness": 0.10, "_CoreBrightness": 0.2, "_StarBaseProb": 0.02, "_StarBrightness": 0.6},
    # lit water: a haze that is deep on one side, and slow cloud
    "Murk": {**NO_NET, "_AtmosphereStrength": 0.055, "_AtmosphereHeight": -0.55, "_AtmosphereFalloff": 1.5, "_NebulaStrength": 0.65,
             "_NebulaScale": 3.6, "_GalacticBrightness": 0.0, "_CoreBrightness": 0.0, "_AndromedaBrightness": 0.0, "_StarBrightness": 0.1,
             "_AmbientStrength": 0.35},
    # one level line of light all round, as from a ship far out
    "Horizon": {**NO_NET, "_AtmosphereStrength": 0.085, "_AtmosphereHeight": 0.0, "_AtmosphereFalloff": 7.0, "_NebulaStrength": 0.10,
                "_GalacticBrightness": 0.0, "_CoreBrightness": 0.0, "_AndromedaBrightness": 0.0, "_StarBaseProb": 0.025, "_StarBrightness": 0.7},
    # light coming from one end of the sky and gone before the other
    "Dawn": {**NO_NET, "_AtmosphereStrength": 0.16, "_AtmosphereHeight": 1.0, "_AtmosphereFalloff": 1.6, "_NebulaStrength": 0.3, "_NebulaScale": 1.6,
             "_GalacticBrightness": 0.0, "_CoreBrightness": 0.0, "_AndromedaBrightness": 0.0, "_StarBaseProb": 0.02, "_StarBrightness": 0.5},
    # wisps, small and many, with dark between them
    "Smoke": {**NO_NET, "_NebulaStrength": 0.42, "_NebulaScale": 5.2, "_GalacticBrightness": 0.0, "_CoreBrightness": 0.0,
              "_AndromedaBrightness": 0.0, "_StarBrightness": 0.1},
    # one far light with a wide ring of haze round it, and nothing else
    "Beacon": {**NO_NET, "_CoreBrightness": 1.6, "_CoreSize": 0.012, "_CoreHaloSize": 0.22, "_GalacticWidth": 0.14, "_GalacticBrightness": 0.03,
               "_NebulaStrength": 0.08, "_AndromedaBrightness": 0.0, "_GalacticNormal": (0.2, 0.9, 0.4), "_CoreDirection": (-0.75, 0.31, -0.32)},
    # a galaxy edge on: one thin bright line, right round
    "Edge": {**NO_NET, "_GalacticWidth": 0.022, "_GalacticBrightness": 0.7, "_GalacticNoiseStrength": 0.35, "_CoreBrightness": 0.35,
             "_NebulaStrength": 0.10, "_AndromedaBrightness": 0.0, "_StarBaseProb": 0.02, "_StarBrightness": 0.6, "_GalacticNormal": (0.55, 0.62, 0.56),
             "_CoreDirection": (0.6, 0.1, -0.7)},
    # few stars, and near ones: each a lamp with its own arms
    "Lanterns": {**NO_NET, "_StarDensity": 20.0, "_StarBaseProb": 0.05, "_StarBrightness": 1.6, "_StarGalacticBoost": 0.0, "_NebulaStrength": 0.12,
                 "_GalacticBrightness": 0.0, "_CoreBrightness": 0.0, "_AndromedaBrightness": 0.0},
    # looking up through shallow water: the net gone soft, like light on a pool's floor
    "Shallows": {"_CellOverlayStrength": 0.075, "_CellOverlayScale": 5.0, "_CellEdgeSharpness": 3.0, "_NebulaStrength": 0.20, "_GalacticBrightness": 0.0,
                 "_CoreBrightness": 0.0, "_AndromedaBrightness": 0.0, "_StarBrightness": 0.0, "_AtmosphereStrength": 0.03, "_AtmosphereFalloff": 1.5},
    # a pane of leaded glass: the net fine, hard and even
    "Leadlight": {"_CellOverlayStrength": 0.24, "_CellOverlayScale": 11.0, "_CellEdgeSharpness": 20.0, "_NebulaStrength": 0.75, "_NebulaScale": 1.0,
                  "_GalacticBrightness": 0.0, "_CoreBrightness": 0.0, "_AndromedaBrightness": 0.0, "_StarBrightness": 0.0},
    # one slow swell of colour over the whole sky, and no feature in it at all
    "Hush": {**NO_NET, "_NebulaStrength": 0.7, "_NebulaScale": 0.55, "_GalacticBrightness": 0.0, "_CoreBrightness": 0.0, "_AndromedaBrightness": 0.0,
             "_StarBrightness": 0.0},
    # ---- the dark ones: as quiet as Abyss, and each with one thing in it to know it by ----
    # a fire gone to coals: one low red-gold heart with a skirt of warmth, nothing else lit
    "Coal": {**ALONE, "_CoreBrightness": 0.30, "_CoreSize": 0.02, "_CoreHaloSize": 0.75, "_GalacticWidth": 0.14, "_GalacticBrightness": 0.02,
             "_GalacticNormal": (-0.35, 0.60, 0.72), "_CoreDirection": (0.66, -0.62, 0.42)},
    # the bottom of a well: a little light straight overhead
    "Well": {**ALONE, "_AtmosphereStrength": 0.24, "_AtmosphereHeight": 1.0, "_AtmosphereFalloff": 5.5},
    # the lip of a trench: light only from far below
    "Trench": {**ALONE, "_AtmosphereStrength": 0.22, "_AtmosphereHeight": -1.0, "_AtmosphereFalloff": 4.0},
    # one small galaxy a very long way off
    "Neighbour": {**ALONE, "_AndromedaBrightness": 0.55, "_AndromedaSize": 0.13, "_AndromedaDirection": (0.62, 0.36, -0.70), "_StarBaseProb": 0.006,
                  "_StarBrightness": 0.4},
    # a pinch of the smallest stars, dim and even
    "Pinpricks": {**ALONE, "_StarDensity": 120.0, "_StarBaseProb": 0.022, "_StarBrightness": 0.7},
    # a band of old light nearly gone, torn by dust
    "Afterglow": {**ALONE, "_GalacticWidth": 0.10, "_GalacticBrightness": 0.17, "_GalacticNoiseScale": 3.0, "_GalacticNoiseStrength": 1.0, "_DustScale": 1.7,
                  "_DustStrength": 1.0, "_GalacticNormal": (0.25, 0.55, 0.80), "_CoreDirection": (0.85, -0.5, 0.1)},
    # one cloud here, one there, and black between
    "Gauze": {**ALONE, "_NebulaStrength": 0.24, "_NebulaScale": 1.4},
    # frost on a window: the net so faint and fine that it is felt more than seen
    "Frost": {**ALONE, "_CellOverlayStrength": 0.07, "_CellOverlayScale": 17.0, "_CellEdgeSharpness": 14.0},
    # a cage of the widest cells, drawn in pencil
    "Pencil": {**ALONE, "_CellOverlayStrength": 0.09, "_CellOverlayScale": 2.6, "_CellEdgeSharpness": 24.0, "_StarBaseProb": 0.008, "_StarBrightness": 0.4},
    # two lights at two ends of the dark: a galaxy on one side, a heart on the other
    "Vigil": {**ALONE, "_AndromedaBrightness": 0.45, "_AndromedaSize": 0.09, "_AndromedaDirection": (-0.70, 0.28, 0.65), "_CoreBrightness": 0.4,
              "_CoreSize": 0.010, "_CoreHaloSize": 0.12, "_GalacticWidth": 0.14, "_GalacticBrightness": 0.01, "_GalacticNormal": (0.2, 0.9, 0.4),
              "_CoreDirection": (0.75, -0.02, -0.64)},
    # ---- lit by what only a cell's own sky has: curtains, shafts, currents, and other cells ----
    # light hung in folds, right round
    "Aurora": {**ALONE, "_CurtainStrength": 0.42, "_CurtainScale": 3.0, "_CurtainHeight": 0.05, "_StarBaseProb": 0.012, "_StarBrightness": 0.5},
    # one low hem of light in many narrow pleats, like weed under a landing stage
    "Pleats": {**ALONE, "_CurtainStrength": 0.34, "_CurtainScale": 8.0, "_CurtainHeight": -0.45},
    # other cells, a colony of them, near and far
    "Colony": {**ALONE, "_SisterStrength": 0.55, "_SisterCount": 8.0, "_SisterSize": 0.34, "_SisterSeed": 3.0, "_SisterDirection": (0.62, 0.30, -0.72)},
    # one other cell, so near that it fills a third of the sky
    "Elder": {**ALONE, "_SisterStrength": 0.45, "_SisterCount": 1.0, "_SisterVeins": 7.0, "_SisterSize": 0.80, "_SisterDirection": (-0.75, 0.25, 0.60),
              "_StarBaseProb": 0.02, "_StarBrightness": 0.6},
    # one other cell coming up over a level line of light
    "Moonrise": {**ALONE, "_SisterStrength": 0.6, "_SisterCount": 1.0, "_SisterSize": 0.30, "_SisterDirection": (0.80, 0.16, 0.58),
                 "_AtmosphereStrength": 0.07, "_AtmosphereHeight": 0.0, "_AtmosphereFalloff": 8.0, "_StarBaseProb": 0.02, "_StarBrightness": 0.6},
    # light coming down through water
    "Shafts": {**ALONE, "_ShaftStrength": 0.40, "_ShaftScale": 5.0, "_ShaftFalloff": 1.6, "_ShaftDirection": (0.25, 1.0, -0.15)},
    # light coming up out of the floor
    "Upwelling": {**ALONE, "_ShaftStrength": 0.45, "_ShaftScale": 9.0, "_ShaftFalloff": 2.6, "_ShaftDirection": (-0.2, -1.0, 0.3)},
    # the lines of a chart, where the water runs level
    "Currents": {**ALONE, "_CurrentStrength": 0.32, "_CurrentScale": 1.2, "_CurrentLines": 14.0},
    # the lines crowded close: marbled paper
    "Marbling": {**ALONE, "_CurrentStrength": 0.20, "_CurrentScale": 2.6, "_CurrentLines": 26.0, "_CurrentWidth": 0.002, "_NebulaStrength": 0.12},
    # ---- two things at once ----
    # many small cells a long way off, like spawn seen across a pond
    "Drifters": {**ALONE, "_SisterStrength": 0.8, "_SisterCount": 8.0, "_SisterSize": 0.13, "_SisterSeed": 11.0, "_SisterDirection": (0.55, 0.20, 0.80),
                 "_NebulaStrength": 0.22, "_NebulaScale": 1.4},
    # the last of the light, and the first curtain over it
    "Twilight": {**ALONE, "_AtmosphereStrength": 0.055, "_AtmosphereHeight": -0.25, "_AtmosphereFalloff": 4.0, "_CurtainStrength": 0.24, "_CurtainScale": 2.0,
                 "_CurtainHeight": 0.10, "_StarBaseProb": 0.02, "_StarBrightness": 0.6},
    # one slow veil across still, lit water
    "Veil": {**ALONE, "_CurtainStrength": 0.15, "_CurtainScale": 1.1, "_CurtainHeight": -0.75, "_NebulaStrength": 0.20, "_NebulaScale": 2.6},
    # a window on one side, and the light that comes in at it
    "Window": {**ALONE, "_ShaftStrength": 0.42, "_ShaftScale": 7.0, "_ShaftFalloff": 1.2, "_ShaftDirection": (0.85, 0.42, -0.30)},
    # a weather map: level lines, and a cell riding over them
    "Barometer": {**ALONE, "_CurrentStrength": 0.24, "_CurrentScale": 0.8, "_CurrentLines": 22.0, "_CurrentWidth": 0.0022, "_SisterStrength": 0.5, "_SisterCount": 1.0,
                  "_SisterSize": 0.22, "_SisterDirection": (0.75, 0.30, 0.55)},
    # ---- two things at once, each named for what the pair looks like; no new shader work in any of them ----
    # a light with rays standing out all round it
    "Sunburst": {**ALONE, "_CoreBrightness": 1.0, "_CoreSize": 0.012, "_CoreHaloSize": 0.24, "_GalacticWidth": 0.14, "_GalacticBrightness": 0.02, "_CoreDirection": (0.78, 0.34, -0.52),
                 "_GalacticNormal": (-0.4, 0.92, 0.0), "_ShaftStrength": 0.30, "_ShaftScale": 12.0, "_ShaftFalloff": 3.4, "_ShaftDirection": (0.78, 0.34, -0.52)},
    # lamps along a shore, seen from the water at night
    "Harbour": {**ALONE, "_AtmosphereStrength": 0.07, "_AtmosphereHeight": -0.10, "_AtmosphereFalloff": 11.0, "_StarDensity": 26.0, "_StarBaseProb": 0.05, "_StarBrightness": 1.3},
    # a few wide beams from high up, as through the windows of something very large
    "Nave": {**ALONE, "_ShaftStrength": 0.30, "_ShaftScale": 2.2, "_ShaftFalloff": 1.0, "_ShaftDirection": (0.55, 0.80, 0.25), "_AtmosphereStrength": 0.03, "_AtmosphereHeight": -1.0,
             "_AtmosphereFalloff": 2.0},
    # weather coming: heavy cloud low down, one light under it
    "Stormfront": {**ALONE, "_NebulaStrength": 0.38, "_NebulaScale": 2.0, "_AtmosphereStrength": 0.10, "_AtmosphereHeight": -0.22, "_AtmosphereFalloff": 8.0, "_CurtainStrength": 0.20,
                   "_CurtainScale": 1.4, "_CurtainHeight": -0.30},
    # frost on a pane, and the northern lights through it
    "Rime": {**ALONE, "_CellOverlayStrength": 0.06, "_CellOverlayScale": 21.0, "_CellEdgeSharpness": 12.0, "_CurtainStrength": 0.30, "_CurtainScale": 2.2, "_CurtainHeight": 0.15},
    # two lights that will never meet: a warm heart on one side, a whole galaxy on the other
    "Parting": {**ALONE, "_CoreBrightness": 0.8, "_CoreSize": 0.018, "_CoreHaloSize": 0.28, "_GalacticWidth": 0.14, "_GalacticBrightness": 0.02, "_CoreDirection": (0.80, 0.20, 0.56),
                "_GalacticNormal": (-0.24, 0.97, 0.0), "_AndromedaBrightness": 0.9, "_AndromedaSize": 0.24, "_AndromedaDirection": (-0.80, 0.22, -0.56)},
    # far cells going up through long beams, like bubbles in a tank
    "Aquarium": {**ALONE, "_SisterStrength": 0.55, "_SisterCount": 8.0, "_SisterSize": 0.075, "_SisterSeed": 27.0, "_SisterDirection": (0.60, 0.10, 0.75), "_ShaftStrength": 0.30, "_ShaftScale": 7.0,
                 "_ShaftFalloff": 1.8, "_ShaftDirection": (0.1, 1.0, 0.1)},
    # one close cell filling a third of the sky, veined, with stars round it
    "Overhang": {**ALONE, "_SisterStrength": 0.42, "_SisterCount": 1.0, "_SisterSize": 0.92, "_SisterVeins": 3.0, "_SisterDirection": (0.15, 0.95, -0.25), "_StarBaseProb": 0.02, "_StarBrightness": 0.7,
                 "_StarDensity": 60.0},
    # four ranges of low hills all along the horizon, the furthest the palest
    "Foothills": {**ALONE, "_RidgeStrength": 1.0, "_RidgeHeight": -0.14, "_RidgeRise": 0.10, "_RidgeScale": 4.0, "_StarBaseProb": 0.025, "_StarBrightness": 0.8, "_StarDensity": 60.0,
                  "_AtmosphereStrength": 0.05, "_AtmosphereHeight": -0.05, "_AtmosphereFalloff": 6.0},
    # hills round a lake with no wind on it, seen twice
    "Stillwater": {**ALONE, "_RidgeStrength": 1.0, "_RidgeHeight": -0.12, "_RidgeRise": 0.13, "_RidgeScale": 3.2, "_RidgeMirror": 0.8, "_StarBaseProb": 0.03, "_StarBrightness": 0.9, "_StarDensity": 56.0,
                   "_AtmosphereStrength": 0.07, "_AtmosphereHeight": -0.12, "_AtmosphereFalloff": 8.0},
    # high mountains close to, with the day coming up behind them
    "Sierra": {**ALONE, "_RidgeStrength": 1.0, "_RidgeHeight": -0.25, "_RidgeRise": 0.34, "_RidgeScale": 2.4, "_AtmosphereStrength": 0.12, "_AtmosphereHeight": 0.10, "_AtmosphereFalloff": 3.0,
               "_NebulaStrength": 0.10, "_StarBaseProb": 0.02, "_StarBrightness": 0.6},
    # steep sides, deep water and the northern lights
    "Fjord": {**ALONE, "_RidgeStrength": 0.9, "_RidgeHeight": -0.20, "_RidgeRise": 0.24, "_RidgeScale": 5.0, "_RidgeMirror": 0.6, "_CurtainStrength": 0.32, "_CurtainScale": 2.4, "_CurtainHeight": 0.16,
              "_StarBaseProb": 0.015, "_StarBrightness": 0.6},
    # the last of the sun behind one line of hills, in long beams
    "Sundown": {**ALONE, "_RidgeStrength": 1.0, "_RidgeHeight": -0.16, "_RidgeRise": 0.08, "_RidgeScale": 6.0, "_CoreBrightness": 0.55, "_CoreSize": 0.006, "_CoreHaloSize": 0.22, "_GalacticWidth": 0.14,
                "_GalacticBrightness": 0.02, "_CoreDirection": (0.82, 0.02, -0.57), "_GalacticNormal": (0.0, 1.0, 0.0), "_ShaftStrength": 0.22, "_ShaftScale": 9.0, "_ShaftFalloff": 2.4,
                "_ShaftDirection": (0.82, 0.02, -0.57)},
    # a small bright moon with the ring round it that means snow tomorrow
    "Moonring": {**ALONE, "_HaloStrength": 0.36, "_HaloCount": 1.0, "_HaloSize": 0.42, "_HaloWidth": 0.007, "_HaloDirection": (-0.72, 0.26, 0.64), "_CoreBrightness": 0.6, "_CoreSize": 0.003,
                 "_CoreHaloSize": 0.03, "_GalacticWidth": 0.14, "_GalacticBrightness": 0.02, "_CoreDirection": (-0.72, 0.26, 0.64), "_GalacticNormal": (0.0, 0.9265, -0.3764), "_StarBaseProb": 0.015,
                 "_StarBrightness": 0.7, "_NebulaStrength": 0.08},
    # one drop has fallen in the sky, and the rings are going out from it
    "Raindrop": {**ALONE, "_HaloStrength": 0.34, "_HaloCount": 9.0, "_HaloSize": 1.25, "_HaloWidth": 0.005, "_HaloDirection": (0.45, -0.60, 0.66), "_AtmosphereStrength": 0.03, "_AtmosphereHeight": -0.6,
                 "_AtmosphereFalloff": 2.0},
    # the whole sky a gramophone record
    "Grooves": {**ALONE, "_HaloStrength": 0.22, "_HaloCount": 34.0, "_HaloSize": 2.7, "_HaloWidth": 0.0022, "_HaloDirection": (-0.30, 0.90, -0.30)},
    # standing in a wood of old trees, with mist between the far ones
    "Woodland": {**ALONE, "_TrunkStrength": 1.0, "_TrunkCount": 13.0, "_TrunkWidth": 0.8, "_TrunkSeed": 1.0, "_AtmosphereStrength": 0.10, "_AtmosphereHeight": 0.0, "_AtmosphereFalloff": 1.6,
                 "_StarBaseProb": 0.02, "_StarBrightness": 0.6},
    # few trunks, each as wide as a house
    "Redwoods": {**ALONE, "_TrunkStrength": 1.0, "_TrunkCount": 6.0, "_TrunkWidth": 1.1, "_TrunkSeed": 7.0, "_ShaftStrength": 0.30, "_ShaftScale": 6.0, "_ShaftFalloff": 1.6, "_ShaftDirection": (-0.3, 1.0, 0.35),
                 "_AtmosphereStrength": 0.04, "_AtmosphereHeight": 0.0, "_AtmosphereFalloff": 1.5},
    # hundreds of thin stems with a low moon behind them
    "Saplings": {**ALONE, "_TrunkStrength": 1.0, "_TrunkCount": 34.0, "_TrunkWidth": 0.5, "_TrunkSeed": 3.0, "_CoreBrightness": 0.7, "_CoreSize": 0.006, "_CoreHaloSize": 0.30, "_GalacticWidth": 0.14,
                 "_GalacticBrightness": 0.02, "_CoreDirection": (-0.72, 0.12, 0.68), "_GalacticNormal": (0.0, 0.985, -0.174), "_AtmosphereStrength": 0.05, "_AtmosphereHeight": 0.0, "_AtmosphereFalloff": 2.5},
    # deep in a cave, with one great mouth and the stars outside it
    "Cavemouth": {**ALONE, "_RockStrength": 1.0, "_RockCount": 1.0, "_RockOpen": 0.85, "_RockSeed": 2.0, "_RockDirection": (-0.62, 0.30, 0.72), "_StarBaseProb": 0.08, "_StarBrightness": 1.2,
                  "_NebulaStrength": 0.22, "_AtmosphereStrength": 0.08, "_AtmosphereHeight": 0.2, "_AtmosphereFalloff": 1.5},
    # a cavern whose roof has fallen in, in seven places
    "Skylights": {**ALONE, "_RockStrength": 1.0, "_RockCount": 7.0, "_RockOpen": 0.42, "_RockSeed": 5.0, "_RockDirection": (-0.45, 0.55, 0.70), "_StarBaseProb": 0.05, "_StarBrightness": 1.0,
                  "_AtmosphereStrength": 0.16, "_AtmosphereHeight": 0.5, "_AtmosphereFalloff": 0.6},
    # the way out, and the northern lights in it
    "Icecave": {**ALONE, "_RockStrength": 1.5, "_RockCount": 2.0, "_RockOpen": 0.80, "_RockSeed": 11.0, "_RockDirection": (-0.55, 0.42, 0.72), "_CurtainStrength": 0.45, "_CurtainScale": 2.6, "_CurtainHeight": 0.10,
                "_StarBaseProb": 0.03, "_StarBrightness": 0.8},
    # mountains and a lake, from the mouth of a cave above them
    "Lookout": {**ALONE, "_RockStrength": 1.0, "_RockCount": 1.0, "_RockOpen": 1.15, "_RockSeed": 8.0, "_RockDirection": (-0.66, 0.08, 0.75), "_RidgeStrength": 1.0, "_RidgeHeight": -0.16, "_RidgeRise": 0.24,
                "_RidgeScale": 2.6, "_RidgeMirror": 0.7, "_AtmosphereStrength": 0.10, "_AtmosphereHeight": 0.0, "_AtmosphereFalloff": 4.0, "_StarBaseProb": 0.03, "_StarBrightness": 0.8},
    # ---- over a town, and at a show ----
    # a town at bedtime, seen from the middle of its square: gables, chimneys, and who is still up
    "Rooftops": {**ALONE, "_TownStrength": 1.0, "_TownCount": 24.0, "_TownRise": 0.22, "_TownHeight": -0.12, "_TownRoof": 1.0, "_TownLit": 0.35, "_TownSeed": 1.0, "_StarBaseProb": 0.025, "_StarBrightness": 0.8,
                 "_StarDensity": 60.0, "_AtmosphereStrength": 0.05, "_AtmosphereHeight": 0.0, "_AtmosphereFalloff": 4.0},
    # tall flat blocks with a glow behind them, half the offices still at work
    "Downtown": {**ALONE, "_TownStrength": 1.0, "_TownCount": 30.0, "_TownRise": 0.85, "_TownHeight": -0.15, "_TownRoof": 0.0, "_TownLit": 0.35, "_TownSeed": 6.0, "_AtmosphereStrength": 0.10, "_AtmosphereHeight": 0.1,
                 "_AtmosphereFalloff": 2.0},
    # small houses a long way off, along the foot of the hills
    "Hamlet": {**ALONE, "_TownStrength": 1.0, "_TownCount": 70.0, "_TownRise": 0.05, "_TownHeight": -0.16, "_TownRoof": 1.1, "_TownLit": 0.45, "_TownSeed": 3.0, "_RidgeStrength": 1.0, "_RidgeHeight": -0.16,
                "_RidgeRise": 0.20, "_RidgeScale": 3.0, "_CoreBrightness": 0.5, "_CoreSize": 0.004, "_CoreHaloSize": 0.10, "_GalacticWidth": 0.14, "_GalacticBrightness": 0.02, "_CoreDirection": (-0.62, 0.42, 0.66),
                "_GalacticNormal": (0.0, 0.8437, -0.5369), "_StarBaseProb": 0.02, "_StarBrightness": 0.7},
    # inside the big top, the night going on under its hem
    "Bigtop": {**ALONE, "_CanvasStrength": 1.0, "_CanvasCount": 28.0, "_CanvasReach": 1.35, "_CanvasDirection": (0.0, 1.0, 0.0), "_StarDensity": 26.0, "_StarBaseProb": 0.04, "_StarBrightness": 1.2, "_AtmosphereStrength": 0.05,
               "_AtmosphereHeight": -0.3, "_AtmosphereFalloff": 4.0},
    # a parasol held over one side of the sky, and shafts of sun round it
    "Parasol": {**ALONE, "_CanvasStrength": 1.0, "_CanvasCount": 16.0, "_CanvasReach": 0.85, "_CanvasDirection": (-0.50, 0.62, 0.60), "_ShaftStrength": 0.26, "_ShaftScale": 9.0, "_ShaftFalloff": 1.8,
                "_ShaftDirection": (-0.50, 0.62, 0.60), "_AtmosphereStrength": 0.05, "_AtmosphereHeight": -0.4, "_AtmosphereFalloff": 2.0},
    # the best seat in the house: the curtain is up, and the set is the night
    "Curtainup": {**ALONE, "_DrapeStrength": 1.0, "_DrapeCount": 7.0, "_DrapeOpen": 0.95, "_DrapeDirection": (-0.66, 0.0, 0.75), "_StarBaseProb": 0.04, "_StarBrightness": 1.0, "_NebulaStrength": 0.25, "_NebulaScale": 1.6,
                  "_ShaftStrength": 0.22, "_ShaftScale": 6.0, "_ShaftFalloff": 2.0, "_ShaftDirection": (-0.5, 0.85, 0.55)},
    # the same stage, set with painted hills
    "Scenery": {**ALONE, "_DrapeStrength": 1.0, "_DrapeCount": 9.0, "_DrapeOpen": 1.2, "_DrapeDirection": (-0.66, 0.0, 0.75), "_RidgeStrength": 1.0, "_RidgeHeight": -0.30, "_RidgeRise": 0.22, "_RidgeScale": 3.0,
                "_SisterStrength": 0.6, "_SisterCount": 1.0, "_SisterSize": 0.20, "_SisterDirection": (-0.80, 0.22, 0.50), "_StarBaseProb": 0.03, "_StarBrightness": 0.8},
    # ---- shelves, arches and the sea ----
    # a round library, open to the night
    "Library": {**ALONE, "_ShelfStrength": 1.0, "_ShelfCount": 168.0, "_ShelfRise": 0.20, "_ShelfTop": 1.15, "_StarBaseProb": 0.03, "_StarBrightness": 0.9},
    # jars on every shelf, and something alight in some of them
    "Pantry": {**ALONE, "_ShelfStrength": 1.0, "_ShelfCount": 96.0, "_ShelfRise": 0.26, "_ShelfTop": 0.85, "_ShelfJars": 1.0, "_ShelfSeed": 4.0, "_StarBaseProb": 0.03, "_StarBrightness": 0.9},
    # a covered walk round a garden, three deep
    "Cloister": {**ALONE, "_ArchStrength": 1.0, "_ArchCount": 16.0, "_ArchRise": 0.62, "_ArchHeight": -0.28, "_StarBaseProb": 0.03, "_StarBrightness": 0.9, "_AtmosphereStrength": 0.05, "_AtmosphereHeight": -0.1,
                 "_AtmosphereFalloff": 4.0},
    # storey on storey of arches and nobody in them
    "Galleries": {**ALONE, "_ArchStrength": 1.0, "_ArchCount": 22.0, "_ArchRise": 0.42, "_ArchTiers": 4.0, "_ArchHeight": -0.75, "_StarBaseProb": 0.03, "_StarBrightness": 0.9},
    # tall arches standing in still black water
    "Undercroft": {**ALONE, "_ArchStrength": 1.0, "_ArchCount": 12.0, "_ArchRise": 0.85, "_ArchTiers": 9.0, "_ArchHeight": -0.22, "_ArchMirror": 1.0, "_AtmosphereStrength": 0.06, "_AtmosphereHeight": -0.1, "_AtmosphereFalloff": 6.0},
    # the open sea on a still night, a low moon and its road
    "Moonroad": {**ALONE, "_SeaStrength": 1.0, "_SeaHeight": -0.12, "_SeaScale": 3.2, "_SeaGlint": 0.6, "_SeaDirection": (-0.60, 0.0, 0.70), "_CoreBrightness": 0.7, "_CoreSize": 0.004, "_CoreHaloSize": 0.10,
                 "_CoreDirection": (-0.60, 0.30, 0.70), "_GalacticWidth": 0.14, "_GalacticBrightness": 0.02, "_GalacticNormal": (0.0, 0.9191, -0.3939), "_StarBaseProb": 0.03, "_StarBrightness": 0.9},
    # great swells, and torn cloud over them
    "Heavysea": {**ALONE, "_SeaStrength": 1.0, "_SeaHeight": -0.05, "_SeaRise": 0.30, "_SeaScale": 0.8, "_SeaGlint": 0.6, "_SeaDirection": (-0.60, 0.0, 0.70), "_NebulaStrength": 0.35, "_NebulaScale": 1.2},
    # ---- small animals, fliers and machines ----
    # down in the long grass, with the moon coming through it
    "Longgrass": {**ALONE, "_GrassStrength": 1.0, "_GrassCount": 46.0, "_GrassRise": 1.0, "_GrassHeight": -0.55, "_GrassLean": 1.2, "_CoreBrightness": 0.7, "_CoreSize": 0.004, "_CoreHaloSize": 0.10,
               "_CoreDirection": (-0.60, 0.30, 0.70), "_GalacticWidth": 0.14, "_GalacticBrightness": 0.02, "_GalacticNormal": (0.0, 0.9191, -0.3939), "_StarBaseProb": 0.03, "_StarBrightness": 0.9},
    # the same, in flower
    "Wildflowers": {**ALONE, "_GrassStrength": 1.0, "_GrassCount": 30.0, "_GrassRise": 0.75, "_GrassHeight": -0.5, "_GrassLean": 0.8, "_GrassBloom": 0.45, "_GrassSeed": 5.0, "_StarBaseProb": 0.03, "_StarBrightness": 0.9},
    # straight stems far over your head, a mist at the foot of them
    "Rushes": {**ALONE, "_GrassStrength": 1.0, "_GrassCount": 62.0, "_GrassRise": 2.2, "_GrassHeight": -0.7, "_GrassLean": 0.5, "_GrassSeed": 9.0, "_AtmosphereStrength": 0.10, "_AtmosphereHeight": -0.2, "_AtmosphereFalloff": 4.0,
               "_StarBaseProb": 0.03, "_StarBrightness": 0.9},
    # over the top of the cloud on a clear night
    "Cloudtops": {**ALONE, "_CloudStrength": 1.0, "_CloudHeight": -0.25, "_CloudRise": 0.22, "_CloudScale": 3.2, "_CloudGlow": 0.35, "_CloudDirection": (-0.60, 0.30, 0.70), "_CoreBrightness": 0.7, "_CoreSize": 0.004,
                  "_CoreHaloSize": 0.10, "_CoreDirection": (-0.60, 0.30, 0.70), "_GalacticWidth": 0.14, "_GalacticBrightness": 0.02, "_GalacticNormal": (0.0, 0.9191, -0.3939), "_StarBaseProb": 0.03, "_StarBrightness": 0.9},
    # towers of cloud with a light somewhere behind them
    "Thunderhead": {**ALONE, "_CloudStrength": 1.0, "_CloudHeight": -0.25, "_CloudRise": 0.85, "_CloudScale": 1.9, "_CloudGlow": 0.8, "_CloudDirection": (-0.60, 0.10, 0.70), "_StarBaseProb": 0.03, "_StarBrightness": 0.9},
    # inside the works of a watch
    "Movement": {**ALONE, "_WheelStrength": 1.0, "_WheelCount": 9.0, "_WheelSize": 0.85, "_WheelSeed": 3.0, "_StarBaseProb": 0.03, "_StarBrightness": 0.9},
    # half a dozen clocks, and none of them agree
    "Clockface": {**ALONE, "_WheelStrength": 1.0, "_WheelCount": 7.0, "_WheelSize": 0.62, "_WheelFace": 1.0, "_WheelSeed": 28.0, "_StarBaseProb": 0.03, "_StarBrightness": 0.9},
    # ---- one near world ----
    # a giant with its rings, close enough to count them
    "Giantrise": {**ALONE, "_GlobeStrength": 0.8, "_GlobeSize": 0.46, "_GlobeRing": 1.0, "_GlobeWarm": 0.18, "_StarBaseProb": 0.05, "_StarBrightness": 1.0},
    # a moon near enough to see the holes in it, half of it in the dark
    "Nearmoon": {**ALONE, "_GlobeStrength": 0.8, "_GlobeSize": 0.55, "_GlobeStone": 1.0, "_GlobeWarm": 0.12, "_GlobeLight": (0.75, 0.35, 0.10), "_StarBaseProb": 0.05, "_StarBrightness": 1.0},
    # the two minutes when the moon is exactly in the way
    "Eclipse": {**ALONE, "_GlobeStrength": 1.0, "_GlobeSize": 0.24, "_GlobeStone": 1.0, "_GlobeCrown": 0.8, "_GlobeLight": (-0.60, 0.15, 0.70), "_StarBaseProb": 0.05, "_StarBrightness": 1.0},
    # going over the top of a moon, low down
    "Lowpass": {**ALONE, "_GlobeStrength": 0.6, "_GlobeSize": 1.22, "_GlobeStone": 1.0, "_GlobeWarm": 0.07, "_GlobeDirection": (-0.25, -0.92, 0.30), "_GlobePole": (0.75, 0.60, 0.25), "_GlobeLight": (-0.80, 0.12, 0.55),
                "_StarBaseProb": 0.05, "_StarBrightness": 1.0},
}

# ---- a room with windows, and something outside them ----
SKIES.update({
    # lying awake with the curtains not quite shut
    "Bedroom": {**ALONE, "_PaneStrength": 1.0, "_PaneCloth": 1.0, "_GlobeStrength": 0.8, "_GlobeSize": 0.15, "_GlobeStone": 1.0, "_GlobeWarm": 0.10, "_GlobeLight": (0.75, 0.35, 0.10), "_GlobeDirection": (-0.383, 0.02, 0.924),
                "_StarBaseProb": 0.05, "_StarBrightness": 1.0},
    # the front room of a house by the sea
    "Seaside": {**ALONE, "_PaneStrength": 1.0, "_PaneCount": 6.0, "_PaneWidth": 0.62, "_PaneRise": 1.1, "_PaneBars": 3.0, "_PaneCloth": 1.0, "_SeaStrength": 1.0, "_SeaHeight": -0.12, "_SeaScale": 3.2, "_SeaGlint": 0.6, "_SeaDirection": (0.0, 0.0, 1.0),
                "_CoreBrightness": 0.7, "_CoreSize": 0.004, "_CoreHaloSize": 0.10, "_CoreDirection": (0.0, 0.30, 1.0), "_StarBaseProb": 0.03, "_StarBrightness": 0.9},
    # tall windows and nobody in the pews
    "Chapel": {**ALONE, "_PaneStrength": 1.0, "_PaneCount": 12.0, "_PaneShape": 1.0, "_PaneRise": 1.7, "_PaneWidth": 0.46, "_PaneTall": 0.86, "_PaneBars": 3.0, "_PanePaper": 0.0, "_PaneHeight": -0.2,
               "_ShaftStrength": 0.40, "_ShaftScale": 5.0, "_ShaftFalloff": 1.6, "_ShaftDirection": (0.25, 1.0, -0.15), "_StarBaseProb": 0.02, "_StarBrightness": 0.6},
    # two rows of round windows, under water
    "Portholes": {**SKIES["Murk"], "_PaneStrength": 1.0, "_PaneCount": 12.0, "_PaneShape": 2.0, "_PaneRise": 0.62, "_PaneTiers": 2.0, "_PaneWidth": 0.62, "_PaneTall": 0.72, "_PaneBars": 1.0, "_PanePaper": 0.0, "_PaneHeight": -0.45},
    # a glasshouse in a wood
    "Glasshouse": {**SKIES["Woodland"], "_PaneStrength": 1.0, "_PaneCount": 16.0, "_PaneRise": 0.75, "_PaneTiers": 4.0, "_PaneWidth": 0.94, "_PaneTall": 0.95, "_PanePaper": 0.0, "_PaneHeight": -0.4, "_PaneRoof": 0.0},
    # the same glass with nobody to cut anything back
    "Overgrown": {**SKIES["Rushes"], "_PaneStrength": 1.0, "_PaneCount": 14.0, "_PaneRise": 1.5, "_PaneTiers": 2.0, "_PaneShape": 1.0, "_PaneWidth": 0.90, "_PaneTall": 0.95, "_PaneBars": 3.0, "_PanePaper": 0.0, "_PaneHeight": -0.4, "_PaneRoof": 0.0,
                  "_GrassCount": 40.0, "_GrassRise": 1.1, "_GrassBloom": 0.12},
    # the ninth floor, after everybody has gone home
    "Office": {**SKIES["Downtown"], "_PaneStrength": 1.0, "_PaneCount": 10.0, "_PaneRise": 0.8, "_PaneTiers": 2.0, "_PaneBars": 1.0, "_PaneWidth": 0.88, "_PanePaper": 0.0, "_PaneHeight": -0.35},
    # round windows under the roof, and old paper
    "Attic": {**ALONE, "_PaneStrength": 1.0, "_PaneCount": 5.0, "_PaneShape": 2.0, "_PaneRise": 0.8, "_PaneWidth": 0.42, "_PaneHeight": -0.2, "_StarBaseProb": 0.05, "_StarBrightness": 1.0},
    # mountains, from indoors
    "Winterroom": {**SKIES["Sierra"], "_PaneStrength": 1.0, "_PaneCount": 9.0, "_PaneBars": 3.0, "_PaneWidth": 0.6, "_PaneHeight": -0.2},
    # the top of a lighthouse in bad weather
    "Lanternroom": {**SKIES["Heavysea"], "_PaneStrength": 1.0, "_PaneCount": 14.0, "_PaneRise": 1.6, "_PaneWidth": 0.94, "_PaneTall": 0.94, "_PaneBars": 2.0, "_PanePaper": 0.0, "_PaneHeight": -0.45},
})

# ---- inside something round, and the way out of it ----
SKIES.update({
    # a brick drain with a foot of water in it
    "Culvert": {**ALONE, "_PipeStrength": 1.0, "_PipeRings": 3.5, "_PipeStaves": 26.0, "_PipeBond": 1.0, "_PipeWater": 0.55, "_StarBaseProb": 0.05, "_StarBrightness": 1.0},
    # the inside of a barrel with the end knocked out
    "Barrel": {**ALONE, "_PipeStrength": 1.0, "_PipeRings": 0.45, "_PipeStaves": 22.0, "_PipeRough": 0.7, "_PipeLong": 3.0, "_PipeWarm": 0.35, "_StarBaseProb": 0.05, "_StarBrightness": 1.0},
    # on the way down
    "Gullet": {**ALONE, "_PipeStrength": 1.0, "_PipeRings": 1.6, "_PipeStaves": 1.0, "_PipeRibs": 0.9, "_PipeRough": 0.9, "_PipeSeams": 0.0, "_PipeLong": 9.0, "_PipeWarm": 0.7},
    # a hole that somebody dug with their feet
    "Burrow": {**ALONE, "_PipeStrength": 1.0, "_PipeRings": 0.7, "_PipeStaves": 1.0, "_PipeRibs": 0.2, "_PipeRough": 1.6, "_PipeSeams": 0.0, "_PipeLong": 5.0, "_PipeWarm": 0.2, "_StarBaseProb": 0.05, "_StarBrightness": 1.0},
    # iron rings bolted together, and a light coming
    "Tube": {**ALONE, "_PipeStrength": 1.0, "_PipeRings": 1.6, "_PipeStaves": 8.0, "_PipeRibs": 0.5, "_PipeRough": 0.15, "_PipeLong": 14.0, "_PipeWarm": 0.9},
    # looking out along a gun
    "Rifling": {**ALONE, "_PipeStrength": 1.0, "_PipeRings": 0.2, "_PipeStaves": 9.0, "_PipeTwist": 1.6, "_PipeRough": 0.3, "_PipeLong": 12.0, "_PipeWarm": 0.3},
    # a brick shaft with a round piece of night at the top
    "Wellshaft": {**ALONE, "_PipeStrength": 1.0, "_PipeRings": 4.0, "_PipeStaves": 20.0, "_PipeBond": 1.0, "_PipeRough": 0.6, "_PipeLong": 4.5, "_PipeDirection": (0.12, 1.0, 0.08), "_StarBaseProb": 0.05, "_StarBrightness": 1.0},
    # a hollow tree
    "Hollowtree": {**ALONE, "_PipeStrength": 1.0, "_PipeRings": 0.3, "_PipeStaves": 34.0, "_PipeTwist": 0.5, "_PipeRough": 1.5, "_PipeSeams": 0.6, "_PipeLong": 4.0, "_PipeWarm": 0.25, "_PipeDirection": (-0.1, 1.0, 0.15), "_StarBaseProb": 0.05, "_StarBrightness": 1.0},
})

# ---- a country, told by what stands along its edge ----
OUT = {**ALONE, "_StandStrength": 1.0, "_StarBaseProb": 0.06, "_StarBrightness": 1.1}
SKIES.update({
    # flat-topped trees and nothing else for a hundred miles
    "Savanna": {**OUT, "_StandKind": 0.0, "_StandCount": 9.0, "_StandTall": 0.42, "_StandWarm": 0.9},
    # palms round some water that may be there
    "Oasis": {**OUT, "_StandKind": 1.0, "_StandCount": 13.0, "_StandTall": 0.5, "_StandFull": 0.8},
    # everybody with their hands up
    "Saguaro": {**OUT, "_StandKind": 2.0, "_StandCount": 12.0, "_StandTall": 0.36, "_StandWarm": 0.6},
    # one line of them, all the way round and back to the first
    "Pylons": {**OUT, "_StandKind": 3.0, "_StandCount": 8.0, "_StandTall": 0.62, "_StandEven": 1.0, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFar": 0.0},
    # mills on flat land, one or two with somebody up late
    "Windmills": {**OUT, "_StandKind": 4.0, "_StandCount": 7.0, "_StandTall": 0.55, "_StandLamps": 0.8},
    # the cranes of a port at night
    "Dockside": {**OUT, "_StandKind": 5.0, "_StandCount": 8.0, "_StandTall": 0.55, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandWarm": 0.3},
    # big wheels, all lit
    "Bigwheel": {**OUT, "_StandKind": 6.0, "_StandCount": 4.0, "_StandTall": 0.95, "_StandLamps": 0.9, "_StandWarm": 0.3, "_StandFull": 1.0},
    # stones put up on a plain, and nobody left who can say why
    "Trilithons": {**OUT, "_StandKind": 7.0, "_StandCount": 11.0, "_StandTall": 0.34, "_StandWarm": 0.9, "_StandFull": 0.8},
    # a fleet under sail, on the moon's side of the sea
    "Tallships": {**OUT, "_StandKind": 8.0, "_StandCount": 6.0, "_StandTall": 0.62, "_StandWarm": 0.4, "_StandFull": 0.6, "_StandLamps": 0.8, "_StandGround": 0.0,
                  "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.8, "_SeaDirection": (-0.5, 0.0, 0.85)},
    # an old city of onion domes
    "Domes": {**OUT, "_StandKind": 9.0, "_StandCount": 10.0, "_StandTall": 0.55, "_StandLamps": 0.8, "_StandFull": 1.0, "_StandWarm": 0.8},
    # dishes, all listening
    "Listeners": {**OUT, "_StandKind": 10.0, "_StandCount": 7.0, "_StandTall": 0.5, "_StandLamps": 0.5, "_StandWarm": 0.2, "_StandEven": 0.3},
    # balloons going up before it is light, each lit by its own fire
    "Balloons": {**OUT, "_StandKind": 11.0, "_StandCount": 7.0, "_StandTall": 0.95, "_StandLamps": 0.9, "_StandWarm": 0.9, "_StandFull": 1.0},
})

# ---- not a place at all: something somebody wrote, drew, sewed or wired, all the way round ----
SHEET = {**ALONE, "_PageStrength": 1.0, "_StarBaseProb": 0.06, "_StarBrightness": 1.1}
SKIES.update({
    # a board that has been written on for years and never quite wiped
    "Blackboard": {**SHEET, "_PageKind": 0.0, "_PageCount": 14.0},
    # a drawing office's sheet
    "Blueprint": {**SHEET, "_PageStrength": 0.8, "_PageKind": 1.0, "_PageCount": 12.0},
    # tracks, pads and chips
    "Circuitboard": {**SHEET, "_PageStrength": 0.8, "_PageKind": 2.0, "_PageCount": 96.0},
    # the stars, and the lines people draw between them
    "Starchart": {**SHEET, "_PageStrength": 0.8, "_PageKind": 3.0, "_PageCount": 24.0, "_PageTall": 6.0},
    # a kitchen, or a swimming bath, or a station
    "Tiles": {**SHEET, "_PageStrength": 0.8, "_PageKind": 4.0, "_PageCount": 36.0},
    # everybody's old shirts
    "Patchwork": {**SHEET, "_PageStrength": 0.55, "_PageKind": 5.0, "_PageCount": 30.0},
    # a long letter
    "Letter": {**SHEET, "_PageStrength": 0.85, "_PageKind": 6.0, "_PageCount": 36.0},
    # dials, lamps, and nobody sure which one matters
    "Controlroom": {**SHEET, "_PageKind": 7.0, "_PageCount": 36.0},
})

# ---- more countries ----
SKIES.update({
    # stone heads with their backs to the sea
    "Moai": {**OUT, "_StandKind": 12.0, "_StandCount": 10.0, "_StandTall": 0.42, "_StandWarm": 0.7, "_StandFull": 0.9},
    # five roofs each
    "Pagodas": {**OUT, "_StandKind": 13.0, "_StandCount": 7.0, "_StandTall": 0.62, "_StandLamps": 0.7, "_StandWarm": 0.6},
    # a church to every village
    "Steeples": {**OUT, "_StandKind": 14.0, "_StandCount": 7.0, "_StandTall": 0.50, "_StandLamps": 0.8, "_StandWarm": 0.4},
    # lights on rocks, each looking the other way
    "Lighthouses": {**OUT, "_StandKind": 15.0, "_StandCount": 5.0, "_StandTall": 0.62, "_StandLamps": 1.0, "_StandWarm": 0.2, "_StandGround": 0.0,
                    "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.5, "_SeaDirection": (-0.5, 0.0, 0.85)},
    # everything ready but the weather
    "Launchpads": {**OUT, "_StandKind": 16.0, "_StandCount": 6.0, "_StandTall": 0.70, "_StandLamps": 1.0, "_StandWarm": 0.5},
    # tents with a fire in each
    "Tipis": {**OUT, "_StandKind": 17.0, "_StandCount": 10.0, "_StandTall": 0.36, "_StandLamps": 0.9, "_StandWarm": 0.7, "_StandFull": 0.9},
    # weed as tall as a wood
    "Kelpbeds": {**SKIES["Murk"], "_StandStrength": 1.0, "_StandKind": 18.0, "_StandCount": 16.0, "_StandTall": 1.0, "_StandWarm": 0.0, "_StandFull": 0.9, "_StandGlow": 0.6},
    # toadstools, and you are very small
    "Fairyring": {**OUT, "_StandKind": 19.0, "_StandCount": 8.0, "_StandTall": 0.6, "_StandLamps": 0.6, "_StandWarm": 0.4, "_StandFull": 0.9},
    # firs on snow
    "Snowfirs": {**OUT, "_StandKind": 20.0, "_StandCount": 20.0, "_StandTall": 0.5, "_StandWarm": 0.1, "_StandFull": 1.0},
    # nodding, all night, with nobody there
    "Pumpjacks": {**OUT, "_StandKind": 21.0, "_StandCount": 9.0, "_StandTall": 0.38, "_StandLamps": 1.0, "_StandWarm": 1.0},
    # a very long time ago
    "Longnecks": {**OUT, "_StandKind": 22.0, "_StandCount": 6.0, "_StandTall": 0.55, "_StandWarm": 0.7, "_StandFull": 0.9},
    # four of them, all awake
    "Volcanoes": {**OUT, "_StandKind": 23.0, "_StandCount": 4.0, "_StandTall": 0.75, "_StandLamps": 0.9, "_StandWarm": 0.6, "_StandFull": 1.0},
})

# ---- things people built, lit or gathered round ----
SKIES.update({
    "Longbridge": {**OUT, "_StandKind": 24.0, "_StandCount": 3.0, "_StandTall": 0.42, "_StandWarm": 0.4, "_StandLamps": 0.9, "_StandFull": 1.0, "_StandEven": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Pyramids": {**OUT, "_StandKind": 25.0, "_StandCount": 4.0, "_StandTall": 0.42, "_StandWarm": 0.9, "_StandLamps": 0.8, "_StandFull": 1.0},
    "Windfarm": {**OUT, "_StandKind": 26.0, "_StandCount": 11.0, "_StandTall": 0.62, "_StandWarm": 0.2, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Castles": {**OUT, "_StandKind": 27.0, "_StandCount": 5.0, "_StandTall": 0.48, "_StandWarm": 0.5, "_StandLamps": 0.9, "_StandFull": 0.9},
    "Icebergs": {**OUT, "_StandKind": 28.0, "_StandCount": 6.0, "_StandTall": 0.4, "_StandWarm": 0.0, "_StandLamps": 1.3, "_StandFull": 0.9, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Switchback": {**OUT, "_StandKind": 29.0, "_StandCount": 3.0, "_StandTall": 0.62, "_StandWarm": 0.4, "_StandLamps": 0.9, "_StandFull": 1.0, "_StandEven": 1.0},
    "Bonfires": {**OUT, "_StandKind": 30.0, "_StandCount": 6.0, "_StandTall": 0.62, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Colossi": {**OUT, "_StandKind": 31.0, "_StandCount": 8.0, "_StandTall": 0.75, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Millchimneys": {**OUT, "_StandKind": 32.0, "_StandCount": 5.0, "_StandTall": 0.52, "_StandWarm": 0.7, "_StandLamps": 0.8, "_StandFull": 1.0},
    "Poplars": {**OUT, "_StandKind": 33.0, "_StandCount": 20.0, "_StandTall": 0.75, "_StandWarm": 0.5, "_StandFull": 1.0},
    "Skyrockets": {**OUT, "_StandKind": 34.0, "_StandCount": 7.0, "_StandTall": 0.75, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGlow": 0.6},
    "Cameltrain": {**OUT, "_StandKind": 35.0, "_StandCount": 16.0, "_StandTall": 0.32, "_StandWarm": 1.0, "_StandLamps": 0.8, "_StandFull": 1.0, "_StandEven": 0.9, "_StandFar": 0.0},
    "Longviaduct": {**OUT, "_StandKind": 36.0, "_StandCount": 14.0, "_StandTall": 0.4488, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandEven": 1.0, "_StandFar": 0.0},
    "Geysers": {**OUT, "_StandKind": 37.0, "_StandCount": 7.0, "_StandTall": 0.62, "_StandWarm": 0.3, "_StandLamps": 1.2, "_StandFull": 0.8},
    "Scarecrows": {**OUT, "_StandKind": 38.0, "_StandCount": 9.0, "_StandTall": 0.42, "_StandWarm": 0.8, "_StandFull": 0.9},
    "Gateways": {**OUT, "_StandKind": 39.0, "_StandCount": 8.0, "_StandTall": 0.42, "_StandWarm": 0.6, "_StandLamps": 0.8, "_StandFull": 0.9, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Sunflowers": {**OUT, "_StandKind": 40.0, "_StandCount": 15.0, "_StandTall": 0.60, "_StandWarm": 1.0, "_StandLamps": 0.7, "_StandFull": 1.0},
    "Candlelight": {**OUT, "_StandKind": 41.0, "_StandCount": 11.0, "_StandTall": 0.62, "_StandWarm": 0.6, "_StandLamps": 1.1, "_StandFull": 1.0, "_StandGlow": 0.5},
    "Flukes": {**OUT, "_StandKind": 42.0, "_StandCount": 6.0, "_StandTall": 0.50, "_StandWarm": 0.4, "_StandLamps": 0.7, "_StandFull": 0.8, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Chessmen": {**OUT, "_StandKind": 43.0, "_StandCount": 9.0, "_StandTall": 0.80, "_StandWarm": 0.4, "_StandFull": 1.0},
    "Streetlamps": {**OUT, "_StandKind": 44.0, "_StandCount": 10.0, "_StandTall": 0.66, "_StandWarm": 0.4, "_StandLamps": 1.1, "_StandFull": 1.0, "_StandEven": 0.8, "_StandGlow": 0.6},
    "Dandelions": {**OUT, "_StandKind": 45.0, "_StandCount": 11.0, "_StandTall": 0.68, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGlow": 0.7},
    "Fancorals": {**OUT, "_StandKind": 46.0, "_StandCount": 9.0, "_StandTall": 0.60, "_StandWarm": 0.0, "_StandLamps": 0.7, "_StandFull": 1.0, "_StarBrightness": 0.1},
    "Parasols": {**OUT, "_StandKind": 47.0, "_StandCount": 9.0, "_StandTall": 0.44, "_StandWarm": 0.9, "_StandLamps": 0.7, "_StandFull": 0.9},
    "Teapots": {**OUT, "_StandKind": 48.0, "_StandCount": 8.0, "_StandTall": 0.56, "_StandWarm": 0.7, "_StandLamps": 0.9, "_StandFull": 1.0},
    "Skeps": {**OUT, "_StandKind": 49.0, "_StandCount": 8.0, "_StandTall": 0.46, "_StandWarm": 1.0, "_StandLamps": 0.9, "_StandFull": 0.9},
    "Headstones": {**OUT, "_StandKind": 50.0, "_StandCount": 13.0, "_StandTall": 0.36, "_StandWarm": 0.1, "_StandLamps": 0.9, "_StandFull": 1.0},
    "Catwatch": {**OUT, "_StandKind": 51.0, "_StandCount": 11.0, "_StandTall": 0.52, "_StandWarm": 0.8, "_StandLamps": 1.1, "_StandFull": 0.9},
    "Rookery": {**OUT, "_StandKind": 52.0, "_StandCount": 13.0, "_StandTall": 0.50, "_StandWarm": 0.0, "_StandLamps": 0.8, "_StandFull": 1.0},
    "Sentries": {**OUT, "_StandKind": 53.0, "_StandCount": 11.0, "_StandTall": 0.56, "_StandWarm": 1.0, "_StandLamps": 0.8, "_StandFull": 0.9},
    "Herons": {**OUT, "_StandKind": 54.0, "_StandCount": 8.0, "_StandTall": 0.62, "_StandWarm": 0.3, "_StandLamps": 0.8, "_StandFull": 0.9, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Snowmen": {**OUT, "_StandKind": 55.0, "_StandCount": 9.0, "_StandTall": 0.54, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Jackolanterns": {**OUT, "_StandKind": 56.0, "_StandCount": 9.0, "_StandTall": 0.50, "_StandWarm": 1.0, "_StandLamps": 1.1, "_StandFull": 1.0, "_StandGlow": 0.5},
    "Laboratory": {**OUT, "_StandKind": 57.0, "_StandCount": 10.0, "_StandTall": 0.60, "_StandWarm": 0.2, "_StandLamps": 1.0, "_StandFull": 1.0, "_StarBrightness": 0.2},
    "Cellos": {**OUT, "_StandKind": 58.0, "_StandCount": 11.0, "_StandTall": 0.70, "_StandWarm": 0.9, "_StandLamps": 0.8, "_StandFull": 1.0},
    "Tuskers": {**OUT, "_StandKind": 59.0, "_StandCount": 7.0, "_StandTall": 0.56, "_StandWarm": 0.9, "_StandLamps": 0.7, "_StandFull": 0.9},
    "Tulips": {**OUT, "_StandKind": 60.0, "_StandCount": 15.0, "_StandTall": 0.58, "_StandWarm": 0.7, "_StandLamps": 0.8, "_StandFull": 1.0},
    "Stalagmites": {**OUT, "_StandKind": 61.0, "_StandCount": 10.0, "_StandTall": 0.80, "_StandWarm": 0.4, "_StandLamps": 0.9, "_StandFull": 1.0, "_StarBrightness": 0.05},
    "Stagline": {**OUT, "_StandKind": 62.0, "_StandCount": 11.0, "_StandTall": 0.62, "_StandWarm": 0.7, "_StandLamps": 0.8, "_StandFull": 0.9},
    "Longears": {**OUT, "_StandKind": 63.0, "_StandCount": 12.0, "_StandTall": 0.50, "_StandWarm": 0.8, "_StandLamps": 0.9, "_StandFull": 0.9},
    "Owlposts": {**OUT, "_StandKind": 64.0, "_StandCount": 12.0, "_StandTall": 0.58, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Tyrants": {**OUT, "_StandKind": 65.0, "_StandCount": 6.0, "_StandTall": 0.70, "_StandWarm": 1.0, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Bears": {**OUT, "_StandKind": 66.0, "_StandCount": 9.0, "_StandTall": 0.62, "_StandWarm": 0.7, "_StandLamps": 0.8, "_StandFull": 0.9},
    "Croakers": {**OUT, "_StandKind": 67.0, "_StandCount": 10.0, "_StandTall": 0.46, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Slowcoaches": {**OUT, "_StandKind": 68.0, "_StandCount": 8.0, "_StandTall": 0.50, "_StandWarm": 0.7, "_StandLamps": 0.9, "_StandFull": 0.9},
    "Bookpiles": {**OUT, "_StandKind": 69.0, "_StandCount": 11.0, "_StandTall": 0.72, "_StandWarm": 0.9, "_StandLamps": 0.9, "_StandFull": 1.0},
    "Phonographs": {**OUT, "_StandKind": 70.0, "_StandCount": 8.0, "_StandTall": 0.56, "_StandWarm": 0.9, "_StandLamps": 0.9, "_StandFull": 1.0},
    "Eggtimers": {**OUT, "_StandKind": 71.0, "_StandCount": 10.0, "_StandTall": 0.66, "_StandWarm": 0.9, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Robots": {**OUT, "_StandKind": 72.0, "_StandCount": 11.0, "_StandTall": 0.62, "_StandWarm": 0.2, "_StandLamps": 1.1, "_StandFull": 0.9},
    "Curlytails": {**OUT, "_StandKind": 73.0, "_StandCount": 10.0, "_StandTall": 0.62, "_StandWarm": 0.3, "_StandLamps": 0.9, "_StandFull": 0.9, "_StarBrightness": 0.3},
    "Giraffes": {**OUT, "_StandKind": 74.0, "_StandCount": 9, "_StandTall": 0.72, "_StandWarm": 0.9, "_StandLamps": 0.8, "_StandFull": 0.9},
    "Callboxes": {**OUT, "_StandKind": 75.0, "_StandCount": 9, "_StandTall": 0.56, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Nighttrain": {**OUT, "_StandKind": 76.0, "_StandCount": 7, "_StandTall": 0.42, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandEven": 0.9},
    "Tentacles": {**OUT, "_StandKind": 77.0, "_StandCount": 8, "_StandTall": 0.66, "_StandWarm": 0.2, "_StandLamps": 0.8, "_StandFull": 0.9, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Spooks": {**OUT, "_StandKind": 78.0, "_StandCount": 9, "_StandTall": 0.54, "_StandWarm": 0.1, "_StandLamps": 1.0, "_StandFull": 0.9, "_StandGlow": 0.5},
    "Cupcakes": {**OUT, "_StandKind": 79.0, "_StandCount": 9, "_StandTall": 0.54, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Divers": {**OUT, "_StandKind": 80.0, "_StandCount": 9, "_StandTall": 0.62, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Yarnballs": {**OUT, "_StandKind": 81.0, "_StandCount": 8, "_StandTall": 0.54, "_StandWarm": 0.8, "_StandLamps": 0.8, "_StandFull": 0.9},
    "Tallclocks": {**OUT, "_StandKind": 82.0, "_StandCount": 11, "_StandTall": 0.70, "_StandWarm": 0.9, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Umbrellas": {**OUT, "_StandKind": 83.0, "_StandCount": 11, "_StandTall": 0.60, "_StandWarm": 0.3, "_StandLamps": 0.9, "_StandFull": 0.9},
    "Cowherd": {**OUT, "_StandKind": 84.0, "_StandCount": 8, "_StandTall": 0.46, "_StandWarm": 0.8, "_StandLamps": 0.8, "_StandFull": 0.9},
    "Cygnets": {**OUT, "_StandKind": 85.0, "_StandCount": 7, "_StandTall": 0.50, "_StandWarm": 0.3, "_StandLamps": 0.8, "_StandFull": 0.8, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Nightfishers": {**OUT, "_StandKind": 86.0, "_StandCount": 7, "_StandTall": 0.50, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 0.7, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Firebreathers": {**OUT, "_StandKind": 87.0, "_StandCount": 6, "_StandTall": 0.70, "_StandWarm": 1.0, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Joeys": {**OUT, "_StandKind": 88.0, "_StandCount": 8, "_StandTall": 0.60, "_StandWarm": 0.9, "_StandLamps": 0.8, "_StandFull": 0.9},
    "Wizards": {**OUT, "_StandKind": 89.0, "_StandCount": 9, "_StandTall": 0.64, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Wishingwells": {**OUT, "_StandKind": 90.0, "_StandCount": 8, "_StandTall": 0.54, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Recitals": {**OUT, "_StandKind": 91.0, "_StandCount": 7, "_StandTall": 0.54, "_StandWarm": 0.9, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Waders": {**OUT, "_StandKind": 92.0, "_StandCount": 11, "_StandTall": 0.62, "_StandWarm": 0.9, "_StandLamps": 0.8, "_StandFull": 0.9, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Wolves": {**OUT, "_StandKind": 93.0, "_StandCount": 8, "_StandTall": 0.56, "_StandWarm": 0.1, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Treehouses": {**OUT, "_StandKind": 94.0, "_StandCount": 8, "_StandTall": 0.74, "_StandWarm": 0.9, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Highwheelers": {**OUT, "_StandKind": 95.0, "_StandCount": 8, "_StandTall": 0.60, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Peacocks": {**OUT, "_StandKind": 96.0, "_StandCount": 7, "_StandTall": 0.62, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Nutgatherers": {**OUT, "_StandKind": 97.0, "_StandCount": 8, "_StandTall": 0.56, "_StandWarm": 0.9, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Harpists": {**OUT, "_StandKind": 98.0, "_StandCount": 7, "_StandTall": 0.60, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Merrygorounds": {**OUT, "_StandKind": 99.0, "_StandCount": 6, "_StandTall": 0.66, "_StandWarm": 0.9, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Moonwalkers": {**OUT, "_StandKind": 100.0, "_StandCount": 7, "_StandTall": 0.60, "_StandWarm": 0.2, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Mermaids": {**OUT, "_StandKind": 101.0, "_StandCount": 6, "_StandTall": 0.56, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 0.7, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Walkinghouses": {**OUT, "_StandKind": 102.0, "_StandCount": 7, "_StandTall": 0.70, "_StandWarm": 1.0, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Jugglers": {**OUT, "_StandKind": 103.0, "_StandCount": 8, "_StandTall": 0.66, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Lamplighters": {**OUT, "_StandKind": 104.0, "_StandCount": 8, "_StandTall": 0.70, "_StandWarm": 0.9, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Gondolas": {**OUT, "_StandKind": 105.0, "_StandCount": 6, "_StandTall": 0.56, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 0.7, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Toedancers": {**OUT, "_StandKind": 106.0, "_StandCount": 8, "_StandTall": 0.64, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Lookouts": {**OUT, "_StandKind": 107.0, "_StandCount": 6, "_StandTall": 0.62, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Eyepieces": {**OUT, "_StandKind": 108.0, "_StandCount": 7, "_StandTall": 0.62, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Kiteflyers": {**OUT, "_StandKind": 109.0, "_StandCount": 7, "_StandTall": 0.70, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Swinging": {**OUT, "_StandKind": 110.0, "_StandCount": 6, "_StandTall": 0.70, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Anglers": {**OUT, "_StandKind": 111.0, "_StandCount": 6, "_StandTall": 0.60, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 0.7, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Settled": {**OUT, "_StandKind": 112.0, "_StandCount": 7, "_StandTall": 0.58, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Errantry": {**OUT, "_StandKind": 113.0, "_StandCount": 7, "_StandTall": 0.66, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Seamstress": {**OUT, "_StandKind": 114.0, "_StandCount": 7, "_StandTall": 0.54, "_StandWarm": 0.9, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Moosemorning": {**OUT, "_StandKind": 115.0, "_StandCount": 7, "_StandTall": 0.60, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Listening": {**OUT, "_StandKind": 116.0, "_StandCount": 7, "_StandTall": 0.64, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Borrowedcow": {**OUT, "_StandKind": 117.0, "_StandCount": 6, "_StandTall": 0.66, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Soot": {**OUT, "_StandKind": 118.0, "_StandCount": 7, "_StandTall": 0.66, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Untildark": {**OUT, "_StandKind": 119.0, "_StandCount": 7, "_StandTall": 0.70, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Reedtip": {**OUT, "_StandKind": 120.0, "_StandCount": 7, "_StandTall": 0.62, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 0.9, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Notseenyou": {**OUT, "_StandKind": 121.0, "_StandCount": 6, "_StandTall": 0.62, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Backwards": {**OUT, "_StandKind": 122.0, "_StandCount": 7, "_StandTall": 0.62, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Onlybit": {**OUT, "_StandKind": 123.0, "_StandCount": 7, "_StandTall": 0.66, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Nurserywindow": {**OUT, "_StandKind": 124.0, "_StandCount": 7, "_StandTall": 0.60, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Veryloud": {**OUT, "_StandKind": 125.0, "_StandCount": 7, "_StandTall": 0.62, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Masthead": {**OUT, "_StandKind": 126.0, "_StandCount": 6, "_StandTall": 0.68, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Lunchbreak": {**OUT, "_StandKind": 127.0, "_StandCount": 6, "_StandTall": 0.70, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Topfloor": {**OUT, "_StandKind": 128.0, "_StandCount": 7, "_StandTall": 0.72, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Threehumps": {**OUT, "_StandKind": 129.0, "_StandCount": 6, "_StandTall": 0.66, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 0.9, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Highwire": {**OUT, "_StandKind": 130.0, "_StandCount": 6, "_StandTall": 0.70, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Billfull": {**OUT, "_StandKind": 131.0, "_StandCount": 7, "_StandTall": 0.66, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 0.9, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Presentforyou": {**OUT, "_StandKind": 132.0, "_StandCount": 7, "_StandTall": 0.66, "_StandWarm": 0.9, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Leafcarriers": {**OUT, "_StandKind": 133.0, "_StandCount": 7, "_StandTall": 0.66, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Bambootime": {**OUT, "_StandKind": 134.0, "_StandCount": 7, "_StandTall": 0.66, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 0.9},
    "Longwaydown": {**OUT, "_StandKind": 135.0, "_StandCount": 6, "_StandTall": 0.72, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Silentrunning": {**OUT, "_StandKind": 136.0, "_StandCount": 6, "_StandTall": 0.66, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 0.9, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Highwatermark": {**OUT, "_StandKind": 137.0, "_StandCount": 7, "_StandTall": 0.66, "_StandWarm": 0.9, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Highboard": {**OUT, "_StandKind": 138.0, "_StandCount": 6, "_StandTall": 0.72, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Threeriddles": {**OUT, "_StandKind": 139.0, "_StandCount": 6, "_StandTall": 0.70, "_StandWarm": 0.9, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Sideways": {**OUT, "_StandKind": 140.0, "_StandCount": 7, "_StandTall": 0.62, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Twentytofive": {**OUT, "_StandKind": 141.0, "_StandCount": 7, "_StandTall": 0.66, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Nothingtoday": {**OUT, "_StandKind": 142.0, "_StandCount": 6, "_StandTall": 0.66, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Backbymorning": {**OUT, "_StandKind": 143.0, "_StandCount": 6, "_StandTall": 0.70, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Stillgoing": {**OUT, "_StandKind": 144.0, "_StandCount": 6, "_StandTall": 0.54, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Fromtheroof": {**OUT, "_StandKind": 145.0, "_StandCount": 7, "_StandTall": 0.72, "_StandWarm": 0.9, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Hadathought": {**OUT, "_StandKind": 146.0, "_StandCount": 6, "_StandTall": 0.70, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Fourways": {**OUT, "_StandKind": 147.0, "_StandCount": 7, "_StandTall": 0.70, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Ladderup": {**OUT, "_StandKind": 148.0, "_StandCount": 6, "_StandTall": 0.72, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Goingover": {**OUT, "_StandKind": 149.0, "_StandCount": 6, "_StandTall": 0.80, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Rightout": {**OUT, "_StandKind": 150.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Storyontopofstory": {**OUT, "_StandKind": 151.0, "_StandCount": 7, "_StandTall": 0.76, "_StandWarm": 0.9, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Leaningonit": {**OUT, "_StandKind": 152.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Knowsthistune": {**OUT, "_StandKind": 153.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Notinthemood": {**OUT, "_StandKind": 154.0, "_StandCount": 6, "_StandTall": 0.62, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Highplace": {**OUT, "_StandKind": 155.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.9, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Notyetthought": {**OUT, "_StandKind": 156.0, "_StandCount": 6, "_StandTall": 0.66, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Wideopen": {**OUT, "_StandKind": 157.0, "_StandCount": 6, "_StandTall": 0.62, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Couldifitried": {**OUT, "_StandKind": 158.0, "_StandCount": 7, "_StandTall": 0.72, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Whatisleft": {**OUT, "_StandKind": 159.0, "_StandCount": 6, "_StandTall": 0.66, "_StandWarm": 0.1, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Intothewind": {**OUT, "_StandKind": 160.0, "_StandCount": 7, "_StandTall": 0.76, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Onemorefurrow": {**OUT, "_StandKind": 161.0, "_StandCount": 6, "_StandTall": 0.66, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Everybodysball": {**OUT, "_StandKind": 162.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Nowherefast": {**OUT, "_StandKind": 163.0, "_StandCount": 6, "_StandTall": 0.72, "_StandWarm": 0.9, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Allatsea": {**OUT, "_StandKind": 164.0, "_StandCount": 6, "_StandTall": 0.66, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Nottired": {**OUT, "_StandKind": 165.0, "_StandCount": 6, "_StandTall": 0.66, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Warmerbynow": {**OUT, "_StandKind": 166.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Backintheday": {**OUT, "_StandKind": 167.0, "_StandCount": 6, "_StandTall": 0.66, "_StandWarm": 0.2, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Allpoints": {**OUT, "_StandKind": 168.0, "_StandCount": 6, "_StandTall": 0.60, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Bothways": {**OUT, "_StandKind": 169.0, "_StandCount": 6, "_StandTall": 0.70, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Everythingup": {**OUT, "_StandKind": 170.0, "_StandCount": 6, "_StandTall": 0.80, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Knockingoff": {**OUT, "_StandKind": 171.0, "_StandCount": 6, "_StandTall": 0.72, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Likeitnoted": {**OUT, "_StandKind": 172.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Nextcounty": {**OUT, "_StandKind": 173.0, "_StandCount": 6, "_StandTall": 0.72, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Pigsmight": {**OUT, "_StandKind": 174.0, "_StandCount": 6, "_StandTall": 0.72, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Mostofhim": {**OUT, "_StandKind": 175.0, "_StandCount": 7, "_StandTall": 0.72, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Notcomingdown": {**OUT, "_StandKind": 176.0, "_StandCount": 7, "_StandTall": 0.78, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Comingdown": {**OUT, "_StandKind": 177.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Upstairsatthefront": {**OUT, "_StandKind": 178.0, "_StandCount": 6, "_StandTall": 0.70, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Timeofitslife": {**OUT, "_StandKind": 179.0, "_StandCount": 7, "_StandTall": 0.76, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Hehasgotone": {**OUT, "_StandKind": 180.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Everythingtheyown": {**OUT, "_StandKind": 181.0, "_StandCount": 6, "_StandTall": 0.70, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Somewhereelse": {**OUT, "_StandKind": 182.0, "_StandCount": 6, "_StandTall": 0.72, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Notgettingup": {**OUT, "_StandKind": 183.0, "_StandCount": 6, "_StandTall": 0.70, "_StandWarm": 0.9, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Notwhereitwasput": {**OUT, "_StandKind": 184.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Apointtomake": {**OUT, "_StandKind": 185.0, "_StandCount": 6, "_StandTall": 0.72, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Comeforsomebody": {**OUT, "_StandKind": 186.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Witheverything": {**OUT, "_StandKind": 187.0, "_StandCount": 8, "_StandTall": 0.72, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Mostofithere": {**OUT, "_StandKind": 188.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Leavingtown": {**OUT, "_StandKind": 189.0, "_StandCount": 6, "_StandTall": 0.70, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Settingthepace": {**OUT, "_StandKind": 190.0, "_StandCount": 7, "_StandTall": 0.70, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Notafool": {**OUT, "_StandKind": 191.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Armsfolded": {**OUT, "_StandKind": 192.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Countingonit": {**OUT, "_StandKind": 193.0, "_StandCount": 6, "_StandTall": 0.72, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Somebodywillbethere": {**OUT, "_StandKind": 194.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Whoareyou": {**OUT, "_StandKind": 195.0, "_StandCount": 7, "_StandTall": 0.76, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Holdstill": {**OUT, "_StandKind": 196.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Bringingalamp": {**OUT, "_StandKind": 197.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Bothsides": {**OUT, "_StandKind": 198.0, "_StandCount": 7, "_StandTall": 0.70, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Verypatient": {**OUT, "_StandKind": 199.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Wasburied": {**OUT, "_StandKind": 200.0, "_StandCount": 7, "_StandTall": 0.68, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Attheplugend": {**OUT, "_StandKind": 201.0, "_StandCount": 7, "_StandTall": 0.78, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Upforamoment": {**OUT, "_StandKind": 202.0, "_StandCount": 7, "_StandTall": 0.72, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Straightthrough": {**OUT, "_StandKind": 203.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Inthecurl": {**OUT, "_StandKind": 204.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Asagreed": {**OUT, "_StandKind": 205.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Notfinished": {**OUT, "_StandKind": 206.0, "_StandCount": 7, "_StandTall": 0.78, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Pulledrightback": {**OUT, "_StandKind": 207.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Aboutthemenu": {**OUT, "_StandKind": 208.0, "_StandCount": 7, "_StandTall": 0.78, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Sincethursday": {**OUT, "_StandKind": 209.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Whatisitfor": {**OUT, "_StandKind": 210.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Whichnumber": {**OUT, "_StandKind": 211.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Nearlycalm": {**OUT, "_StandKind": 212.0, "_StandCount": 7, "_StandTall": 0.76, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Mindyourheads": {**OUT, "_StandKind": 213.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Lessbrass": {**OUT, "_StandKind": 214.0, "_StandCount": 7, "_StandTall": 0.76, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Verylikeher": {**OUT, "_StandKind": 215.0, "_StandCount": 7, "_StandTall": 0.76, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Allfrill": {**OUT, "_StandKind": 216.0, "_StandCount": 7, "_StandTall": 0.76, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Goingupslowly": {**OUT, "_StandKind": 217.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Doyoumind": {**OUT, "_StandKind": 218.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Knewhewouldcome": {**OUT, "_StandKind": 219.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Nothingelseon": {**OUT, "_StandKind": 220.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Neitherletgo": {**OUT, "_StandKind": 221.0, "_StandCount": 6, "_StandTall": 0.72, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Whosnext": {**OUT, "_StandKind": 222.0, "_StandCount": 7, "_StandTall": 0.76, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Notafish": {**OUT, "_StandKind": 223.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Fourthattempt": {**OUT, "_StandKind": 224.0, "_StandCount": 7, "_StandTall": 0.76, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Askmein": {**OUT, "_StandKind": 225.0, "_StandCount": 7, "_StandTall": 0.76, "_StandWarm": 0.2, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Beingreasonable": {**OUT, "_StandKind": 226.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Windowopen": {**OUT, "_StandKind": 227.0, "_StandCount": 6, "_StandTall": 0.72, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Bounceandagain": {**OUT, "_StandKind": 228.0, "_StandCount": 7, "_StandTall": 0.78, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Forthebirds": {**OUT, "_StandKind": 229.0, "_StandCount": 7, "_StandTall": 0.76, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Heardaboutyou": {**OUT, "_StandKind": 230.0, "_StandCount": 7, "_StandTall": 0.78, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Nothingbutagull": {**OUT, "_StandKind": 231.0, "_StandCount": 7, "_StandTall": 0.84, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Sayinggrace": {**OUT, "_StandKind": 232.0, "_StandCount": 7, "_StandTall": 0.78, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Nodangeratall": {**OUT, "_StandKind": 233.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Lastoneforthebus": {**OUT, "_StandKind": 234.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.2, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Nearlythrough": {**OUT, "_StandKind": 235.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Tenpaces": {**OUT, "_StandKind": 236.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Allofithis": {**OUT, "_StandKind": 237.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Homewiththeshopping": {**OUT, "_StandKind": 238.0, "_StandCount": 7, "_StandTall": 0.70, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Whichwayisit": {**OUT, "_StandKind": 239.0, "_StandCount": 7, "_StandTall": 0.78, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Hasallday": {**OUT, "_StandKind": 240.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Perfectlysafe": {**OUT, "_StandKind": 241.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Holdeverything": {**OUT, "_StandKind": 242.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Sittinginfront": {**OUT, "_StandKind": 243.0, "_StandCount": 7, "_StandTall": 0.78, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Hundredandfour": {**OUT, "_StandKind": 244.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Nothingbutcoppers": {**OUT, "_StandKind": 245.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Aboutthirtythousand": {**OUT, "_StandKind": 246.0, "_StandCount": 7, "_StandTall": 0.70, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Verycarefulnow": {**OUT, "_StandKind": 247.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Alwaysasurprise": {**OUT, "_StandKind": 248.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Quarterpast": {**OUT, "_StandKind": 249.0, "_StandCount": 7, "_StandTall": 0.82, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Theyallwenthome": {**OUT, "_StandKind": 250.0, "_StandCount": 7, "_StandTall": 0.72, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Hedoeswave": {**OUT, "_StandKind": 251.0, "_StandCount": 7, "_StandTall": 0.82, "_StandWarm": 0.1, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Itisntmine": {**OUT, "_StandKind": 252.0, "_StandCount": 7, "_StandTall": 0.78, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Hewentthatway": {**OUT, "_StandKind": 253.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Thatsnotoneofus": {**OUT, "_StandKind": 254.0, "_StandCount": 7, "_StandTall": 0.76, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Onthree": {**OUT, "_StandKind": 255.0, "_StandCount": 7, "_StandTall": 0.82, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Afteryounow": {**OUT, "_StandKind": 256.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Thelastoneup": {**OUT, "_StandKind": 257.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Itsnottheweight": {**OUT, "_StandKind": 258.0, "_StandCount": 7, "_StandTall": 0.76, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Didyouhearthat": {**OUT, "_StandKind": 259.0, "_StandCount": 7, "_StandTall": 0.76, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Fifteenlove": {**OUT, "_StandKind": 260.0, "_StandCount": 7, "_StandTall": 0.78, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Hornsforeverything": {**OUT, "_StandKind": 261.0, "_StandCount": 7, "_StandTall": 0.82, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Firstprizeagain": {**OUT, "_StandKind": 262.0, "_StandCount": 7, "_StandTall": 0.72, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Notrealatall": {**OUT, "_StandKind": 263.0, "_StandCount": 7, "_StandTall": 0.74, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Tophalfopen": {**OUT, "_StandKind": 264.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Heknowstheway": {**OUT, "_StandKind": 265.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Everyothersunday": {**OUT, "_StandKind": 266.0, "_StandCount": 7, "_StandTall": 0.76, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Donotletgo": {**OUT, "_StandKind": 267.0, "_StandCount": 6, "_StandTall": 0.62, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Betteruphere": {**OUT, "_StandKind": 268.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Alongwaydown": {**OUT, "_StandKind": 269.0, "_StandCount": 6, "_StandTall": 0.80, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Notinservice": {**OUT, "_StandKind": 270.0, "_StandCount": 7, "_StandTall": 0.80, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Laidthismorning": {**OUT, "_StandKind": 271.0, "_StandCount": 7, "_StandTall": 0.78, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Saysitagain": {**OUT, "_StandKind": 272.0, "_StandCount": 7, "_StandTall": 0.82, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Nobodyelsesturn": {**OUT, "_StandKind": 273.0, "_StandCount": 6, "_StandTall": 0.80, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Onetoplease": {**OUT, "_StandKind": 274.0, "_StandCount": 7, "_StandTall": 0.82, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Mindthebannister": {**OUT, "_StandKind": 275.0, "_StandCount": 6, "_StandTall": 0.80, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Brisk": {**OUT, "_StandKind": 276.0, "_StandCount": 6, "_StandTall": 0.82, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Noneofyourbusiness": {**OUT, "_StandKind": 277.0, "_StandCount": 7, "_StandTall": 0.78, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Theycantseeme": {**OUT, "_StandKind": 278.0, "_StandCount": 6, "_StandTall": 0.70, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Didntfeelathing": {**OUT, "_StandKind": 279.0, "_StandCount": 6, "_StandTall": 0.82, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Hehasntgotalicence": {**OUT, "_StandKind": 280.0, "_StandCount": 6, "_StandTall": 0.66, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Inorderoftail": {**OUT, "_StandKind": 281.0, "_StandCount": 6, "_StandTall": 0.80, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Itwasntverysteep": {**OUT, "_StandKind": 282.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Undertheotherarm": {**OUT, "_StandKind": 283.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Halfwayisfar": {**OUT, "_StandKind": 284.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Hewasageneral": {**OUT, "_StandKind": 285.0, "_StandCount": 6, "_StandTall": 0.86, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Readyornotthen": {**OUT, "_StandKind": 286.0, "_StandCount": 6, "_StandTall": 0.8, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Theywillallwantone": {**OUT, "_StandKind": 287.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Sheissittingstill": {**OUT, "_StandKind": 288.0, "_StandCount": 6, "_StandTall": 0.72, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Heisverygoodreally": {**OUT, "_StandKind": 289.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Onlyuptoyourknees": {**OUT, "_StandKind": 290.0, "_StandCount": 6, "_StandTall": 0.66, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Hebroughtflowers": {**OUT, "_StandKind": 291.0, "_StandCount": 6, "_StandTall": 0.8, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Dontreaditout": {**OUT, "_StandKind": 292.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Downabitleftabit": {**OUT, "_StandKind": 293.0, "_StandCount": 6, "_StandTall": 0.8, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Justcameinformilk": {**OUT, "_StandKind": 294.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Thatisabigone": {**OUT, "_StandKind": 295.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Backbackhesaid": {**OUT, "_StandKind": 296.0, "_StandCount": 6, "_StandTall": 0.8, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Rightthroughthemiddle": {**OUT, "_StandKind": 297.0, "_StandCount": 6, "_StandTall": 0.7, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Notoverinthestalls": {**OUT, "_StandKind": 298.0, "_StandCount": 6, "_StandTall": 0.8, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Askingforafriend": {**OUT, "_StandKind": 299.0, "_StandCount": 6, "_StandTall": 0.86, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Slowlyatfirst": {**OUT, "_StandKind": 300.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Doyouneedahand": {**OUT, "_StandKind": 301.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Notthefishone": {**OUT, "_StandKind": 302.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Loweryet": {**OUT, "_StandKind": 303.0, "_StandCount": 6, "_StandTall": 0.7, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Ithoughtitwasfifty": {**OUT, "_StandKind": 304.0, "_StandCount": 6, "_StandTall": 0.7, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Notbythehair": {**OUT, "_StandKind": 305.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Hewastoldawallaby": {**OUT, "_StandKind": 306.0, "_StandCount": 6, "_StandTall": 0.8, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Itisforthewinter": {**OUT, "_StandKind": 307.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Onlyresting": {**OUT, "_StandKind": 308.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Itwasthisbig": {**OUT, "_StandKind": 309.0, "_StandCount": 6, "_StandTall": 0.8, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Justtheonemore": {**OUT, "_StandKind": 310.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.8, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Shehasbeenreadysincesix": {**OUT, "_StandKind": 311.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Twittwoisfour": {**OUT, "_StandKind": 312.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Notontheboilnow": {**OUT, "_StandKind": 313.0, "_StandCount": 6, "_StandTall": 0.8, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Itisagoodslide": {**OUT, "_StandKind": 314.0, "_StandCount": 6, "_StandTall": 0.8, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Madamorderedthefish": {**OUT, "_StandKind": 315.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Justbehindtheears": {**OUT, "_StandKind": 316.0, "_StandCount": 6, "_StandTall": 0.8, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Itranatme": {**OUT, "_StandKind": 317.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Andhowdidthatmakeyoufeel": {**OUT, "_StandKind": 318.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Donotlookround": {**OUT, "_StandKind": 319.0, "_StandCount": 6, "_StandTall": 0.72, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0, "_StandGround": 0.0,
                 "_SeaStrength": 1.0, "_SeaHeight": -0.06, "_SeaScale": 3.0, "_SeaGlint": 0.6, "_SeaDirection": (-0.5, 0.0, 0.85)},
    "Shecomesdowneventually": {**OUT, "_StandKind": 320.0, "_StandCount": 6, "_StandTall": 0.8, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Andthenthemouse": {**OUT, "_StandKind": 321.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Hehashadthecake": {**OUT, "_StandKind": 322.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.7, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Atouchoffthetop": {**OUT, "_StandKind": 323.0, "_StandCount": 6, "_StandTall": 0.8, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Allintogether": {**OUT, "_StandKind": 324.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Hehastakenhisshoesoff": {**OUT, "_StandKind": 325.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Justacheckup": {**OUT, "_StandKind": 326.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Rightoverleft": {**OUT, "_StandKind": 327.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Howmuchisthebigone": {**OUT, "_StandKind": 328.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Ithastolookright": {**OUT, "_StandKind": 329.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Fillherup": {**OUT, "_StandKind": 330.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Nearlygotone": {**OUT, "_StandKind": 331.0, "_StandCount": 6, "_StandTall": 0.8, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Fortymorepages": {**OUT, "_StandKind": 332.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Hehasseenyou": {**OUT, "_StandKind": 333.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Lastcollection": {**OUT, "_StandKind": 334.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Itsaideverytenminutes": {**OUT, "_StandKind": 335.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Itisnotaboutsize": {**OUT, "_StandKind": 336.0, "_StandCount": 6, "_StandTall": 0.72, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Itwilltakethetuba": {**OUT, "_StandKind": 337.0, "_StandCount": 6, "_StandTall": 0.72, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Seehowyoulikeit": {**OUT, "_StandKind": 338.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Allinone": {**OUT, "_StandKind": 339.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Hecameoverfaint": {**OUT, "_StandKind": 340.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Hassomebodyseenit": {**OUT, "_StandKind": 341.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Ifyouwouldntmind": {**OUT, "_StandKind": 342.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Weleftonmonday": {**OUT, "_StandKind": 343.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Heonlynodded": {**OUT, "_StandKind": 344.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Thepoolisclosed": {**OUT, "_StandKind": 345.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Therearepeoplewaiting": {**OUT, "_StandKind": 346.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Hewasupitatthetime": {**OUT, "_StandKind": 347.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Fiveontheway": {**OUT, "_StandKind": 348.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Theysaiditwasfair": {**OUT, "_StandKind": 349.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Itcountsasone": {**OUT, "_StandKind": 350.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Mindthepaintwork": {**OUT, "_StandKind": 351.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Justthechimneyplease": {**OUT, "_StandKind": 352.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Maybejustholdhands": {**OUT, "_StandKind": 353.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Itistheonlysize": {**OUT, "_StandKind": 354.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Playsomethingsoft": {**OUT, "_StandKind": 355.0, "_StandCount": 6, "_StandTall": 0.74, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Campsitewithaview": {**OUT, "_StandKind": 356.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Afteryouandyou": {**OUT, "_StandKind": 357.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Theyhadbeenasleep": {**OUT, "_StandKind": 358.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Notthesofathistime": {**OUT, "_StandKind": 359.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.6, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Andpullandpull": {**OUT, "_StandKind": 360.0, "_StandCount": 6, "_StandTall": 0.76, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Thatisthelastplate": {**OUT, "_StandKind": 361.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.5, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Itusedtobequiet": {**OUT, "_StandKind": 362.0, "_StandCount": 6, "_StandTall": 0.72, "_StandWarm": 0.4, "_StandLamps": 1.0, "_StandFull": 1.0},
    "Itisraininghere": {**OUT, "_StandKind": 363.0, "_StandCount": 6, "_StandTall": 0.78, "_StandWarm": 0.3, "_StandLamps": 1.0, "_StandFull": 1.0},
})


def material(text, name, sky):
    """The shared sky's .mat with this sky's numbers in it."""
    import os
    import re
    import sys
    text, n = re.subn(r"(?m)^  m_Name: .*$", f"  m_Name: Sky {name}", text, count=1)
    if n != 1:
        raise SystemExit("HyperSeaSkybox.mat changed: no name")
    for key, value in sky.items():
        new = "{r: %g, g: %g, b: %g, a: 0}" % value if isinstance(value, tuple) else "%g" % value
        text, n = re.subn(rf"(?m)^    - {key}: .*$", f"    - {key}: {new}", text)
        if n != 1:
            raise SystemExit(f"HyperSeaSkybox.mat changed: no {key}")
    # The shader compiles only the scenery a sky's keywords name (Tools/Build/check_sky_shader.py).
    build = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if build not in sys.path:
        sys.path.insert(0, build)
    import check_sky_shader as V
    return V.with_keywords(text, V.read(V.SHADER))
