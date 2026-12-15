"""DragonLimb: one reach of a dragon's short limb: a scaled rope, ridged down both sides.

THE REAL ANIMAL: none (deliberately bonkers). A lung's limbs are small for its length: a child draws four short
stubby arms paddling along the body.
THE HYPERSEA'S: a three-strand rope with a ridge of barbs down two sides (N = 2) and scale plates; the colony hangs
one or two reaches off a body ring and ends the limb in a claw.
"""
from _env import K, member

N = 2
L = 30.0
prisms = []
paddle = {"dir": [0, 1, 0], "amp": 2.0, "waves": 0.6, "pow": 1.0}
rope = K.grown("Rope", None, [[0, 0, 2.4], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -L]], girth=(6.0, 4.6), design="spar", step=1.6,
               barbs={"count": 10, "length": [5.0, 3.4], "angle": 70.0, "sides": 2, "dir": [1, 0, 0], "flutter": 0.1, "from": 0.1, "to": 0.95},
               sway=paddle)
rows = []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rows.append(K.grown(f"Ridge{k}", "Rope", [P(1.0, -1.0), P(6.4, -6.0), P(6.6, -18.0), P(5.6, -L)], girth=(0.5, 0.3), design="frond",
                        step=1.6, sway=dict(paddle, phase=0.4)))
    for i in range(4):
        prisms.append({"name": f"Scale{k}_{i}", "spindle": f"Ridge{k}", "kind": "health", "at": P(6.4, -6.0 - i * 6.5), "size": [1.0, 3.0, 4.0], "axis": [0, 0, 1]})

PART = member("DragonLimb", N, [rope] + rows, prisms,
              premise="A reach of the dragon's short limb: a scaled rope that paddles.",
              feel="It paddles in turn.", rear=L)
