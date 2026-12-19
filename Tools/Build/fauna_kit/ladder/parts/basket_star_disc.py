"""BasketStarDisc: a fifth of a basket star's disc: one radial shield, from the mouth out to an arm's root.

THE REAL ANIMAL: a basket star's disc is small beside its arms (a few cm across, the arms reaching to 70 cm), a
soft pentagon stiffened by five pairs of raised radial shields that run from the centre out to each arm.
THE HYPERSEA'S: one member a fifth: a keel from the mouth out to the arm, a puffed lozenge of staves and skin round
it (wide across the disc, low above and below it), the shield's plates along its rim. Five of them meet at the
centre, crystals leading inward.
"""
from _env import K, member, staves, skin

N = 2
L = 40.0
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -12.0], [0, 0, -26.0], [0, 0, -L]], girth=(1.0, 0.8), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
SHAPES = [
    (-90.0, [(1.0, 2.4), (11.0, -4.0), (20.0, -15.0), (19.0, -27.0), (10.0, -36.0), (5.0, -L)], [0.3, 0.5, 0.7, 0.88]),    # across the disc: the shield's rim
    (0.0, [(1.0, 2.4), (5.0, -6.0), (8.0, -18.0), (7.0, -30.0), (4.4, -L)], [0.55]),                                           # above and below: a low dome
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.9, 3.6, 5.0), step=1.8, sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
skin(N, SHAPES, membranes, across=3)

PART = member("BasketStarDisc", N, [keel] + wall, prisms, membranes,
              premise="A fifth of the basket star's small disc: a radial shield from the mouth out to an arm's root.",
              feel="The still centre the arms turn round.", rear=L, nest=0.0)
