"""AtlasBeetleHorn: the thick root of one shoulder horn: a smooth heavy cone.

THE REAL ANIMAL: big males of Chalcosoma atlas carry two long horns on the shield, curving forward and in, and wrestle
with them; small males carry only stubs (from memory, not looked up).
THE HYPERSEA'S: set in the colony FACING THE TAIL (as the sailfish's bill is), so all it grows behind its crystal points
the way the beetle travels. Two lengths make a horn (this and atlas_beetle_point), each turned, so the pair curve in.
"""
from _env import K, member, staves, skin

N = 3
L = 44.0
prisms, membranes = [], []
stiff = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.3}
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -14.0], [0, 0, -30.0], [0, 0, -L]], girth=(1.0, 0.8), design="core", step=1.9, sway=stiff)
SHAPES = [(0.0, [(1.0, 2.2), (6.6, -1.5), (6.0, -14.0), (4.6, -30.0), (3.7, -L)], [0.36, 0.56, 0.78]),
          (60.0, [(1.0, 2.2), (6.6, -1.5), (6.0, -14.0), (4.6, -30.0), (3.7, -L)], [0.46, 0.68])]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.8, 2.2, 4.6), design="rib", girth=(0.44, 0.34), sway=stiff, step=1.9, prefix="Edge")
skin(N, SHAPES, membranes, across=2, prefix="Edge")

PART = member("AtlasBeetleHorn", N, [keel] + wall, prisms, membranes,
              premise="The root of a great shoulder horn: a smooth heavy cone.", feel="A tusk's weight.", rear=L, nest=2.0)
