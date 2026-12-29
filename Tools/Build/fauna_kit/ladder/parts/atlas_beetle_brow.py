"""AtlasBeetleBrow: the small head and the long middle horn that rises from it, the colony's one sting at its point.

THE REAL ANIMAL: the third horn stands on the head itself, so a male closes it against the two on the shield like a
pincer to lift a rival off a branch (from memory, not looked up). The jaws are small: it drinks sap.
THE HYPERSEA'S: set FACING THE TAIL, so the skull and then the horn point the way the beetle travels.
"""
from _env import K, member, staves, skin

N = 2
L = 88.0
prisms, membranes, limbs = [], [], []
stiff = {"dir": [0, 1, 0], "amp": 0.6, "waves": 0.3, "pow": 1.3}
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -8.0], [0, 0, -20.0]], girth=(1.0, 0.9), design="core", step=1.9, sway=stiff)
SHAPES = [(0.0, [(1.0, 2.2), (7.5, -1.0), (8.0, -9.0), (4.2, -20.0), (3.4, -46.0), (0.3, -L)], [0.3, 0.55, 0.75]),
          (90.0, [(1.0, 2.2), (11.0, -1.0), (12.0, -9.0), (4.6, -20.0), (3.6, -46.0), (0.3, -L)], [0.3, 0.55, 0.75])]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.8, 2.2, 4.6), design="rib", girth=(0.46, 0.16), sway=stiff, step=1.8)
skin(N, SHAPES, membranes, across=3)
horn = K.grown("Horn", "Keel", [[0, 0, -20.0], [0, 0, -44.0], [0, 0, -70.0], [0, 0, -L - 6.0]], girth=(1.0, 0.2), design="spar", step=1.9, sway=stiff)
limbs.append(horn)
prisms.append({"name": "Sting", "spindle": "Horn", "kind": "danger", "role": "stinger", "at": [0, 0, -L - 10.0], "size": [0.6, 0.6, 8.0], "axis": [0, 0, 1]})
for k, a in enumerate(K.angles(N, phase=0.0)):      # the clubbed feelers, one each side of the skull
    P = lambda r, z, a=a: K.polar(r, a, z)
    root = K.find(wall, f"Stave1_{k}")
    r0, z0 = K.rz(K.along(root, 0.1)[0])      # at the skull's back corner: halfway up the horn they made it a weevil's snout
    limbs.append(K.grown(f"Feeler{k}", root["name"], [K.along(root, 0.1)[0], P(r0 + 6.0, z0 - 1.0), P(r0 + 10.0, z0 + 3.0)], girth=(0.4, 0.5),
                         design="frond", step=1.8, sway={"dir": "radial", "amp": 1.4, "waves": 0.4}))

PART = member("AtlasBeetleBrow", N, [keel] + wall + limbs, prisms, membranes,
              premise="The beetle's head and its long middle horn, the sting at the point.", feel="A lance couched.", rear=L, nest=0.0)
