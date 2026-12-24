"""PlesiosaurTailtip: the end of the plesiosaur's tail: the last of the cone, a small diamond fin, and the sting.

THE REAL ANIMAL: a plesiosaur's tail ended in a small rhomboid fin (Wintrich et al. 2017, Science Advances 3:e1701144,
from the tail vertebrae of Rhomaleosaurus; from memory, not looked up); it trimmed and steered, it did not drive.
THE HYPERSEA'S: the diamond lies in the icon plane with the flippers (N = 2: two vanes, the same vane turned half
round), and the long skinny danger prism, the sting every celestial body carries, is the tail's last point.
"""
from _env import K, member

N = 2
L = 46.0
R = 7.7          # PlesiosaurTail's radius at its end
NEST = 6.0
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -12.0], [0, 0, -24.0], [0, 0, -34.0]], girth=(0.6, 0.4), design="spar", step=2.6,
               sway={"dir": [1, 0, 0], "amp": 1.0, "waves": 0.5, "pow": 1.4})
limbs.append(keel)
limbs.append(K.grown("Point", "Keel", [[0, 0, -34.0], [0, 0, -40.0], [0, 0, -L]], girth=(0.4, 0.15), design="spar", step=2.6,
                     sway={"dir": [1, 0, 0], "amp": 1.2, "waves": 0.5}))
for k, a in enumerate(K.angles(N, phase=0.0)):          # the cone's two lines across the icon plane
    P = lambda r, z, a=a: K.polar(r, a, z)
    limbs.append(K.grown(f"Line{k}", "Keel", [P(0.8, 2.0), P(0.6 * R, 1.0), P(R, -3.0), P(0.7 * R, -14.0), P(0.3 * R, -24.0), P(0.0, -30.0)],
                         girth=(0.34, 0.2), design="rib", step=2.6, sway={"dir": "radial", "amp": 0.6, "waves": 0.4}))
for k, a in enumerate(K.angles(N, phase=90.0)):         # across: the cone and its plates
    P = lambda r, z, a=a: K.polar(r, a, z)
    limbs.append(K.grown(f"Seam{k}", "Keel", [P(0.8, 2.0), P(0.6 * R, 1.0), P(R, -3.0), P(0.7 * R, -14.0), P(0.3 * R, -24.0), P(0.0, -30.0)],
                         girth=(0.34, 0.2), design="rib", step=2.6, sway={"dir": "radial", "amp": 0.6, "waves": 0.4}))
    at, axis = K.along(limbs[-1], 0.45)
    prisms.append({"name": f"Plate{k}", "spindle": f"Seam{k}", "kind": "health", "at": at, "size": [0.5, 2.4, 5.0], "axis": axis})
for k, a in enumerate(K.angles(N, phase=180.0)):        # the diamond fin, in the icon plane
    P = lambda r, z, a=a: K.polar(r, a, z)
    fore = K.grown(f"Vane{k}", "Keel", [P(0.6, -10.0), P(8.0, -17.0), P(16.0, -25.0), P(20.0, -30.0)],
                   girth=(0.6, 0.3), design="spar", step=2.6, sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.5})
    aft = K.grown(f"Hem{k}", f"Vane{k}", [P(20.0, -30.0), P(15.0, -33.0), P(8.0, -37.0), P(0.6, -40.0)],
                  girth=(0.3, 0.2), design="vein", step=2.6, sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.5, "phase": 0.4})
    limbs += [fore, aft]
    membranes.append({"name": f"Fin{k}", "a": f"Vane{k}", "b": f"Hem{k}", "across": 3})
    at, axis = K.along(fore, 0.7)
    prisms.append({"name": f"Vane{k}", "spindle": f"Vane{k}", "kind": "health", "at": at, "size": [0.6, 3.0, 6.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Point", "kind": "danger", "role": "stinger", "at": [0, 0, -L + 3.0], "size": [0.6, 0.6, 9.0], "axis": [0, 0, 1]})
ring = ["Line0", "Seam0", "Line1", "Seam1"]
for i, a in enumerate(ring):
    membranes.append({"name": f"Skin{i}", "a": a, "b": ring[(i + 1) % 4], "across": 2})

PART = member("PlesiosaurTailtip", N, limbs, prisms, membranes,
              premise="The end of the plesiosaur's tail: a small diamond fin and the sting.",
              feel="It flicks the sting as it turns.", rear=L, nest=NEST)
