"""MantaDisc: the star manta's trunk: a broad flat lozenge narrowing to the tail, a small pelvic fin either side at its
end; the hub the fan of wing rays springs from.

THE REAL ANIMAL: a manta's trunk and head form the middle of a disc about twice as wide as it is long; the pectoral
fins are fused along its whole flank, five pairs of gill slits open on the underside, and small pelvic fins sit either
side of the tail's root (from memory, not looked up).
THE HYPERSEA'S: with no up, the trunk is a lozenge of staves round a keel, broad in the icon plane (angle 0, the plane
of the wings) and thin across it, so from ahead it is a lens and from above a long diamond narrowing to the tail;
gill bars are plated across each face, and a pelvic fin (a small swept triangle) stands out either side at its end. It is the colony's crystal of last resort: everything else withers before it.
"""
from _env import K, member, staves, skin

N = 2
L = 52.0
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -12.0], [0, 0, -32.0], [0, 0, -L]], girth=(1.0, 0.8), design="core", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
SHAPES = [
    (-90.0, [(1.0, 2.4), (15.0, 0.0), (22.0, -12.0), (20.0, -24.0), (11.0, -38.0), (2.6, -L)], []),     # the flank, in the wings' plane (no plates: the wing's rays lie over it)
    (-45.0, [(1.0, 1.8), (5.0, 0.4), (6.0, -12.0), (5.6, -26.0), (3.4, -38.0), (1.0, -L)], [0.35, 0.6]),               # the shoulder
    (0.0, [(1.0, 1.6), (3.0, 0.6), (3.8, -12.0), (3.6, -26.0), (2.4, -38.0), (0.8, -L)], [0.25, 0.37, 0.49, 0.61]),      # the face: gill bars
    (45.0, [(1.0, 1.8), (5.0, 0.4), (6.0, -12.0), (5.6, -26.0), (3.4, -38.0), (1.0, -L)], []),
]
wall = []
for j, (off, pts, plates) in enumerate(SHAPES):
    wall += staves(N, "Keel", [(off, pts, plates)], prisms, plate=(0.5, 1.4, 2.2) if j else (0.7, 3.0, 4.4),
                   design="rib" if j == 0 else "vein", girth=(0.45, 0.3), step=2.2, prefix=f"S{j}_",
                   sway={"dir": "radial", "amp": 0.5, "waves": 0.4})
ring = sorted(((off + k * 180.0) % 360.0, f"S{j}_0_{k}") for j, (off, _, _) in enumerate(SHAPES) for k in range(N))
for i, (_, a) in enumerate(ring):
    membranes.append({"name": f"Skin{i}", "a": a, "b": ring[(i + 1) % len(ring)][1], "across": 3})

beat = {"dir": [0, 1, 0], "amp": 1.0, "waves": 0.5, "pow": 1.3}
fins = []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    lead = K.grown(f"Pelvic{k}", "Keel", [[0, 0, -38.0], P(3.0, -39.0), P(7.0, -43.0), P(10.0, -50.0)], girth=(0.5, 0.3), design="spar", step=1.4, sway=beat)
    hind = K.grown(f"PelvicHind{k}", "Keel", [[0, 0, -46.0], P(3.0, -47.0), P(7.0, -49.0), P(10.0, -50.0)], girth=(0.35, 0.25), design="vein", step=1.4,
                   sway=dict(beat, phase=0.5))
    fins += [lead, hind]
    membranes.append({"name": f"Fin{k}", "a": f"Pelvic{k}", "b": f"PelvicHind{k}", "across": 3})
    at, axis = K.along(lead, 0.8)
    prisms.append({"name": f"Pelvic{k}", "spindle": lead["name"], "kind": "health", "at": at, "size": [0.5, 1.0, 1.6], "axis": axis})

PART = member("MantaDisc", N, [keel] + wall + fins, prisms, membranes,
              premise="The star manta's trunk: a broad flat lozenge, gill bars across its faces, pelvic fins at its end, the hub of its wings.",
              feel="Steady at the centre of every stroke.", rear=L, nest=3.0)
