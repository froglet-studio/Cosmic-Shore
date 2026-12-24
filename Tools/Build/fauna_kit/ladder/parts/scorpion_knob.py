"""ScorpionKnob: one bead of the scorpion's tail (and of its swollen hand): a round barrel of keeled staves, waisted
at both ends, so a string of them reads as a jointed, segmented tail.

THE REAL ANIMAL: the metasoma, the scorpion's "tail", is five ring segments and the telson; each segment is a box of
armour with keels (carinae) running its length, joined to the next by a soft narrow joint, so the tail can arch over
the back. The pedipalp's hand (the manus) is the same kind of armoured, keeled, swollen box.
THE HYPERSEA'S: eight staves round a keel (N = 4), bulging in the middle and drawn in at both ends; the four ridge
staves stand out a little further and carry the plates (the carinae). The colony strings beads by place: the five
segments, each swelling and narrowing, the hand three beads that swell to the pincer.
"""
from _env import K, member, staves, skin

N = 4
L = 22.0
prisms, membranes = [], []
flex = {"dir": "radial", "amp": 0.8, "waves": 0.4}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -14.0], [0, 0, -L]], girth=(0.8, 0.6), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
SHAPES = [
    (45.0, [(1.0, 2.4), (9.0, 1.2), (15.5, -5.0), (16.5, -12.0), (12.0, -L)], [0.66, 0.86]),      # the keels (carinae)
    (0.0, [(1.0, 2.0), (8.0, 0.6), (13.0, -5.0), (14.0, -12.0), (10.5, -L)], [0.76]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.8, 3.6, 5.0), step=2.2, sway=flex)
skin(N, SHAPES, membranes, across=2)

PART = member("ScorpionKnob", N, [keel] + wall, prisms, membranes,
              premise="A bead of the scorpion's tail: an armoured, keeled ring, waisted at its joints.",
              feel="It arches and recoils.", rear=L - 2.0, nest=3.0)
