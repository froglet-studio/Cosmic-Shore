"""GreatMedusaLobe: one of the sixteen marginal lobes (lappets) of the Great Medusa's bell: a rounded tongue of jelly
that flares out at the rim and is folded in at every beat.

THE REAL ANIMAL: a scyphozoan bell margin is cut into lappets, flaps between the sense organs (rhopalia), and the
ring muscle folds them in at each contraction so the margin narrows and drives water out behind (from memory, not
looked up: Arai 1997; Costello, Colin and Dabiri 2008, Medusan morphospace, Invertebrate Biology 127:265).
THE HYPERSEA'S: a flat rounded tongue (N = 2: the two halves of the tongue, mirrored across its midrib), its edge a
fringe of short lines, two canals fanned inside it; sixteen of them ring the bell's foot, two under each wall panel.
"""
from _env import K, member

N = 2
L = 28.0                  # down from the rim, at scale 1 (348 u at the bell's scale)
W = 12.4                  # half-width at its widest
prisms, membranes, limbs = [], [], []
fold = {"dir": [0, 1, 0], "amp": 1.4, "waves": 0.5}
spine = K.grown("Midrib", None, [[0, 0, 2.0], [0, 0, -8.0], [0, 0, -18.0], [0, 0, -L + 1.0]], girth=(0.8, 0.5), design="rib", step=2.2,
                sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.4})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    edge = K.grown(f"Edge{k}", "Midrib", [P(0.8, 0.4), P(W * 0.7, -0.6), P(W, -L * 0.3), P(W * 0.86, -L * 0.62), P(W * 0.5, -L * 0.9), P(0.6, -L)],
                   girth=(0.6, 0.3), design="frond", step=2.0,
                   barbs={"count": 14, "length": [2.4, 4.0], "angle": 80.0, "sides": 1, "flutter": 0.3, "from": 0.15, "to": 0.98},
                   sway=fold)
    mid = K.grown(f"Canal{k}", "Midrib", [P(0.8, -1.0), P(W * 0.42, -L * 0.3), P(W * 0.42, -L * 0.78)],
                  girth=(0.4, 0.25), design="rib", step=2.2, sway=dict(fold, phase=0.2))
    limbs += [edge, mid]
    membranes += [{"name": f"Lappet{k}_0", "a": "Midrib", "b": f"Canal{k}", "across": 3},
                  {"name": f"Lappet{k}_1", "a": f"Canal{k}", "b": f"Edge{k}", "across": 3}]
    for i, t in enumerate((0.36, 0.54, 0.7, 0.85)):
        at, axis = K.along(edge, t)
        prisms.append({"name": f"Rim{k}_{i}", "spindle": f"Edge{k}", "kind": "health", "at": at, "size": [0.8, 3.4, 4.6], "axis": axis})
    for i, t in enumerate((0.45, 0.85)):
        at, axis = K.along(mid, t)
        prisms.append({"name": f"Canal{k}_{i}", "spindle": f"Canal{k}", "kind": "health", "at": at, "size": [0.8, 3.0, 4.4], "axis": axis})

PART = member("GreatMedusaLobe", N, [spine] + limbs, prisms, membranes,
              premise="A marginal lobe of the Great Medusa's bell: a rounded tongue folded in at every beat.",
              feel="The rim snaps in, then flares.", rear=L)
