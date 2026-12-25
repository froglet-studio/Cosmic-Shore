"""KingCrabChela: the king crab's pincer: two stout, curved fingers that bow apart from the palm and hook back in until
their points meet, toothed along their inner edges; the points sting.

THE REAL ANIMAL: the chela is the claw's fixed finger (part of the propodus) and its movable finger (the dactyl),
hinged to the palm; a crab's fingers are short and stout next to a scorpion's, closing to a narrow gap lined with
crushing teeth, the crusher's teeth blunt molars (from memory, not looked up).
THE HYPERSEA'S: there is no up and no left, so the two fingers are the same finger twice (N = 2): each bows out to a
gape of about half its length and hooks back in so the two points cross; a toothed ribbon runs down its inner edge and
a web joins it to the palm. Each point is a sting.
"""
from _env import K, member

N = 2
prisms, membranes, limbs = [], [], []
grip = {"dir": "radial", "amp": 1.6, "waves": 0.5, "pow": 1.2}
palm = K.grown("Heel", None, [[0, 0, 2.4], [0, 0, -6.0], [0, 0, -12.0]], girth=(5.0, 3.4), design="spar", step=1.8,
               sway={"dir": [1, 0, 0], "amp": 0.6, "waves": 0.4})
prisms.append({"name": "Pad", "spindle": "Heel", "kind": "health", "at": [0, 0, -8.0], "size": [3.2, 3.2, 4.0], "axis": [0, 0, 1]})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    finger = K.grown(f"Finger{k}", "Heel", [P(1.0, -8.0), P(8.0, -14.0), P(11.5, -24.0), P(11.5, -34.0), P(8.5, -43.0), P(4.0, -50.0), P(1.6, -53.0)],
                     girth=(6.0, 1.0), design="spar", step=1.6, sway=grip,
                     barbs={"count": 4, "length": [3.0, 2.0], "angle": 60.0, "sides": 1, "dir": "radial", "flutter": 0.1, "from": 0.15, "to": 0.6})
    teeth = K.grown(f"Teeth{k}", "Heel", [P(0.8, -8.0), P(4.0, -14.0), P(6.5, -24.0), P(7.0, -34.0), P(5.0, -42.0), P(2.6, -48.0)],
                    girth=(0.6, 0.25), design="frond", step=1.6, sway=dict(grip, phase=0.4))
    limbs += [finger, teeth]
    membranes.append({"name": f"Web{k}", "a": f"Finger{k}", "b": f"Teeth{k}", "across": 3})
    for i, t in enumerate((0.15, 0.32, 0.5, 0.68, 0.84)):
        at, axis = K.along(finger, t)
        prisms.append({"name": f"Plate{k}_{i}", "spindle": f"Finger{k}", "kind": "health", "at": at, "size": [2.0, 3.6, 5.0], "axis": axis})
    at, axis = K.along(finger, 0.985)
    prisms.append({"name": f"Sting{k}", "spindle": f"Finger{k}", "kind": "danger", "role": "stinger", "at": at, "size": [0.5, 0.5, 5.0], "axis": axis})

PART = member("KingCrabChela", N, [palm] + limbs, prisms, membranes,
              premise="The king crab's pincer: two stout hooked fingers, toothed, that close until their points cross; the points sting.",
              feel="It crushes.", rear=12.0)
