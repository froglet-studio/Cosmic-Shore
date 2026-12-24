"""AtlasBeetlePoint: the end of a shoulder horn, closing to a sharp plain point (the sting is the middle horn's)."""
from _env import K, member, staves, skin

N = 3
L = 62.0
prisms, membranes = [], []
stiff = {"dir": [0, 1, 0], "amp": 0.6, "waves": 0.3, "pow": 1.3}
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -20.0], [0, 0, -42.0], [0, 0, -L]], girth=(0.9, 0.2), design="core", step=1.9, sway=stiff)
SHAPES = [(0.0, [(0.8, 2.2), (4.0, -0.5), (3.6, -18.0), (2.2, -42.0), (0.3, -L)], [0.34, 0.54, 0.74]),
          (60.0, [(0.8, 2.2), (4.0, -0.5), (3.6, -18.0), (2.2, -42.0), (0.3, -L)], [0.44])]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.7, 1.6, 4.6), design="rib", girth=(0.4, 0.14), sway=stiff, step=1.9, prefix="Edge")
skin(N, SHAPES, membranes, across=2, prefix="Edge")

PART = member("AtlasBeetlePoint", N, [keel] + wall, prisms, membranes,
              premise="A shoulder horn's end: the cone closing to a point.", feel="It aims.", rear=L, nest=2.0)
