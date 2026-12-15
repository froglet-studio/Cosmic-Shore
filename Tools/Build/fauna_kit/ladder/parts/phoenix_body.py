"""PhoenixBody: one ring of the phoenix's breast and body: ridged staves round a keel, skinned, a flame of contour
plumes licking back off every ridge.

THE REAL ANIMAL: a bird's body is a deep keeled breast (the flight muscles on the sternum's keel) tapering to the
tail's root, covered in contour feathers that overlap like scales (from memory, not looked up).
THE HYPERSEA'S: no up, so four ridges (N = 4); each carries a flame plume curling back off it, so the body reads as a
burning bird from any side. The colony scales these by place: deepest at the breast, slimming to the tail root.
"""
from _env import K, member, staves, skin

N = 4
prisms, membranes, plumes = [], [], []
beat = {"dir": "radial", "amp": 0.8, "waves": 0.4}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -9.0], [0, 0, -20.0], [0, 0, -32.0]], girth=(0.8, 0.6), design="core", step=2.4,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 2.4), (16.0, 1.2), (20.0, -8.0), (20.0, -20.0), (18.0, -32.0)], [0.5, 0.85]),
    (45.0, [(1.0, 1.8), (15.0, 0.6), (18.0, -8.0), (18.0, -20.0), (16.0, -32.0)], [0.6]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.8, 4.0, 5.0), step=2.6, sway=beat)
skin(N, SHAPES, membranes, across=2)
lick = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.6, "pow": 1.2}
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ridge = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(ridge, 0.4)[0])
    fore = K.grown(f"Plume{k}", ridge["name"], [P(r0, z0), P(r0 + 6.0, z0 - 6.0), P(r0 + 9.0, z0 - 16.0), P(r0 + 6.0, z0 - 30.0)],
                   girth=(0.5, 0.12), design="spar", step=2.4, sway=lick)
    r1, z1 = K.rz(K.along(ridge, 0.7)[0])
    hind = K.grown(f"Fringe{k}", ridge["name"], [P(r1, z1), P(r0 + 2.0, z0 - 18.0), P(r0 + 6.0, z0 - 30.0)],
                   girth=(0.3, 0.1), design="frond", step=3.0, sway=dict(lick, phase=0.6))
    plumes += [fore, hind]
    membranes.append({"name": f"Flare{k}", "a": f"Plume{k}", "b": f"Fringe{k}", "across": 2})
    at, axis = K.along(fore, 0.7)
    prisms.append({"name": f"Cinder{k}", "spindle": f"Plume{k}", "kind": "health", "at": at, "size": [0.6, 2.4, 4.4], "axis": axis})

PART = member("PhoenixBody", N, [keel] + wall + plumes, prisms, membranes,
              premise="A ring of the phoenix's body: a keeled, skinned barrel licked by flame plumes on every side.",
              feel="It heaves with each downstroke.", rear=32.0, nest=6.0)
