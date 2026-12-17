"""KrakenArm: one reach of a kraken's arm: a rope of muscle with suckers down two sides.

THE REAL ANIMAL: a squid's arm is a muscular hydrostat (no bone: muscle against muscle) lined with two rows of
toothed suckers, tapering to a point.
THE HYPERSEA'S: the rope is a three-strand spar; the suckers stand in pairs on both sides (no up, so no underside);
each cup is a plate. The colony strings reaches end to end, each smaller than the last.
"""
from _env import K, member

N = 2
L = 76.0
prisms = []
curl = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.8, "pow": 1.0}
rope = K.grown("Rope", None, [[0, 0, 2.6], [0, 0, -18.0], [0, 0, -38.0], [0, 0, -58.0], [0, 0, -L]], girth=(4.4, 3.8), design="spar", step=1.5,
               barbs={"count": 26, "length": [4.6, 3.8], "angle": 78.0, "sides": 2, "dir": [1, 0, 0], "flutter": 0.1, "from": 0.08, "to": 0.98},
               sway=curl)
rows = []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the sucker row: a toothed ribbon down each side of the rope, its cups the plates
    rows.append(K.grown(f"Row{k}", "Rope", [P(1.0, -1.0), P(3.0, -6.0), P(3.2, -30.0), P(3.0, -54.0), P(2.6, -L)], girth=(0.5, 0.3), design="frond",
                        step=1.6, sway=dict(curl, phase=0.4)))
    for i in range(10):
        z = -9.0 - i * 7.0
        prisms.append({"name": f"Cup{k}_{i}", "spindle": f"Row{k}", "kind": "health", "at": P(3.1, z), "size": [1.2, 2.6, 3.4], "axis": [0, 0, 1]})

PART = member("KrakenArm", N, [rope] + rows, prisms,
              premise="A reach of the kraken's arm: muscle against muscle, suckers down both sides.",
              feel="It coils and holds.", rear=L)
