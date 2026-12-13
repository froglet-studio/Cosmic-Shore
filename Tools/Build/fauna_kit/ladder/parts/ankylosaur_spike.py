"""AnkylosaurSpike: one flank spike of the ankylosaur's dome: a low cone of bony plates and a long keeled spike out
of it.

THE REAL ANIMAL: the lateral osteoderms of an ankylosaurid: rows of keeled, triangular plates along the body's sides
that project out like a fringe of horns (Arbour and Currie 2016, J. Syst. Palaeontol. 14:385). Osteoderms are bone
grown in the skin (Scheyer and Sander 2004).
THE HYPERSEA'S: the crystal sits at the dome's rim, its +z pointing back INTO the dome; the cone and the spike run
out behind it, away from the body. Exaggerated (chosen): the spike is three times its base's width, so from above
the dome wears a fringe of horns.
"""
from _env import K, member, staves, skin

N = 3
prisms, membranes = [], []
shaft = K.grown("Shaft", None, [[0, 0, 1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -30.0]], girth=(1.4, 0.12), design="spar", step=1.8,
                sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.3, "pow": 1.5})
CONE = [(0.0, [(1.0, 1.4), (6.0, -3.0), (6.4, -7.0), (3.6, -13.0), (1.0, -19.0)], [0.42])]
wall = staves(N, "Shaft", CONE, prisms, plate=(3.6, 0.9, 3.4), design="rib", girth=(0.36, 0.2), step=1.8,
              sway={"dir": "radial", "amp": 0.4, "waves": 0.3}, prefix="Cone")
skin(N, CONE, membranes, across=3, prefix="Cone", name="Web")
for i, (z, w) in enumerate(((-15.0, 2.0), (-20.5, 1.5), (-26.0, 1.0))):
    prisms.append({"name": f"Keel{i}", "spindle": "Shaft", "kind": "health", "at": [0, 0, z], "size": [w, w, 4.8], "axis": [0, 0, 1]})

PART = member("AnkylosaurSpike", N, [shaft] + wall, prisms, membranes,
              premise="A flank spike of the ankylosaur's dome: a cone of plates and a long keeled horn out to the side.",
              feel="Rigid, a little quiver at the point.", rear=19.0, nest=0.0)
