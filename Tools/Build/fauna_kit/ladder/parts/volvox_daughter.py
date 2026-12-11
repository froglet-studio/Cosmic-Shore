"""VolvoxDaughter: a daughter colony growing INSIDE the mother: a small closed ball of meridians, dotted with plates.

THE REAL ANIMAL: in Volvox carteri a few large reproductive cells (gonidia) sit in the mother's posterior half; each
divides into an embryo that turns itself inside out (inversion) and becomes a juvenile ball inside the mother,
released when the mother's wall breaks down (Kirk 1998, Volvox, Cambridge UP; Kirk and Nishii 2001, Dev. Growth
Differ. 43:621). A child draws: a smaller ball inside the big one.
THE HYPERSEA'S: the crystal is the daughter's front pole; eight meridians close a sphere of radius BALL_R behind it,
skinned every other gap so it reads as a ball of its own dots.
"""
from _env import K, member, staves, skin, math

N = 4
BALL_R = 6.0                    # the daughter ball's radius, in this member's units; its centre is BALL_R + 1 behind the crystal
prisms, membranes = [], []
C0 = -(BALL_R + 1.0)
keel = K.grown("Axis", None, [[0, 0, 1.2], [0, 0, -3.0], [0, 0, C0], [0, 0, 2 * C0 + 1.6]], girth=(0.6, 0.4), design="core", step=1.6,
               sway={"dir": [1, 0, 0], "amp": 0.3, "waves": 0.3})
prisms.append({"name": "Gonidium", "spindle": "Axis", "kind": "health", "at": [0, 0, C0], "size": [1.6, 1.6, 1.6], "axis": [0, 0, 1]})
ARC = [(BALL_R * math.sin(th), C0 + BALL_R * math.cos(th)) for th in (0.18, 0.75, 1.35, 1.95, 2.55, 2.96)]
SHAPES = [(0.0, [(0.6, 0.6)] + ARC, [0.42, 0.72]), (45.0, [(0.6, 0.6)] + ARC, [0.56, 0.86])]
wall = staves(N, "Axis", SHAPES, prisms, plate=(0.5, 1.2, 1.6), design="vein", girth=(0.24, 0.14),
              sway={"dir": "radial", "amp": 0.4, "waves": 0.3}, step=1.6, prefix="Meridian")
skin(N, SHAPES, membranes, across=2, prefix="Meridian", every=2, name="Wall")

PART = member("VolvoxDaughter", N, [keel] + wall, prisms, membranes,
              premise="A daughter colony inside the mother: a small dotted ball that will be set free when she bursts.",
              feel="It turns slowly inside her.", rear=-2 * C0)
