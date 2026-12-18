"""GreatHammerheadPec: the shoulders: a trunk segment with five gill slits each side and two sickle pectorals.

THE REAL ANIMAL: a hammerhead's pectorals are short, falcate (sickle) and swept back; five gill slits sit just ahead
of them on each side (any shark text). The great hammerhead swims rolled up to 75 degrees on its side, its tall first
dorsal fin working as the lift surface the small pectorals cannot be (Payne et al. 2016, Nature Communications 7:12289).
THE HYPERSEA'S: the pectorals lie in the ICON PLANE with the hammer and the tail, so one view shows the whole shark.
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, fins = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -13.0], [0, 0, -20.0]], girth=(0.8, 0.7), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.4})
SHAPES = [
    (-90.0, [(1.0, 2.2), (9.6, 1.0), (13.0, -4.0), (13.4, -12.0), (12.8, -20.0)], [0.84]),             # the shoulder: the pectoral grows from it
    (0.0, [(1.0, 2.2), (9.6, 1.0), (13.0, -4.0), (13.4, -12.0), (12.8, -20.0)], [0.6, 0.78, 0.95]),
    (45.0, [(1.0, 1.4), (9.0, 0.0), (12.4, -5.0), (12.8, -13.0), (12.4, -20.0)], [0.7]),
    (135.0, [(1.0, 1.4), (9.0, 0.0), (12.4, -5.0), (12.8, -13.0), (12.4, -20.0)], [0.7]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.8, 4.0))
skin(N, SHAPES, membranes, across=3)
beat = {"dir": [0, 1, 0], "amp": 2.4, "waves": 0.4, "pow": 1.4}
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    sh = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(sh, 0.42)[0])
    r1, z1 = K.rz(K.along(sh, 0.8)[0])
    lead = K.grown(f"Pec{k}", sh["name"], [P(r0, z0), P(22.0, -6.0), P(30.0, -13.0), P(36.0, -22.0), P(39.0, -31.0)],
                   girth=(0.6, 0.14), design="spar", step=1.3, sway=beat)
    hind = K.grown(f"PecHind{k}", sh["name"], [P(r1, z1), P(20.0, -19.0), P(27.0, -23.0), P(34.0, -27.0), P(39.0, -31.0)],
                   girth=(0.3, 0.1), design="vein", step=1.5, sway=dict(beat, phase=0.9))
    fins += [lead, hind]
    membranes.append({"name": f"PecWeb{k}", "a": f"Pec{k}", "b": f"PecHind{k}", "across": 4})
    for i, t in enumerate((0.4, 0.62, 0.84)):
        at, axis = K.along(lead, t)
        prisms.append({"name": f"Pec{k}_{i}", "spindle": f"Pec{k}", "kind": "health", "at": at, "size": [0.6, 2.4, 3.6], "axis": axis})
for k, a in enumerate(K.angles(N, phase=0.0)):      # five gill slits ahead of each pectoral: short arcs across the flank
    sh = K.find(wall, f"Stave0_{k}")
    for g in range(5):
        p0 = K.along(sh, 0.12 + 0.05 * g)[0]; r, z = K.rz(p0)
        lo, mid, hi = p0, K.polar(r + 0.8, a + 0.3, z - 0.5), K.polar(r + 0.4, a + 0.6, z - 1.0)
        fins.append(K.grown(f"Gill{k}_{g}", sh["name"], [lo, mid, hi], girth=(0.22, 0.16), design="vein", step=1.0,
                            sway={"dir": "radial", "amp": 0.2, "waves": 0.2}))

PART = member("GreatHammerheadPec", N, [keel] + wall + fins, prisms, membranes,
              premise="The hammerhead's shoulders: five gill slits each side and two short sickle pectorals.",
              feel="Trim, then glide.", rear=20.0, nest=4.2)
