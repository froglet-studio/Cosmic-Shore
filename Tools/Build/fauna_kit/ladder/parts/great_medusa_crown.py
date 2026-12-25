"""GreatMedusaCrown: the summit of the Great Medusa's bell: a high round cap of sixteen radial canals, skinned.

THE REAL ANIMAL: a scyphozoan medusa's bell is thickest at its summit (the jelly, mesoglea, is deepest there) and
radial canals run from the centre out to the margin (from memory, not looked up: Arai 1997, A Functional Biology of
Scyphozoa). A child draws: a dome.
THE HYPERSEA'S: the crown leads the colony (it swims bell first; there is no up). Sixteen staves run from the summit
to the rim of an octagon: eight end at a corner (angles 0, 45, 90 ...), eight at a facet's middle (22.5, 67.5 ...),
so the eight vault panels of the bell (parts/great_medusa_vault.py) carry the dome on down without a step.
"""
from _env import K, member, staves, skin

N = 4
APOTHEM = 41.5           # the cap's rim at a facet's middle, at scale 1 (516 u at the colony's bell scale)
CORNER = APOTHEM / 0.92388           # and at a corner: the octagon's circumradius
RIM_Z = -13.1            # a sphere of radius 72.4 (900 u): the cap is a true dome
prisms, membranes = [], []
pulse = {"dir": "radial", "amp": 1.0, "waves": 0.5}
core = K.grown("Core", None, [[0, 0, 2.6], [0, 0, -3.0], [0, 0, -8.0], [0, 0, -12.0]], girth=(1.2, 0.9), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.4})
apex = K.grown("Apex", "Core", [[0, 0, 2.6], [0, 0, 3.4], [0, 0, 4.2], [0, 0, 5.0]], girth=(1.0, 0.6), design="rib", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})


def dome(r_end):
    k = r_end / APOTHEM
    return [(0.8, 2.2), (15.0 * k, 0.6), (28.0 * k, -3.4), (36.0 * k, -7.6), (r_end, RIM_Z)]


SHAPES = [
    (-90.0, dome(CORNER), []),               # corners: 0, 90, 180, 270
    (-45.0, dome(CORNER), []),               # corners: 45, 135, ...
    (-67.5, dome(APOTHEM), [0.76, 0.92]),    # facets' middles: 22.5, 112.5, ...
    (-22.5, dome(APOTHEM), [0.76, 0.92]),    # 67.5, 157.5, ...
]
wall = staves(N, "Apex", SHAPES, prisms, plate=(0.8, 4.6, 5.0), step=4.8, sway=pulse, design="rib")
skin(N, SHAPES, membranes, across=2)

PART = member("GreatMedusaCrown", N, [core, apex] + wall, prisms, membranes,
              premise="The summit of the Great Medusa's bell: a high round cap that leads the colony.",
              feel="The whole dome swells and draws in.", rear=12.0, nest=0.0)
