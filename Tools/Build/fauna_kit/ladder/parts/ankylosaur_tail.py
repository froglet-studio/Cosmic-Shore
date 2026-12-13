"""AnkylosaurTail: one segment of the ankylosaur's tail: a slim, flattened barrel of staves with a pair of small
keeled plates out at its sides.

THE REAL ANIMAL: an ankylosaurid's tail: the front part flexible, the rear half a stiff "handle" of vertebrae locked by
ossified tendons, small osteoderms along its sides (Arbour 2009, PLoS ONE 4(8): e6738).
THE HYPERSEA'S: the colony scales the segments down toward the club, and the last ones (the handle) stiffen.
"""
from _env import K, member, staves, skin, math

N = 2
A, B = 8.0, 5.0
prisms, membranes, limbs = [], [], []


def ell(deg):
    t = math.radians(deg)
    return A * B / math.sqrt((B * math.cos(t)) ** 2 + (A * math.sin(t)) ** 2)


keel = K.grown("Keel", None, [[0, 0, 2.2], [0, 0, -5.0], [0, 0, -11.0], [0, 0, -16.0]], girth=(0.8, 0.6), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.3})
PROFILE = [(0.12, 2.0), (0.7, 0.6), (1.0, -4.0), (1.0, -10.0), (0.9, -15.6)]
SHAPES = []
for off, plates in ((0.0, [0.55, 0.85]), (45.0, []), (90.0, []), (135.0, [])):
    r = ell(90.0 + off)
    SHAPES.append((off, [(max(1.0, f * r), z) for f, z in PROFILE], plates))
limbs += staves(N, "Keel", SHAPES, prisms, plate=(3.4, 0.8, 3.6), design="rib", girth=(0.32, 0.2), step=2.0,
                sway={"dir": "radial", "amp": 0.4, "waves": 0.3})
skin(N, SHAPES, membranes, across=2)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    s = K.grown(f"Barb{k}", "Keel", [P(0.8, -5.0), P(7.6, -7.0), P(12.0, -10.0), P(14.5, -13.0)], girth=(0.5, 0.1), design="spar", step=1.6,
                sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.3})
    limbs.append(s)
    at, axis = K.along(s, 0.72)
    prisms.append({"name": f"Barb{k}", "spindle": f"Barb{k}", "kind": "health", "at": at, "size": [0.9, 0.9, 4.0], "axis": axis})

PART = member("AnkylosaurTail", N, [keel] + limbs, prisms, membranes,
              premise="A segment of the ankylosaur's tail: a slim flat barrel with a keeled plate out at each side.",
              feel="Stiffens toward the club.", rear=16.0, nest=3.0)
