"""GiantAxolotlTrunk: one segment of the axolotl's soft body: a barrel of eight staves round a keel, skinned, with a
costal groove (the salamander's rib-line crease) across each flank.

THE REAL ANIMAL: a salamander's trunk is soft and tubular, ringed by costal grooves, one between each pair of ribs
(any herpetology text). THE HYPERSEA'S: the grooves are the seams between segments; the colony scales each by place.
"""
from _env import K, member, staves, skin

N = 4
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -2.0], [0, 0, -6.0], [0, 0, -10.0]], girth=(0.8, 0.7), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.9, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 2.2), (9.0, 1.2), (12.4, -1.6), (12.8, -6.0), (12.4, -10.0)], [0.72, 0.85, 0.97]),
    (45.0, [(1.0, 1.4), (8.4, 0.4), (11.8, -2.4), (12.2, -6.4), (12.0, -10.0)], [0.78, 0.94]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.4, 2.4))
skin(N, SHAPES, membranes, across=3)

PART = member("GiantAxolotlTrunk", N, [keel] + wall, prisms, membranes,
              premise="A segment of the giant axolotl's soft body, ringed by its rib-line creases.",
              feel="A soft supple bend.", rear=10.0, nest=1.0)
