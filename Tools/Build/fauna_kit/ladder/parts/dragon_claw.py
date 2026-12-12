"""DragonClaw: the end of a dragon's limb: a palm and three curved talons, and the talons' points sting.

THE REAL ANIMAL: none (deliberately bonkers). A lung's limb ends in a grasping claw; a child draws three hooked
talons spread like a bird's.
THE HYPERSEA'S: three talons (N = 3) splaying wide from a short palm and hooking back at the points (an open grip), plated along, each ending
in a sting: the dragon's danger points.
"""
from _env import K, member

N = 3
prisms, membranes, talons = [], [], []
grip = {"dir": "radial", "amp": 1.6, "waves": 0.5, "pow": 1.2}
palm = K.grown("Palm", None, [[0, 0, 2.4], [0, 0, -5.0], [0, 0, -11.0]], girth=(2.4, 1.6), design="spar", step=1.6, sway={"dir": [1, 0, 0], "amp": 0.6, "waves": 0.4})
prisms.append({"name": "Pad", "spindle": "Palm", "kind": "health", "at": [0, 0, -8.2], "size": [3.0, 3.0, 3.6], "axis": [0, 0, 1]})
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    talon = K.grown(f"Talon{k}", "Palm", [P(0.8, -9.0), P(9.0, -13.0), P(18.0, -20.0), P(23.0, -30.0), P(21.0, -38.0), P(16.0, -42.0)],
                    girth=(1.2, 0.3), design="spar", step=1.6, sway=grip)
    talons.append(talon)
    for i, t in enumerate((0.3, 0.55, 0.78)):
        at, axis = K.along(talon, t)
        prisms.append({"name": f"Plate{k}_{i}", "spindle": f"Talon{k}", "kind": "health", "at": at, "size": [1.0, 2.4, 3.4], "axis": axis})
    at, axis = K.along(talon, 0.97)
    prisms.append({"name": f"Sting{k}", "spindle": f"Talon{k}", "kind": "danger", "role": "stinger", "at": at, "size": [0.5, 0.5, 5.0], "axis": axis})

PART = member("DragonClaw", N, [palm] + talons, prisms, membranes,
              premise="The dragon's claw: three curved talons whose points sting.",
              feel="It snatches as it paddles.", rear=11.0)
