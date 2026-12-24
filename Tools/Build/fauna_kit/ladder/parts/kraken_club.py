"""KrakenClub: the club at a tentacle's end: a leaf of suckers, and the kraken's stings.

THE REAL ANIMAL: the tentacular club: a widened blade crowded with suckers and, in some squid, hooks. It is what
strikes and holds.
THE HYPERSEA'S: the stalk widens into a leaf between two edges, cups along both; from the leaf's point two hooks
trail, and they are the stings: the body's last points.
"""
from _env import K, member

N = 2
prisms, membranes, limbs = [], [], []
snap = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.7, "pow": 1.3}
stem = K.grown("Stem", None, [[0, 0, 2.6], [0, 0, -14.0], [0, 0, -30.0], [0, 0, -46.0], [0, 0, -58.0]], girth=(2.6, 1.0), design="spar", step=1.5, sway=snap)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    edge = K.grown(f"Edge{k}", "Stem", [P(1.0, -8.0), P(10.0, -15.0), P(17.0, -27.0), P(15.0, -41.0), P(8.0, -52.0), P(0.9, -58.0)],
                   girth=(0.5, 0.2), design="frond", step=1.4, sway=dict(snap, phase=0.5))
    hook = K.grown(f"Hook{k}", "Stem", [P(0.9, -58.0), P(3.6, -66.0), P(5.0, -76.0)], girth=(0.24, 0.08), design="whip", step=1.4,
                   sway=dict(snap, amp=1.0))
    limbs += [edge, hook]
    membranes.append({"name": f"Leaf{k}", "a": "Stem", "b": f"Edge{k}", "across": 5})
    for i, t in enumerate((0.26, 0.4, 0.54, 0.68, 0.82)):
        at, axis = K.along(edge, t)
        prisms.append({"name": f"Cup{k}_{i}", "spindle": f"Edge{k}", "kind": "health", "at": at, "size": [0.8, 2.6, 3.4], "axis": axis})
    for i, z in enumerate((-22.0, -31.0, -40.0, -49.0)):
        prisms.append({"name": f"Pad{k}_{i}", "spindle": "Stem", "kind": "health", "at": P(2.2, z), "size": [1.0, 2.4, 3.2], "axis": [0, 0, 1]})
    prisms.append({"name": f"Sting{k}", "spindle": f"Hook{k}", "kind": "danger", "role": "stinger", "at": P(5.0, -80.0),
                   "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

PART = member("KrakenClub", N, [stem] + limbs, prisms, membranes,
              premise="The club at the end of the kraken's tentacle: a leaf of suckers and two trailing hooks that sting.",
              feel="It strikes, and holds.", rear=58.0)
