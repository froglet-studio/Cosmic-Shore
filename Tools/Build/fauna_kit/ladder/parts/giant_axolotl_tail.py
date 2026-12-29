"""GiantAxolotlTail: one segment of the axolotl's long tail: a narrow barrel with a broad leaf of fin each side.

THE REAL ANIMAL: the axolotl's tail is about half its length, flattened side to side, with a tall soft fin from the
back of the head (low) over the tail to its tip (any herpetology text); it drives the animal with a travelling wave.
THE HYPERSEA'S: the fin is a broad leaf in the ICON PLANE (the small Axolotl's ROUND 7), carried as one panel a side
per segment, so the segments' panels run on into one fin; the colony tapers the segments by place.
"""
from _env import K, member, staves, skin

N = 2
FIN = 26.0         # the fin's edge, out from the axis (chosen: broad)
prisms, membranes, fins = [], [], []
wave = {"dir": [0, 1, 0], "amp": 1.6, "waves": 0.5, "pow": 1.3}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -2.0], [0, 0, -6.0], [0, 0, -10.0]], girth=(0.7, 0.6), design="core", step=1.6, sway=wave)
SHAPES = [
    (-90.0, [(1.0, 2.0), (6.0, 0.8), (8.0, -1.6), (8.2, -6.0), (7.8, -10.0)], [0.62, 0.94]),         # the fin's root, in the icon plane
    (0.0, [(1.0, 2.0), (6.6, 0.8), (9.4, -1.6), (9.6, -6.0), (9.2, -10.0)], [0.62, 0.8, 0.96]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.55, 2.2, 2.2), sway=wave)
skin(N, SHAPES, membranes, across=3)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    root = K.find(wall, f"Stave0_{k}")
    p0 = K.along(root, 0.3)[0]
    edge = K.grown(f"Edge{k}", root["name"], [p0, P(FIN * 0.85, -2.6), P(FIN, -6.0), P(FIN * 0.98, -10.5)], girth=(0.3, 0.2), design="frond", step=1.3,
                   sway=dict(wave, amp=2.4))
    fins.append(edge)
    membranes.append({"name": f"Fin{k}", "a": f"Edge{k}", "b": root["name"], "across": 4})
    at, axis = K.along(edge, 0.7)
    prisms.append({"name": f"Edge{k}", "spindle": edge["name"], "kind": "health", "at": at, "size": [0.5, 2.0, 2.8], "axis": axis})

PART = member("GiantAxolotlTail", N, [keel] + wall + fins, prisms, membranes,
              premise="A segment of the giant axolotl's long tail, its broad soft fin a leaf each side.",
              feel="A long slow wave.", rear=10.0, nest=1.0)
