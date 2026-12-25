"""KingCrabDactyl: the last joint of a king crab's walking leg: a tapering, curved, pointed foot.

THE REAL ANIMAL: the dactyl is the leg's last segment, a horny, slightly curved spike the crab walks on its points
with (from memory, not looked up).
THE HYPERSEA'S: four staves (N = 2) closing from the joint to one point, skinned, a row of short spines down its edges,
so every leg ends in a clear claw-tip, not a stump.
"""
from _env import K, member, staves, skin

N = 2
L = 30.0
prisms, membranes = [], []
stride = {"dir": "radial", "amp": 0.6, "waves": 0.4}
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -L]], girth=(0.8, 0.2), design="spar", step=2.2,
               sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.5})
SHAPES = [
    (0.0, [(1.0, 2.2), (7.6, -0.5), (6.8, -10.0), (3.6, -20.0), (0.3, -L)], [0.42, 0.6, 0.76]),
    (90.0, [(1.0, 2.0), (6.0, -0.5), (5.4, -10.0), (2.8, -20.0), (0.3, -L)], [0.45, 0.68]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.7, 2.0, 3.6), step=2.4, sway=stride)
for limb in wall:
    if limb["name"].startswith("Stave0_"):
        k = int(limb["name"][-1])
        limb["barbs"] = {"count": 4, "length": [2.4, 1.2], "angle": 50.0, "sides": 1, "dir": [(-1) ** k * 1.0, 0, 0], "flutter": 0.1, "from": 0.1, "to": 0.7}
skin(N, SHAPES, membranes, across=2)

PART = member("KingCrabDactyl", N, [keel] + wall, prisms, membranes,
              premise="The king crab's foot: a curved, tapering spike it walks on the points of.",
              feel="Tip, tip, tip.", rear=L, nest=3.0)
