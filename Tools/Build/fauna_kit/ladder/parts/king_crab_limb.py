"""KingCrabLimb: one reach of a king crab's walking leg (and of its claw arm): a thick armoured tube, flattened,
spined along its crest.

THE REAL ANIMAL: a king crab walks on three pairs of long legs (the fourth pair is small and tucked under the shell),
each of jointed segments (coxa, basis-ischium, merus, carpus, propodus, dactyl), the merus the longest; every
segment is a spiny tube of armour (Stevens 2014, King Crabs of the World; from memory, not looked up).
THE HYPERSEA'S: a barrel of four staves round a keel (N = 2: the two broad faces and the two edges), skinned, the
edge staves bristling with spines; reaches nest end to end with no waist, so a segment of several reaches reads as
one long tube and only the colony's turns and scale steps draw the joints.
"""
from _env import K, member, staves, skin

N = 2
L = 22.0
prisms, membranes = [], []
stride = {"dir": "radial", "amp": 0.6, "waves": 0.4}
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -7.0], [0, 0, -15.0], [0, 0, -L]], girth=(0.8, 0.6), design="spar", step=2.2,
               sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.5})
SHAPES = [
    (0.0, [(1.0, 2.2), (8.6, -0.5), (9.2, -8.0), (8.8, -15.0), (8.0, -L)], [0.5, 0.7, 0.9]),     # the edges, spined
    (90.0, [(1.0, 2.0), (6.6, -0.5), (7.2, -8.0), (6.8, -15.0), (6.2, -L)], [0.48, 0.68, 0.9]),  # the broad faces
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.8, 2.6, 4.4), step=2.4, sway=stride)
for limb in wall:
    if limb["name"].startswith("Stave0_"):
        k = int(limb["name"][-1])
        limb["barbs"] = {"count": 3, "length": [5.0, 3.5], "angle": 58.0, "sides": 1, "dir": [(-1) ** k * 1.0, 0, 0], "flutter": 0.1, "from": 0.15, "to": 0.9}
skin(N, SHAPES, membranes, across=2)

PART = member("KingCrabLimb", N, [keel] + wall, prisms, membranes,
              premise="A reach of the king crab's leg: a thick armoured tube, spined along its edges.",
              feel="It plants, and the shell rides over.", rear=L, nest=3.0)
