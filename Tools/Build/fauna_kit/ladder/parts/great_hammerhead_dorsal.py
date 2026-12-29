"""GreatHammerheadDorsal: the trunk segment that carries the first dorsal fin, very tall and sickle-curved, and its
mirror.

THE REAL ANIMAL: the great hammerhead's first dorsal is the tallest of any shark for its size, strongly falcate, its
tip curving back past its rear base; the shark rolls on its side so this fin gives lift (Payne et al. 2016).
THE HYPERSEA'S: with no up, the fin comes as a mirrored pair, at right angles to the icon plane, so from the side it
is the shark's tall sail and from above it is hidden behind the hammer's plane.
"""
from _env import K, member, staves, skin

N = 2
FH = 64.0       # the fin's height (chosen: exaggerated, about the hammer's half-span)
prisms, membranes, fins = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -13.0], [0, 0, -20.0]], girth=(0.8, 0.7), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.7, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 2.2), (9.6, 1.0), (13.0, -4.0), (13.4, -12.0), (12.8, -20.0)], [0.9]),             # the fin's root stave
    (-90.0, [(1.0, 2.2), (9.6, 1.0), (13.0, -4.0), (13.4, -12.0), (12.8, -20.0)], [0.6, 0.78, 0.95]),
    (45.0, [(1.0, 1.4), (9.0, 0.0), (12.4, -5.0), (12.8, -13.0), (12.4, -20.0)], [0.75]),
    (135.0, [(1.0, 1.4), (9.0, 0.0), (12.4, -5.0), (12.8, -13.0), (12.4, -20.0)], [0.75]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.8, 4.0))
skin(N, SHAPES, membranes, across=3)
flex = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.35, "pow": 1.6}
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    root = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(root, 0.36)[0])
    r1, z1 = K.rz(K.along(root, 0.9)[0])
    lead = K.grown(f"Fin{k}", root["name"], [P(r0, z0), P(28.0, -7.0), P(42.0, -15.0), P(54.0, -25.0), P(FH, -38.0)],
                   girth=(0.7, 0.14), design="spar", step=1.3, sway=flex)
    hind = K.grown(f"FinHind{k}", root["name"], [P(r1, z1), P(22.0, -22.0), P(34.0, -25.0), P(48.0, -30.0), P(FH, -38.0)],
                   girth=(0.3, 0.1), design="vein", step=1.5, sway=dict(flex, phase=0.8))
    fins += [lead, hind]
    membranes.append({"name": f"FinWeb{k}", "a": f"Fin{k}", "b": f"FinHind{k}", "across": 5})
    for i, t in enumerate((0.3, 0.5, 0.7, 0.88)):
        at, axis = K.along(lead, t)
        prisms.append({"name": f"Fin{k}_{i}", "spindle": f"Fin{k}", "kind": "health", "at": at, "size": [0.6, 2.4, 3.6], "axis": axis})

PART = member("GreatHammerheadDorsal", N, [keel] + wall + fins, prisms, membranes,
              premise="The hammerhead's tall sickle dorsal fin and its mirror: the sail it rolls on to glide.",
              feel="A tall blade cutting.", rear=20.0, nest=4.2)
