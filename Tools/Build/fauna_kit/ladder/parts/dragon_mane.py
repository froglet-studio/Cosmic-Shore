"""DragonMane: the dragon's mane: a collar of long flowing locks behind the skull, every lock a frilled lace.

THE REAL ANIMAL: none (deliberately bonkers). A child draws a lung's mane as a shaggy flame of hair round the neck.
THE HYPERSEA'S: a short collar of staves round a keel, and six locks (N = 6) streaming back and out from it, pairs
of lace with a veil between: it reads the same from every side.
"""
from _env import K, member, staves

N = 6
prisms, membranes, locks = [], [], []
toss = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.8, "pow": 1.2}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -8.0], [0, 0, -18.0], [0, 0, -26.0]], girth=(0.8, 0.6), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
COLLAR = [(1.0, 2.4), (11.0, 1.0), (16.0, -6.0), (17.0, -16.0), (16.0, -26.0)]
wall = staves(N, "Keel", [(0.0, COLLAR, [0.55])], prisms, plate=(0.8, 3.6, 4.6), step=2.4, sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    st = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(st, 0.3)[0])
    lock = K.grown(f"Lock{k}", st["name"], [P(r0, z0), P(r0 + 10.0, z0 - 4.0), P(r0 + 20.0, z0 - 14.0), P(r0 + 24.0, z0 - 28.0), P(r0 + 22.0, z0 - 40.0)],
                   girth=(0.6, 0.15), design="frill", step=2.2, sway=toss)
    r2, z2 = K.rz(K.along(st, 0.75)[0])
    tress = K.grown(f"Tress{k}", st["name"], [P(r2, z2), P(r2 + 5.0, z2 - 4.0), P(r0 + 13.0, z0 - 28.0), P(r0 + 22.0, z0 - 40.0)],
                    girth=(0.4, 0.12), design="vein", step=2.2, sway=dict(toss, phase=0.5))
    locks += [lock, tress]
    membranes.append({"name": f"Veil{k}", "a": f"Lock{k}", "b": f"Tress{k}", "across": 3})
    at, axis = K.along(lock, 0.62)
    prisms.append({"name": f"Curl{k}", "spindle": f"Lock{k}", "kind": "health", "at": at, "size": [0.6, 2.4, 3.6], "axis": axis})

PART = member("DragonMane", N, [keel] + wall + locks, prisms, membranes,
              premise="The dragon's mane: a collar of long flowing locks, the same from every side.",
              feel="It streams and tosses.", rear=26.0, nest=4.0)
