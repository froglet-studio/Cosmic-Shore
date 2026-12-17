"""LionfishFan: the lionfish's shoulder band with its two huge feathery pectoral fans.

THE REAL ANIMAL: Pterois volitans' pectoral fins are enormous, reaching back past the anal fin, their rays long and
free at the tips like feathers; it hunts by spreading them wide and herding small fish into a corner, then strikes
(Albins and Lyons 2012, Mar. Ecol. Prog. Ser. 448:1; Morris 2009). A child draws: two big frilly fans like wings.
THE HYPERSEA'S: N = 2 gives the two fans, spread flat across the narrow flanks like wings (exaggerated: each fan is
three and a half times the trunk's depth and sweeps through 75 degrees). Five rays a fan, each a feathered spar with
fine barbs, joined by membrane over their inner two thirds; the tips run free. The fan is cupped a little forward,
the corral it herds prey into.
"""
import math
from _env import K, member, staves, skin

N = 2
prisms, membranes, rays = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -5.0], [0, 0, -12.0], [0, 0, -18.0]], girth=(0.9, 0.7), design="core", step=2.4,
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 2.4), (11.0, 1.4), (16.6, -3.0), (17.0, -10.0), (16.0, -18.0)], [0.75]),        # the deep side
    (90.0, [(1.0, 2.4), (7.0, 1.4), (9.6, -3.0), (9.8, -10.0), (9.2, -18.0)], [0.88]),          # the flank the fan springs from
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.7, 3.2, 4.4), step=2.0)
skin(N, SHAPES, membranes, across=3, every=2)
RAYS = 5
SWEEP = (18.0, 98.0)       # degrees back from straight out: the first ray, the last (chosen)
REACH = [62.0, 76.0, 84.0, 84.0, 76.0]
CUP = 9.0                  # degrees the fan's rays turn about the axis, first to last: a shallow cup (chosen)
row = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.45, "pow": 1.5}
for k, a in enumerate(K.angles(N, phase=180.0)):
    flank = K.find(wall, f"Stave1_{k}")
    r0, z0 = K.rz(K.along(flank, 0.3)[0])
    names = []
    for i in range(RAYS):
        u = i / (RAYS - 1)
        th = math.radians(SWEEP[0] + (SWEEP[1] - SWEEP[0]) * u)
        ai = a + math.radians(CUP * (u - 0.5))
        L = REACH[i]
        P = lambda t, L=L, th=th, ai=ai: K.polar(r0 + t * L * math.cos(th), ai, z0 - t * L * math.sin(th) - 0.08 * t * t * L)
        ray = K.grown(f"Ray{k}_{i}", flank["name"], [K.polar(r0, a, z0), P(0.25), P(0.48), P(0.66)], girth=(0.5, 0.3), design="vein", step=3.6,
                      sway=dict(row, phase=0.12 * i))
        tip = K.grown(f"Plume{k}_{i}", ray["name"], [P(0.66), P(0.84), P(1.0)], girth=(0.3, 0.1), design="vein", step=3.4,
                      barbs={"count": 4, "length": [2.0, 4.5], "angle": 55.0, "sides": 2, "from": 0.1, "to": 0.95, "flutter": 0.2},
                      sway=dict(row, amp=2.0, phase=0.12 * i + 0.3))
        rays += [ray, tip]
        names.append(ray["name"])
        at, axis = K.along(ray, 0.55 if i % 2 else 0.85)
        prisms.append({"name": f"Spot{k}_{i}", "spindle": ray["name"], "kind": "health", "at": at, "size": [0.6, 1.6, 3.0], "axis": axis})
    for i in range(RAYS - 1):
        membranes.append({"name": f"Fan{k}_{i}", "a": names[i], "b": names[i + 1], "across": 2})

PART = member("LionfishFan", N, [keel] + wall + rays, prisms, membranes,
              premise="The lionfish's shoulder and its two huge feathery fans, spread like wings to corral its prey.",
              feel="Two slow fans opening.", rear=18.0, nest=4.4)
