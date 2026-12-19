"""AspidCrag: one reach of a mountain on the world turtle's shell: a three-faced spire of rock plates.

THE REAL ANIMAL: none: the aspidochelone of the bestiaries is a turtle (or whale) so vast sailors took it for an
island and landed on it. DELIBERATELY BONKERS: here its island is a mountain range, peaks standing on the shell.
THE HYPERSEA'S: a spire is a chain of crags, each a three-sided tower (N = 3) narrowing toward its far end, its faces
skinned and plated with stacked rock; the colony makes each crag smaller than the one below, so a spire tapers to
its peak.
"""
from _env import K, member, staves, skin

N = 3
L = 36.0
prisms, membranes = [], []
spine = K.grown("Spine", None, [[0, 0, 2.6], [0, 0, -14.0], [0, 0, -30.0], [0, 0, -L]], girth=(0.9, 0.6), design="core", step=2.6,
                sway={"dir": [1, 0, 0], "amp": 0.3, "waves": 0.3})
R0, R1 = 26.0, 20.3          # its half-width at its foot and at its far end: the next crag (0.78 the scale) starts that wide
SHAPES = [(0.0, [(1.0, 2.4), (0.7 * R0, 0.0), (R0, -6.0), (0.5 * (R0 + R1), -L * 0.5), (R1, -L)], [0.56, 0.73, 0.9])]
wall = staves(N, "Spine", SHAPES, prisms, plate=(1.0, 7.0, 9.0), step=3.0, girth=(0.6, 0.4), sway={"dir": "radial", "amp": 0.3, "waves": 0.3})
skin(N, SHAPES, membranes, across=2)
ridges = []
for k, a in enumerate(K.angles(N, phase=150.0)):     # a ridge down the middle of each face: the crag's buttresses
    P = lambda r, z, a=a: K.polar(r, a, z)
    ridges.append(K.grown(f"Buttress{k}", "Spine", [[0, 0, 1.0], P(0.5 * R0, 0.0), P(0.62 * R0, -6.0), P(0.6 * R1 + 0.5, -L)], girth=(0.4, 0.3),
                          design="vein", step=3.0, sway={"dir": "radial", "amp": 0.3, "waves": 0.3, "phase": 0.5}))
    at, axis = K.along(ridges[-1], 0.55)
    prisms.append({"name": f"Ledge{k}", "spindle": f"Buttress{k}", "kind": "health", "at": at, "size": [1.0, 5.0, 8.0], "axis": axis})

PART = member("AspidCrag", N, [spine] + wall + ridges, prisms, membranes,
              premise="A reach of a mountain on the world turtle's shell: a three-faced crag of rock plates.",
              feel="It does not move; the sea moves round it.", rear=L, nest=6.0)
