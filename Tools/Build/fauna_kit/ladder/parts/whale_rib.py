"""WhaleRib: one segment of a whale's trunk, a barrel of eight rib staves round a keel, skinned.

THE REAL ANIMAL: a rorqual's ribcage and throat pleats: hoops that swell behind the head and taper to the tail stock.
THE HYPERSEA'S: with no up, the ribs go all the way round (four pairs), each stave diving to the keel at its front so
the next segment's staves start inside this one's: the seams read as vertebrae. The colony scales each segment.
"""
from _env import K, member, staves, skin

N = 4
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -5.0], [0, 0, -12.0], [0, 0, -19.0]], girth=(0.9, 0.7), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 2.4), (11.0, 1.6), (17.6, -3.0), (18.2, -11.0), (17.2, -19.0)], [0.6, 0.75, 0.9]),
    (45.0, [(1.0, 1.6), (10.4, 0.6), (17.0, -4.0), (17.8, -12.0), (17.0, -19.0)], [0.6, 0.84]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.7, 3.4, 4.6))
skin(N, SHAPES, membranes, across=3)

PART = member("WhaleRib", N, [keel] + wall, prisms, membranes,
              premise="A segment of the whale's trunk: ribs all the way round a keel, breathing slowly.",
              feel="A slow barrel that breathes.", rear=19.0, nest=4.6)
