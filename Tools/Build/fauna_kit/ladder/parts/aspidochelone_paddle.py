"""AspidPaddle: one reach of the world turtle's flipper: a flat blade, a thick leading edge, a thin trailing edge.

THE REAL ANIMAL: a sea turtle's front flipper is a hand of long fused finger bones in one stiff blade, the leading
edge thick and rounded, the trailing edge thin, scaled; it is a hydrofoil, and the turtle flies with it (from
memory, not looked up). The hind flippers are short rudders.
THE HYPERSEA'S: a reach of a blade (N = 2: the two halves reach forward and back across the chord): a spar down the
middle, a ray and a rim each side, webbed and scaled, narrowing by TAPER along itself so a chain of reaches, each
TAPER the one before, runs on as one smooth scythe.
"""
from _env import K, member

N = 2
L = 80.0
R = 30.0
TAPER = 0.82
NEST = 4.0
prisms, membranes, limbs = [], [], []
beat = {"dir": [0, 1, 0], "amp": 1.0, "waves": 0.5, "pow": 1.4}
spar = K.grown("Spar", None, [[0, 0, 2.6], [0, 0, -20.0], [0, 0, -45.0], [0, 0, -L]], girth=(1.6, 1.2), design="spar", step=3.0, sway=beat)
limbs.append(spar)
w = lambda z: R * (1.0 + (1.0 - TAPER) * z / L)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ray = K.grown(f"Ray{k}", "Spar", [[0, 0, 0.6], P(0.3 * R, 1.6), P(0.5 * R, 1.0), P(0.5 * w(-L * 0.5), -L * 0.5), P(0.5 * w(-L), -L)],
                  girth=(0.6, 0.45), design="vein", step=3.0, sway=dict(beat, phase=0.3))
    rim = K.grown(f"Rim{k}", "Spar", [[0, 0, 2.4], P(R * 0.55, NEST), P(R, NEST), P(w(-L * 0.5), -L * 0.5), P(w(-L), -L)], girth=(0.5, 0.35),
                  design="vein", step=3.0, sway=dict(beat, phase=0.7))
    limbs += [ray, rim]
    membranes.append({"name": f"Web{k}0", "a": "Spar", "b": f"Ray{k}", "across": 2})
    membranes.append({"name": f"Web{k}1", "a": f"Ray{k}", "b": f"Rim{k}", "across": 2})
    for i, t in enumerate((0.3, 0.5, 0.7, 0.9)):
        at, axis = K.along(ray, t)
        prisms.append({"name": f"Scale{k}{i}", "spindle": ray["name"], "kind": "health", "at": at, "size": [0.9, 6.5, 10.0], "axis": axis})
    for i, t in enumerate((0.45, 0.75)):
        at, axis = K.along(rim, t)
        prisms.append({"name": f"Edge{k}{i}", "spindle": rim["name"], "kind": "health", "at": at, "size": [0.8, 4.6, 10.0], "axis": axis})

PART = member("AspidPaddle", N, limbs, prisms, membranes,
              premise="A reach of the world turtle's flipper: a flat scaled blade that flies through the water.",
              feel="A slow, enormous stroke.", rear=L, nest=NEST)
