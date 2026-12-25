"""AbyssAnglerRod: one reach of the Lantern Maw's fishing rod: a slender woven shaft with a fine fin-ray web down its
length, its crystal at the end nearer the brow and the shaft trailing out toward the lamp.

THE REAL ANIMAL (Ceratioidei): the rod is the illicium, the first spine of the dorsal fin moved forward onto the
snout and drawn out; in Melanocetus it is about as long as the head, in Gigantactis several times the body (Pietsch
2009, Oceanic Anglerfishes; from memory, not looked up). Muscles at its base swing it to work the lure.
THE HYPERSEA'S: exaggerated (deliberately bonkers): the rod is a great arch longer than the whole body, built of
reaches that each turn a little from the last, so it rises from the brow, sweeps forward over the maw and hangs the
lamp in front of the fangs. Each reach is a slim tube of three strands with a thin web between, its plates riding
its outer half.
"""
from _env import K, member

N = 2
L = 18.0          # one reach, crystal to the next reach's crystal, at scale 1
prisms, membranes, limbs = [], [], []
jig = {"dir": "tangent", "amp": 0.6, "waves": 0.35, "pow": 1.2}
core = K.grown("Shaft", None, [[0, 0, -1.2], [0, 0, -7.0], [0, 0, -13.0], [0, 0, -L - 1.2]], girth=(0.9, 0.75), design="spar", step=1.6,
               sway={"dir": [1, 0, 0], "amp": 0.5, "waves": 0.35})
limbs.append(core)
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ray = K.grown(f"Ray{k}", "Shaft", [[0, 0, -1.4], P(1.2, -3.5), P(1.5, -9.0), P(1.35, -15.0), P(0.9, -L - 0.8)],
                  girth=(0.45, 0.35), design="vein", step=1.6, sway=dict(jig, phase=0.3 * k))
    limbs.append(ray)
    membranes.append({"name": f"Web{k}", "a": "Shaft", "b": f"Ray{k}", "across": 2})
    for i, t in enumerate((0.42, 0.78)):
        at, axis = K.along(ray, t)
        prisms.append({"name": f"Stud{k}{i}", "spindle": ray["name"], "kind": "health", "at": at, "size": [0.5, 0.8, 2.6], "axis": axis})
for i, t in enumerate((0.5, 0.85)):
    at, axis = K.along(core, t)
    prisms.append({"name": f"Bead{i}", "spindle": "Shaft", "kind": "health", "at": at, "size": [0.5, 0.5, 2.2], "axis": axis})

PART = member("AbyssAnglerRod", N, limbs, prisms, membranes,
              premise="A reach of the Lantern Maw's rod: a slim woven shaft that carries the lamp out over the maw.",
              feel="It sways, then flicks.", rear=L, nest=1.0)
