"""AnkylosaurSnout: the ankylosaur's front: a short, wide, flat wedge of armour with two horns swept back from its
rear corners.

THE REAL ANIMAL: an ankylosaurid skull is broader than long, roofed with fused osteoderms (caputegulae), with
pyramidal squamosal horns at its rear corners and smaller quadratojugal horns below (Arbour and Currie 2016).
THE HYPERSEA'S: no up, so the wedge is a lens like the dome's bands; the two horns are exaggerated (chosen), long
enough to read from above as a crown.
"""
from _env import K, member, staves, skin, math

N = 2
A, B = 12.0, 6.0
prisms, membranes, limbs = [], [], []


def ell(deg):
    t = math.radians(deg)
    return A * B / math.sqrt((B * math.cos(t)) ** 2 + (A * math.sin(t)) ** 2)


keel = K.grown("Keel", None, [[0, 0, 2.2], [0, 0, -5.0], [0, 0, -11.0], [0, 0, -16.0]], girth=(0.8, 0.6), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
PROFILE = [(0.12, 2.0), (0.5, -0.6), (0.82, -6.0), (1.0, -12.0), (0.95, -15.8)]
SHAPES = []
for off, plates in ((0.0, [0.55, 0.85]), (45.0, [0.7]), (90.0, []), (135.0, [0.7])):
    r = ell(90.0 + off)
    SHAPES.append((off, [(max(1.0, f * r), z) for f, z in PROFILE], plates))
limbs += staves(N, "Keel", SHAPES, prisms, plate=(3.6, 0.9, 3.4), design="rib", girth=(0.32, 0.2), step=2.0,
                sway={"dir": "radial", "amp": 0.4, "waves": 0.3})
skin(N, SHAPES, membranes, across=2)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    s = K.grown(f"Horn{k}", "Keel", [P(0.8, -11.0), P(13.0, -12.0), P(22.0, -14.0), P(29.0, -18.0)], girth=(0.8, 0.12), design="spar", step=1.6,
                sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
    limbs.append(s)
    at, axis = K.along(s, 0.72)
    prisms.append({"name": f"Horn{k}", "spindle": f"Horn{k}", "kind": "health", "at": at, "size": [1.4, 1.4, 4.6], "axis": axis})

PART = member("AnkylosaurSnout", N, [keel] + limbs, prisms, membranes,
              premise="The ankylosaur's front: a short wide wedge of fused armour, two horns swept back from its corners.",
              feel="Low and blunt.", rear=16.0, nest=0.0)
