"""KingCrabSpine: one of the great marginal spines round the rim of the king crab's shell: a long three-edged thorn.

THE REAL ANIMAL: the edge of a king crab's carapace bristles with spines, the longest ones round the rim and over the
hind lobes, sharp enough that fishers handle the crabs in gloves (from memory, not looked up).
THE HYPERSEA'S: three edges round a keel (N = 3), each a ridge of plates, skinned, tapering to a point; the colony sets
these round the heart's rim facing in, so each thorn stands out of the outline. EXAGGERATED (chosen): far longer than
the real spines, so the heart reads spiny from across a cell.
"""
from _env import K, member, staves, skin

N = 3
L = 32.0
prisms, membranes = [], []
sw = {"dir": [1, 0, 0], "amp": 0.5, "waves": 0.3}
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -10.0], [0, 0, -22.0], [0, 0, -L]], girth=(0.8, 0.2), design="spar", step=1.8, sway=sw)
SHAPES = [(0.0, [(0.8, 2.2), (4.2, -1.0), (3.4, -10.0), (1.8, -21.0), (0.2, -L)], [0.25, 0.5])]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 1.6, 3.6), design="rib", girth=(0.36, 0.1), sway=sw, step=1.8, prefix="Edge")
skin(N, SHAPES, membranes, across=2, prefix="Edge")

PART = member("KingCrabSpine", N, [keel] + wall, prisms, membranes,
              premise="A great marginal spine of the king crab's shell: a long three-edged thorn standing out of the rim.",
              feel="Keep off.", rear=L, nest=0.0)
