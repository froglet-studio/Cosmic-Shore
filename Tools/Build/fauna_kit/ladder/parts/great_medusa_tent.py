"""GreatMedusaTent: a reach of one of the Great Medusa's sixteen marginal tentacles: two fine stinging lines wound
round each other, trailing far behind the bell.

THE REAL ANIMAL: scyphozoan marginal tentacles hang from the bell margin between the lappets and are armed along
their length with stinging cells (nematocysts); in the largest medusae (Cyanea) they trail many bell-widths behind
(from memory, not looked up: Arai 1997).
THE HYPERSEA'S: a reach is two lines wound one and a half turns round each other (N = 2), side lines of barbs for
the stinging threads, knots of plates, and a sting at the end of each line, since a tentacle shortens from its tip
and every reach can be its end. Three reaches make a tentacle.
"""
from _env import K, member

N = 2
L = 150.0
prisms, limbs = [], []
thread = K.grown("Thread", None, [[0, 0, 2.0], [0, 0, -40.0], [0, 0, -90.0], [0, 0, -L + 4.0]], girth=(0.3, 0.14), design="vein", step=4.0,
                 sway={"dir": [0, 1, 0], "amp": 3.0, "waves": 1.0})
limbs.append(thread)
drift = {"dir": "tangent", "amp": 4.0, "waves": 1.0, "pow": 1.0}
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
    line = K.grown(f"Line{k}", None, [P(0.8, 2.0), P(2.4, -20.0, 0.9), P(3.2, -55.0, 2.2), P(3.2, -92.0, 3.6), P(2.4, -124.0, 4.9), P(0.9, -L, 5.8)],
                   girth=(0.5, 0.2), design="whip", step=3.4,
                   barbs={"count": 26, "length": [5.0, 2.6], "angle": 60.0, "sides": 2, "flutter": 0.3, "from": 0.04, "to": 0.95},
                   sway=dict(drift, phase=0.25 * k))
    limbs.append(line)
    for i, t in enumerate((0.16, 0.34, 0.52, 0.7, 0.86)):
        at, axis = K.along(line, t)
        prisms.append({"name": f"Knot{k}_{i}", "spindle": f"Line{k}", "kind": "health", "at": at, "size": [1.0, 1.0, 3.6], "axis": axis})
    end = line["path"][-1]
    prisms.append({"name": f"Sting{k}", "spindle": f"Line{k}", "kind": "danger", "role": "stinger", "at": [end[0], end[1], end[2] - 2.6],
                   "size": [0.6, 0.6, 6.4], "axis": [0, 0, 1]})

PART = member("GreatMedusaTent", N, limbs, prisms,
              premise="A reach of the Great Medusa's tentacle curtain: two fine stinging lines trailing far behind.",
              feel="A long drifting curtain that stings.", rear=L)
