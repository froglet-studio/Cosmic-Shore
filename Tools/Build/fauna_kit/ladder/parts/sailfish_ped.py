"""SailfishPed: the tail stock: a slim cone of tendon from the trunk down to the crescent, with the twin keels.

THE REAL ANIMAL: a billfish's caudal peduncle is narrow and stiff, with two fleshy keels along its sides that cut the
water as the tail sweeps (the tuna and billfish plan: Lindsey 1978, in Fish Physiology vol. 7). It carries the beat.
THE HYPERSEA'S: four staves in a narrowing cone, and the twin keels as two low blades flat across the beat.
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, keels = [], [], []
swing = {"dir": [1, 0, 0], "amp": 1.4, "waves": 0.5}
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -8.0], [0, 0, -18.0], [0, 0, -26.0]], girth=(0.7, 0.5), design="core", step=1.8, sway=swing)
SHAPES = [
    (0.0, [(1.0, 2.4), (8.0, 0.6), (10.0, -4.0), (6.0, -16.0), (3.4, -26.0)], [0.45, 0.7]),
    (90.0, [(1.0, 2.4), (5.0, 0.6), (6.4, -4.0), (4.0, -16.0), (2.6, -26.0)], [0.5]),
    (45.0, [(1.0, 2.0), (6.6, 0.4), (8.4, -4.0), (5.0, -16.0), (3.0, -26.0)], [0.4, 0.75]),
    (135.0, [(1.0, 2.0), (6.6, 0.4), (8.4, -4.0), (5.0, -16.0), (3.0, -26.0)], [0.4, 0.75]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.2, 3.4), design="rib", step=1.8, sway=swing)
skin(N, SHAPES, membranes, across=2)
for k, a in enumerate(K.angles(N, phase=180.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    flank = K.find(wall, f"Stave1_{k}")
    r0, z0 = K.rz(K.along(flank, 0.55)[0])
    keels.append(K.grown(f"Fin{k}", flank["name"], [P(r0, z0), P(r0 + 3.4, z0 - 6.0), P(3.6, -24.0)], girth=(0.3, 0.1), design="frond", step=2.0,
                         sway=dict(swing, amp=0.8)))

PART = member("SailfishPed", N, [keel] + wall + keels, prisms, membranes,
              premise="The sailfish's tail stock: a slim stiff cone with a keel on each flank, carrying the beat.",
              feel="A taut cord.", rear=26.0, nest=4.6)
