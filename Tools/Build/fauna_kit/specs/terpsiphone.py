"""The Terpsiphone: a white ribbon with a black head.

THE REAL ANIMAL (Terpsiphone paradisi, the Indian paradise flycatcher): old cocks turn pure white, with a glossy black head, and grow two tail feathers five times as long as the rest. Children in India call it the milkman bird, or the bird with the turban ribbon. It bathes by diving.

THE HYPERSEA'S: N = 2, one white cock seen from above, flying: a black head with a pointed crest, a solid white body, short round white wings with black quills at the ends, and two white ribbons of tail that wave far behind.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): a flutter through the bamboo, the ribbons following every turn.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 116.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.6, -4.0), P(5.0, -7.0), P(6.6, -11.0), P(6.2, -15.0), P(4.0, -19.0), P(7.6, -23.0), P(8.4, -31.0), P(6.6, -39.0), P(3.4, -45.0), P(0.8, -47.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(7.4, -21.6)), P(14.0, -15.0), P(23.0, -12.6), P(32.0, -16.0), P(40.0, -24.0), P(45.0, -34.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(8.2, -31.0)), P(15.0, -37.0), P(24.0, -40.0), P(34.0, -39.6), P(44.0, -35.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -21.6), P(4.0, -21.0), P(6.6, -24.6), P(7.2, -31.0), P(5.6, -38.0), P(2.6, -43.0), P(0.6, -44.0)]))
    limbs.append(shape(f"Dome{k}", front, [P(9.6, -19.4), P(15.0, -14.8), P(23.0, -13.0), P(30.0, -15.6), P(33.0, -22.0), P(32.0, -31.0), P(27.0, -37.6), P(16.0, -35.6), P(9.8, -31.0)]))
    rear = shape(f"Hind{k}", core, [P(1.0, -44.0), P(3.0, -44.0), P(7.0, -56.0), P(8.0, -70.0), P(12.0, -84.0), P(18.0, -98.0), P(21.0, -111.0), P(17.0, -111.0), P(14.0, -100.0), P(8.6, -86.0), P(4.6, -70.0), P(4.0, -57.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=2.6)          # a dark wing's edges, wide enough to see
for k in range(N):
    for part in (f"Mask{k}", f"Dome{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "a flutter, the ribbons a turn behind.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a gnat, out of the air.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, on a tiny nest.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "both ribbons, all the way.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Terpsiphone",
    "premise": "A small white bird with a black head and two ribbons five times too long. It lives in a thicket. It never gets caught. Nobody knows how.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Terpsiphone paradisi (Indian paradise flycatcher)", "kept": ["two white ribbons of tail five times as long as the rest", "a glossy black crested head on a white body", "white wings with black quills"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 78.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.3, "feel": "Flutter, turn, ribbon."},
}
