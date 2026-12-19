"""GreatHammerheadPed: the caudal peduncle: a slim cone from the trunk to the tail, with the small second dorsal and
anal fins as a mirrored pair, and the shark's precaudal pit.

THE REAL ANIMAL: a shark narrows to a slim stock just ahead of the tail; the second dorsal and the anal fin sit there,
small and opposite each other (any shark text).
THE HYPERSEA'S: four staves in a cone, close-plated; the two small fins at right angles to the icon plane, like the
first dorsal.
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, fins = [], [], []
swing = {"dir": [0, 1, 0], "amp": 1.4, "waves": 0.5}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -8.0], [0, 0, -18.0], [0, 0, -28.0]], girth=(0.8, 0.5), design="core", step=1.6, sway=swing)
SHAPES = [(-90.0, [(1.0, 2.2), (8.6, 0.6), (11.6, -5.0), (8.4, -17.0), (4.4, -28.0)], [0.36, 0.56, 0.76, 0.95]),
          (0.0, [(1.0, 2.2), (8.6, 0.6), (11.6, -5.0), (8.4, -17.0), (4.4, -28.0)], [0.36, 0.66]),
          (45.0, [(1.0, 1.4), (8.0, 0.0), (11.0, -6.0), (8.0, -18.0), (4.2, -28.0)], [0.5]),
          (135.0, [(1.0, 1.4), (8.0, 0.0), (11.0, -6.0), (8.0, -18.0), (4.2, -28.0)], [0.5])]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.4, 3.6), sway=swing)
skin(N, SHAPES, membranes, across=3)
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    root = K.find(wall, f"Stave1_{k}")
    r0, z0 = K.rz(K.along(root, 0.3)[0])
    r1, z1 = K.rz(K.along(root, 0.55)[0])
    lead = K.grown(f"Small{k}", root["name"], [P(r0, z0), P(15.0, -7.0), P(19.0, -11.0), P(21.0, -15.0)], girth=(0.4, 0.12), design="spar", step=1.2, sway=swing)
    hind = K.grown(f"SmallHind{k}", root["name"], [P(r1, z1), P(14.0, -13.0), P(21.0, -15.0)], girth=(0.25, 0.1), design="vein", step=1.3, sway=swing)
    fins += [lead, hind]
    membranes.append({"name": f"SmallWeb{k}", "a": f"Small{k}", "b": f"SmallHind{k}", "across": 3})

PART = member("GreatHammerheadPed", N, [keel] + wall + fins, prisms, membranes,
              premise="The hammerhead's tail stock: a slim cone carrying the two small rear fins.",
              feel="A whipping stalk.", rear=28.0, nest=4.2)
