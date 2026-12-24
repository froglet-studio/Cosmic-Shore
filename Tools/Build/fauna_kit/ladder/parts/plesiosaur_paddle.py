"""PlesiosaurPaddle: the middle reach of a plesiosaur's flipper: a long flat hydrofoil blade, a thick leading edge and a
thin trailing edge, webbed and scaled.

THE REAL ANIMAL: a plesiosaur's flipper was a long, stiff, pointed wing of many finger bones (hyperphalangy) sealed in
one blade; plesiosaurs flew underwater on all four, like penguins and sea turtles (from memory, not looked up).
THE HYPERSEA'S: a reach of a wing (N = 2: the two halves reach forward and back across the chord): a spar down the
middle, a ray and a rim each side, webbed; it widens a little past its root and narrows to the chord the tip takes up.
"""
from _env import K, member

N = 2
L = 60.0
R0, R1, R2 = 12.0, 12.0, 10.5     # half-chord at the root, the widest, and the end (the tip's root)
NEST = 4.0
prisms, membranes, limbs = [], [], []
beat = {"dir": [0, 1, 0], "amp": 1.2, "waves": 0.5, "pow": 1.4}
spar = K.grown("Spar", None, [[0, 0, 2.6], [0, 0, -20.0], [0, 0, -40.0], [0, 0, -L]], girth=(1.3, 1.0), design="spar", step=3.4, sway=beat)
limbs.append(spar)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ray = K.grown(f"Ray{k}", "Spar", [[0, 0, 0.6], P(0.3 * R0, 1.4), P(0.5 * R0, 0.4), P(0.5 * R1, -L * 0.45), P(0.5 * R2, -L)],
                  girth=(0.5, 0.4), design="vein", step=3.4, sway=dict(beat, phase=0.3))
    rim = K.grown(f"Rim{k}", "Spar", [[0, 0, 2.4], P(R0 * 0.55, NEST), P(R0, NEST - 1.0), P(R1, -L * 0.4), P(R2, -L)], girth=(0.6, 0.4),
                  design="vein", step=3.4, sway=dict(beat, phase=0.7))
    limbs += [ray, rim]
    # the rounded end of the reach, a half-loop from the rim's end round to the spar's (inside the tip once it grows)
    limbs.append(K.grown(f"Cap{k}", f"Rim{k}", [P(R2, -L), P(0.85 * R2, -L - 4.0), P(0.45 * R2, -L - 6.0), P(0.0, -L - 6.5)],
                         girth=(0.5, 0.35), design="vein", step=2.0, sway=dict(beat, phase=0.9)))
    membranes.append({"name": f"Web{k}0", "a": "Spar", "b": f"Ray{k}", "across": 2})
    membranes.append({"name": f"Web{k}1", "a": f"Ray{k}", "b": f"Rim{k}", "across": 2})
    for i, t in enumerate((0.3, 0.55, 0.8)):
        at, axis = K.along(ray, t)
        prisms.append({"name": f"Scale{k}{i}", "spindle": ray["name"], "kind": "health", "at": at, "size": [0.8, 5.0, 9.0], "axis": axis})

PART = member("PlesiosaurPaddle", N, limbs, prisms, membranes,
              premise="The middle reach of a plesiosaur's flipper: a long flat blade it flies with.",
              feel="A slow, enormous downstroke.", rear=L, nest=NEST)
