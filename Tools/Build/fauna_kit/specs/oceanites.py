"""The Oceanites: it walks on the sea, in yellow socks.

THE REAL ANIMAL (Oceanites oceanicus, Wilson's storm petrel): perhaps the most numerous seabird in the world, and it weighs as much as a letter. It hangs on the wind with its long legs down and patters over the waves, stirring up food with its feet. The webs between its toes are yellow. Nobody knows why.

THE HYPERSEA'S: N = 2, one seen from above, flying: an all dark small bird with a round head, long bent dark wings with one pale bar across the inner half of each, a broad white rump that wraps round the sides, and a short square black tail.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): flutter, flutter, patter, along the trough of a wave.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 78.0
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


def shape(name, parent, points, girth=(1.4, 1.1), step=1.7):
    """One closed outline, rooted on its parent where its first point falls. K.fill makes it solid afterwards."""
    root = near(parent, points[0])
    return rib(name, parent["name"], [root] + points[1:] + [root], girth, step)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = K.aloft(a, 9.0)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.6, -3.0), P(4.6, -5.0), P(5.8, -9.0), P(5.4, -14.0), P(7.4, -20.0), P(8.0, -28.0), P(6.8, -37.0), P(6.2, -44.0), P(7.6, -60.0), P(0.6, -61.6)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(7.0, -18.0)), P(15.0, -12.0), P(26.0, -11.0), P(38.0, -17.0), P(50.0, -29.0), P(61.0, -46.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(7.8, -31.0)), P(16.0, -33.0), P(27.0, -32.0), P(39.0, -35.0), P(50.0, -41.0), P(60.0, -47.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Rim{k}", head, [P(6.8, -37.4), P(8.4, -41.0), P(7.8, -46.4), P(5.0, -48.0), P(0.8, -48.0), P(0.8, -38.6), P(4.0, -38.0)]))
    limbs.append(shape(f"Band0{k}", hem, [P(13.0, -29.4), P(20.0, -24.4), P(28.0, -22.6), P(35.0, -24.0), P(34.6, -26.4), P(28.0, -25.4), P(20.0, -27.4)]))
    rear = shape(f"Hind{k}", core, [P(0.6, -50.0), P(5.0, -50.0), P(6.2, -58.4), P(0.6, -59.8)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=2.6)          # a dark wing's edges, wide enough to see
for k in range(N):
    for part in (f"Rim{k}", f"Band0{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "flutter, flutter, patter.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a crumb, off the wave.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, in a crack in a wall.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "both long wings, flat.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Oceanites",
    "premise": "A small black seabird with a white rump and yellow webs between its toes. It walks on the water. It brings the storm, or the storm brings it.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Oceanites oceanicus (Wilson's storm petrel)", "kept": ["one square white rump on an all dark bird", "long bent dark wings with a thin pale line", "a short square tail"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 84.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.25, "feel": "Flutter. Patter. Flutter."},
}
