"""PterosaurTorso: the pterosaur's small body and the roots of its wings: a short deep chest, the arms' skin out to the flank.

THE REAL ANIMAL: a pterosaur's body is small beside its wings and head: a short trunk with a deep keeled breastbone
for the flight muscles, the shoulder girdle braced to the backbone (the notarium), the wing skin running from the
flank and the hind limb out along the arm (Bennett 2001; Witton 2013, Pterosaurs, Princeton, from memory, not
looked up).
THE HYPERSEA'S: a short barrel of staves round a keel (N = 2), deep in the crest's plane (the keeled breastbone), and
on each flank (in the wing's plane) the skin of the wing's root: a strong shoulder bone in front, a hind edge raking
back to where the hind limb holds it, skinned between, so even a body with no wing panels yet reads as winged. The
wing's first panel nests into each root's outer edge. Deliberately small: the body is the least of it.
"""
from _env import K, member, staves, skin

N = 2
L = 30.0
W = 18.0                              # the wing root's reach out from the axis
BACK = 66.0                           # how far behind the crystal the root's hind edge meets its outer edge (the arm panel's chord)
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -8.0], [0, 0, -20.0], [0, 0, -L]], girth=(1.0, 0.8), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 2.4), (8.0, 0.0), (11.0, -9.0), (9.0, -20.0), (5.0, -L)], [0.4, 0.62]),         # the keeled breast (+-y)
    (90.0, [(1.0, 2.4), (5.0, 0.0), (7.0, -9.0), (6.4, -20.0), (4.0, -L)], []),                   # the flank, where the wing roots
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.4, 3.8), design="rib", step=2.0)
skin(N, SHAPES, membranes, across=2)
beat = {"dir": [0, 1, 0], "amp": 0.8, "waves": 0.4, "pow": 1.4}
for k, a in enumerate(K.angles(N, phase=180.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    flank = K.find(wall, f"Stave1_{k}")
    r0, z0 = K.rz(K.along(flank, 0.2)[0])
    arm = K.grown(f"Shoulder{k}", flank["name"], [P(r0, z0), P(10.0, -5.0), P(W, -6.0)], girth=(1.2, 1.0), design="spar", step=2.0, sway=beat)
    hind = K.grown(f"Flank{k}", flank["name"], [list(K.along(flank, 0.9)[0]), P(9.0, -40.0), P(13.0, -56.0), P(W, -BACK)],
                   girth=(0.5, 0.4), design="vein", step=2.4, sway=dict(beat, phase=0.5))
    limbs += [arm, hind]
    membranes.append({"name": f"Root{k}", "a": arm["name"], "b": hind["name"], "across": 3})
    for i, t in enumerate((0.5, 0.92)):
        at, axis = K.along(arm, t)
        prisms.append({"name": f"Shoulder{k}{i}", "spindle": arm["name"], "kind": "health", "at": at, "size": [0.8, 2.0, 4.0], "axis": axis})
    for i, t in enumerate((0.28, 0.48)):
        at, axis = K.along(hind, t)
        prisms.append({"name": f"Flank{k}{i}", "spindle": hind["name"], "kind": "health", "at": at, "size": [0.5, 2.4, 6.0], "axis": axis})

PART = member("PterosaurTorso", N, [keel] + wall + limbs, prisms, membranes,
              premise="The pterosaur's small deep-chested body and the skin of its wing roots.",
              feel="Small, and strong.", rear=L, nest=4.0)
