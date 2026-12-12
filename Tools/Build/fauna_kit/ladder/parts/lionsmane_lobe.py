"""LionsmaneLobe: two of the eight scalloped lobes of the lion's mane's bell margin, side by side, a notch between.

THE REAL ANIMAL: Cyanea capillata's bell margin is cut into eight broad lobes (each again cleft), so the rim reads
ragged and scalloped; the lobes are the thin outer part of the bell that the ring muscle folds in at each pulse
(from memory, not looked up: Russell 1970, The Medusae of the British Isles II).
THE HYPERSEA'S: a member is the same twice round its own axis (N = 2), so one member is a flat flap of two lobes,
each a rounded rib from the crystal out and round to the notch, skinned to a midrib; the rib's outer edge carries a
fringe of short lines (where the real tentacle clusters hang). Four of them ring the crown: eight lobes.
"""
from _env import K, member

N = 2
L = 34.0
prisms, membranes, limbs = [], [], []
fold = {"dir": [0, 1, 0], "amp": 1.6, "waves": 0.5}
spine = K.grown("Spine", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -14.0], [0, 0, -22.0]], girth=(0.8, 0.5), design="core", step=1.8,
                sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.4})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    mid = K.grown(f"Mid{k}", "Spine", [P(1.0, -2.0), P(2.6, -10.0), P(3.4, -18.0), P(3.0, -26.0)], girth=(0.4, 0.2), design="rib", step=2.0,
                  sway=dict(fold, phase=0.2))
    edge = K.grown(f"Edge{k}", "Spine", [P(1.0, -2.0), P(10.0, -5.0), P(19.0, -13.0), P(22.0, -23.0), P(17.0, -31.5), P(9.0, -L), P(4.0, -28.0)],
                   girth=(0.5, 0.2), design="frond", step=2.0,
                   barbs={"count": 16, "length": [3.0, 5.0], "angle": 80.0, "sides": 2, "flutter": 0.3, "from": 0.3, "to": 0.95},
                   sway=fold)
    limbs += [mid, edge]
    membranes.append({"name": f"Lobe{k}", "a": f"Mid{k}", "b": f"Edge{k}", "across": 4})
    for i, t in enumerate((0.3, 0.48, 0.64, 0.8)):
        at, axis = K.along(edge, t)
        prisms.append({"name": f"Rim{k}_{i}", "spindle": f"Edge{k}", "kind": "health", "at": at, "size": [0.8, 3.6, 4.6], "axis": axis})
    at, axis = K.along(mid, 0.7)
    prisms.append({"name": f"Canal{k}", "spindle": f"Mid{k}", "kind": "health", "at": at, "size": [0.8, 2.4, 4.6], "axis": axis})

PART = member("LionsmaneLobe", N, [spine] + limbs, prisms, membranes,
              premise="Two scalloped lobes of the lion's mane's bell rim, folded in at every pulse.",
              feel="The rim snaps in, then opens.", rear=L)
