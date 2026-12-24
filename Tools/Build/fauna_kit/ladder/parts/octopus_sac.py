"""OctopusSac: the rear of the veil octopus's mantle sac: the bulb's widest girth, closing in to the neck.

THE REAL ANIMAL: the octopus mantle closes round the head at the mantle opening; the ring muscle squeezes the sac
and the water leaves through the funnel (from memory, not looked up: Wells 1978, Octopus).
THE HYPERSEA'S: the whole bulb's wall, eight staves from the point ahead out to the widest girth and in to the neck,
skinned and spotted on its rear half; the dome's staves lie on the same surface between these, so when the dome
withers the sac is still a closed bulb.
"""
from _env import K, member, staves, skin

N = 4
prisms, membranes = [], []
swell = {"dir": "radial", "amp": 1.4, "waves": 0.5}
pen = K.grown("Core", None, [[0, 0, 2.6], [0, 0, -14.0], [0, 0, -29.0], [0, 0, -44.0]], girth=(0.8, 0.7), design="core", step=1.8,
              sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
prow = K.grown("Prow", "Core", [[0, 0, 2.6], [0, 0, 12.0], [0, 0, 21.0], [0, 0, 30.0]], girth=(0.8, 0.5), design="rib", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.4, "phase": 0.5})
BULB = [(0.9, 30.0), (12.0, 27.0), (21.0, 19.0), (27.0, 8.0), (29.0, -5.0), (28.0, -18.0), (25.5, -29.0), (21.5, -38.0), (18.5, -44.0)]
SHAPES = [
    (0.0, BULB, [0.56, 0.72, 0.88]),
    (45.0, BULB, [0.64, 0.8]),
]
wall = staves(N, "Prow", SHAPES, prisms, plate=(0.8, 4.6, 5.8), step=3.0, sway=swell)
skin(N, SHAPES, membranes, across=2)

PART = member("OctopusSac", N, [pen, prow] + wall, prisms, membranes,
              premise="The rear of the veil octopus's mantle: the bulb at its widest, closing to the neck.",
              feel="A slow squeeze, then a surge.", rear=44.0, nest=35.0)
