"""SunfishFintip: the end of one of the Moon Mola's tall fins: the blade narrowing to a rounded point.

THE REAL ANIMAL (Mola mola): the dorsal and anal fins end in a blunt point, the leading edge longer and curving back
over the trailing (from memory, not looked up).
THE HYPERSEA'S: with no up the tip is the same both sides, a lens closing on its own keel; plates on its edges draw
the end of the outline.
"""
from _env import K, member

N = 2
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 1.6], [0, 0, -5.0], [0, 0, -10.0]], girth=(0.5, 0.3), design="rib", step=1.8,
               sway={"dir": [1, 0, 0], "amp": 1.4, "waves": 0.3})
flap = {"dir": [1, 0, 0], "amp": 2.6, "waves": 0.4, "pow": 1.4}
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    edge = K.grown(f"Edge{k}", "Keel", [P(1.0, 1.4), P(5.0, 0.4), P(4.9, -3.0), P(3.8, -6.8), P(1.8, -9.6), P(0.0, -11.0)],
                   girth=(0.5, 0.35), design="spar", step=1.3, sway=dict(flap, phase=0.3 * k))
    limbs.append(edge)
    for i, t in enumerate((0.6, 0.84)):
        at, axis = K.along(edge, t)
        prisms.append({"name": f"Edge{k}_{i}", "spindle": f"Edge{k}", "kind": "health", "at": at, "size": [0.6, 2.0, 2.9], "axis": axis})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    limbs.append(K.grown(f"Face{k}", "Keel", [P(1.0, 1.4), P(1.2, -1.0), P(1.0, -5.5), P(0.4, -10.2)],
                         girth=(0.25, 0.15), design="vein", step=1.8, sway=dict(flap, amp=1.4)))
ring = ["Edge0", "Face0", "Edge1", "Face1"]
for i, a in enumerate(ring):
    membranes.append({"name": f"Skin{i}", "a": a, "b": ring[(i + 1) % 4], "across": 3})

PART = member("SunfishFintip", N, [keel] + limbs, prisms, membranes,
              premise="The rounded point of the Moon Mola's tall fin.",
              feel="The tip of a slow wing.", rear=11.0, nest=1.4)
