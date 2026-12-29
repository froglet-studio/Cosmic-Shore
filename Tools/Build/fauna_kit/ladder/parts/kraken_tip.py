"""KrakenTip: the mantle's apex: a cone that cuts the water, with the two fins.

THE REAL ANIMAL: a squid swims mantle first; the apex is a point, and two fins on it steer and hover. A giant
squid's fins are small and rounded, a fifth of the mantle long.
THE HYPERSEA'S: the cone leads its own crystal (a member may); the two fins are the body's N = 2, each a leading
edge and a hind edge with a membrane between, rippling.
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, fins = [], [], []
pen = K.grown("Pen", None, [[0, 0, 2.6], [0, 0, -8.0], [0, 0, -19.0], [0, 0, -30.0]], girth=(0.8, 0.8), design="core", step=1.6,
              sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
prow = K.grown("Prow", "Pen", [[0, 0, 2.6], [0, 0, 11.0], [0, 0, 20.0], [0, 0, 29.0]], girth=(0.8, 0.4), design="rib", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4, "phase": 0.5})
CONE = [(0.9, 28.0), (8.0, 15.0), (15.4, 0.0), (21.4, -15.0), (24.6, -30.0)]
SHAPES = [
    (90.0, CONE, [0.74, 0.9]),             # the fin's own stave
    (0.0, CONE, [0.66, 0.8, 0.94]),
    (45.0, CONE, [0.7, 0.9]),
    (135.0, CONE, [0.7, 0.9]),
]
wall = staves(N, "Prow", SHAPES, prisms, plate=(0.8, 4.4, 5.6), step=3.6, sway={"dir": "radial", "amp": 1.0, "waves": 0.5})
skin(N, SHAPES, membranes, across=2)
ripple = {"dir": [0, 1, 0], "amp": 3.0, "waves": 1.5, "pow": 1.0}
for k, a in enumerate(K.angles(N, phase=180.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rib = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(rib, 0.14)[0])
    r1, z1 = K.rz(K.along(rib, 0.84)[0])
    lead = K.grown(f"Lead{k}", rib["name"], [P(r0, z0), P(34.0, 20.0), P(62.0, 4.0), P(86.0, -14.0), P(95.0, -34.0)],
                   girth=(0.5, 0.14), design="rib", step=4.2, sway=ripple)
    hind = K.grown(f"Hind{k}", rib["name"], [P(r1, z1), P(44.0, -31.0), P(72.0, -34.0), P(95.0, -34.0)],
                   girth=(0.3, 0.1), design="frond", step=4.4, sway=dict(ripple, phase=0.8))
    fins += [lead, hind]
    membranes.append({"name": f"Fin{k}", "a": f"Lead{k}", "b": f"Hind{k}", "across": 3})
    at, axis = K.along(lead, 0.9)
    prisms.append({"name": f"Vane{k}", "spindle": f"Lead{k}", "kind": "health", "at": at, "size": [0.8, 3.6, 5.0], "axis": axis})

PART = member("KrakenTip", N, [pen, prow] + wall + fins, prisms, membranes,
              premise="The point of the kraken's mantle and the two fins it steers with.",
              feel="A point that parts the water.", rear=30.0)
