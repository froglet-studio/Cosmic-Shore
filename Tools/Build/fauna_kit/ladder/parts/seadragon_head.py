"""SeadragonHead: the leafy seadragon's head: a long tube snout, a bony skull, and a crown of branched leaves.

THE REAL ANIMAL: Phycodurus eques feeds by pipette: the long tubular snout snaps up and sucks in mysid shrimp
(pivot feeding, as every seahorse-family fish does). Leaf lobes grow from spines on the head and nape. A child draws:
a horse's head on a long straw, with leaves on top.
THE HYPERSEA'S: the snout is EXAGGERATED: as long as the skull and the leaves behind it (a real one is about a third
of the head): four fine rods skinned into a tube, a flared lip at the end. With no up, the crown is two leaves, one on
each side of the skull's ridge (N = 2), each a spine forking into three lobes. Two tiny clear fins at the skull's
sides (the real animal's pectorals, which it swims with).
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -8.0], [0, 0, -16.0], [0, 0, -24.0]], girth=(0.9, 0.6), design="spar", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 2.4), (8.0, 2.0), (12.4, -4.0), (12.0, -14.0), (9.4, -24.0)], [0.55, 0.85]),       # the ridge: the crown's leaves stand on it
    (90.0, [(1.0, 2.4), (7.4, 1.6), (11.0, -4.0), (10.4, -14.0), (8.6, -24.0)], [0.6, 0.88]),       # the cheek: the clear fin is on it
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.7, 3.0, 4.2), step=2.4, sway={"dir": "radial", "amp": 0.4, "waves": 0.4})
skin(N, SHAPES, membranes, across=2)
snap = {"dir": [0, 1, 0], "amp": 1.2, "waves": 0.3, "pow": 1.6}
SNOUT = [(3.4, 6.0), (2.6, 20.0), (2.4, 36.0), (2.6, 46.0), (4.4, 52.0)]       # (radius, z): a fine tube, flared at the mouth
for j, (off, sname) in enumerate(((0.0, "Stave0"), (90.0, "Stave1"))):
    for k, a in enumerate(K.angles(N, phase=90.0 + off)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        base = K.find(wall, f"{sname}_{k}")
        r0, z0 = K.rz(K.along(base, 0.08)[0])
        limbs.append(K.grown(f"Snout{j}_{k}", base["name"], [P(r0, z0)] + [P(r, z) for r, z in SNOUT], girth=(0.4, 0.25),
                             design="rib", step=4.0, sway=snap))
ring = sorted(((off + k * 180.0) % 360.0, f"Snout{j}_{k}") for j, off in enumerate((0.0, 90.0)) for k in range(N))
for i, (_, a) in enumerate(ring):
    membranes.append({"name": f"Tube{i}", "a": a, "b": ring[(i + 1) % len(ring)][1], "across": 2})
waft = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.5, "pow": 1.4}
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ridge = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(ridge, 0.5)[0])
    stalk = K.grown(f"Spine{k}", ridge["name"], [P(r0, z0), P(19.0, z0 - 5.0), P(26.0, z0 - 11.0)],
                    girth=(0.5, 0.25), design="spar", step=2.2, sway=waft)
    limbs.append(stalk)
    tip = (26.0, z0 - 11.0)
    for j, (rr, dz, w) in enumerate(((44.0, -6.0, 7.0), (40.0, -28.0, 7.0), (24.0, -40.0, 5.0))):
        lead = K.grown(f"Lobe{k}_{j}a", stalk["name"], [P(*tip), P(tip[0] + 0.45 * (rr - tip[0]) + 0.6 * w, tip[1] + 0.45 * dz + w), P(rr, tip[1] + dz)],
                       girth=(0.3, 0.08), design="frond", step=2.4, sway=dict(waft, phase=0.2 * j))
        hind = K.grown(f"Lobe{k}_{j}b", stalk["name"], [P(*tip), P(tip[0] + 0.55 * (rr - tip[0]) - 0.6 * w, tip[1] + 0.55 * dz - w), P(rr, tip[1] + dz)],
                       girth=(0.3, 0.08), design="vein", step=2.6, sway=dict(waft, phase=0.2 * j + 0.3))
        limbs += [lead, hind]
        membranes.append({"name": f"Leaf{k}_{j}", "a": lead["name"], "b": hind["name"], "across": 3})
        at, axis = K.along(lead, 0.6)
        prisms.append({"name": f"Lobe{k}_{j}", "spindle": lead["name"], "kind": "health", "at": at, "size": [0.5, 2.4, 3.4], "axis": axis})
flutter = {"dir": [0, 0, 1], "amp": 1.6, "waves": 1.0}                 # the clear fins flutter fast (science: ~10 beats a second)
for k, a in enumerate(K.angles(N, phase=180.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    cheek = K.find(wall, f"Stave1_{k}")
    r0, z0 = K.rz(K.along(cheek, 0.55)[0])
    fa = K.grown(f"Fin{k}a", cheek["name"], [P(r0, z0), P(r0 + 5.0, z0 - 1.0), P(r0 + 8.0, z0 - 4.0)], girth=(0.2, 0.06), design="vein", step=2.0, sway=flutter)
    fb = K.grown(f"Fin{k}b", cheek["name"], [P(r0, z0 - 2.0), P(r0 + 4.0, z0 - 5.0), P(r0 + 8.0, z0 - 4.0)], girth=(0.2, 0.06), design="vein", step=2.0, sway=dict(flutter, phase=0.3))
    limbs += [fa, fb]
    membranes.append({"name": f"Fin{k}", "a": fa["name"], "b": fb["name"], "across": 2})

PART = member("SeadragonHead", N, [keel] + wall + limbs, prisms, membranes,
              premise="The leafy seadragon's head: a long tube snout that sips shrimp, a bony skull and a crown of leaves.",
              feel="A sudden sip.", rear=24.0)
