"""PlesiosaurFliptip: the end of a plesiosaur's flipper: the blade sweeping back to one long point.

THE REAL ANIMAL: a plesiosaur's flipper ended in a narrow tip, the leading edge straight and the trailing edge curving
in to meet it: a high aspect-ratio wing (from memory, not looked up).
THE HYPERSEA'S: the blade (N = 2) starts as wide as the paddle's end and its rims curve in to a point.
"""
from _env import K, member

N = 2
L = 76.0
R = 10.5          # PlesiosaurPaddle's half-chord at its end
NEST = 4.0
prisms, membranes, limbs = [], [], []
beat = {"dir": [0, 1, 0], "amp": 1.8, "waves": 0.5, "pow": 1.6}
spar = K.grown("Spar", None, [[0, 0, 2.6], [0, 0, -25.0], [0, 0, -50.0], [0, 0, -L]], girth=(1.1, 0.3), design="spar", step=3.4, sway=beat)
limbs.append(spar)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ray = K.grown(f"Ray{k}", "Spar", [[0, 0, 0.6], P(0.3 * R, 1.4), P(0.5 * R, 0.4), P(0.42 * R, -L * 0.4), P(0.16 * R, -L * 0.8), P(0, -L)],
                  girth=(0.45, 0.2), design="vein", step=3.4, sway=dict(beat, phase=0.4))
    rim = K.grown(f"Rim{k}", "Spar", [[0, 0, 2.4], P(R * 0.55, NEST), P(R, NEST - 1.0), P(R * 0.9, -L * 0.3), P(R * 0.5, -L * 0.66), P(0, -L)],
                  girth=(0.45, 0.15), design="vein", step=3.4, sway=dict(beat, phase=0.8))
    limbs += [ray, rim]
    membranes.append({"name": f"Web{k}0", "a": "Spar", "b": f"Ray{k}", "across": 2})
    membranes.append({"name": f"Web{k}1", "a": f"Ray{k}", "b": f"Rim{k}", "across": 2})
    for i, t in enumerate((0.25, 0.45, 0.65)):
        at, axis = K.along(ray, t)
        prisms.append({"name": f"Scale{k}{i}", "spindle": ray["name"], "kind": "health", "at": at, "size": [0.8, 4.2, 9.0], "axis": axis})

PART = member("PlesiosaurFliptip", N, limbs, prisms, membranes,
              premise="The end of a plesiosaur's flipper: the blade sweeping back to a long point.",
              feel="The stroke is widest here.", rear=L, nest=NEST)
