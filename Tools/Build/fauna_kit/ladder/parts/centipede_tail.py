"""CentipedeTail: the giant centipede's last segment and its ultimate limbs: two long, thick, spined limbs trailing
straight back in a narrow V, like a second pair of feelers or a pair of tongs at the tail.

THE REAL ANIMAL: Scolopendra's last pair of legs is not for walking: longer and thicker than the rest, spined on the
inner faces, held back along the body's line; it grips prey and fends off attackers, and the tail end often reads as
a second head. A child draws two long prongs at the back.
THE HYPERSEA'S: N = 2: one flat plate and the pair of limbs turned half round. EXAGGERATED: each limb runs four
segments long (a real one about two) and is studded with spines on its inner edge, a thick spar with a hind line
and a web between.
"""
from _env import K, member, staves, skin

N = 2
L = 18.0
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -12.0], [0, 0, -L]], girth=(0.8, 0.6), design="core", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
SHAPES = [
    (90.0, [(1.0, 2.2), (9.0, 1.0), (13.4, -4.0), (12.0, -12.0), (9.0, -L)], [0.6]),
    (0.0, [(1.0, 2.0), (5.0, 1.0), (7.0, -4.0), (6.6, -12.0), (5.0, -L)], [0.6]),
    (45.0, [(1.0, 2.0), (7.0, 0.8), (10.6, -4.0), (9.6, -12.0), (7.4, -L)], []),
    (135.0, [(1.0, 2.0), (7.0, 0.8), (10.6, -4.0), (9.6, -12.0), (7.4, -L)], []),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.7, 3.6, 4.6), step=2.6, sway={"dir": "radial", "amp": 0.5, "waves": 0.4})
skin(N, SHAPES, membranes, across=2)
trail = {"dir": [1, 0, 0], "amp": 2.0, "waves": 0.5, "pow": 1.4}
for k, a in enumerate(K.angles(N, phase=180.0)):      # the same angles as the side staves (phase 90 + 90)
    P = lambda r, z, a=a: K.polar(r, a, z)
    side = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(side, 0.5)[0])
    limb = K.grown(f"Prong{k}", side["name"], [P(r0, z0), P(r0 + 10.0, z0 - 8.0), P(r0 + 16.0, z0 - 26.0), P(r0 + 19.0, z0 - 50.0),
                                               P(r0 + 19.0, z0 - 70.0), P(r0 + 15.0, z0 - 80.0)],
                   girth=(2.2, 0.5), design="spar", step=2.4, sway=trail,
                   barbs={"count": 7, "length": [4.0, 2.0], "angle": 65.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.05, "from": 0.2, "to": 0.85})
    r1, z1 = K.rz(K.along(side, 0.85)[0])
    hind = K.grown(f"Hind{k}", side["name"], [P(r1, z1), P(r0 + 7.0, z0 - 12.0), P(r0 + 12.0, z0 - 28.0), P(r0 + 15.0, z0 - 52.0), P(r0 + 15.0, z0 - 80.0)],
                   girth=(0.6, 0.2), design="vein", step=2.6, sway=dict(trail, phase=0.3))
    limbs += [limb, hind]
    membranes.append({"name": f"Web{k}", "a": f"Prong{k}", "b": f"Hind{k}", "across": 2})
    for i, t in enumerate((0.25, 0.48, 0.7, 0.9)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Spine{k}_{i}", "spindle": f"Prong{k}", "kind": "health", "at": at, "size": [1.4, 3.0, 4.4], "axis": axis})

PART = member("CentipedeTail", N, [keel] + wall + limbs, prisms, membranes,
              premise="The giant centipede's last segment: two long spined prongs trailing back like a second set of feelers.",
              feel="It grips and fends behind as the claws strike ahead.", rear=L, nest=3.6)
