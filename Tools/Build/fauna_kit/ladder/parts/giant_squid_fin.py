"""GiantSquidFin: the point of the Giant Squid's mantle: a long cone that cuts the water, carrying the great diamond fin.

THE REAL ANIMAL: a squid swims mantle first; the mantle's apex is a point, and the paired fins on it steer, hover and
brake. Together, seen from above, the two fins and the apex make one arrowhead (in Architeuthis the fins are small and
rounded; in many oceanic squids, Thysanoteuthis and the ommastrephids, they are a broad rhombus).
THE HYPERSEA'S (exaggerated, the signature): the apex cone opens back to the full width of the mantle, and from it two
fins spread into ONE diamond nearly three mantles wide: its front point is the apex, its side points stand far out in
the icon plane (x), its rear edges run back into the mantle's flanks. A mid ray runs to each side point, so the fin
reads as a vane, not a sheet. Weight sits on the rim: plates down the leading edges, a heavy plate at each point.
"""
from _env import K, member, staves, skin

N = 2
L = 56.0                     # the cone's length behind its crystal: the next band joins here
prisms, membranes, fins = [], [], []
pen = K.grown("Pen", None, [[0, 0, 2.6], [0, 0, -18.0], [0, 0, -38.0], [0, 0, -L]], girth=(0.8, 0.8), design="core", step=5.0,
              sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
prow = K.grown("Prow", "Pen", [[0, 0, 2.6], [0, 0, 10.0], [0, 0, 18.0], [0, 0, 27.0]], girth=(0.8, 0.4), design="rib", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4, "phase": 0.5})
CONE = [(0.9, 26.0), (6.8, 16.0), (12.4, 4.0), (17.0, -10.0), (20.4, -25.0), (22.0, -40.0), (22.4, -L), (22.6, -74.0)]      # the wall runs on over the first band's spokes
SHAPES = [
    (90.0, CONE, [0.5]),                  # the fin's own stave, in the icon plane
    (30.0, CONE, [0.45, 0.88]),
    (150.0, CONE, [0.62, 0.95]),
]
wall = staves(N, "Prow", SHAPES, prisms, plate=(0.8, 4.0, 5.2), step=6.0, sway={"dir": "radial", "amp": 1.0, "waves": 0.5})
skin(N, SHAPES, membranes, across=2)
ripple = {"dir": [0, 1, 0], "amp": 2.6, "waves": 1.2, "pow": 1.0}
WING = (64.0, -20.0)         # each side point of the diamond (radius, z)
for k, a in enumerate(K.angles(N, phase=180.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rib = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(rib, 0.1)[0])
    r1, z1 = K.rz(K.along(rib, 0.8)[0])
    rm, zm = K.rz(K.along(rib, 0.52)[0])
    lead = K.grown(f"Lead{k}", rib["name"], [P(r0, z0), P(22.0, 11.0), P(43.0, -4.0), P(WING[0], WING[1])],
                   girth=(0.6, 0.3), design="rib", step=4.0, sway=ripple)
    ray = K.grown(f"Ray{k}", rib["name"], [P(rm, zm), P(36.0, -22.0), P(52.0, -21.0), P(WING[0] - 1.0, WING[1] - 0.4)],
                  girth=(0.3, 0.12), design="vein", step=4.0, sway=dict(ripple, phase=0.4))
    hind = K.grown(f"Hind{k}", rib["name"], [P(r1, z1), P(36.0, -45.0), P(51.0, -33.0), P(WING[0], WING[1])],
                   girth=(0.4, 0.2), design="frond", step=4.0, sway=dict(ripple, phase=0.8))
    fins += [lead, ray, hind]
    membranes.append({"name": f"FinFore{k}", "a": f"Lead{k}", "b": f"Ray{k}", "across": 2})
    membranes.append({"name": f"FinAft{k}", "a": f"Ray{k}", "b": f"Hind{k}", "across": 2})
    for i, t in enumerate((0.66, 0.8)):
        at, axis = K.along(lead, t)
        prisms.append({"name": f"Edge{k}_{i}", "spindle": f"Lead{k}", "kind": "health", "at": at, "size": [0.8, 3.4, 4.6], "axis": axis})
    at, axis = K.along(lead, 0.93)
    prisms.append({"name": f"Point{k}", "spindle": f"Lead{k}", "kind": "health", "at": at, "size": [1.0, 5.0, 6.4], "axis": axis})
    at, axis = K.along(hind, 0.55)
    prisms.append({"name": f"Hem{k}", "spindle": f"Hind{k}", "kind": "health", "at": at, "size": [0.8, 3.0, 4.2], "axis": axis})

PART = member("GiantSquidFin", N, [pen, prow] + wall + fins, prisms, membranes,
              premise="The point of the Giant Squid's mantle and the great diamond fin it steers and brakes with.",
              feel="An arrowhead that parts the water.", rear=L)
