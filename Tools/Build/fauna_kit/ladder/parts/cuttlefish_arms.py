"""CuttlefishArms: four of the Lantern Cuttle's eight arms: short, thick, tapering ropes, suckers down their inner
faces. The colony sets two of these crowns a quarter turn apart, so the eight arms ring the mouth.

THE REAL ANIMAL (Sepia): eight short arms, each about a third the mantle's length, with four rows of suckers, held in
a bunch ahead of the head and lifted or splayed in display (the arm count and the suckers are the textbook animal).
THE HYPERSEA'S: each arm leaves the ring flaring out, then the eight close to a point together, so the crown is a
thick cone held ahead of the mouth, as a cuttlefish holds its arms; the suckers are a toothed ribbon down each arm's inside, its cups the plates.
"""
from _env import K, member

N = 4
L = 62.0
prisms, limbs = [], []
curl = {"dir": "radial", "amp": 2.2, "waves": 0.7, "pow": 1.2}
core = K.grown("Ring", None, [[0, 0, 0.0], [0, 0, -4.0], [0, 0, -8.0]], girth=(1.2, 1.0), design="core", step=3.0,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.2})
limbs.append(core)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    arm = K.grown(f"Arm{k}", "Ring", [P(0.8, -3.0), P(9.0, -9.0), P(14.5, -20.0), P(13.0, -36.0), P(8.5, -50.0), P(3.5, -L)],
                  girth=(5.6, 0.8), design="spar", step=2.4, sway=dict(curl, phase=0.25 * k))
    row = K.grown(f"Row{k}", f"Arm{k}", [P(9.0, -9.0), P(12.0, -20.0), P(10.5, -36.0), P(6.5, -50.0)],
                  girth=(0.5, 0.3), design="frond", step=2.6, sway=dict(curl, phase=0.25 * k + 0.2))
    limbs += [arm, row]
    for i, t in enumerate((0.3, 0.6, 0.85)):
        at, axis = K.along(arm, t)
        prisms.append({"name": f"Cup{k}_{i}", "spindle": f"Arm{k}", "kind": "health", "at": at, "size": [1.4, 2.6, 3.6], "axis": axis})

PART = member("CuttlefishArms", N, limbs, prisms,
              premise="Four of the Lantern Cuttle's eight arms: thick tapering ropes that curl in at the tips.",
              feel="They splay, and gather.", rear=8.0)
