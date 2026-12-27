"""The Uropsalis: scissors three times as long as the tailor.

THE REAL ANIMAL (Uropsalis lyra, the lyre-tailed nightjar): by day it is a dead leaf beside an Andean waterfall. At dusk the cock flies, and behind a bird as long as your hand come two feathers nearly three times his length, bowed apart like a lyre and closing at their pale tips.

THE HYPERSEA'S: N = 2, one cock seen from above: a wide soft head with a tiny bill, a pale collar across the nape, a body barred like bark, pointed dark wings, and two enormous tail feathers that bow out and come in again to pale tips.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): float, turn, let the tail catch up.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 126.0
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
    P = K.aloft(a, 8.0)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.6, -2.4), P(6.0, -5.0), P(7.8, -9.6), P(7.0, -15.0), P(7.6, -20.0), P(8.4, -26.0), P(7.4, -33.0), P(5.4, -39.0), P(3.6, -43.0), P(2.0, -45.0), P(0.6, -46.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(7.4, -19.0)), P(14.0, -13.6), P(23.0, -12.0), P(33.0, -16.0), P(41.0, -24.0), P(47.0, -35.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(8.2, -29.0)), P(16.0, -32.0), P(25.0, -32.6), P(35.0, -34.0), P(46.0, -35.6)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Band{k}", core, [P(0.6, -14.4), P(5.0, -13.6), P(5.8, -16.0), P(4.0, -18.0), P(0.6, -18.8)]))
    limbs.append(shape(f"Dome{k}", core, [P(0.6, -24.6), P(5.8, -24.0), P(6.2, -27.0), P(0.6, -28.0)]))
    limbs.append(shape(f"Tipa{k}", core, [P(4.6, -112.6), P(10.0, -101.0), P(13.0, -94.0), P(17.0, -96.0), P(15.6, -100.6), P(9.0, -112.0), P(5.0, -117.0)]))
    rear = shape(f"Hind{k}", core, [P(2.0, -45.0), P(4.0, -44.0), P(11.0, -56.0), P(17.0, -70.0), P(19.0, -84.0), P(16.0, -99.0), P(9.0, -112.0), P(5.0, -117.0), P(4.4, -113.0), P(10.0, -101.0), P(13.6, -88.0), P(13.0, -74.0), P(8.0, -60.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Hind{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Band{k}", f"Dome{k}", f"Tipa{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "float, turn.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a moth, over the falls.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a dead leaf by day.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the whole lyre.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Uropsalis",
    "premise": "By day, a dead leaf. At dusk, a small bird with a tail like a pair of dressmaker's scissors.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Uropsalis lyra (lyre-tailed nightjar)", "kept": ["two enormous tail feathers bowed like a lyre", "a wide soft head with a tiny bill", "a pale collar on a barred body"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 62.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 12.0, "speed_ease": 0.35, "feel": "Float, turn, wait for the tail."},
}
