"""OctopusWeb: the veil octopus's web: eight staves fanning from the mouth's ring to the arms' roots, a veil between.

THE REAL ANIMAL: an octopus's arms are joined at their bases by the interbrachial web, a sheet of skin; in many
deep-sea octopods it runs far down the arms, and the animal swims by opening and closing it like an umbrella (the
"medusoid" swimming of the cirrates; from memory, not looked up: Villanueva, Segonzac and Guerra 1997, Mar. Biol.
129:113, on Cirroteuthis and Opisthoteuthis).
THE HYPERSEA'S: eight staves flaring out and back from the crystal, one to each arm's root, skinned edge to edge:
the umbrella that gives the species its name. Its rim is where the colony hangs the arms.
"""
from _env import K, member, staves, skin

N = 4
prisms, membranes = [], []
open_close = {"dir": "radial", "amp": 2.0, "waves": 0.6}
hub = K.grown("Hub", None, [[0, 0, 2.6], [0, 0, -4.0], [0, 0, -10.0], [0, 0, -16.0]], girth=(0.9, 0.6), design="core", step=1.8,
              sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
VEIL = [(1.0, 2.0), (10.0, -2.0), (22.0, -7.5), (34.0, -14.0), (46.0, -21.0)]
SHAPES = [
    (-67.5, VEIL, [0.55]),      # the staves at 22.5 + 45 k degrees, one to each arm's root (colonies/octopus.py)
    (-22.5, VEIL, [0.55]),
]
wall = staves(N, "Hub", SHAPES, prisms, plate=(0.8, 3.6, 5.0), step=2.4, sway=open_close)
skin(N, SHAPES, membranes, across=4, name="Veil")

PART = member("OctopusWeb", N, [hub] + wall, prisms, membranes,
              premise="The veil octopus's web: an umbrella of skin between the roots of its eight arms.",
              feel="It opens wide, then claps shut.", rear=16.0, nest=0.0)
RIM = (46.0, -21.0)      # where each arm's root joins the web, (radius, z) at scale 1 (colonies/octopus.py)
