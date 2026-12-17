"""DragonSeg: one ring of the dragon's long body: eight ridged staves round a keel, skinned, and a crest spine on
every side.

THE REAL ANIMAL: none. The dragon is deliberately aphysical (the studio's rule: true science or strikingly
bonkers): an eastern dragon, a lung, that swims through open space the way a dragon dance moves on its poles.
A child draws its body as a long scaly tube with a row of spikes along the top.
THE HYPERSEA'S: there is no top, so with N = 4 the ridge and the crest repeat on four sides: a crest on every side
reads as a dragon from any view. The colony strings these rings along a great S, each a beat behind the one ahead.
"""
from _env import K, member, staves, skin

N = 4
prisms, membranes, crest = [], [], []
dance = {"dir": "radial", "amp": 0.8, "waves": 0.4}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -7.0], [0, 0, -16.0], [0, 0, -27.0]], girth=(0.8, 0.6), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 2.4), (12.0, 1.6), (17.4, -4.0), (18.0, -14.0), (17.0, -27.0)], [0.62, 0.9]),       # the ridge stave: the crest stands on it
    (45.0, [(1.0, 1.8), (11.0, 0.8), (15.6, -5.0), (16.2, -15.0), (15.4, -27.0)], [0.75]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.8, 4.0, 5.0), step=2.2, sway=dance)
skin(N, SHAPES, membranes, across=2)
flick = {"dir": [0, 0, 1], "amp": 1.2, "waves": 0.5, "pow": 1.2}
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ridge = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(ridge, 0.35)[0])
    fore = K.grown(f"Crest{k}", ridge["name"], [P(r0, z0), P(r0 + 7.0, z0 - 4.0), P(r0 + 15.0, z0 - 10.0), P(r0 + 21.0, z0 - 17.0)],
                   girth=(0.5, 0.12), design="spar", step=1.8, sway=flick)
    r1, z1 = K.rz(K.along(ridge, 0.62)[0])
    hind = K.grown(f"Fringe{k}", ridge["name"], [P(r1, z1), P(r1 + 9.0, z1 - 3.0), P(r0 + 21.0, z0 - 17.0)],
                   girth=(0.3, 0.1), design="frond", step=2.0, sway=dict(flick, phase=0.6))
    crest += [fore, hind]
    membranes.append({"name": f"Sail{k}", "a": f"Crest{k}", "b": f"Fringe{k}", "across": 3})
    at, axis = K.along(fore, 0.86)
    prisms.append({"name": f"Spike{k}", "spindle": f"Crest{k}", "kind": "health", "at": at, "size": [0.6, 2.6, 4.4], "axis": axis})

PART = member("DragonSeg", N, [keel] + wall + crest, prisms, membranes,
              premise="A ring of the dragon's long body: ridged, skinned, a crest spine on every side.",
              feel="It rolls on with the dance.", rear=27.0, nest=4.4)
