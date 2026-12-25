"""GreatMedusaStalk: a stretch of the Great Medusa's manubrium: the stalk that hangs from under the bell's summit and
carries the mouth and the four oral arms at its end.

THE REAL ANIMAL: under a scyphozoan bell a short tube, the manubrium, hangs from the stomach; at its end the mouth
opens into four oral arms (from memory, not looked up: Arai 1997, A Functional Biology of Scyphozoa).
THE HYPERSEA'S: a core with four flanged pillars (N = 4) skinned to it, a column under the vault; the colony hangs
three of them on the axis, the oral arms from the last.
"""
from _env import K, member

N = 4
L = 22.0
prisms, membranes, limbs = [], [], []
core = K.grown("Core", None, [[0, 0, 2.4], [0, 0, -6.0], [0, 0, -14.0], [0, 0, -L]], girth=(1.4, 1.1), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.4})
for k, a in enumerate(K.angles(N, phase=45.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    fl = K.grown(f"Flange{k}", "Core", [P(0.8, -0.6), P(4.6, -4.0), P(5.6, -11.0), P(4.6, -18.0), P(1.2, -L + 0.4)],
                 girth=(0.5, 0.4), design="rib", step=2.0, sway={"dir": "radial", "amp": 0.6, "waves": 0.5})
    limbs.append(fl)
    membranes.append({"name": f"Column{k}", "a": "Core", "b": f"Flange{k}", "across": 3})
    for i, t in enumerate((0.38, 0.66)):
        at, axis = K.along(fl, t)
        prisms.append({"name": f"Flange{k}_{i}", "spindle": f"Flange{k}", "kind": "health", "at": at, "size": [0.8, 2.6, 4.4], "axis": axis})

PART = member("GreatMedusaStalk", N, [core] + limbs, prisms, membranes,
              premise="The Great Medusa's manubrium: a flanged column hanging under the vault, the oral arms at its end.",
              feel="It sways under the bell.", rear=L, nest=1.0)
