"""ScorpionManus: one bead of the scorpion's hand (the manus, the swollen palm the pincer grows from): a fat, smooth
barrel of staves, open at both ends and not waisted, so three of them nest into ONE great swollen palm.

THE REAL ANIMAL: the pedipalp's chela is a swollen, keeled box (the manus, or palm) carrying the fixed finger, with
the movable finger hinged to it; in many scorpions the manus is far wider than the arm that holds it.
THE HYPERSEA'S: eight staves round a keel (N = 4), full-bellied from end to end and nested, so the colony's
three hand beads read as one palm, not a string of beads; the four ridge staves carry low, flat plates (the keels).
EXAGGERATED (chosen): a palm as wide as the body, so the pincers are the heaviest shape on the creature.
"""
from _env import K, member, staves, skin

N = 4
L = 22.0
prisms, membranes = [], []
flex = {"dir": "radial", "amp": 0.6, "waves": 0.4}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -14.0], [0, 0, -L]], girth=(0.8, 0.6), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
SHAPES = [
    (45.0, [(1.0, 2.4), (14.0, 0.4), (17.5, -8.0), (17.5, -15.0), (15.0, -L)], [0.62, 0.86]),     # the keels, full-bellied
    (0.0, [(1.0, 2.0), (12.5, 0.2), (15.5, -8.0), (15.5, -15.0), (13.0, -L)], [0.62]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 3.6, 5.0), step=2.2, sway=flex)
skin(N, SHAPES, membranes, across=2)

PART = member("ScorpionManus", N, [keel] + wall, prisms, membranes,
              premise="A bead of the scorpion's palm: a fat, smooth barrel that nests into the next, so the hand reads as one swollen palm.",
              feel="It clenches.", rear=L - 2.0, nest=3.0)
