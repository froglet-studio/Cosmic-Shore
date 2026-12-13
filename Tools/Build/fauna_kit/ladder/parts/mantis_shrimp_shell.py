"""MantisShrimpShell: the mantis shrimp's carapace: a long armoured shield over the fore-body, a rostral plate at its
nose, plated all round.

THE REAL ANIMAL: a stomatopod's carapace covers the head and the front of the thorax; ahead of it a small movable
rostral plate sits between the eyestalks; the raptorial arms fold beneath it. A child draws: a long rounded box at the
front of the body.
THE HYPERSEA'S: with no up, the shield goes all the way round (four pairs of staves), narrow at the nose and widest
at its rear rim, where the first body segment nests inside it. The rostrum is a short plated spar that leads the
crystal (a member may).
"""
from _env import K, member, staves, skin

N = 4
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -16.0], [0, 0, -26.0]], girth=(0.9, 0.7), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
# the rostral plate: a short spar ahead of the shield's nose; the shield's staves spring from it
rostrum = K.grown("Rostrum", None, [[0, 0, 2.6], [0, 0, 9.0], [0, 0, 16.0]], girth=(1.6, 0.4), design="spar", step=1.4,
                  sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
SHAPES = [
    (0.0, [(1.0, 9.0), (8.0, 6.0), (13.0, -1.0), (15.6, -11.0), (17.0, -22.0), (16.4, -26.0)], [0.5, 0.68, 0.86]),
    (45.0, [(1.0, 8.0), (7.0, 4.6), (12.0, -2.0), (14.6, -12.0), (16.0, -22.0), (15.4, -26.0)], [0.6, 0.86]),
]
wall = staves(N, "Rostrum", SHAPES, prisms, plate=(0.7, 3.4, 4.8), step=1.6)
skin(N, SHAPES, membranes, across=3)

PART = member("MantisShrimpShell", N, [keel] + wall + [rostrum], prisms, membranes,
              premise="The mantis shrimp's carapace: a long shield over the fore-body, its arms folded beneath.",
              feel="A hard watchful box.", rear=26.0)
