"""BasketStarTip: the last fork of a basket star's arm: two tendrils that coil at their ends, a web between.

THE REAL ANIMAL: the finest branchlets of a basket star (Gorgonocephalus) are a few millimetres thick and coil
like watch springs; at night the animal spreads its arms into a fan against the current and the tips curl round
a copepod that touches them, grip it with hooklets and pass it in toward the disc.
THE HYPERSEA'S: the arm's last dichotomy in one member: a short stem forks into two tendrils that spiral inward,
a web of skin in the fork's crotch (the filtering fan), and where each coil rolls over, the sting that grips.
"""
from _env import K, member, math

N = 2
prisms, membranes, curls = [], [], []
coil = {"dir": [1, 0, 0], "amp": 2.4, "waves": 0.8, "pow": 1.6}
stem = K.grown("Stem", None, [[0, 0, 2.6], [0, 0, -8.0], [0, 0, -16.0]], girth=(3.4, 2.6), design="spar", step=1.6, sway=coil)
CX, CZ = 17.0, -50.0                   # the coil's centre, in the member's own x (out across the fork) and z


def _coil():
    """(r, z) of a coil: out from the stem's end, then a spiral winding inward one and a half turns (a watch spring)."""
    pts = [(0.6, -14.0), (6.0, -22.0), (11.0, -30.0)]
    turns, r0, r1, n = 1.45, 19.0, 3.4, 22
    a0 = math.atan2(-30.0 - CZ, 11.0 - CX)            # where the spiral picks up the lead-in
    for i in range(1, n + 1):
        f = i / n
        ang = a0 - 2 * math.pi * turns * f             # winds the way that rolls the coil back toward the stem
        r = r0 * (r1 / r0) ** f
        pts.append((CX + r * math.cos(ang), CZ + r * math.sin(ang)))
    return pts


COIL = _coil()
LOW = min(range(len(COIL)), key=lambda i: COIL[i][1])  # the coil's lowest point: the body's last
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    c = K.grown(f"Coil{k}", "Stem", [P(r, z) for r, z in COIL], girth=(1.6, 0.4), design="whip", step=1.5,
                barbs={"count": 22, "length": [3.0, 1.0], "angle": 64.0, "sides": 2, "flutter": 0.1, "from": 0.05, "to": 0.8},
                sway=dict(coil, phase=0.3 * k))
    crotch = K.grown(f"Crotch{k}", "Stem", [P(0.6, -14.0), P(3.0, -19.0), P(5.6, -23.0)], girth=(0.3, 0.12), design="vein", step=1.6,
                     sway=dict(coil, phase=0.3 * k))
    curls += [c, crotch]
    for i, t in enumerate((0.1, 0.2, 0.42, 0.58, 0.72)):
        at, axis = K.along(c, t)
        prisms.append({"name": f"Hook{k}_{i}", "spindle": c["name"], "kind": "health", "at": at, "size": [1.2, 2.6, 4.4], "axis": axis})
    # the sting: where the coil rolls over at the body's last point, lying back along the travel axis
    r, z = COIL[LOW]
    prisms.append({"name": f"Sting{k}", "spindle": c["name"], "kind": "danger", "role": "stinger", "at": P(r, z + 0.5), "size": [0.5, 0.5, 7.0], "axis": [0, 0, 1]})
membranes.append({"name": "Web", "a": "Crotch0", "b": "Crotch1", "across": 3})        # the web in the fork's crotch only

PART = member("BasketStarTip", N, [stem] + curls, prisms, membranes,
              premise="The basket star's last fork: two tendrils that coil inward like watch springs, a web in the crotch, a sting where each coil rolls over.",
              feel="It curls round what touches it.", rear=16.0)
