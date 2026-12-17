"""SeadragonTip: the end of the leafy seadragon's curled tail: a tapering bony stock, two small leaves, and the sting.

THE REAL ANIMAL: unlike a seahorse's, the leafy seadragon's tail cannot grasp; it trails and curls, carrying the
last small leaf lobes. A child ends a seahorse with a curl.
THE HYPERSEA'S: the curl is the colony's (each tail member turned a little more by its place); this member is its
last whorl: four staves tapering to a point, a small two-lobed leaf on each side of the ridge (N = 2), and the
seadragon's one sting, long and skinny on the axis at the very end.
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, leaves = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -10.0], [0, 0, -22.0], [0, 0, -32.0]], girth=(0.7, 0.3), design="spar", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.5})
SHAPES = [
    (0.0, [(1.0, 2.0), (6.6, 0.4), (9.0, -4.0), (6.0, -16.0), (1.2, -30.0)], [0.4, 0.62]),
    (90.0, [(1.0, 2.0), (6.0, 0.4), (8.2, -4.0), (5.4, -16.0), (1.2, -30.0)], [0.5]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.6, 3.6), step=2.4, sway={"dir": "radial", "amp": 0.6, "waves": 0.5})
skin(N, SHAPES, membranes, across=2)
waft = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.5, "pow": 1.4}
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ridge = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(ridge, 0.3)[0])
    stalk = K.grown(f"Spine{k}", ridge["name"], [P(r0, z0), P(15.0, z0 - 4.0), P(20.0, z0 - 8.0)], girth=(0.4, 0.2), design="spar", step=2.2, sway=waft)
    leaves.append(stalk)
    tip = (20.0, z0 - 8.0)
    for j, (rr, dz, w) in enumerate(((36.0, -4.0, 6.0), (32.0, -22.0, 6.0))):
        lead = K.grown(f"Lobe{k}_{j}a", stalk["name"], [P(*tip), P(tip[0] + 0.45 * (rr - tip[0]) + 0.5 * w, tip[1] + 0.45 * dz + w), P(rr, tip[1] + dz)],
                       girth=(0.28, 0.08), design="frond", step=2.4, sway=dict(waft, phase=0.2 * j))
        hind = K.grown(f"Lobe{k}_{j}b", stalk["name"], [P(*tip), P(tip[0] + 0.55 * (rr - tip[0]) - 0.5 * w, tip[1] + 0.55 * dz - w), P(rr, tip[1] + dz)],
                       girth=(0.28, 0.08), design="frond", step=2.4, sway=dict(waft, phase=0.2 * j + 0.3))
        leaves += [lead, hind]
        membranes.append({"name": f"Leaf{k}_{j}", "a": lead["name"], "b": hind["name"], "across": 3})
        at, axis = K.along(lead, 0.6)
        prisms.append({"name": f"Lobe{k}_{j}", "spindle": lead["name"], "kind": "health", "at": at, "size": [0.5, 2.2, 3.2], "axis": axis})
lash = K.grown("Lash", "Keel", [[0, 0, -32.0], [0, 0, -38.0], [0, 0, -44.0]], girth=(0.3, 0.1), design="whip", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 1.4, "waves": 0.6})
prisms.append({"name": "Sting", "spindle": "Lash", "kind": "danger", "role": "stinger", "at": [0, 0, -41.0], "size": [0.5, 0.5, 7.0], "axis": [0, 0, 1]})

PART = member("SeadragonTip", N, [keel] + wall + leaves + [lash], prisms, membranes,
              premise="The last whorl of the leafy seadragon's curled tail, two small leaves and the sting at its end.",
              feel="A curl of weed with a thorn in it.", rear=32.0, nest=3.0)
