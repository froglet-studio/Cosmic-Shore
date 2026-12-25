"""GiantSquidClub: the club at the end of a Giant Squid's feeding tentacle: a broad leaf of suckers, and its stings.

THE REAL ANIMAL: the tentacular club of Architeuthis: the stalk widens into a blade crowded with toothed suckers, a
locking cluster of small suckers and knobs at its root; it is what strikes and holds.
THE HYPERSEA'S (the second signature, exaggerated): the stalk opens into a leaf several times its own width, lying in
the icon plane, cups down both edges and pads down the middle; from its point a hook trails each way, and those are
the colony's stings.
"""
from _env import K, member

N = 2
L = 64.0
prisms, membranes, limbs = [], [], []
snap = {"dir": [0, 1, 0], "amp": 2.6, "waves": 0.7, "pow": 1.3}
stem = K.grown("Stem", None, [[0, 0, 2.6], [0, 0, -16.0], [0, 0, -32.0], [0, 0, -48.0], [0, 0, -L]], girth=(2.4, 1.0), design="spar", step=2.4, sway=snap)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    edge = K.grown(f"Edge{k}", "Stem", [P(1.0, -6.0), P(9.0, -13.0), P(15.0, -25.0), P(14.0, -40.0), P(8.0, -53.0), P(0.9, -L)],
                   girth=(0.6, 0.3), design="frond", step=2.0, sway=dict(snap, phase=0.5))
    hook = K.grown(f"Hook{k}", "Stem", [P(0.9, -L), P(3.4, -L - 8.0), P(5.0, -L - 17.0)], girth=(0.3, 0.1), design="whip", step=2.0,
                   sway=dict(snap, amp=1.0))
    limbs += [edge, hook]
    membranes.append({"name": f"Leaf{k}", "a": "Stem", "b": f"Edge{k}", "across": 4})
    for i, t in enumerate((0.25, 0.42, 0.59, 0.76)):
        at, axis = K.along(edge, t)
        prisms.append({"name": f"Cup{k}_{i}", "spindle": f"Edge{k}", "kind": "health", "at": at, "size": [0.8, 2.6, 3.4], "axis": axis})
    for i, z in enumerate((-22.0, -34.0, -46.0)):
        prisms.append({"name": f"Pad{k}_{i}", "spindle": "Stem", "kind": "health", "at": P(2.4, z), "size": [1.0, 2.4, 3.2], "axis": [0, 0, 1]})
    prisms.append({"name": f"Sting{k}", "spindle": f"Hook{k}", "kind": "danger", "role": "stinger", "at": P(5.0, -L - 20.0),
                   "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

PART = member("GiantSquidClub", N, [stem] + limbs, prisms, membranes,
              premise="The club at the end of the Giant Squid's tentacle: a broad leaf of suckers and two trailing hooks that sting.",
              feel="It strikes, and holds.", rear=L)
