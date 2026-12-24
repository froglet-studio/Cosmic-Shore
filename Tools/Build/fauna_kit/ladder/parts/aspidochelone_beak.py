"""AspidBeak: the world turtle's head: a blunt scaled skull and a great hooked beak of two mandibles.

THE REAL ANIMAL: a sea turtle has no teeth: a horny beak (the rhamphotheca) sheathes both jaws, the upper hooked over
the lower; a loggerhead's head is huge and blunt (from memory, not looked up). A child draws: a round head, a
hooked mouth.
THE HYPERSEA'S: with no up, the two mandibles are the same hook twice, curving forward from the skull and in to
meet at one point ahead of the crystal (a member's wire may lead it); the skull's staves carry the scales.
DELIBERATELY BONKERS: the beak is half again as long as the skull is wide.
"""
from _env import K, member, staves, skin, math

N = 2
L = 40.0
prisms, membranes = [], []
crown = K.grown("Crown", None, [[0, 0, 2.8], [0, 0, -10.0], [0, 0, -22.0], [0, 0, -L]], girth=(1.0, 0.7), design="core", step=2.0,
                sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
R = 19.0
SHAPES = [
    (0.0, [(1.0, 1.6), (0.7 * R, 0.0), (R, -9.0), (R, -22.0), (0.7 * R, -L)], [0.5, 0.75]),
    (90.0, [(1.0, 2.2), (0.75 * R, 0.0), (1.1 * R, -9.0), (1.08 * R, -22.0), (0.85 * R, -L)], [0.5, 0.75]),
    (45.0, [(1.0, 1.2), (0.7 * R, -1.0), (1.03 * R, -10.0), (1.03 * R, -22.0), (0.82 * R, -L)], [0.6]),
    (135.0, [(1.0, 1.2), (0.7 * R, -1.0), (1.03 * R, -10.0), (1.03 * R, -22.0), (0.82 * R, -L)], [0.6]),
]
wall = staves(N, "Crown", SHAPES, prisms, plate=(0.9, 6.0, 7.0), step=3.0)
skin(N, SHAPES, membranes, across=3)
hooks = []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    top = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(top, 0.3)[0])
    # the mandible: up and forward from the brow in one high hook, its point curling in past the axis to meet the other
    hooks.append(K.grown(f"Hook{k}", top["name"], [P(r0, z0), P(R * 1.1, 6.0), P(R * 0.95, 20.0), P(R * 0.6, 32.0), P(R * 0.2, 40.0), P(-0.18 * R, 40.0), P(-0.42 * R, 34.0)],
                         girth=(1.0, 0.3), design="spar", step=3.0, sway={"dir": "radial", "amp": 0.8, "waves": 0.3, "pow": 1.2}))
    side = K.find(wall, f"Stave1_{k}")
    p1 = K.along(side, 0.25)[0]
    b = math.atan2(p1[1], p1[0])
    r1, z1 = K.rz(p1)
    # the gape: the cheek's edge carried forward to the beak's point
    hooks.append(K.grown(f"Gape{k}", side["name"], [p1, K.polar(R * 0.9, b, 6.0), K.polar(R * 0.65, b, 26.0), K.polar(1.0, b, 39.0)],
                         girth=(0.5, 0.2), design="vein", step=2.2, sway={"dir": "radial", "amp": 0.6, "waves": 0.3, "phase": 0.6}))
    membranes.append({"name": f"Sheath{k}", "a": f"Hook{k}", "b": f"Gape{k}", "across": 3})

PART = member("AspidBeak", N, [crown] + wall + hooks, prisms, membranes,
              premise="The world turtle's head: a blunt scaled skull and a great hooked beak.",
              feel="It turns slowly, and bites once.", rear=L)
