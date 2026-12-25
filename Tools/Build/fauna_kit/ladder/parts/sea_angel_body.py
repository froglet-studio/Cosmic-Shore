"""SeaAngelBody: the halo angel's body: a small round head, a pinched neck and a teardrop trunk that swells behind the
neck and tapers to a point, one closed skin of staves.

THE REAL ANIMAL (Clione limacina, the sea angel): a naked pteropod snail a few centimetres long; a rounded head set
off by a neck, a body shaped like a teardrop or a candle flame, translucent, the dark viscera showing through it
(from memory, not looked up). A child draws: a teardrop with a round head on top.
THE HYPERSEA'S: the head, neck and trunk are ONE member so the body reads as one closed skin (the ladder's lesson: a
soft animal is one skin and few members, never a row of rings). The crystal sits at the neck; the head is wire that
leads it. Its widest line (the flank, angle 0) lies in the icon plane, where the wings spread.
"""
from _env import K, member, staves, skin

N = 2
L = 112.0
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 0.0], [0, 0, -40.0], [0, 0, -80.0], [0, 0, -L]], girth=(1.0, 0.6), design="spar",
               step=6.0, sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.3})
brow = K.grown("Brow", "Keel", [[0, 0, 0.0], [0, 0, 15.0], [0, 0, 29.5]], girth=(0.8, 0.6), design="rib", step=4.0,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
FLANK = [(1.0, 30.0), (11.0, 28.2), (17.4, 20.5), (17.6, 10.5), (12.4, 2.4), (12.6, -5.0), (19.0, -16.0), (25.6, -32.0),
         (26.0, -50.0), (20.6, -72.0), (11.0, -94.0), (2.4, -L)]
def scaled(pts, k):
    return [(max(1.0, r * k), z) for r, z in pts]
SHAPES = [
    (-90.0, FLANK, [0.42, 0.56, 0.7, 0.84]),                 # the flank, in the icon plane: the outline the wings spring from
    (0.0, scaled(FLANK, 0.86), [0.5, 0.66, 0.82]),            # across the icon plane: a little slimmer, so the body is round-ish
]
wall = staves(N, "Brow", SHAPES, prisms, plate=(0.6, 2.6, 3.8), design="rib", girth=(0.45, 0.3), step=4.4,
              sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
skin(N, SHAPES, membranes, across=2)

# the wing buds: two small round lobes at the neck, in the icon plane, so the body alone (one crystal) is already a
# little sea angel; the wing members lie over them when they join
row = {"dir": [0, 1, 0], "amp": 1.2, "waves": 0.5, "pow": 1.4}
buds = []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    flank = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(flank, 0.28)[0])
    r1, z1 = K.rz(K.along(flank, 0.36)[0])
    lead = K.grown(f"Bud{k}", flank["name"], [P(r0, z0), P(r0 + 9.0, z0 + 1.0), P(r0 + 20.0, z0 - 0.5), P(r0 + 28.0, z0 - 4.0), P(r0 + 30.0, z0 - 10.0)],
                   girth=(0.5, 0.35), design="spar", step=3.0, sway=row)
    hind = K.grown(f"BudHind{k}", flank["name"], [P(r1, z1), P(r1 + 9.0, z1 - 2.0), P(r1 + 19.0, z1 - 2.5), P(r0 + 30.0, z0 - 10.0)],
                   girth=(0.4, 0.3), design="vein", step=3.0, sway=dict(row, phase=0.3))
    buds += [lead, hind]
    membranes.append({"name": f"Bud{k}", "a": lead["name"], "b": hind["name"], "across": 2})
    at, axis = K.along(lead, 0.75)
    prisms.append({"name": f"Bud{k}", "spindle": lead["name"], "kind": "health", "at": at, "size": [0.5, 2.0, 3.0], "axis": axis})

PART = member("SeaAngelBody", N, [keel, brow] + wall + buds, prisms, membranes,
              premise="The halo angel's body: a round head, a pinched neck and a teardrop trunk, one clear skin.",
              feel="Still at the centre while the wings row.", rear=L, nest=4.0)
