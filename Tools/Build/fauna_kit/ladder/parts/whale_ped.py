"""WhalePed: the peduncle: the tail stock, a cone of tendon from the trunk down to the flukes.

THE REAL ANIMAL: the caudal peduncle is the engine: a tall narrow stock of tendon that swings the flukes up and down.
THE HYPERSEA'S: four staves in a cone, close-plated, taking the trunk's girth down to the flukes' root. It carries
the largest sway of the trunk.
"""
from _env import K, member, staves, skin

N = 4
prisms, membranes = [], []
swing = {"dir": [0, 1, 0], "amp": 1.4, "waves": 0.5}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -8.0], [0, 0, -19.0], [0, 0, -30.0]], girth=(0.8, 0.55), design="core", step=1.6, sway=swing)
SHAPES = [(0.0, [(1.0, 2.2), (9.0, 0.6), (12.6, -5.0), (9.0, -18.0), (5.0, -30.0)], [0.36, 0.51, 0.66, 0.81, 0.95])]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.4, 3.8), sway=swing)
skin(N, SHAPES, membranes, across=3)

PART = member("WhalePed", N, [keel] + wall, prisms, membranes,
              premise="The whale's tail stock: a cone of tendon between the trunk and the flukes.",
              feel="A slow strong column.", rear=30.0, nest=4.6)
