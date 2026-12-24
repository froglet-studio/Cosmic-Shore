"""OctopusMantle: the front dome of the veil octopus's mantle sac: a great rounded bulb that leads the colony.

THE REAL ANIMAL: an octopus's mantle is a muscular sac with no fins and no stiff pen (the octopods lost the shell
entirely); it holds the gills and the organs, and its rounded bulk is what a child draws as the "head". When the
animal jets, the sac leads and the arms trail (from memory, not looked up: Wells 1978, Octopus, ch. 1).
THE HYPERSEA'S: eight staves from a point on the axis swelling out to the bulb's widest girth, lying on the sac's
own surface between the sac's staves (so the bulb's front has sixteen), skinned, the colour spots its plates. Exaggerated: wider than anything else on the body, so the bulb is the first thing seen.
"""
from _env import K, member, staves, skin

N = 4
prisms, membranes = [], []
swell = {"dir": "radial", "amp": 1.4, "waves": 0.5}
pen = K.grown("Core", None, [[0, 0, 2.6], [0, 0, -9.0], [0, 0, -18.0], [0, 0, -27.0]], girth=(0.8, 0.7), design="core", step=1.8,
              sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
prow = K.grown("Prow", "Core", [[0, 0, 2.6], [0, 0, 4.4], [0, 0, 6.2], [0, 0, 8.0]], girth=(0.8, 0.5), design="rib", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.4, "phase": 0.5})
DOME = [(0.9, 8.0), (12.0, 5.0), (21.0, -3.0), (27.0, -14.0), (29.0, -27.0)]      # the sac's own front (parts/octopus_sac.py), 22 nearer
SHAPES = [
    (22.5, DOME, [0.62, 0.88]),
    (67.5, DOME, [0.62, 0.88]),
]
wall = staves(N, "Prow", SHAPES, prisms, plate=(0.8, 4.6, 5.8), step=2.4, sway=swell)
skin(N, SHAPES, membranes, across=3)

PART = member("OctopusMantle", N, [pen, prow] + wall, prisms, membranes,
              premise="The front of the veil octopus's mantle: a great finless bulb that parts the water.",
              feel="It swells, then squeezes.", rear=27.0, nest=0.0)
