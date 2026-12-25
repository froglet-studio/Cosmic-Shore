"""OctopusBeak: the veil octopus's beak at the centre of its arms: two hooked mandibles round a venom point.

THE REAL ANIMAL: an octopus's mouth, at the hub of the arms, holds a hard beak of two mandibles, and its saliva
carries venom (tetrodotoxin in the blue-ringed octopuses; from memory, not looked up: Fry et al. 2009, Toxicon
54:1007, on cephalopod venom).
THE HYPERSEA'S: two mandibles, each a hooked rib, closing on a straight point on the axis that carries the colony's
sting: the one danger prism the whole veil octopus holds, hidden at the heart of the umbrella.
"""
from _env import K, member

N = 2
prisms, limbs = [], []
bite = {"dir": "radial", "amp": 0.6, "waves": 0.4}
point = K.grown("Point", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -14.0], [0, 0, -20.0]], girth=(0.8, 0.3), design="whip", step=1.6,
                sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.4})
limbs.append(point)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    jaw = K.grown(f"Mandible{k}", None, [P(0.8, 2.4), P(6.0, -1.0), P(8.0, -7.0), P(6.0, -13.0), P(2.0, -17.0)], girth=(0.9, 0.3), design="spar",
                  step=1.6, sway=bite)
    limbs.append(jaw)
    for i, t in enumerate((0.5, 0.78)):
        at, axis = K.along(jaw, t)
        prisms.append({"name": f"Plate{k}_{i}", "spindle": jaw["name"], "kind": "health", "at": at, "size": [0.8, 2.4, 3.6], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Point", "kind": "danger", "role": "stinger", "at": [0, 0, -23.5], "size": [0.6, 0.6, 7.0], "axis": [0, 0, 1]})

PART = member("OctopusBeak", N, limbs, prisms,
              premise="The veil octopus's beak: two hooked mandibles round a venom point at the hub of the arms.",
              feel="It bites from the middle of the umbrella.", rear=20.0)
