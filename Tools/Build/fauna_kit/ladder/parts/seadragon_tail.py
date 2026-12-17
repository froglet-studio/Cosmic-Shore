"""SeadragonTail: one ring of the leafy seadragon's tail: slim bony staves and one small leaflet on each side.

THE REAL ANIMAL: the leafy seadragon's tail is a long tapering chain of bony rings with a few small leaf lobes; it
cannot grasp (unlike a seahorse's) but trails and curls. A child draws it as the curl at the bottom of a seahorse.
THE HYPERSEA'S: a slim ring (N = 2), its leaflets kept small so the curl's line stays clear; the colony turns each
ring a little more than the one before it, by its place, so together they make the curl, and rolls them so the
leaflets stand out of the curl's plane.
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, leaves = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -9.0], [0, 0, -19.0], [0, 0, -28.0]], girth=(0.7, 0.5), design="spar", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.5})
SHAPES = [
    (0.0, [(1.0, 2.0), (6.4, 0.4), (9.6, -5.0), (9.0, -16.0), (7.4, -28.0)], [0.5, 0.8]),
    (90.0, [(1.0, 2.0), (6.0, 0.4), (8.8, -5.0), (8.2, -16.0), (6.8, -28.0)], [0.65]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.6, 3.8), step=2.4, sway={"dir": "radial", "amp": 0.6, "waves": 0.5})
skin(N, SHAPES, membranes, across=2)
waft = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.5, "pow": 1.4}
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ridge = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(ridge, 0.4)[0])
    lead = K.grown(f"Leaflet{k}a", ridge["name"], [P(r0, z0), P(15.0, z0 - 2.0), P(24.0, z0 - 12.0)], girth=(0.3, 0.08), design="frond", step=2.4, sway=waft)
    hind = K.grown(f"Leaflet{k}b", ridge["name"], [P(r0, z0 - 3.0), P(12.0, z0 - 13.0), P(24.0, z0 - 12.0)], girth=(0.3, 0.08), design="vein", step=2.4,
                   sway=dict(waft, phase=0.3))
    leaves += [lead, hind]
    membranes.append({"name": f"Leaflet{k}", "a": lead["name"], "b": hind["name"], "across": 3})
    at, axis = K.along(lead, 0.6)
    prisms.append({"name": f"Leaflet{k}", "spindle": lead["name"], "kind": "health", "at": at, "size": [0.5, 2.2, 3.2], "axis": axis})

PART = member("SeadragonTail", N, [keel] + wall + leaves, prisms, membranes,
              premise="A ring of the leafy seadragon's curled tail, with a small leaflet on each side.",
              feel="A curling stem.", rear=28.0, nest=3.4)
