"""LunaMothBody: one segment of the luna moth's body (head, thorax or abdomen by its scale): a furred barrel.

THE REAL ANIMAL: a luna moth's body is stout and covered in long white hair-scales; the thorax carries the four
wings, the abdomen tapers behind (from memory, not looked up).
THE HYPERSEA'S: with no up, the body is a barrel of staves all the way round a keel (N = 4), the staves toothed
(the "frond" design) so the outline reads furred, skinned between, armour plates on the staves. The colony strings
segments at scales by place: a small head, a big thorax, an abdomen tapering behind.
"""
from _env import K, member, staves, skin

N = 4
L = 24.0
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -15.0], [0, 0, -L]], girth=(0.9, 0.7), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 2.4), (8.0, 1.6), (11.5, -4.0), (12.0, -13.0), (10.0, -L)], [0.55, 0.75, 0.92]),
    (45.0, [(1.0, 1.6), (7.6, 0.6), (11.0, -5.0), (11.6, -14.0), (9.6, -L)], [0.6, 0.85]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.7, 3.0, 4.4), design="frond", girth=(0.4, 0.25), step=1.8,
              sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
skin(N, SHAPES, membranes, across=3)

PART = member("LunaMothBody", N, [keel] + wall, prisms, membranes,
              premise="A segment of the luna moth's furred body.",
              feel="Soft, and stout.", rear=L, nest=4.0)
