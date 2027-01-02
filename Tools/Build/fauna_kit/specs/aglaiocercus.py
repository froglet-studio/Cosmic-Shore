"""The Aglaiocercus: a comet the size of a thumb.

THE REAL ANIMAL (Aglaiocercus kingii, the long-tailed sylph): a hummingbird of the Andean cloud forest. The cock's tail is longer than the rest of him and it shines violet to blue as he turns. It slows him down, and that is the point: a cock who can feed himself while dragging that about is worth knowing.

THE HYPERSEA'S: N = 2, one cock seen from below, hovering: a short thin dark bill, a bright crown, a solid glittering body, short narrow dark wings held straight out, and two enormously long bright tail feathers in an open fork, a little wider at the ends.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): still, still, gone.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 112.0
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
    P = K.aloft(a, 7.0)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.0, -6.0), P(1.4, -10.6), P(4.4, -13.0), P(5.4, -17.0), P(4.6, -23.0), P(6.0, -29.0), P(7.4, -34.0), P(7.8, -41.0), P(6.0, -49.0), P(3.0, -55.0), P(0.6, -57.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(6.6, -32.0)), P(13.0, -28.0), P(22.0, -26.0), P(31.0, -27.0), P(40.0, -30.0), P(48.0, -35.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(7.6, -39.0)), P(13.0, -40.0), P(21.0, -39.0), P(30.0, -38.0), P(47.0, -36.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Nose{k}", core, [P(0.6, -13.4), P(3.0, -14.0), P(4.2, -17.0), P(3.0, -19.4), P(0.6, -20.0)]))
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -23.0), P(3.6, -24.0), P(4.2, -29.0), P(6.4, -34.0), P(6.8, -41.0), P(5.0, -48.0), P(2.4, -53.0), P(0.6, -54.0)]))
    rear = shape(f"Hind{k}", core, [P(1.0, -54.0), P(3.4, -54.0), P(7.0, -62.0), P(8.0, -68.0), P(11.0, -74.0), P(11.6, -80.0), P(14.0, -86.0), P(14.0, -92.0), P(15.6, -98.0), P(14.4, -106.0), P(11.4, -106.0), P(11.0, -98.0), P(9.6, -90.0), P(8.0, -80.0), P(5.6, -70.0), P(3.0, -62.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=2.6)          # a dark wing's edges, wide enough to see
for k in range(N):
    for part in (f"Nose{k}", f"Mask{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "still, still, gone.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "at the flower, then at the rival.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, on a mossy twig.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the whole comet.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Aglaiocercus",
    "premise": "A hummingbird towing a tail longer than itself. The tail slows it down. It is still faster than you.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Aglaiocercus kingii (long-tailed sylph)", "kept": ["two enormously long bright tail feathers in an open fork", "a solid glittering body", "short narrow wings held straight out"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 92.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 15.0, "speed_ease": 0.2, "feel": "Still. Still. Gone."},
}
