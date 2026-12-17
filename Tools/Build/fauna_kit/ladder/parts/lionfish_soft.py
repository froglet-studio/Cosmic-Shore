"""LionfishSoft: a rear band of the lionfish's trunk with the soft dorsal and anal fins: a venom spine leading a
rounded, fully webbed fin of soft rays.

THE REAL ANIMAL: behind its 13 dorsal spines Pterois volitans carries a soft dorsal fin of 10 to 11 rays, and below,
an anal fin of 3 venomous spines and 6 to 7 soft rays; both are rounded, webbed to the tips and spotted (Schultz 1986,
Copeia 1986:843, from memory, not looked up). A child draws: the rounded flap in front of the tail.
THE HYPERSEA'S: with no up, the soft dorsal and the anal fin are the same fin twice (N = 2). Each is one short venom
spine (a danger tip) and four soft rays raked hard back, webbed over their whole length, so the crown of needles
ends in a pair of rounded sails before the tail.
"""
import math
from _env import K, member, staves, skin

N = 2
prisms, membranes, fins = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -5.0], [0, 0, -12.0], [0, 0, -18.0]], girth=(0.9, 0.7), design="core", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 2.4), (11.0, 1.4), (16.6, -3.0), (17.0, -10.0), (16.0, -18.0)], [0.62, 0.86]),
    (90.0, [(1.0, 2.4), (7.0, 1.4), (9.6, -3.0), (9.8, -10.0), (9.2, -18.0)], [0.7]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.7, 3.2, 4.4), step=2.0)
skin(N, SHAPES, membranes, across=3)
flap = {"dir": [1, 0, 0], "amp": 2.4, "waves": 0.45, "pow": 1.4}
RAYS = [(0.22, 22.0, 36.0), (0.42, 36.0, 44.0), (0.62, 48.0, 44.0), (0.8, 60.0, 38.0), (0.96, 70.0, 30.0)]     # (t on the crest, rake from upright in degrees, reach): the spine first, then four soft rays
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    crest = K.find(wall, f"Stave0_{k}")
    names = []
    for i, (t, rake, L) in enumerate(RAYS):
        r0, z0 = K.rz(K.along(crest, t)[0])
        th = math.radians(rake)
        pts = [P(r0, z0)] + [P(r0 + s * L * math.cos(th), z0 - s * L * math.sin(th) - 0.1 * s * s * L) for s in (0.35, 0.7, 1.0)]
        ray = K.grown(f"Soft{k}_{i}", crest["name"], pts, girth=(0.42 if i == 0 else 0.3, 0.1), design="whip" if i == 0 else "vein", step=1.8,
                      sway=dict(flap, phase=0.1 * i))
        fins.append(ray)
        names.append(ray["name"])
        at, axis = K.along(ray, 0.95 if i == 0 else (0.24 if i % 2 else 0.4))
        if i == 0:
            prisms.append({"name": f"Venom{k}", "spindle": ray["name"], "kind": "danger", "at": at, "size": [0.5, 0.5, 4.2], "axis": axis})
        else:
            prisms.append({"name": f"Spot{k}_{i}", "spindle": ray["name"], "kind": "health", "at": at, "size": [0.6, 1.6, 2.8], "axis": axis})
    for i in range(len(names) - 1):
        membranes.append({"name": f"Sail{k}_{i}", "a": names[i], "b": names[i + 1], "across": 3})

PART = member("LionfishSoft", N, [keel] + wall + fins, prisms, membranes,
              premise="A rear band of the lionfish: a venom spine leading the rounded soft fins, above and below alike.",
              feel="A soft rippling sail.", rear=18.0, nest=4.4)
