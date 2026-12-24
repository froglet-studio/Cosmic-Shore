"""CuttlefishClub: the club at the end of a Lantern Cuttle's tentacle: a flat leaf of suckers, and its stings.

THE REAL ANIMAL (Sepia): the tentacular club is a widened, flattened pad of suckers that seizes the prey at the end of
the strike; the cuttlefish's are crescent-shaped (from memory, not looked up).
THE HYPERSEA'S: a broad leaf between two edges, its cups the plates, and from its point two hooks that sting: the
body's last points. It lies in the icon plane.
"""
from _env import K, member

N = 2
prisms, membranes, limbs = [], [], []
snap = {"dir": [0, 1, 0], "amp": 2.6, "waves": 0.7, "pow": 1.3}
stem = K.grown("Stem", None, [[0, 0, 0.0], [0, 0, -14.0], [0, 0, -30.0], [0, 0, -44.0]], girth=(2.4, 1.0), design="spar", step=2.4, sway=snap)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    edge = K.grown(f"Edge{k}", "Stem", [P(0.9, -6.0), P(9.0, -12.0), P(13.0, -22.0), P(11.0, -33.0), P(5.0, -41.0), P(0.9, -44.0)],
                   girth=(0.5, 0.2), design="frond", step=2.0, sway=dict(snap, phase=0.5))
    hook = K.grown(f"Hook{k}", "Stem", [P(0.9, -44.0), P(3.4, -51.0), P(4.6, -59.0)], girth=(0.24, 0.08), design="whip", step=2.0,
                   sway=dict(snap, amp=1.0))
    limbs += [edge, hook]
    membranes.append({"name": f"Leaf{k}", "a": "Stem", "b": f"Edge{k}", "across": 4})
    for i, t in enumerate((0.3, 0.5, 0.7)):
        at, axis = K.along(edge, t)
        prisms.append({"name": f"Cup{k}_{i}", "spindle": f"Edge{k}", "kind": "health", "at": at, "size": [0.8, 2.6, 3.4], "axis": axis})
    prisms.append({"name": f"Sting{k}", "spindle": f"Hook{k}", "kind": "danger", "role": "stinger", "at": P(4.6, -62.5),
                   "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})
for i, z in enumerate((-18.0, -28.0)):
    prisms.append({"name": f"Pad{i}", "spindle": "Stem", "kind": "health", "at": [0, 0, z], "size": [1.4, 1.4, 3.2], "axis": [0, 0, 1]})

PART = member("CuttlefishClub", N, [stem] + limbs, prisms, membranes,
              premise="The club at the end of the Lantern Cuttle's tentacle: a leaf of suckers and two hooks that sting.",
              feel="It strikes, and holds.", rear=44.0)
