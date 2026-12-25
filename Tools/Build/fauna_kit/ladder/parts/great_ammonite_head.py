"""GreatAmmoniteHead: the great ammonite's head in the mouth of its shell: a fleshy collar, two great round eyes, the
ring the ten arms grow from, and the beak in the middle of the ring, its sting.

THE REAL ANIMAL: an ammonite's body lived in the last whorl (the body chamber) and its head stood in the aperture:
cephalopod eyes on either side, the arms round the mouth, and the jaws (the aptychus and anaptychus fossils are its
lower jaws). A child draws: a shell with a face peeking out, two big eyes and tentacles.
THE HYPERSEA'S: EXAGGERATED: the eyes, each a full ring of wire round a lens, as big as half the aperture, set on
the two flanks so the side view looks you in the eye. Four staves make the collar; the beak is the one long danger
prism on the axis behind it, in the middle of the arms.
"""
from _env import K, member, staves, skin, math

N = 2
prisms, membranes = [], []
stem = K.grown("Stem", None, [[0, 0, 0], [0, 0, -10.0], [0, 0, -22.0]], girth=(0.9, 0.7), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
COLLAR = [(1.0, -0.6), (7.0, -3.0), (8.6, -10.0), (8.0, -17.0), (6.0, -22.0)]
SHAPES = [(off, COLLAR, []) for off in (40.0, 140.0)]
wall = staves(N, "Stem", SHAPES, prisms, plate=(0.8, 1.6, 3.6), design="rib", girth=(0.45, 0.32), step=2.0,
              sway={"dir": "radial", "amp": 0.5, "waves": 0.4})
skin(N, SHAPES, membranes, across=3)
EYE_X, EYE_Z, EYE_R = 8.6, -10.5, 7.6       # where each eye stands out on its flank, and its ring's radius
eyes = []
for k, sx in enumerate((1.0, -1.0)):
    ring = [[sx * EYE_X, EYE_R * math.sin(math.radians(t)), EYE_Z + EYE_R * math.cos(math.radians(t))] for t in range(0, 361, 30)]
    eyes.append(K.grown(f"Orbit{k}", "Stem", [[0, 0, -1.0], [sx * 4.4, 0, -2.4], [sx * 7.8, 0, -3.6]] + ring, girth=(0.9, 0.8),
                        design="spar", step=1.8, sway={"dir": "radial", "amp": 0.3, "waves": 0.3}))
    small = [[sx * (EYE_X + 0.6), 3.0 * math.sin(math.radians(t)), EYE_Z - 1.6 + 3.0 * math.cos(math.radians(t))] for t in range(0, 361, 45)]
    eyes.append(K.grown(f"Pupil{k}", f"Orbit{k}", [[sx * EYE_X, 0.0, EYE_Z + EYE_R], [sx * (EYE_X + 0.4), 0.0, EYE_Z + 2.4]] + small[1:],
                        girth=(0.35, 0.3), design="vein", step=1.6, sway={"dir": "radial", "amp": 0.2, "waves": 0.3}))
    for i, t in enumerate(range(0, 360, 45)):           # the iris: eight plates round the ring, so the eye reads as a bright circle
        a = math.radians(t + 22.5)
        prisms.append({"name": f"Iris{k}_{i}", "spindle": f"Orbit{k}", "kind": "health",
                       "at": [sx * (EYE_X + 0.3), EYE_R * math.sin(a), EYE_Z + EYE_R * math.cos(a)], "size": [1.8, 0.8, 4.2],
                       "axis": [0.0, math.cos(a), -math.sin(a)]})
    prisms.append({"name": f"Lens{k}", "spindle": f"Pupil{k}", "kind": "health", "at": [sx * (EYE_X + 0.6), 0.0, EYE_Z - 1.6], "size": [3.2, 0.8, 3.2], "axis": [0, 0, 1]})
beak = K.grown("Beak", "Stem", [[0, 0, -22.0], [0, 0, -28.0], [0, 0, -34.0]], girth=(0.7, 0.2), design="spar", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
prisms.append({"name": "Sting", "spindle": "Beak", "kind": "danger", "role": "stinger", "at": [0.0, 0.0, -30.0], "size": [0.6, 0.6, 8.0], "axis": [0, 0, 1]})

PART = member("GreatAmmoniteHead", N, [stem, beak] + wall + eyes, prisms, membranes,
              premise="The great ammonite's head in the mouth of its shell: two great round eyes, the ring of ten arms, the beak's sting.",
              feel="It looks out of its shell at you.", rear=22.0, nest=3.0)
ARM_RING = 6.0       # where the arms leave it, at scale 1 (colonies/great_ammonite.py)
