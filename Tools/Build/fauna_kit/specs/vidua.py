"""The Vidua: a very small bird towing a very long ribbon.

THE REAL ANIMAL (Vidua macroura, the pin-tailed whydah): the cock hovers up and down in front of a hen so that four thin feathers, three times his length, ripple like a dropped rope. The hen lays in the nest of a waxbill, and the chick copies the pattern inside the waxbill chicks' mouths.

THE HYPERSEA'S: N = 2, one cock seen from above, flying: a short bright bill, a black cap, a white collar round the back of the neck, a black back, a white patch on each shoulder, a white rump, short round dark wings, and four immensely long thin tail feathers.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): up, down, up, down, the ribbon a beat late.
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(2.6, -2.6), P(5.4, -6.0), P(6.8, -10.0), P(6.0, -14.6), P(8.2, -19.0), P(8.6, -26.0), P(6.8, -34.0), P(3.6, -40.0), P(0.8, -42.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(7.8, -17.6)), P(14.0, -12.0), P(22.0, -10.0), P(30.0, -13.0), P(37.0, -20.0), P(41.0, -29.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(8.4, -27.0)), P(15.0, -32.0), P(23.0, -34.6), P(32.0, -34.0), P(40.0, -30.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Nose{k}", core, [P(0.4, -0.6), P(2.0, -3.0), P(2.8, -5.4), P(0.4, -6.0)]))
    limbs.append(shape(f"Rim{k}", head, [P(6.0, -14.0), P(6.4, -17.0), P(0.8, -19.4), P(0.8, -15.4), P(4.0, -14.2)]))
    limbs.append(shape(f"Dome{k}", front, [P(11.0, -15.4), P(15.0, -13.0), P(19.0, -14.6), P(18.0, -21.0), P(13.0, -25.0), P(10.4, -22.0)]))
    limbs.append(shape(f"Band{k}", core, [P(0.6, -32.0), P(5.4, -31.4), P(5.6, -35.0), P(2.6, -39.0), P(0.6, -40.0)]))
    limbs.append(rib(f"Claw0{k}", head["name"], [near(head, P(2.4, -41.0)), P(9.2, -73.9), P(16.0, -108.0)], (2.0, 1.2), 1.8))
    rear = shape(f"Hind{k}", core, [P(1.0, -41.0), P(2.8, -41.0), P(6.0, -56.0), P(9.4, -76.0), P(10.0, -96.0), P(9.0, -114.0), P(8.0, -113.0), P(8.6, -96.0), P(8.0, -77.0), P(4.6, -57.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Claw0{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Nose{k}", f"Rim{k}", f"Dome{k}", f"Band{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]

K.stout_all(["Hind#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "up, down, the ribbon a beat late.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "at a dove. At a dog.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, on a fence post.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "all the ribbon.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Vidua",
    "premise": "A bird the size of your thumb with a tail the length of your arm. It bounces so you can see all of it. It has not thought about doors.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Vidua macroura (pin-tailed whydah)", "kept": ["four immensely long thin tail feathers", "a white collar behind a black cap", "a white patch on each shoulder"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 76.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 13.0, "speed_ease": 0.3, "feel": "Up. Down. Ribbon."},
}
