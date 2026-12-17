"""WhaleBrow: the whale's head: a bullet of two arched jaws hung with a baleen comb, and the nape behind them.

THE REAL ANIMAL: a right whale's head is a third of its body: a high arched upper jaw, baleen plates hanging from it
like a comb, a deep lip below. A child draws: a big blunt bow with a smiling mouth line.
THE HYPERSEA'S: with no up, the upper jaw and the lower are the same arch twice, so the head is a bullet that opens
along its two sides, combs facing each other across the gape; a lip runs along each side of the gape (the mouth
line). The arches spring from the nape's widest point, so head and trunk are one outline. They lead the crystal
(a member may); the cheeks and the nape carry the plates behind it.
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes = [], []
crown = K.grown("Crown", None, [[0, 0, 2.8], [0, 0, -8.0], [0, 0, -18.0], [0, 0, -28.0]], girth=(1.0, 0.7), design="core", step=1.6,
                sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 1.6), (12.6, -1.0), (17.0, -8.0), (17.8, -18.0), (17.4, -28.0)], [0.5, 0.68, 0.86]),       # the nape, behind each arch
    (90.0, [(1.0, 2.2), (11.6, 0.0), (16.4, -7.0), (17.6, -17.0), (17.4, -28.0)], [0.52, 0.7, 0.88]),      # the cheek, behind each lip
    (45.0, [(1.0, 1.2), (11.6, -1.6), (16.4, -9.0), (17.4, -19.0), (17.2, -28.0)], [0.58, 0.82]),
    (135.0, [(1.0, 1.2), (11.6, -1.6), (16.4, -9.0), (17.4, -19.0), (17.2, -28.0)], [0.58, 0.82]),
]
wall = staves(N, "Crown", SHAPES, prisms, plate=(0.7, 3.4, 4.6))
skin(N, SHAPES, membranes, across=3)
jaws = []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    inward = [-v for v in K.polar(1.0, a, 0.0)]
    nape = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(nape, 0.4)[0])
    # the jaw: from the nape's shoulder forward in one high arch to the snout, its baleen hanging inward across the gape
    jaws.append(K.grown(f"Arch{k}", nape["name"], [P(r0, z0), P(17.8, 2.0), P(17.6, 11.0), P(14.5, 20.0), P(8.0, 26.0), P(1.0, 28.0)],
                        girth=(0.6, 0.3), design="rib", step=1.4,
                        barbs={"count": 18, "length": [6.0, 12.0], "angle": 84.0, "sides": 1, "dir": inward, "flutter": 0.12, "from": 0.2, "to": 0.9},
                        sway={"dir": "radial", "amp": 1.6, "waves": 0.3, "pow": 1.2}))
for k, a in enumerate(K.angles(N, phase=180.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    cheek = K.find(wall, f"Stave1_{k}")
    r0, z0 = K.rz(K.along(cheek, 0.4)[0])
    # the lip: the cheek's line carried forward along the gape to the snout: the mouth line
    jaws.append(K.grown(f"Lip{k}", cheek["name"], [P(r0, z0), P(17.0, 2.0), P(16.2, 11.0), P(12.0, 20.0), P(1.2, 27.0)],
                        girth=(0.4, 0.2), design="vein", step=1.6, sway={"dir": "radial", "amp": 1.0, "waves": 0.3, "phase": 0.8}))

PART = member("WhaleBrow", N, [crown] + wall + jaws, prisms, membranes,
              premise="The whale's head: two arched jaws combed with baleen, straining the water it swims through.",
              feel="A great slow gape.", rear=28.0)
