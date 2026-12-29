"""LeviathanGill: one band of the leviathan's trunk: a flat oval barrel with gill slits on its shoulders.

THE REAL ANIMAL: between a manta's wings its trunk is a flat, wide body; five pairs of gill slits open on its
underside behind the mouth, through which the water it filters leaves (from memory, not looked up).
THE HYPERSEA'S: no up and no underside, so the slits sit on the four shoulders of the oval (N = 2), long thin plates
across the band; a pale ridge runs along the top and the bottom, and the wide flanks are where the wings root.
"""
from _env import K, member, staves, skin

N = 2
L = 50.0
prisms, membranes = [], []
breathe = {"dir": "radial", "amp": 0.8, "waves": 0.4}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -12.0], [0, 0, -26.0], [0, 0, -L]], girth=(1.4, 1.2), design="vein", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
SHAPES = [
    (90.0, [(1.0, 2.4), (40.0, 3.6), (52.0, -4.0), (54.0, -20.0), (47.0, -L)], []),                      # the flank, narrowing behind: the wings root here
    (0.0, [(1.0, 2.4), (15.0, 3.6), (19.0, -6.0), (20.0, -20.0), (17.0, -L)], [0.55, 0.85]),            # the ridge
    (58.0, [(1.0, 2.4), (24.0, 3.6), (30.0, -6.0), (31.0, -20.0), (27.0, -L)], [0.52, 0.68, 0.84]),     # the shoulders: the gill slits
    (-58.0, [(1.0, 2.4), (24.0, 3.6), (30.0, -6.0), (31.0, -20.0), (27.0, -L)], [0.52, 0.68, 0.84]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(4.0, 0.6, 1.4), design="vein", step=2.2, sway=breathe)
skin(N, SHAPES, membranes, across=2)

PART = member("LeviathanGill", N, [keel] + wall, prisms, membranes,
              premise="A band of the leviathan's flat trunk, gill slits open on its shoulders.",
              feel="It breathes as it flies.", rear=L, nest=4.0)
