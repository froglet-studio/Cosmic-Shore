"""The Gonepteryx: a leaf that got up.

THE REAL ANIMAL (Gonepteryx rhamni, the brimstone): the butterfly the word butterfly may come from. It sleeps the whole winter hanging in the ivy, looking exactly like a pale leaf, and is the first thing yellow in spring. Every one of its four wings comes to a small sharp point, and each has one orange dot.

THE HYPERSEA'S: N = 2, one butterfly seen from above: two short feelers, a slim body, and four broad wings, solid and plain like leaves, each drawn out to one sharp point.

PRISMS: 5 along each wing (10) + 1 on each side of the body (2) + 1 sting = 13.
MOTION (science): wake, first of anyone.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
COARSE = 1.9          # how far apart the points of a line are: more for big soft shapes, or the body is too heavy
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
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(4.6, -22.0)), P(14.0, -13.0), P(28.0, -7.4), P(44.0, -7.6), P(60.0, -5.0), P(54.0, -14.0), P(51.0, -24.0), P(45.0, -33.0), P(32.0, -37.6), P(17.0, -38.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(4.4, -36.0)), P(16.0, -40.0), P(30.0, -41.0), P(41.0, -45.0), P(43.0, -54.0), P(49.0, -66.0), P(37.0, -66.0), P(26.0, -70.0), P(13.0, -64.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Probe0{k}", head, [P(1.2, -10.0), P(12.18, -2.43), P(13.72, -0.27), P(16.0, -0.6), P(15.32, -2.81), P(12.72, -3.28)], (0.7, 0.5), 2.4))
    limbs.append(shape(f"Leafa{k}", front, [P(6.0, -22.0), P(15.0, -13.6), P(28.0, -8.0), P(44.0, -8.0), P(59.0, -5.8), P(53.6, -14.2), P(50.6, -24.0), P(44.6, -32.6), P(32.0, -37.0), P(17.0, -37.4), P(7.0, -30.0)]))
    limbs.append(shape(f"Leafb{k}", hem, [P(6.0, -37.4), P(16.0, -40.6), P(29.8, -41.6), P(40.6, -45.4), P(42.6, -54.2), P(48.4, -65.6), P(37.0, -65.6), P(26.0, -69.6), P(13.4, -63.8), P(7.4, -51.0)]))
    rear = shape(f"Hind{k}", core, [P(0.6, -24.0), P(3.6, -25.6), P(3.6, -33.0), P(2.2, -39.0), P(2.6, -48.0), P(1.6, -58.0), P(0.6, -61.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Hind{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Leafa{k}", f"Leafb{k}", f"Probe0{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "wake, first of anyone.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "sun on the first of March.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "in the ivy, being a leaf.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "four sharp points.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Gonepteryx",
    "premise": "It spent the winter pretending to be a leaf, and was so good at it that it slept through. Now it is spring's fault.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Gonepteryx rhamni (brimstone butterfly)", "kept": ["four plain broad wings like leaves", "one sharp point on every wing", "not a mark on it"],
              "changed": ["the heart between its feelers", "one butterfly made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 52.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.35, "feel": "Wake, first of anyone."},
}
