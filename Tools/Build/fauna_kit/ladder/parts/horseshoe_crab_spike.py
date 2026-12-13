"""HorseshoeCrabSpike: one length of the telson: a long three-edged spike, ridged, skinned between its edges.

THE REAL ANIMAL: Limulus's telson is a single long spike, triangular in section with a ridge along its top, as long
as the shield; the animal levers itself right side up with it when a wave turns it over, and steers with it
(Shuster, Barlow and Brockmann 2003; Lockwood 1870, Am. Nat. 4:257, on the righting).
THE HYPERSEA'S: three edges round a keel (N = 3: the real triangle, and no up), each edge a ridge of plates. The colony
sets two of these end to end, the second smaller, and the tip (horseshoe_crab_tip) behind them: a spike longer than
the whole shield and abdomen together (exaggerated: the real one is about as long as the shield).
"""
from _env import K, member, staves, skin

N = 3
L = 40.0
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -12.0], [0, 0, -26.0], [0, 0, -L]], girth=(0.8, 0.6), design="spar", step=1.8,
               sway={"dir": [1, 0, 0], "amp": 0.8, "waves": 0.35})
SHAPES = [(0.0, [(0.8, 2.2), (3.6, -1.0), (3.4, -14.0), (3.0, -27.0), (2.6, -L)], [0.3, 0.5, 0.7, 0.9])]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 1.6, 4.4), design="rib", girth=(0.36, 0.26),
              sway={"dir": [1, 0, 0], "amp": 0.8, "waves": 0.35}, step=1.8, prefix="Edge")
skin(N, SHAPES, membranes, across=2, prefix="Edge")

PART = member("HorseshoeCrabSpike", N, [keel] + wall, prisms, membranes,
              premise="A length of the telson: a long three-edged spike, the lever the crab rights itself with.",
              feel="A long proud rod.", rear=L, nest=3.0)
