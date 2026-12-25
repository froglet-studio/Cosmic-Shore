"""SeaHydraFin: one of the Ruby Hydra's spined fins: a fan of five long spines from one root, webbed over most of their
length, the spines running free past the web as a row of points.

THE REAL ANIMAL: none (a creature of story); the sea serpents of old charts carry spined, ray-finned sails and fins
like a great fish's. THE HYPERSEA'S: N = 2 about the fin's own axis: the middle spine on the axis, two pairs either
side; the colony sets the fan in the plane it wants (pectoral fins out to the sides, a dorsal sail upright).
"""
import math
from _env import K, member

N = 2
prisms, membranes, rays = [], [], []
row = {"dir": [0, 1, 0], "amp": 1.6, "waves": 0.45, "pow": 1.4}
keel = K.grown("Spine", None, [[0, 0, 2.4], [0, 0, -20.0], [0, 0, -44.0], [0, 0, -66.0]], girth=(1.2, 0.5), design="spar", step=4.0, sway=row)
tip = K.grown("Point", "Spine", [[0, 0, -66.0], [0, 0, -80.0]], girth=(0.5, 0.12), design="spar", step=3.0, sway=dict(row, phase=0.3))
rays += [keel, tip]
for i, at, axis in ((0, *K.along(keel, 0.5)), (1, *K.along(keel, 0.82))):
    prisms.append({"name": f"Keel{i}", "spindle": "Spine", "kind": "health", "at": at, "size": [0.7, 2.4, 6.0], "axis": axis})
SPREAD = (24.0, 48.0)          # degrees off the axis of the inner and outer spine pair (chosen)
REACH = (60.0, 44.0)           # webbed length of each pair; the free point runs on a further 0.25 of it
for k, a in enumerate(K.angles(N, phase=180.0)):
    names = ["Spine"]
    for j, (sp, L) in enumerate(zip(SPREAD, REACH)):
        th = math.radians(sp)
        P = lambda t, L=L, th=th, a=a: K.polar(1.2 + t * L * math.sin(th), a, -1.0 - t * L * math.cos(th))
        ray = K.grown(f"Ray{k}_{j}", "Spine", [P(0.0), P(0.35), P(0.7), P(1.0)], girth=(0.8, 0.4), design="spar", step=4.0,
                      sway=dict(row, phase=0.15 * (j + 1)))
        free = K.grown(f"Barb{k}_{j}", ray["name"], [P(1.0), P(1.13), P(1.28)], girth=(0.4, 0.1), design="spar", step=3.0,
                       sway=dict(row, phase=0.15 * (j + 1) + 0.3))
        rays += [ray, free]
        names.append(ray["name"])
        for i, t in enumerate((0.5, 0.85)):
            at, axis = K.along(ray, t)
            prisms.append({"name": f"Scale{k}_{j}_{i}", "spindle": ray["name"], "kind": "health", "at": at, "size": [0.7, 2.4, 5.4], "axis": axis})
    for j in range(len(names) - 1):
        membranes.append({"name": f"Web{k}_{j}", "a": names[j], "b": names[j + 1], "across": 2})

PART = member("SeaHydraFin", N, rays, prisms, membranes,
              premise="A spined fin of the hydra: five spines fanned from one root, webbed, their points running free.",
              feel="A slow sweep that steers the whole beast.", rear=66.0, nest=0.0)
