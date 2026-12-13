"""MantisShrimpStalks: the two eyestalks: tall stalks standing off the front of the carapace, each ending in a big
elongated orb with a band across its middle.

THE REAL ANIMAL: a mantis shrimp's compound eyes ride on mobile stalks, each eye an oval split by a midband of six
rows of specialised facets (the eyes that see polarised and many-coloured light; Marshall 1988; Thoen et al. 2014,
Science 343:411). Each eye moves on its own. A child draws: two balls on sticks on top of the head.
THE HYPERSEA'S: one member, its crystal seated in the carapace's nose and its travel turned into the body, so its two
stalks (N = 2) trail out of the shield like a V; each ends in a fat orb (a thick core spindle) ringed with plates,
the middle pair of plates its midband. Exaggerated: stalks a third longer and orbs twice as fat as the animal's.
"""
from _env import K, member, math

BAND = 2.6         # how far the midband plates stand off the orb's wire

N = 2
prisms, limbs = [], []
look = {"dir": "radial", "amp": 1.4, "waves": 0.5, "pow": 1.3}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -3.0], [0, 0, -7.0]], girth=(1.4, 1.0), design="core", step=1.6,
               sway={"dir": [1, 0, 0], "amp": 0.3, "waves": 0.3})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    stalk = K.grown(f"Stalk{k}", "Keel", [P(0.6, -5.0), P(4.0, -12.0), P(8.0, -22.0), P(10.0, -30.0)], girth=(1.6, 1.1), design="spar", step=1.4, sway=look)
    orb = K.grown(f"Orb{k}", f"Stalk{k}", [P(10.0, -30.0), P(10.8, -34.0), P(11.4, -40.0), P(11.6, -46.0), P(11.4, -50.0)], girth=(4.8, 3.0),
                  design="core", step=1.2, sway=dict(look, phase=0.3))
    limbs += [stalk, orb]
    for i, t in enumerate((0.35, 0.75)):
        at, axis = K.along(stalk, t)
        prisms.append({"name": f"Ring{k}_{i}", "spindle": f"Stalk{k}", "kind": "health", "at": at, "size": [1.0, 2.6, 3.0], "axis": axis})
    # the orb: four facet plates round it at its middle (the midband) and one cap at each end
    for j in range(4):
        b = a + j * 1.5708
        c = K.polar(11.4, a, -40.0)
        prisms.append({"name": f"Band{k}_{j}", "spindle": f"Orb{k}", "kind": "health",
                       "at": [round(c[0] + BAND * math.cos(b), 6), round(c[1] + BAND * math.sin(b), 6), -40.0],
                       "size": [0.8, 4.2, 5.4], "axis": [0, 0, 1]})
    for i, t in enumerate((0.12, 0.9)):
        at, axis = K.along(orb, t)
        prisms.append({"name": f"Cap{k}_{i}", "spindle": f"Orb{k}", "kind": "health", "at": at, "size": [3.6, 3.6, 2.4], "axis": axis})

PART = member("MantisShrimpStalks", N, [keel] + limbs, prisms, [],
              premise="The mantis shrimp's two eyestalks, each an orb split by a bright midband that sees colours we have no names for.",
              feel="Two eyes that look two ways.", rear=7.0)
