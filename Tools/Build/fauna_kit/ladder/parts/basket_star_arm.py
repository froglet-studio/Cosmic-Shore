"""BasketStarArm: one reach of a basket star's arm, between two forks: a jointed rope ringed with hooklets.

THE REAL ANIMAL: a basket star's (Gorgonocephalus) arm is a column of vertebral ossicles under paired arm plates;
it forks in two again and again (dichotomous branching) and every branch carries girdles of tiny hooks that grip
the plankton it catches when the arms spread into a filtering fan at night.
THE HYPERSEA'S: the column is a three-strand spar; the girdles are barbs all round it; the arm plates stand in pairs
on two fronds down its sides (the fan's plane). The colony strings reaches end to end and forks them: the same reach
at every level of the tree, each level a little finer.
"""
from _env import K, member, math

N = 2
L = 140.0
prisms = []
curl = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.7, "pow": 1.2}
column = K.grown("Column", None, [[0, 0, 2.6], [0, 0, -34.0], [0, 0, -68.0], [0, 0, -104.0], [0, 0, -L]], girth=(4.2, 3.4), design="spar", step=1.6,
                 barbs={"count": 34, "length": [5.2, 3.6], "angle": 70.0, "sides": 4, "flutter": 0.12, "from": 0.06, "to": 0.97},
                 sway=curl)
rows = []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the arm plates: a toothed ribbon down each side of the column, its plates paired across it
    rows.append(K.grown(f"Plates{k}", "Column", [P(1.0, -1.0), P(4.6, -7.0), P(5.2, -50.0), P(5.0, -98.0), P(4.2, -L + 2.0)], girth=(0.5, 0.3),
                        design="frond", step=1.7, sway=dict(curl, phase=0.4)))
    for i in range(7):
        z = -12.0 - i * 19.0
        prisms.append({"name": f"Plate{k}_{i}", "spindle": f"Plates{k}", "kind": "health", "at": P(5.1, z), "size": [1.4, 3.0, 5.6], "axis": [0, 0, 1]})

# a pair of branchlets near the reach's end, one each side, each coiling one turn: the fork pattern at its finest
# scale, so EVERY end of the tree curls (exaggerated: a real arm's branchlets are this fine only at its tips)


def _branchlet(sign_a):
    pts = [(1.0, -102.0), (9.0, -110.0), (18.0, -118.0)]
    cx, cz, n = 22.0, -108.0, 16
    a0 = math.atan2(-118.0 - cz, 18.0 - cx)
    for i in range(1, n + 1):
        f = i / n
        ang = a0 + 2 * math.pi * 1.2 * f
        r = 10.8 * (2.6 / 10.8) ** f
        pts.append((cx + r * math.cos(ang), cz + r * math.sin(ang)))
    return pts


twigs = []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    tw = K.grown(f"Branchlet{k}", "Column", [P(r, z) for r, z in _branchlet(k)], girth=(0.9, 0.3), design="whip", step=1.6,
                 sway=dict(curl, phase=0.5 + 0.2 * k))
    twigs.append(tw)
    at, axis = K.along(tw, 0.3)
    prisms.append({"name": f"Hooklet{k}", "spindle": tw["name"], "kind": "health", "at": at, "size": [1.0, 2.0, 3.4], "axis": axis})

PART = member("BasketStarArm", N, [column] + rows + twigs, prisms,
              premise="A reach of the basket star's arm: a jointed column ringed with hooklets, plates paired down its sides; it forks at its end.",
              feel="It spreads, and grips.", rear=L)
