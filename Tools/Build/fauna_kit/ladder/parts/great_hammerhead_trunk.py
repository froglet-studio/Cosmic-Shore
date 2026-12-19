"""GreatHammerheadTrunk: one segment of the shark's trunk: a barrel of eight staves round a keel, skinned, with the
lateral line running down each flank.

THE REAL ANIMAL: a shark's body is a fusiform hull, deepest just behind the head and tapering to the caudal
peduncle; down each flank runs the lateral line, the canal of hair cells that feels pressure waves (any fish text).
THE HYPERSEA'S: four pairs of staves all the way round (no up); the two staves in the icon plane carry a fine raised
line (the lateral line). The colony scales each segment by its place along the body.
"""
from _env import K, member, staves, skin

N = 4
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -13.0], [0, 0, -20.0]], girth=(0.8, 0.7), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 2.2), (9.6, 1.0), (13.0, -4.0), (13.4, -12.0), (12.6, -20.0)], [0.6, 0.78, 0.95]),
    (45.0, [(1.0, 1.4), (9.0, 0.0), (12.4, -5.0), (12.8, -13.0), (12.2, -20.0)], [0.66, 0.9]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.8, 4.0))
skin(N, SHAPES, membranes, across=3)

PART = member("GreatHammerheadTrunk", N, [keel] + wall, prisms, membranes,
              premise="A segment of the hammerhead's trunk: a tapering hull that feels the water along its flanks.",
              feel="A smooth strong flex.", rear=20.0, nest=4.2)
