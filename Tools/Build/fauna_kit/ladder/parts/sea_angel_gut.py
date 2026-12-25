"""SeaAngelGut: the halo angel's viscera, seen through its clear body: a small bright spindle inside the trunk.

THE REAL ANIMAL (Clione limacina): the body is transparent and the gut and gonad show through as an orange-red mass
in the middle of the trunk (from memory, not looked up): the "heart" every photograph shows.
THE HYPERSEA'S: a member that hangs INSIDE the trunk's skin, a lens of four staves well clear of the wall, so the
wire body reads as glass with something glowing inside.
"""
from _env import K, member, staves, skin

N = 2
L = 40.0
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 0.0], [0, 0, -20.0], [0, 0, -L]], girth=(0.9, 0.5), design="core", step=2.4,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
brow = K.grown("Brow", "Keel", [[0, 0, 0.0], [0, 0, 1.5], [0, 0, 3.0]], girth=(0.6, 0.5), design="rib", step=1.0,
               sway={"dir": [0, 1, 0], "amp": 0.2, "waves": 0.3})
FLANK = [(1.0, 3.4), (6.0, 2.0), (10.6, -6.0), (11.8, -15.0), (9.6, -26.0), (4.6, -35.0), (0.8, -L)]
SHAPES = [(-90.0, FLANK, [0.35, 0.55, 0.75]), (0.0, [(max(0.8, r * 0.85), z) for r, z in FLANK], [0.45, 0.65])]
wall = staves(N, "Brow", SHAPES, prisms, plate=(0.6, 2.2, 3.2), design="rib", girth=(0.4, 0.25), step=2.4,
              sway={"dir": "radial", "amp": 0.5, "waves": 0.4})
skin(N, SHAPES, membranes, across=2)

PART = member("SeaAngelGut", N, [keel, brow] + wall, prisms, membranes,
              premise="The halo angel's viscera, glowing through its clear trunk.",
              feel="A slow pulse at the centre.", rear=L, nest=0.0)
