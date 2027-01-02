"""The Morpho: a blue flash you can see from an aeroplane.

THE REAL ANIMAL (Morpho peleides, the blue morpho): there is no blue in it. The scales are brown, and cut so finely that only blue light comes back. It flies along jungle rivers in great slow bounds, and since the undersides are brown it goes out like a lamp with every beat.

THE HYPERSEA'S: N = 2, one butterfly seen from above: two thin feelers, a small dark body, and four huge wings each almost filled by one bright sheet, with an even dark border and two small pale dots in each front corner.

PRISMS: 5 along each wing (10) + 1 on each side of the body (2) + 1 sting = 13.
MOTION (science): blue, gone, blue, gone.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
COARSE = 1.7          # how far apart the points of a line are: more for big soft shapes, or the body is too heavy
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step * COARSE, **own)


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
    P = K.aloft(a, 5.6)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(0.8, -9.0), P(2.8, -13.0), P(3.4, -17.0), P(3.0, -20.0), P(5.0, -25.0), P(5.0, -33.0), P(3.4, -39.0), P(3.8, -48.0), P(2.6, -60.0), P(0.6, -65.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(4.6, -23.0)), P(14.0, -13.0), P(27.0, -6.0), P(41.0, -3.0), P(53.0, -5.0), P(58.0, -11.0), P(55.0, -22.0), P(51.0, -33.0), P(46.0, -44.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(4.0, -38.0)), P(7.0, -56.0), P(13.0, -71.0), P(23.0, -79.0), P(34.0, -78.0), P(43.0, -69.0), P(48.0, -57.0), P(46.4, -45.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Dome{k}", front, [P(12.0, -17.0), P(24.0, -9.4), P(37.0, -7.0), P(44.0, -11.0), P(46.0, -20.0), P(43.0, -31.0), P(38.0, -41.0), P(24.0, -39.6), P(8.0, -35.6), P(8.6, -26.0)]))
    limbs.append(shape(f"Rim{k}", hem, [P(6.4, -44.0), P(20.0, -44.6), P(38.0, -46.0), P(40.0, -55.0), P(35.6, -65.0), P(28.0, -71.0), P(20.0, -70.0), P(12.6, -62.0)]))
    limbs.append(shape(f"Dot{k}", front, [P(54.0, -5.6), P(56.0, -8.0), P(53.0, -11.6), P(50.6, -8.6)]))
    limbs.append(rib(f"Claw0{k}", head["name"], [near(head, P(1.6, -11.0)), P(7.3, -5.7), P(13.0, -1.6)], (2.0, 1.2), 1.8))
    rear = shape(f"Hind{k}", core, [P(0.6, -24.0), P(3.6, -25.6), P(3.6, -33.0), P(2.2, -39.0), P(2.6, -48.0), P(1.6, -58.0), P(0.6, -61.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Claw0{k}", f"Hind{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Dome{k}", f"Rim{k}", f"Dot{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "blue, gone, blue.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "along the river, end to end.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "shut, and brown as a leaf.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "every scale lit.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Morpho",
    "premise": "There is no blue in it at all. It is brown, cut so finely that only blue comes back.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Morpho peleides (blue morpho)", "kept": ["four huge wings each filled by one bright sheet", "an even dark border", "a small dark body"],
              "changed": ["the heart between its feelers", "one butterfly made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 52.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.35, "feel": "Blue, gone, blue, gone."},
}
