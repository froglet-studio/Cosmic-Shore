"""CentipedeHead: the giant centipede's head capsule: a flat rounded shield, wider than long, with a cluster of
simple lenses on each side. The forcipules and the antennae are other members of the colony.

THE REAL ANIMAL: Scolopendra's head is a flat plate as wide as the first trunk segment, rounded in front, with four
ocelli each side; the antennae root at its front corners and the forcipules (the first trunk segment's limbs) wrap
round beneath it. A child draws: a flat round end with two long feelers and two curved pincers.
THE HYPERSEA'S: N = 2 about the travel axis: a flat barrel of staves (wide in x, thin in y), skinned, two shield
plates and a lens cluster on each side.
"""
from _env import K, member, staves, skin

N = 2
L = 22.0
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -7.0], [0, 0, -15.0], [0, 0, -L]], girth=(0.9, 0.7), design="core", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.4})
SHAPES = [
    (90.0, [(1.0, 2.4), (10.0, 7.0), (16.0, 1.0), (17.4, -9.0), (16.0, -L)], [0.72, 0.9]),      # the shield's side: wide
    (0.0, [(1.0, 2.2), (5.0, 6.0), (7.4, 0.0), (8.0, -10.0), (7.4, -L)], [0.7]),                  # the flat face
    (45.0, [(1.0, 2.3), (8.0, 6.6), (12.4, 0.0), (13.2, -10.0), (12.0, -L)], [0.82]),
    (135.0, [(1.0, 2.3), (8.0, 6.6), (12.4, 0.0), (13.2, -10.0), (12.0, -L)], [0.82]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.8, 4.4, 5.4), step=2.4, sway={"dir": "radial", "amp": 0.4, "waves": 0.4})
skin(N, SHAPES, membranes, across=2)
for k, a in enumerate(K.angles(N, phase=180.0)):
    side = K.find(wall, f"Stave0_{k}")
    at, axis = K.along(side, 0.6)
    prisms.append({"name": f"Lens{k}", "spindle": side["name"], "kind": "health", "at": at, "size": [1.2, 4.0, 4.0], "axis": axis})

PART = member("CentipedeHead", N, [keel] + wall, prisms, membranes,
              premise="The giant centipede's head: a flat round shield with a cluster of lenses each side.",
              feel="It sweeps from side to side, tasting with its feelers.", rear=L, nest=3.0)
