"""FlyingFishHead: the flying fish's head: a short blunt snout and two great round orbs bulging from its sides.

THE REAL ANIMAL (Exocoetidae): a short, blunt, rounded head with a small mouth and very large eyes (a surface
fish that sees through the air in flight as well as in water; their corneas are flattened for both, from memory,
not looked up); a gill cover's curved edge behind each eye.
THE HYPERSEA'S: the member is set in the colony FACING THE TAIL, so its crystal sits at the nape, where the body's
torpedo begins, and everything it grows "behind" its heart (the snout, the orbs) points the way the colony swims. So
the snout carries prisms (law L1). The orbs lie in the colony's ICON PLANE with the fin-wings and the fork, and stand
proud of the head's outline: EXAGGERATED (a real eye sits inside the head's profile), so from above the head is the
first thing seen, and big enough to own its noun.
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, limbs = [], [], []
nod = {"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3}
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -8.0], [0, 0, -16.0], [0, 0, -23.0]], girth=(0.9, 0.6), design="core", step=3.0, sway=nod)
nape = K.grown("Nape", "Keel", [[0, 0, 2.4], [0, 0, 7.0], [0, 0, 12.0]], girth=(0.7, 0.5), design="vein", step=2.0, sway=nod)
SHAPES = [
    (-90.0, [(1.0, 12.0), (7.0, 9.0), (8.8, 4.0), (9.2, -2.0), (9.0, -10.0), (7.0, -17.0), (3.4, -22.0), (0.8, -23.4)], [0.55, 0.78]),   # in the icon plane
    (0.0, [(1.0, 12.0), (6.4, 9.0), (8.0, 4.0), (8.4, -2.0), (8.2, -10.0), (6.4, -17.0), (3.0, -22.0), (0.8, -23.4)], [0.6, 0.82]),     # across it
    (45.0, [(1.0, 11.6), (6.6, 8.6), (8.4, 3.6), (8.8, -2.0), (8.6, -10.0), (6.6, -17.0), (3.2, -22.0), (0.8, -23.4)], [0.72]),
    (135.0, [(1.0, 11.6), (6.6, 8.6), (8.4, 3.6), (8.8, -2.0), (8.6, -10.0), (6.6, -17.0), (3.2, -22.0), (0.8, -23.4)], []),
]
wall = staves(N, "Nape", SHAPES, prisms, plate=(0.6, 2.2, 3.2), design="rib", step=2.4, sway=nod)
skin(N, SHAPES, membranes, across=2)
look = {"dir": "radial", "amp": 0.3, "waves": 0.2}
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    flank = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(flank, 0.5)[0])
    # the orb: a great ring bulging from the flank, and an inner ring (the lens) with skin between
    orb = K.grown(f"Orb{k}", flank["name"], [P(r0, z0), P(10.8, z0 + 0.2), P(12.8, z0 - 1.8), P(13.0, z0 - 4.8), P(11.4, z0 - 7.0),
                                             P(9.2, z0 - 7.2), P(r0 - 0.8, z0 - 6.0)], girth=(0.9, 0.7), design="rib", step=1.6, sway=look)
    lens = K.grown(f"Lens{k}", f"Orb{k}", [P(10.8, z0 + 0.2), P(10.6, z0 - 2.0), P(10.8, z0 - 4.2), P(10.4, z0 - 6.0), P(9.2, z0 - 7.2)],
                   girth=(0.5, 0.4), design="rib", step=1.6, sway=look)
    limbs += [orb, lens]
    membranes.append({"name": f"Iris{k}", "a": f"Orb{k}", "b": f"Lens{k}", "across": 2})
    for i, s in enumerate((0.3, 0.68)):
        at, axis = K.along(orb, s)
        prisms.append({"name": f"Orb{k}_{i}", "spindle": f"Orb{k}", "kind": "health", "at": at, "size": [0.6, 2.0, 3.0], "axis": axis})
    # the gill cover's curved edge, behind the orb (toward the body: this member's +z)
    g0 = K.along(K.find(wall, f"Stave2_{k}"), 0.18)[0]
    gr, gz = K.rz(g0)
    limbs.append(K.grown(f"Cover{k}", f"Stave2_{k}", [g0, K.polar(gr + 0.8, a + 0.5, gz + 1.6), K.polar(gr + 0.6, a + 1.1, gz + 2.2)],
                         girth=(0.4, 0.25), design="vein", step=1.2, sway=look))

PART = member("FlyingFishHead", N, [keel, nape] + wall + limbs, prisms, membranes,
              premise="The flying fish's blunt head and its two great orbs, bulging from its sides, that see through water and air.",
              feel="A blunt dart's nose.", rear=0.0, nest=0.0)
