"""CombJellyApex: the comb jelly's aboral sense organ: a small glass dome over a statolith, two polar fields spread
on either side, where the eight comb rows begin.

THE REAL ANIMAL: at a ctenophore's aboral pole sits the apical organ, a statocyst: a statolith of calcareous
granules balanced on four tufts of cilia (balancers) under a transparent dome, each balancer feeding two comb rows
through ciliated grooves; the two polar fields lie along the pharyngeal plane (from memory, not looked up: Tamm
2014, Invertebrate Biology 133:1; Hyman 1940, The Invertebrates I). It is how the animal knows which way gravity
pulls, and it paces the beat of the rows.
THE HYPERSEA'S: the crystal faces out of the pole (its +z is the body's outward normal there); four ribs close a
dome round the statolith prism behind it, and two polar fields spread out flat along the surface (N = 2).
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, limbs = [], [], []
keel = K.grown("Stem", None, [[0, 0, 1.0], [0, 0, -3.0], [0, 0, -7.0], [0, 0, -11.0]], girth=(0.6, 0.45), design="core", step=1.8,
               sway={"dir": [1, 0, 0], "amp": 0.2, "waves": 0.3})
limbs.append(keel)
prisms.append({"name": "Statolith", "spindle": "Stem", "kind": "health", "at": [0, 0, -7.5], "size": [2.2, 2.2, 2.2], "axis": [0, 0, 1]})
DOME = [(0.6, 0.4), (3.4, -1.4), (5.0, -4.6), (5.2, -8.4), (4.2, -11.0)]
SHAPES = [(0.0, DOME, []), (90.0, DOME, [])]
limbs += staves(N, "Stem", SHAPES, prisms, design="rib", girth=(0.26, 0.16), sway={"dir": "radial", "amp": 0.3, "waves": 0.3}, step=2.0,
                prefix="Dome")
skin(N, SHAPES, membranes, across=2, prefix="Dome", name="Glass")
for k, a in enumerate(K.angles(N, phase=45.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    field = K.grown(f"Field{k}", "Stem", [P(0.6, -9.5), P(6.0, -10.0), P(11.0, -11.2), P(15.0, -13.0)], girth=(0.4, 0.2), design="frond",
                    step=2.0, barbs={"count": 10, "length": [1.2, 2.4], "angle": 80.0, "sides": 2, "flutter": 0.3, "from": 0.2, "to": 0.95},
                    sway={"dir": "radial", "amp": 0.6, "waves": 0.4, "phase": 0.5 * k})
    limbs.append(field)
    for i, t in enumerate((0.55, 0.85)):
        at, axis = K.along(field, t)
        prisms.append({"name": f"Field{k}_{i}", "spindle": f"Field{k}", "kind": "health", "at": at, "size": [0.8, 2.0, 3.0], "axis": axis})

PART = member("CombJellyApex", N, limbs, prisms, membranes,
              premise="The comb jelly's apical organ: a statolith under a glass dome, the pacemaker of its eight rows.",
              feel="Still at the pole while the rows beat round it.", rear=11.0)
