"""WhaleFin: the whale's shoulders: a trunk segment with the two long flippers.

THE REAL ANIMAL: a humpback's flippers are a third of its length, scalloped along the leading edge. It rows and banks with them.
THE HYPERSEA'S: the two flippers are the body's N = 2, in the plane of the flukes: each a leading spar with scallop
plates and a fine trailing edge, a membrane between, swept back from the shoulder stave.
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, blades = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -5.0], [0, 0, -12.0], [0, 0, -19.0]], girth=(0.9, 0.7), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.4})
SHAPES = [
    (90.0, [(1.0, 2.4), (11.0, 1.6), (17.6, -3.0), (18.2, -11.0), (17.2, -19.0)], [0.9]),              # the shoulder (in the flukes' plane): the flipper grows from it
    (0.0, [(1.0, 2.4), (11.0, 1.6), (17.6, -3.0), (18.2, -11.0), (17.2, -19.0)], [0.6, 0.75, 0.9]),
    (45.0, [(1.0, 1.6), (10.4, 0.6), (17.0, -4.0), (17.8, -12.0), (17.0, -19.0)], [0.74]),
    (135.0, [(1.0, 1.6), (10.4, 0.6), (17.0, -4.0), (17.8, -12.0), (17.0, -19.0)], [0.74]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.7, 3.4, 4.6))
skin(N, SHAPES, membranes, across=3)
beat = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.45, "pow": 1.5}
for k, a in enumerate(K.angles(N, phase=180.0)):          # the same angles the shoulder staves stand at
    P = lambda r, z, a=a: K.polar(r, a, z)
    shoulder = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(shoulder, 0.46)[0])
    r1, z1 = K.rz(K.along(shoulder, 0.74)[0])
    lead = K.grown(f"Blade{k}", shoulder["name"], [P(r0, z0), P(26.0, -7.0), P(36.0, -16.0), P(43.0, -29.0), P(45.0, -42.0)],
                   girth=(0.7, 0.16), design="spar", step=1.4, sway=beat)
    hind = K.grown(f"Hind{k}", shoulder["name"], [P(r1, z1), P(24.0, -17.0), P(33.0, -26.0), P(40.0, -35.0), P(45.0, -42.0)],
                   girth=(0.32, 0.1), design="vein", step=1.6, sway=dict(beat, phase=0.9))
    blades += [lead, hind]
    membranes.append({"name": f"Web{k}", "a": f"Blade{k}", "b": f"Hind{k}", "across": 5})
    for i, t in enumerate((0.36, 0.54, 0.72, 0.9)):
        at, axis = K.along(lead, t)
        prisms.append({"name": f"Scallop{k}_{i}", "spindle": f"Blade{k}", "kind": "health", "at": at, "size": [0.7, 3.0, 4.4], "axis": axis})

PART = member("WhaleFin", N, [keel] + wall + blades, prisms, membranes,
              premise="The whale's shoulders and its two long flippers, which it rows and banks with.",
              feel="Two long oars.", rear=19.0, nest=4.6)
