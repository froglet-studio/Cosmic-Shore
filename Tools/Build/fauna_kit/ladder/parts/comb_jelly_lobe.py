"""CombJellyLobe: one of the comb jelly's two great oral lobes: a broad rounded paddle reaching out past the mouth,
its rim fringed, a comb row running down its middle on each side.

THE REAL ANIMAL: lobate ctenophores (Mnemiopsis leidyi, Bolinopsis) carry two large muscular oral lobes that flank
the mouth and reach well beyond it, so the animal looks like a walnut with two cupped hands in front; the four long
(subsagittal) comb rows run out onto them, and the lobes open wide to sweep prey in and fold together to hold it
(from memory, not looked up: Mayer 1912, Ctenophores of the Atlantic Coast of North America; Colin et al. 2010,
PNAS 107:17223, on the lobes' feeding current).
THE HYPERSEA'S: exaggerated: each lobe nearly as long as the body and as broad. The crystal sits at the lobe's free
edge (it leads, as the mouth end does) and the paddle runs back to the body; a member is the same twice round its
own axis, so the paddle is flat, spread both ways from a midrib, the rim fringed with short cilia.
"""
from _env import K, member

N = 2
L = 38.0
prisms, membranes, limbs = [], [], []
fold = {"dir": [0, 1, 0], "amp": 1.8, "waves": 0.5}
keel = K.grown("Keel", None, [[0, 0, 1.6], [0, 0, -8.0], [0, 0, -20.0], [0, 0, -L + 2.0]], girth=(0.8, 0.5), design="rib", step=2.2,
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.4})
limbs.append(keel)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    mid = K.grown(f"Mid{k}", "Keel", [P(0.8, -1.0), P(6.0, -8.0), P(8.5, -18.0), P(7.5, -28.0), P(3.0, -L + 2.0)], girth=(0.4, 0.25),
                  design="vein", step=2.2, sway=dict(fold, phase=0.2))
    rim = K.grown(f"Rim{k}", "Keel", [P(0.8, -0.6), P(9.0, -2.4), P(15.0, -8.0), P(17.0, -17.0), P(15.5, -26.0), P(10.0, -33.5), P(3.0, -L)],
                  girth=(0.5, 0.22), design="frond", step=2.2,
                  barbs={"count": 18, "length": [2.0, 3.6], "angle": 75.0, "sides": 2, "flutter": 0.35, "from": 0.08, "to": 0.92},
                  sway=fold)
    limbs += [mid, rim]
    membranes.append({"name": f"Inner{k}", "a": "Keel", "b": f"Mid{k}", "across": 3})
    membranes.append({"name": f"Outer{k}", "a": f"Mid{k}", "b": f"Rim{k}", "across": 3})
    for i, t in enumerate((0.22, 0.38, 0.54, 0.7, 0.86)):
        at, axis = K.along(rim, t)
        prisms.append({"name": f"Rim{k}_{i}", "spindle": f"Rim{k}", "kind": "health", "at": at, "size": [0.8, 3.0, 4.2], "axis": axis})
    for i, t in enumerate((0.45, 0.75)):
        at, axis = K.along(mid, t)
        prisms.append({"name": f"Mid{k}_{i}", "spindle": f"Mid{k}", "kind": "health", "at": at, "size": [0.8, 2.4, 4.0], "axis": axis})

PART = member("CombJellyLobe", N, limbs, prisms, membranes,
              premise="One of the comb jelly's two great oral lobes: a broad paddle reaching out past the mouth.",
              feel="The lobes open wide, then fold together round what they caught.", rear=L)
