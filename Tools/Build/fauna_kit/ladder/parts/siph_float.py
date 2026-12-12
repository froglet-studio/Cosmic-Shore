"""SiphFloat: the siphonophore's gas float (the pneumatophore): a small bright bulb that leads the colony.

THE REAL ANIMAL: a physonect siphonophore (Nanomia) is led by a gas-filled float a few millimetres long; the whole
colony hangs and swims behind it.
THE HYPERSEA'S: four staves closing a teardrop round the stem's first reach.
"""
from _env import K, member, staves, skin

N = 4
prisms, membranes = [], []
stem = K.grown("Stem", None, [[0, 0, 2.6], [0, 0, -5.0], [0, 0, -12.0], [0, 0, -19.0]], girth=(0.7, 0.6), design="core", step=1.6,
               sway={"dir": [1, 0, 0], "amp": 0.8, "waves": 0.5})
SHAPES = [(0.0, [(1.0, 2.4), (6.6, 1.0), (9.0, -5.0), (6.4, -12.0), (1.2, -17.0)], [0.46, 0.62, 0.78])]
wall = staves(N, "Stem", SHAPES, prisms, plate=(0.6, 2.4, 3.4), sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
skin(N, SHAPES, membranes, across=3)

PART = member("SiphFloat", N, [stem] + wall, prisms, membranes,
              premise="The siphonophore's float: a bulb of gas that leads the colony.",
              feel="It bobs, and leads.", rear=19.0)
