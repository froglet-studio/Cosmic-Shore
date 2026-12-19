"""MantisShrimpArm: the upper reach of a raptorial arm (the merus): a stout spined beam that holds the club cocked.

THE REAL ANIMAL: the second thoracic limb of a stomatopod is the raptorial appendage: merus, carpus, propodus and
dactyl. At rest the propodus and dactyl fold back against the merus like a pocket knife; a spring in the merus (the
saddle) and a latch store the energy of the strike (Patek et al. 2004, Nature 428:819).
THE HYPERSEA'S: a three-sided barrel of plated staves round a spar, its ridges toothed with short barbs (Charge
stings): the beam of the arm. The colony hangs it forward and down from the carapace's shoulder and folds the club
back beneath it. Exaggerated: as long as the carapace and half again as thick as the animal's.
"""
from _env import K, member, staves, skin

N = 3
L = 48.0
prisms, membranes = [], []
cock = {"dir": [0, 1, 0], "amp": 0.8, "waves": 0.4}
beam = K.grown("Beam", None, [[0, 0, 2.6], [0, 0, -14.0], [0, 0, -30.0], [0, 0, -L]], girth=(1.2, 0.9), design="spar", step=1.6, sway=cock)
SHAPES = [(0.0, [(1.0, 2.2), (5.0, -1.0), (6.8, -8.0), (7.2, -24.0), (6.2, -38.0), (4.4, -L)], [0.3, 0.5, 0.7, 0.88])]
wall = staves(N, "Beam", SHAPES, prisms, plate=(0.7, 3.4, 4.4), step=1.6,
              sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
for st in wall:                                     # the saddle's ridges: a row of short teeth down each stave
    st["barbs"] = {"count": 8, "length": [3.2, 2.2], "angle": 64.0, "sides": 1, "dir": "radial", "flutter": 0.1, "from": 0.3, "to": 0.9}
skin(N, SHAPES, membranes, across=3)

PART = member("MantisShrimpArm", N, [beam] + wall, prisms, membranes,
              premise="The beam of the mantis shrimp's raptorial arm, a spring that holds the club cocked.",
              feel="A cocked spring.", rear=L, nest=0.0)
