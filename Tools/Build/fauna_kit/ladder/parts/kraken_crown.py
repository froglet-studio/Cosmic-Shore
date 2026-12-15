"""KrakenCrown: the kraken's head: a neck inside the mantle's collar, two great lenses, and the ring its arms grow from.

THE REAL ANIMAL: a giant squid's head carries the largest eyes of any animal (27 cm), and a ring of eight arms and
two tentacles round the beak.
THE HYPERSEA'S: ten staves from the neck out to the ring: eight end where an arm begins, two (in the fins' plane)
carry the lenses and end where a tentacle begins.
"""
from _env import K, member, staves

N = 2
prisms = []
stem = K.grown("Stem", None, [[0, 0, 2.6], [0, 0, -11.0], [0, 0, -23.0], [0, 0, -36.0]], girth=(0.9, 0.7), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.4})
ARM = [(1.0, 2.0), (10.0, 0.0), (15.0, -8.0), (14.0, -22.0), (17.0, -36.0)]
SHAPES = [(off, ARM, [0.62, 0.86]) for off in (22.5, 67.5, 112.5, 157.5)]
SHAPES.append((90.0, [(1.0, 2.4), (11.0, 1.0), (18.0, -7.0), (17.5, -20.0), (8.0, -36.0)], [0.9]))       # the lens stave: bulges, then turns in to the tentacle's root
wall = staves(N, "Stem", SHAPES, prisms, plate=(0.8, 4.0, 5.4), step=2.0, sway={"dir": "radial", "amp": 0.8, "waves": 0.4})
for k, a in enumerate(K.angles(N, phase=180.0)):
    side = K.find(wall, f"Stave4_{k}")
    at, axis = K.along(side, 0.58)
    prisms.append({"name": f"Lens{k}", "spindle": side["name"], "kind": "health", "at": at, "size": [1.0, 10.0, 10.0], "axis": axis})

PART = member("KrakenCrown", N, [stem] + wall, prisms,
              premise="The kraken's head: two great lenses and the ring of arms.",
              feel="It watches as it turns.", rear=36.0, nest=6.6)
ARM_RING, TENTACLE_RING = 17.0, 8.0      # where the arms and the tentacles leave it, at scale 1 (colonies/kraken.py)
