"""MantisShrimpSeg: one abdominal segment: a hoop of plates that flares to a rim at its rear, so the segments stack
like a telescope.

THE REAL ANIMAL: a stomatopod's abdomen is six broad, flattened segments, each tergite overlapping the next, ending in
the telson and the tail fan; the abdomen is the muscle that flicks the body backwards.
THE HYPERSEA'S: eight staves round a keel (N = 2: a low arch top and bottom, a wide flank either side, so the ring
is flattened as the animal's is), narrow where they dive into the segment ahead and flaring to a
plated rim behind, so the seams read from any side as the stacked rings of a shrimp's tail.
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -5.0], [0, 0, -10.0], [0, 0, -15.0]], girth=(0.9, 0.7), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.4})
SHAPES = [      # N = 2 with a low arch and a wide flank: the ring is flattened like a shrimp's tail
    (0.0, [(1.0, 2.4), (8.0, 1.0), (10.6, -3.0), (12.0, -9.0), (14.0, -14.0), (12.6, -15.6)], [0.62, 0.9]),        # the arch (tergite)
    (90.0, [(1.0, 2.4), (10.0, 1.0), (14.6, -3.0), (17.0, -9.0), (21.0, -15.0), (19.0, -16.4)], [0.6, 0.78, 0.94]),  # the flank, to a pleural point
    (45.0, [(1.0, 1.6), (9.0, 0.2), (12.4, -3.6), (14.4, -9.0), (16.8, -14.2), (15.0, -15.6)], [0.9]),
    (135.0, [(1.0, 1.6), (9.0, 0.2), (12.4, -3.6), (14.4, -9.0), (16.8, -14.2), (15.0, -15.6)], [0.9]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.7, 3.6, 4.2), step=1.6)
skin(N, SHAPES, membranes, across=3)

PART = member("MantisShrimpSeg", N, [keel] + wall, prisms, membranes,
              premise="A segment of the mantis shrimp's abdomen: a ring of plates flared at its rear rim.",
              feel="A ring of the tail that flicks.", rear=15.0, nest=4.0)
