"""GiantAxolotlCrown: the giant axolotl's head: a broad flat smiling cap, two small ring lumens (its eyes) set wide on
the brow, and three great feathered gill plumes a side, fanned out in the head's own plane.

THE REAL ANIMAL (Ambystoma mexicanum): a child draws a wide smiling head with three feathery plumes each side like a
crown. The axolotl keeps its larval external gills all its life (neoteny) and flicks them every few seconds to
refresh the water over them (natural-history accounts; no paper checked here).
THE HYPERSEA'S (exaggerated, Garrett 2026-12-13: "exaggerated in just the right places like ... an axolotl's
gills"): each plume reaches out about twice the head's half-width and its barbs lie flat in the plume's plane, so they
read as feathers; plumes, limbs and tail fin share ONE plane (the icon plane, angle 0), the lesson of the small
Axolotl's ROUND 7.
"""
import math
from _env import K, member, staves, skin

N = 2
deg = math.pi / 180.0
prisms, membranes, extra = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.8], [0, 0, -6.0], [0, 0, -16.0], [0, 0, -26.0]], girth=(1.0, 0.8), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
SHAPES = [      # ROUND 2 (blind test: both judges said shrimp / Anomalocaris): the head is now a broad flat disc, far wider than the body
    (-90.0, [(1.0, 2.6), (14.0, 1.8), (24.0, -3.0), (27.0, -11.0), (22.0, -19.0), (12.0, -26.0)], [0.55, 0.72, 0.9]),   # the cheek, in the icon plane
    (0.0, [(1.0, 2.4), (5.4, 1.4), (7.0, -3.0), (7.6, -11.0), (8.0, -19.0), (8.6, -26.0)], [0.5, 0.8]),                  # the crown and the throat: flat
    (-45.0, [(1.0, 2.5), (9.0, 1.6), (14.0, -3.0), (15.0, -11.0), (13.0, -19.0), (10.0, -26.0)], [0.6, 0.8]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.6, 3.6))
skin(N, SHAPES, membranes, across=3)
flick = {"dir": [0, 0, -1], "amp": 2.6, "waves": 0.25, "pow": 1.4}
# three plumes a side from behind each cheek: out and back at three angles within (and just off) the icon plane
GILLS = ((6.0, 0.62, (38.0, -16.0), (50.0, -20.0)), (0.0, 0.72, (36.0, -24.0), (48.0, -34.0)), (-6.0, 0.82, (30.0, -30.0), (40.0, -46.0)))   # from the back of the head, out to the sides
for k, a in enumerate(K.angles(N, phase=0.0)):
    cheek = K.find(wall, f"Stave0_{k}")
    for g, (d, t, mid, tip) in enumerate(GILLS):
        aa = a + d * deg
        p0 = K.along(cheek, t)[0]
        r0, z0 = K.rz(p0)
        P = lambda r, z, aa=aa: K.polar(r, aa, z)
        plume = K.grown(f"Plume{k}_{g}", cheek["name"], [p0, P(r0 + 6.0, z0 - 2.0), P(*mid), P(*tip)], girth=(0.7, 0.2), design="spar", step=2.8,
                        barbs={"count": 7, "length": [10.0, 4.0], "angle": 62.0, "sides": 2, "dir": [0, 0, 1], "flutter": 0.14, "from": 0.3, "to": 0.97},
                        sway=dict(flick, phase=0.15 * g))
        extra.append(plume)
        at, axis = K.along(plume, 0.62)
        prisms.append({"name": f"Plume{k}_{g}", "spindle": plume["name"], "kind": "health", "at": at, "size": [0.6, 2.2, 3.2], "axis": axis})
# the lumens: a small ring on each side of the brow, on the crown staves
for k, a in enumerate(K.angles(N, phase=90.0)):
    brow = K.find(wall, f"Stave1_{k}")
    p = K.along(brow, 0.3)[0]
    out = [v / max(1e-6, math.hypot(p[0], p[1])) for v in (p[0], p[1])]
    ring = [[p[0] + out[0] * 1.6 * (1 - math.cos(2 * math.pi * i / 8)), p[1] + out[1] * 1.6 * (1 - math.cos(2 * math.pi * i / 8)), p[2] + 1.6 * math.sin(2 * math.pi * i / 8)] for i in range(9)]
    extra.append(K.grown(f"Lumen{k}", brow["name"], ring, girth=(0.4, 0.4), design="rib", section=2, step=0.9, sway={"dir": "radial", "amp": 0.2, "waves": 0.3}))

for k, a in enumerate(K.angles(N, phase=0.0)):
    cheek = K.find(wall, f"Stave0_{k}")
    p0 = K.along(cheek, 0.1)[0]
    P = lambda r, z, a=a: K.polar(r, a, z)
    extra.append(K.grown(f"Smile{k}", cheek["name"], [p0, P(14.0, -1.0), P(21.0, -4.6), P(24.5, -8.0)], girth=(0.5, 0.3), design="vein", step=1.2,
                         sway={"dir": "radial", "amp": 0.3, "waves": 0.3}))

PART = member("GiantAxolotlCrown", N, [keel] + wall + extra, prisms, membranes,
              premise="The giant axolotl's head: a broad smiling cap crowned with six great feathered gill plumes.",
              feel="A slow flick of the plumes.", rear=26.0)
