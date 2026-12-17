"""PangolinScale: one whorl of the pangolin's armour: a cone of six staves flaring back to a rim of big overlapping
scales, like one ring of a pine cone or an artichoke.

THE REAL ANIMAL: a pangolin is the only mammal covered in scales: plates of keratin (the stuff of nails and horn)
growing from the skin in overlapping rows, each scale's free edge lying over the root of the ones behind, so the body
reads as a pine cone (Kingdon, The Kingdon Field Guide to African Mammals; Chan 1995, J. Morphol. 225:213 on the
scale rows). A child draws: a pine cone with a pointed nose and a long tail.
THE HYPERSEA'S (exaggerated on purpose): no up, so the scales go all the way round, and each whorl is a cone that
flares OUT behind its crystal: the scales are tipped outward like an artichoke's leaves, far more than a real
pangolin's, so every member is a ring of shingles and the colony reads as a cone stacked on cones. The colony turns
each whorl half a scale from the last, so the rows interleave like a pine cone's.
"""
from _env import K, member, staves, skin

N = 6
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -5.0], [0, 0, -11.0], [0, 0, -16.0]], girth=(0.9, 0.7), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.4})
# each stave: from the keel, out along a cone, then a hard flare at the rim (the scale's free edge lifting)
SHAPES = [(0.0, [(1.0, 2.2), (7.0, 0.4), (11.5, -5.0), (15.5, -11.0), (19.6, -18.8)], [0.48, 0.9]),
          (30.0, [(1.0, 1.6), (6.4, -0.4), (10.0, -5.6), (13.6, -11.0), (16.8, -16.4)], [0.76])]      # the row between, a shingle lower
wall = staves(N, "Keel", SHAPES, prisms, plate=(7.0, 0.7, 6.4), design="rib", step=1.7,
              sway={"dir": "radial", "amp": 0.8, "waves": 0.4})
skin(N, SHAPES, membranes, across=3)
# the rim scale is the big one: widen it to nearly touch its neighbours, so the whorl reads as one ring of shingles
for p in prisms:
    if p["name"].startswith("Plate0_") and p["name"].endswith("_1"):
        p["size"] = [9.8, 0.8, 9.8]
    elif p["name"].startswith("Plate1_"):
        p["size"] = [8.6, 0.7, 8.6]

PART = member("PangolinScale", N, [keel] + wall, prisms, membranes,
              premise="One whorl of the pangolin's armour: a cone of keratin scales flaring back, overlapping the next.",
              feel="A slow ring of shingles that lifts and settles.", rear=10.5, nest=3.0)
