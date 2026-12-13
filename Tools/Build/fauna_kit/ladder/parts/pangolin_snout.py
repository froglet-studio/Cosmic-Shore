"""PangolinSnout: the pangolin's small pointed head: a narrow cone drawn out to a needle snout, scaled over the crown.

THE REAL ANIMAL: a pangolin's head is small and conical, much narrower than the body, the snout tapering to a tiny
toothless mouth; the long sticky tongue (anchored back by the pelvis in the giant pangolin) laps ants and termites.
The crown and the top of the snout carry the first small scales (Kingdon field guide; Chan 1995, J. Morphol. 225:213).
A child draws: a little pointed nose on the front of the pine cone.
THE HYPERSEA'S: with no up, the crown's scales run all round, three rows of small shingles that grow toward the neck,
and the cone flares at the back so the first whorl of the body nests inside it. The snout leads the crystal (a member
may, up to half its length).
"""
from _env import K, member, staves, skin

N = 3
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -4.0], [0, 0, -9.0], [0, 0, -14.0]], girth=(0.8, 0.7), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
nose = K.grown("Nose", "Keel", [[0, 0, 2.6], [0, 0, 6.0], [0, 0, 9.0], [0, 0, 11.6]], girth=(0.7, 0.3), design="spar", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.3})
SHAPES = [(0.0, [(0.4, 11.6), (2.4, 6.0), (5.0, -1.0), (8.5, -8.0), (13.0, -14.5)], [0.6, 0.86]),
          (60.0, [(0.4, 11.0), (2.0, 5.0), (4.4, -2.0), (7.6, -8.5), (11.6, -14.0)], [0.74])]
wall = staves(N, "Nose", SHAPES, prisms, plate=(5.4, 0.6, 5.0), design="rib", step=1.6,
              sway={"dir": "radial", "amp": 0.5, "waves": 0.3})
skin(N, SHAPES, membranes, across=3)
for p in prisms:
    if p["name"].endswith("_1"):
        p["size"] = [7.6, 0.7, 6.2]        # the neck's scales are the largest of the head

PART = member("PangolinSnout", N, [keel, nose] + wall, prisms, membranes,
              premise="The pangolin's small pointed head: a needle snout and a crown of little scales.",
              feel="A nose that leads, low and searching.", rear=14.5, nest=0.0)
