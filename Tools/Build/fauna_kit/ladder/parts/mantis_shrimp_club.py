"""MantisShrimpClub: the club: the swollen heel of the dactyl, folded back under the arm, and the dactyl's hooked
point that stings.

THE REAL ANIMAL: a peacock mantis shrimp (Odontodactylus scyllarus) smashes with the heel of its dactyl, a mineralised
club. Patek, Korff and Caldwell (2004, Nature 428:819) filmed the strike at about 23 m/s from a standstill, with
accelerations near 10^5 m/s^2, fast enough that the water boils into cavitation bubbles whose collapse hits the
prey a second time. A child draws: a big fist on a folded arm.
THE HYPERSEA'S: a near-spherical bulb of plated staves at the member's front (the heel), and the dactyl running on
behind it to a sting. Exaggerated: the heel twice the animal's girth for its arm, so the fist reads from across a
cell.
"""
from _env import K, member, staves, skin

N = 4
prisms, membranes = [], []
cock = {"dir": [0, 1, 0], "amp": 0.9, "waves": 0.4}
palm = K.grown("Palm", None, [[0, 0, 2.6], [0, 0, -10.0], [0, 0, -18.0], [0, 0, -25.0]], girth=(1.4, 1.0), design="spar", step=1.6, sway=cock)
SHAPES = [
    (0.0, [(1.0, 2.4), (7.4, 0.0), (11.0, -6.0), (11.2, -14.0), (8.0, -21.0), (2.0, -25.0)], [0.4, 0.6, 0.8]),
    (45.0, [(1.0, 2.0), (7.0, -0.4), (10.6, -6.4), (10.8, -14.0), (7.6, -21.0), (2.0, -25.0)], [0.56]),
]
wall = staves(N, "Palm", SHAPES, prisms, plate=(0.8, 4.0, 4.6), step=1.6, sway={"dir": "radial", "amp": 0.5, "waves": 0.3})
skin(N, SHAPES, membranes, across=3)
dactyl = K.grown("Dactyl", "Palm", [[0, 0, -24.0], [0, 0, -32.0], [0, 0, -44.0]], girth=(1.2, 0.4), design="spar", step=1.4, sway=cock)
for i, z in enumerate((-29.0, -34.5)):
    prisms.append({"name": f"Dactyl{i}", "spindle": "Dactyl", "kind": "health", "at": [0, 0, z], "size": [1.6, 1.6, 4.0], "axis": [0, 0, 1]})
prisms.append({"name": "Sting", "spindle": "Dactyl", "kind": "danger", "role": "stinger", "at": [0, 0, -41.0], "size": [0.6, 0.6, 6.0], "axis": [0, 0, 1]})

PART = member("MantisShrimpClub", N, [palm, dactyl] + wall, prisms, membranes,
              premise="The mantis shrimp's club: a fist of a heel that strikes at 23 m/s and boils the water it hits.",
              feel="The fastest punch in the sea.", rear=44.0)
