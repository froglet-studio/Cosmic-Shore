"""KingCrabPalm: one bead of the king crab's claw hand (the propodus, the palm the fingers grow from): a fat, spiny,
full-bellied barrel that nests into the next, so two or three read as ONE swollen palm.

THE REAL ANIMAL: a king crab's claws are unequal: the right one (the crusher) is the bigger, its palm a heavy, swollen,
spiny box; the left is slimmer, for picking at food (Stevens 2014; from memory, not looked up).
THE HYPERSEA'S: eight staves round a keel (N = 4), full-bellied end to end, the ridge staves spined. EXAGGERATED
(chosen): the crusher's palm nearly as wide as a shell lobe, the heaviest shape on the creature but the shell.
"""
from _env import K, member, staves, skin

N = 4
L = 22.0
prisms, membranes = [], []
flex = {"dir": "radial", "amp": 0.6, "waves": 0.4}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -14.0], [0, 0, -L]], girth=(0.8, 0.6), design="spar", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
SHAPES = [
    (45.0, [(1.0, 2.4), (14.0, 0.4), (17.5, -8.0), (17.5, -15.0), (15.5, -L)], [0.55, 0.85]),     # the spined ridges, full-bellied
    (0.0, [(1.0, 2.0), (12.5, 0.2), (15.5, -8.0), (15.5, -15.0), (13.5, -L)], [0.6]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 3.6, 5.0), step=2.4, sway=flex)
for limb in wall:
    if limb["name"].startswith("Stave0_"):
        limb["barbs"] = {"count": 3, "length": [4.5, 3.0], "angle": 60.0, "sides": 1, "dir": "radial", "flutter": 0.1, "from": 0.2, "to": 0.8}
skin(N, SHAPES, membranes, across=2)

PART = member("KingCrabPalm", N, [keel] + wall, prisms, membranes,
              premise="A bead of the king crab's claw hand: a fat spiny barrel, nested so the hand reads as one swollen palm.",
              feel="It clenches.", rear=L - 2.0, nest=3.0)
