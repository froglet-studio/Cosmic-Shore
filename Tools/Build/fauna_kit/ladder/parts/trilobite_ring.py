"""TrilobiteRing: one ring of the trilobite's axial lobe: the raised middle third of a thoracic segment.

THE REAL ANIMAL: each thoracic segment of a trilobite is three-lobed: a raised axial ring over the gut in the middle,
and a flat pleura either side, divided by the axial furrows; the rings hinge on one another so the animal could roll
up (enrol) like a woodlouse.
THE HYPERSEA'S: the ring is a low barrel (N = 2: as high above as below, no up), wide in the shield's plane, crested
across it, each ring nesting into the one ahead so the lobe reads as one ridge of hoops.
"""
from _env import K, member, staves, skin

N = 2
L = 33.0
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -10.0], [0, 0, -22.0], [0, 0, -L]], girth=(1.2, 1.0), design="core", step=3.0,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
SHAPES = [
    (90.0, [(1.0, 2.4), (30.0, 1.8), (52.0, -4.0), (55.0, -16.0), (52.0, -L)], [0.7, 0.92]),      # in the plane: the furrow edge
    (0.0, [(1.0, 2.4), (14.0, 1.6), (22.0, -5.0), (24.0, -16.0), (22.0, -L)], [0.7, 0.92]),       # the crest
    (45.0, [(1.0, 2.0), (24.0, 1.2), (36.0, -5.0), (38.0, -16.0), (36.0, -L)], [0.8]),
    (-45.0, [(1.0, 2.0), (24.0, 1.2), (36.0, -5.0), (38.0, -16.0), (36.0, -L)], [0.8]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.8, 4.0, 6.0), design="rib", step=3.0, sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
skin(N, SHAPES, membranes, across=2)

PART = member("TrilobiteRing", N, [keel] + wall, prisms, membranes,
              premise="A ring of the trilobite's axial lobe: a crested hoop of armour hinged to the next.",
              feel="Hoops that could roll up into a ball.", rear=L, nest=3.0)
