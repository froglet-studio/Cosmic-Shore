"""SeaHydraFluke: the end of the Ruby Hydra's tail: the last of the whip, a great spade of a fin, and the sting.

THE REAL ANIMAL: none (a creature of story); a sea serpent's tail ends in a fin or a barbed spade on the old charts.
THE HYPERSEA'S: the spade lies in the icon plane with the necks (N = 2: two vanes, the same vane turned half round),
swept back into two points, and the long skinny danger prism, the sting every celestial body carries, is its last point.
"""
from _env import K, member

N = 2
L = 64.0
R = 9.6          # SeaHydraTail's radius at its end
NEST = 2.0
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -16.0], [0, 0, -32.0], [0, 0, -48.0]], girth=(0.7, 0.4), design="spar", step=3.0,
               sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.5, "pow": 1.4})
limbs.append(keel)
limbs.append(K.grown("Point", "Keel", [[0, 0, -48.0], [0, 0, -56.0], [0, 0, -L]], girth=(0.4, 0.15), design="spar", step=3.0,
                     sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.5}))
for k, a in enumerate(K.angles(N, phase=180.0)):         # the cone's two lines out of the icon plane
    P = lambda r, z, a=a: K.polar(r, a, z)
    limbs.append(K.grown(f"Line{k}", "Keel", [P(0.8, 2.0), P(0.6 * R, 1.0), P(R, -3.0), P(0.6 * R, -16.0), P(0.25 * R, -28.0), P(0.0, -36.0)],
                         girth=(0.34, 0.2), design="rib", step=3.0, sway={"dir": "radial", "amp": 0.6, "waves": 0.4}))
    at, axis = K.along(limbs[-1], 0.5)
    prisms.append({"name": f"Plate{k}", "spindle": f"Line{k}", "kind": "health", "at": at, "size": [0.5, 2.4, 5.0], "axis": axis})
for k, a in enumerate(K.angles(N, phase=90.0)):          # the spade, in the icon plane
    P = lambda r, z, a=a: K.polar(r, a, z)
    limbs.append(K.grown(f"Seam{k}", "Keel", [P(0.8, 2.0), P(0.6 * R, 1.0), P(R, -3.0), P(0.8 * R, -10.0)],
                         girth=(0.34, 0.2), design="rib", step=3.0, sway={"dir": "radial", "amp": 0.6, "waves": 0.4}))
    fore = K.grown(f"Vane{k}", f"Seam{k}", [P(0.8 * R, -10.0), P(18.0, -22.0), P(30.0, -40.0), P(38.0, -62.0)],
                   girth=(0.8, 0.3), design="spar", step=3.0, sway={"dir": [1, 0, 0], "amp": 1.2, "waves": 0.5})
    aft = K.grown(f"Hem{k}", f"Vane{k}", [P(38.0, -62.0), P(22.0, -52.0), P(10.0, -50.0), P(0.6, -54.0)],
                  girth=(0.4, 0.2), design="vein", step=3.0, sway={"dir": [1, 0, 0], "amp": 1.2, "waves": 0.5, "phase": 0.4})
    limbs += [fore, aft]
    membranes.append({"name": f"Fin{k}", "a": f"Vane{k}", "b": f"Hem{k}", "across": 3})
    for i, t in enumerate((0.45, 0.75)):
        at, axis = K.along(fore, t)
        prisms.append({"name": f"Vane{k}{i}", "spindle": f"Vane{k}", "kind": "health", "at": at, "size": [0.7, 3.0, 6.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Point", "kind": "danger", "role": "stinger", "at": [0, 0, -L + 3.0], "size": [0.6, 0.6, 9.0], "axis": [0, 0, 1]})
ring = ["Line0", "Seam0", "Line1", "Seam1"]
for i, a in enumerate(ring):
    membranes.append({"name": f"Skin{i}", "a": a, "b": ring[(i + 1) % 4], "across": 2})

PART = member("SeaHydraFluke", N, limbs, prisms, membranes,
              premise="The end of the hydra's tail: a great spade of a fin, swept into two points, and the sting.",
              feel="It lashes the sting as the beast turns.", rear=L, nest=NEST)
