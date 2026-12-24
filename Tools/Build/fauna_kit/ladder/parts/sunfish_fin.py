"""SunfishFin: a reach of one of the Moon Mola's tall fins: a flat blade, its leading and trailing edges in the icon
plane, a thin skin between them.

THE REAL ANIMAL (Mola mola): the dorsal and anal fins are tall, stiff, lift-making blades, longer than the body is
deep (fin tip to fin tip about 1.4 body lengths in adults: from memory, not looked up), flapped side to side together
(Watanabe and Sato 2008, PLoS ONE 3:e3446).
THE HYPERSEA'S: exaggerated: each fin runs on for two blade reaches and a tip, so tip to tip the Moon Mola is about
twice as tall as it is long. Each reach is a closed lens set facing the body (its front nests in the reach before it),
so the fin reads as one long blade, not a row of plates.
"""
from _env import K, member

N = 2
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 1.6], [0, 0, -5.0], [0, 0, -10.0]], girth=(0.5, 0.4), design="rib", step=1.8,
               sway={"dir": [1, 0, 0], "amp": 1.0, "waves": 0.3})
flap = {"dir": [1, 0, 0], "amp": 2.0, "waves": 0.4, "pow": 1.4}
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    edge = K.grown(f"Edge{k}", "Keel", [P(1.0, 1.4), P(6.0, 0.4), P(6.2, -3.0), P(5.6, -7.0), P(4.9, -10.0)],
                   girth=(0.5, 0.45), design="spar", step=1.3, sway=dict(flap, phase=0.3 * k))
    limbs.append(edge)
    for i, t in enumerate((0.62, 0.9)):
        at, axis = K.along(edge, t)
        prisms.append({"name": f"Edge{k}_{i}", "spindle": f"Edge{k}", "kind": "health", "at": at, "size": [0.6, 2.4, 3.6], "axis": axis})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    limbs.append(K.grown(f"Face{k}", "Keel", [P(1.0, 1.4), P(1.4, -1.0), P(1.3, -6.0), P(1.0, -10.0)],
                         girth=(0.25, 0.2), design="vein", step=1.8, sway=dict(flap, amp=1.2)))
ring = ["Edge0", "Face0", "Edge1", "Face1"]
for i, a in enumerate(ring):
    membranes.append({"name": f"Skin{i}", "a": a, "b": ring[(i + 1) % 4], "across": 3})

PART = member("SunfishFin", N, [keel] + limbs, prisms, membranes,
              premise="A reach of the Moon Mola's tall fin: a flat lift blade, one of a pair that beats together.",
              feel="A long slow sweep.", rear=10.0, nest=1.4)
