"""LionsmaneTent: one reach of a lion's mane tentacle cluster: three fine stinging lines that trail far behind.

THE REAL ANIMAL: Cyanea capillata carries eight clusters of fine tentacles under the bell margin, each cluster of
many tentacles (from memory, not looked up: some 70 to 150 a cluster), which can stretch out to tens of metres
behind the largest bells and are armed along their length with stinging cells (nematocysts).
THE HYPERSEA'S: a reach is three lines wound loosely round each other (N = 3), side lines of barbs for the stinging
threads, a few knots of plates, and a sting at the end of each line: every reach can be a cluster's end, since the
cluster shortens from its tip. The colony strings three reaches into a cluster and hangs eight clusters off the rim.
"""
from _env import K, member

N = 3
L = 140.0
prisms, limbs = [], []
drift = {"dir": "tangent", "amp": 4.0, "waves": 1.0, "pow": 1.0}
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
    line = K.grown(f"Line{k}", None, [P(0.8, 2.0), P(4.0, -18.0, 0.4), P(8.0, -52.0, 0.9), P(9.0, -88.0, 1.4), P(6.0, -118.0, 1.9), P(1.4, -L, 2.3)],
                   girth=(0.4, 0.16), design="whip", step=3.0,
                   barbs={"count": 30, "length": [5.0, 2.4], "angle": 60.0, "sides": 2, "flutter": 0.3, "from": 0.04, "to": 0.96},
                   sway=dict(drift, phase=0.15 * k))
    limbs.append(line)
    for i, t in enumerate((0.22, 0.5, 0.78)):
        at, axis = K.along(line, t)
        prisms.append({"name": f"Knot{k}_{i}", "spindle": f"Line{k}", "kind": "health", "at": at, "size": [0.8, 0.8, 3.0], "axis": axis})
    end = line["path"][-1]
    prisms.append({"name": f"Sting{k}", "spindle": f"Line{k}", "kind": "danger", "role": "stinger", "at": [end[0], end[1], end[2] - 2.4],
                   "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

PART = member("LionsmaneTent", N, limbs, prisms,
              premise="A reach of the lion's mane's tentacle curtain: three fine stinging lines trailing far behind.",
              feel="A long drifting curtain that stings.", rear=L)
