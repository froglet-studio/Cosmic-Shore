"""SeaHydraBody: the deepest reach of the Ruby Hydra's massive trunk (two of them sit between the chest and the hips),
and `trunk`, the barrel all three trunk parts are drawn with: staves round a keel, skinned, plates down the flanks.

THE REAL ANIMAL: none (the hydra is a creature of story). A child draws one fat body that the necks and tail grow out
of: a heavy egg, deeper than it is long.
THE HYPERSEA'S: the trunk is deep across the icon plane's travel line (y, the plane the necks fan in) and a little
narrower out of it, so from the side it is a great egg the five necks erupt from, and from above a broad lens.
"""
from _env import K, member, staves, skin


def trunk(name, L, deep, wide, plates, nest, premise, feel):
    prisms, membranes = [], []
    keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -L / 3], [0, 0, -2 * L / 3], [0, 0, -L]], girth=(1.0, 0.9), design="core", step=4.0,
                   sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
    diag = [(0.5 * (a[0] + b[0]) * (1.0 if i == 0 else 1.06), a[1]) for i, (a, b) in enumerate(zip(deep, wide))]
    shapes = [(0.0, deep, plates[0]), (90.0, wide, plates[1]), (45.0, diag, plates[2]), (135.0, diag, plates[3])]
    wall = staves(2, "Keel", shapes, prisms, plate=(0.6, 3.6, 6.4), design="rib", step=4.0, sway={"dir": "radial", "amp": 0.3, "waves": 0.3})
    skin(2, shapes, membranes, across=3)
    return member(name, 2, [keel] + wall, prisms, membranes, premise=premise, feel=feel, rear=L, nest=nest)


L = 36.0
DEEP = [(0.8, 2.6), (26.0, 2.0), (36.5, -1.0), (37.5, -12.0), (38.0, -24.0), (36.5, -L)]
WIDE = [(0.8, 2.2), (18.0, 1.8), (25.5, -1.0), (26.0, -12.0), (26.5, -24.0), (25.5, -L)]
PART = trunk("SeaHydraBelly", L, DEEP, WIDE, ([0.64, 0.8], [0.55, 0.72], [0.62], [0.62]), 8.0,
             "The deepest reach of the hydra's trunk: a stiff barrel the fins pull against.", "A heavy, steady hull.")
