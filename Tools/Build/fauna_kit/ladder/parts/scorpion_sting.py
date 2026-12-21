"""ScorpionSting: the telson: the swollen venom bulb at the tail's end and the long curved needle that leaves it.

THE REAL ANIMAL: the telson is the last part of the tail: a bulb (the vesicle) holding two venom glands, and the
aculeus, a sharp curved needle the venom leaves by. The tail arches over the back and swings it forward to strike.
THE HYPERSEA'S: the bulb is a short fat barrel of staves (N = 2, wider than it is long); the needle is the core
running on through it and far out behind, the creature's one long danger prism at its point; two fine barbs ride
the needle's root. The colony turns it by its place at the end of the arch, so it hooks forward over the body.
EXAGGERATED: the bulb is fat as a fist and the needle as long as two tail beads.
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes = [], []
pump = {"dir": "radial", "amp": 1.0, "waves": 0.4}
core = K.grown("Core", None, [[0, 0, 2.6], [0, 0, -12.0], [0, 0, -27.0]], girth=(1.0, 0.8), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
needle = K.grown("Needle", "Core", [[0, 0, -27.0], [0, 0, -36.0], [0, 0, -45.0], [0, 0, -54.0]], girth=(2.2, 0.3), design="spar", step=1.5,
                 sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.5, "pow": 1.4})
SHAPES = [
    (0.0, [(1.0, 2.4), (13.0, 0.6), (20.0, -6.0), (19.0, -14.0), (9.0, -22.0), (2.6, -27.0)], [0.5, 0.72]),
    (90.0, [(1.0, 2.4), (13.0, 0.6), (20.0, -6.0), (19.0, -14.0), (9.0, -22.0), (2.6, -27.0)], [0.6]),
    (45.0, [(1.0, 2.0), (11.0, 0.2), (16.5, -6.0), (16.0, -14.0), (7.6, -22.0), (2.4, -27.0)], [0.62]),
    (-45.0, [(1.0, 2.0), (11.0, 0.2), (16.5, -6.0), (16.0, -14.0), (7.6, -22.0), (2.4, -27.0)], [0.62]),
]
wall = staves(N, "Core", SHAPES, prisms, plate=(0.8, 3.8, 5.2), step=2.2, sway=pump)
skin(N, SHAPES, membranes, across=2)
barbs = []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    barbs.append(K.grown(f"Barb{k}", "Core", [P(0.6, -26.0), P(3.0, -31.0), P(3.6, -37.0)], girth=(0.4, 0.1), design="whip", step=1.5,
                         sway={"dir": "radial", "amp": 0.6, "waves": 0.5}))
prisms.append({"name": "Sting", "spindle": "Needle", "kind": "danger", "role": "stinger", "at": [0, 0, -50.0], "size": [0.6, 0.6, 8.0], "axis": [0, 0, 1]})

PART = member("ScorpionSting", N, [core, needle] + wall + barbs, prisms, membranes,
              premise="The scorpion's telson: a fat venom bulb and a long needle that strikes over its back.",
              feel="It hangs poised, then stabs.", rear=27.0, nest=3.0)
