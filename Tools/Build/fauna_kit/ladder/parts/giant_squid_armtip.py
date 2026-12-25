"""GiantSquidArmtip: the last reach of a Giant Squid's arm, tapering to a fine curled point.

THE REAL ANIMAL: a squid's arm narrows to a fine tip, its suckers smaller and closer toward the end.
THE HYPERSEA'S: the rope of parts/giant_squid_arm.py thinned to a whip at its end, the sucker rows running in to it.
"""
from _env import K, member

N = 2
L = 58.0
prisms = []
curl = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.8, "pow": 1.3}
rope = K.grown("Rope", None, [[0, 0, 2.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -45.0], [0, 0, -L]], girth=(2.6, 0.5), design="spar", step=2.0,
               barbs={"count": 12, "length": [3.0, 1.0], "angle": 78.0, "sides": 2, "dir": [1, 0, 0], "flutter": 0.1, "from": 0.08, "to": 0.9},
               sway=curl)
rows = []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rows.append(K.grown(f"Row{k}", "Rope", [P(1.0, -1.0), P(2.2, -6.0), P(1.8, -30.0), P(0.5, -L + 2.0)], girth=(0.3, 0.15), design="frond",
                        step=2.0, sway=dict(curl, phase=0.4)))
    for i in range(4):
        z = -7.0 - i * 10.0
        prisms.append({"name": f"Cup{k}_{i}", "spindle": f"Row{k}", "kind": "health", "at": P(2.2 - 0.3 * i, z), "size": [0.8, 1.8, 2.6], "axis": [0, 0, 1]})

PART = member("GiantSquidArmtip", N, [rope] + rows, prisms,
              premise="The tip of the Giant Squid's arm, tapering to a curled point.",
              feel="It curls.", rear=L)
