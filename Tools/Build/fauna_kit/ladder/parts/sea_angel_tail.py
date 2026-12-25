"""SeaAngelTail: the point of the halo angel's teardrop: a slim cone of staves that runs the body on to a fine tip,
and the colony's sting trailing from it.

THE REAL ANIMAL (Clione limacina): the body narrows behind to a blunt point, like a candle flame (from memory, not
looked up). DELIBERATELY BONKERS: the sting at the tip (Clione has none).
THE HYPERSEA'S: drawn out longer and finer than the animal's, so the whole body is a flame or a falling drop; its
front nests deep inside the trunk's own taper so the outline runs on with no waist.
"""
from _env import K, member, staves, skin

N = 2
L = 54.0
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 0.0], [0, 0, -20.0], [0, 0, -40.0], [0, 0, -L]], girth=(0.7, 0.3), design="spar", step=3.0,
               sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.4, "pow": 1.5})
brow = K.grown("Brow", "Keel", [[0, 0, 0.0], [0, 0, 2.0], [0, 0, 4.0]], girth=(0.6, 0.5), design="rib", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.2, "waves": 0.3})
FLANK = [(1.0, 4.4), (8.4, 3.0), (8.6, -8.0), (6.4, -22.0), (3.6, -38.0), (0.8, -L)]
SHAPES = [(-90.0, FLANK, [0.4, 0.62]), (-30.0, [(max(0.8, r * 0.9), z) for r, z in FLANK], [0.5]),
          (30.0, [(max(0.8, r * 0.9), z) for r, z in FLANK], [0.72])]
wall = staves(N, "Brow", SHAPES, prisms, plate=(0.5, 2.0, 3.0), design="rib", girth=(0.35, 0.2), step=3.4,
              sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
skin(N, SHAPES, membranes, across=2)
tip = K.grown("Tip", "Keel", [[0, 0, -L + 2.0], [0, 0, -L - 2.0], [0, 0, -L - 6.0]], girth=(0.4, 0.2), design="whip", step=1.2,
              sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.4})
prisms.append({"name": "Sting", "spindle": "Tip", "kind": "danger", "role": "stinger", "at": [0, 0, -L - 6.0], "size": [0.5, 0.5, 6.0],
               "axis": [0, 0, 1]})

PART = member("SeaAngelTail", N, [keel, brow, tip] + wall, prisms, membranes,
              premise="The point of the halo angel's teardrop, drawn out fine like a candle flame.",
              feel="A slow trailing sway behind each stroke.", rear=L, nest=10.0)
