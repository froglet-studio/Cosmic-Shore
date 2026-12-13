"""LunaMothTail: one reach of the luna moth's hindwing tail: a twisted ribbon.

THE REAL ANIMAL: the luna moth's hindwings run out into long tails that twist and spin as it flies; the spinning
tails draw a bat's sonar attack away from the body (Barber, Leavell, Keener, Breinholt, Chadwell, McClure, Hill and
Kawahara 2015, PNAS 112:2812: bats aimed at the tails in about half of attacks, and moths with tails removed were
caught far more often).
THE HYPERSEA'S: deliberately bonkers: each tail is longer than the whole body, three reaches of ribbon; each reach's
vane (N = 2) turns a quarter round the lash along its length, and the colony turns each reach a quarter more, so the
tail is one long twist. Fine plates run down both edges.
"""
import math

from _env import K, member

N = 2
L = 70.0
R = 12.0           # half the ribbon's width at its front
TAPER = 0.85       # its width at its end over its front: the next reach's scale over this one's
TWIST = 90.0       # degrees the ribbon turns about the lash along one reach
prisms, membranes, limbs = [], [], []
spin = {"dir": [1, 0, 0], "amp": 1.6, "waves": 0.6, "pow": 1.3}
lash = K.grown("Lash", None, [[0, 0, 2.6], [0, 0, -20.0], [0, 0, -45.0], [0, 0, -L]], girth=(0.9, 0.7), design="whip", step=1.8, sway=spin)
limbs.append(lash)
for k, a0 in enumerate(K.angles(N, phase=0.0)):
    pts = [[0, 0, 0.6]]
    for i in range(1, 8):
        z = 2.0 - (L + 2.0) * i / 7.0
        u = (2.0 - z) / (L + 2.0)
        r = R * (0.5 if i == 1 else 1.0 - (1.0 - TAPER) * u)
        pts.append(K.polar(r, a0 + math.radians(TWIST * u), z))
    edge = K.grown(f"Edge{k}", "Lash", pts, girth=(0.45, 0.35), design="frond", step=1.8, sway=dict(spin, phase=0.5))
    limbs.append(edge)
    membranes.append({"name": f"Ribbon{k}", "a": "Lash", "b": f"Edge{k}", "across": 2})
    for i, t in enumerate((0.25, 0.42, 0.58, 0.74, 0.9)):
        at, axis = K.along(edge, t)
        prisms.append({"name": f"Bead{k}{i}", "spindle": edge["name"], "kind": "health", "at": at, "size": [0.6, 2.6, 5.0], "axis": axis})

PART = member("LunaMothTail", N, limbs, prisms, membranes,
              premise="A reach of the luna moth's tail: a ribbon that twists as it trails.",
              feel="It spins, and the bat bites the wrong end.", rear=L, nest=2.0)
