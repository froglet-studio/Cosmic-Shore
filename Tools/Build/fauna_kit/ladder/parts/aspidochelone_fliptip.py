"""AspidFliptip: the end of a world turtle's flipper: the blade sweeping in to one point.

THE REAL ANIMAL: a sea turtle's front flipper ends in a narrow pointed tip, swept back like a scythe (from memory).
THE HYPERSEA'S: the blade (N = 2) starts as wide as the last reach's end and its rims curve in to a point.
"""
from _env import K, member

N = 2
L = 100.0
R = 24.6            # AspidPaddle's half-width at its end (30 x 0.82)
NEST = 4.0
prisms, membranes, limbs = [], [], []
beat = {"dir": [0, 1, 0], "amp": 1.6, "waves": 0.5, "pow": 1.6}
spar = K.grown("Spar", None, [[0, 0, 2.6], [0, 0, -30.0], [0, 0, -65.0], [0, 0, -L]], girth=(1.3, 0.3), design="spar", step=3.2, sway=beat)
limbs.append(spar)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ray = K.grown(f"Ray{k}", "Spar", [[0, 0, 0.6], P(0.3 * R, 1.6), P(0.5 * R, 0.6), P(0.4 * R, -L * 0.4), P(0.16 * R, -L * 0.78), P(0, -L)],
                  girth=(0.5, 0.2), design="vein", step=3.2, sway=dict(beat, phase=0.4))
    rim = K.grown(f"Rim{k}", "Spar", [[0, 0, 2.4], P(R * 0.55, NEST), P(R, NEST), P(R * 0.85, -L * 0.3), P(R * 0.45, -L * 0.68), P(0, -L)],
                  girth=(0.45, 0.15), design="vein", step=3.2, sway=dict(beat, phase=0.8))
    limbs += [ray, rim]
    membranes.append({"name": f"Web{k}0", "a": "Spar", "b": f"Ray{k}", "across": 2})
    membranes.append({"name": f"Web{k}1", "a": f"Ray{k}", "b": f"Rim{k}", "across": 3})
    for i, t in enumerate((0.3, 0.45, 0.6, 0.75)):
        at, axis = K.along(ray, t)
        prisms.append({"name": f"Scale{k}{i}", "spindle": ray["name"], "kind": "health", "at": at, "size": [0.8, 5.2, 10.0], "axis": axis})
    for i, t in enumerate((0.42, 0.62)):
        at, axis = K.along(rim, t)
        prisms.append({"name": f"Edge{k}{i}", "spindle": rim["name"], "kind": "health", "at": at, "size": [0.7, 3.6, 10.0], "axis": axis})

PART = member("AspidFliptip", N, limbs, prisms, membranes,
              premise="The end of the world turtle's flipper: the blade sweeping in to a point.",
              feel="The stroke is widest here.", rear=L, nest=NEST)
