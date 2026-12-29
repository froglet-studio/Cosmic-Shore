"""ScorpionPlate: one armour plate of the scorpion's body: a wide, flat barrel of staves round a keel, skinned, the
rim and the shoulders plated.

THE REAL ANIMAL: a scorpion's body is two parts: the prosoma under one shield (the carapace) and the mesosoma, seven
overlapping plates (tergites above, sternites below), wide and flattened. The legs, the pedipalps and the
chelicerae grow from the prosoma; the comb-like pectines hang under the second mesosomal segment.
THE HYPERSEA'S: there is no up, so the plate is flat on both faces (N = 2): wide across x, thin across y, its edge
staves carrying the rim plates. The colony stacks two for the carapace and seven for the mesosoma, widest in the
middle; each sits a little inside the one ahead, so the armour overlaps like shingles.
"""
from _env import K, member, staves, skin

N = 2
L = 24.0
prisms, membranes = [], []
breathe = {"dir": "radial", "amp": 0.7, "waves": 0.4}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -7.0], [0, 0, -15.0], [0, 0, -L]], girth=(0.8, 0.6), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
SHAPES = [
    (90.0, [(1.0, 2.4), (19.0, 1.4), (31.0, -4.0), (34.0, -13.0), (31.0, -L)], [0.66, 0.82, 0.97]),   # the rim, across x: the widest
    (55.0, [(1.0, 2.0), (16.0, 0.8), (25.0, -5.0), (27.0, -14.0), (25.0, -L)], [0.7]),               # the shoulders
    (-55.0, [(1.0, 2.0), (16.0, 0.8), (25.0, -5.0), (27.0, -14.0), (25.0, -L)], [0.7]),
    (0.0, [(1.0, 2.2), (11.0, 1.2), (17.0, -5.0), (20.0, -14.0), (17.0, -L)], [0.62]),                  # the flat faces, across y
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.8, 4.4, 6.0), step=2.2, sway=breathe)
skin(N, SHAPES, membranes, across=2)

PART = member("ScorpionPlate", N, [keel] + wall, prisms, membranes,
              premise="An armour plate of the scorpion's body: wide, flat, rimmed, overlapping the next like a shingle.",
              feel="It shields, plate over plate.", rear=L, nest=3.0)
