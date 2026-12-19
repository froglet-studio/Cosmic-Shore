"""ScorpionChela: the scorpion's pincer: two great curved fingers opening wide from the hand and hooking in to meet,
toothed along their inner edges, their points sting.

THE REAL ANIMAL: the chela at the pedipalp's end: a fixed finger and a movable finger hinged to the hand, each lined
with rows of small teeth (denticles) on the cutting edge; it seizes and crushes prey before the sting is used.
THE HYPERSEA'S: there is no up and no left, so the two fingers are the same finger twice (N = 2): each bows out from
the axis to a wide gape and curves back in to a hooked point; a toothed ribbon runs down its inner edge and a web
joins it to the axis near the palm. Each point is a sting. EXAGGERATED: the gape is as wide as the fingers are long.
"""
from _env import K, member

N = 2
prisms, membranes, limbs = [], [], []
grip = {"dir": "radial", "amp": 2.0, "waves": 0.5, "pow": 1.2}
palm = K.grown("Palm", None, [[0, 0, 2.4], [0, 0, -6.0], [0, 0, -12.0]], girth=(5.0, 3.4), design="spar", step=1.6,
               sway={"dir": [1, 0, 0], "amp": 0.6, "waves": 0.4})
prisms.append({"name": "Pad", "spindle": "Palm", "kind": "health", "at": [0, 0, -8.0], "size": [3.2, 3.2, 4.0], "axis": [0, 0, 1]})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    finger = K.grown(f"Finger{k}", "Palm", [P(1.0, -10.0), P(11.0, -17.0), P(22.0, -30.0), P(27.0, -45.0), P(26.0, -60.0), P(20.0, -72.0), P(14.0, -78.0)],
                     girth=(3.2, 0.6), design="spar", step=1.5, sway=grip)
    teeth = K.grown(f"Teeth{k}", "Palm", [P(0.8, -9.0), P(7.0, -17.0), P(16.0, -30.0), P(21.0, -45.0), P(21.0, -58.0), P(17.0, -69.0)],
                    girth=(0.5, 0.2), design="frond", step=1.6, sway=dict(grip, phase=0.4))
    limbs += [finger, teeth]
    membranes.append({"name": f"Web{k}", "a": f"Finger{k}", "b": f"Teeth{k}", "across": 3})
    for i, t in enumerate((0.22, 0.38, 0.52, 0.66, 0.8)):
        at, axis = K.along(finger, t)
        prisms.append({"name": f"Plate{k}_{i}", "spindle": f"Finger{k}", "kind": "health", "at": at, "size": [1.6, 3.6, 5.0], "axis": axis})
    at, axis = K.along(finger, 0.985)
    prisms.append({"name": f"Sting{k}", "spindle": f"Finger{k}", "kind": "danger", "role": "stinger", "at": at, "size": [0.5, 0.5, 6.0], "axis": axis})

PART = member("ScorpionChela", N, [palm] + limbs, prisms, membranes,
              premise="The scorpion's pincer: two great hooked fingers, toothed, that close on what they reach; their points sting.",
              feel="It gapes, then snaps shut.", rear=12.0)
