"""VolvoxCell: one cell of the Volvox ball's wall: a small woven cup sunk into the sphere, two flagella standing out
of its mouth, and eight strands running away from it ALONG the sphere's surface to meet its neighbours' strands.

THE REAL ANIMAL: a Volvox somatic cell is a small biflagellate cell (Chlamydomonas-like: a cup-shaped chloroplast,
two equal flagella) set in the surface of a hollow ball of glycoprotein, its flagella pointing out into the water;
neighbouring cells are joined by thin cytoplasmic bridges, so the whole wall is a net of dots and strands
(Kirk 1998, Volvox: Molecular-Genetic Origins of Multicellularity, Cambridge UP; Hallmann 2011, Photosynth. Res.
109:1). A child draws one as a dot on the ball with two hairs.
THE HYPERSEA'S: the crystal is the cell; its +z points OUT of the ball. The cup hangs inward from the crystal (the
cell sunk in the wall), the two flagella stand outward (the member's lead), and the strands are arcs of the
mother's own sphere (radius SPHERE_R in this member's units, centre SPHERE_R behind the crystal): laid side by side
on the ball, every cell's strands together draw the globe. The plates along the strands (two on each) are the dots of the net.
"""
from _env import K, member, staves, skin, math

N = 2
SPHERE_R = 40.0                 # the mother's radius, in this member's own units: the colony sets each cell at SPHERE_R * scale
REACH = 1.0                     # how far a strand runs round the sphere, in radians (past half the spacing of eight cells, so strands cross and close the poles)
KNOTS = (0.38, 0.6)              # where each strand's two dots sit along it (round 3: one, at 0.6)
prisms, membranes, limbs = [], [], []

keel = K.grown("Stalk", None, [[0, 0, 1.6], [0, 0, -3.0], [0, 0, -7.0], [0, 0, -10.5]], girth=(0.7, 0.4), design="core", step=1.6,
               sway={"dir": [1, 0, 0], "amp": 0.4, "waves": 0.3})
# (round 3: the two pyrenoid prisms on the stalk, hidden inside the cup, gave their place to a second dot on each strand)

# the woven cup: eight staves from the mouth's rim down to the stalk's foot, skinned every other gap (a basket, not a pot)
CUP = [(22.5, [(0.8, 1.0), (4.4, 0.4), (5.4, -3.0), (4.4, -7.0), (1.2, -10.2)], [0.62]),
       (67.5, [(0.8, 1.0), (4.0, 0.0), (5.0, -3.4), (4.0, -7.4), (1.2, -10.2)], []),
       (112.5, [(0.8, 1.0), (4.4, 0.4), (5.4, -3.0), (4.4, -7.0), (1.2, -10.2)], [0.62]),
       (157.5, [(0.8, 1.0), (4.0, 0.0), (5.0, -3.4), (4.0, -7.4), (1.2, -10.2)], [])]    # plates on every other stave: 4 dots round the cup
limbs += staves(N, "Stalk", CUP, prisms, plate=(0.5, 1.4, 2.2), design="vein", girth=(0.26, 0.16),
                sway={"dir": "radial", "amp": 0.5, "waves": 0.3}, step=1.6, prefix="Cup")
skin(N, CUP, membranes, across=2, prefix="Cup", every=2, name="Weave")

# the two flagella: whips standing out of the mouth, beating in the plane round the colony's roll
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    limbs.append(K.grown(f"Flagellum{k}", "Stalk", [[0, 0, 1.6], P(1.4, 4.0), P(3.0, 7.0), P(5.2, 9.6)], girth=(0.22, 0.05), design="whip",
                         step=1.2, sway={"dir": [0, 1, 0], "amp": 2.4, "waves": 0.8, "pow": 1.3, "phase": 0.5 * k}))

# the strands: arcs of the mother's sphere, out from the crystal to half way to the next cell, a plate at each end
for j, off in enumerate((0.0, 45.0, 90.0, 135.0)):
    for k, a in enumerate(K.angles(N, phase=90.0 + off)):
        pts = [K.polar(SPHERE_R * math.sin(f * REACH), a, SPHERE_R * math.cos(f * REACH) - SPHERE_R) for f in (0.0, 0.25, 0.5, 0.75, 1.0)]
        name = f"Strand{j}_{k}"
        s = K.grown(name, "Stalk", pts, girth=(0.24, 0.12), design="vein", step=1.8, sway={"dir": "radial", "amp": 0.6, "waves": 0.4, "phase": 0.3 * j})
        limbs.append(s)
        for i, t in enumerate(KNOTS):                  # two dots on each strand: the net reads dotted all over
            at, axis = K.along(s, t)
            prisms.append({"name": f"Knot{j}_{k}_{i}", "spindle": name, "kind": "health", "at": at, "size": [0.6, 1.2, 1.8], "axis": axis})

PART = member("VolvoxCell", N, [keel] + limbs, prisms, membranes,
              premise="One cell of the Volvox ball: a woven cup sunk in the wall, two flagella out, strands along the sphere to its neighbours.",
              feel="It beats with the others, a ripple from the front pole back.", rear=10.5)
