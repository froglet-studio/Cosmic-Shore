"""GreatVolvoxCell: one cell of the great Volvox's wall: a small open cup in the sphere, two flagella out, six dotted
strands along the sphere to its six neighbours, and between them six spurs, each with one dot at the corner of the net.

THE REAL ANIMAL: as VolvoxCell (Kirk 1998, Volvox, Cambridge UP). In a large colony each somatic cell has about six
neighbours and a cytoplasmic bridge to each, so the wall seen from outside is a net of near-hexagons with a dot at every
knot. That net is what this part draws, where VolvoxCell's eight long strands draw a cage of eight cells.
THE HYPERSEA'S: the crystal is the cell; its +z points OUT of the ball. The strands are arcs of the mother's own sphere
(radius SPHERE_R in this member's units), a little past half way to the next cell, so neighbours' strands meet.
"""
from _env import K, member, staves, skin, math

N = 6
SPHERE_R = 40.0                 # the mother's radius, in this member's own units: the colony sets each cell at SPHERE_R * scale
PROUD = 2.9                     # how far the crystal stands out of the wall, so every dot trails it (law L1)
REACH = 0.44                    # how far a strand runs round the sphere, in radians: past half the spacing of twenty-four cells
DOTS = ((0.40, 2.5), (0.72, 1.9))      # where each strand's two dots sit along it, and how broad: the net is dots first, strands second
SPUR = 0.31                     # how far a spur runs, between each two strands, toward the corner where three cells meet: one dot at its end
prisms, membranes, limbs = [], [], []

keel = K.grown("Stalk", None, [[0, 0, 1.4], [0, 0, -2.0], [0, 0, -5.5], [0, 0, -9.0]], girth=(0.7, 0.4), design="core", step=1.6,
               sway={"dir": [1, 0, 0], "amp": 0.4, "waves": 0.3})
CUP = [(30.0, [(0.8, 0.8), (3.4, 0.2), (4.2, -3.0), (3.4, -6.6), (0.9, -8.6)], [])]
limbs += staves(N, "Stalk", CUP, prisms, plate=(0.5, 1.4, 2.2), design="vein", girth=(0.24, 0.16), step=1.8, prefix="Cup",
                sway={"dir": "radial", "amp": 0.4, "waves": 0.3})
for k, a in enumerate(K.angles(2, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    limbs.append(K.grown(f"Flagellum{k}", "Stalk", [[0, 0, 1.4], P(1.2, 3.2), P(2.9, 5.8), P(5.6, 7.6)], girth=(0.24, 0.05), design="whip",
                         step=1.2, sway={"dir": [0, 1, 0], "amp": 2.4, "waves": 0.8, "pow": 1.3, "phase": 0.5 * k}))
for k, a in enumerate(K.angles(N, phase=0.0)):
    pts = [K.polar(SPHERE_R * math.sin(f * REACH), a, SPHERE_R * math.cos(f * REACH) - SPHERE_R - PROUD) for f in (0.0, 0.25, 0.5, 0.75, 1.0)]
    s = K.grown(f"Strand{k}", "Stalk", pts, girth=(0.34, 0.2), design="spar", step=1.8, sway={"dir": "radial", "amp": 0.5, "waves": 0.4, "phase": 0.4 * k})
    limbs.append(s)
    for i, (t, wide) in enumerate(DOTS):
        at, axis = K.along(s, t)
        prisms.append({"name": f"Dot{k}_{i}", "spindle": s["name"], "kind": "health", "at": at, "size": [0.7, wide, wide], "axis": axis})

for k, a in enumerate(K.angles(N, phase=30.0)):
    pts = [K.polar(SPHERE_R * math.sin(f * SPUR), a, SPHERE_R * math.cos(f * SPUR) - SPHERE_R - PROUD) for f in (0.0, 0.33, 0.66, 1.0)]
    s = K.grown(f"Spur{k}", "Stalk", pts, girth=(0.24, 0.14), design="vein", step=2.2, sway={"dir": "radial", "amp": 0.5, "waves": 0.4, "phase": 0.4 * k + 0.2})
    limbs.append(s)
    at, axis = K.along(s, 0.9)
    prisms.append({"name": f"Corner{k}", "spindle": s["name"], "kind": "health", "at": at, "size": [0.7, 1.7, 1.7], "axis": axis})

PART = member("GreatVolvoxCell", 2, [keel] + limbs, prisms, membranes,
              premise="One cell of the great Volvox: a cup sunk in the wall, two flagella out, six dotted strands to its six neighbours.",
              feel="It beats with the others, a ripple from the front pole back.", rear=9.0)
