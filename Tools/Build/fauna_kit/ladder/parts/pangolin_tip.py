"""PangolinTip: the end of the pangolin's long tail: a tapering cone of shingles closing to a point, and the sting.

THE REAL ANIMAL: a pangolin's tail is as long as its body or longer (the long-tailed pangolin's has some 46 vertebrae),
thick at the root and scaled to the tip; tree pangolins grip with a bare pad at its end, and the tail wraps over the
head when it rolls into a ball (Kingdon field guide; Gaudin et al. 2009).
THE HYPERSEA'S: the tail's last whorls close to a point; the colony's sting rides the axis behind it, the last scale
drawn out to a spike (bonkers: a pangolin's scales are blunt; this one's last one is a dagger).
"""
from _env import K, member, staves, skin

N = 4
prisms, membranes = [], []
swing = {"dir": [0, 1, 0], "amp": 1.4, "waves": 0.5}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -8.0], [0, 0, -18.0], [0, 0, -28.0]], girth=(0.8, 0.4), design="core", step=1.8, sway=swing)
SHAPES = [(0.0, [(1.0, 2.2), (7.0, 0.2), (11.0, -6.0), (10.0, -15.0), (5.0, -23.0), (0.8, -28.5)], [0.38, 0.64]),
          (45.0, [(1.0, 1.6), (6.4, -0.6), (9.6, -8.0), (8.0, -17.0), (3.6, -24.0), (0.8, -28.5)], [0.46])]
wall = staves(N, "Keel", SHAPES, prisms, plate=(6.4, 0.7, 6.0), design="rib", step=1.7, sway=swing)
skin(N, SHAPES, membranes, across=3)
for p in prisms:
    if p["name"].startswith("Plate1_"):
        p["size"] = [5.0, 0.6, 5.0]
spike = K.grown("Spike", "Keel", [[0, 0, -28.0], [0, 0, -32.0], [0, 0, -36.0]], girth=(0.3, 0.08), design="whip", step=1.4,
                sway=dict(swing, amp=1.0))
prisms.append({"name": "Sting", "spindle": "Spike", "kind": "danger", "role": "stinger", "at": [0, 0, -35.0],
               "size": [0.5, 0.5, 7.0], "axis": [0, 0, 1]})

PART = member("PangolinTip", N, [keel, spike] + wall, prisms, membranes,
              premise="The end of the pangolin's long tail: scales closing to a point, the last one a dagger.",
              feel="The tail's tip, heavy and slow, then quick.", rear=36.0, nest=3.0)
