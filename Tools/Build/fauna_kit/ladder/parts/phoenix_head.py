"""PhoenixHead: the phoenix's skull and bill: a short skinned barrel with a long hooked-looking bill of four blades
meeting at a point ahead, and flame wattles at the gape.

THE REAL ANIMAL: a bird's head is a light round skull on which the bill sits: two horn-sheathed mandibles meeting at
a point; raptors' bills are short and hooked, a pheasant's short and stout (from memory, not looked up). A child
draws a phoenix's head as a small round bird's head with a sharp beak and a crest of plumes.
THE HYPERSEA'S: there is no up or down jaw, so the bill is four blades (N = 4) closing on one point ahead of the
crystal; at the gape each blade has a flame wattle licking back. The crest is its own chains (phoenix_streamer and
phoenix_eye, set by the colony on the skull's crown).
"""
from _env import K, member, staves, skin

N = 4
L = 34.0
BILL = 30.0        # how far the bill reaches ahead of the crystal
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -10.0], [0, 0, -22.0], [0, 0, -L]], girth=(1.0, 0.8), design="core", step=3.0,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 2.4), (14.0, 0.0), (19.0, -10.0), (18.0, -22.0), (13.0, -L)], [0.45, 0.8]),
    (45.0, [(1.0, 1.8), (13.0, -1.0), (17.0, -10.0), (16.0, -22.0), (12.0, -L)], [0.6]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.8, 3.6, 4.6), step=3.0, sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
skin(N, SHAPES, membranes, across=2)
snap = {"dir": "radial", "amp": 0.8, "waves": 0.3}
for k, a in enumerate(K.angles(N, phase=45.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    blade = K.grown(f"Bill{k}", "Keel", [[0, 0, 2.0], P(9.0, 1.0), P(7.0, 12.0), P(3.0, 24.0), P(0.0, BILL)],
                    girth=(1.2, 0.3), design="spar", step=3.0, sway=snap)
    edge = K.grown(f"Tomium{k}", "Keel", [[0, 0, 1.0], P(12.0, -2.0), P(8.0, 8.0), P(2.5, 22.0)],
                   girth=(0.6, 0.3), design="vein", step=3.0, sway=dict(snap, phase=0.4))
    wattle = K.grown(f"Wattle{k}", "Keel", [[0, 0, -2.0], P(14.0, -3.0), P(22.0, -12.0), P(24.0, -26.0), P(20.0, -40.0)],
                     girth=(0.5, 0.1), design="frond", step=3.0, sway={"dir": [0, 0, 1], "amp": 1.6, "waves": 0.6, "pow": 1.2})
    limbs += [blade, edge, wattle]
    membranes.append({"name": f"Sheath{k}", "a": f"Bill{k}", "b": f"Tomium{k}", "across": 2})
    at, axis = K.along(wattle, 0.75)
    prisms.append({"name": f"Coal{k}", "spindle": f"Wattle{k}", "kind": "health", "at": at, "size": [0.6, 2.4, 5.0], "axis": axis})

PART = member("PhoenixHead", N, [keel] + wall + limbs, prisms, membranes,
              premise="The phoenix's skull: a round barrel and a sharp bill of four blades, flame wattles at the gape.",
              feel="It cries; the bill opens on every side.", rear=L, nest=0.0)
