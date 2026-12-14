"""HorseshoeCrabTip: the telson's end: the three-edged spike closing to a point, and the crab's one sting beyond it.

THE REAL ANIMAL: the telson tapers to a sharp point (harmless in Limulus: it rights and steers with it).
THE HYPERSEA'S: the point is the colony's one sting: a long skinny danger prism trailing off the end of the spike.
"""
from _env import K, member, staves, skin

N = 3
L = 58.0
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -18.0], [0, 0, -38.0], [0, 0, -L]], girth=(0.7, 0.2), design="spar", step=1.8,
               sway={"dir": [1, 0, 0], "amp": 1.2, "waves": 0.4, "pow": 1.3})
SHAPES = [(0.0, [(0.8, 2.2), (3.0, -1.0), (2.7, -18.0), (1.8, -38.0), (0.3, -L)], [0.3, 0.52, 0.74])]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.55, 1.4, 4.0), design="rib", girth=(0.32, 0.12),
              sway={"dir": [1, 0, 0], "amp": 1.2, "waves": 0.4, "pow": 1.3}, step=1.8, prefix="Edge")
skin(N, SHAPES, membranes, across=2, prefix="Edge")
point = K.grown("Point", "Keel", [[0, 0, -L], [0, 0, -L - 5.0], [0, 0, -L - 9.0]], girth=(0.2, 0.06), design="whip", step=1.4,
                sway={"dir": [1, 0, 0], "amp": 0.8, "waves": 0.4})
prisms.append({"name": "Sting", "spindle": "Point", "kind": "danger", "role": "stinger", "at": [0, 0, -L - 12.0], "size": [0.5, 0.5, 7.0],
               "axis": [0, 0, 1]})

PART = member("HorseshoeCrabTip", N, [keel] + wall + [point], prisms, membranes,
              premise="The telson's point: the spike closing to its end, the crab's one sting trailing from it.",
              feel="The end of a long lever.", rear=L, nest=3.0)
