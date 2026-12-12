"""LeviathanHead: the front of the leviathan: the wide mouth, the two cephalic lobes curling forward either side
of it, and the first band of the flat trunk.

THE REAL ANIMAL: a manta's mouth is terminal and very wide, at the front of the head; either side of it a cephalic
lobe (the "horn") unrolls forward to funnel water and plankton in, and rolls up into a spiral when it cruises
(from memory, not looked up). A child draws two horns at the front of the diamond.
THE HYPERSEA'S: the two lobes stand at the flanks (N = 2) and curl forward and in round the Etherion; the lips run
from the root of one lobe across to the other, one above, one below, so the mouth is a wide oval between the horns.
Behind them the trunk begins, flat, with plates along its ridges.
"""
from _env import K, member, staves, skin

N = 2
L = 60.0
LEAD = 58.0       # how far the lobes reach ahead of the crystal: big paddles, each about as long as the head is half wide
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -18.0], [0, 0, -38.0], [0, 0, -L]], girth=(1.6, 1.3), design="vein", step=6.0,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
SHAPES = [
    (90.0, [(1.0, 2.4), (34.0, 2.0), (48.0, -10.0), (54.0, -34.0), (54.0, -L)], []),                   # the flank, widening into the trunk
    (0.0, [(1.0, 2.4), (8.0, 1.6), (12.0, -10.0), (14.0, -34.0), (13.0, -L)], [0.5, 0.7, 0.9]),        # the ridge
    (58.0, [(1.0, 2.4), (16.0, 1.6), (26.0, -10.0), (31.0, -34.0), (31.0, -L)], [0.6, 0.85]),
    (-58.0, [(1.0, 2.4), (16.0, 1.6), (26.0, -10.0), (31.0, -34.0), (31.0, -L)], [0.6, 0.85]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(4.0, 0.7, 3.2), design="vein", step=9.0, sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
skin(N, SHAPES, membranes, across=2)
furl = {"dir": "radial", "amp": 2.4, "waves": 0.5, "pow": 1.4}
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    sg = 1.0 if k == 0 else -1.0                         # the turn by half a circle: (x, y) -> (-x, -y)
    # the lobe: out from the keel through the flank, forward past the mouth, then curling in toward the axis (a horn);
    # its foremost point is a stated point with level neighbours, so the wire leads by exactly LEAD
    lobe = K.grown(f"Lobe{k}", "Keel", [[0, 0, -2.0], P(24.0, -1.0), P(46.0, 4.0), P(54.0, 20.0), P(54.0, 38.0), P(48.0, 52.0),
                                        P(38.0, LEAD), P(30.0, 52.0), P(28.0, 46.0)],
                   girth=(1.8, 0.5), design="spar", step=7.0, sway=furl)
    inner = K.grown(f"Furl{k}", "Keel", [[0, 0, -4.0], P(16.0, -3.0), P(28.0, 2.0), P(32.0, 14.0), P(30.0, 30.0), P(28.0, 44.0)],
                    girth=(0.9, 0.3), design="vein", step=5.0, sway=dict(furl, phase=0.6))
    membranes.append({"name": f"LobeWeb{k}", "a": f"Lobe{k}", "b": f"Furl{k}", "across": 2})
    # the lips: one arc over the axis (k = 0) or under it (k = 1), from one lobe's root to the other's
    X = lambda x, y, z, sg=sg: [sg * x, sg * y, z]
    lip = K.grown(f"Lip{k}", "Keel", [[0, 0, 2.0], X(0, 8.0, 6.0), X(16.0, 9.0, 7.0), X(26.0, 6.0, 6.0), X(30.0, 1.0, 4.0)],
                  girth=(1.0, 0.8), design="vein", step=3.0, sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.4})
    lip2 = K.grown(f"Lap{k}", f"Lip{k}", [X(0, 8.0, 6.0), X(-16.0, 9.0, 7.0), X(-26.0, 6.0, 6.0), X(-30.0, 1.0, 4.0)],
                   girth=(1.0, 0.8), design="vein", step=3.0, sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.4})
    limbs += [lobe, inner, lip, lip2]

PART = member("LeviathanHead", N, [keel] + wall + limbs, prisms, membranes,
              premise="The leviathan's head: a mouth wide as a gate, a horn curling forward either side of it.",
              feel="It opens and the sea goes in.", rear=L, nest=0.0)
