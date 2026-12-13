"""AspidPeak: the summit of a mountain on the world turtle's shell: three faces closing to a needle that stings.

DELIBERATELY BONKERS (the legend's island-turtle, with a range of peaks): the summit is a three-faced pyramid whose
faces close to one point, and the point is a needle of rock: the colony's stings are its summits.
"""
from _env import K, member, staves, skin

N = 3
L = 48.0
prisms, membranes = [], []
spine = K.grown("Spine", None, [[0, 0, 2.6], [0, 0, -20.0], [0, 0, -40.0], [0, 0, -L]], girth=(0.9, 0.3), design="core", step=2.6,
                sway={"dir": [1, 0, 0], "amp": 0.4, "waves": 0.3})
R0 = 26.0
SHAPES = [(0.0, [(1.0, 2.4), (0.7 * R0, 0.0), (R0, -6.0), (0.55 * R0, -L * 0.45), (0.2 * R0, -L * 0.8), (0.6, -L)], [0.5, 0.62, 0.74])]
wall = staves(N, "Spine", SHAPES, prisms, plate=(1.0, 5.0, 7.0), step=3.0, girth=(0.6, 0.3), sway={"dir": "radial", "amp": 0.3, "waves": 0.3})
skin(N, SHAPES, membranes, across=2)
needle = K.grown("Needle", "Spine", [[0, 0, -L], [0, 0, -L - 8.0], [0, 0, -L - 18.0]], girth=(0.5, 0.1), design="whip", step=2.0,
                 sway={"dir": [1, 0, 0], "amp": 0.6, "waves": 0.3})
prisms.append({"name": "Summit", "spindle": "Needle", "kind": "danger", "role": "stinger", "at": [0, 0, -L - 11.0], "size": [0.6, 0.6, 10.0],
               "axis": [0, 0, 1]})

PART = member("AspidPeak", N, [spine] + wall + [needle], prisms, membranes,
              premise="The summit of a mountain on the world turtle's shell: three faces closing to a needle that stings.",
              feel="Cold, high and still.", rear=L, nest=6.0)
