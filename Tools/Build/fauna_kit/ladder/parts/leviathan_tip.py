"""LeviathanTip: the end of a wing spar: the vane narrowing from the panel ahead's width to one point.

THE REAL ANIMAL: a manta's wingtips are pointed and swept back; the chord runs down to nothing at the tip (a child
draws the diamond's side corners as points).
THE HYPERSEA'S: every spar of the wing ends in one of these, so the leading edge, the trailing edge and the spars
between them all close on the tip together: the vane (N = 2) starts as wide as the last panel's end and its rims
curve in to a point, the radials converging on it.
"""
from _env import K, member

N = 2
L = 180.0
R = 22.0
NEST = 4.0
prisms, membranes, limbs = [], [], []
flap = {"dir": [0, 1, 0], "amp": 2.0, "waves": 0.5, "pow": 1.6}
spar = K.grown("Spar", None, [[0, 0, 2.6], [0, 0, -30.0], [0, 0, -70.0], [0, 0, -L]], girth=(1.1, 0.3), design="spar", step=4.5, section=2, sway=flap)
limbs.append(spar)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ray = K.grown(f"Ray{k}", "Spar", [[0, 0, 0.6], P(0.3 * R, 1.6), P(0.45 * R, 0.6), P(0.36 * R, -L * 0.4), P(0.16 * R, -L * 0.78), P(0, -L)],
                  girth=(0.5, 0.2), design="vein", step=4.5, sway=dict(flap, phase=0.4))
    rim = K.grown(f"Rim{k}", "Spar", [[0, 0, 2.4], P(R * 0.55, NEST), P(R, NEST), P(R * 0.8, -L * 0.3), P(R * 0.45, -L * 0.65), P(0, -L)],
                  girth=(0.4, 0.15), design="vein", step=4.5, sway=dict(flap, phase=0.8))
    limbs += [ray, rim]
    membranes.append({"name": f"Web{k}0", "a": "Spar", "b": f"Ray{k}", "across": 2})
    membranes.append({"name": f"Web{k}1", "a": f"Ray{k}", "b": f"Rim{k}", "across": 2})
    for i, t in enumerate((0.3, 0.45, 0.6, 0.75)):
        at, axis = K.along(ray, t)
        prisms.append({"name": f"Scale{k}{i}", "spindle": ray["name"], "kind": "health", "at": at, "size": [0.6, 3.6, 8.0], "axis": axis})
    for i, t in enumerate((0.42, 0.58, 0.74)):
        at, axis = K.along(rim, t)
        prisms.append({"name": f"Edge{k}{i}", "spindle": rim["name"], "kind": "health", "at": at, "size": [0.5, 2.4, 7.0], "axis": axis})

PART = member("LeviathanTip", N, limbs, prisms, membranes,
              premise="The end of a leviathan wing spar: the vane narrowing to one swept point.",
              feel="The beat is widest here.", rear=L, nest=NEST)
