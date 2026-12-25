"""GiantSquidArm: one reach of a Giant Squid's arm: a thick rope of muscle with suckers down two sides.

THE REAL ANIMAL: a squid's arm is a muscular hydrostat (no bone: muscle against muscle) lined with two rows of
toothed suckers, thick at the root, tapering to a point; eight of them, held close as a bundle in a jet.
THE HYPERSEA'S: a three-strand spar with short barbs, two toothed sucker rows, the cups its plates. The colony strings
two reaches on each arm root of the head: this one, then the tapering tip (parts/giant_squid_armtip.py).
"""
from _env import K, member

N = 2
L = 60.0
prisms = []
curl = {"dir": [0, 1, 0], "amp": 2.6, "waves": 0.7, "pow": 1.0}
rope = K.grown("Rope", None, [[0, 0, 2.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -45.0], [0, 0, -L]], girth=(3.2, 2.6), design="spar", step=2.0,
               barbs={"count": 16, "length": [3.6, 3.0], "angle": 78.0, "sides": 2, "dir": [1, 0, 0], "flutter": 0.1, "from": 0.08, "to": 0.98},
               sway=curl)
rows = []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rows.append(K.grown(f"Row{k}", "Rope", [P(1.0, -1.0), P(2.6, -6.0), P(2.6, -30.0), P(2.3, -L)], girth=(0.4, 0.3), design="frond",
                        step=2.0, sway=dict(curl, phase=0.4)))
    for i in range(6):
        z = -7.0 - i * 9.4
        prisms.append({"name": f"Cup{k}_{i}", "spindle": f"Row{k}", "kind": "health", "at": P(2.6, z), "size": [1.0, 2.2, 3.0], "axis": [0, 0, 1]})

PART = member("GiantSquidArm", N, [rope] + rows, prisms,
              premise="A reach of the Giant Squid's arm: muscle against muscle, suckers down both sides.",
              feel="It coils and holds.", rear=L)
