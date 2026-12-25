"""AbyssAnglerFan: the Lantern Maw's tail: a rounded fan of rays in the icon plane, a web between them, and the
sting on the axis as the body's last point.

THE REAL ANIMAL (Melanocetus): a small rounded caudal fin of eight or nine rays; the fish is a poor swimmer that
hangs nearly still and sculls (Pietsch 2009; from memory, not looked up).
THE HYPERSEA'S: the fan is rounded and small beside the maw (the maw is the noun), each half of it three rays and a
web, the turn making the twin; a whip on the axis carries the sting.
"""
from _env import K, member, math

N = 2
prisms, membranes, limbs = [], [], []
scull = {"dir": "tangent", "amp": 1.4, "waves": 0.5, "pow": 1.3}
stem = K.grown("Stem", None, [[0, 0, 1.4], [0, 0, -3.0], [0, 0, -6.0]], girth=(0.8, 0.6), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.4})
whip = K.grown("Whip", "Stem", [[0, 0, -6.0], [0, 0, -12.0], [0, 0, -18.0], [0, 0, -22.0]], girth=(0.5, 0.15), design="whip", step=1.4,
               sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.5, "pow": 1.5})
limbs += [stem, whip]
RAYS = [(10.0, 4.0), (35.0, 9.0), (62.0, 10.5)]      # (angle off the axis toward the outline, degrees; reach)
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    names = []
    for j, (ang, reach) in enumerate(RAYS):
        t = math.radians(ang)
        tip = (2.0 + reach * math.sin(t) * 1.6, -6.0 - reach * math.cos(t) * 1.3)
        mid = (1.5 + 0.55 * (tip[0] - 1.5), -6.0 + 0.55 * (tip[1] + 6.0))
        ray = K.grown(f"Ray{j}_{k}", "Stem", [[0, 0, -2.0], P(1.4, -4.5), P(*mid), P(*tip)], girth=(0.5, 0.15),
                      design="spar" if j == 2 else "vein", step=1.5, sway=dict(scull, phase=0.25 * j))
        limbs.append(ray)
        names.append(ray["name"])
    for j in range(len(names) - 1):
        membranes.append({"name": f"Fan{j}_{k}", "a": names[j], "b": names[j + 1], "across": 3})
    for i, t in enumerate((0.55, 0.85)):
        at, axis = K.along(K.find(limbs, names[2]), t)
        prisms.append({"name": f"Rim{k}{i}", "spindle": names[2], "kind": "health", "at": at, "size": [0.5, 1.2, 2.4], "axis": axis})
    at, axis = K.along(K.find(limbs, names[0]), 0.75)
    prisms.append({"name": f"Inner{k}", "spindle": names[0], "kind": "health", "at": at, "size": [0.5, 1.0, 2.0], "axis": axis})
    at, axis = K.along(K.find(limbs, names[1]), 0.8)
    prisms.append({"name": f"Mid{k}", "spindle": names[1], "kind": "health", "at": at, "size": [0.5, 1.2, 2.4], "axis": axis})
prisms.append(K.sting(whip, -16.8, long=5.0))

PART = member("AbyssAnglerFan", N, limbs, prisms, membranes,
              premise="The Lantern Maw's tail: a small rounded fan of rays, the sting trailing on its axis.",
              feel="A slow scull.", rear=22.0, nest=1.0)
