"""The Hydrophasianus: it walks on water, on somebody else's leaves.

THE REAL ANIMAL (Hydrophasianus chirurgus, the pheasant-tailed jacana): toes as long as its legs spread its weight over the lily pads. The hen lays for up to ten mates in one summer, and each cock sits on the eggs alone, and if the water rises he tows the eggs to a better leaf.

THE HYPERSEA'S: N = 2, one seen from above, flying: a small white head, a bright patch down the back of the neck inside a thin dark line, a dark body, wide white wings with narrow black edges and tips, and a long dark curved tail like a pheasant's.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): fluttering, low, tail streaming, down onto the next leaf.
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
    P = K.aloft(a, 9.0)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.6, -4.0), P(4.2, -6.6), P(5.0, -11.0), P(3.8, -16.0), P(4.2, -22.0), P(7.8, -29.0), P(8.6, -38.0), P(7.0, -47.0), P(4.0, -54.0), P(7.0, -64.0), P(9.0, -78.0), P(7.6, -92.0), P(3.4, -104.0), P(0.8, -108.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(7.2, -27.0)), P(15.0, -20.0), P(27.0, -18.0), P(39.0, -22.0), P(49.0, -31.0), P(57.0, -44.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(8.4, -39.0)), P(16.0, -45.0), P(28.0, -48.0), P(41.0, -49.0), P(56.0, -45.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Nose{k}", core, [P(0.6, -4.0), P(3.0, -6.4), P(4.0, -10.6), P(3.0, -15.0), P(3.0, -19.0), P(0.6, -19.6)]))
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -21.4), P(3.0, -21.0), P(3.6, -24.0), P(2.0, -27.4), P(0.6, -28.4)]))
    limbs.append(shape(f"Dome{k}", front, [P(10.4, -24.6), P(16.0, -19.8), P(27.0, -18.4), P(38.0, -22.0), P(45.0, -28.0), P(45.0, -38.0), P(40.0, -46.0), P(28.0, -45.4), P(17.0, -42.4), P(10.4, -37.4)]))
    rear = shape(f"Hind{k}", core, [P(0.6, -56.0), P(3.0, -56.0), P(5.4, -66.0), P(6.6, -79.0), P(5.0, -91.0), P(0.6, -103.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # a dark wing's edges, wide enough to see
for k in range(N):
    for part in (f"Nose{k}", f"Mask{k}", f"Dome{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "fluttering, low, tail streaming.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a snail, off the lily.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, on four eggs.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "both white wings, held up.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Hydrophasianus",
    "premise": "A water bird with white wings, a pheasant's tail and toes as long as its legs. It strolls across the pond. It would like you to notice.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hydrophasianus chirurgus (pheasant-tailed jacana)", "kept": ["wide white wings with black edges on a dark body", "a long curved pheasant's tail", "a bright patch on the back of a white neck"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 74.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 10.0, "speed_ease": 0.35, "feel": "Flutter. Trail. Land on a leaf."},
}
