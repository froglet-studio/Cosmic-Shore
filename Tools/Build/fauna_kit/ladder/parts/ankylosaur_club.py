"""AnkylosaurClub: the tail club: a huge bony knob of two great lobes, paved with plates, the colony's sting at its end.

THE REAL ANIMAL: the ankylosaurid tail club: large osteoderms (two big lateral "major" plates and smaller ones) that
envelop the tail's tip, swung side to side by the stiffened handle (Arbour 2009, PLoS ONE 4(8): e6738: club size,
impact force estimates; Arbour and Currie 2015, J. Anat. 227:514: the handle's evolution).
THE HYPERSEA'S: exaggerated (chosen): the club is wider than a third of the dome, a lens of staves whose rim staves
bulge out as the two major lobes. The sting trails from its point: the body's last point.
"""
from _env import K, member, staves, skin, math

N = 2
A, B = 25.0, 17.0
prisms, membranes, limbs = [], [], []


def ell(deg):
    t = math.radians(deg)
    return A * B / math.sqrt((B * math.cos(t)) ** 2 + (A * math.sin(t)) ** 2)


keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -10.0], [0, 0, -22.0], [0, 0, -34.0]], girth=(1.2, 0.6), design="core", step=1.8,
               sway={"dir": [1, 0, 0], "amp": 0.6, "waves": 0.3})
PROFILE = [(0.0, 2.2), (0.55, -1.0), (0.95, -7.0), (1.0, -14.0), (0.9, -22.0), (0.7, -28.0), (0.3, -32.4), (0.0, -34.0)]
SHAPES = []
for off, plates in ((0.0, [0.4, 0.6]), (45.0, [0.5]), (90.0, [0.38, 0.55, 0.72]), (135.0, [0.5])):
    r = ell(90.0 + off)
    SHAPES.append((off, [(max(1.0, f * r), z) for f, z in PROFILE], plates))
limbs += staves(N, "Keel", SHAPES, prisms, plate=(6.2, 1.4, 6.0), design="rib", girth=(0.5, 0.3), step=2.0,
                sway={"dir": "radial", "amp": 0.5, "waves": 0.3})
skin(N, SHAPES, membranes, across=3)
tip = K.grown("Point", "Keel", [[0, 0, -34.0], [0, 0, -38.0], [0, 0, -42.0]], girth=(0.4, 0.1), design="whip", step=1.4,
              sway={"dir": [1, 0, 0], "amp": 0.8, "waves": 0.4})
limbs.append(tip)
prisms.append({"name": "Sting", "spindle": "Point", "kind": "danger", "role": "stinger", "at": [0, 0, -45.0], "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

PART = member("AnkylosaurClub", N, [keel] + limbs, prisms, membranes,
              premise="The tail club: a huge two-lobed knob of bone plates at the end of a stiff handle, the sting at its point.",
              feel="One heavy sideways swing.", rear=34.0, nest=3.0)
